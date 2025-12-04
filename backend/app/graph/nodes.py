from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
from langchain_core.messages import HumanMessage
from app.graph.state import AgentState
from app.rag.retrieval import RAGRetrieval

# Import new agents
from app.agents.triage_agent import TriageAgent
from app.agents.platform_agent import PlatformAgent
from app.agents.app_agent import AppAgent
from app.agents.correlation_agent import CorrelationAgent

class GraphNodes:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite")
        self.rag = RAGRetrieval()
        
        # Initialize Agents
        self.triage_agent = TriageAgent()
        self.platform_agent = PlatformAgent()
        self.app_agent = AppAgent()
        self.correlation_agent = CorrelationAgent()

    def triage_node(self, state: AgentState):
        """
        Triage Agent: Checks if we have enough info or need to ask for logs.
        """
        description = state.get("incident_description", "")
        uploaded_logs = state.get("uploaded_logs", [])
        
        result = self.triage_agent.analyze_request(description, uploaded_logs)
        
        messages = []
        next_step = "analyze"
        
        if result.get("status") == "missing_logs":
            # If logs are missing, we ask the user and stop.
            response_text = result.get("response_text", "Please upload logs.")
            messages.append({"role": "assistant", "content": response_text})
            next_step = "wait_for_user"
        else:
            messages.append({"role": "assistant", "content": "Logs received. Starting analysis..."})
            
        return {
            "triage_result": result,
            "messages": messages,
            "next_step": next_step
        }

    def platform_analysis_node(self, state: AgentState):
        """
        Platform Agent: Scans system logs.
        """
        uploaded_logs = state.get("uploaded_logs", [])
        findings = self.platform_agent.analyze_logs(uploaded_logs)
        
        return {
            "platform_findings": findings,
            "messages": [{"role": "assistant", "content": f"Platform Agent found {len(findings)} issues.", "type": "system_log"}]
        }

    def app_analysis_node(self, state: AgentState):
        """
        App Agent: Scans application logs.
        """
        uploaded_logs = state.get("uploaded_logs", [])
        findings = self.app_agent.analyze_logs(uploaded_logs)
        
        return {
            "app_findings": findings,
            "messages": [{"role": "assistant", "content": f"App Agent found {len(findings)} issues.", "type": "system_log"}]
        }

    def correlation_node(self, state: AgentState):
        """
        Correlation Agent: Compares findings and determines verdict.
        """
        platform_findings = state.get("platform_findings", [])
        app_findings = state.get("app_findings", [])
        
        result = self.correlation_agent.correlate(platform_findings, app_findings)
        
        return {
            "correlation_result": result,
            "messages": [{"role": "assistant", "content": f"Correlation complete. Verdict: {result['verdict']}", "type": "system_log"}]
        }

    def rca_node(self, state: AgentState) -> AgentState:
        """
        Final RCA Report Generation with RAG-enhanced recommendations.
        Now stricter - requires actual log analysis before providing conclusions.
        """
        # Check if we have actual analyzed logs
        platform_findings = state.get("platform_findings", [])
        app_findings = state.get("app_findings", [])
        uploaded_logs = state.get("uploaded_logs", [])
        
        # Scenario 1: No logs uploaded at all (Should be caught by Triage, but safety net)
        if not uploaded_logs:
             conservative_message = {
                "role": "assistant",
                "content": """⚠️ **Insufficient Evidence for Root Cause Analysis**

I cannot provide a definitive root cause analysis without examining actual log files. 

**What I need:**
- Platform/System logs (syslog, journalctl, dmesg)
- Application logs (debug.log, service logs)

Please upload the requested log files so I can perform a thorough analysis."""
            }
             state["messages"].append(conservative_message)
             state["rca_report"] = "RCA deferred - awaiting log files"
             state["next_step"] = "end"
             return state

        # Scenario 2: Partial Findings (One side has errors, other is clean)
        # This suggests we are missing the "link" or need more context.
        has_platform = len(platform_findings) > 0
        has_app = len(app_findings) > 0
        
        if (has_app and not has_platform) or (has_platform and not has_app):
            # Determine what's missing
            missing_side = "System/Platform logs" if has_app else "Application logs"
            found_side = "Application logs" if has_app else "System logs"
            
            prompt = f"""
            You are a Senior SRE. 
            We found errors in the {found_side}, but the {missing_side} appear clean (or are missing).
            
            Findings ({found_side}):
            {str(app_findings[:2] if has_app else platform_findings[:2])}
            
            We cannot conclude the Root Cause yet because we lack correlation.
            
            Write a response to the user:
            1. Summarize what we found in the {found_side}.
            2. Explain that the {missing_side} are clean/missing, which is suspicious.
            3. Request specific additional logs (e.g., Load Balancer, Database, or the missing side) to bridge the gap.
            """
            
            response = self.llm.invoke([HumanMessage(content=prompt)])
            
            state["messages"].append({
                "role": "assistant",
                "content": response.content
            })
            state["rca_report"] = "Inconclusive - Partial Evidence"
            state["next_step"] = "end"
            return state

        # Scenario 3: Logs uploaded but NO findings (Clean Logs)


        # Scenario 2: Logs uploaded but NO findings (Clean Logs)
        if not platform_findings and not app_findings:
            # Query RAG for what else to look for
            incident = state.get("incident_description", "")
            rag_context = self.rag.query(f"troubleshooting {incident} no errors in logs")
            
            prompt = f"""
            You are a Senior SRE. The user reported an incident: "{incident}".
            They uploaded {len(uploaded_logs)} log files, but our automated analysis found **0 critical errors**.
            
            Based on the incident description and the following documentation context, what should we check next?
            
            Context:
            {rag_context}
            
            Provide a helpful response that:
            1. Acknowledges the logs appear healthy.
            2. Suggests 2-3 specific alternative log files or metrics to check.
            3. Asks a clarifying question about the symptoms.
            """
            
            response = self.llm.invoke([HumanMessage(content=prompt)])
            
            state["messages"].append({
                "role": "assistant",
                "content": response.content
            })
            state["rca_report"] = "Inconclusive - Healthy Logs"
            state["next_step"] = "end" # Effectively waiting for user follow-up
            return state
        
        # Scenario 3: Findings exist - Proceed to RCA

        incident = state.get("incident_description", "Unknown incident")
        verdict = correlation_result.get("verdict", "Analysis incomplete")
        explanation = correlation_result.get("explanation", "")
        
        # Query RAG for relevant solutions
        rag_context = self.rag.query(f"{incident} {verdict}")
        
        prompt = f"""
        You are a Senior SRE providing a Root Cause Analysis report.
        
        **Incident:** {incident}
        
        **Evidence Analyzed:**
        - Platform Findings: {len(platform_findings)} entries
        - Application Findings: {len(app_findings)} entries
        
        **Correlation Verdict:** {verdict}
        **Explanation:** {explanation}
        
        **Documentation Context:**
        {rag_context}
        
        Provide a comprehensive RCA report in markdown format.
        
        **STRICT OUTPUT FORMAT:**
        
        # 🚨 Root Cause Analysis: [Short Title]
        
        **Verdict:** {verdict}
        
        **Summary:**
        [2-3 sentences explaining the root cause]
        
        **Evidence:**
        - `[Log File]:[Line Number]`: `[Log Content]`
        - `[Log File]:[Line Number]`: `[Log Content]`
        
        **Recommended Fix:**
        1. [Actionable Step 1]
        2. [Actionable Step 2]
        
        **Confidence:** [High/Medium/Low]
        """
        
        response = self.llm.invoke([HumanMessage(content=prompt)])
        
        state["rca_report"] = response.content
        state["messages"].append({
            "role": "assistant", 
            "content": f"## 📊 Root Cause Analysis Report\n\n{response.content}"
        })
        state["next_step"] = "end"
        
        return state


