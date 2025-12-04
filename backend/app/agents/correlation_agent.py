from typing import List, Dict, Any

class CorrelationAgent:
    def __init__(self):
        pass

    def correlate(self, platform_findings: List[Dict], app_findings: List[Dict]) -> Dict[str, Any]:
        """
        Correlates findings to determine the root cause verdict.
        """
        
        has_platform_errors = len(platform_findings) > 0
        has_app_errors = len(app_findings) > 0
        
        verdict = ""
        explanation = ""
        scenario = ""
        
        if has_platform_errors and has_app_errors:
            # Scenario A: Cascading Failure (Simplified logic for now)
            # In a real implementation, we would compare timestamps strictly.
            verdict = "Infrastructure Induced Application Failure"
            explanation = "Critical infrastructure errors were detected alongside application failures. It is highly likely the platform issue caused the app crash."
            scenario = "A"
            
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
            # Scenario D: The Ghost
            verdict = "No Obvious Errors Found"
            explanation = "Both platform and application logs appear healthy in the provided snippets. This might be an external network issue or a configuration mismatch that doesn't generate error logs."
            scenario = "D"
            
        return {
            "verdict": verdict,
            "explanation": explanation,
            "scenario": scenario,
            "evidence": {
                "platform": platform_findings[:3], # Top 3
                "app": app_findings[:3] # Top 3
            }
        }
