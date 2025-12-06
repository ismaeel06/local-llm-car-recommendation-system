"""
Enhanced logging utility for process tracking and debugging
Shows current process, user requests, and timing information
"""

import sys
import time
from datetime import datetime
from typing import Optional, Dict, Any


class ProcessLogger:
    """Logs current process and user interactions"""
    
    def __init__(self):
        self.start_time = datetime.now()
        self.current_process = None
        self.process_start_time = None
        self.request_count = 0
    
    def log_request(self, user_message: str):
        """Log incoming user request"""
        self.request_count += 1
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(
            f"\n{'='*80}",
            f"[{timestamp}] 👤 USER REQUEST #{self.request_count}",
            f"{'='*80}",
            f"Message: {user_message[:100]}{'...' if len(user_message) > 100 else ''}",
            f"Time: {datetime.now().isoformat()}",
            file=sys.stderr,
            sep="\n"
        )
    
    def start_process(self, process_name: str, details: Optional[Dict[str, Any]] = None):
        """Mark the start of a process"""
        self.current_process = process_name
        self.process_start_time = time.time()
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        message = f"\n[{timestamp}] ⚙️  PROCESS STARTED: {process_name}"
        if details:
            for key, value in details.items():
                if isinstance(value, dict):
                    message += f"\n  └─ {key}: {len(value)} items"
                elif isinstance(value, (list, tuple)):
                    message += f"\n  └─ {key}: {len(value)} items"
                else:
                    message += f"\n  └─ {key}: {str(value)[:60]}"
        
        print(message, file=sys.stderr)
    
    def log_process_step(self, step: str, details: Optional[str] = None):
        """Log a step within the current process"""
        if not self.current_process:
            return
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        message = f"[{timestamp}]   → {step}"
        if details:
            message += f": {details[:70]}"
        print(message, file=sys.stderr)
    
    def end_process(self, success: bool = True, result: Optional[str] = None):
        """Mark the end of a process"""
        if not self.current_process or not self.process_start_time:
            return
        
        duration = time.time() - self.process_start_time
        timestamp = datetime.now().strftime("%H:%M:%S")
        status = "✅ SUCCESS" if success else "❌ FAILED"
        
        message = f"[{timestamp}] {status}: {self.current_process} ({duration:.2f}s)"
        if result:
            message += f"\n  └─ Result: {result[:70]}"
        
        print(message, file=sys.stderr)
        
        self.current_process = None
        self.process_start_time = None
    
    def log_error(self, process: str, error: str, severity: str = "ERROR"):
        """Log an error during a process"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        icon = "❌" if severity == "ERROR" else "⚠️"
        print(
            f"[{timestamp}] {icon} {severity} in {process}: {error[:80]}",
            file=sys.stderr
        )
    
    def log_info(self, message: str):
        """Log general info"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] ℹ️  {message[:100]}", file=sys.stderr)
    
    def log_timeout(self, process: str, timeout_sec: int):
        """Log when a timeout occurs (non-critical)"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(
            f"[{timestamp}] ⏱️  TIMEOUT (handled gracefully): {process} exceeded {timeout_sec}s, using fallback",
            file=sys.stderr
        )
    
    def log_summary(self):
        """Log session summary"""
        uptime = datetime.now() - self.start_time
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(
            f"\n{'='*80}",
            f"[{timestamp}] 📊 SESSION SUMMARY",
            f"{'='*80}",
            f"Total requests: {self.request_count}",
            f"Session duration: {uptime}",
            f"App status: Running",
            file=sys.stderr,
            sep="\n"
        )


# Global logger instance
logger = ProcessLogger()
