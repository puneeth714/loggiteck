import os
import re
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
import dateutil.parser
from langchain_core.messages import HumanMessage

class AppAgent:
    def __init__(self, llm=None):
        self.llm = llm
        # Regex patterns for application errors
        self.default_patterns = [
            (r"(Exception|Error|Fatal|Critical): (.+)", "Exception/Error"),
            (r"Caused by: (.+)", "Root Cause Exception"),
            (r"HTTP\/1\.\d\" (5\d{2})", "HTTP 5xx Error"),
            (r"HTTP\/1\.\d\" (403|401)", "HTTP Auth Error"),
            (r"\[ERROR\] (.+)", "Log Level ERROR"),
            (r"\[FATAL\] (.+)", "Log Level FATAL")
        ]
        
        # Timestamp patterns (Common app log formats)
        self.ts_patterns = [
            r"^\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\]", # [YYYY-MM-DD HH:MM:SS]
            r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3})", # YYYY-MM-DD HH:MM:SS,mmm (Log4j)
            r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})" # ISO8601
        ]

    def analyze_logs(self, file_paths: List[str], log_text: str = "", incident_description: str = "") -> List[Dict[str, Any]]:
        """
        Scans application logs.
        Uses AI to generate dynamic search patterns based on the incident.
        Falls back to AI raw chunk analysis if results are empty.
        """
        findings = []
        
        # 1. Get Dynamic Patterns
        dynamic_patterns = self._get_search_patterns(incident_description) if self.llm and incident_description else []
        patterns_to_use = dynamic_patterns + self.default_patterns

        # 2. Gather Content
        fields_to_scan = []
        # Analyze files
        for file_path in file_paths:
            # Heuristic: if NOT system log, treat as app log
            if not any(x in file_path.lower() for x in ["sys", "journal", "message", "kubelet", "dmesg"]):
                try:
                    with open(file_path, 'r') as f:
                        content = f.read()
                        fields_to_scan.append({"content": content, "source": f"File: {os.path.basename(file_path)}"})
                except Exception as e:
                    print(f"Error reading {file_path}: {e}")

        # Analyze pasted text
        if log_text:
             fields_to_scan.append({"content": log_text, "source": "Pasted Log Text"})
        
        # 3. Perform Scan 
        for item in fields_to_scan:
            findings.extend(self._scan_content(item["content"], item["source"], patterns_to_use))
            
        # 4. Fallback: Full Analysis
        if not findings and fields_to_scan and self.llm:
            target = fields_to_scan[0]
            fallback_finding = self._analyze_raw_chunk(target["content"], target["source"], incident_description)
            if fallback_finding:
                findings.append(fallback_finding)
                
        return findings

    def _get_search_patterns(self, incident: str) -> List[tuple]:
        """
        Asks LLM for relevant regex keywords based on the incident.
        """
        try:
            prompt = f"""
            You are a Senior SRE.
            Incident: "{incident}"
            
            Identify 3-5 specific regex keywords or simple patterns to search for in application logs (Java, Python, Node.js traces) that would explain this incident.
            Target specific exceptions (e.g. "NullPointer", "ConnectionTimeout") or error messages related to the description.
            
            Format: JSON list of strings.
            Example: ["BrokenPipeError", "SerializationException", "502 Bad Gateway"]
            """
            response = self.llm.invoke([HumanMessage(content=prompt)])
            keywords = json.loads(response.content.strip().replace("```json", "").replace("```", ""))
            
            return [(re.escape(k), f"AI Match: {k}") for k in keywords if isinstance(k, str)]
        except Exception as e:
            print(f"Error generating patterns: {e}")
            return []

    def _analyze_raw_chunk(self, content: str, source: str, incident: str) -> Optional[Dict[str, Any]]:
        """
        Sends the tail of the log to the LLM for unstructured analysis.
        """
        try:
            # Take last 2000 chars approx
            chunk = content[-2000:]
            
            prompt = f"""
            You are analyzing an application log file for a specific incident.
            Incident: "{incident}"
            
            I searched for specific keywords but found nothing.
            Here is the end of the log file. 
            Do you see ANY stack traces, critical errors, or logical failures?
            
            Log Chunk:
            {chunk}
            
            If yes, output a SHORT summary of the error locally found in this chunk.
            If no, output "False".
            """
            response = self.llm.invoke([HumanMessage(content=prompt)])
            text = response.content.strip()
            
            if "False" in text or len(text) < 5:
                return None
                
            return {
                "agent": "App Agent",
                "type": "AI Full Analysis",
                "content": text[:300], 
                "line_number": -1,
                "file": source,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error in raw analysis: {e}")
            return None

    def _scan_content(self, content: str, source: str, patterns: List[tuple]) -> List[Dict[str, Any]]:
        findings = []
        lines = content.split('\n')
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line: continue
            
            for pattern, error_type in patterns:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    timestamp = self._extract_timestamp(line)
                    content_str = line
                    # If it's an HTTP error, capture the whole line for context
                    if "HTTP" in error_type:
                        content_str = line
                    # If it's an exception, try to capture the message
                    elif match.groups():
                        content_str = match.group(0)
                        
                    findings.append({
                        "agent": "App Agent",
                        "type": error_type,
                        "content": content_str,
                        "line_number": i + 1,
                        "file": source,
                        "timestamp": timestamp
                    })
                    break
        return findings

    def _extract_timestamp(self, line: str) -> str:
        for pattern in self.ts_patterns:
            match = re.search(pattern, line)
            if match:
                ts_str = match.group(1)
                try:
                    dt = dateutil.parser.parse(ts_str, fuzzy=True)
                    return dt.isoformat()
                except:
                    return ts_str
        return "Unknown Time"

