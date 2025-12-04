import re
from typing import List, Dict, Any
import dateutil.parser

class AppAgent:
    def __init__(self):
        # Regex patterns for application errors
        self.patterns = [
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

    def analyze_logs(self, file_paths: List[str], time_window: Any = None) -> List[Dict[str, Any]]:
        """
        Scans application logs for exceptions and error codes using regex.
        """
        findings = []
        
        for file_path in file_paths:
            # Heuristic: if NOT system log, treat as app log
            if not any(x in file_path.lower() for x in ["sys", "journal", "message", "kubelet", "dmesg"]):
                findings.extend(self._scan_file(file_path))
                
        return findings

    def _scan_file(self, file_path: str) -> List[Dict[str, Any]]:
        findings = []
        
        try:
            with open(file_path, 'r') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line: continue
                    
                    for pattern, error_type in self.patterns:
                        match = re.search(pattern, line, re.IGNORECASE)
                        if match:
                            timestamp = self._extract_timestamp(line)
                            content = line
                            # If it's an HTTP error, capture the whole line for context
                            if "HTTP" in error_type:
                                content = line
                            # If it's an exception, try to capture the message
                            elif match.groups():
                                content = match.group(0)
                                
                            findings.append({
                                "agent": "App Agent",
                                "type": error_type,
                                "content": content,
                                "line_number": line_num,
                                "file": file_path.split('/')[-1],
                                "timestamp": timestamp
                            })
                            break
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            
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

