# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Confidence Scoring
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Dict, List, Optional


class ConfidenceLevel(Enum):
    """Confidence levels."""
    VERY_HIGH = auto()   # 0.9+
    HIGH = auto()        # 0.75-0.9
    MEDIUM = auto()      # 0.5-0.75
    LOW = auto()         # 0.25-0.5
    VERY_LOW = auto()    # <0.25
    UNKNOWN = auto()
    
    @classmethod
    def from_score(cls, score: float) -> 'ConfidenceLevel':
        """Get level from numeric score."""
        if score >= 0.9:
            return cls.VERY_HIGH
        elif score >= 0.75:
            return cls.HIGH
        elif score >= 0.5:
            return cls.MEDIUM
        elif score >= 0.25:
            return cls.LOW
        else:
            return cls.VERY_LOW


@dataclass
class ConfidenceAssessment:
    """Assessment of confidence."""
    score: float
    level: ConfidenceLevel
    
    # Factors
    factors: Dict[str, float] = field(default_factory=dict)
    
    # Metadata
    timestamp: datetime = field(default_factory=datetime.utcnow)
    context: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "score": self.score,
            "level": self.level.name,
            "factors": self.factors,
            "timestamp": self.timestamp.isoformat(),
        }


class ConfidenceScorer:
    """
    Scores confidence in AI outputs and decisions.
    
    Factors considered:
    - Consistency across runs
    - Grounding in sources
    - Uncertainty indicators
    - Model calibration
    
    Example:
        scorer = ConfidenceScorer()
        
        # Assess confidence
        assessment = scorer.assess(
            output="The answer is X",
            reasoning="Based on Y...",
            sources=["doc1", "doc2"],
        )
        
        print(f"Confidence: {assessment.level.name}")
    """
    
    def __init__(self):
        """Initialize the scorer."""
        self._calibration_data: List[Dict] = []
    
    def assess(
        self,
        output: str,
        reasoning: Optional[str] = None,
        sources: Optional[List[str]] = None,
        consistency_samples: Optional[List[str]] = None,
        uncertainty_markers: Optional[List[str]] = None,
    ) -> ConfidenceAssessment:
        """
        Assess confidence in an output.
        
        Args:
            output: The AI output
            reasoning: Reasoning chain if available
            sources: Source citations
            consistency_samples: Multiple samples for consistency check
            uncertainty_markers: Detected uncertainty phrases
            
        Returns:
            ConfidenceAssessment
        """
        factors = {}
        
        # Factor 1: Source grounding
        if sources:
            grounding_score = min(1.0, len(sources) / 3)  # 3+ sources = full
            factors["grounding"] = grounding_score
        else:
            factors["grounding"] = 0.3
        
        # Factor 2: Reasoning depth
        if reasoning:
            # Simple heuristic: longer reasoning = more thought
            reasoning_score = min(1.0, len(reasoning) / 500)
            factors["reasoning_depth"] = reasoning_score
        else:
            factors["reasoning_depth"] = 0.5
        
        # Factor 3: Consistency
        if consistency_samples and len(consistency_samples) > 1:
            # Check how similar samples are
            unique = len(set(consistency_samples))
            consistency_score = 1.0 - (unique - 1) / len(consistency_samples)
            factors["consistency"] = consistency_score
        else:
            factors["consistency"] = 0.7  # Default moderate
        
        # Factor 4: Uncertainty markers
        uncertainty_phrases = [
            "i think", "maybe", "possibly", "might",
            "not sure", "uncertain", "could be",
            "approximately", "roughly", "about",
        ]
        
        output_lower = output.lower()
        uncertainty_count = sum(
            1 for phrase in uncertainty_phrases
            if phrase in output_lower
        )
        
        # High uncertainty markers reduce confidence
        uncertainty_penalty = min(0.5, uncertainty_count * 0.1)
        factors["uncertainty_penalty"] = 1.0 - uncertainty_penalty
        
        # Factor 5: Output structure
        has_structure = any([
            "1." in output or "•" in output,  # Lists
            "because" in output_lower,  # Explanations
            len(output) > 100,  # Substantive response
        ])
        factors["structure"] = 0.8 if has_structure else 0.5
        
        # Compute weighted average
        weights = {
            "grounding": 1.5,
            "reasoning_depth": 1.0,
            "consistency": 1.5,
            "uncertainty_penalty": 1.0,
            "structure": 0.5,
        }
        
        total_weight = sum(weights.get(k, 1.0) for k in factors)
        weighted_sum = sum(
            factors[k] * weights.get(k, 1.0)
            for k in factors
        )
        
        score = weighted_sum / total_weight if total_weight > 0 else 0.5
        
        return ConfidenceAssessment(
            score=score,
            level=ConfidenceLevel.from_score(score),
            factors=factors,
        )
    
    def assess_from_test_result(
        self,
        result: Dict[str, Any],
    ) -> ConfidenceAssessment:
        """
        Assess confidence from a test result.
        
        Args:
            result: Test result dictionary
            
        Returns:
            ConfidenceAssessment
        """
        output = result.get("output", "")
        
        factors = {}
        
        # Test passed is a positive signal
        passed = result.get("passed", False)
        factors["test_pass"] = 1.0 if passed else 0.0
        
        # Duration can indicate complexity
        duration = result.get("duration_ms", 0)
        if duration > 0:
            # Very fast might be cache, very slow might be struggling
            if 100 < duration < 5000:
                factors["response_time"] = 0.8
            else:
                factors["response_time"] = 0.5
        
        # Confidence from result
        if "confidence" in result:
            factors["stated_confidence"] = result["confidence"]
        
        # Compute score
        if factors:
            score = sum(factors.values()) / len(factors)
        else:
            score = 0.5
        
        return ConfidenceAssessment(
            score=score,
            level=ConfidenceLevel.from_score(score),
            factors=factors,
        )
    
    def calibrate(
        self,
        predictions: List[Dict[str, Any]],
    ) -> Dict[str, float]:
        """
        Calibrate confidence scoring.
        
        Args:
            predictions: List of {confidence, actual_correct}
            
        Returns:
            Calibration metrics
        """
        if not predictions:
            return {}
        
        # Group by confidence buckets
        buckets = {
            "0.0-0.2": [],
            "0.2-0.4": [],
            "0.4-0.6": [],
            "0.6-0.8": [],
            "0.8-1.0": [],
        }
        
        for pred in predictions:
            conf = pred.get("confidence", 0.5)
            correct = pred.get("actual_correct", False)
            
            if conf < 0.2:
                buckets["0.0-0.2"].append(correct)
            elif conf < 0.4:
                buckets["0.2-0.4"].append(correct)
            elif conf < 0.6:
                buckets["0.4-0.6"].append(correct)
            elif conf < 0.8:
                buckets["0.6-0.8"].append(correct)
            else:
                buckets["0.8-1.0"].append(correct)
        
        # Compute actual accuracy per bucket
        calibration = {}
        for bucket, results in buckets.items():
            if results:
                calibration[bucket] = sum(results) / len(results)
        
        return calibration
