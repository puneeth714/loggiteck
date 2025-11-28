from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
from app.graph.state import AgentState
from app.rag.retrieval import RAGRetrieval

class GraphNodes:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite")
        self.rag = RAGRetrieval()

    def planner_node(self, state: AgentState):
        """
        Analyzes the incident description and decides what logs are needed.
        """
        description = state["incident_description"]
        
        # Query RAG for similar past incidents or troubleshooting guides
        rag_context = self.rag.query(f"Troubleshooting guide for: {description}")
        
        prompt = ChatPromptTemplate.from_template(
            """
            You are a Senior Site Reliability Engineer (SRE).
            
            Incident Description: {description}
            
            Relevant Documentation/Past Incidents:
            {context}
            
            Based on the above, what specific log files or metrics should be checked to investigate this issue?
            Return a JSON list of required log files (e.g., ["syslog", "ims_app.log", "k8s_events"]).
            """
        )
        
        chain = prompt | self.llm | JsonOutputParser()
        required_logs = chain.invoke({"description": description, "context": rag_context})
        
        return {
            "requested_logs": required_logs,
            "messages": [{"role": "assistant", "content": f"I've analyzed the incident. Based on the symptoms, I need the following logs: {', '.join(required_logs)}. Please upload them in the Data Ingestion panel."}],
            "next_step": "wait_for_logs"
        }

    def analyzer_node(self, state: AgentState):
        """
        Analyzes the uploaded logs using grep and pattern matching.
        """
        from app.services.log_analysis import LogAnalyzer
        
        uploaded_logs = state.get("uploaded_logs", [])
        if not uploaded_logs:
            return {"messages": [{"role": "assistant", "content": "No logs uploaded yet."}]}

        # Analyze each log file
        analysis_results = []
        
        for log_path in uploaded_logs:
            # Perform comprehensive log analysis
            log_analysis = LogAnalyzer.analyze_log_file(log_path)
            
            if "error" in log_analysis:
                analysis_results.append(f"Error analyzing {log_analysis.get('filename', log_path)}: {log_analysis['error']}")
                continue
            
            # Format analysis for this log
            log_summary = f"\n### Analysis of {log_analysis['filename']}\n"
            log_summary += f"- File size: {log_analysis['size_bytes']} bytes\n"
            log_summary += f"- Total error matches: {log_analysis['total_error_matches']}\n\n"
            
            # Add error patterns found
            if log_analysis['error_patterns']:
                log_summary += "**Error Patterns Found:**\n"
                for pattern, matches in log_analysis['error_patterns'].items():
                    log_summary += f"\n- Pattern '{pattern}': {len(matches)} matches\n"
                    # Show first few matches
                    for match in matches[:3]:
                        log_summary += f"  - {match}\n"
            
            # Add tail of log
            log_summary += f"\n**Recent Log Entries:**\n```\n{log_analysis['tail'][:500]}...\n```\n"
            
            analysis_results.append(log_summary)
        
        # Combine all analysis
        combined_analysis = "\n\n".join(analysis_results)
        
        # Use LLM to interpret the findings
        prompt = ChatPromptTemplate.from_template(
            """You are a Log Analysis Expert.
            
            Incident Description: {description}
            
            Log Analysis Results:
            {analysis}
            
            Based on the error patterns and log entries above, provide:
            1. Key findings and anomalies
            2. Potential root causes
            3. Timeline of events (if discernible)
            4. Correlation between different logs
            """
        )
        
        chain = prompt | self.llm | StrOutputParser()
        interpretation = chain.invoke({
            "description": state["incident_description"],
            "analysis": combined_analysis
        })
        
        return {
            "analysis_results": {
                "raw_analysis": combined_analysis,
                "interpretation": interpretation
            },
            "messages": [{
                "role": "assistant",
                "content": f"Log analysis complete. Found {sum(1 for r in analysis_results if 'Error analyzing' not in r)} analyzable logs. Generating RCA report..."
            }],
            "next_step": "generate_rca"
        }

    def rca_node(self, state: AgentState):
        """
        Generates the final RCA report.
        """
        analysis_results = state.get("analysis_results", {})
        interpretation = analysis_results.get("interpretation", "No analysis available")
        raw_analysis = analysis_results.get("raw_analysis", "")
        
        prompt = ChatPromptTemplate.from_template(
            """You are a Principal Engineer. Generate a formal Root Cause Analysis (RCA) report.
            
            Incident Description:
            {description}
            
            Log Analysis Interpretation:
            {interpretation}
            
            Format the report with:
            1. Executive Summary
            2. Root Cause
            3. Timeline of Events
            4. Recommended Remediation Steps
            5. Prevention Measures
            """
        )
        
        chain = prompt | self.llm | StrOutputParser()
        rca_report = chain.invoke({
            "description": state["incident_description"],
            "interpretation": interpretation
        })
        
        return {
            "rca_report": rca_report,
            "messages": [{"role": "assistant", "content": f"RCA Report Generated:\n\n{rca_report}"}],
            "next_step": "end"
        }
