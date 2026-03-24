"""
Tenant-Aware Structured Logging

Provides logging with automatic tenant context injection.
Every log message automatically includes tenant_id when context is active.
"""

import logging
import json
from typing import Optional, Dict, Any
from datetime import datetime
from .tenant_context import (
    TenantContext,
    TenantIdentity,
    requires_tenant
)


class TenantLogger:
    """
    Structured logger with automatic tenant context injection.
    
    Every log message automatically includes tenant_id when context is active.
    
    Example:
        >>> logger = TenantLogger(__name__)
        >>> with TenantContext.activate(tenant):
        ...     logger.info("Processing request", request_id="123")
        ...     # Log automatically includes tenant_id
    """
    
    def __init__(self, name: str, log_backend: Optional[Any] = None):
        """
        Initialize logger.
        
        Args:
            name: Logger name (usually __name__)
            log_backend: Optional backend for centralized logging
        """
        self.name = name
        self.backend = log_backend
        self.base_logger = logging.getLogger(name)
        
        # Configure structured logging format
        if not self.base_logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.base_logger.addHandler(handler)
            self.base_logger.setLevel(logging.INFO)
    
    def _get_tenant_context(self) -> Optional[Dict[str, str]]:
        """Extract tenant context if active."""
        tenant = TenantContext.current()  # Non-required (optional)
        
        if tenant:
            return {
                'tenant_id': tenant.tenant_id,
                'tenant_tier': tenant.tier,
                'tenant_namespace': tenant.namespace
            }
        return None
    
    def _format_log(
        self,
        level: str,
        message: str,
        extra: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Format log entry with tenant context."""
        log_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': level,
            'logger': self.name,
            'message': message
        }
        
        # Add tenant context (if available)
        tenant_ctx = self._get_tenant_context()
        if tenant_ctx:
            log_entry['tenant'] = tenant_ctx
        
        # Add extra fields
        if extra:
            log_entry.update(extra)
        
        return log_entry
    
    def info(self, message: str, **extra):
        """
        Log info message with tenant context.
        
        Args:
            message: Log message
            **extra: Additional fields
        """
        log_entry = self._format_log('INFO', message, extra)
        self._write_log(log_entry)
    
    def warning(self, message: str, **extra):
        """
        Log warning with tenant context.
        
        Args:
            message: Log message
            **extra: Additional fields
        """
        log_entry = self._format_log('WARNING', message, extra)
        self._write_log(log_entry)
    
    def error(self, message: str, error: Optional[Exception] = None, **extra):
        """
        Log error with tenant context.
        
        Args:
            message: Log message
            error: Optional exception
            **extra: Additional fields
        """
        if error:
            extra['error_type'] = type(error).__name__
            extra['error_message'] = str(error)
            
            # Include stack trace if available
            import traceback
            extra['stack_trace'] = ''.join(
                traceback.format_exception(type(error), error, error.__traceback__)
            )
        
        log_entry = self._format_log('ERROR', message, extra)
        self._write_log(log_entry)
    
    def debug(self, message: str, **extra):
        """
        Log debug message with tenant context.
        
        Args:
            message: Log message
            **extra: Additional fields
        """
        log_entry = self._format_log('DEBUG', message, extra)
        self._write_log(log_entry)
    
    @requires_tenant
    def audit(self, event: str, **details):
        """
        Log audit event with tenant context.
        
        Audit logs ALWAYS require tenant context (enforced).
        
        Args:
            event: Audit event name
            **details: Event details
        """
        tenant = TenantContext.require()  # REQUIRED for audit logs
        
        audit_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'event_type': 'audit',
            'event': event,
            'tenant_id': tenant.tenant_id,
            'tenant_tier': tenant.tier,
            **details
        }
        
        # Write to both standard logs and audit log stream
        self._write_log(audit_entry)
        self._write_audit_log(tenant, audit_entry)
    
    def _write_log(self, log_entry: Dict[str, Any]):
        """Write to standard log stream."""
        # JSON structured logging
        log_line = json.dumps(log_entry)
        
        # Write to appropriate stream based on level
        level = log_entry.get('level', 'INFO')
        if level == 'ERROR':
            self.base_logger.error(log_line)
        elif level == 'WARNING':
            self.base_logger.warning(log_line)
        elif level == 'DEBUG':
            self.base_logger.debug(log_line)
        else:
            self.base_logger.info(log_line)
        
        # Also write to centralized log backend if available
        if self.backend:
            self.backend.write('/platform/logs', log_line)
    
    def _write_audit_log(
        self, 
        tenant: TenantIdentity, 
        audit_entry: Dict[str, Any]
    ):
        """Write to tenant-specific audit log stream."""
        if self.backend:
            log_stream = f"/tenants/{tenant.tenant_id}/audit"
            self.backend.write(log_stream, json.dumps(audit_entry))


class TenantLoggerFactory:
    """
    Factory for creating tenant-aware loggers.
    
    Manages logger instances and configuration.
    """
    
    _loggers: Dict[str, TenantLogger] = {}
    _backend: Optional[Any] = None
    
    @classmethod
    def configure(cls, backend: Optional[Any] = None):
        """
        Configure logger factory.
        
        Args:
            backend: Centralized logging backend
        """
        cls._backend = backend
    
    @classmethod
    def get_logger(cls, name: str) -> TenantLogger:
        """
        Get or create logger instance.
        
        Args:
            name: Logger name (usually __name__)
            
        Returns:
            TenantLogger instance
        """
        if name not in cls._loggers:
            cls._loggers[name] = TenantLogger(name, cls._backend)
        return cls._loggers[name]


def get_logger(name: str) -> TenantLogger:
    """
    Get tenant-aware logger.
    
    Args:
        name: Logger name (usually __name__)
        
    Returns:
        TenantLogger instance
        
    Example:
        >>> logger = get_logger(__name__)
        >>> logger.info("Application started")
    """
    return TenantLoggerFactory.get_logger(name)


def configure_logging(backend: Optional[Any] = None, level: str = 'INFO'):
    """
    Configure global logging settings.
    
    Args:
        backend: Centralized logging backend
        level: Logging level
    """
    TenantLoggerFactory.configure(backend)
    
    # Set root logger level
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


class TenantTraceLogger:
    """
    Logger with distributed tracing correlation.
    
    Automatically propagates:
    - Tenant ID
    - Trace ID
    - Span ID
    """
    
    def __init__(self, name: str):
        """
        Initialize trace logger.
        
        Args:
            name: Logger name
        """
        self.logger = get_logger(name)
        self._trace_context: Dict[str, str] = {}
    
    def set_trace_context(
        self,
        trace_id: Optional[str] = None,
        span_id: Optional[str] = None
    ):
        """
        Set trace context for correlation.
        
        Args:
            trace_id: Trace ID
            span_id: Span ID
        """
        self._trace_context = {
            'trace_id': trace_id or '',
            'span_id': span_id or ''
        }
    
    def log_with_trace(
        self,
        level: str,
        message: str,
        **extra
    ):
        """
        Log with trace correlation.
        
        Args:
            level: Log level
            message: Log message
            **extra: Additional fields
        """
        tenant = TenantContext.current()
        
        log_data = {
            **extra,
            **self._trace_context
        }
        
        if tenant:
            log_data['tenant_id'] = tenant.tenant_id
        
        if level == 'error':
            self.logger.error(message, **log_data)
        elif level == 'warning':
            self.logger.warning(message, **log_data)
        elif level == 'debug':
            self.logger.debug(message, **log_data)
        else:
            self.logger.info(message, **log_data)
    
    def info(self, message: str, **extra):
        """Log info with trace."""
        self.log_with_trace('info', message, **extra)
    
    def warning(self, message: str, **extra):
        """Log warning with trace."""
        self.log_with_trace('warning', message, **extra)
    
    def error(self, message: str, error: Optional[Exception] = None, **extra):
        """Log error with trace."""
        if error:
            extra['error'] = error
        self.log_with_trace('error', message, **extra)
    
    def debug(self, message: str, **extra):
        """Log debug with trace."""
        self.log_with_trace('debug', message, **extra)


class LogBackend:
    """
    Backend for centralized log storage.
    
    Can be extended to support various backends (CloudWatch, Loki, etc.)
    """
    
    def __init__(self):
        """Initialize log backend."""
        self._logs: Dict[str, list] = {}
    
    def write(self, stream: str, log_line: str):
        """
        Write log to stream.
        
        Args:
            stream: Log stream name
            log_line: Log line (JSON)
        """
        if stream not in self._logs:
            self._logs[stream] = []
        
        self._logs[stream].append({
            'timestamp': datetime.utcnow().isoformat(),
            'stream': stream,
            'log': log_line
        })
    
    def get_logs(
        self,
        stream: str,
        limit: int = 100
    ) -> list:
        """
        Get logs from stream.
        
        Args:
            stream: Log stream name
            limit: Maximum number of logs
            
        Returns:
            List of log entries
        """
        logs = self._logs.get(stream, [])
        return logs[-limit:]
    
    def clear(self, stream: Optional[str] = None):
        """
        Clear logs.
        
        Args:
            stream: Optional stream name (clears all if None)
        """
        if stream:
            self._logs.pop(stream, None)
        else:
            self._logs.clear()


__all__ = [
    'TenantLogger',
    'TenantLoggerFactory',
    'TenantTraceLogger',
    'LogBackend',
    'get_logger',
    'configure_logging',
]
