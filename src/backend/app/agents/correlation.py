from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI

class CorrelationEngine:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite")

    def correlate(self, platform_findings: str, app_findings: str):
        """
        Correlates findings from Platform and Application agents.
        """
        prompt = ChatPromptTemplate.from_template(
            """
            You are a Root Cause Analysis (RCA) Expert.
            
            Platform Agent Findings:
            {platform_findings}
            
            Application Agent Findings:
            {app_findings}
            
            Compare the findings based on timestamps and context. 
            Determine if there is a causal relationship (e.g., App crash caused by System OOM).
            Generate a concise RCA report.
            """
        )
        chain = prompt | self.llm | StrOutputParser()
        return chain.invoke({
            "platform_findings": platform_findings,
            "app_findings": app_findings
        })
