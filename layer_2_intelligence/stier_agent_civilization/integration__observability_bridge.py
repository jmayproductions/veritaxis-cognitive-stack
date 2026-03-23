# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Observability Bridge
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class ChannelType(str, Enum):
    """Types of observability channels."""
    METRICS = "metrics"
    LOGS = "logs"
    TRACES = "traces"
    EVENTS = "events"


class ExportFormat(str, Enum):
    """Export formats for metrics."""
    JSON = "json"
    PROMETHEUS = "prometheus"
    OPENTELEMETRY = "opentelemetry"
    CUSTOM = "custom"


@dataclass
class ObservabilityChannel:
    """An observability channel."""
    channel_id: str
    channel_type: ChannelType
    name: str
    is_active: bool = True
    buffer_size: int = 1000
    buffer: List[Dict[str, Any]] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MetricExporter:
    """A metric exporter."""
    exporter_id: str
    name: str
    format: ExportFormat
    endpoint: Optional[str]
    is_active: bool = True
    last_export: Optional[datetime] = None
    export_count: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)


class ObservabilityBridge:
    """
    Observability and monitoring bridge.
    
    Provides:
    - Metric collection
    - Log aggregation
    - Trace correlation
    - Event streaming
    """
    
    def __init__(self):
        self._channels: Dict[str, ObservabilityChannel] = {}
        self._exporters: Dict[str, MetricExporter] = {}
        self._metrics: Dict[str, List[Dict[str, Any]]] = {}
        self._spans: List[Dict[str, Any]] = []
    
    def create_channel(
        self,
        channel_type: ChannelType,
        name: str,
        buffer_size: int = 1000,
    ) -> ObservabilityChannel:
        """Create an observability channel."""
        channel = ObservabilityChannel(
            channel_id=str(uuid.uuid4()),
            channel_type=channel_type,
            name=name,
            buffer_size=buffer_size,
        )
        
        self._channels[channel.channel_id] = channel
        return channel
    
    def close_channel(self, channel_id: str) -> bool:
        """Close a channel."""
        if channel_id not in self._channels:
            return False
        
        self._channels[channel_id].is_active = False
        return True
    
    def emit(
        self,
        channel_id: str,
        data: Dict[str, Any],
    ) -> bool:
        """Emit data to a channel."""
        if channel_id not in self._channels:
            return False
        
        channel = self._channels[channel_id]
        
        if not channel.is_active:
            return False
        
        record = {
            "timestamp": datetime.now().isoformat(),
            "data": data,
        }
        
        channel.buffer.append(record)
        
        # Trim buffer if needed
        if len(channel.buffer) > channel.buffer_size:
            channel.buffer = channel.buffer[-channel.buffer_size:]
        
        return True
    
    def record_metric(
        self,
        metric_name: str,
        value: float,
        tags: Optional[Dict[str, str]] = None,
    ) -> None:
        """Record a metric."""
        if metric_name not in self._metrics:
            self._metrics[metric_name] = []
        
        self._metrics[metric_name].append({
            "value": value,
            "tags": tags or {},
            "timestamp": datetime.now().isoformat(),
        })
    
    def record_log(
        self,
        channel_id: str,
        level: str,
        message: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """Record a log entry."""
        return self.emit(channel_id, {
            "level": level,
            "message": message,
            "context": context or {},
        })
    
    def start_span(
        self,
        operation_name: str,
        parent_span_id: Optional[str] = None,
    ) -> str:
        """Start a trace span."""
        span_id = str(uuid.uuid4())
        
        self._spans.append({
            "span_id": span_id,
            "operation": operation_name,
            "parent_id": parent_span_id,
            "start_time": datetime.now().isoformat(),
            "end_time": None,
            "tags": {},
        })
        
        return span_id
    
    def end_span(
        self,
        span_id: str,
        tags: Optional[Dict[str, str]] = None,
    ) -> bool:
        """End a trace span."""
        for span in self._spans:
            if span["span_id"] == span_id:
                span["end_time"] = datetime.now().isoformat()
                span["tags"].update(tags or {})
                return True
        return False
    
    def create_exporter(
        self,
        name: str,
        format: ExportFormat,
        endpoint: Optional[str] = None,
    ) -> MetricExporter:
        """Create a metric exporter."""
        exporter = MetricExporter(
            exporter_id=str(uuid.uuid4()),
            name=name,
            format=format,
            endpoint=endpoint,
        )
        
        self._exporters[exporter.exporter_id] = exporter
        return exporter
    
    def export_metrics(
        self,
        exporter_id: str,
    ) -> Optional[Dict[str, Any]]:
        """Export metrics using an exporter."""
        if exporter_id not in self._exporters:
            return None
        
        exporter = self._exporters[exporter_id]
        
        if not exporter.is_active:
            return None
        
        # Format metrics
        if exporter.format == ExportFormat.JSON:
            export_data = {
                "timestamp": datetime.now().isoformat(),
                "metrics": dict(self._metrics),
            }
        elif exporter.format == ExportFormat.PROMETHEUS:
            lines = []
            for name, values in self._metrics.items():
                if values:
                    latest = values[-1]
                    lines.append(f"{name} {latest['value']}")
            export_data = {"data": "\n".join(lines)}
        else:
            export_data = {"metrics": dict(self._metrics)}
        
        exporter.last_export = datetime.now()
        exporter.export_count += 1
        
        return export_data
    
    def get_channel_buffer(self, channel_id: str) -> List[Dict[str, Any]]:
        """Get channel buffer contents."""
        if channel_id not in self._channels:
            return []
        return list(self._channels[channel_id].buffer)
    
    def get_metric(self, metric_name: str) -> List[Dict[str, Any]]:
        """Get metric history."""
        return self._metrics.get(metric_name, [])
    
    def get_traces(
        self,
        operation_name: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Get traces."""
        if operation_name:
            return [s for s in self._spans if s["operation"] == operation_name]
        return list(self._spans)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get observability bridge statistics."""
        by_type = {}
        for c in self._channels.values():
            by_type[c.channel_type.value] = by_type.get(c.channel_type.value, 0) + 1
        
        return {
            "total_channels": len(self._channels),
            "active_channels": sum(1 for c in self._channels.values() if c.is_active),
            "total_exporters": len(self._exporters),
            "metrics_tracked": len(self._metrics),
            "spans_recorded": len(self._spans),
            "by_channel_type": by_type,
        }
