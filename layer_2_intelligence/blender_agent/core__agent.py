"""
BlenderAgent - Core Agent Controller
=====================================

Main orchestration controller for headless Blender automation.
Accepts structured commands from MaySkull LLM and routes to specialized modules.

Design Principles:
- Deterministic execution (same input → same output)
- Full audit trail for every action
- Graceful failure recovery
- No GUI dependencies
"""

import os
import sys
import json
import subprocess
import tempfile
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, field, asdict
from enum import Enum


class AgentState(Enum):
    """Agent lifecycle states"""
    IDLE = "idle"
    INITIALIZING = "initializing"
    READY = "ready"
    EXECUTING = "executing"
    ERROR = "error"
    RECOVERING = "recovering"
    SHUTDOWN = "shutdown"


@dataclass
class ExecutionContext:
    """Context for a single command execution"""
    command_id: str
    command_type: str
    module_target: str
    parameters: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.utcnow)
    parent_context: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ExecutionResult:
    """Result of a command execution"""
    command_id: str
    success: bool
    output: Any = None
    error: Optional[str] = None
    duration_ms: float = 0.0
    artifacts: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return asdict(self)


class BlenderAgent:
    """
    Primary Blender automation controller.
    
    Responsibilities:
    - Launch and manage Blender process (headless)
    - Route commands to appropriate modules
    - Maintain execution state and audit log
    - Handle failures and recovery
    
    Usage:
        agent = BlenderAgent(blender_path="/path/to/blender")
        agent.initialize()
        result = agent.execute({
            "command": "create_scene",
            "module": "scene",
            "params": {"name": "MyScene", "clear_existing": True}
        })
        agent.shutdown()
    """
    
    # Default Blender executable paths by platform
    DEFAULT_BLENDER_PATHS = {
        'win32': [
            'C:\\Program Files\\Blender Foundation\\Blender 4.0\\blender.exe',
            'C:\\Program Files\\Blender Foundation\\Blender 3.6\\blender.exe',
            'C:\\Program Files\\Blender Foundation\\Blender\\blender.exe',
        ],
        'linux': [
            '/usr/bin/blender',
            '/usr/local/bin/blender',
            '/snap/bin/blender',
        ],
        'darwin': [
            '/Applications/Blender.app/Contents/MacOS/Blender',
        ]
    }
    
    def __init__(
        self,
        blender_path: Optional[str] = None,
        work_dir: Optional[str] = None,
        config: Optional[Dict] = None
    ):
        """
        Initialize the Blender Agent.
        
        Args:
            blender_path: Path to Blender executable. Auto-detected if None.
            work_dir: Working directory for outputs. Temp dir if None.
            config: Optional configuration overrides.
        """
        self.blender_path = blender_path or self._detect_blender()
        self.work_dir = Path(work_dir) if work_dir else Path(tempfile.mkdtemp(prefix="blender_agent_"))
        self.config = self._default_config()
        if config:
            self.config.update(config)
            
        # State management
        self.state = AgentState.IDLE
        self.session_id = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        
        # Module registry (lazy loaded)
        self._registry = None
        
        # Execution log
        self.execution_log: List[Dict] = []
        
        # Blender process handle
        self._process = None
        
    def _detect_blender(self) -> str:
        """Auto-detect Blender installation path"""
        platform = sys.platform
        paths = self.DEFAULT_BLENDER_PATHS.get(platform, [])
        
        for path in paths:
            if os.path.isfile(path):
                return path
                
        # Try PATH
        import shutil
        blender = shutil.which('blender')
        if blender:
            return blender
            
        raise FileNotFoundError(
            "Blender executable not found. Please specify blender_path parameter."
        )
    
    def _default_config(self) -> Dict:
        """Default agent configuration"""
        return {
            "headless": True,
            "log_level": "INFO",
            "max_retries": 3,
            "timeout_seconds": 300,
            "auto_save": True,
            "render_device": "GPU",  # GPU, CPU, or AUTO
            "output_format": "PNG",
            "resolution_x": 1920,
            "resolution_y": 1080,
            "pixel_art_mode": False,
            "strict_validation": True,
        }
    
    @property
    def registry(self):
        """Lazy-load module registry"""
        if self._registry is None:
            from blender_agent.core.registry import ModuleRegistry
            self._registry = ModuleRegistry(self)
        return self._registry
    
    def initialize(self) -> bool:
        """
        Initialize the agent and verify Blender installation.
        
        Returns:
            True if initialization successful
        """
        self.state = AgentState.INITIALIZING
        
        try:
            # Verify Blender executable
            if not os.path.isfile(self.blender_path):
                raise FileNotFoundError(f"Blender not found at: {self.blender_path}")
            
            # Create work directory structure
            self.work_dir.mkdir(parents=True, exist_ok=True)
            (self.work_dir / "scenes").mkdir(exist_ok=True)
            (self.work_dir / "renders").mkdir(exist_ok=True)
            (self.work_dir / "exports").mkdir(exist_ok=True)
            (self.work_dir / "datasets").mkdir(exist_ok=True)
            (self.work_dir / "logs").mkdir(exist_ok=True)
            (self.work_dir / "temp").mkdir(exist_ok=True)
            
            # Verify Blender version
            version_info = self._get_blender_version()
            self.blender_version = version_info
            
            # Initialize module registry
            self.registry.load_all_modules()
            
            self.state = AgentState.READY
            self._log_event("INITIALIZED", {
                "blender_path": self.blender_path,
                "blender_version": version_info,
                "work_dir": str(self.work_dir),
                "modules_loaded": list(self.registry.modules.keys())
            })
            
            return True
            
        except Exception as e:
            self.state = AgentState.ERROR
            self._log_event("INIT_FAILED", {"error": str(e)})
            raise
    
    def _get_blender_version(self) -> Dict:
        """Get Blender version information"""
        script = "import bpy; import json; print(json.dumps({'version': bpy.app.version_string, 'build': bpy.app.build_hash}))"
        result = self._run_blender_script(script, timeout=30)
        return json.loads(result.strip())
    
    def _run_blender_script(
        self, 
        script: str, 
        blend_file: Optional[str] = None,
        timeout: int = 300
    ) -> str:
        """
        Execute a Python script in Blender headlessly.
        
        Args:
            script: Python code to execute
            blend_file: Optional .blend file to open
            timeout: Execution timeout in seconds
            
        Returns:
            stdout from Blender process
        """
        # Write script to temp file
        script_path = self.work_dir / "temp" / f"script_{datetime.utcnow().timestamp()}.py"
        script_path.write_text(script, encoding='utf-8')
        
        # Build command
        cmd = [self.blender_path]
        
        if self.config["headless"]:
            cmd.append("--background")
        
        if blend_file:
            cmd.append(blend_file)
            
        cmd.extend(["--python", str(script_path)])
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=str(self.work_dir)
            )
            
            if result.returncode != 0:
                raise RuntimeError(f"Blender script failed: {result.stderr}")
                
            return result.stdout
            
        finally:
            # Clean up temp script
            if script_path.exists():
                script_path.unlink()
    
    def execute(self, command: Dict[str, Any]) -> ExecutionResult:
        """
        Execute a command through the appropriate module.
        
        Args:
            command: Command dictionary with structure:
                {
                    "command": str,      # Command name
                    "module": str,       # Target module
                    "params": dict,      # Command parameters
                    "options": dict      # Optional execution options
                }
                
        Returns:
            ExecutionResult with success status and output
        """
        if self.state != AgentState.READY:
            return ExecutionResult(
                command_id="",
                success=False,
                error=f"Agent not ready. Current state: {self.state.value}"
            )
        
        # Generate command ID
        import uuid
        command_id = str(uuid.uuid4())[:8]
        
        # Create execution context
        context = ExecutionContext(
            command_id=command_id,
            command_type=command.get("command", "unknown"),
            module_target=command.get("module", "unknown"),
            parameters=command.get("params", {}),
            metadata=command.get("options", {})
        )
        
        self.state = AgentState.EXECUTING
        start_time = datetime.utcnow()
        
        try:
            # Get target module
            module_name = command.get("module")
            if not module_name:
                raise ValueError("Command missing 'module' field")
                
            module = self.registry.get_module(module_name)
            if not module:
                raise ValueError(f"Unknown module: {module_name}")
            
            # Validate command
            cmd_name = command.get("command")
            if not module.supports_command(cmd_name):
                raise ValueError(f"Module '{module_name}' does not support command '{cmd_name}'")
            
            # Check preconditions
            precondition_result = module.check_preconditions(cmd_name, context)
            if not precondition_result["satisfied"]:
                raise RuntimeError(f"Preconditions not met: {precondition_result['reason']}")
            
            # Execute command
            output = module.execute(cmd_name, context)
            
            # Calculate duration
            duration = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            result = ExecutionResult(
                command_id=command_id,
                success=True,
                output=output,
                duration_ms=duration,
                artifacts=output.get("artifacts", []) if isinstance(output, dict) else [],
                metadata={"module": module_name, "command": cmd_name}
            )
            
            self._log_event("COMMAND_SUCCESS", result.to_dict())
            
        except Exception as e:
            duration = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            result = ExecutionResult(
                command_id=command_id,
                success=False,
                error=str(e),
                duration_ms=duration,
                metadata={"module": command.get("module"), "command": command.get("command")}
            )
            
            self._log_event("COMMAND_FAILED", result.to_dict())
            
            # Attempt recovery if enabled
            if self.config.get("max_retries", 0) > 0:
                self._attempt_recovery(context, e)
        
        finally:
            self.state = AgentState.READY
            
        return result
    
    def execute_batch(self, commands: List[Dict]) -> List[ExecutionResult]:
        """Execute multiple commands in sequence"""
        results = []
        for cmd in commands:
            result = self.execute(cmd)
            results.append(result)
            if not result.success and self.config.get("strict_validation", True):
                break  # Stop on first failure in strict mode
        return results
    
    def _attempt_recovery(self, context: ExecutionContext, error: Exception):
        """Attempt to recover from a failed command"""
        self.state = AgentState.RECOVERING
        
        module = self.registry.get_module(context.module_target)
        if module and hasattr(module, 'recover'):
            try:
                module.recover(context, error)
                self._log_event("RECOVERY_SUCCESS", {"context": context.command_id})
            except Exception as recovery_error:
                self._log_event("RECOVERY_FAILED", {
                    "context": context.command_id,
                    "original_error": str(error),
                    "recovery_error": str(recovery_error)
                })
    
    def _log_event(self, event_type: str, data: Dict):
        """Log an event to the execution log"""
        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "session_id": self.session_id,
            "event_type": event_type,
            "data": data
        }
        self.execution_log.append(entry)
        
        # Write to log file
        log_file = self.work_dir / "logs" / f"session_{self.session_id}.jsonl"
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(entry) + "\n")
    
    def get_state(self) -> Dict:
        """Get current agent state summary"""
        return {
            "state": self.state.value,
            "session_id": self.session_id,
            "blender_path": self.blender_path,
            "blender_version": getattr(self, 'blender_version', None),
            "work_dir": str(self.work_dir),
            "modules_loaded": list(self.registry.modules.keys()) if self._registry else [],
            "execution_count": len(self.execution_log),
            "config": self.config
        }
    
    def shutdown(self):
        """Shutdown the agent and cleanup resources"""
        self.state = AgentState.SHUTDOWN
        
        # Save final state
        self._log_event("SHUTDOWN", self.get_state())
        
        # Cleanup temp files
        temp_dir = self.work_dir / "temp"
        if temp_dir.exists():
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)
            temp_dir.mkdir(exist_ok=True)
        
        self._registry = None
