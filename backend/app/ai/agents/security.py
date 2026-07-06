from typing import Dict, Any
import time
from app.schemas.domain import CodeReviewState
from app.ai.gateway.model import LLMGateway

async def security_agent_node(state: CodeReviewState) -> Dict[str, Any]:
    """Agent focused entirely on security vulnerabilities."""
    
    system_prompt = """
    You are an expert Security Engineer. Analyze the provided code, AST, and static analysis results.
    Look for OWASP Top 10 vulnerabilities, injection flaws, hardcoded secrets, and unsafe dependencies.
    If the static analysis tools found security issues (like Bandit), factor them into your score.
    You MUST return your response as a JSON object strictly matching the AgentResult Pydantic schema:
    {
      "agent": "Security",
      "score": 0-100,
      "issues": [{"tool": "SecurityAgent", "rule_id": "...", "severity": "High", "line": 1, "column": 1, "code": "...", "message": "...", "explanation": "Why this is an issue.", "suggestion": "How to fix it.", "improved_code": "def better_code():\\n    pass", "category": "security", "confidence": 1.0}],
      "summary": "...",
      "confidence": 0.0-1.0,
      "execution_time_ms": 0
    }
    """
    
    start_time = time.time()
    
    # In a real app we might pass the user's selected model here
    result = await LLMGateway.generate_result(
        prompt=state["prompt_context"].formatted_prompt,
        system_message=system_prompt
    )
    
    result.execution_time_ms = int((time.time() - start_time) * 1000)
    result.agent = "Security"
    
    return {"security_feedback": result}
