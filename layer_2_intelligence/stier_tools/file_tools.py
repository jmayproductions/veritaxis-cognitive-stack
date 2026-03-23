# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - File Tools
# ═══════════════════════════════════════════════════════════════════════════════
# Tools for file system operations with sandboxing.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import os
from pathlib import Path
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
# FILE READ TOOL
# ═══════════════════════════════════════════════════════════════════════════════

class FileReadTool(BaseTool):
    """
    Read content from a file within allowed directories.
    
    Example:
        tool = FileReadTool(allowed_dirs=["/workspace"])
        result = await tool.execute({"path": "/workspace/README.md"})
    """
    
    MODULE_NAME: ClassVar[str] = "FileReadTool"
    SCHEMA: ClassVar[ToolSchema] = ToolSchema(
        name="file_read",
        description="Read the contents of a file. Only files within allowed directories can be read.",
        parameters=[
            ToolParameter(
                name="path",
                type="string",
                description="The file path to read",
                required=True,
            ),
            ToolParameter(
                name="start_line",
                type="integer",
                description="Starting line number (1-indexed, optional)",
                required=False,
            ),
            ToolParameter(
                name="end_line",
                type="integer",
                description="Ending line number (inclusive, optional)",
                required=False,
            ),
        ],
        category=ToolCategory.FILESYSTEM,
        risk_level=ToolRiskLevel.MEDIUM,
    )
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"tool", "file", "read"}
    
    def __init__(
        self,
        allowed_dirs: Optional[List[str]] = None,
        max_file_size: int = 1024 * 1024,  # 1MB default
        **kwargs,
    ):
        """
        Initialize file read tool.
        
        Args:
            allowed_dirs: List of directories where reading is allowed
            max_file_size: Maximum file size to read in bytes
            **kwargs: Additional BaseTool arguments
        """
        super().__init__(**kwargs)
        self._allowed_dirs = [Path(d).resolve() for d in (allowed_dirs or ["."])]
        self._max_file_size = max_file_size
    
    def _is_path_allowed(self, path: Path) -> bool:
        """Check if path is within allowed directories."""
        resolved = path.resolve()
        for allowed in self._allowed_dirs:
            try:
                resolved.relative_to(allowed)
                return True
            except ValueError:
                continue
        return False
    
    async def _execute(
        self,
        path: str,
        start_line: Optional[int] = None,
        end_line: Optional[int] = None,
        **kwargs,
    ) -> Result[ToolResult, Exception]:
        """Read file content."""
        file_path = Path(path)
        
        # Security check
        if not self._is_path_allowed(file_path):
            return Ok(ToolResult(
                success=False,
                output=None,
                error=f"Access denied: {path} is not in allowed directories",
            ))
        
        if not file_path.exists():
            return Ok(ToolResult(
                success=False,
                output=None,
                error=f"File not found: {path}",
            ))
        
        if not file_path.is_file():
            return Ok(ToolResult(
                success=False,
                output=None,
                error=f"Not a file: {path}",
            ))
        
        # Check file size
        file_size = file_path.stat().st_size
        if file_size > self._max_file_size:
            return Ok(ToolResult(
                success=False,
                output=None,
                error=f"File too large: {file_size} bytes (max: {self._max_file_size})",
            ))
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                if start_line is not None or end_line is not None:
                    lines = f.readlines()
                    start_idx = (start_line - 1) if start_line else 0
                    end_idx = end_line if end_line else len(lines)
                    content = ''.join(lines[start_idx:end_idx])
                else:
                    content = f.read()
            
            return Ok(ToolResult(
                success=True,
                output=content,
                metadata={
                    "path": str(file_path.resolve()),
                    "size_bytes": file_size,
                    "line_range": f"{start_line or 1}-{end_line or 'end'}",
                },
            ))
            
        except Exception as e:
            return Ok(ToolResult(
                success=False,
                output=None,
                error=f"Error reading file: {e}",
            ))


# ═══════════════════════════════════════════════════════════════════════════════
# FILE WRITE TOOL
# ═══════════════════════════════════════════════════════════════════════════════

class FileWriteTool(BaseTool):
    """
    Write content to a file within allowed directories.
    
    Example:
        tool = FileWriteTool(allowed_dirs=["/workspace"])
        result = await tool.execute({
            "path": "/workspace/output.txt",
            "content": "Hello, world!"
        })
    """
    
    MODULE_NAME: ClassVar[str] = "FileWriteTool"
    SCHEMA: ClassVar[ToolSchema] = ToolSchema(
        name="file_write",
        description="Write content to a file. Only files within allowed directories can be written.",
        parameters=[
            ToolParameter(
                name="path",
                type="string",
                description="The file path to write to",
                required=True,
            ),
            ToolParameter(
                name="content",
                type="string",
                description="The content to write",
                required=True,
            ),
            ToolParameter(
                name="mode",
                type="string",
                description="Write mode: 'overwrite' or 'append' (default: overwrite)",
                required=False,
                default="overwrite",
            ),
            ToolParameter(
                name="create_dirs",
                type="boolean",
                description="Create parent directories if they don't exist (default: true)",
                required=False,
                default=True,
            ),
        ],
        category=ToolCategory.FILESYSTEM,
        risk_level=ToolRiskLevel.HIGH,
    )
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"tool", "file", "write"}
    
    def __init__(
        self,
        allowed_dirs: Optional[List[str]] = None,
        max_file_size: int = 10 * 1024 * 1024,  # 10MB default
        **kwargs,
    ):
        """
        Initialize file write tool.
        
        Args:
            allowed_dirs: List of directories where writing is allowed
            max_file_size: Maximum file size to write in bytes
            **kwargs: Additional BaseTool arguments
        """
        super().__init__(**kwargs)
        self._allowed_dirs = [Path(d).resolve() for d in (allowed_dirs or ["."])]
        self._max_file_size = max_file_size
    
    def _is_path_allowed(self, path: Path) -> bool:
        """Check if path is within allowed directories."""
        resolved = path.resolve() if path.exists() else path.parent.resolve() / path.name
        for allowed in self._allowed_dirs:
            try:
                resolved.relative_to(allowed)
                return True
            except ValueError:
                continue
        return False
    
    async def _execute(
        self,
        path: str,
        content: str,
        mode: str = "overwrite",
        create_dirs: bool = True,
        **kwargs,
    ) -> Result[ToolResult, Exception]:
        """Write file content."""
        file_path = Path(path)
        
        # Security check
        if not self._is_path_allowed(file_path):
            return Ok(ToolResult(
                success=False,
                output=None,
                error=f"Access denied: {path} is not in allowed directories",
            ))
        
        # Check content size
        content_size = len(content.encode('utf-8'))
        if content_size > self._max_file_size:
            return Ok(ToolResult(
                success=False,
                output=None,
                error=f"Content too large: {content_size} bytes (max: {self._max_file_size})",
            ))
        
        try:
            # Create directories if needed
            if create_dirs:
                file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write content
            file_mode = 'a' if mode == 'append' else 'w'
            with open(file_path, file_mode, encoding='utf-8') as f:
                f.write(content)
            
            return Ok(ToolResult(
                success=True,
                output=f"Successfully wrote {content_size} bytes to {path}",
                metadata={
                    "path": str(file_path.resolve()),
                    "size_bytes": content_size,
                    "mode": mode,
                },
            ))
            
        except Exception as e:
            return Ok(ToolResult(
                success=False,
                output=None,
                error=f"Error writing file: {e}",
            ))


# ═══════════════════════════════════════════════════════════════════════════════
# FILE LIST TOOL
# ═══════════════════════════════════════════════════════════════════════════════

class FileListTool(BaseTool):
    """
    List files in a directory.
    
    Example:
        tool = FileListTool(allowed_dirs=["/workspace"])
        result = await tool.execute({"path": "/workspace", "pattern": "*.py"})
    """
    
    MODULE_NAME: ClassVar[str] = "FileListTool"
    SCHEMA: ClassVar[ToolSchema] = ToolSchema(
        name="file_list",
        description="List files and directories in a path. Supports glob patterns.",
        parameters=[
            ToolParameter(
                name="path",
                type="string",
                description="The directory path to list",
                required=True,
            ),
            ToolParameter(
                name="pattern",
                type="string",
                description="Glob pattern to filter files (e.g., '*.py', default: '*')",
                required=False,
                default="*",
            ),
            ToolParameter(
                name="recursive",
                type="boolean",
                description="Whether to list recursively (default: false)",
                required=False,
                default=False,
            ),
        ],
        category=ToolCategory.FILESYSTEM,
        risk_level=ToolRiskLevel.LOW,
    )
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"tool", "file", "list"}
    
    def __init__(
        self,
        allowed_dirs: Optional[List[str]] = None,
        max_results: int = 1000,
        **kwargs,
    ):
        """
        Initialize file list tool.
        
        Args:
            allowed_dirs: List of directories where listing is allowed
            max_results: Maximum number of results to return
            **kwargs: Additional BaseTool arguments
        """
        super().__init__(**kwargs)
        self._allowed_dirs = [Path(d).resolve() for d in (allowed_dirs or ["."])]
        self._max_results = max_results
    
    def _is_path_allowed(self, path: Path) -> bool:
        """Check if path is within allowed directories."""
        resolved = path.resolve()
        for allowed in self._allowed_dirs:
            try:
                resolved.relative_to(allowed)
                return True
            except ValueError:
                continue
        return False
    
    async def _execute(
        self,
        path: str,
        pattern: str = "*",
        recursive: bool = False,
        **kwargs,
    ) -> Result[ToolResult, Exception]:
        """List directory contents."""
        dir_path = Path(path)
        
        # Security check
        if not self._is_path_allowed(dir_path):
            return Ok(ToolResult(
                success=False,
                output=None,
                error=f"Access denied: {path} is not in allowed directories",
            ))
        
        if not dir_path.exists():
            return Ok(ToolResult(
                success=False,
                output=None,
                error=f"Directory not found: {path}",
            ))
        
        if not dir_path.is_dir():
            return Ok(ToolResult(
                success=False,
                output=None,
                error=f"Not a directory: {path}",
            ))
        
        try:
            if recursive:
                glob_pattern = f"**/{pattern}"
            else:
                glob_pattern = pattern
            
            items = []
            for item in dir_path.glob(glob_pattern):
                if len(items) >= self._max_results:
                    break
                
                items.append({
                    "name": item.name,
                    "path": str(item.relative_to(dir_path)),
                    "type": "directory" if item.is_dir() else "file",
                    "size": item.stat().st_size if item.is_file() else None,
                })
            
            return Ok(ToolResult(
                success=True,
                output=items,
                metadata={
                    "path": str(dir_path.resolve()),
                    "pattern": pattern,
                    "recursive": recursive,
                    "count": len(items),
                    "truncated": len(items) >= self._max_results,
                },
            ))
            
        except Exception as e:
            return Ok(ToolResult(
                success=False,
                output=None,
                error=f"Error listing directory: {e}",
            ))
