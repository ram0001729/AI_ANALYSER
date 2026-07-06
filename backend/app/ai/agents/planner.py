import time
from typing import Dict, Any
from app.schemas.domain import CodeReviewState, AgentResult, AnalysisIssue
from app.ai.gateway.model import LLMGateway

async def planner_agent_node(state: CodeReviewState) -> Dict[str, Any]:
    """Agent responsible for planning and architecture strategy."""
    start_time = time.time()
    
    # Placeholder for actual LLM call
    # For Phase 3 MVP, we just return a mocked result if LLM is unavailable
    result = AgentResult(
        agent="PlannerAgent",
        score=95,
        issues=[],
        summary="Code structure is well-planned.",
        confidence=0.9,
        execution_time_ms=int((time.time() - start_time) * 1000)
    )
    
    return {"planner_feedback": result}
