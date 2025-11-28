from langgraph.graph import StateGraph, END
from app.graph.state import AgentState
from app.graph.nodes import GraphNodes

def create_workflow():
    nodes = GraphNodes()
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("planner", nodes.planner_node)
    workflow.add_node("analyzer", nodes.analyzer_node)
    workflow.add_node("rca", nodes.rca_node)

    # Define edges
    workflow.set_entry_point("planner")
    
    # Conditional logic would go here, but for simplicity we'll use a linear flow
    # controlled by external API calls for the "wait_for_logs" state.
    
    # The flow is: Planner -> (Wait for User Upload) -> Analyzer -> RCA -> End
    # We will handle the "Wait" by having the planner return "wait_for_logs" 
    # and the API will manually invoke the next step after upload.
    
    workflow.add_edge("analyzer", "rca")
    workflow.add_edge("rca", END)

    return workflow.compile()
