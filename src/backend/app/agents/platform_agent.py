import re
import os
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
import dateutil.parser
from langchain_core.messages import HumanMessage

class PlatformAgent:
    def __init__(self, llm=None):
        self.llm = llm
        # Default static patterns as fallback
        self.default_patterns = [
            (r"Out of memory: Kill process (\d+) \((.+)\)", "OOM Kill"),
            (r"Kernel panic - not syncing: (.+)", "Kernel Panic"),
            (r"I/O error on dev (.+), logical block", "Disk I/O Error"),
            (r"EXT4-fs .*: (error|warning):", "Filesystem Error"),
            (r"segfault at .* ip .* sp .* error", "Segmentation Fault"),
            (r"oom-killer:", "OOM Killer Invoked"),
            (r"connection refused", "Connection Refused"),
            (r"crashloopbackoff", "CrashLoopBackOff")
        ]
        
        # Timestamp patterns
        self.ts_patterns = [
            r"^(\w{3}\s+\d+\s+\d{2}:\d{2}:\d{2})",  # Syslog: Nov 28 06:15:00
            r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})", # ISO8601
            r"^(\d{4}/\d{2}/\d{2}\s+\d{2}:\d{2}:\d{2})" # YYYY/MM/DD HH:MM:SS
        ]

    def analyze_logs(self, file_paths: List[str], log_text: str = "", incident_description: str = "") -> List[Dict[str, Any]]:
        """
        Scans provided log files and raw text.
        Uses AI to generate dynamic search patterns based on the incident.
        Falls back to AI raw chunk analysis if specific patterns miss.
        """
        findings = []
        
        # 1. Get Dynamic Patterns
        dynamic_patterns = self._get_search_patterns(incident_description) if self.llm and incident_description else []
        
        # Combine with defaults (prioritize dynamic)
        patterns_to_use = dynamic_patterns + self.default_patterns

        # 2. Perform Scan
        fields_to_scan = []
        # Add files
        for file_path in file_paths:
            try:
                with open(file_path, 'r') as f:
                    content = f.read()
                    fields_to_scan.append({"content": content, "source": f"File: {os.path.basename(file_path)}"})
            except Exception as e:
                print(f"Error reading {file_path}: {e}")
        
        # Add text
        if log_text:
            fields_to_scan.append({"content": log_text, "source": "Pasted Log Text"})
            
        for item in fields_to_scan:
            findings.extend(self._scan_content(item["content"], item["source"], patterns_to_use))
            
        # 3. Fallback: Full Analysis (if no findings)
        if not findings and fields_to_scan and self.llm:
            # Analyze the tail of the first available content source
            # We pick the largest or most relevant. For now, just the first one.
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
            
            Identify 3-5 specific regex keywords or simple patterns to search for in system logs (syslog, dmesg, kubelet) that would explain this incident.
            Target specific errors (e.g. "timeout", "latency", "503", "deadlock") rather than generic "error".
            
            Format: JSON list of strings.
            Example: ["connection timed out", "upstream connect error", "segfault"]
            """
            response = self.llm.invoke([HumanMessage(content=prompt)])
            keywords = json.loads(response.content.strip().replace("```json", "").replace("```", ""))
            
            # Convert to pattern tuples compatible with _scan_content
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
            You are analyzing a system log file for a specific incident.
            Incident: "{incident}"
            
            I searched for specific keywords but found nothing.
            Here is the end of the log file. 
            Do you see ANY anomalies, errors, or suspicious warnings that might be related?
            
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
                "agent": "Platform Agent",
                "type": "AI Full Analysis",
                "content": text[:300], # Trucate for summary
                "line_number": -1,
                "file": source,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error in raw analysis: {e}")
            return None

    def _scan_content(self, content: str, source: str, patterns: List[tuple]) -> List[Dict[str, Any]]:
        """
        Scans content using provided patterns.
        """
        findings = []
        lines = content.split('\n')
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line: continue

            for pattern, error_type in patterns:
                # Use simple 'in' for generated keywords (which are escaped regex) or re.search
                # Since we escaped them, re.search works fine.
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    timestamp = self._extract_timestamp(line)
                    findings.append({
                        "agent": "Platform Agent",
                        "type": error_type,
                        "content": line,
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

