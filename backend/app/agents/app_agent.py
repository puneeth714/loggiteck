from typing import List, Dict, Any

class AppAgent:
    def __init__(self):
        pass

    def analyze_logs(self, file_paths: List[str], time_window: Any = None) -> List[Dict[str, Any]]:
        """
        Scans application logs for exceptions and error codes.
        """
        findings = []
        
        for file_path in file_paths:
            # Heuristic: if NOT system log, treat as app log
            if not any(x in file_path.lower() for x in ["sys", "journal", "message", "kubelet"]):
                findings.extend(self._scan_file(file_path))
                
        return findings

    def _scan_file(self, file_path: str) -> List[Dict[str, Any]]:
        findings = []
        error_keywords = ["Exception", "Error", "Fatal", "Fail", "Timeout", "500", "503", "403"]
        
        try:
            with open(file_path, 'r') as f:
                for line_num, line in enumerate(f, 1):
                    # Check for keywords
                    if any(k in line for k in error_keywords):
                        findings.append({
                            "agent": "App Agent",
                            "type": "Application Error",
                            "content": line.strip(),
                            "line_number": line_num,
                            "file": file_path.split('/')[-1],
                            "timestamp": "Unknown Time" # TODO: Implement parsing
                        })
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            
        return findings
