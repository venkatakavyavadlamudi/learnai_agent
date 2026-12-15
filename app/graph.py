from langgraph.graph import StateGraph, START, END

from app.state import AgentState

from app.nodes.fetch_data import fetch_student_data

from app.nodes.performance_analysis import (
    performance_analysis
)

from app.nodes.recommendations import (
    generate_recommendations
)


# Decide whether the workflow can continue.
def check_data(state):

    if state.get("error"):
        return "stop"

    return "continue"


def build_agent():

    workflow = StateGraph(AgentState)

    # Register nodes
    workflow.add_node(
        "fetch_data",
        fetch_student_data
    )

    workflow.add_node(
        "performance_analysis",
        performance_analysis
    )

    workflow.add_node(
        "recommendations",
        generate_recommendations
    )

    # Define workflow
    workflow.add_edge(
        START,
        "fetch_data"
    )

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
        END
    )

    return workflow.compile()


# Create agent
agent = build_agent()