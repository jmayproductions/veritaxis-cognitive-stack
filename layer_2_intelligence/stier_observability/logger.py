# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Structured Logger
# ═══════════════════════════════════════════════════════════════════════════════
# Structured logging with context propagation.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import json
import logging
import sys
from dataclasses import dataclass, field
from datetime import datetime
from enum import IntEnum
from typing import Any, Callable, ClassVar, Dict, List, Optional, TextIO


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class LogLevel(IntEnum):
    """Log levels."""
    DEBUG = 10
    INFO = 20
    WARNING = 30
    ERROR = 40
    CRITICAL = 50


@dataclass
class LogEntry:
    """A structured log entry."""
    timestamp: datetime
    level: LogLevel
    message: str
    logger_name: str
    context: Dict[str, Any] = field(default_factory=dict)
    trace_id: Optional[str] = None
    span_id: Optional[str] = None
    exception: Optional[str] = None
    extra: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        d = {
            "timestamp": self.timestamp.isoformat(),
            "level": self.level.name,
            "message": self.message,
            "logger": self.logger_name,
        }
        
        if self.context:
            d["context"] = self.context
        if self.trace_id:
            d["trace_id"] = self.trace_id
        if self.span_id:
            d["span_id"] = self.span_id
        if self.exception:
            d["exception"] = self.exception
        if self.extra:
            d.update(self.extra)
        
        return d
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())


@dataclass
class LoggerConfig:
    """Configuration for structured logger."""
    name: str = "s_tier_llm"
    level: LogLevel = LogLevel.INFO
    format: str = "json"  # json, text
    output: str = "stdout"  # stdout, stderr, file
    file_path: Optional[str] = None
    include_timestamp: bool = True
    include_trace: bool = True
    max_message_length: int = 10000


# ═══════════════════════════════════════════════════════════════════════════════
# FORMATTERS
# ═══════════════════════════════════════════════════════════════════════════════

class LogFormatter:
    """Base log formatter."""
    
    def format(self, entry: LogEntry) -> str:
        raise NotImplementedError


class JSONFormatter(LogFormatter):
    """JSON log formatter."""
    
    def format(self, entry: LogEntry) -> str:
        return entry.to_json()


class TextFormatter(LogFormatter):
    """Text log formatter."""
    
    def format(self, entry: LogEntry) -> str:
        parts = [
            entry.timestamp.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
            f"[{entry.level.name:8}]",
            f"[{entry.logger_name}]",
        ]
        
        if entry.trace_id:
            parts.append(f"[{entry.trace_id[:8]}]")
        
        parts.append(entry.message)
        
        if entry.context:
            ctx_str = " ".join(f"{k}={v}" for k, v in entry.context.items())
            parts.append(f"| {ctx_str}")
        
        if entry.exception:
            parts.append(f"\n{entry.exception}")
        
        return " ".join(parts)


# ═══════════════════════════════════════════════════════════════════════════════
# STRUCTURED LOGGER
# ═══════════════════════════════════════════════════════════════════════════════

class StructuredLogger:
    """
    Structured logger with context propagation.
    
    Features:
    - JSON and text output formats
    - Context binding
    - Trace correlation
    - Multiple output targets
    
    Example:
        logger = StructuredLogger("my_service")
        
        # Basic logging
        logger.info("Request received", path="/api/chat")
        
        # With bound context
        with logger.bind(user_id="123"):
            logger.info("Processing request")
    """
    
    _instances: ClassVar[Dict[str, 'StructuredLogger']] = {}
    
    def __init__(
        self,
        name: str = "s_tier_llm",
        config: Optional[LoggerConfig] = None,
    ):
        """
        Initialize the logger.
        
        Args:
            name: Logger name
            config: Logger configuration
        """
        self._name = name
        self._config = config or LoggerConfig(name=name)
        self._context: Dict[str, Any] = {}
        self._handlers: List[Callable[[LogEntry], None]] = []
        self._output: Optional[TextIO] = None
        
        # Set up formatter
        if self._config.format == "json":
            self._formatter = JSONFormatter()
        else:
            self._formatter = TextFormatter()
        
        # Set up output
        self._setup_output()
        
        # Register instance
        StructuredLogger._instances[name] = self
    
    def _setup_output(self) -> None:
        """Set up output target."""
        if self._config.output == "stdout":
            self._output = sys.stdout
        elif self._config.output == "stderr":
            self._output = sys.stderr
        elif self._config.output == "file" and self._config.file_path:
            self._output = open(self._config.file_path, 'a', encoding='utf-8')
    
    @classmethod
    def get(cls, name: str = "s_tier_llm") -> 'StructuredLogger':
        """Get or create a logger by name."""
        if name not in cls._instances:
            cls._instances[name] = StructuredLogger(name)
        return cls._instances[name]
    
    def bind(self, **context) -> 'BoundLogger':
        """Create a bound logger with additional context."""
        return BoundLogger(self, context)
    
    def add_handler(self, handler: Callable[[LogEntry], None]) -> None:
        """Add a log handler."""
        self._handlers.append(handler)
    
    def _log(
        self,
        level: LogLevel,
        message: str,
        exception: Optional[Exception] = None,
        trace_id: Optional[str] = None,
        span_id: Optional[str] = None,
        **kwargs,
    ) -> None:
        """Internal log method."""
        if level < self._config.level:
            return
        
        # Truncate message if needed
        if len(message) > self._config.max_message_length:
            message = message[:self._config.max_message_length] + "..."
        
        # Build entry
        entry = LogEntry(
            timestamp=datetime.utcnow(),
            level=level,
            message=message,
            logger_name=self._name,
            context={**self._context},
            trace_id=trace_id,
            span_id=span_id,
            exception=str(exception) if exception else None,
            extra=kwargs,
        )
        
        # Format and output
        formatted = self._formatter.format(entry)
        
        if self._output:
            self._output.write(formatted + "\n")
            self._output.flush()
        
        # Call handlers
        for handler in self._handlers:
            try:
                handler(entry)
            except Exception:
                pass  # Don't let handler errors break logging
    
    def debug(self, message: str, **kwargs) -> None:
        """Log at DEBUG level."""
        self._log(LogLevel.DEBUG, message, **kwargs)
    
    def info(self, message: str, **kwargs) -> None:
        """Log at INFO level."""
        self._log(LogLevel.INFO, message, **kwargs)
    
    def warning(self, message: str, **kwargs) -> None:
        """Log at WARNING level."""
        self._log(LogLevel.WARNING, message, **kwargs)
    
    def error(self, message: str, exception: Optional[Exception] = None, **kwargs) -> None:
        """Log at ERROR level."""
        self._log(LogLevel.ERROR, message, exception=exception, **kwargs)
    
    def critical(self, message: str, exception: Optional[Exception] = None, **kwargs) -> None:
        """Log at CRITICAL level."""
        self._log(LogLevel.CRITICAL, message, exception=exception, **kwargs)
    
    def close(self) -> None:
        """Close the logger."""
        if self._output and self._output not in (sys.stdout, sys.stderr):
            self._output.close()


class BoundLogger:
    """Logger with bound context."""
    
    def __init__(
        self,
        parent: StructuredLogger,
        context: Dict[str, Any],
    ):
        self._parent = parent
        self._context = context
        self._original_context = parent._context.copy()
    
    def __enter__(self) -> 'BoundLogger':
        self._parent._context.update(self._context)
        return self
    
    def __exit__(self, *args) -> None:
        self._parent._context = self._original_context
    
    def debug(self, message: str, **kwargs) -> None:
        self._parent.debug(message, **{**self._context, **kwargs})
    
    def info(self, message: str, **kwargs) -> None:
        self._parent.info(message, **{**self._context, **kwargs})
    
    def warning(self, message: str, **kwargs) -> None:
        self._parent.warning(message, **{**self._context, **kwargs})
    
    def error(self, message: str, **kwargs) -> None:
        self._parent.error(message, **{**self._context, **kwargs})
    
    def critical(self, message: str, **kwargs) -> None:
        self._parent.critical(message, **{**self._context, **kwargs})
