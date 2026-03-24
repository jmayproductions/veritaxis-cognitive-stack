# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Execution Log
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Callable
from enum import Enum
import uuid


class LogLevel(str, Enum):
    """Log levels."""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class LogEntry:
    """Single log entry."""
    entry_id: str
    timestamp: datetime
    level: LogLevel
    message: str
    component: str
    execution_id: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    trace_id: Optional[str] = None


class ExecutionLog:
    """
    Structured logging for execution.
    
    Provides:
    - Level-based logging
    - Component tracking
    - Structured metadata
    - Log streaming
    """
    
    def __init__(
        self,
        execution_id: Optional[str] = None,
        min_level: LogLevel = LogLevel.INFO,
    ):
        self._execution_id = execution_id or str(uuid.uuid4())
        self._min_level = min_level
        self._entries: List[LogEntry] = []
        self._handlers: List[Callable[[LogEntry], None]] = []
        self._level_order = {
            LogLevel.DEBUG: 0,
            LogLevel.INFO: 1,
            LogLevel.WARNING: 2,
            LogLevel.ERROR: 3,
            LogLevel.CRITICAL: 4,
        }
    
    @property
    def execution_id(self) -> str:
        return self._execution_id
    
    def add_handler(self, handler: Callable[[LogEntry], None]) -> None:
        """Add a log handler."""
        self._handlers.append(handler)
    
    def _should_log(self, level: LogLevel) -> bool:
        """Check if level should be logged."""
        return self._level_order[level] >= self._level_order[self._min_level]
    
    def _log(
        self,
        level: LogLevel,
        message: str,
        component: str,
        metadata: Optional[Dict[str, Any]] = None,
        trace_id: Optional[str] = None,
    ) -> Optional[LogEntry]:
        """Internal log method."""
        if not self._should_log(level):
            return None
        
        entry = LogEntry(
            entry_id=str(uuid.uuid4()),
            timestamp=datetime.now(),
            level=level,
            message=message,
            component=component,
            execution_id=self._execution_id,
            metadata=metadata or {},
            trace_id=trace_id,
        )
        
        self._entries.append(entry)
        
        # Call handlers
        for handler in self._handlers:
            try:
                handler(entry)
            except Exception:
                pass
        
        return entry
    
    def debug(
        self,
        message: str,
        component: str = "system",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Optional[LogEntry]:
        """Log debug message."""
        return self._log(LogLevel.DEBUG, message, component, metadata)
    
    def info(
        self,
        message: str,
        component: str = "system",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Optional[LogEntry]:
        """Log info message."""
        return self._log(LogLevel.INFO, message, component, metadata)
    
    def warning(
        self,
        message: str,
        component: str = "system",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Optional[LogEntry]:
        """Log warning message."""
        return self._log(LogLevel.WARNING, message, component, metadata)
    
    def error(
        self,
        message: str,
        component: str = "system",
        metadata: Optional[Dict[str, Any]] = None,
        error: Optional[Exception] = None,
    ) -> Optional[LogEntry]:
        """Log error message."""
        meta = metadata or {}
        if error:
            meta["error_type"] = type(error).__name__
            meta["error_message"] = str(error)
        return self._log(LogLevel.ERROR, message, component, meta)
    
    def critical(
        self,
        message: str,
        component: str = "system",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Optional[LogEntry]:
        """Log critical message."""
        return self._log(LogLevel.CRITICAL, message, component, metadata)
    
    def get_entries(
        self,
        level: Optional[LogLevel] = None,
        component: Optional[str] = None,
        limit: int = 100,
    ) -> List[LogEntry]:
        """Get log entries with optional filters."""
        entries = self._entries
        
        if level:
            entries = [e for e in entries if e.level == level]
        if component:
            entries = [e for e in entries if e.component == component]
        
        return entries[-limit:]
    
    def get_errors(self) -> List[LogEntry]:
        """Get all error and critical entries."""
        return [
            e for e in self._entries
            if e.level in (LogLevel.ERROR, LogLevel.CRITICAL)
        ]
    
    def get_by_trace(self, trace_id: str) -> List[LogEntry]:
        """Get entries for a trace ID."""
        return [e for e in self._entries if e.trace_id == trace_id]
    
    def set_min_level(self, level: LogLevel) -> None:
        """Set minimum log level."""
        self._min_level = level
    
    def clear(self) -> None:
        """Clear all entries."""
        self._entries.clear()
    
    def get_summary(self) -> Dict[str, Any]:
        """Get logging summary."""
        level_counts = {}
        for entry in self._entries:
            level = entry.level.value
            level_counts[level] = level_counts.get(level, 0) + 1
        
        component_counts = {}
        for entry in self._entries:
            comp = entry.component
            component_counts[comp] = component_counts.get(comp, 0) + 1
        
        return {
            "total_entries": len(self._entries),
            "level_counts": level_counts,
            "component_counts": component_counts,
            "min_level": self._min_level.value,
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "execution_id": self._execution_id,
            "entries": [
                {
                    "entry_id": e.entry_id,
                    "timestamp": e.timestamp.isoformat(),
                    "level": e.level.value,
                    "message": e.message,
                    "component": e.component,
                    "metadata": e.metadata,
                }
                for e in self._entries
            ],
        }
