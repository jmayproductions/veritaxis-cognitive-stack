"""
Detection Layer - Multi-Signal Failure Detection
Section 2 - Detect failures before users notice them.
"""

import yaml
from typing import Dict, Any, Optional, List, Tuple
from pathlib import Path
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import statistics


class SignalType(Enum):
    """Types of detection signals."""

    METRIC = "metric"
    LOG = "log"
    HEARTBEAT = "heartbeat"
    SEMANTIC = "semantic"
    BEHAVIORAL = "behavioral"
    SILENCE = "silence"


@dataclass
class DetectionEvent:
    """
    Structured detection event per Section 2.10.
    Machine-actionable output, not human alert.
    """

    failure_class: str
    failure_type: str
    severity: str
    confidence: float
    affected_components: List[str]
    timestamp: datetime
    detection_source: str
    signal_type: SignalType
    signal_count: int = 1
    signal_agreement: float = 1.0
    suggested_action: Optional[str] = None
    blast_radius: Optional[str] = None
    context: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "failure_class": self.failure_class,
            "failure_type": self.failure_type,
            "severity": self.severity,
            "confidence": self.confidence,
            "affected_components": self.affected_components,
            "timestamp": self.timestamp.isoformat(),
            "detection_source": self.detection_source,
            "signal_type": self.signal_type.value,
            "signal_count": self.signal_count,
            "signal_agreement": self.signal_agreement,
            "suggested_action": self.suggested_action,
            "blast_radius": self.blast_radius,
            "context": self.context,
        }


class MetricsDetector:
    """
    Metrics-based detection with rate-of-change analysis.
    Section 2.4 - Static thresholds + slope detection.
    """

    def __init__(self, config_path: Optional[str] = None):
        if config_path:
            self.config_path = Path(config_path)
        else:
            self.config_path = Path(__file__).parent.parent / "detection_signals.yaml"

        with open(self.config_path, "r") as f:
            self.config = yaml.safe_load(f)

        self.metrics_config = self.config.get("metrics", {})
        self.metric_history: Dict[str, List[Tuple[datetime, float]]] = {}

    def detect(self, metric_name: str, value: float, component: str) -> Optional[DetectionEvent]:
        """
        Detect failure from metric value.

        Args:
            metric_name: Name of metric (e.g., 'latency_ms')
            value: Current metric value
            component: Component being monitored

        Returns:
            DetectionEvent if failure detected, None otherwise
        """
        if metric_name not in self.metrics_config:
            return None

        config = self.metrics_config[metric_name]

        # Store metric history
        if metric_name not in self.metric_history:
            self.metric_history[metric_name] = []

        self.metric_history[metric_name].append((datetime.utcnow(), value))

        # Keep only recent history (window_sec)
        window_sec = config.get("rate_of_change", {}).get("window_sec", 60)
        cutoff = datetime.utcnow() - timedelta(seconds=window_sec)
        self.metric_history[metric_name] = [
            (ts, v) for ts, v in self.metric_history[metric_name] if ts > cutoff
        ]

        # Check static threshold
        threshold = config.get("static_threshold", {})
        max_val = threshold.get("max")

        if max_val and value > max_val:
            return self._create_event(
                metric_name=metric_name,
                value=value,
                component=component,
                detection_type="threshold_breach",
                config=config,
            )

        # Check rate of change (slope detection)
        if config.get("rate_of_change", {}).get("enabled", False):
            slope = self._calculate_slope(metric_name)
            slope_multiplier = config["rate_of_change"]["slope_multiplier"]

            # If slope is increasing rapidly
            if slope and slope > slope_multiplier:
                return self._create_event(
                    metric_name=metric_name,
                    value=value,
                    component=component,
                    detection_type="rate_of_change",
                    config=config,
                    slope=slope,
                )

        return None

    def _calculate_slope(self, metric_name: str) -> Optional[float]:
        """Calculate rate of change for metric."""
        history = self.metric_history.get(metric_name, [])

        if len(history) < 2:
            return None

        # Simple linear regression
        timestamps = [(ts - history[0][0]).total_seconds() for ts, _ in history]
        values = [v for _, v in history]

        if len(timestamps) < 2:
            return None

        # Calculate slope
        n = len(timestamps)
        sum_x = sum(timestamps)
        sum_y = sum(values)
        sum_xy = sum(x * y for x, y in zip(timestamps, values))
        sum_x2 = sum(x * x for x in timestamps)

        try:
            slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x * sum_x)
            return slope
        except ZeroDivisionError:
            return None

    def _create_event(
        self,
        metric_name: str,
        value: float,
        component: str,
        detection_type: str,
        config: Dict[str, Any],
        slope: Optional[float] = None,
    ) -> DetectionEvent:
        """Create detection event for metric failure."""
        severity_mapping = config.get("severity_mapping", {})

        if detection_type == "threshold_breach":
            # Try specific threshold names first, fall back to generic
            severity = (
                severity_mapping.get("threshold_breach")
                or severity_mapping.get("high_usage")
                or severity_mapping.get("above_threshold")
                or severity_mapping.get("high_cpu")
                or "medium"
            )
            failure_type = f"{metric_name}_threshold_exceeded"
        else:
            # Rate of change detection
            severity = (
                severity_mapping.get("slope_critical")
                or severity_mapping.get("leak_detected")
                or severity_mapping.get("rapid_spike")
                or severity_mapping.get("cpu_exhaustion")
                or "high"
            )
            failure_type = f"{metric_name}_rapid_increase"

        return DetectionEvent(
            failure_class="infra",
            failure_type=failure_type,
            severity=severity,
            confidence=0.85,
            affected_components=[component],
            timestamp=datetime.utcnow(),
            detection_source="metrics_detector",
            signal_type=SignalType.METRIC,
            suggested_action="investigate_resource_usage",
            context={
                "metric_name": metric_name,
                "metric_value": value,
                "threshold": config.get("static_threshold", {}),
                "slope": slope,
                "detection_type": detection_type,
            },
        )


class SemanticDetector:
    """
    Semantic detection for AI/LLM outputs.
    Section 2.7 - Confidence, coherence, policy compliance.
    """

    def __init__(self, config_path: Optional[str] = None):
        if config_path:
            self.config_path = Path(config_path)
        else:
            self.config_path = Path(__file__).parent.parent / "semantic_detection.yaml"

        with open(self.config_path, "r") as f:
            self.config = yaml.safe_load(f)

        self.confidence_history: Dict[str, List[float]] = {}

    def detect_low_confidence(
        self, component: str, output: str, confidence: float, model_metadata: Dict[str, Any]
    ) -> Optional[DetectionEvent]:
        """
        Detect low confidence outputs.

        Args:
            component: Component (e.g., 'chatbot_agent')
            output: LLM output text
            confidence: Model's confidence score (0.0-1.0)
            model_metadata: Model name, version, temperature, etc.

        Returns:
            DetectionEvent if low confidence detected
        """
        thresholds = self.config.get("output_confidence", {}).get("thresholds", {})
        min_acceptable = thresholds.get("min_acceptable", 0.7)
        critical_level = thresholds.get("critical_level", 0.5)

        # Track confidence history for decay detection
        if component not in self.confidence_history:
            self.confidence_history[component] = []

        self.confidence_history[component].append(confidence)

        # Keep last 10
        self.confidence_history[component] = self.confidence_history[component][-10:]

        # Check for low confidence
        if confidence < critical_level:
            return DetectionEvent(
                failure_class="agent",
                failure_type="very_low_confidence",
                severity="high",
                confidence=0.9,
                affected_components=[component],
                timestamp=datetime.utcnow(),
                detection_source="semantic_detector",
                signal_type=SignalType.SEMANTIC,
                suggested_action="reject_output_and_escalate",
                blast_radius="user",
                context={
                    "output_confidence": confidence,
                    "threshold": critical_level,
                    "output_sample": output[:200],
                    "model_metadata": model_metadata,
                },
            )
        elif confidence < min_acceptable:
            return DetectionEvent(
                failure_class="agent",
                failure_type="low_confidence_output",
                severity="medium",
                confidence=0.8,
                affected_components=[component],
                timestamp=datetime.utcnow(),
                detection_source="semantic_detector",
                signal_type=SignalType.SEMANTIC,
                suggested_action="regenerate_with_constraints",
                blast_radius="user",
                context={
                    "output_confidence": confidence,
                    "threshold": min_acceptable,
                    "output_sample": output[:200],
                    "model_metadata": model_metadata,
                },
            )

        # Check for confidence decay
        decay_event = self._check_confidence_decay(component, confidence)
        if decay_event:
            return decay_event

        return None

    def _check_confidence_decay(self, component: str, current_confidence: float) -> Optional[DetectionEvent]:
        """
        Detect declining confidence trend.
        Section 2.7 - Early warning before hallucination.
        """
        history = self.confidence_history.get(component, [])

        if len(history) < 5:
            return None

        # Calculate slope
        window = history[-5:]
        x = list(range(len(window)))
        y = window

        try:
            slope = statistics.covariance(x, y) / statistics.variance(x)
        except statistics.StatisticsError:
            return None

        decay_config = self.config.get("confidence_decay", {})
        slope_threshold = decay_config.get("slope_threshold", -0.15)

        if slope < slope_threshold:
            return DetectionEvent(
                failure_class="agent",
                failure_type="confidence_decay",
                severity="high",
                confidence=0.9,
                affected_components=[component],
                timestamp=datetime.utcnow(),
                detection_source="semantic_detector",
                signal_type=SignalType.SEMANTIC,
                suggested_action="trigger_degradation_before_hallucination",
                blast_radius="user",
                context={
                    "confidence_history": window,
                    "slope": slope,
                    "slope_threshold": slope_threshold,
                    "rationale": "Catches degradation while recovery is cheap",
                },
            )

        return None

    def detect_excessive_length(
        self, component: str, output: str, token_count: int
    ) -> Optional[DetectionEvent]:
        """Detect abnormally long responses."""
        thresholds = self.config.get("response_length", {}).get("thresholds", {})
        max_tokens = thresholds.get("max_tokens", 2000)

        if token_count > max_tokens:
            return DetectionEvent(
                failure_class="agent",
                failure_type="response_too_long",
                severity="medium",
                confidence=0.85,
                affected_components=[component],
                timestamp=datetime.utcnow(),
                detection_source="semantic_detector",
                signal_type=SignalType.SEMANTIC,
                suggested_action="truncate_and_flag",
                context={
                    "token_count": token_count,
                    "max_tokens": max_tokens,
                    "output_sample": output[:200],
                },
            )

        return None


class BehavioralDetector:
    """
    Behavioral pattern detection.
    Section 2.8 - Detect runaway agents, loops, cascades.
    """

    def __init__(self, config_path: Optional[str] = None):
        if config_path:
            self.config_path = Path(config_path)
        else:
            self.config_path = Path(__file__).parent.parent / "behavioral_detection.yaml"

        with open(self.config_path, "r") as f:
            self.config = yaml.safe_load(f)

        self.call_stack: Dict[str, List[str]] = {}
        self.event_history: Dict[str, List[datetime]] = {}

    def detect_recursion(
        self, component: str, function_name: str, call_stack: List[str]
    ) -> Optional[DetectionEvent]:
        """
        Detect runaway recursion.

        Args:
            component: Component name
            function_name: Function being called
            call_stack: Current call stack

        Returns:
            DetectionEvent if recursion detected
        """
        recursion_config = self.config.get("recursion_guard", {})
        max_reentries = recursion_config.get("max_reentries", 3)

        # Count how many times function appears in stack
        reentry_count = call_stack.count(function_name)

        if reentry_count > max_reentries:
            return DetectionEvent(
                failure_class="agent" if "agent" in component.lower() else "logic",
                failure_type="runaway_recursion",
                severity="critical",
                confidence=0.95,
                affected_components=[component],
                timestamp=datetime.utcnow(),
                detection_source="behavioral_detector",
                signal_type=SignalType.BEHAVIORAL,
                suggested_action="hard_stop",
                context={
                    "function_name": function_name,
                    "reentry_count": reentry_count,
                    "max_reentries": max_reentries,
                    "call_stack": call_stack,
                },
            )

        return None

    def detect_event_rate_anomaly(
        self, component: str, event_type: str, events_per_minute: float
    ) -> Optional[DetectionEvent]:
        """Detect abnormal event rates."""
        freq_config = self.config.get("event_frequency", {})
        baselines = freq_config.get("baselines", {})

        # Use generic baseline if specific not found
        baseline_config = baselines.get(event_type, baselines.get("api_calls", {}))

        expected = baseline_config.get("expected_per_min", 60)
        deviation_threshold = baseline_config.get("deviation_threshold", 0.4)

        # Check for spike
        if events_per_minute > expected * (1 + deviation_threshold):
            return DetectionEvent(
                failure_class="logic",
                failure_type="event_rate_spike",
                severity="medium",
                confidence=0.75,
                affected_components=[component],
                timestamp=datetime.utcnow(),
                detection_source="behavioral_detector",
                signal_type=SignalType.BEHAVIORAL,
                suggested_action="investigate_cause",
                context={
                    "event_type": event_type,
                    "current_rate": events_per_minute,
                    "expected_rate": expected,
                    "deviation": (events_per_minute - expected) / expected,
                },
            )

        # Check for drop
        if events_per_minute < expected * (1 - deviation_threshold):
            return DetectionEvent(
                failure_class="dependency",
                failure_type="event_rate_drop",
                severity="high",
                confidence=0.8,
                affected_components=[component],
                timestamp=datetime.utcnow(),
                detection_source="behavioral_detector",
                signal_type=SignalType.BEHAVIORAL,
                suggested_action="check_upstream_dependencies",
                context={
                    "event_type": event_type,
                    "current_rate": events_per_minute,
                    "expected_rate": expected,
                    "deviation": (expected - events_per_minute) / expected,
                },
            )

        return None


class SilenceDetector:
    """
    Silence detection - most missed signal.
    Section 2.9 - Absence of signal is itself a signal.
    """

    def __init__(self, config_path: Optional[str] = None):
        if config_path:
            self.config_path = Path(config_path)
        else:
            self.config_path = Path(__file__).parent.parent / "detection_signals.yaml"

        with open(self.config_path, "r") as f:
            self.config = yaml.safe_load(f)

        self.last_signal: Dict[str, Dict[str, datetime]] = {}

    def record_signal(self, component: str, signal_type: str) -> None:
        """Record that a signal was received."""
        if component not in self.last_signal:
            self.last_signal[component] = {}

        self.last_signal[component][signal_type] = datetime.utcnow()

    def detect_silence(self, component: str) -> Optional[DetectionEvent]:
        """
        Detect if component has gone silent.

        Args:
            component: Component to check

        Returns:
            DetectionEvent if silence detected
        """
        silence_config = self.config.get("silence_detection", {})
        expected_events = silence_config.get("expected_events", {})

        if component not in self.last_signal:
            # Never heard from this component
            return DetectionEvent(
                failure_class="infra",
                failure_type="total_silence",
                severity="critical",
                confidence=0.9,
                affected_components=[component],
                timestamp=datetime.utcnow(),
                detection_source="silence_detector",
                signal_type=SignalType.SILENCE,
                suggested_action="assume_dead",
                context={"silence_type": "total_silence", "message": "Component never sent signals"},
            )

        # Check each signal type
        missing_signals = []

        for signal_type, config in expected_events.items():
            interval_sec = config.get("interval_sec", 60)
            miss_limit = config.get("miss_limit", 2)

            last_ts = self.last_signal[component].get(signal_type)

            if last_ts is None:
                missing_signals.append(signal_type)
                continue

            time_since = (datetime.utcnow() - last_ts).total_seconds()

            if time_since > interval_sec * miss_limit:
                missing_signals.append(signal_type)

        if missing_signals:
            severity = "critical" if "heartbeats" in missing_signals else "high"

            return DetectionEvent(
                failure_class="infra",
                failure_type="partial_silence",
                severity=severity,
                confidence=0.85,
                affected_components=[component],
                timestamp=datetime.utcnow(),
                detection_source="silence_detector",
                signal_type=SignalType.SILENCE,
                suggested_action="investigate_instrumentation",
                context={
                    "silence_type": "partial_silence",
                    "missing_signals": missing_signals,
                    "last_signals": {k: v.isoformat() for k, v in self.last_signal[component].items()},
                },
            )

        return None
