"""
Confidence Components - Where Truth Comes From
===============================================

Each component is computed independently from specific signals.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod


class ComponentComputer(ABC):
    """Base class for computing confidence components."""
    
    @abstractmethod
    def compute(self, signals: Dict[str, Any]) -> float:
        """Compute component value from signals."""
        pass


class EpistemicUncertaintyComputer(ComponentComputer):
    """
    "Do we even know enough to answer this?"
    
    Signals:
    - sparse_data: bool
    - novel_domain: bool  
    - logical_gaps: int
    - speculative_reasoning: bool
    """
    
    def compute(self, signals: Dict[str, Any]) -> float:
        score = 1.0
        
        if signals.get("sparse_data", False):
            score -= 0.3
        if signals.get("novel_domain", False):
            score -= 0.25
        
        logical_gaps = signals.get("logical_gaps", 0)
        score -= min(0.3, logical_gaps * 0.1)
        
        if signals.get("speculative_reasoning", False):
            score -= 0.2
        
        return max(0.0, score)


class DataQualityComputer(ComponentComputer):
    """
    "Are the inputs reliable?"
    
    Signals:
    - source_credibility: float (0-1)
    - missing_fields: int
    - extraction_confidence: float (0-1)
    - contradictory_sources: bool
    """
    
    def compute(self, signals: Dict[str, Any]) -> float:
        score = 1.0
        
        credibility = signals.get("source_credibility", 1.0)
        score *= credibility
        
        missing = signals.get("missing_fields", 0)
        score -= min(0.3, missing * 0.05)
        
        extraction = signals.get("extraction_confidence", 1.0)
        score *= (0.5 + 0.5 * extraction)
        
        if signals.get("contradictory_sources", False):
            score *= 0.6
        
        return max(0.0, min(1.0, score))


class ModelAgreementComputer(ComponentComputer):
    """
    "Do multiple reasoning paths agree?"
    
    Signals:
    - ensemble_divergence: float (0-1, lower = more agreement)
    - agent_disagreement: int (count)
    - agreement_ratio: float (0-1)
    """
    
    def compute(self, signals: Dict[str, Any]) -> float:
        divergence = signals.get("ensemble_divergence", 0.0)
        disagreements = signals.get("agent_disagreement", 0)
        agreement = signals.get("agreement_ratio", 1.0)
        
        score = agreement
        score -= divergence * 0.5
        score -= min(0.3, disagreements * 0.1)
        
        return max(0.0, min(1.0, score))


class TemporalRelevanceComputer(ComponentComputer):
    """
    "Is this still true now?"
    
    Signals:
    - data_age_hours: float
    - domain_half_life_hours: float
    - event_volatility: float (0-1)
    """
    
    def compute(self, signals: Dict[str, Any]) -> float:
        age = signals.get("data_age_hours", 0.0)
        half_life = signals.get("domain_half_life_hours", 720.0)  # 30 days default
        volatility = signals.get("event_volatility", 0.0)
        
        # Exponential decay based on half-life
        import math
        decay = math.exp(-0.693 * age / half_life) if half_life > 0 else 0.0
        
        # Volatility penalty
        decay *= (1.0 - volatility * 0.3)
        
        return max(0.0, min(1.0, decay))


class AdversarialRiskComputer(ComponentComputer):
    """
    "Is this domain actively hostile?"
    
    Signals:
    - deception_flags: int
    - narrative_warfare: bool
    - anomaly_density: float (0-1)
    - prior_attacks: int
    """
    
    def compute(self, signals: Dict[str, Any]) -> float:
        risk = 0.0
        
        deception = signals.get("deception_flags", 0)
        risk += min(0.4, deception * 0.15)
        
        if signals.get("narrative_warfare", False):
            risk += 0.3
        
        anomaly = signals.get("anomaly_density", 0.0)
        risk += anomaly * 0.2
        
        attacks = signals.get("prior_attacks", 0)
        risk += min(0.2, attacks * 0.05)
        
        return min(1.0, risk)


class ReasoningConsistencyComputer(ComponentComputer):
    """
    "Did we contradict ourselves?"
    
    Signals:
    - logical_conflicts: int
    - failed_invariants: int
    - rule_violations: int
    - post_hoc_rationalization: bool
    """
    
    def compute(self, signals: Dict[str, Any]) -> float:
        score = 1.0
        
        conflicts = signals.get("logical_conflicts", 0)
        score -= min(0.4, conflicts * 0.15)
        
        invariants = signals.get("failed_invariants", 0)
        score -= min(0.3, invariants * 0.1)
        
        violations = signals.get("rule_violations", 0)
        score -= min(0.2, violations * 0.05)
        
        if signals.get("post_hoc_rationalization", False):
            score -= 0.25
        
        return max(0.0, score)


@dataclass
class ComponentRegistry:
    """Registry of component computers."""
    
    computers: Dict[str, ComponentComputer] = field(default_factory=dict)
    
    def __post_init__(self):
        self.computers = {
            "epistemic_uncertainty": EpistemicUncertaintyComputer(),
            "data_quality": DataQualityComputer(),
            "model_agreement": ModelAgreementComputer(),
            "temporal_relevance": TemporalRelevanceComputer(),
            "adversarial_risk": AdversarialRiskComputer(),
            "reasoning_consistency": ReasoningConsistencyComputer(),
        }
    
    def compute(self, component: str, signals: Dict[str, Any]) -> float:
        """Compute a specific component."""
        if component not in self.computers:
            return 1.0 if component != "adversarial_risk" else 0.0
        return self.computers[component].compute(signals)
    
    def compute_all(self, signals: Dict[str, Dict[str, Any]]) -> Dict[str, float]:
        """Compute all components from grouped signals."""
        return {
            name: self.compute(name, signals.get(name, {}))
            for name in self.computers
        }


def get_component_registry() -> ComponentRegistry:
    """Get the component registry."""
    return ComponentRegistry()
