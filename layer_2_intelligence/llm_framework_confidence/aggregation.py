"""
Confidence Aggregation - How Overall Is Computed
=================================================

Weights are mode-dependent. Confidence is doctrine-driven.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from .envelope import ConfidenceEnvelope


@dataclass
class AggregationWeights:
    """Weights for confidence aggregation."""
    epistemic: float = 0.25
    data_quality: float = 0.20
    model_agreement: float = 0.20
    temporal: float = 0.15
    reasoning: float = 0.10
    adversarial: float = 0.10  # Applied as (1 - risk) * weight

    def __post_init__(self):
        """CONF-003: Validate weight normalization."""
        total = (
            self.epistemic + self.data_quality + self.model_agreement +
            self.temporal + self.reasoning + self.adversarial
        )
        
        # Allow 1% tolerance for floating-point rounding
        tolerance = 0.01
        if abs(total - 1.0) > tolerance:
            from pathlib import Path
            import sys
            _framework_root = Path(__file__).parent.parent
            _core_path = _framework_root / "core"
            if str(_core_path) not in sys.path:
                sys.path.insert(0, str(_core_path))
            from exceptions import NormalizationError
            
            raise NormalizationError(
                message=f"AggregationWeights must sum to 1.0 (±1% tolerance), got {total:.4f}",
                error_code="WEIGHT_NORMALIZATION_FAILED",
                module="confidence",
                context={"total": total, "tolerance": tolerance}
            )


# Mode-specific weight profiles
MODE_WEIGHTS: Dict[str, AggregationWeights] = {
    "conservative": AggregationWeights(
        epistemic=0.20,
        data_quality=0.20,
        model_agreement=0.15,
        temporal=0.10,
        reasoning=0.10,
        adversarial=0.25
    ),
    "investigative": AggregationWeights(
        epistemic=0.35,
        data_quality=0.20,
        model_agreement=0.15,
        temporal=0.15,
        reasoning=0.10,
        adversarial=0.05
    ),
    "legal": AggregationWeights(
        epistemic=0.15,
        data_quality=0.20,
        model_agreement=0.15,
        temporal=0.10,
        reasoning=0.30,
        adversarial=0.10
    ),
    "adversarial": AggregationWeights(
        epistemic=0.15,
        data_quality=0.15,
        model_agreement=0.20,
        temporal=0.10,
        reasoning=0.10,
        adversarial=0.30
    ),
    "creative": AggregationWeights(
        epistemic=0.30,
        data_quality=0.15,
        model_agreement=0.10,
        temporal=0.20,
        reasoning=0.15,
        adversarial=0.10
    ),
}


class ConfidenceAggregator:
    """Aggregates confidence components into overall score."""
    
    def __init__(self, mode: str = "conservative"):
        self.mode = mode
        self.weights = MODE_WEIGHTS.get(mode, AggregationWeights())
    
    def set_mode(self, mode: str) -> None:
        """Set aggregation mode."""
        self.mode = mode
        self.weights = MODE_WEIGHTS.get(mode, AggregationWeights())
    
    def compute(self, envelope: ConfidenceEnvelope) -> float:
        """Compute overall confidence from envelope."""
        w = self.weights
        
        overall = (
            envelope.epistemic_uncertainty * w.epistemic +
            envelope.data_quality * w.data_quality +
            envelope.model_agreement * w.model_agreement +
            envelope.temporal_relevance * w.temporal +
            envelope.reasoning_consistency * w.reasoning +
            (1.0 - envelope.adversarial_risk) * w.adversarial
        )
        
        return max(0.0, min(1.0, overall))
    
    def apply(self, envelope: ConfidenceEnvelope) -> ConfidenceEnvelope:
        """Compute and set overall on envelope."""
        overall = self.compute(envelope)
        envelope.set_computed_overall(overall)
        return envelope
    
    def merge(self, envelopes: List[ConfidenceEnvelope]) -> ConfidenceEnvelope:
        """Merge multiple envelopes into one."""
        if not envelopes:
            return ConfidenceEnvelope()
        
        result = envelopes[0]
        for env in envelopes[1:]:
            result = result.merge_with(env)
        
        return self.apply(result)
    
    def weighted_merge(
        self,
        envelopes: List[ConfidenceEnvelope],
        weights: List[float]
    ) -> ConfidenceEnvelope:
        """Merge with custom weights per envelope."""
        if not envelopes:
            return ConfidenceEnvelope()
        
        if len(weights) != len(envelopes):
            weights = [1.0 / len(envelopes)] * len(envelopes)
        
        total_weight = sum(weights)
        weights = [w / total_weight for w in weights]
        
        result = ConfidenceEnvelope(
            epistemic_uncertainty=sum(e.epistemic_uncertainty * w for e, w in zip(envelopes, weights)),
            data_quality=sum(e.data_quality * w for e, w in zip(envelopes, weights)),
            model_agreement=sum(e.model_agreement * w for e, w in zip(envelopes, weights)),
            temporal_relevance=sum(e.temporal_relevance * w for e, w in zip(envelopes, weights)),
            adversarial_risk=sum(e.adversarial_risk * w for e, w in zip(envelopes, weights)),
            reasoning_consistency=sum(e.reasoning_consistency * w for e, w in zip(envelopes, weights)),
            human_override=any(e.human_override for e in envelopes),
            abstention_recommended=any(e.abstention_recommended for e in envelopes),
        )
        
        return self.apply(result)


def create_aggregator(mode: str = "conservative") -> ConfidenceAggregator:
    """Factory function."""
    return ConfidenceAggregator(mode=mode)


def aggregate_envelopes(
    envelopes: List[ConfidenceEnvelope],
    mode: str = "conservative"
) -> ConfidenceEnvelope:
    """Convenience function to merge envelopes."""
    return create_aggregator(mode).merge(envelopes)
