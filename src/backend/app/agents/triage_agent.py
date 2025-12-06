from typing import List, Dict, Any
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from app.rag.retrieval import RAGRetrieval
import os

class TriageAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite", temperature=0)
        self.rag = RAGRetrieval()
        
    def analyze_request(self, incident_description: str, uploaded_files: List[str], conversation_history: List[str] = []) -> Dict[str, Any]:
        """
        Analyzes the incident description and uploaded files to determine if we have enough info.
        """
        
        # Step 1: Check for vague description
        # Heuristic: < 5 words or generic keywords without specifics
        words = incident_description.split()
        is_vague = len(words) < 5 and not any(k in incident_description.lower() for k in ["error", "fail", "crash", "timeout", "latency", "500", "503", "404"])
        
        if is_vague:
            return self._generate_clarification_response(incident_description)

        # Step 2: Check for uploaded files OR pasted logs
        has_pasted_logs = False
        if conversation_history:
             # Check the last user message for log-like content
             last_msg = conversation_history[-1]
             if self._is_log_content(last_msg):
                 has_pasted_logs = True

        if not uploaded_files and not has_pasted_logs:
            return self._generate_missing_logs_response(incident_description)
            
        # If we have logs (uploaded or pasted), we are ready.
        return {
            "status": "ready_for_analysis",
            "missing_info": None,
            "commands": []
        }

    def _is_log_content(self, text: str) -> bool:
        """
        Simple heuristic to check if text looks like a log dump.
        """
        # Indicators: multiple lines, timestamps, keywords
        lines = text.split('\n')
        if len(lines) < 3: return False
        
        keywords = ["Error", "Exception", "INFO", "WARN", "DEBUG", "FATAL", "Traceback", "at java.", "at org.", "referer", "user-agent"]
        keyword_count = sum(1 for k in keywords if k.lower() in text.lower())
        
        # If it has > 10 lines or > 2 keywords, assume it's a log
        if len(lines) > 10: return True
        if keyword_count >= 2: return True
        
        return False

    def _generate_clarification_response(self, description: str) -> Dict[str, Any]:
        """
        Generates clarifying questions for vague descriptions.
        """
        prompt = f"""
        You are a Senior SRE. The user provided a very vague incident description: "{description}".
        
        Your goal is to ask 2-3 clarifying questions to narrow down the issue before we start digging.
        
        Examples:
        - "Is the issue intermittent or constant?"
        - "Are you seeing any specific error codes (500, 503)?"
        - "Which service or page is affected?"
        
        Provide a helpful, polite response asking for these details.
        """
        
        response = self.llm.invoke([HumanMessage(content=prompt)])
        
        return {
            "status": "needs_clarification",
            "response_text": response.content,
            "rag_context": ""
        }


    def _generate_missing_logs_response(self, description: str) -> Dict[str, Any]:
        """
        Generates the specific commands needed based on the user's description.
        """
        
        # Query RAG for context
        rag_context = self.rag.query(description)
        
        prompt = f"""
        You are a Senior Site Reliability Engineer.
        The user has reported an incident but has NOT uploaded any logs.
        
        Incident Description: "{description}"
        
        Relevant Documentation Context (from Knowledge Base):
        "{rag_context}"
        
        Your goal is to:
        1. Identify the likely component (e.g., Kubernetes, Database, Network, Application).
        2. Generate the EXACT Linux/K8s commands the user needs to run to collect the relevant logs.
        3. Be specific. Include timestamps if the user mentioned a time, otherwise default to "1 hour ago".
        4. Use the provided documentation context to refine your command suggestions if applicable.
        
        Output format should be a JSON object with:
        - "component": The identified component.
        - "commands": A list of command strings.
        - "explanation": A brief explanation of why these logs are needed.
        """
        
        response = self.llm.invoke([HumanMessage(content=prompt)])
        # Note: In a real app, we'd want to enforce JSON output more strictly or use a structured output parser.
        # For this hackathon, we'll rely on the LLM's ability to follow instructions or do a simple parse.
        
        # Let's assume the LLM returns a valid JSON string or we might need to parse it.
        # To be safe for now, let's just return the raw content and let the frontend handle it or refine it.
        # Actually, let's try to get structured output if possible, but for now text is fine.
        
        return {
            "status": "missing_logs",
            "response_text": response.content,
            "rag_context": rag_context
        }
