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
            "messages": [{"role": "assistant", "content": f"Platform Agent found {len(findings)} issues."}]
        }

    def app_analysis_node(self, state: AgentState):
        """
        App Agent: Scans application logs.
        """
        uploaded_logs = state.get("uploaded_logs", [])
        findings = self.app_agent.analyze_logs(uploaded_logs)
        
        return {
            "app_findings": findings,
            "messages": [{"role": "assistant", "content": f"App Agent found {len(findings)} issues."}]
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
            "messages": [{"role": "assistant", "content": f"Correlation complete. Verdict: {result['verdict']}"}]
        }

    def rca_node(self, state: AgentState) -> AgentState:
        """
        Final RCA Report Generation with RAG-enhanced recommendations.
        Now stricter - requires actual log analysis before providing conclusions.
        """
        # Check if we have actual analyzed logs
        platform_findings = state.get("platform_findings", [])
        app_findings = state.get("app_findings", [])
        correlation_result = state.get("correlation_result", {})
        
        # STRICT CHECK: If no logs were actually analyzed, refuse to provide RCA
        if not platform_findings and not app_findings:
            conservative_message = {
                "role": "assistant",
                "content": """⚠️ **Insufficient Evidence for Root Cause Analysis**

I cannot provide a definitive root cause analysis without examining actual log files. 

**What I need:**
- Platform/System logs (syslog, journalctl, dmesg)
- Application logs (debug.log, service logs)

**Why this is important:**
Root cause analysis requires concrete evidence from logs, not speculation. Without analyzing actual log data, any conclusion would be unreliable and could lead you in the wrong direction.

Please upload the requested log files so I can perform a thorough analysis."""
            }
            state["messages"].append(conservative_message)
            state["rca_report"] = "RCA deferred - awaiting log files for analysis"
            state["next_step"] = "end"
            return state
        
        # If we have findings, proceed with RCA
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
        
        Provide a comprehensive RCA report in markdown format with:
        1. **Root Cause Summary** (2-3 sentences)
        2. **Evidence** (specific log entries that led to this conclusion)
        3. **Recommended Actions** (step-by-step fix)
        4. **Confidence Level** (High/Medium/Low based on evidence quality)
        
        Be precise and cite specific evidence. If confidence is not high, explicitly state assumptions.
        """
        
        response = self.llm.invoke([HumanMessage(content=prompt)])
        
        state["rca_report"] = response.content
        state["messages"].append({
            "role": "assistant", 
            "content": f"## 📊 Root Cause Analysis Report\n\n{response.content}"
        })
        state["next_step"] = "end"
        
        return state


