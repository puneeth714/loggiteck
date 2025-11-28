from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
import pandas as pd
import re

class PlatformAgent:
    def __init__(self):
        # Initialize LLM (assuming API key is set in env)
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite")

    def analyze_logs(self, log_content: str):
        """
        Analyzes system logs for issues like OOM, network flaps, etc.
        """
        prompt = ChatPromptTemplate.from_template(
            """
            You are a Platform Infrastructure Expert. Analyze the following system logs.
            Identify any critical issues such as Out of Memory (OOM) kills, network interface flaps, 
            high CPU/Memory usage, or disk I/O errors.
            
            Logs:
            {logs}
            
            Return a structured summary of findings with timestamps if available.
            """
        )
        chain = prompt | self.llm | StrOutputParser()
        return chain.invoke({"logs": log_content[:10000]}) # Limit context for now

    def parse_syslog(self, file_path: str):
        # Basic parsing logic (can be enhanced)
        with open(file_path, 'r') as f:
            content = f.read()
        return self.analyze_logs(content)
