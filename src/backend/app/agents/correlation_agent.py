from typing import List, Dict, Any
from datetime import datetime, timedelta
import dateutil.parser

class CorrelationAgent:
    def __init__(self):
        pass

    def correlate(self, platform_findings: List[Dict], app_findings: List[Dict]) -> Dict[str, Any]:
        """
        Correlates findings using timestamp analysis.
        """
        
        has_platform_errors = len(platform_findings) > 0
        has_app_errors = len(app_findings) > 0
        
        verdict = ""
        explanation = ""
        scenario = ""
        
        # Time-based correlation check
        correlated_events = []
        if has_platform_errors and has_app_errors:
            correlated_events = self._find_time_correlations(platform_findings, app_findings)
        
        if correlated_events:
            # Strong evidence of causality
            verdict = "Infrastructure Induced Application Failure"
            explanation = f"Found {len(correlated_events)} instances where a platform error was immediately followed by an application error (within 5 minutes). This strongly suggests the infrastructure issue is the root cause."
            scenario = "A (Correlated)"
            
        elif has_platform_errors and has_app_errors:
            # Both exist but not time-correlated (or timestamps missing)
            verdict = "Concurrent Infrastructure and Application Issues"
            explanation = "Both platform and application errors were detected, but they do not appear to be strictly time-correlated. They may be independent issues."
            scenario = "A (Unrelated)"
            
        elif has_app_errors and not has_platform_errors:
            # Scenario B: Code Logic Failure
            verdict = "Application Logic Issue"
            explanation = "Application errors were found, but the platform logs are healthy. This indicates a bug or configuration issue within the application itself."
            scenario = "B"
            
        elif has_platform_errors and not has_app_errors:
            # Scenario C: Silent Platform Killer
            verdict = "Resource Exhaustion / Platform Bottleneck"
            explanation = "The platform is reporting critical errors, but the application hasn't logged an explicit crash yet. This may be causing silent failures or slowness."
            scenario = "C"
            
        else:
            # Scenario D: The Ghost (Handled by RCA loop, but good to have here)
            verdict = "No Obvious Errors Found"
            explanation = "Both platform and application logs appear healthy. No critical errors or exceptions matched our patterns."
            scenario = "D"
            
        return {
            "verdict": verdict,
            "explanation": explanation,
            "scenario": scenario,
            "evidence": {
                "platform": platform_findings[:5],
                "app": app_findings[:5],
                "correlated": correlated_events[:3]
            }
        }

    def _find_time_correlations(self, platform_findings: List[Dict], app_findings: List[Dict], window_seconds: int = 300) -> List[Dict]:
        """
        Finds pairs of (Platform Error -> App Error) within window_seconds.
        """
        correlations = []
        
        for p_err in platform_findings:
            p_ts_str = p_err.get("timestamp")
            if p_ts_str == "Unknown Time": continue
            
            try:
                p_ts = dateutil.parser.parse(p_ts_str)
            except: continue
            
            for a_err in app_findings:
                a_ts_str = a_err.get("timestamp")
                if a_ts_str == "Unknown Time": continue
                
                try:
                    a_ts = dateutil.parser.parse(a_ts_str)
                except: continue
                
                # Check if App error happened AFTER Platform error, but within window
                delta = (a_ts - p_ts).total_seconds()
                if 0 <= delta <= window_seconds:
                    correlations.append({
                        "platform_error": p_err["content"],
                        "app_error": a_err["content"],
                        "time_gap_seconds": delta
                    })
                    
        return correlations

