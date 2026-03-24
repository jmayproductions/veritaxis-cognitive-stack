"""
ASA Trust Index Module - Agent and inspector trust tracking

Calculates and tracks trust indices for QA agents and human inspectors
based on historical performance, patterns, and outcomes.
"""

from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass, field
from collections import defaultdict, deque
import statistics


class TrustTier(Enum):
    """Trust tier classifications"""
    ELITE = "elite"  # 0.9+ trust
    TRUSTED = "trusted"  # 0.75-0.9 trust
    STANDARD = "standard"  # 0.6-0.75 trust
    DEGRADED = "degraded"  # 0.4-0.6 trust
    PROBATION = "probation"  # 0.2-0.4 trust
    SUSPENDED = "suspended"  # <0.2 trust


@dataclass
class TrustMetrics:
    """Detailed trust metrics for an entity"""
    entity_id: str
    entity_type: str  # 'agent' or 'inspector'
    trust_score: float  # 0.0-1.0
    trust_tier: TrustTier
    total_decisions: int
    correct_decisions: int
    incorrect_decisions: int
    accuracy: float
    false_positive_rate: float
    false_negative_rate: float
    avg_confidence: float
    consistency_score: float  # How consistent are decisions over time
    recent_trend: str  # 'improving', 'stable', 'declining'
    last_updated: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TrustEvent:
    """Event affecting trust"""
    event_id: str
    entity_id: str
    event_type: str  # 'correct', 'incorrect', 'override', 'escalation'
    impact: float  # Impact on trust (-1.0 to +1.0)
    context: Dict[str, Any]
    timestamp: datetime


class TrustIndexTracker:
    """
    Tracks and calculates trust indices for agents and inspectors
    
    Features:
    - Historical performance tracking
    - Dynamic trust score calculation
    - Pattern recognition (time-of-day, asset-type specific)
    - Trend analysis (improving/declining)
    - Trust tier classification
    - Comparative analysis across entities
    """
    
    def __init__(
        self,
        history_window_days: int = 30,
        min_decisions_for_trust: int = 10
    ):
        self.history_window_days = history_window_days
        self.min_decisions = min_decisions_for_trust
        
        # Storage
        self._trust_metrics: Dict[str, TrustMetrics] = {}
        self._trust_events: Dict[str, deque] = defaultdict(lambda: deque(maxlen=1000))
        self._decision_history: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        
        # Pattern tracking
        self._time_of_day_patterns: Dict[str, Dict[int, float]] = defaultdict(
            lambda: defaultdict(float)
        )
        self._asset_type_patterns: Dict[str, Dict[str, float]] = defaultdict(
            lambda: defaultdict(float)
        )
    
    def record_decision(
        self,
        entity_id: str,
        entity_type: str,
        correct: bool,
        confidence: float,
        context: Optional[Dict[str, Any]] = None
    ):
        """
        Record a decision and update trust
        
        Args:
            entity_id: Agent or inspector ID
            entity_type: 'agent' or 'inspector'
            correct: Whether decision was correct
            confidence: Decision confidence (0-1)
            context: Additional context (asset_type, time_of_day, etc.)
        """
        ctx = context or {}
        
        # Record decision
        decision = {
            'timestamp': datetime.now(),
            'correct': correct,
            'confidence': confidence,
            'context': ctx
        }
        self._decision_history[entity_id].append(decision)
        
        # Record trust event
        impact = 0.1 if correct else -0.15
        if correct and confidence > 0.9:
            impact = 0.15  # Bonus for high-confidence correct decisions
        elif not correct and confidence > 0.8:
            impact = -0.25  # Penalty for high-confidence incorrect decisions
        
        event = TrustEvent(
            event_id=f"event_{entity_id}_{len(self._trust_events[entity_id])}",
            entity_id=entity_id,
            event_type='correct' if correct else 'incorrect',
            impact=impact,
            context=ctx,
            timestamp=datetime.now()
        )
        self._trust_events[entity_id].append(event)
        
        # Update patterns
        if 'time_of_day' in ctx:
            hour = ctx['time_of_day']
            self._time_of_day_patterns[entity_id][hour] = (
                self._time_of_day_patterns[entity_id][hour] * 0.9 +
                (1.0 if correct else 0.0) * 0.1
            )
        
        if 'asset_type' in ctx:
            asset_type = ctx['asset_type']
            self._asset_type_patterns[entity_id][asset_type] = (
                self._asset_type_patterns[entity_id][asset_type] * 0.9 +
                (1.0 if correct else 0.0) * 0.1
            )
        
        # Recalculate trust
        self._calculate_trust(entity_id, entity_type)
    
    def record_override(
        self,
        entity_id: str,
        entity_type: str,
        justified: bool,
        context: Optional[Dict[str, Any]] = None
    ):
        """
        Record an override event (inspector overriding agent)
        
        Args:
            entity_id: Entity that was overridden
            entity_type: 'agent' or 'inspector'
            justified: Whether override was justified
            context: Override context
        """
        # Justified override = negative impact on overridden entity
        # Unjustified override = neutral (might be preference, not error)
        impact = -0.10 if justified else -0.02
        
        event = TrustEvent(
            event_id=f"override_{entity_id}_{len(self._trust_events[entity_id])}",
            entity_id=entity_id,
            event_type='override',
            impact=impact,
            context=context or {},
            timestamp=datetime.now()
        )
        self._trust_events[entity_id].append(event)
        
        self._calculate_trust(entity_id, entity_type)
    
    def get_trust_metrics(self, entity_id: str) -> Optional[TrustMetrics]:
        """Get current trust metrics for entity"""
        return self._trust_metrics.get(entity_id)
    
    def get_trust_score(self, entity_id: str) -> float:
        """Get trust score for entity (0-1)"""
        metrics = self._trust_metrics.get(entity_id)
        return metrics.trust_score if metrics else 0.5  # Default to neutral
    
    def get_pattern_insights(
        self,
        entity_id: str
    ) -> Dict[str, Any]:
        """
        Get pattern insights for entity
        
        Returns:
            Patterns and recommendations
        """
        insights = {
            'entity_id': entity_id,
            'time_of_day_patterns': {},
            'asset_type_patterns': {},
            'recommendations': []
        }
        
        # Time-of-day patterns
        if entity_id in self._time_of_day_patterns:
            patterns = self._time_of_day_patterns[entity_id]
            if patterns:
                best_hour = max(patterns.items(), key=lambda x: x[1])
                worst_hour = min(patterns.items(), key=lambda x: x[1])
                
                insights['time_of_day_patterns'] = {
                    'best_performance_hour': best_hour[0],
                    'best_performance_rate': best_hour[1],
                    'worst_performance_hour': worst_hour[0],
                    'worst_performance_rate': worst_hour[1]
                }
                
                if worst_hour[1] < 0.6:
                    insights['recommendations'].append(
                        f"Performance degrades at hour {worst_hour[0]} "
                        f"({worst_hour[1]:.1%} accuracy). Consider additional oversight."
                    )
        
        # Asset-type patterns
        if entity_id in self._asset_type_patterns:
            patterns = self._asset_type_patterns[entity_id]
            if patterns:
                weak_assets = [
                    (asset, rate) for asset, rate in patterns.items()
                    if rate < 0.7
                ]
                
                insights['asset_type_patterns'] = dict(patterns)
                
                if weak_assets:
                    insights['recommendations'].append(
                        f"Lower accuracy on asset types: {', '.join(a for a, r in weak_assets)}. "
                        "Consider specialized training."
                    )
        
        return insights
    
    def get_comparative_rankings(
        self,
        entity_type: str = 'agent'
    ) -> List[Tuple[str, float]]:
        """
        Get ranked list of entities by trust score
        
        Args:
            entity_type: 'agent' or 'inspector'
        
        Returns:
            List of (entity_id, trust_score) tuples, sorted descending
        """
        entities = [
            (entity_id, metrics.trust_score)
            for entity_id, metrics in self._trust_metrics.items()
            if metrics.entity_type == entity_type
        ]
        
        return sorted(entities, key=lambda x: x[1], reverse=True)
    
    def _calculate_trust(self, entity_id: str, entity_type: str):
        """Calculate comprehensive trust metrics for entity"""
        # Get recent history
        cutoff = datetime.now() - timedelta(days=self.history_window_days)
        recent_decisions = [
            d for d in self._decision_history[entity_id]
            if d['timestamp'] >= cutoff
        ]
        
        if len(recent_decisions) < self.min_decisions:
            # Not enough data, use default
            metrics = TrustMetrics(
                entity_id=entity_id,
                entity_type=entity_type,
                trust_score=0.5,
                trust_tier=TrustTier.STANDARD,
                total_decisions=len(recent_decisions),
                correct_decisions=0,
                incorrect_decisions=0,
                accuracy=0.0,
                false_positive_rate=0.0,
                false_negative_rate=0.0,
                avg_confidence=0.0,
                consistency_score=0.0,
                recent_trend='unknown',
                last_updated=datetime.now()
            )
            self._trust_metrics[entity_id] = metrics
            return
        
        # Calculate basic metrics
        total = len(recent_decisions)
        correct = sum(1 for d in recent_decisions if d['correct'])
        incorrect = total - correct
        accuracy = correct / total if total > 0 else 0.0
        
        # Calculate false positive/negative rates (if available in context)
        false_positives = sum(
            1 for d in recent_decisions
            if not d['correct'] and d.get('context', {}).get('error_type') == 'false_positive'
        )
        false_negatives = sum(
            1 for d in recent_decisions
            if not d['correct'] and d.get('context', {}).get('error_type') == 'false_negative'
        )
        
        fp_rate = false_positives / total if total > 0 else 0.0
        fn_rate = false_negatives / total if total > 0 else 0.0
        
        # Average confidence
        avg_conf = statistics.mean(d['confidence'] for d in recent_decisions) if recent_decisions else 0.0
        
        # Consistency score (inverse of confidence variance)
        if len(recent_decisions) > 1:
            conf_variance = statistics.variance(d['confidence'] for d in recent_decisions)
            consistency = max(0.0, 1.0 - conf_variance)
        else:
            consistency = 0.5
        
        # Trend analysis (compare first half vs second half)
        mid = len(recent_decisions) // 2
        if mid > 0:
            first_half_acc = sum(1 for d in recent_decisions[:mid] if d['correct']) / mid
            second_half_acc = sum(1 for d in recent_decisions[mid:] if d['correct']) / (total - mid)
            
            if second_half_acc > first_half_acc + 0.05:
                trend = 'improving'
            elif second_half_acc < first_half_acc - 0.05:
                trend = 'declining'
            else:
                trend = 'stable'
        else:
            trend = 'stable'
        
        # Calculate composite trust score
        # Weights: accuracy (50%), consistency (20%), confidence (15%), trend (15%)
        trust_score = (
            accuracy * 0.50 +
            consistency * 0.20 +
            avg_conf * 0.15 +
            (1.0 if trend == 'improving' else 0.5 if trend == 'stable' else 0.0) * 0.15
        )
        
        # Penalties
        if fp_rate > 0.2:
            trust_score *= 0.9  # 10% penalty for high FP rate
        if fn_rate > 0.2:
            trust_score *= 0.85  # 15% penalty for high FN rate (more serious)
        
        # Clamp to [0, 1]
        trust_score = max(0.0, min(1.0, trust_score))
        
        # Determine tier
        if trust_score >= 0.9:
            tier = TrustTier.ELITE
        elif trust_score >= 0.75:
            tier = TrustTier.TRUSTED
        elif trust_score >= 0.6:
            tier = TrustTier.STANDARD
        elif trust_score >= 0.4:
            tier = TrustTier.DEGRADED
        elif trust_score >= 0.2:
            tier = TrustTier.PROBATION
        else:
            tier = TrustTier.SUSPENDED
        
        # Create metrics
        metrics = TrustMetrics(
            entity_id=entity_id,
            entity_type=entity_type,
            trust_score=trust_score,
            trust_tier=tier,
            total_decisions=total,
            correct_decisions=correct,
            incorrect_decisions=incorrect,
            accuracy=accuracy,
            false_positive_rate=fp_rate,
            false_negative_rate=fn_rate,
            avg_confidence=avg_conf,
            consistency_score=consistency,
            recent_trend=trend,
            last_updated=datetime.now()
        )
        
        self._trust_metrics[entity_id] = metrics
