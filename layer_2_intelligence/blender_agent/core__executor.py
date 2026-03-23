"""
HeadlessExecutor - Blender Headless Execution Runner
=====================================================

Handles headless Blender process management and script execution.

Features:
- Process pool management
- Script queuing
- Timeout handling
- Output capture and parsing
- Error recovery
"""

import os
import sys
import json
import subprocess
import tempfile
import threading
import queue
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import time

from .hardening import SafeSubprocessExecutor


class ExecutionMode(Enum):
    """Execution mode for Blender scripts"""
    SINGLE = "single"           # Single execution, new process each time
    PERSISTENT = "persistent"   # Keep Blender process alive
    BATCH = "batch"             # Batch multiple scripts together


@dataclass
class ScriptJob:
    """A script job to execute in Blender"""
    job_id: str
    script: str
    blend_file: Optional[str] = None
    timeout: int = 300
    priority: int = 0
    callback: Optional[Callable] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    # Execution results (populated after execution)
    stdout: Optional[str] = None
    stderr: Optional[str] = None
    return_code: Optional[int] = None
    duration_ms: float = 0.0
    completed_at: Optional[datetime] = None


@dataclass
class ExecutionStats:
    """Statistics for execution performance"""
    total_jobs: int = 0
    successful_jobs: int = 0
    failed_jobs: int = 0
    total_duration_ms: float = 0.0
    average_duration_ms: float = 0.0


class HeadlessExecutor:
    """
    Manages headless Blender execution for the agent.
    
    This class handles:
    - Finding and validating Blender installation
    - Executing Python scripts in Blender
    - Managing process lifecycle
    - Capturing and parsing output
    - Handling timeouts and errors
    
    Usage:
        executor = HeadlessExecutor(blender_path="/path/to/blender")
        result = executor.execute_script("import bpy; print(bpy.app.version_string)")
    """
    
    def __init__(
        self,
        blender_path: str,
        work_dir: Optional[str] = None,
        mode: ExecutionMode = ExecutionMode.SINGLE
    ):
        """
        Initialize the executor.
        
        Args:
            blender_path: Path to Blender executable
            work_dir: Working directory for temp files
            mode: Execution mode
        """
        self.blender_path = blender_path
        self.work_dir = Path(work_dir) if work_dir else Path(tempfile.mkdtemp(prefix="blender_exec_"))
        self.mode = mode
        
        # Ensure work dir exists
        self.work_dir.mkdir(parents=True, exist_ok=True)
        (self.work_dir / "scripts").mkdir(exist_ok=True)
        (self.work_dir / "output").mkdir(exist_ok=True)
        
        # HIGH #8 FIX: Initialize safe subprocess executor with timeout protection
        self.subprocess_executor = SafeSubprocessExecutor(
            timeout=300,          # Default timeout
            max_timeout=3600      # Max 1 hour
        )
        
        # Statistics
        self.stats = ExecutionStats()
        
        # Job queue for batch mode
        self._job_queue: queue.PriorityQueue = queue.PriorityQueue()
        self._running = False
        self._worker_thread: Optional[threading.Thread] = None
    
    def execute_script(
        self,
        script: str,
        blend_file: Optional[str] = None,
        timeout: int = 300,
        capture_output: bool = True
    ) -> ScriptJob:
        """
        Execute a Python script in Blender.
        
        Args:
            script: Python code to execute
            blend_file: Optional .blend file to open first
            timeout: Timeout in seconds
            capture_output: Whether to capture stdout/stderr
            
        Returns:
            ScriptJob with execution results
        """
        # HIGH #8 FIX: Validate and bound timeout to prevent infinite waits
        try:
            timeout = self.subprocess_executor.validate_timeout(timeout)
        except ValueError as e:
            job_id = f"job_{datetime.utcnow().strftime('%Y%m%d_%H%M%S_%f')}"
            failed_job = ScriptJob(
                job_id=job_id,
                script=script,
                blend_file=blend_file,
                timeout=timeout
            )
            failed_job.return_code = -2
            failed_job.stderr = f"Invalid timeout: {str(e)}"
            failed_job.completed_at = datetime.utcnow()
            return failed_job
        
        # Create job
        job_id = f"job_{datetime.utcnow().strftime('%Y%m%d_%H%M%S_%f')}"
        job = ScriptJob(
            job_id=job_id,
            script=script,
            blend_file=blend_file,
            timeout=timeout
        )
        
        # Write script to temp file
        script_path = self.work_dir / "scripts" / f"{job_id}.py"
        script_path.write_text(script, encoding='utf-8')
        
        # Build command
        cmd = [self.blender_path, "--background"]
        
        if blend_file:
            cmd.append(blend_file)
        
        cmd.extend(["--python", str(script_path)])
        
        # Execute
        start_time = time.time()
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=capture_output,
                text=True,
                timeout=timeout,
                cwd=str(self.work_dir)
            )
            
            job.stdout = result.stdout
            job.stderr = result.stderr
            job.return_code = result.returncode
            
        except subprocess.TimeoutExpired:
            job.return_code = -1
            job.stderr = f"Execution timed out after {timeout} seconds"
            
        except Exception as e:
            job.return_code = -2
            job.stderr = str(e)
        
        finally:
            job.duration_ms = (time.time() - start_time) * 1000
            job.completed_at = datetime.utcnow()
            
            # Update stats
            self.stats.total_jobs += 1
            if job.return_code == 0:
                self.stats.successful_jobs += 1
            else:
                self.stats.failed_jobs += 1
            self.stats.total_duration_ms += job.duration_ms
            self.stats.average_duration_ms = self.stats.total_duration_ms / self.stats.total_jobs
            
            # Cleanup temp script
            try:
                script_path.unlink()
            except:
                pass
        
        return job
    
    def execute_script_file(
        self,
        script_path: str,
        blend_file: Optional[str] = None,
        timeout: int = 300
    ) -> ScriptJob:
        """
        Execute a Python script file in Blender.
        
        Args:
            script_path: Path to .py script file
            blend_file: Optional .blend file
            timeout: Timeout in seconds
            
        Returns:
            ScriptJob with results
        """
        script = Path(script_path).read_text(encoding='utf-8')
        return self.execute_script(script, blend_file, timeout)
    
    def execute_batch(
        self,
        scripts: List[str],
        blend_file: Optional[str] = None,
        timeout: int = 600
    ) -> List[ScriptJob]:
        """
        Execute multiple scripts in sequence.
        
        Args:
            scripts: List of Python scripts
            blend_file: Optional .blend file to use
            timeout: Total timeout for all scripts
            
        Returns:
            List of ScriptJob results
        """
        results = []
        per_script_timeout = timeout // len(scripts) if scripts else timeout
        
        for i, script in enumerate(scripts):
            job = self.execute_script(
                script,
                blend_file=blend_file,
                timeout=per_script_timeout
            )
            results.append(job)
            
            # Stop on failure unless script handles errors
            if job.return_code != 0:
                break
        
        return results
    
    def queue_job(self, job: ScriptJob):
        """
        Queue a job for execution (batch mode).
        
        Args:
            job: ScriptJob to queue
        """
        self._job_queue.put((job.priority, job.created_at, job))
    
    def start_worker(self):
        """Start background worker thread for batch mode"""
        if self._running:
            return
            
        self._running = True
        self._worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
        self._worker_thread.start()
    
    def stop_worker(self):
        """Stop the background worker"""
        self._running = False
        if self._worker_thread:
            self._worker_thread.join(timeout=5)
    
    def _worker_loop(self):
        """Background worker loop for processing queued jobs"""
        while self._running:
            try:
                # Get next job with timeout
                priority, created, job = self._job_queue.get(timeout=1)
                
                # Execute
                result = self.execute_script(
                    job.script,
                    job.blend_file,
                    job.timeout
                )
                
                # Copy results to original job
                job.stdout = result.stdout
                job.stderr = result.stderr
                job.return_code = result.return_code
                job.duration_ms = result.duration_ms
                job.completed_at = result.completed_at
                
                # Callback if provided
                if job.callback:
                    job.callback(job)
                
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Worker error: {e}")
    
    def generate_wrapper_script(
        self,
        inner_script: str,
        output_json: bool = True,
        error_handling: bool = True
    ) -> str:
        """
        Generate a wrapper script with error handling and output formatting.
        
        Args:
            inner_script: The actual script to execute
            output_json: Wrap output in JSON format
            error_handling: Add try/except wrapper
            
        Returns:
            Complete wrapper script
        """
        wrapper = '''# Blender Agent Wrapper Script
import bpy
import json
import sys
import traceback

# Output container
__output__ = {"success": True, "result": None, "error": None}

'''
        
        if error_handling:
            wrapper += '''try:
'''
            # Indent inner script
            indented = '\n'.join('    ' + line for line in inner_script.split('\n'))
            wrapper += indented
            wrapper += '''
except Exception as __e__:
    __output__["success"] = False
    __output__["error"] = str(__e__)
    __output__["traceback"] = traceback.format_exc()
'''
        else:
            wrapper += inner_script
        
        if output_json:
            wrapper += '''
# Output results as JSON
print("__BLENDER_AGENT_OUTPUT_START__")
print(json.dumps(__output__))
print("__BLENDER_AGENT_OUTPUT_END__")
'''
        
        return wrapper
    
    def parse_output(self, stdout: str) -> Dict:
        """
        Parse wrapped output from Blender script.
        
        Args:
            stdout: Raw stdout from Blender
            
        Returns:
            Parsed output dict
        """
        start_marker = "__BLENDER_AGENT_OUTPUT_START__"
        end_marker = "__BLENDER_AGENT_OUTPUT_END__"
        
        try:
            start = stdout.index(start_marker) + len(start_marker)
            end = stdout.index(end_marker)
            json_str = stdout[start:end].strip()
            return json.loads(json_str)
        except (ValueError, json.JSONDecodeError):
            # Fallback: return raw output
            return {"success": True, "result": stdout, "raw": True}
    
    def get_stats(self) -> Dict:
        """Get execution statistics"""
        return {
            "total_jobs": self.stats.total_jobs,
            "successful_jobs": self.stats.successful_jobs,
            "failed_jobs": self.stats.failed_jobs,
            "success_rate": self.stats.successful_jobs / max(1, self.stats.total_jobs),
            "total_duration_ms": self.stats.total_duration_ms,
            "average_duration_ms": self.stats.average_duration_ms
        }
    
    def cleanup(self):
        """Cleanup temporary files and stop workers"""
        self.stop_worker()
        
        # Clean up temp directories
        import shutil
        try:
            shutil.rmtree(self.work_dir / "scripts", ignore_errors=True)
            (self.work_dir / "scripts").mkdir(exist_ok=True)
        except:
            pass


# Convenience function for simple script execution
def run_blender_script(
    script: str,
    blender_path: Optional[str] = None,
    timeout: int = 300
) -> Dict:
    """
    Convenience function to run a single Blender script.
    
    Args:
        script: Python code to execute
        blender_path: Path to Blender (auto-detected if None)
        timeout: Timeout in seconds
        
    Returns:
        Dict with execution results
    """
    if blender_path is None:
        # Auto-detect
        import shutil
        blender_path = shutil.which('blender')
        if not blender_path:
            raise FileNotFoundError("Blender not found. Specify blender_path.")
    
    executor = HeadlessExecutor(blender_path)
    wrapped = executor.generate_wrapper_script(script)
    job = executor.execute_script(wrapped, timeout=timeout)
    
    if job.return_code == 0:
        return executor.parse_output(job.stdout)
    else:
        return {"success": False, "error": job.stderr}


__all__ = [
    'ExecutionMode',
    'ScriptJob',
    'ExecutionStats',
    'HeadlessExecutor',
    'run_blender_script'
]
