from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.agents.platform_agent import PlatformAgent
from app.agents.app_agent import ApplicationAgent
from app.agents.correlation import CorrelationEngine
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
        app_agent = ApplicationAgent()
        correlation_engine = CorrelationEngine()

        # Run analysis
        platform_findings = platform_agent.parse_syslog(request.platform_log_path)
        app_findings = app_agent.parse_app_log(request.app_log_path)
        
        # Correlate
        rca_report = correlation_engine.correlate(platform_findings, app_findings)

        return AnalysisResponse(
            platform_analysis=platform_findings,
            app_analysis=app_findings,
            rca_report=rca_report
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
