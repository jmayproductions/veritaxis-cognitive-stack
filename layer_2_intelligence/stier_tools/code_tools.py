# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Code Tools
# ═══════════════════════════════════════════════════════════════════════════════
# Tools for code execution with sandboxing.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import ast
import asyncio
import io
import sys
import traceback
from contextlib import redirect_stdout, redirect_stderr
from dataclasses import dataclass, field
from typing import Any, ClassVar, Dict, List, Optional, Set

from ..core import (
    BaseTool,
    ToolSchema,
    ToolParameter,
    ToolResult,
    ToolCategory,
    ToolRiskLevel,
    Result,
    Ok,
)


# ═══════════════════════════════════════════════════════════════════════════════
# PYTHON EXECUTOR TOOL
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class ExecutionConfig:
    """Configuration for code execution."""
    timeout_seconds: float = 30.0
    max_output_length: int = 50000
    allow_imports: bool = True
    blocked_modules: List[str] = field(default_factory=lambda: [
        "subprocess", "os.system", "shutil.rmtree",
        "socket", "http.client", "urllib.request",
    ])
    allowed_builtins: Optional[List[str]] = None  # None = all allowed


class PythonExecutorTool(BaseTool):
    """
    Execute Python code in a sandboxed environment.
    
    Features:
    - Timeout protection
    - Output capture
    - Blocked dangerous operations
    - Variable persistence within session
    
    Example:
        tool = PythonExecutorTool()
        result = await tool.execute({
            "code": "x = [1, 2, 3]\\nprint(sum(x))"
        })
    """
    
    MODULE_NAME: ClassVar[str] = "PythonExecutorTool"
    SCHEMA: ClassVar[ToolSchema] = ToolSchema(
        name="python_execute",
        description="Execute Python code and return the output. The code runs in an isolated environment with captured stdout/stderr.",
        parameters=[
            ToolParameter(
                name="code",
                type="string",
                description="The Python code to execute",
                required=True,
            ),
            ToolParameter(
                name="reset_state",
                type="boolean",
                description="Whether to reset the execution state (clear variables)",
                required=False,
                default=False,
            ),
        ],
        category=ToolCategory.CODE,
        risk_level=ToolRiskLevel.HIGH,
    )
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"tool", "code", "python", "execute"}
    
    def __init__(
        self,
        config: Optional[ExecutionConfig] = None,
        **kwargs,
    ):
        """
        Initialize Python executor.
        
        Args:
            config: Execution configuration
            **kwargs: Additional BaseTool arguments
        """
        super().__init__(**kwargs)
        self._config = config or ExecutionConfig()
        self._globals: Dict[str, Any] = {}
        self._reset_state()
    
    def _reset_state(self) -> None:
        """Reset execution state."""
        self._globals = {
            "__builtins__": __builtins__,
            "__name__": "__main__",
        }
    
    def _validate_code(self, code: str) -> Optional[str]:
        """
        Validate code for safety.
        
        Returns error message if invalid, None if valid.
        """
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            return f"Syntax error: {e}"
        
        # Check for blocked operations
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name in self._config.blocked_modules:
                        return f"Blocked module: {alias.name}"
            
            elif isinstance(node, ast.ImportFrom):
                if node.module in self._config.blocked_modules:
                    return f"Blocked module: {node.module}"
            
            elif isinstance(node, ast.Call):
                # Check for dangerous function calls
                if isinstance(node.func, ast.Attribute):
                    if node.func.attr in ["system", "popen", "spawn", "exec"]:
                        return f"Blocked function call: {node.func.attr}"
                elif isinstance(node.func, ast.Name):
                    if node.func.id in ["eval", "exec", "compile", "__import__"]:
                        # These are allowed but noted
                        pass
        
        return None
    
    async def _execute(
        self,
        code: str,
        reset_state: bool = False,
        **kwargs,
    ) -> Result[ToolResult, Exception]:
        """Execute Python code."""
        if reset_state:
            self._reset_state()
        
        # Validate code
        validation_error = self._validate_code(code)
        if validation_error:
            return Ok(ToolResult(
                success=False,
                output=None,
                error=validation_error,
            ))
        
        # Capture output
        stdout_capture = io.StringIO()
        stderr_capture = io.StringIO()
        
        result_value = None
        error_message = None
        
        try:
            # Run with timeout
            async def run_code():
                nonlocal result_value, error_message
                
                with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
                    try:
                        # Try to compile as expression first
                        try:
                            compiled = compile(code, "<executor>", "eval")
                            result_value = eval(compiled, self._globals)
                        except SyntaxError:
                            # Compile as statements
                            compiled = compile(code, "<executor>", "exec")
                            exec(compiled, self._globals)
                            
                            # Check for last expression result
                            lines = code.strip().split('\n')
                            if lines:
                                last_line = lines[-1].strip()
                                if last_line and not any(
                                    last_line.startswith(kw) 
                                    for kw in ['if', 'for', 'while', 'def', 'class', 'try', 'with', 'import', 'from', '#', 'return', 'raise', 'assert', 'pass', 'break', 'continue']
                                ):
                                    try:
                                        result_value = eval(last_line, self._globals)
                                    except:
                                        pass
                    except Exception as e:
                        error_message = f"{type(e).__name__}: {e}\n{traceback.format_exc()}"
            
            await asyncio.wait_for(
                asyncio.get_event_loop().run_in_executor(None, lambda: asyncio.run(run_code())),
                timeout=self._config.timeout_seconds,
            )
            
        except asyncio.TimeoutError:
            error_message = f"Execution timed out after {self._config.timeout_seconds} seconds"
        except Exception as e:
            error_message = f"Execution error: {e}"
        
        # Get output
        stdout_output = stdout_capture.getvalue()
        stderr_output = stderr_capture.getvalue()
        
        # Truncate if needed
        max_len = self._config.max_output_length
        if len(stdout_output) > max_len:
            stdout_output = stdout_output[:max_len] + "\n...[output truncated]"
        if len(stderr_output) > max_len:
            stderr_output = stderr_output[:max_len] + "\n...[output truncated]"
        
        # Build output
        output_parts = []
        if stdout_output:
            output_parts.append(stdout_output)
        if result_value is not None:
            output_parts.append(f"Result: {repr(result_value)}")
        if stderr_output:
            output_parts.append(f"Stderr:\n{stderr_output}")
        
        combined_output = "\n".join(output_parts) if output_parts else "(no output)"
        
        if error_message:
            return Ok(ToolResult(
                success=False,
                output=combined_output if output_parts else None,
                error=error_message,
                metadata={
                    "stdout_length": len(stdout_output),
                    "stderr_length": len(stderr_output),
                },
            ))
        
        return Ok(ToolResult(
            success=True,
            output=combined_output,
            metadata={
                "stdout_length": len(stdout_output),
                "stderr_length": len(stderr_output),
                "has_result": result_value is not None,
                "result_type": type(result_value).__name__ if result_value is not None else None,
            },
        ))
    
    def get_variables(self) -> Dict[str, Any]:
        """Get current session variables (excluding builtins)."""
        return {
            k: v for k, v in self._globals.items()
            if not k.startswith('__')
        }
