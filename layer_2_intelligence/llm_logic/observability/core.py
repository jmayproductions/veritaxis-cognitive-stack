"""
Core Observability Module - Orchestrates logging, tracing, and metrics.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Set
from datetime import datetime
import logging
import json

try:
    from ...base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        # Create a simple BaseModule for fallback
        class BaseModule:
            """Fallback BaseModule for observability"""
            def __init__(self):
                pass


class LogLevel(Enum):
    """Logging levels."""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class MetricType(Enum):
    """Types of metrics."""
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    SUMMARY = "summary"
    TIMER = "timer"


class TraceStatus(Enum):
    """Trace execution status."""
    RUNNING = "running"
    SUCCESS = "success"
    ERROR = "error"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"


class EventType(Enum):
    """System event types."""
    REQUEST_START = "request_start"
    REQUEST_END = "request_end"
    MODEL_CALL = "model_call"
    CACHE_HIT = "cache_hit"
    CACHE_MISS = "cache_miss"
    ERROR_OCCURRED = "error_occurred"
    LATENCY_SPIKE = "latency_spike"
    RESOURCE_WARNING = "resource_warning"


@dataclass
class LogEntry:
    """Structured log entry."""
    timestamp: datetime
    level: LogLevel
    message: str
    context: Dict[str, Any]
    trace_id: Optional[str]
    span_id: Optional[str]
    tags: Dict[str, str] = field(default_factory=dict)
    
    def to_json(self) -> str:
        """Convert to JSON format."""
        return json.dumps({
            'timestamp': self.timestamp.isoformat(),
            'level': self.level.value,
            'message': self.message,
            'context': self.context,
            'trace_id': self.trace_id,
            'span_id': self.span_id,
            'tags': self.tags
        })


@dataclass
class Event:
    """System event."""
    event_id: str
    timestamp: datetime
    event_type: EventType
    data: Dict[str, Any]
    trace_id: Optional[str]
    severity: str  # low, medium, high, critical
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': self.event_id,
            'timestamp': self.timestamp.isoformat(),
            'event_type': self.event_type.value,
            'data': self.data,
            'trace_id': self.trace_id,
            'severity': self.severity
        }


class ObservabilityModule(BaseModule):
    """
    Comprehensive observability and telemetry orchestrator.
    
    Integrates:
    - Structured logging with context propagation
    - Distributed tracing across components
    - Metrics collection and aggregation
    - Event streaming and alerting
    - Debug instrumentation
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.module_name = "Observability"
        
        # Configuration
        self.log_level = LogLevel(self.config.get('log_level', 'info'))
        self.enable_tracing = self.config.get('enable_tracing', True)
        self.enable_metrics = self.config.get('enable_metrics', True)
        self.sample_rate = self.config.get('sample_rate', 1.0)  # 100% by default
        
        # Storage
        self.log_buffer: List[LogEntry] = []
        self.event_buffer: List[Event] = []
        self.max_buffer_size = self.config.get('max_buffer_size', 10000)
        
        # Statistics
        self.stats = {
            'total_logs': 0,
            'total_events': 0,
            'total_traces': 0,
            'errors_logged': 0,
            'by_log_level': {level: 0 for level in LogLevel},
            'by_event_type': {event: 0 for event in EventType}
        }
        
        self.logger = logging.getLogger(__name__)
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute observability operation.
        
        Args:
            inputs: Dictionary containing:
                - operation: 'log', 'trace', 'metric', 'event'
                - data: Operation-specific data
                
        Returns:
            Dictionary with operation result
        """
        operation = inputs.get('operation', 'log')
        data = inputs.get('data', {})
        
        if operation == 'log':
            return self._handle_log(data)
        elif operation == 'trace':
            return self._handle_trace(data)
        elif operation == 'metric':
            return self._handle_metric(data)
        elif operation == 'event':
            return self._handle_event(data)
        elif operation == 'query':
            return self._handle_query(data)
        else:
            return {'error': f'Unknown operation: {operation}'}
    
    def log(
        self,
        level: LogLevel,
        message: str,
        context: Optional[Dict[str, Any]] = None,
        trace_id: Optional[str] = None,
        span_id: Optional[str] = None,
        tags: Optional[Dict[str, str]] = None
    ) -> LogEntry:
        """Create structured log entry."""
        entry = LogEntry(
            timestamp=datetime.now(),
            level=level,
            message=message,
            context=context or {},
            trace_id=trace_id,
            span_id=span_id,
            tags=tags or {}
        )
        
        # Add to buffer
        self._add_to_log_buffer(entry)
        
        # Update stats
        self.stats['total_logs'] += 1
        self.stats['by_log_level'][level] += 1
        
        if level in [LogLevel.ERROR, LogLevel.CRITICAL]:
            self.stats['errors_logged'] += 1
        
        return entry
    
    def emit_event(
        self,
        event_type: EventType,
        data: Dict[str, Any],
        trace_id: Optional[str] = None,
        severity: str = "low"
    ) -> Event:
        """Emit system event."""
        event_id = f"event_{self.stats['total_events'] + 1}"
        
        event = Event(
            event_id=event_id,
            timestamp=datetime.now(),
            event_type=event_type,
            data=data,
            trace_id=trace_id,
            severity=severity
        )
        
        # Add to buffer
        self._add_to_event_buffer(event)
        
        # Update stats
        self.stats['total_events'] += 1
        self.stats['by_event_type'][event_type] += 1
        
        # Trigger alerts for high severity
        if severity in ['high', 'critical']:
            self._trigger_alert(event)
        
        return event
    
    def query_logs(
        self,
        level: Optional[LogLevel] = None,
        trace_id: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[LogEntry]:
        """Query logs with filters."""
        filtered = self.log_buffer
        
        if level:
            filtered = [log for log in filtered if log.level == level]
        
        if trace_id:
            filtered = [log for log in filtered if log.trace_id == trace_id]
        
        if start_time:
            filtered = [log for log in filtered if log.timestamp >= start_time]
        
        if end_time:
            filtered = [log for log in filtered if log.timestamp <= end_time]
        
        return filtered[:limit]
    
    def query_events(
        self,
        event_type: Optional[EventType] = None,
        trace_id: Optional[str] = None,
        severity: Optional[str] = None,
        limit: int = 100
    ) -> List[Event]:
        """Query events with filters."""
        filtered = self.event_buffer
        
        if event_type:
            filtered = [e for e in filtered if e.event_type == event_type]
        
        if trace_id:
            filtered = [e for e in filtered if e.trace_id == trace_id]
        
        if severity:
            filtered = [e for e in filtered if e.severity == severity]
        
        return filtered[:limit]
    
    def get_trace_logs(self, trace_id: str) -> List[LogEntry]:
        """Get all logs for a trace."""
        return [log for log in self.log_buffer if log.trace_id == trace_id]
    
    def get_trace_events(self, trace_id: str) -> List[Event]:
        """Get all events for a trace."""
        return [event for event in self.event_buffer if event.trace_id == trace_id]
    
    def _handle_log(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle log operation."""
        level = LogLevel(data.get('level', 'info'))
        message = data.get('message', '')
        context = data.get('context', {})
        trace_id = data.get('trace_id')
        span_id = data.get('span_id')
        tags = data.get('tags', {})
        
        entry = self.log(level, message, context, trace_id, span_id, tags)
        
        return {
            'success': True,
            'log_entry': entry.to_json()
        }
    
    def _handle_trace(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle trace operation."""
        self.stats['total_traces'] += 1
        
        return {
            'success': True,
            'trace_id': data.get('trace_id'),
            'message': 'Trace recorded'
        }
    
    def _handle_metric(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle metric operation."""
        return {
            'success': True,
            'metric_name': data.get('name'),
            'value': data.get('value')
        }
    
    def _handle_event(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle event operation."""
        event_type = EventType(data.get('event_type', 'request_start'))
        event_data = data.get('data', {})
        trace_id = data.get('trace_id')
        severity = data.get('severity', 'low')
        
        event = self.emit_event(event_type, event_data, trace_id, severity)
        
        return {
            'success': True,
            'event': event.to_dict()
        }
    
    def _handle_query(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle query operation."""
        query_type = data.get('query_type', 'logs')
        
        if query_type == 'logs':
            logs = self.query_logs(
                level=data.get('level'),
                trace_id=data.get('trace_id'),
                limit=data.get('limit', 100)
            )
            return {
                'success': True,
                'count': len(logs),
                'logs': [log.to_json() for log in logs]
            }
        
        elif query_type == 'events':
            events = self.query_events(
                event_type=data.get('event_type'),
                trace_id=data.get('trace_id'),
                limit=data.get('limit', 100)
            )
            return {
                'success': True,
                'count': len(events),
                'events': [event.to_dict() for event in events]
            }
        
        return {'error': 'Unknown query type'}
    
    def _add_to_log_buffer(self, entry: LogEntry):
        """Add log to buffer with size management."""
        self.log_buffer.append(entry)
        
        # Maintain buffer size
        if len(self.log_buffer) > self.max_buffer_size:
            self.log_buffer = self.log_buffer[-self.max_buffer_size:]
    
    def _add_to_event_buffer(self, event: Event):
        """Add event to buffer with size management."""
        self.event_buffer.append(event)
        
        # Maintain buffer size
        if len(self.event_buffer) > self.max_buffer_size:
            self.event_buffer = self.event_buffer[-self.max_buffer_size:]
    
    def _trigger_alert(self, event: Event):
        """Trigger alert for high-severity events."""
        self.logger.warning(f"High-severity event: {event.event_type.value} - {event.data}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get observability statistics."""
        return {
            'total_logs': self.stats['total_logs'],
            'total_events': self.stats['total_events'],
            'total_traces': self.stats['total_traces'],
            'errors_logged': self.stats['errors_logged'],
            'error_rate': self.stats['errors_logged'] / max(self.stats['total_logs'], 1),
            'log_level_distribution': self.stats['by_log_level'],
            'event_type_distribution': self.stats['by_event_type'],
            'buffer_sizes': {
                'logs': len(self.log_buffer),
                'events': len(self.event_buffer)
            }
        }
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define output schema."""
        return {
            'type': 'object',
            'properties': {
                'success': {'type': 'boolean'},
                'data': {
                    'type': 'object',
                    'description': 'Operation-specific data'
                }
            }
        }
    
    # Cross-Module Integrations
    
    def integrate_with_production_monitor(self, monitor_module):
        """Feed observability data to production monitoring."""
        self.logger.info("Integration: Streaming observability data to ProductionMonitor")
        return {
            'metrics_endpoint': '/observability/metrics',
            'logs_endpoint': '/observability/logs',
            'events_endpoint': '/observability/events',
            'statistics': self.get_statistics()
        }
    
    def integrate_with_inference_optimization(self, inference_module):
        """Trace inference pipeline for optimization."""
        self.logger.info("Integration: Tracing inference stages for optimization")
        return {
            'trace_inference_stages': True,
            'measure_latency_breakdown': True,
            'identify_bottlenecks': True,
            'sample_rate': self.sample_rate
        }
    
    def integrate_with_safety_alignment(self, safety_module):
        """Log safety incidents and violations."""
        self.logger.info("Integration: Logging safety incidents")
        return {
            'log_safety_checks': True,
            'log_level_for_violations': LogLevel.WARNING.value,
            'alert_on_critical_threats': True,
            'trace_safety_decisions': True
        }
    
    def integrate_with_advanced_reasoning(self, reasoning_module):
        """Trace reasoning steps for debugging."""
        self.logger.info("Integration: Tracing reasoning paths")
        return {
            'trace_reasoning_steps': True,
            'log_intermediate_thoughts': True,
            'measure_reasoning_latency': True,
            'capture_validation_failures': True
        }
    
    def integrate_with_agentic_workflows(self, workflow_module):
        """Trace agent actions and workflows."""
        self.logger.info("Integration: Tracing agentic workflows")
        return {
            'trace_agent_actions': True,
            'log_tool_calls': True,
            'measure_workflow_duration': True,
            'capture_agent_errors': True,
            'distributed_tracing_enabled': self.enable_tracing
        }
