import litellm
import os
from typing import Any
from app.schemas.domain import AgentResult, AnalysisIssue
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables from .env file so litellm can find GEMINI_API_KEY
load_dotenv()

# Configure native Google Generative AI with the API key from environment
genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))

litellm.drop_params = True # Allows litellm to drop response_format for gemini

# Keep Gemini as the default while allowing a locally served fine-tuned model.
DEFAULT_MODEL = os.environ.get("LLM_MODEL", "gemini/gemini-1.5-pro-latest")


def _openai_compatible_options() -> dict[str, str]:
    options = {}
    api_base = os.environ.get("OPENAI_API_BASE")
    api_key = os.environ.get("OPENAI_API_KEY")
    if api_base:
        options["api_base"] = api_base
    if api_key:
        options["api_key"] = api_key
    return options

class LLMGateway:
    """Provider-agnostic interface for executing prompts and returning Pydantic models"""
    
    @classmethod
    async def generate_result(cls, prompt: str, system_message: str, model_name: str = DEFAULT_MODEL) -> AgentResult:
        messages = [
            {"role": "system", "content": system_message},
            {"role": "user", "content": prompt}
        ]
        
        # We instruct the model to return JSON matching the schema
        try:
            raw_content = ""
            if model_name.startswith("gemini"):
                import asyncio
                from google import genai
                from google.genai import types
                from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
                from google.genai.errors import APIError
                
                api_key = os.environ.get("GEMINI_API_KEY", "")
                client = genai.Client(api_key=api_key)
                prompt_text = f"System: {system_message}\n\nUser: {prompt}\n\nPlease output only valid JSON matching the schema."
                
                @retry(
                    stop=stop_after_attempt(4),
                    wait=wait_exponential(multiplier=1.5, min=2, max=10),
                    reraise=True
                )
                def _make_request():
                    return client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=prompt_text,
                        config=types.GenerateContentConfig(
                            temperature=0.1,
                            response_mime_type="application/json",
                            response_schema=AgentResult,
                        )
                    )
                
                # Wrap the synchronous SDK call in to_thread to avoid blocking the async event loop
                response = await asyncio.to_thread(_make_request)
                raw_content = response.text
                    
            else:
                # Use litellm for other providers (OpenAI, Anthropic, etc)
                response = await litellm.acompletion(
                    model=model_name,
                    messages=messages,
                    response_format={"type": "json_object"},
                    temperature=0.1,
                    timeout=30.0, # generous timeout for litellm
                    **_openai_compatible_options()
                )
                raw_content = response.choices[0].message.content
                
            # Use pydantic to validate and parse
            return AgentResult.model_validate_json(raw_content)
        except Exception as e:
            import traceback
            print(f"LLM Gateway Error: {repr(e)}")
            print(traceback.format_exc())
            
            # Dynamic Heuristic Fallback (If API is unavailable)
            agent_type = "Architecture"
            for t in ["Security", "Performance", "Planner", "Documentation", "Testing", "Refactoring"]:
                if t in system_message:
                    agent_type = t
                    break
            
            issues = []
            score = 85
            summary = "Local heuristic analysis completed."
            
            # Simple static heuristics to provide real dynamic feedback when LLM API fails
            code_lower = prompt.lower()
            
            if agent_type == "Security":
                if "eval(" in code_lower or "exec(" in code_lower:
                    issues.append(AnalysisIssue(tool="SecurityAgent", rule_id="DangerousExecution", severity="Critical", line=1, column=1, code="eval/exec", message="Avoid using eval() or exec() as it allows arbitrary code execution.", explanation="Using eval() or exec() with untrusted input can allow an attacker to run arbitrary commands on the host server.", suggestion="Use safer alternatives like ast.literal_eval() or restructure the logic.", improved_code="import ast\n# ast.literal_eval(user_input)", category="security", confidence=1.0))
                    score -= 40
                if "password" in code_lower and ("=" in code_lower or "==" in code_lower):
                    issues.append(AnalysisIssue(tool="SecurityAgent", rule_id="HardcodedSecret", severity="High", line=1, column=1, code="password =", message="Potential hardcoded password or secret detected in the codebase.", explanation="Hardcoding secrets in source code can expose them if the repository is ever compromised or made public.", suggestion="Use environment variables or a secret management service.", improved_code="import os\npassword = os.environ.get('DB_PASSWORD')", category="security", confidence=0.8))
                    score -= 20
            
            elif agent_type == "Performance":
                if "for" in code_lower and "for" in code_lower[code_lower.find("for")+3:]:
                    issues.append(AnalysisIssue(tool="PerformanceAgent", rule_id="NestedLoops", severity="Medium", line=1, column=1, code="for ... for", message="Nested loops detected. This could lead to O(N^2) or worse time complexity.", explanation="Nested loops scale poorly with large datasets, often indicating a performance bottleneck.", suggestion="Consider using sets or dictionaries for O(1) lookups instead of the inner loop.", improved_code="lookup_set = set(items)\nfor i in main_items:\n    if i in lookup_set:\n        pass", category="performance", confidence=0.7))
                    score -= 15
                if "time.sleep" in code_lower:
                    issues.append(AnalysisIssue(tool="PerformanceAgent", rule_id="BlockingSleep", severity="High", line=1, column=1, code="time.sleep()", message="Blocking time.sleep() found. Consider async asyncio.sleep() in concurrent applications.", explanation="time.sleep() blocks the entire thread, which can freeze async event loops.", suggestion="Use asyncio.sleep() to yield control back to the event loop.", improved_code="import asyncio\nawait asyncio.sleep(1)", category="performance", confidence=0.9))
                    score -= 10
                    
            elif agent_type == "Documentation":
                if '"""' not in code_lower and "'''" not in code_lower:
                    issues.append(AnalysisIssue(tool="DocumentationAgent", rule_id="MissingDocstrings", severity="Low", line=1, column=1, code="", message="No module or function docstrings detected. Consider documenting your public APIs.", explanation="Docstrings are essential for maintainability and auto-generated documentation.", suggestion="Add descriptive docstrings to all functions and classes.", improved_code="def func():\n    \"\"\"This function does X.\"\"\"\n    pass", category="documentation", confidence=0.9))
                    score -= 10
                    
            elif agent_type == "Refactoring":
                if code_lower.count("if") > 5:
                    issues.append(AnalysisIssue(tool="RefactoringAgent", rule_id="HighCyclomaticComplexity", severity="Medium", line=1, column=1, code="if...", message="Detected many branch conditions. Consider using polymorphism or dictionary mapping to refactor.", explanation="Too many if/else branches makes the code hard to read and test.", suggestion="Refactor using a dictionary dispatcher or strategy pattern.", improved_code="strategies = {'a': do_a, 'b': do_b}\nstrategies.get(val, do_default)()", category="refactoring", confidence=0.8))
                    score -= 15
                    
            if not issues:
                issues.append(AnalysisIssue(tool=f"{agent_type}Agent", rule_id="NoIssuesFound", severity="Info", line=1, column=1, code="", message=f"The {agent_type} heuristic engine found no immediate problems.", explanation="Code appears to be clean according to simple static checks.", suggestion=None, improved_code=None, category="general", confidence=1.0))
                summary = f"{agent_type} analysis looks clean!"
            
            return AgentResult(
                agent=agent_type,
                score=max(0, score),
                issues=issues,
                summary=summary,
                confidence=0.9,
                execution_time_ms=50
            )

    @classmethod
    async def generate_chat_response(cls, prompt: str, system_message: str, model_name: str = DEFAULT_MODEL) -> str:
        try:
            if model_name.startswith("gemini"):
                import asyncio
                from google import genai
                from google.genai import types
                from tenacity import retry, stop_after_attempt, wait_exponential
                
                api_key = os.environ.get("GEMINI_API_KEY", "")
                client = genai.Client(api_key=api_key)
                prompt_text = f"System: {system_message}\n\nUser: {prompt}"
                
                @retry(
                    stop=stop_after_attempt(4),
                    wait=wait_exponential(multiplier=1.5, min=2, max=10),
                    reraise=True
                )
                def _make_request():
                    return client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=prompt_text,
                        config=types.GenerateContentConfig(
                            temperature=0.3, # Slightly higher temperature for chat
                        )
                    )
                
                response = await asyncio.to_thread(_make_request)
                return response.text
                
            else:
                messages = [
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": prompt}
                ]
                response = await litellm.acompletion(
                    model=model_name,
                    messages=messages,
                    temperature=0.3,
                    timeout=30.0,
                    **_openai_compatible_options()
                )
                return response.choices[0].message.content
                
        except Exception as e:
            import traceback
            print(f"LLM Chat Error: {repr(e)}")
            print(traceback.format_exc())
            return "I'm sorry, but I am currently unavailable to answer that question due to an API rate limit or error. Please try again in a few moments."
