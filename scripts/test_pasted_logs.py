import sys
import os
from pathlib import Path

# Add src/backend directory to sys.path
backend_path = Path(__file__).parent.parent / "src" / "backend"
sys.path.insert(0, str(backend_path))

from app.graph.workflow import create_workflow
from app.graph.state import AgentState

def test_pasted_logs_workflow():
    print("Testing Pasted Logs Workflow...")
    workflow = create_workflow()
    
    # Simulate a user pasting logs in the chat
    log_snippet = """
    2023-10-27 10:00:00 ERROR Postgres: fatal error: role "admin" does not exist
    2023-10-27 10:00:01 FATAL Manager: System shutdown initiated
    """
    
    initial_state: AgentState = {
        "incident_description": "Database is down",
        "messages": [
            {"role": "user", "content": "Here are the logs:"},
            {"role": "user", "content": log_snippet}
        ],
        "requested_logs": [],
        "uploaded_logs": [], # Empty!
        "triage_result": {},
        "platform_findings": [],
        "app_findings": [],
        "correlation_result": {},
        "analysis_results": {},
        "rca_report": "",
        "next_step": "triage",
        "log_text_content": ""
    }
    
    print("Invoking workflow with pasted logs (no files)...")
    result = workflow.invoke(initial_state)
    
    print("\n--- Result ---")
    print(f"Next Step: {result.get('next_step')}")
    print(f"Log Text Captured: {len(result.get('log_text_content', ''))} chars")
    
    # Check Triage Logic
    if result.get("next_step") == "end" or result.get("next_step") == "rca":
        print("SUCCESS: Workflow proceeded to analysis/RCA.")
    elif result.get("next_step") == "wait_for_user":
        print("FAILURE: Workflow stalled asking for user input.")
        print("Bot Message:", result["messages"][-1])
        return

    # Check RCA Report
    rca_report = result.get("rca_report", "")
    print(f"RCA Report Length: {len(rca_report)}")
    
    if len(rca_report) > 100:
        print("SUCCESS: RCA Report generated.")
    else:
        print("FAILURE: RCA Report is empty or too short.")
        print(result["messages"][-1])

if __name__ == "__main__":
    test_pasted_logs_workflow()
