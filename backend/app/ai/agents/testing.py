import time
from typing import Dict, Any
from app.schemas.domain import CodeReviewState, AgentResult

async def testing_agent_node(state: CodeReviewState) -> Dict[str, Any]:
    start_time = time.time()
    # You MUST return your response as a JSON object strictly matching the AgentResult Pydantic schema:
    # {
    #   "agent": "Testing",
    #   "score": 0-100,
    #   "issues": [{"tool": "TestingAgent", "rule_id": "...", "severity": "Low", "line": 1, "column": 1, "code": "...", "message": "...", "explanation": "Why this is an issue.", "suggestion": "How to fix it.", "improved_code": "def better_code():\n    pass", "category": "testing", "confidence": 1.0}],
    #   "summary": "...",
    #   "confidence": 1.0,
    #   "execution_time_ms": 0
    # }
    result = AgentResult(
        agent="TestingAgent",
        score=80,
        issues=[],
        summary="Missing unit tests for edge cases.",
        confidence=0.9,
        execution_time_ms=int((time.time() - start_time) * 1000)
    )
    return {"testing_feedback": result}
