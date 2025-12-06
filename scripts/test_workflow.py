import sys
import os
from pathlib import Path

# Add src/backend directory to sys.path
backend_path = Path(__file__).parent.parent / "src" / "backend"
sys.path.insert(0, str(backend_path))

from app.graph.workflow import create_workflow
from app.graph.state import AgentState

def test_missing_logs_workflow():
    print("Testing Missing Logs Workflow...")
    workflow = create_workflow()
    
    initial_state: AgentState = {
        "incident_description": "My AMF service keeps restarting.",
        "messages": [],
        "requested_logs": [],
        "uploaded_logs": [],
        "triage_result": {},
        "platform_findings": [],
        "app_findings": [],
        "correlation_result": {},
        "analysis_results": {},
        "rca_report": "",
        "next_step": "triage"
    }
    
    result = workflow.invoke(initial_state)
    
    print("Next Step:", result.get("next_step"))
    print("Messages:", result.get("messages"))
    
    if result.get("next_step") == "wait_for_user":
        print("SUCCESS: Workflow correctly paused for user input.")
    else:
        print("FAILURE: Workflow did not pause.")

def test_analysis_workflow():
    print("\nTesting Analysis Workflow...")
    
    # Create dummy log files
    os.makedirs("test_uploads", exist_ok=True)
    with open("test_uploads/syslog.log", "w") as f:
        f.write("Oct 10 10:00:00 server kernel: Out of memory: Kill process 1234 (java)\n")
    with open("test_uploads/app.log", "w") as f:
        f.write("2023-10-10 10:00:01 ERROR Connection refused to DB\n")
        
    # We need to simulate the sub-workflow used in the API
    from app.graph.nodes import GraphNodes
    from langgraph.graph import StateGraph, END
    
    nodes = GraphNodes()
    sub_workflow = StateGraph(AgentState)
    sub_workflow.add_node("platform_agent", nodes.platform_analysis_node)
    sub_workflow.add_node("app_agent", nodes.app_analysis_node)
    sub_workflow.add_node("correlation", nodes.correlation_node)
    sub_workflow.add_node("rca", nodes.rca_node)
    sub_workflow.set_entry_point("platform_agent")
    sub_workflow.add_edge("platform_agent", "app_agent")
    sub_workflow.add_edge("app_agent", "correlation")
    sub_workflow.add_edge("correlation", "rca")
    sub_workflow.add_edge("rca", END)
    app = sub_workflow.compile()
    
    initial_state: AgentState = {
        "incident_description": "App crashed",
        "uploaded_logs": ["test_uploads/syslog.log", "test_uploads/app.log"],
        "messages": [],
        "requested_logs": [],
        "triage_result": {},
        "platform_findings": [],
        "app_findings": [],
        "correlation_result": {},
        "analysis_results": {},
        "rca_report": "",
        "next_step": "analyze"
    }
    
    result = app.invoke(initial_state)
    
    print("Correlation Verdict:", result["correlation_result"].get("verdict"))
    print("RCA Report Length:", len(result["rca_report"]))
    
    if "Infrastructure Induced" in result["correlation_result"].get("verdict", ""):
        print("SUCCESS: Correctly identified Infra issue.")
    else:
        print(f"FAILURE: Verdict was {result['correlation_result'].get('verdict')}")

if __name__ == "__main__":
    test_missing_logs_workflow()
    test_analysis_workflow()
