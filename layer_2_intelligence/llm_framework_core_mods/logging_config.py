"""
Structured Logging Framework for LLM Framework
===============================================

Provides consistent, structured logging across all framework modules.
All logs include context fields for analysis, debugging, and compliance.

Features:
- Structured fields (error_code, module, request_id, etc.)
- JSON-formatted logs for aggregation
- Exception context capture
- Request correlation via request_id
"""

import logging
import logging.handlers
import json
import sys
from typing import Optional, Dict, Any
from pathlib import Path
from datetime import datetime


class StructuredFormatter(logging.Formatter):
    """
    CROSS-004: Structured logging formatter with consistent fields.
    
    Outputs JSON-formatted logs with structured fields for:
    - Error analysis
    - Debugging
    - Compliance auditing
    - Log aggregation
    """
    
    def __init__(self):
        super().__init__()
        self.default_fields = {
            "service": "llm_framework",
            "version": "4.1.0"
        }
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as structured JSON."""
        # Build structured log entry
        log_entry = {
            "timestamp": datetime.utcfromtimestamp(record.created).isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        # Add default fields
        log_entry.update(self.default_fields)
        
        # Add context from extra fields (if provided)
        if hasattr(record, 'error_code'):
            log_entry["error_code"] = record.error_code
        if hasattr(record, 'module'):
            log_entry["module"] = record.module
        if hasattr(record, 'request_id'):
            log_entry["request_id"] = record.request_id
        if hasattr(record, 'user_id'):
            log_entry["user_id"] = record.user_id
        if hasattr(record, 'component'):
            log_entry["component"] = record.component
        
        # Add exception info if present
        if record.exc_info:
            log_entry["exception"] = {
                "type": record.exc_info[0].__name__ if record.exc_info[0] else "",
                "message": str(record.exc_info[1]) if record.exc_info[1] else "",
            }
            # If it's an LLMFrameworkException, add structured error fields
            if hasattr(record.exc_info[1], 'error_code'):
                log_entry["error_code"] = record.exc_info[1].error_code
            if hasattr(record.exc_info[1], 'module'):
                log_entry["module"] = record.exc_info[1].module
            if hasattr(record.exc_info[1], 'context'):
                log_entry["context"] = record.exc_info[1].context
        
        # Add function/line info for debugging
        if record.funcName:
            log_entry["function"] = record.funcName
            log_entry["line"] = record.lineno
        
        return json.dumps(log_entry)


class StructuredLoggerAdapter(logging.LoggerAdapter):
    """
    CROSS-004: Logger adapter for convenient context injection.
    
    Allows passing structured context to logs:
    logger.info("Operation complete", extra={
        "error_code": "SUCCESS",
        "request_id": "req_123",
        "user_id": "user_456"
    })
    """
    
    def process(self, msg: str, kwargs: Dict[str, Any]) -> tuple:
        """Process log message and add extra fields."""
        # Extract extra fields if provided
        extra = kwargs.pop('extra', {})
        
        # Add extra fields to record
        if extra:
            for key, value in extra.items():
                setattr(self, key, value)
        
        return msg, kwargs


def setup_logging(
    level: str = "INFO",
    log_file: Optional[Path] = None,
    console: bool = True
) -> logging.Logger:
    """
    CROSS-004: Configure structured logging for the framework.
    
    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to log file (optional)
        console: Whether to log to console (default True)
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger("llm_framework")
    logger.setLevel(getattr(logging, level.upper()))
    
    # Clear any existing handlers
    logger.handlers.clear()
    
    # Create formatter
    formatter = StructuredFormatter()
    
    # Console handler
    if console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # File handler with rotation (if log_file provided)
    if log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Rotating file handler: 10MB max, keep 5 backups
        file_handler = logging.handlers.RotatingFileHandler(
            str(log_file),
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def get_logger(name: str = "llm_framework") -> StructuredLoggerAdapter:
    """
    CROSS-004: Get a structured logger instance.
    
    Typically used in each module:
        logger = get_logger(__name__)
    
    Args:
        name: Logger name (usually __name__)
    
    Returns:
        Configured StructuredLoggerAdapter instance
    """
    base_logger = logging.getLogger(name)
    
    # Ensure it has a handler
    if not base_logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(StructuredFormatter())
        base_logger.addHandler(handler)
        base_logger.setLevel(logging.INFO)
    
    return StructuredLoggerAdapter(base_logger, {})


# ============================================================================
# CONVENIENCE FUNCTIONS FOR STRUCTURED LOGGING
# ============================================================================

def log_error(
    logger: logging.Logger,
    message: str,
    error_code: str = "",
    module: str = "",
    request_id: Optional[str] = None,
    exc_info: bool = False
) -> None:
    """
    CROSS-004: Log an error with structured context.
    
    Args:
        logger: Logger instance
        message: Error message
        error_code: Structured error code (e.g., "VALIDATION_FAILED")
        module: Module name where error occurred
        request_id: Request correlation ID
        exc_info: Whether to include exception traceback
    """
    extra = {
        "error_code": error_code,
        "module": module,
    }
    if request_id:
        extra["request_id"] = request_id
    
    logger.error(message, extra=extra, exc_info=exc_info)


def log_info(
    logger: logging.Logger,
    message: str,
    module: str = "",
    request_id: Optional[str] = None,
    **context
) -> None:
    """
    CROSS-004: Log information with structured context.
    
    Args:
        logger: Logger instance
        message: Log message
        module: Module name
        request_id: Request correlation ID
        **context: Additional context key-value pairs
    """
    extra = {"module": module}
    if request_id:
        extra["request_id"] = request_id
    extra.update(context)
    
    logger.info(message, extra=extra)
