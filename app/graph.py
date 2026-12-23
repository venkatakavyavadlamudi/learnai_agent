from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt

from app.state import AgentState
from app.nodes.fetch_data import fetch_student_data
from app.nodes.performance_analysis import performance_analysis
from app.nodes.recommendations import generate_recommendations


def check_data(state):
    if state.get("error"):
        return "stop"
    return "continue"


def approval_gate(state):
    # Pause execution and wait for the user's decision.
    decision = interrupt({
        "message": "Review your generated study plan.",
        "student_id": state.get("student_id"),
        "approval_required": True
    })

    action = decision.get("decision")

    if action == "approve":
        return {
            "approval_status": "approved",
            "workflow_status": "completed"
        }

    return {
        "approval_status": "cancelled",
        "workflow_status": "cancelled"
    }


def build_agent():
    workflow = StateGraph(AgentState)

    workflow.add_node("fetch_data", fetch_student_data)
    workflow.add_node("performance_analysis", performance_analysis)
    workflow.add_node("recommendations", generate_recommendations)
    workflow.add_node("approval_gate", approval_gate)

    workflow.add_edge(START, "fetch_data")

    workflow.add_conditional_edges(
        "fetch_data",
        check_data,
        {
            "continue": "performance_analysis",
            "stop": END
        }
    )

    workflow.add_edge(
        "performance_analysis",
        "recommendations"
    )

    workflow.add_edge(
        "recommendations",
        "approval_gate"
    )

    workflow.add_edge("approval_gate", END)

    # In-memory checkpointing: no Supabase database writes.
    checkpointer = MemorySaver()

    return workflow.compile(checkpointer=checkpointer)


agent = build_agent()