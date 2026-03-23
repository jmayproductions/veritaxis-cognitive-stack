# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Feedback Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class FeedbackType(str, Enum):
    """Types of feedback."""
    EXPLICIT = "explicit"        # Direct feedback
    IMPLICIT = "implicit"        # Inferred feedback
    CORRECTIVE = "corrective"    # Error correction
    REINFORCING = "reinforcing"  # Success confirmation
    COMPARATIVE = "comparative"  # Relative feedback


class FeedbackSource(str, Enum):
    """Sources of feedback."""
    USER = "user"
    SYSTEM = "system"
    SELF = "self"
    ENVIRONMENT = "environment"
    ORACLE = "oracle"


class FeedbackValence(str, Enum):
    """Feedback valence."""
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    MIXED = "mixed"


@dataclass
class FeedbackSignal:
    """A feedback signal."""
    signal_id: str
    feedback_type: FeedbackType
    source: FeedbackSource
    valence: FeedbackValence
    strength: float  # 0.0 to 1.0
    content: Any
    context: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class FeedbackSummary:
    """Summary of feedback signals."""
    total_signals: int
    positive_ratio: float
    negative_ratio: float
    average_strength: float
    dominant_type: FeedbackType
    dominant_source: FeedbackSource


class FeedbackEngine:
    """
    Engine for processing learning feedback.
    
    Handles:
    - Feedback collection
    - Feedback interpretation
    - Feedback aggregation
    - Learning signal extraction
    """
    
    def __init__(self):
        self._signals: List[FeedbackSignal] = []
        self._handlers: Dict[FeedbackType, List[Callable]] = {}
        self._aggregation_window = 100
    
    def receive(
        self,
        feedback_type: FeedbackType,
        content: Any,
        source: FeedbackSource = FeedbackSource.SYSTEM,
        valence: Optional[FeedbackValence] = None,
        strength: float = 0.5,
        context: Optional[Dict[str, Any]] = None,
    ) -> FeedbackSignal:
        """Receive and process a feedback signal."""
        # Auto-detect valence if not provided
        if valence is None:
            valence = self._infer_valence(content)
        
        signal = FeedbackSignal(
            signal_id=str(uuid.uuid4()),
            feedback_type=feedback_type,
            source=source,
            valence=valence,
            strength=strength,
            content=content,
            context=context or {},
        )
        
        self._signals.append(signal)
        self._dispatch(signal)
        
        return signal
    
    def _infer_valence(self, content: Any) -> FeedbackValence:
        """Infer valence from content."""
        if isinstance(content, (int, float)):
            if content > 0:
                return FeedbackValence.POSITIVE
            elif content < 0:
                return FeedbackValence.NEGATIVE
            else:
                return FeedbackValence.NEUTRAL
        
        if isinstance(content, dict):
            success = content.get("success", None)
            if success is True:
                return FeedbackValence.POSITIVE
            elif success is False:
                return FeedbackValence.NEGATIVE
        
        return FeedbackValence.NEUTRAL
    
    def _dispatch(self, signal: FeedbackSignal) -> None:
        """Dispatch signal to registered handlers."""
        handlers = self._handlers.get(signal.feedback_type, [])
        for handler in handlers:
            try:
                handler(signal)
            except Exception:
                pass  # Don't let handlers break the engine
    
    def register_handler(
        self,
        feedback_type: FeedbackType,
        handler: Callable[[FeedbackSignal], None],
    ) -> None:
        """Register a handler for a feedback type."""
        if feedback_type not in self._handlers:
            self._handlers[feedback_type] = []
        self._handlers[feedback_type].append(handler)
    
    def aggregate(
        self,
        window: Optional[int] = None,
    ) -> FeedbackSummary:
        """Aggregate recent feedback signals."""
        window = window or self._aggregation_window
        recent = self._signals[-window:]
        
        if not recent:
            return FeedbackSummary(
                total_signals=0,
                positive_ratio=0.0,
                negative_ratio=0.0,
                average_strength=0.0,
                dominant_type=FeedbackType.EXPLICIT,
                dominant_source=FeedbackSource.SYSTEM,
            )
        
        positive = sum(1 for s in recent if s.valence == FeedbackValence.POSITIVE)
        negative = sum(1 for s in recent if s.valence == FeedbackValence.NEGATIVE)
        total = len(recent)
        
        avg_strength = sum(s.strength for s in recent) / total
        
        # Find dominant type and source
        type_counts: Dict[FeedbackType, int] = {}
        source_counts: Dict[FeedbackSource, int] = {}
        
        for s in recent:
            type_counts[s.feedback_type] = type_counts.get(s.feedback_type, 0) + 1
            source_counts[s.source] = source_counts.get(s.source, 0) + 1
        
        dominant_type = max(type_counts.keys(), key=lambda t: type_counts[t])
        dominant_source = max(source_counts.keys(), key=lambda s: source_counts[s])
        
        return FeedbackSummary(
            total_signals=total,
            positive_ratio=positive / total,
            negative_ratio=negative / total,
            average_strength=avg_strength,
            dominant_type=dominant_type,
            dominant_source=dominant_source,
        )
    
    def extract_learning_signal(
        self,
        context_filter: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Extract a learning signal from recent feedback."""
        summary = self.aggregate()
        
        # Filter by context if provided
        if context_filter:
            relevant = [
                s for s in self._signals[-self._aggregation_window:]
                if all(s.context.get(k) == v for k, v in context_filter.items())
            ]
        else:
            relevant = self._signals[-self._aggregation_window:]
        
        if not relevant:
            return {"signal": 0.0, "confidence": 0.0, "samples": 0}
        
        # Calculate weighted learning signal
        signal_value = 0.0
        total_weight = 0.0
        
        for s in relevant:
            weight = s.strength
            if s.valence == FeedbackValence.POSITIVE:
                signal_value += weight
            elif s.valence == FeedbackValence.NEGATIVE:
                signal_value -= weight
            total_weight += weight
        
        normalized_signal = signal_value / total_weight if total_weight > 0 else 0.0
        
        return {
            "signal": normalized_signal,
            "confidence": min(1.0, len(relevant) / 10),  # More samples = more confidence
            "samples": len(relevant),
            "summary": summary,
        }
    
    def get_feedback_history(
        self,
        feedback_type: Optional[FeedbackType] = None,
        source: Optional[FeedbackSource] = None,
        limit: int = 50,
    ) -> List[FeedbackSignal]:
        """Get filtered feedback history."""
        signals = self._signals
        
        if feedback_type:
            signals = [s for s in signals if s.feedback_type == feedback_type]
        if source:
            signals = [s for s in signals if s.source == source]
        
        return signals[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get feedback engine statistics."""
        by_type = {}
        by_source = {}
        by_valence = {}
        
        for s in self._signals:
            by_type[s.feedback_type.value] = by_type.get(s.feedback_type.value, 0) + 1
            by_source[s.source.value] = by_source.get(s.source.value, 0) + 1
            by_valence[s.valence.value] = by_valence.get(s.valence.value, 0) + 1
        
        return {
            "total_signals": len(self._signals),
            "handlers_registered": sum(len(h) for h in self._handlers.values()),
            "by_type": by_type,
            "by_source": by_source,
            "by_valence": by_valence,
        }
