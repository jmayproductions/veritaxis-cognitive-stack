"""
AgentLogger - Comprehensive Logging System
===========================================

Industry-grade logging with structured output, performance tracking,
and integration with monitoring systems.
"""

import logging
import json
import time
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
from enum import Enum
import sys


class LogLevel(Enum):
    """Log severity levels"""
    DEBUG = logging.DEBUG
    INFO = logging.INFO
    WARNING = logging.WARNING
    ERROR = logging.ERROR
    CRITICAL = logging.CRITICAL


class LogContext:
    """Contextual logging information"""
    def __init__(self):
        self.command_id: Optional[str] = None
        self.module_name: Optional[str] = None
        self.session_id: Optional[str] = None
        self.user_id: Optional[str] = None
        self.start_time: Optional[float] = None
        self.metadata: Dict[str, Any] = {}


class AgentLogger:
    """
    Production-grade logging system for Blender Agent.
    
    Features:
    - Structured JSON logging for machine parsing
    - Human-readable console output
    - Performance tracking with timing
    - Context propagation across modules
    - Log rotation and archival
    - Integration with external monitoring (optional)
    """
    
    def __init__(
        self,
        name: str = "BlenderAgent",
        log_dir: Optional[Path] = None,
        log_level: LogLevel = LogLevel.INFO,
        enable_console: bool = True,
        enable_file: bool = True,
        structured_format: bool = True
    ):
        self.name = name
        self.log_dir = Path(log_dir) if log_dir else Path.cwd() / "logs"
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        self.structured_format = structured_format
        self.context = LogContext()
        
        # Create logger
        self.logger = logging.getLogger(name)
        self.logger.setLevel(log_level.value)
        self.logger.handlers.clear()
        
        # Console handler
        if enable_console:
            self._setup_console_handler()
        
        # File handlers
        if enable_file:
            self._setup_file_handlers()
        
        # Performance tracking
        self.timers: Dict[str, float] = {}
        self.metrics: Dict[str, List[float]] = {}
    
    def _setup_console_handler(self):
        """Setup colorized console output"""
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        
        if self.structured_format:
            console_handler.setFormatter(StructuredFormatter())
        else:
            console_handler.setFormatter(ColoredFormatter(
                '%(asctime)s [%(levelname)s] %(name)s: %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            ))
        
        self.logger.addHandler(console_handler)
    
    def _setup_file_handlers(self):
        """Setup rotating file handlers"""
        from logging.handlers import RotatingFileHandler
        
        # Main log file
        main_log = self.log_dir / f"{self.name}.log"
        main_handler = RotatingFileHandler(
            main_log,
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        main_handler.setLevel(logging.DEBUG)
        main_handler.setFormatter(JSONFormatter())
        self.logger.addHandler(main_handler)
        
        # Error log file
        error_log = self.log_dir / f"{self.name}_errors.log"
        error_handler = RotatingFileHandler(
            error_log,
            maxBytes=5*1024*1024,  # 5MB
            backupCount=3
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(JSONFormatter())
        self.logger.addHandler(error_handler)
        
        # Performance log
        perf_log = self.log_dir / f"{self.name}_performance.log"
        self.perf_handler = RotatingFileHandler(
            perf_log,
            maxBytes=5*1024*1024,
            backupCount=3
        )
        self.perf_handler.setLevel(logging.INFO)
        self.perf_handler.setFormatter(JSONFormatter())
    
    def debug(self, message: str, **kwargs):
        """Log debug message"""
        self._log(logging.DEBUG, message, **kwargs)
    
    def info(self, message: str, **kwargs):
        """Log info message"""
        self._log(logging.INFO, message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message"""
        self._log(logging.WARNING, message, **kwargs)
    
    def error(self, message: str, exc_info: bool = False, **kwargs):
        """Log error message"""
        self._log(logging.ERROR, message, exc_info=exc_info, **kwargs)
    
    def critical(self, message: str, exc_info: bool = True, **kwargs):
        """Log critical error"""
        self._log(logging.CRITICAL, message, exc_info=exc_info, **kwargs)
    
    def _log(self, level: int, message: str, exc_info: bool = False, **kwargs):
        """Internal logging with context injection"""
        extra = {
            'command_id': self.context.command_id,
            'module_name': self.context.module_name,
            'session_id': self.context.session_id,
            'timestamp': datetime.utcnow().isoformat(),
            **kwargs
        }
        
        self.logger.log(level, message, extra=extra, exc_info=exc_info)
    
    def start_timer(self, name: str):
        """Start a performance timer"""
        self.timers[name] = time.perf_counter()
    
    def stop_timer(self, name: str) -> float:
        """Stop timer and log duration"""
        if name not in self.timers:
            self.warning(f"Timer '{name}' was not started")
            return 0.0
        
        duration = time.perf_counter() - self.timers[name]
        del self.timers[name]
        
        # Track metrics
        if name not in self.metrics:
            self.metrics[name] = []
        self.metrics[name].append(duration)
        
        self.info(
            f"Timer '{name}' completed",
            duration=duration,
            duration_ms=duration * 1000,
            metric_name=name
        )
        
        return duration
    
    def log_performance(self, operation: str, duration: float, **metadata):
        """Log performance metrics"""
        perf_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'operation': operation,
            'duration': duration,
            'duration_ms': duration * 1000,
            'context': {
                'command_id': self.context.command_id,
                'module_name': self.context.module_name,
                'session_id': self.context.session_id
            },
            'metadata': metadata
        }
        
        record = logging.LogRecord(
            self.name, logging.INFO, "", 0, 
            json.dumps(perf_data), (), None
        )
        self.perf_handler.emit(record)
    
    def log_command_start(self, command: str, module: str, params: Dict[str, Any]):
        """Log command execution start"""
        self.context.command_id = f"{module}.{command}_{int(time.time()*1000)}"
        self.context.module_name = module
        self.context.start_time = time.perf_counter()
        
        self.info(
            f"Executing command: {module}.{command}",
            command=command,
            module=module,
            params=params
        )
    
    def log_command_end(self, success: bool, result: Any = None, error: str = None):
        """Log command execution end"""
        if self.context.start_time:
            duration = time.perf_counter() - self.context.start_time
            self.log_performance(
                f"{self.context.module_name}.{self.context.command_id}",
                duration,
                success=success,
                error=error
            )
        
        if success:
            self.info(
                f"Command completed successfully",
                command_id=self.context.command_id,
                result_keys=list(result.keys()) if isinstance(result, dict) else None
            )
        else:
            self.error(
                f"Command failed: {error}",
                command_id=self.context.command_id,
                error=error
            )
        
        # Reset context
        self.context.command_id = None
        self.context.start_time = None
    
    def get_metrics_summary(self) -> Dict[str, Dict[str, float]]:
        """Get performance metrics summary"""
        summary = {}
        for name, values in self.metrics.items():
            if values:
                summary[name] = {
                    'count': len(values),
                    'total': sum(values),
                    'avg': sum(values) / len(values),
                    'min': min(values),
                    'max': max(values)
                }
        return summary
    
    def set_context(self, **kwargs):
        """Set logging context"""
        for key, value in kwargs.items():
            if hasattr(self.context, key):
                setattr(self.context, key, value)
            else:
                self.context.metadata[key] = value


class JSONFormatter(logging.Formatter):
    """JSON log formatter for structured logging"""
    
    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }
        
        # Add extra fields
        for key, value in record.__dict__.items():
            if key not in ['name', 'msg', 'args', 'created', 'filename', 'funcName',
                          'levelname', 'levelno', 'lineno', 'module', 'msecs',
                          'pathname', 'process', 'processName', 'relativeCreated',
                          'thread', 'threadName', 'exc_info', 'exc_text', 'stack_info']:
                log_data[key] = value
        
        # Add exception info
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)
        
        return json.dumps(log_data)


class ColoredFormatter(logging.Formatter):
    """Colorized console formatter"""
    
    COLORS = {
        'DEBUG': '\033[36m',     # Cyan
        'INFO': '\033[32m',      # Green
        'WARNING': '\033[33m',   # Yellow
        'ERROR': '\033[31m',     # Red
        'CRITICAL': '\033[35m',  # Magenta
        'RESET': '\033[0m'
    }
    
    def format(self, record: logging.LogRecord) -> str:
        color = self.COLORS.get(record.levelname, self.COLORS['RESET'])
        reset = self.COLORS['RESET']
        
        record.levelname = f"{color}{record.levelname}{reset}"
        return super().format(record)


class StructuredFormatter(logging.Formatter):
    """Human-readable structured formatter"""
    
    def format(self, record: logging.LogRecord) -> str:
        timestamp = datetime.fromtimestamp(record.created).strftime('%H:%M:%S.%f')[:-3]
        level = record.levelname.ljust(8)
        
        base = f"[{timestamp}] {level} {record.getMessage()}"
        
        # Add context if available
        extras = []
        if hasattr(record, 'command_id') and record.command_id:
            extras.append(f"cmd={record.command_id}")
        if hasattr(record, 'duration'):
            extras.append(f"duration={record.duration:.3f}s")
        
        if extras:
            base += f" ({', '.join(extras)})"
        
        return base


# Global logger instance
_global_logger: Optional[AgentLogger] = None


def get_logger(name: str = "BlenderAgent") -> AgentLogger:
    """Get or create global logger instance"""
    global _global_logger
    if _global_logger is None:
        _global_logger = AgentLogger(name)
    return _global_logger


def configure_logger(**kwargs) -> AgentLogger:
    """Configure and return global logger"""
    global _global_logger
    _global_logger = AgentLogger(**kwargs)
    return _global_logger


__all__ = ['AgentLogger', 'LogLevel', 'LogContext', 'get_logger', 'configure_logger']
