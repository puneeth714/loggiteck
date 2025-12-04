import re
from typing import List, Dict, Any
from datetime import datetime
import dateutil.parser

class PlatformAgent:
    def __init__(self):
        # Regex patterns for critical errors
        self.patterns = [
            (r"Out of memory: Kill process (\d+) \((.+)\)", "OOM Kill"),
            (r"Kernel panic - not syncing: (.+)", "Kernel Panic"),
            (r"I/O error on dev (.+), logical block", "Disk I/O Error"),
            (r"EXT4-fs .*: (error|warning):", "Filesystem Error"),
            (r"segfault at .* ip .* sp .* error", "Segmentation Fault"),
            (r"oom-killer:", "OOM Killer Invoked")
        ]
        
        # Timestamp patterns
        self.ts_patterns = [
            r"^(\w{3}\s+\d+\s+\d{2}:\d{2}:\d{2})",  # Syslog: Nov 28 06:15:00
            r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})", # ISO8601
            r"^(\d{4}/\d{2}/\d{2}\s+\d{2}:\d{2}:\d{2})" # YYYY/MM/DD HH:MM:SS
        ]

    def analyze_logs(self, file_paths: List[str], time_window: Dict[str, datetime] = None) -> List[Dict[str, Any]]:
        """
        Scans system logs for critical errors using regex patterns.
        """
        findings = []
        
        for file_path in file_paths:
            # Simple heuristic: if "sys" or "journal" or "message" is in the filename, treat as system log
            if any(x in file_path.lower() for x in ["sys", "journal", "message", "kubelet", "dmesg"]):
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
                            findings.append({
                                "agent": "Platform Agent",
                                "type": error_type,
                                "content": line,
                                "line_number": line_num,
                                "file": file_path.split('/')[-1],
                                "timestamp": timestamp
                            })
                            break # Stop checking other patterns for this line
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            
        return findings

    def _extract_timestamp(self, line: str) -> str:
        for pattern in self.ts_patterns:
            match = re.search(pattern, line)
            if match:
                ts_str = match.group(1)
                try:
                    # Try parsing with dateutil for robustness
                    dt = dateutil.parser.parse(ts_str, fuzzy=True)
                    return dt.isoformat()
                except:
                    return ts_str # Return raw string if parsing fails
        return "Unknown Time"

