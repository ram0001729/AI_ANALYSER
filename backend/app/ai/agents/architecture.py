from typing import Dict, Any
import time
from app.schemas.domain import CodeReviewState
from app.ai.gateway.model import LLMGateway

async def architecture_agent_node(state: CodeReviewState) -> Dict[str, Any]:
    """Agent focused entirely on software architecture and design patterns."""
    
    system_prompt = """
    You are an expert Software Architect. Analyze the provided code, AST, and static analysis results.
    Look for SOLID principle violations, high cyclomatic complexity, poor abstractions, and tight coupling.
    If Radon reported high complexity, factor that into your score.
    You MUST return your response as a JSON object strictly matching the AgentResult Pydantic schema:
    {
      "agent": "Architecture",
      "score": 0-100,
      "issues": [{"tool": "ArchitectureAgent", "rule_id": "...", "severity": "Medium", "line": 1, "column": 1, "code": "...", "message": "...", "explanation": "Why this is an issue.", "suggestion": "How to fix it.", "improved_code": "def better_code():\\n    pass", "category": "architecture", "confidence": 1.0}],
      "summary": "...",
      "confidence": 0.0-1.0,
      "execution_time_ms": 0
    }
    """
    
    start_time = time.time()
    result = await LLMGateway.generate_result(
        prompt=state["prompt_context"].formatted_prompt,
        system_message=system_prompt
    )
    result.execution_time_ms = int((time.time() - start_time) * 1000)
    result.agent = "Architecture"
    return {"architecture_feedback": result}
