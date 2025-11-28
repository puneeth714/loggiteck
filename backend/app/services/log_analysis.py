import re
import subprocess
from pathlib import Path
from typing import List, Dict, Optional

class LogAnalyzer:
    """Helper class for analyzing log files using grep and pattern matching."""
    
    # Common error patterns
    ERROR_PATTERNS = [
        r'ERROR',
        r'FATAL',
        r'CRITICAL',
        r'Exception',
        r'Traceback',
        r'failed',
        r'timeout',
        r'refused',
        r'denied',
        r'crash',
    ]
    
    @staticmethod
    def grep_file(file_path: str, pattern: str, context_lines: int = 2) -> List[str]:
        """
        Use grep to search for a pattern in a file.
        
        Args:
            file_path: Path to the log file
            pattern: Regex pattern to search for
            context_lines: Number of context lines before and after match
            
        Returns:
            List of matching lines with context
        """
        try:
            result = subprocess.run(
                ['grep', '-i', '-E', f'-C{context_lines}', pattern, file_path],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                return result.stdout.strip().split('\n')
            else:
                return []
                
        except subprocess.TimeoutExpired:
            return [f"Grep timeout for pattern: {pattern}"]
        except Exception as e:
            return [f"Grep error: {str(e)}"]
    
    @staticmethod
    def read_log_tail(file_path: str, lines: int = 100) -> str:
        """
        Read the last N lines of a log file.
        
        Args:
            file_path: Path to the log file
            lines: Number of lines to read from the end
            
        Returns:
            String containing the last N lines
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                all_lines = f.readlines()
                tail_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines
                return ''.join(tail_lines)
        except Exception as e:
            return f"Error reading log tail: {str(e)}"
    
    @staticmethod
    def find_error_patterns(file_path: str, max_matches: int = 50) -> Dict[str, List[str]]:
        """
        Find common error patterns in a log file.
        
        Args:
            file_path: Path to the log file
            max_matches: Maximum number of matches per pattern
            
        Returns:
            Dictionary mapping pattern to list of matching lines
        """
        results = {}
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                
                for pattern in LogAnalyzer.ERROR_PATTERNS:
                    matches = re.finditer(pattern, content, re.IGNORECASE | re.MULTILINE)
                    match_lines = []
                    
                    for i, match in enumerate(matches):
                        if i >= max_matches:
                            break
                        
                        # Get the line containing the match
                        line_start = content.rfind('\n', 0, match.start()) + 1
                        line_end = content.find('\n', match.end())
                        if line_end == -1:
                            line_end = len(content)
                        
                        line = content[line_start:line_end].strip()
                        match_lines.append(line)
                    
                    if match_lines:
                        results[pattern] = match_lines
            
            return results
            
        except Exception as e:
            return {"error": [str(e)]}
    
    @staticmethod
    def analyze_log_file(file_path: str) -> Dict[str, any]:
        """
        Perform comprehensive analysis of a log file.
        
        Args:
            file_path: Path to the log file
            
        Returns:
            Dictionary containing analysis results
        """
        file_path_obj = Path(file_path)
        
        if not file_path_obj.exists():
            return {"error": f"File not found: {file_path}"}
        
        analysis = {
            "filename": file_path_obj.name,
            "size_bytes": file_path_obj.stat().st_size,
            "error_patterns": LogAnalyzer.find_error_patterns(file_path, max_matches=10),
            "tail": LogAnalyzer.read_log_tail(file_path, lines=50),
        }
        
        # Count total errors
        total_errors = sum(len(matches) for matches in analysis["error_patterns"].values())
        analysis["total_error_matches"] = total_errors
        
        return analysis
    
    @staticmethod
    def search_custom_pattern(file_path: str, pattern: str) -> List[str]:
        """
        Search for a custom pattern in a log file.
        
        Args:
            file_path: Path to the log file
            pattern: Custom regex pattern
            
        Returns:
            List of matching lines
        """
        return LogAnalyzer.grep_file(file_path, pattern, context_lines=3)
