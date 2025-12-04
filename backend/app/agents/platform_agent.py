import re
from typing import List, Dict, Any
from datetime import datetime

class PlatformAgent:
    def __init__(self):
        pass

    def analyze_logs(self, file_paths: List[str], time_window: Dict[str, datetime] = None) -> List[Dict[str, Any]]:
        """
        Scans system logs for critical errors (OOM, Kernel Panic, Disk Full, etc.).
        """
        findings = []
        
        for file_path in file_paths:
            # Simple heuristic: if "sys" or "journal" or "message" is in the filename, treat as system log
            if any(x in file_path.lower() for x in ["sys", "journal", "message", "kubelet"]):
                findings.extend(self._scan_file(file_path))
                
        return findings

    def _scan_file(self, file_path: str) -> List[Dict[str, Any]]:
        findings = []
        critical_keywords = ["Out of memory", "Kill process", "Kernel panic", "I/O error", "Read-only file system", "segfault"]
        
        try:
            with open(file_path, 'r') as f:
                for line_num, line in enumerate(f, 1):
                    for keyword in critical_keywords:
                        if keyword.lower() in line.lower():
                            findings.append({
                                "agent": "Platform Agent",
                                "type": "Critical Error",
                                "content": line.strip(),
                                "line_number": line_num,
                                "file": file_path.split('/')[-1], # Just filename
                                "timestamp": self._extract_timestamp(line) # Placeholder
                            })
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            
        return findings

    def _extract_timestamp(self, line: str) -> str:
        # TODO: Implement robust timestamp parsing
        # For now, return a dummy or try a simple regex
        return "Unknown Time"
