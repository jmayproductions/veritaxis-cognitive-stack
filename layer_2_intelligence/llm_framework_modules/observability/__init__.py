"""
Observability & Telemetry Module - Comprehensive system visibility.

This module provides deep observability for LLM systems including distributed
tracing, structured logging, metrics collection, debugging instrumentation,
and ReTrainNet drift detection with auto-retraining triggers.
"""

from .core import (
    ObservabilityModule,
    LogLevel,
    MetricType,
    TraceStatus,
    EventType
)

from .tracing import (
    DistributedTracing,
    SpanType,
    TraceContext,
    Span,
    TraceTree
)

from .metrics import (
    MetricsCollector,
    MetricAggregation,
    MetricDimension,
    MetricSnapshot
)

from .debugging import (
    DebugInstrumentation,
    BreakpointType,
    InspectionLevel,
    DebugSession
)

# ReTrainNet: Drift Detection & Auto-Retraining
from .drift_detection import (
    DriftDetector,
    ModelHealthMonitor,
    DriftSeverity,
    DriftMetricType,
    TriggerType,
    ConfidenceSnapshot,
    DriftSignal,
    ModelHealthScore,
    RetrainTrigger
)

from .retrain_dataset import (
    RetrainingDatasetBuilder,
    DatasetSnapshot,
    FeedbackRecord,
    DatasetBalancingStrategy,
    FeedbackType,
    BalancingConfig
)

# Cost Tracking & Budget Management
from .cost_tracking import (
    CostTracker,
    TokenUsage,
    CostEstimate,
    ModelPricing,
    ModelProvider,
    BudgetAlert,
)

__all__ = [
    # Core module
    'ObservabilityModule',
    'LogLevel',
    'MetricType',
    'TraceStatus',
    'EventType',
    
    # Distributed tracing
    'DistributedTracing',
    'SpanType',
    'TraceContext',
    'Span',
    'TraceTree',
    
    # Metrics
    'MetricsCollector',
    'MetricAggregation',
    'MetricDimension',
    'MetricSnapshot',
    
    # Debugging
    'DebugInstrumentation',
    'BreakpointType',
    'InspectionLevel',
    'DebugSession',
    
    # ReTrainNet: Drift Detection
    'DriftDetector',
    'ModelHealthMonitor',
    'DriftSeverity',
    'DriftMetricType',
    'TriggerType',
    'ConfidenceSnapshot',
    'DriftSignal',
    'ModelHealthScore',
    'RetrainTrigger',
    
    # ReTrainNet: Retraining Datasets
    'RetrainingDatasetBuilder',
    'DatasetSnapshot',
    'FeedbackRecord',
    'DatasetBalancingStrategy',
    'FeedbackType',
    'BalancingConfig',
    
    # Cost Tracking
    'CostTracker',
    'TokenUsage',
    'CostEstimate',
    'ModelPricing',
    'ModelProvider',
    'BudgetAlert',
]
