from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import List, Dict, Any
from app.graph.workflow import create_workflow
from app.graph.state import AgentState
import shutil
from pathlib import Path
import uuid

router = APIRouter()

# In-memory storage for graph state (for demo purposes)
# In production, use LangGraph Checkpointer with a DB
graph_instances: Dict[str, Any] = {}
graph_states: Dict[str, AgentState] = {}

UPLOAD_DIR = Path("uploads/investigation")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

class StartInvestigationRequest(BaseModel):
    description: str

class InvestigationResponse(BaseModel):
    session_id: str
    messages: List[dict]
    requested_logs: List[str] = []
    next_step: str

@router.post("/start", response_model=InvestigationResponse)
async def start_investigation(request: StartInvestigationRequest):
    session_id = str(uuid.uuid4())
    workflow = create_workflow()
    
    initial_state: AgentState = {
        "incident_description": request.description,
        "messages": [],
        "requested_logs": [],
        "uploaded_logs": [],
        "analysis_results": {},
        "rca_report": "",
        "next_step": "planner"
    }
    
    # Run the planner node
    # Note: LangGraph invoke runs until it hits an interrupt or end.
    # Here we are manually invoking nodes for finer control in this stateless demo
    # or we can use the compiled graph.
    
    # For this demo, we'll use the graph instance but we need to handle the "wait" state.
    # Let's run the planner node directly via the graph.
    
    result = workflow.invoke(initial_state)
    
    # Store state
    graph_states[session_id] = result
    
    return InvestigationResponse(
        session_id=session_id,
        messages=result["messages"],
        requested_logs=result.get("requested_logs", []),
        next_step=result.get("next_step", "unknown")
    )

@router.post("/{session_id}/upload")
async def upload_investigation_log(session_id: str, file: UploadFile = File(...)):
    if session_id not in graph_states:
        raise HTTPException(status_code=404, detail="Session not found")
        
    try:
        file_path = UPLOAD_DIR / f"{session_id}_{file.filename}"
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Update state
        current_state = graph_states[session_id]
        if "uploaded_logs" not in current_state:
            current_state["uploaded_logs"] = []
        current_state["uploaded_logs"].append(str(file_path))
        
        # Check if we should proceed to analysis
        # For simplicity, if we have at least one log, we can trigger analysis manually
        
        return {"status": "uploaded", "filename": file.filename}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{session_id}/analyze", response_model=InvestigationResponse)
async def trigger_analysis(session_id: str):
    if session_id not in graph_states:
        raise HTTPException(status_code=404, detail="Session not found")
    
    current_state = graph_states[session_id]
    workflow = create_workflow()
    
    # We need to manually force the transition from "wait_for_logs" to "analyzer"
    # In a full LangGraph setup with checkpointers, we would resume.
    # Here we will just invoke the analyzer node logic by passing the state.
    
    # However, workflow.invoke() starts from entry point.
    # We can create a partial workflow or just invoke the nodes directly if we imported them.
    # But to keep it clean with LangGraph, let's assume we can resume.
    
    # Hack for demo: Re-create workflow with "analyzer" as entry point for this phase
    from app.graph.nodes import GraphNodes
    from langgraph.graph import StateGraph, END
    
    nodes = GraphNodes()
    sub_workflow = StateGraph(AgentState)
    sub_workflow.add_node("analyzer", nodes.analyzer_node)
    sub_workflow.add_node("rca", nodes.rca_node)
    sub_workflow.set_entry_point("analyzer")
    sub_workflow.add_edge("analyzer", "rca")
    sub_workflow.add_edge("rca", END)
    app = sub_workflow.compile()
    
    result = app.invoke(current_state)
    
    # Update state
    graph_states[session_id] = result
    
    return InvestigationResponse(
        session_id=session_id,
        messages=result["messages"],
        next_step="end"
    )
