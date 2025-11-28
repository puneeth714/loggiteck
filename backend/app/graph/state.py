from typing import TypedDict, Annotated, List, Union
import operator

class AgentState(TypedDict):
    incident_description: str
    messages: Annotated[List[dict], operator.add]
    requested_logs: List[str]
    uploaded_logs: List[str]
    analysis_results: dict
    rca_report: str
    next_step: str
