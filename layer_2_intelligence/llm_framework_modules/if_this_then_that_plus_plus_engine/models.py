"""
Core data models for ITT++ Engine
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Union
from datetime import datetime


class SignalType(Enum):
    """Signal data types"""
    NUMBER = "number"
    STRING = "string"
    BOOLEAN = "boolean"
    ENUM = "enum"
    ARRAY = "array"
    OBJECT = "object"


class ConditionOperator(Enum):
    """Condition comparison operators"""
    EQUALS = "=="
    NOT_EQUALS = "!="
    GREATER_THAN = ">"
    GREATER_THAN_OR_EQUAL = ">="
    LESS_THAN = "<"
    LESS_THAN_OR_EQUAL = "<="
    IN = "in"
    NOT_IN = "not_in"
    CONTAINS = "contains"
    MATCHES = "matches"
    EXISTS = "exists"


class FallbackStrategy(Enum):
    """Behavior when signal is missing"""
    FAIL = "fail"  # Condition fails
    SKIP = "skip"  # Condition ignored
    DEFAULT = "default"  # Use default value


class DecisionType(Enum):
    """Decision action types"""
    ALLOW = "allow"
    BLOCK = "block"
    REVIEW = "review"
    REDIRECT = "redirect"
    RECOMMEND = "recommend"
    PRICE = "price"
    CUSTOM = "custom"


class ConflictResolutionStrategy(Enum):
    """Strategies for resolving conflicts"""
    PRIORITY_WINS = "priority_wins"
    CONFIDENCE_WINS = "confidence_wins"
    WEIGHTED = "weighted"
    DOMAIN_SPECIFIC = "domain_specific"
    MULTI_WINNER = "multi_winner"


class OverrideType(Enum):
    """Override types"""
    MANUAL = "manual"
    SYSTEM = "system"
    EMERGENCY = "emergency"


class PriorityGroup(Enum):
    """Priority tiers"""
    SAFETY = 1000
    COMPLIANCE = 800
    UX = 600
    MONETIZATION = 400
    OTHER = 200


@dataclass
class Signal:
    """A typed, named value extracted from input data"""
    name: str
    value: Any
    signal_type: SignalType
    confidence: float = 1.0
    source: str = "input"
    timestamp: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        if not 0 <= self.confidence <= 1:
            raise ValueError("Confidence must be between 0 and 1")


@dataclass
class Condition:
    """A single testable assertion about a signal"""
    signal_name: str
    operator: ConditionOperator
    threshold: Any
    weight: float = 1.0
    is_soft: bool = False
    fallback: FallbackStrategy = FallbackStrategy.FAIL
    default_value: Any = None
    
    def __post_init__(self):
        if self.weight < 0:
            raise ValueError("Weight must be non-negative")


@dataclass
class ConditionSet:
    """Logical combination of conditions"""
    conditions: List[Condition]
    logic: str = "AND"  # AND, OR, NOT
    
    def __post_init__(self):
        if self.logic not in ["AND", "OR", "NOT"]:
            raise ValueError("Logic must be AND, OR, or NOT")


@dataclass
class Rule:
    """A named, priority-tagged logical unit"""
    id: str
    name: str
    priority: int
    priority_group: PriorityGroup
    condition_set: ConditionSet
    decision_template: Dict[str, Any]
    conflict_strategy: ConflictResolutionStrategy = ConflictResolutionStrategy.PRIORITY_WINS
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def compute_confidence(self, signals: Dict[str, Signal], condition_results: Dict[str, float]) -> float:
        """Compute confidence based on signal confidence and condition strength"""
        relevant_signals = [
            signals[c.signal_name] for c in self.condition_set.conditions
            if c.signal_name in signals
        ]
        
        if not relevant_signals:
            return 0.0
        
        # Average signal confidence
        signal_conf = sum(s.confidence for s in relevant_signals) / len(relevant_signals)
        
        # Average condition strength (for soft conditions)
        soft_conditions = [c for c in self.condition_set.conditions if c.is_soft]
        if soft_conditions:
            condition_strength = sum(
                condition_results.get(c.signal_name, 0.0) for c in soft_conditions
            ) / len(soft_conditions)
            return (signal_conf + condition_strength) / 2
        
        return signal_conf


@dataclass
class Decision:
    """A proposed action or output state"""
    decision_type: DecisionType
    payload: Dict[str, Any]
    confidence: float
    rule_id: str
    rule_name: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Conflict:
    """A detected conflict between rules"""
    rules: List[Rule]
    decisions: List[Decision]
    resolution_strategy: ConflictResolutionStrategy


@dataclass
class Override:
    """A mechanism to short-circuit evaluation"""
    id: str
    override_type: OverrideType
    scope: Dict[str, Any]  # Conditions for when override applies
    decision: Dict[str, Any]
    reason: str
    author: str
    valid_from: datetime = field(default_factory=datetime.now)
    valid_until: Optional[datetime] = None
    
    def is_active(self, current_time: datetime) -> bool:
        """Check if override is currently active"""
        if current_time < self.valid_from:
            return False
        if self.valid_until and current_time > self.valid_until:
            return False
        return True
    
    def matches_context(self, signals: Dict[str, Signal]) -> bool:
        """Check if override applies to current context"""
        for key, expected_value in self.scope.items():
            if key not in signals:
                return False
            if signals[key].value != expected_value:
                return False
        return True


@dataclass
class EvaluationContext:
    """Complete runtime state for a single evaluation"""
    signals: Dict[str, Signal]
    active_rules: List[Rule]
    overrides: List[Override]
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class EngineOutput:
    """Complete evaluation output"""
    decisions: List[Decision]
    conflicts_detected: List[Dict[str, Any]]
    rules_triggered: List[str]
    rules_suppressed: List[Dict[str, Any]]
    signals_used: List[Dict[str, Any]]
    override_applied: Optional[Dict[str, Any]] = None
    evaluation_time_ms: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            "decisions": [
                {
                    "type": d.decision_type.value,
                    "payload": d.payload,
                    "confidence": d.confidence,
                    "rule_id": d.rule_id,
                    "rule_name": d.rule_name,
                }
                for d in self.decisions
            ],
            "conflicts_detected": self.conflicts_detected,
            "rules_triggered": self.rules_triggered,
            "rules_suppressed": self.rules_suppressed,
            "signals_used": self.signals_used,
            "override_applied": self.override_applied,
            "evaluation_time_ms": self.evaluation_time_ms,
            "timestamp": self.timestamp.isoformat(),
        }
