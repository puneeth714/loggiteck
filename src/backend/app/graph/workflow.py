from langgraph.graph import StateGraph, END
from app.graph.state import AgentState
from app.graph.nodes import GraphNodes

def create_workflow():
    nodes = GraphNodes()
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("triage", nodes.triage_node)
    workflow.add_node("platform_agent", nodes.platform_analysis_node)
    workflow.add_node("app_agent", nodes.app_analysis_node)
    workflow.add_node("correlation", nodes.correlation_node)
    workflow.add_node("rca", nodes.rca_node)

    # Define edges
    workflow.set_entry_point("triage")
    
    def route_triage(state: AgentState):
        if state.get("next_step") == "wait_for_user":
            return "wait_for_user"  # Return the key, not END directly
        return "analyze"

    workflow.add_conditional_edges(
        "triage",
        route_triage,
        {
            "wait_for_user": END,
            "analyze": "platform_agent" # Start parallel analysis
        }
    )
    
    # Parallel Analysis: Platform and App agents run "in parallel" (sequentially in this graph def, but logically independent)
    workflow.add_edge("platform_agent", "app_agent")
    workflow.add_edge("app_agent", "correlation")
    
    workflow.add_edge("correlation", "rca")
    workflow.add_edge("rca", END)

    return workflow.compile()
