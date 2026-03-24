"""
Multi-Signal Detector - Aggregates all detection signals.
Section 2.11 - Confidence scoring with signal agreement.
"""

import yaml
from typing import Dict, Any, Optional, List
from pathlib import Path
from datetime import datetime
from collections import defaultdict

from .detection import (
    DetectionEvent,
    MetricsDetector,
    SemanticDetector,
    BehavioralDetector,
    SilenceDetector,
    SignalType,
)


class MultiSignalDetector:
    """
    Aggregates detections from all signal types.
    Section 2.11 - Confidence = f(signal_count, signal_agreement, historical_match)
    """

    def __init__(self, config_path: Optional[str] = None):
        if config_path:
            self.config_path = Path(config_path)
        else:
            self.config_path = Path(__file__).parent.parent / "detection_signals.yaml"

        with open(self.config_path, "r") as f:
            self.config = yaml.safe_load(f)

        # Initialize individual detectors
        self.metrics = MetricsDetector()
        self.semantic = SemanticDetector()
        self.behavioral = BehavioralDetector()
        self.silence = SilenceDetector()

        # Historical detection for pattern matching
        self.detection_history: Dict[str, List[DetectionEvent]] = defaultdict(list)

    def aggregate_detections(self, detections: List[DetectionEvent]) -> Optional[DetectionEvent]:
        """
        Aggregate multiple detections into single high-confidence event.

        Args:
            detections: List of detection events from various signals

        Returns:
            Aggregated detection with confidence score
        """
        if not detections:
            return None

        # Get confidence scoring config
        confidence_config = self.config.get("confidence_scoring", {})
        weights = confidence_config.get("weights", {})

        # Calculate signal count factor
        signal_count = len(detections)
        signal_count_weight = weights.get("signal_count", 0.3)
        signal_count_factor = min(signal_count / 3.0, 1.0)  # Cap at 3 signals

        # Calculate signal agreement factor
        signal_agreement_weight = weights.get("signal_agreement", 0.4)
        signal_agreement_factor = self._calculate_agreement(detections)

        # Calculate historical match factor
        historical_match_weight = weights.get("historical_match", 0.3)
        historical_match_factor = self._calculate_historical_match(detections)

        # Compute weighted confidence
        confidence = (
            signal_count_factor * signal_count_weight
            + signal_agreement_factor * signal_agreement_weight
            + historical_match_factor * historical_match_weight
        )

        # Take the most severe detection as base
        primary_detection = max(detections, key=lambda d: self._severity_rank(d.severity))

        # Aggregate context from all detections
        aggregated_context = {
            "signal_count": signal_count,
            "signal_types": [d.signal_type.value for d in detections],
            "signal_agreement": signal_agreement_factor,
            "historical_match": historical_match_factor,
            "contributing_detections": [
                {
                    "source": d.detection_source,
                    "type": d.failure_type,
                    "confidence": d.confidence,
                    "signal_type": d.signal_type.value,
                }
                for d in detections
            ],
        }

        # Merge context from primary detection
        aggregated_context.update(primary_detection.context)

        # Create aggregated detection
        return DetectionEvent(
            failure_class=primary_detection.failure_class,
            failure_type=primary_detection.failure_type,
            severity=primary_detection.severity,
            confidence=confidence,
            affected_components=list(
                set(comp for d in detections for comp in d.affected_components)
            ),
            timestamp=datetime.utcnow(),
            detection_source="multi_signal_detector",
            signal_type=primary_detection.signal_type,
            signal_count=signal_count,
            signal_agreement=signal_agreement_factor,
            suggested_action=primary_detection.suggested_action,
            blast_radius=primary_detection.blast_radius,
            context=aggregated_context,
        )

    def _calculate_agreement(self, detections: List[DetectionEvent]) -> float:
        """
        Calculate agreement between signals.
        Agreement = how many detections point to same failure_class.
        """
        if len(detections) <= 1:
            return 1.0

        # Count detections per failure_class
        class_counts = defaultdict(int)
        for d in detections:
            class_counts[d.failure_class] += 1

        # Agreement is ratio of most common class
        max_count = max(class_counts.values())
        return max_count / len(detections)

    def _calculate_historical_match(self, detections: List[DetectionEvent]) -> float:
        """
        Calculate historical match factor.
        Higher if this failure pattern has been seen before.
        """
        if not detections:
            return 0.0

        # Get primary detection
        primary = detections[0]
        component = primary.affected_components[0] if primary.affected_components else "unknown"

        # Check history
        history = self.detection_history.get(component, [])

        if not history:
            return 0.5  # Neutral if no history

        # Look for similar past detections
        similar_count = sum(
            1
            for h in history
            if h.failure_class == primary.failure_class and h.failure_type == primary.failure_type
        )

        # Return ratio, but cap at 1.0
        return min(similar_count / 10.0, 1.0)

    def _severity_rank(self, severity: str) -> int:
        """Convert severity to numeric rank."""
        ranks = {
            "existential": 5,
            "critical": 4,
            "high": 3,
            "medium": 2,
            "low": 1,
        }
        return ranks.get(severity, 0)

    def record_detection(self, detection: DetectionEvent) -> None:
        """
        Record detection in history for pattern matching.

        Args:
            detection: Detection event to record
        """
        for component in detection.affected_components:
            self.detection_history[component].append(detection)

            # Keep only last 100 per component
            self.detection_history[component] = self.detection_history[component][-100:]


class DetectionOrchestrator:
    """
    Orchestrates detection workflow.
    Section 2.12 - Detect → Classify → Route → Act
    """

    def __init__(self):
        self.multi_signal = MultiSignalDetector()
        self.pending_detections: Dict[str, List[DetectionEvent]] = defaultdict(list)

    def add_detection(self, detection: DetectionEvent) -> None:
        """
        Add detection to pending queue.

        Args:
            detection: Detection event from any detector
        """
        # Group by component for aggregation
        component = detection.affected_components[0] if detection.affected_components else "unknown"
        self.pending_detections[component].append(detection)

    def flush_detections(self, component: str) -> Optional[DetectionEvent]:
        """
        Flush pending detections for component and return aggregated event.

        Args:
            component: Component to flush detections for

        Returns:
            Aggregated detection if any pending
        """
        detections = self.pending_detections.get(component, [])

        if not detections:
            return None

        # Aggregate
        aggregated = self.multi_signal.aggregate_detections(detections)

        # Record in history
        if aggregated:
            self.multi_signal.record_detection(aggregated)

        # Clear pending
        self.pending_detections[component] = []

        return aggregated

    def flush_all(self) -> List[DetectionEvent]:
        """
        Flush all pending detections.

        Returns:
            List of aggregated detection events
        """
        results = []

        for component in list(self.pending_detections.keys()):
            detection = self.flush_detections(component)
            if detection:
                results.append(detection)

        return results
