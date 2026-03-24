"""
Safety rails and tools for the autonomous coding agent.

Prevents: self-DDOS, file system corruption, infinite loops, resource exhaustion.
"""

import os
import shutil
from pathlib import Path
from typing import List, Optional
import subprocess


class SafetyViolation(Exception):
    """Raised when a safety check fails."""
    pass


class Sandbox:
    """
    File system sandbox for safe code execution.
    
    Restricts file operations to allowed paths.
    """
    
    def __init__(self, workspace_root: str, allowed_paths: List[str] = None):
        self.workspace_root = Path(workspace_root).resolve()
        self.allowed_paths = [
            Path(p).resolve() for p in (allowed_paths or [str(self.workspace_root)])
        ]
        
        # Create workspace if it doesn't exist
        self.workspace_root.mkdir(parents=True, exist_ok=True)
    
    def is_path_allowed(self, path: str | Path) -> bool:
        """Check if a path is within allowed boundaries."""
        path = Path(path).resolve()
        
        return any(
            path == allowed or allowed in path.parents
            for allowed in self.allowed_paths
        )
    
    def safe_write(self, filepath: str, content: str):
        """Safely write a file within sandbox."""
        path = Path(filepath).resolve()
        
        if not self.is_path_allowed(path):
            raise SafetyViolation(
                f"Cannot write outside sandbox: {path}"
            )
        
        # Create parent directories
        path.parent.mkdir(parents=True, exist_ok=True)
        
        # Check file size
        if len(content.encode()) > 10 * 1024 * 1024:  # 10MB
            raise SafetyViolation(
                f"File too large: {len(content.encode())} bytes"
            )
        
        # Write file
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def safe_read(self, filepath: str) -> str:
        """Safely read a file within sandbox."""
        path = Path(filepath).resolve()
        
        if not self.is_path_allowed(path):
            raise SafetyViolation(
                f"Cannot read outside sandbox: {path}"
            )
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def list_files(self, pattern: str = "*.py") -> List[Path]:
        """List files in workspace."""
        return list(self.workspace_root.glob(pattern))
    
    def get_workspace_snapshot(self) -> dict[str, str]:
        """Get all Python files in workspace."""
        snapshot = {}
        
        for py_file in self.workspace_root.rglob("*.py"):
            if self.is_path_allowed(py_file):
                try:
                    relative = py_file.relative_to(self.workspace_root)
                    snapshot[str(relative)] = self.safe_read(py_file)
                except Exception:
                    pass
        
        return snapshot
    
    def check_workspace_size(self, max_mb: int = 100) -> tuple[bool, float]:
        """Check if workspace is within size limits."""
        total_size = 0
        
        for path in self.workspace_root.rglob("*"):
            if path.is_file():
                total_size += path.stat().st_size
        
        size_mb = total_size / (1024 * 1024)
        return size_mb <= max_mb, size_mb
    
    def clear_workspace(self):
        """Clear all files in workspace (dangerous!)."""
        for item in self.workspace_root.iterdir():
            if item.is_file():
                item.unlink()
            elif item.is_dir() and item.name != '.agent_memory':
                shutil.rmtree(item)


class CommandFilter:
    """
    Filters and validates commands before execution.
    """
    
    def __init__(self, allowed_commands: List[str] = None):
        self.allowed_commands = set(allowed_commands or [
            "python", "pytest", "pip", "git", "ls", "cat", "grep", "find"
        ])
    
    def is_command_allowed(self, command: str | List[str]) -> bool:
        """Check if a command is on the allowlist."""
        if isinstance(command, str):
            command = command.split()
        
        if not command:
            return False
        
        base_command = command[0].lower()
        
        # Remove path components
        base_command = Path(base_command).name
        
        return base_command in self.allowed_commands
    
    def validate_command(self, command: str | List[str]):
        """Validate command or raise exception."""
        if not self.is_command_allowed(command):
            cmd_str = ' '.join(command) if isinstance(command, list) else command
            raise SafetyViolation(
                f"Command not allowed: {cmd_str}\n"
                f"Allowed: {', '.join(sorted(self.allowed_commands))}"
            )


class ResourceMonitor:
    """
    Monitors resource usage to prevent exhaustion.
    """
    
    def __init__(
        self,
        max_iterations: int = 50,
        max_tokens: int = 1_000_000,
        max_time_seconds: int = 3600
    ):
        self.max_iterations = max_iterations
        self.max_tokens = max_tokens
        self.max_time_seconds = max_time_seconds
        
        self.iteration_count = 0
        self.token_count = 0
        self.start_time = None
    
    def start(self):
        """Start monitoring."""
        import time
        self.start_time = time.time()
        self.iteration_count = 0
        self.token_count = 0
    
    def check_iteration(self):
        """Check iteration limit."""
        self.iteration_count += 1
        
        if self.iteration_count > self.max_iterations:
            raise SafetyViolation(
                f"Max iterations exceeded: {self.iteration_count}"
            )
    
    def check_tokens(self, tokens_used: int):
        """Check token budget."""
        self.token_count += tokens_used
        
        if self.token_count > self.max_tokens:
            raise SafetyViolation(
                f"Token budget exceeded: {self.token_count}/{self.max_tokens}"
            )
    
    def check_time(self):
        """Check time limit."""
        if self.start_time is None:
            return
        
        import time
        elapsed = time.time() - self.start_time
        
        if elapsed > self.max_time_seconds:
            raise SafetyViolation(
                f"Time limit exceeded: {elapsed:.0f}s/{self.max_time_seconds}s"
            )
    
    def check_all(self, tokens_used: int = 0):
        """Run all safety checks."""
        self.check_iteration()
        self.check_tokens(tokens_used)
        self.check_time()


class DiffWriter:
    """
    Writes files using diff-based approach for safety.
    
    Creates backups and allows rollback.
    """
    
    def __init__(self, workspace_root: str):
        self.workspace_root = Path(workspace_root)
        self.backup_dir = self.workspace_root / ".backups"
        self.backup_dir.mkdir(parents=True, exist_ok=True)
    
    def write_with_backup(self, filepath: str, new_content: str) -> str:
        """Write file and create backup of old version."""
        path = Path(filepath)
        
        # Create backup if file exists
        if path.exists():
            backup_path = self._create_backup(path)
        else:
            backup_path = None
        
        # Write new content
        with open(path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        return str(backup_path) if backup_path else ""
    
    def rollback(self, filepath: str):
        """Restore file from most recent backup."""
        path = Path(filepath)
        
        # Find most recent backup
        backups = sorted(
            self.backup_dir.glob(f"{path.name}.backup.*"),
            key=lambda p: p.stat().st_mtime,
            reverse=True
        )
        
        if not backups:
            raise FileNotFoundError(f"No backup found for {filepath}")
        
        # Restore from backup
        shutil.copy(backups[0], path)
        return str(backups[0])
    
    def _create_backup(self, filepath: Path) -> Path:
        """Create timestamped backup of file."""
        from datetime import datetime
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{filepath.name}.backup.{timestamp}"
        backup_path = self.backup_dir / backup_name
        
        shutil.copy(filepath, backup_path)
        return backup_path
    
    def get_diff(self, old_content: str, new_content: str) -> str:
        """Get diff between old and new content."""
        import difflib
        
        old_lines = old_content.splitlines(keepends=True)
        new_lines = new_content.splitlines(keepends=True)
        
        diff = difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile="old",
            tofile="new",
            lineterm=""
        )
        
        return ''.join(diff)


def estimate_tokens(text: str) -> int:
    """
    Estimate token count for text.
    
    Rough approximation: 1 token ≈ 4 characters.
    """
    return len(text) // 4


def truncate_output(output: str, max_lines: int = 100) -> str:
    """Truncate long output for display."""
    lines = output.split('\n')
    
    if len(lines) <= max_lines:
        return output
    
    keep = max_lines // 2
    return '\n'.join([
        *lines[:keep],
        f"\n... [{len(lines) - max_lines} lines truncated] ...\n",
        *lines[-keep:]
    ])
