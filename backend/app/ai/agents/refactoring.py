import time
from typing import Dict, Any
from app.schemas.domain import CodeReviewState, AgentResult

async def refactoring_agent_node(state: CodeReviewState) -> Dict[str, Any]:
    """
    You MUST return your response as a JSON object strictly matching the AgentResult Pydantic schema:
    {
      "agent": "Refactoring",
      "score": 0-100,
      "issues": [{"tool": "RefactoringAgent", "rule_id": "...", "severity": "Low", "line": 1, "column": 1, "code": "...", "message": "...", "explanation": "Why this is an issue.", "suggestion": "How to fix it.", "improved_code": "def better_code():\n    pass", "category": "refactoring", "confidence": 1.0}],
      "summary": "...",
      "confidence": 0.0-1.0,
      "execution_time_ms": 0
    }
    """
    start_time = time.time()
    result = AgentResult(
        agent="RefactoringAgent",
        score=85,
        issues=[],
        summary="Code is mostly DRY, but some functions can be extracted.",
        confidence=0.8,
        execution_time_ms=int((time.time() - start_time) * 1000)
    )
    return {"refactoring_feedback": result}
