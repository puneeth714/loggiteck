from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from app.graph.workflow import create_workflow
from app.graph.state import AgentState
import shutil
from pathlib import Path
import uuid

router = APIRouter()

# In-memory storage for graph state
graph_states: Dict[str, AgentState] = {}

UPLOAD_DIR = Path("../../data/uploads/investigation")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

class StartInvestigationRequest(BaseModel):
    description: str

class InvestigationResponse(BaseModel):
    session_id: str
    messages: List[dict]
    triage_result: Optional[Dict[str, Any]] = None
    next_step: str

@router.post("/start", response_model=InvestigationResponse)
async def start_investigation(
    description: str = Form(...),
    files: List[UploadFile] = File(None)
):
    session_id = str(uuid.uuid4())
    workflow = create_workflow()
    
    # Handle file uploads
    uploaded_logs = []
    if files:
        for file in files:
            file_path = UPLOAD_DIR / f"{session_id}_{file.filename}"
            with file_path.open("wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            uploaded_logs.append(str(file_path))
    
    initial_state: AgentState = {
        "incident_description": description,
        "messages": [],
        "requested_logs": [],
        "uploaded_logs": uploaded_logs,
        "triage_result": {},
        "platform_findings": [],
        "app_findings": [],
        "correlation_result": {},
        "analysis_results": {},
        "rca_report": "",
        "next_step": "triage"
    }
    
    # Run the workflow
    result = workflow.invoke(initial_state)
    
    # Store state
    graph_states[session_id] = result
    
    return InvestigationResponse(
        session_id=session_id,
        messages=result["messages"],
        triage_result=result.get("triage_result"),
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
        
        return {"status": "uploaded", "filename": file.filename}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{session_id}/analyze", response_model=InvestigationResponse)
async def trigger_analysis(session_id: str):
    if session_id not in graph_states:
        raise HTTPException(status_code=404, detail="Session not found")
    
    current_state = graph_states[session_id]
    
    # Manually construct a sub-workflow to resume from platform_agent
    from app.graph.nodes import GraphNodes
    from langgraph.graph import StateGraph, END
    
    nodes = GraphNodes()
    sub_workflow = StateGraph(AgentState)
    
    # Add nodes
    sub_workflow.add_node("platform_agent", nodes.platform_analysis_node)
    sub_workflow.add_node("app_agent", nodes.app_analysis_node)
    sub_workflow.add_node("correlation", nodes.correlation_node)
    sub_workflow.add_node("rca", nodes.rca_node)
    
    # Define edges
    sub_workflow.set_entry_point("platform_agent")
    sub_workflow.add_edge("platform_agent", "app_agent")
    sub_workflow.add_edge("app_agent", "correlation")
    sub_workflow.add_edge("correlation", "rca")
    sub_workflow.add_edge("rca", END)
    
    app = sub_workflow.compile()
    
    result = app.invoke(current_state)
    
    # Update state
    graph_states[session_id] = result
    
    return InvestigationResponse(
        session_id=session_id,
        messages=result["messages"],
        triage_result=result.get("triage_result"),
        next_step="end"
    )

class ChatRequest(BaseModel):
    message: str

@router.post("/{session_id}/chat", response_model=InvestigationResponse)
async def chat_with_agent(session_id: str, request: ChatRequest):
    if session_id not in graph_states:
        raise HTTPException(status_code=404, detail="Session not found")
    
    current_state = graph_states[session_id]
    
    # 1. Add user message to state (as dict to be consistent with nodes.py)
    user_msg_dict = {"role": "user", "content": request.message}
    
    # We need to manually append it to the current list effectively
    # because 'messages' in AgentState is annotated with operator.add
    # which works during graph execution, but here we are preparing the input.
    if "messages" not in current_state:
        current_state["messages"] = []
    
    # Check if we should append. If we pass the whole state to invoke, 
    # and the first node is triage, triage will see this message.
    current_state["messages"].append(user_msg_dict)
    
    # 2. Run the workflow again
    # The workflow handles routing. If triage sees the logs in this new message,
    # it will route to 'analyze' -> platform/app agents.
    workflow = create_workflow()
    
    # Note: invoke will run until END or recursion limit.
    result = workflow.invoke(current_state)
    
    # 3. Update state
    graph_states[session_id] = result
    
    # 4. Prepare response
    # Ensure all messages are dicts for the frontend
    final_messages = []
    for msg in result.get("messages", []):
        if isinstance(msg, dict):
            final_messages.append(msg)
        elif hasattr(msg, 'content'):
            final_messages.append({
                "role": "assistant" if msg.type == "ai" else "user",
                "content": msg.content,
                "type": getattr(msg, 'type', "text")
            })
        else:
            final_messages.append({"role": "unknown", "content": str(msg)})
            
    return InvestigationResponse(
        session_id=session_id,
        messages=final_messages,
        triage_result=result.get("triage_result"),
        next_step=result.get("next_step", "chat")
    )
