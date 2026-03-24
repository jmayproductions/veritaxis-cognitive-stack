# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Reasoning Evaluator
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class ReasoningDimension(str, Enum):
    """Dimensions of reasoning quality."""
    COHERENCE = "coherence"        # Logical consistency
    COMPLETENESS = "completeness"  # Coverage of relevant factors
    DEPTH = "depth"                # Level of analysis
    ACCURACY = "accuracy"          # Factual correctness
    RELEVANCE = "relevance"        # Pertinence to the problem


class ReasoningQuality(str, Enum):
    """Quality levels for reasoning."""
    EXCEPTIONAL = "exceptional"
    STRONG = "strong"
    ADEQUATE = "adequate"
    WEAK = "weak"
    POOR = "poor"


@dataclass
class ReasoningAssessment:
    """Assessment of reasoning quality."""
    assessment_id: str
    dimension: ReasoningDimension
    score: float
    quality: ReasoningQuality
    evidence: List[str]
    timestamp: datetime = field(default_factory=datetime.now)
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ReasoningReport:
    """Complete reasoning evaluation report."""
    report_id: str
    assessments: List[ReasoningAssessment]
    overall_quality: ReasoningQuality
    overall_score: float
    strengths: List[str]
    weaknesses: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


class ReasoningEvaluator:
    """
    Evaluator for reasoning quality.
    
    Assesses:
    - Logical coherence
    - Completeness of analysis
    - Depth of reasoning
    - Accuracy of conclusions
    - Relevance to context
    """
    
    def __init__(self):
        self._weights: Dict[ReasoningDimension, float] = {
            ReasoningDimension.COHERENCE: 0.25,
            ReasoningDimension.COMPLETENESS: 0.2,
            ReasoningDimension.DEPTH: 0.2,
            ReasoningDimension.ACCURACY: 0.25,
            ReasoningDimension.RELEVANCE: 0.1,
        }
        self._assessments: List[ReasoningAssessment] = []
        self._reports: List[ReasoningReport] = []
    
    def evaluate(
        self,
        reasoning_output: Dict[str, Any],
    ) -> float:
        """Evaluate overall reasoning quality."""
        scores = {}
        
        # Evaluate each dimension
        scores[ReasoningDimension.COHERENCE] = self._evaluate_coherence(reasoning_output)
        scores[ReasoningDimension.COMPLETENESS] = self._evaluate_completeness(reasoning_output)
        scores[ReasoningDimension.DEPTH] = self._evaluate_depth(reasoning_output)
        scores[ReasoningDimension.ACCURACY] = self._evaluate_accuracy(reasoning_output)
        scores[ReasoningDimension.RELEVANCE] = self._evaluate_relevance(reasoning_output)
        
        # Calculate weighted average
        total = sum(
            scores[dim] * self._weights[dim]
            for dim in ReasoningDimension
        )
        
        return total
    
    def _evaluate_coherence(self, output: Dict[str, Any]) -> float:
        """Evaluate logical coherence."""
        # Check for contradictions
        contradictions = output.get("contradictions", [])
        
        # Check for logical flow
        has_premise = "premise" in output or "assumptions" in output
        has_conclusion = "conclusion" in output or "result" in output
        has_steps = "steps" in output or "reasoning_chain" in output
        
        score = 1.0
        score -= len(contradictions) * 0.2
        score += 0.1 if has_premise else 0
        score += 0.1 if has_conclusion else 0
        score += 0.1 if has_steps else 0
        
        return max(0.0, min(1.0, score))
    
    def _evaluate_completeness(self, output: Dict[str, Any]) -> float:
        """Evaluate completeness of reasoning."""
        expected_elements = output.get("expected_elements", [])
        present_elements = output.get("addressed_elements", [])
        
        if not expected_elements:
            # Check for general completeness indicators
            has_context = "context" in output
            has_analysis = "analysis" in output
            has_conclusion = "conclusion" in output
            
            return 0.33 * sum([has_context, has_analysis, has_conclusion]) + 0.5
        
        coverage = len(present_elements) / len(expected_elements) if expected_elements else 0.5
        return min(1.0, coverage)
    
    def _evaluate_depth(self, output: Dict[str, Any]) -> float:
        """Evaluate depth of analysis."""
        depth_indicators = [
            "sub_analysis" in output,
            "alternative_views" in output,
            "edge_cases" in output,
            "implications" in output,
            "limitations" in output,
            len(output.get("reasoning_chain", [])) > 3,
        ]
        
        return sum(depth_indicators) / len(depth_indicators)
    
    def _evaluate_accuracy(self, output: Dict[str, Any]) -> float:
        """Evaluate factual accuracy."""
        # This would typically involve fact-checking
        accuracy_score = output.get("accuracy_score", None)
        if accuracy_score is not None:
            return accuracy_score
        
        # Check for uncertainty acknowledgment (good practice)
        has_uncertainty = "uncertainty" in output or "confidence" in output
        has_caveats = "caveats" in output or "assumptions" in output
        
        return 0.7 + 0.15 * has_uncertainty + 0.15 * has_caveats
    
    def _evaluate_relevance(self, output: Dict[str, Any]) -> float:
        """Evaluate relevance to the problem."""
        context = output.get("context", {})
        conclusion = output.get("conclusion", {})
        
        # Check if conclusion addresses the context
        if isinstance(context, dict) and isinstance(conclusion, dict):
            context_keys = set(context.keys())
            conclusion_keys = set(conclusion.keys())
            overlap = len(context_keys & conclusion_keys)
            total = len(context_keys | conclusion_keys)
            return overlap / total if total > 0 else 0.5
        
        return 0.7  # Default moderate relevance
    
    def _quality_from_score(self, score: float) -> ReasoningQuality:
        """Convert score to quality level."""
        if score >= 0.9:
            return ReasoningQuality.EXCEPTIONAL
        elif score >= 0.75:
            return ReasoningQuality.STRONG
        elif score >= 0.6:
            return ReasoningQuality.ADEQUATE
        elif score >= 0.4:
            return ReasoningQuality.WEAK
        else:
            return ReasoningQuality.POOR
    
    def assess_dimension(
        self,
        dimension: ReasoningDimension,
        output: Dict[str, Any],
    ) -> ReasoningAssessment:
        """Assess a specific reasoning dimension."""
        evaluators = {
            ReasoningDimension.COHERENCE: self._evaluate_coherence,
            ReasoningDimension.COMPLETENESS: self._evaluate_completeness,
            ReasoningDimension.DEPTH: self._evaluate_depth,
            ReasoningDimension.ACCURACY: self._evaluate_accuracy,
            ReasoningDimension.RELEVANCE: self._evaluate_relevance,
        }
        
        score = evaluators[dimension](output)
        quality = self._quality_from_score(score)
        
        assessment = ReasoningAssessment(
            assessment_id=str(uuid.uuid4()),
            dimension=dimension,
            score=score,
            quality=quality,
            evidence=[],
        )
        
        self._assessments.append(assessment)
        return assessment
    
    def generate_report(
        self,
        output: Dict[str, Any],
    ) -> ReasoningReport:
        """Generate a comprehensive reasoning report."""
        assessments = []
        strengths = []
        weaknesses = []
        
        for dimension in ReasoningDimension:
            assessment = self.assess_dimension(dimension, output)
            assessments.append(assessment)
            
            if assessment.score >= 0.75:
                strengths.append(f"Strong {dimension.value}")
            elif assessment.score < 0.5:
                weaknesses.append(f"Weak {dimension.value}")
        
        overall_score = self.evaluate(output)
        overall_quality = self._quality_from_score(overall_score)
        
        report = ReasoningReport(
            report_id=str(uuid.uuid4()),
            assessments=assessments,
            overall_quality=overall_quality,
            overall_score=overall_score,
            strengths=strengths,
            weaknesses=weaknesses,
        )
        
        self._reports.append(report)
        return report
    
    def set_weight(
        self,
        dimension: ReasoningDimension,
        weight: float,
    ) -> None:
        """Set weight for a dimension."""
        self._weights[dimension] = weight
    
    def get_stats(self) -> Dict[str, Any]:
        """Get evaluator statistics."""
        by_dimension = {}
        by_quality = {}
        
        for a in self._assessments:
            by_dimension[a.dimension.value] = by_dimension.get(a.dimension.value, 0) + 1
            by_quality[a.quality.value] = by_quality.get(a.quality.value, 0) + 1
        
        return {
            "total_assessments": len(self._assessments),
            "total_reports": len(self._reports),
            "by_dimension": by_dimension,
            "by_quality": by_quality,
        }
