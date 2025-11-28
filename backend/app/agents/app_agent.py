from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI

class ApplicationAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite")

    def analyze_logs(self, log_content: str):
        """
        Analyzes application logs for specific failure codes.
        """
        prompt = ChatPromptTemplate.from_template(
            """
            You are an Application Domain Expert (IMS/EPC). Analyze the following application logs.
            Identify specific failure codes (e.g., SIP 5xx errors, Timeouts, Java Exceptions).
            
            Logs:
            {logs}
            
            Return a structured summary of findings with timestamps if available.
            """
        )
        chain = prompt | self.llm | StrOutputParser()
        return chain.invoke({"logs": log_content[:10000]})

    def parse_app_log(self, file_path: str):
        with open(file_path, 'r') as f:
            content = f.read()
        return self.analyze_logs(content)
