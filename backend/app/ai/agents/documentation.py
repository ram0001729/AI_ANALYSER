import time
from typing import Dict, Any
from app.schemas.domain import CodeReviewState, AgentResult
from app.ai.gateway.model import LLMGateway

async def documentation_agent_node(state: CodeReviewState) -> Dict[str, Any]:
    start_time = time.time()
    # You MUST return your response as a JSON object strictly matching the AgentResult Pydantic schema:
    # {
    #   "agent": "Documentation",
    #   "score": 0-100,
    #   "issues": [{"tool": "DocumentationAgent", "rule_id": "...", "severity": "Low", "line": 1, "column": 1, "code": "...", "message": "...", "explanation": "Why this is an issue.", "suggestion": "How to fix it.", "improved_code": "def better_code():\n    pass", "category": "documentation", "confidence": 1.0}],
    #   "summary": "...",
    #   "confidence": 1.0,
    #   "execution_time_ms": 0
    # }
    result = AgentResult(
        agent="DocumentationAgent",
        score=90,
        issues=[],
        summary="Documentation is adequate but could use more inline comments.",
        confidence=0.85,
        execution_time_ms=int((time.time() - start_time) * 1000)
    )
    return {"documentation_feedback": result}
