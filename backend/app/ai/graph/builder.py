from typing import Dict, Any
from langgraph.graph import StateGraph, START, END
from app.schemas.domain import CodeReviewState, ReviewReport

from app.ai.agents.security import security_agent_node
from app.ai.agents.performance import performance_agent_node
from app.ai.agents.architecture import architecture_agent_node
from app.ai.agents.planner import planner_agent_node
from app.ai.agents.documentation import documentation_agent_node
from app.ai.agents.testing import testing_agent_node
from app.ai.agents.refactoring import refactoring_agent_node

def manager_node(state: CodeReviewState) -> Dict[str, Any]:
    """The final node that aggregates results from the specialized agents."""
    
    # Extract results
    results = [
        state.get("security_feedback"),
        state.get("performance_feedback"),
        state.get("architecture_feedback"),
        state.get("planner_feedback"),
        state.get("documentation_feedback"),
        state.get("testing_feedback"),
        state.get("refactoring_feedback")
    ]
    
    all_issues = []
    
    # Add static analysis issues
    all_issues.extend(state["context"].analysis)
    
    total_score = 0
    count = 0
    
    for agent_result in results:
        if agent_result:
            total_score += agent_result.score
            count += 1
            all_issues.extend(agent_result.issues)
            
    avg_score = int(total_score / count) if count > 0 else 50
    
    # Determine overall severity
    severity = "Low"
    if any(issue.severity == "High" for issue in all_issues):
        severity = "High"
    elif any(issue.severity == "Medium" for issue in all_issues):
        severity = "Medium"
        
    final_report = ReviewReport(
        score=avg_score,
        summary="Parallel AI analysis completed.",
        severity=severity,
        all_issues=all_issues
    )
    
    return {"final_report": final_report}

def build_review_graph() -> StateGraph:
    """Builds and compiles the parallel LangGraph review pipeline."""
    
    # Initialize the graph with our strictly typed state
    workflow = StateGraph(CodeReviewState)
    
    # Add nodes
    workflow.add_node("security", security_agent_node)
    workflow.add_node("performance", performance_agent_node)
    workflow.add_node("architecture", architecture_agent_node)
    workflow.add_node("planner", planner_agent_node)
    workflow.add_node("documentation", documentation_agent_node)
    workflow.add_node("testing", testing_agent_node)
    workflow.add_node("refactoring", refactoring_agent_node)
    workflow.add_node("manager", manager_node)
    
    # Add edges
    # START executes all specialized agents in parallel
    for agent in ["security", "performance", "architecture", "planner", "documentation", "testing", "refactoring"]:
        workflow.add_edge(START, agent)
        workflow.add_edge(agent, "manager")
    
    # Manager ends the graph
    workflow.add_edge("manager", END)
    
    # Compile the graph
    return workflow.compile()
