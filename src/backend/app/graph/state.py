from typing import TypedDict, Annotated, List, Union, Dict, Any
import operator

class AgentState(TypedDict):
    incident_description: str
    messages: Annotated[List[dict], operator.add]
    requested_logs: List[str]
    uploaded_logs: List[str]
    
    # New fields for agentic workflow
    triage_result: Dict[str, Any]
    log_text_content: str # Captured from chat messages
    platform_findings: List[Dict[str, Any]]
    app_findings: List[Dict[str, Any]]
    correlation_result: Dict[str, Any]
    
    analysis_results: dict # Keeping for backward compatibility or general storage
    rca_report: str
    next_step: str
