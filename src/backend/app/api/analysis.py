from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.agents.platform_agent import PlatformAgent
from app.agents.app_agent import AppAgent
from app.agents.correlation_agent import CorrelationAgent
from pathlib import Path

router = APIRouter()

class AnalysisRequest(BaseModel):
    platform_log_path: str
    app_log_path: str

class AnalysisResponse(BaseModel):
    platform_analysis: str
    app_analysis: str
    rca_report: str

@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_logs(request: AnalysisRequest):
    try:
        # Validate files exist
        if not Path(request.platform_log_path).exists():
             raise HTTPException(status_code=404, detail=f"Platform log not found: {request.platform_log_path}")
        if not Path(request.app_log_path).exists():
             raise HTTPException(status_code=404, detail=f"App log not found: {request.app_log_path}")

        # Initialize agents
        platform_agent = PlatformAgent()
        app_agent = AppAgent()
        correlation_agent = CorrelationAgent()

        # Run analysis
        platform_findings = platform_agent.analyze_logs([request.platform_log_path])
        app_findings = app_agent.analyze_logs([request.app_log_path])
        
        # Correlate
        correlation_result = correlation_agent.correlate(platform_findings, app_findings)
        rca_report = f"{correlation_result['verdict']}\n\n{correlation_result['explanation']}"

        return AnalysisResponse(
            platform_analysis=str(platform_findings),
            app_analysis=str(app_findings),
            rca_report=rca_report
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
