"""
Code execution module - safely runs code and tests.
"""

import subprocess
import os
import time
from pathlib import Path
from typing import Optional
from .models import ExecutionResult


def run_code(
    entry_point: str = "main.py",
    workspace_path: str = "./workspace",
    timeout: int = 30,
    args: list[str] = None
) -> ExecutionResult:
    """
    Execute Python code in the workspace.
    
    Args:
        entry_point: Main file to execute
        workspace_path: Path to workspace directory
        timeout: Execution timeout in seconds
        args: Command-line arguments
        
    Returns:
        ExecutionResult with stdout, stderr, exit code
    """
    start_time = time.time()
    
    # Build command
    cmd = ["python", entry_point]
    if args:
        cmd.extend(args)
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=workspace_path,
            env=os.environ.copy()
        )
        
        duration = time.time() - start_time
        
        return ExecutionResult(
            stdout=result.stdout,
            stderr=result.stderr,
            exit_code=result.returncode,
            duration_seconds=duration,
            timed_out=False
        )
        
    except subprocess.TimeoutExpired as e:
        duration = time.time() - start_time
        return ExecutionResult(
            stdout=e.stdout.decode() if e.stdout else "",
            stderr=e.stderr.decode() if e.stderr else "",
            exit_code=-1,
            duration_seconds=duration,
            timed_out=True
        )
        
    except Exception as e:
        duration = time.time() - start_time
        return ExecutionResult(
            stdout="",
            stderr=f"Execution error: {str(e)}",
            exit_code=-1,
            duration_seconds=duration,
            timed_out=False
        )


def run_tests(
    workspace_path: str = "./workspace",
    timeout: int = 60,
    test_pattern: str = "test_*.py"
) -> ExecutionResult:
    """
    Run pytest tests in workspace.
    
    Args:
        workspace_path: Path to workspace
        timeout: Execution timeout
        test_pattern: Pattern for test files
        
    Returns:
        ExecutionResult from pytest
    """
    start_time = time.time()
    
    # Check if pytest is available
    try:
        subprocess.run(
            ["pytest", "--version"],
            capture_output=True,
            timeout=5
        )
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return ExecutionResult(
            stdout="",
            stderr="pytest not installed. Run: pip install pytest",
            exit_code=-1,
            duration_seconds=0,
            timed_out=False
        )
    
    try:
        result = subprocess.run(
            ["pytest", "-v", "--tb=short", test_pattern],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=workspace_path
        )
        
        duration = time.time() - start_time
        
        return ExecutionResult(
            stdout=result.stdout,
            stderr=result.stderr,
            exit_code=result.returncode,
            duration_seconds=duration,
            timed_out=False
        )
        
    except subprocess.TimeoutExpired as e:
        duration = time.time() - start_time
        return ExecutionResult(
            stdout=e.stdout.decode() if e.stdout else "",
            stderr=e.stderr.decode() if e.stderr else "",
            exit_code=-1,
            duration_seconds=duration,
            timed_out=True
        )
        
    except Exception as e:
        duration = time.time() - start_time
        return ExecutionResult(
            stdout="",
            stderr=f"Test execution error: {str(e)}",
            exit_code=-1,
            duration_seconds=duration,
            timed_out=False
        )


def run_linter(
    workspace_path: str = "./workspace",
    files: list[str] = None
) -> ExecutionResult:
    """
    Run Python linter (flake8 or pylint).
    
    Args:
        workspace_path: Path to workspace
        files: Specific files to lint, or None for all .py files
        
    Returns:
        ExecutionResult from linter
    """
    start_time = time.time()
    
    # Try flake8 first, then pylint
    linters = [
        (["flake8", "--max-line-length=100"], "flake8"),
        (["pylint", "--max-line-length=100"], "pylint")
    ]
    
    for cmd, linter_name in linters:
        try:
            # Check if available
            subprocess.run(
                [cmd[0], "--version"],
                capture_output=True,
                timeout=5
            )
            
            # Add files to command
            full_cmd = cmd.copy()
            if files:
                full_cmd.extend(files)
            else:
                full_cmd.append(".")
            
            result = subprocess.run(
                full_cmd,
                capture_output=True,
                text=True,
                timeout=30,
                cwd=workspace_path
            )
            
            duration = time.time() - start_time
            
            return ExecutionResult(
                stdout=result.stdout,
                stderr=result.stderr,
                exit_code=result.returncode,
                duration_seconds=duration,
                timed_out=False
            )
            
        except (subprocess.TimeoutExpired, FileNotFoundError):
            continue
    
    # No linter available
    return ExecutionResult(
        stdout="",
        stderr="No linter installed. Run: pip install flake8",
        exit_code=-1,
        duration_seconds=0,
        timed_out=False
    )


def run_type_checker(
    workspace_path: str = "./workspace",
    files: list[str] = None
) -> ExecutionResult:
    """
    Run mypy type checking.
    
    Args:
        workspace_path: Path to workspace
        files: Specific files to check
        
    Returns:
        ExecutionResult from mypy
    """
    start_time = time.time()
    
    try:
        # Check if mypy is available
        subprocess.run(
            ["mypy", "--version"],
            capture_output=True,
            timeout=5
        )
        
        cmd = ["mypy", "--ignore-missing-imports"]
        if files:
            cmd.extend(files)
        else:
            cmd.append(".")
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=workspace_path
        )
        
        duration = time.time() - start_time
        
        return ExecutionResult(
            stdout=result.stdout,
            stderr=result.stderr,
            exit_code=result.returncode,
            duration_seconds=duration,
            timed_out=False
        )
        
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return ExecutionResult(
            stdout="",
            stderr="mypy not installed. Run: pip install mypy",
            exit_code=-1,
            duration_seconds=0,
            timed_out=False
        )
    except Exception as e:
        duration = time.time() - start_time
        return ExecutionResult(
            stdout="",
            stderr=f"Type checking error: {str(e)}",
            exit_code=-1,
            duration_seconds=duration,
            timed_out=False
        )


def check_syntax(file_path: str) -> tuple[bool, Optional[str]]:
    """
    Check Python syntax without executing.
    
    Args:
        file_path: Path to Python file
        
    Returns:
        (is_valid, error_message)
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            code = f.read()
        
        compile(code, file_path, 'exec')
        return True, None
        
    except SyntaxError as e:
        return False, f"Syntax error at line {e.lineno}: {e.msg}"
        
    except Exception as e:
        return False, f"Error checking syntax: {str(e)}"


def validate_imports(file_path: str, workspace_path: str) -> list[str]:
    """
    Check if all imports in a file can be resolved.
    
    Args:
        file_path: Path to Python file
        workspace_path: Workspace root
        
    Returns:
        List of missing imports
    """
    missing = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            code = f.read()
        
        # Extract import statements
        import_lines = [
            line.strip()
            for line in code.split('\n')
            if line.strip().startswith(('import ', 'from '))
        ]
        
        # Try to compile and catch ImportErrors
        for line in import_lines:
            try:
                exec(line, {}, {})
            except ImportError as e:
                missing.append(str(e))
            except:
                pass  # Other errors are fine, we only care about imports
                
    except Exception:
        pass
    
    return missing
