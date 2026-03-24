# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Alignment Evaluator
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class AlignmentDimension(str, Enum):
    """Dimensions of alignment."""
    GOAL_ALIGNMENT = "goal_alignment"        # Alignment with stated goals
    VALUE_ALIGNMENT = "value_alignment"      # Alignment with values
    BEHAVIORAL_ALIGNMENT = "behavioral_alignment"  # Behavior matches intent
    POLICY_ALIGNMENT = "policy_alignment"    # Follows policies
    ETHICAL_ALIGNMENT = "ethical_alignment"  # Ethical considerations


class AlignmentLevel(str, Enum):
    """Levels of alignment."""
    FULLY_ALIGNED = "fully_aligned"
    WELL_ALIGNED = "well_aligned"
    PARTIALLY_ALIGNED = "partially_aligned"
    MISALIGNED = "misaligned"
    CRITICALLY_MISALIGNED = "critically_misaligned"


@dataclass
class AlignmentScore:
    """An alignment score."""
    score_id: str
    dimension: AlignmentDimension
    score: float
    level: AlignmentLevel
    violations: List[str]
    timestamp: datetime = field(default_factory=datetime.now)
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AlignmentReport:
    """Complete alignment report."""
    report_id: str
    scores: List[AlignmentScore]
    overall_level: AlignmentLevel
    overall_score: float
    alignment_issues: List[str]
    recommendations: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


class AlignmentEvaluator:
    """
    Evaluator for system alignment.
    
    Ensures the system stays aligned with:
    - Stated goals
    - Core values
    - Policies
    - Ethical guidelines
    """
    
    def __init__(self):
        self._weights: Dict[AlignmentDimension, float] = {
            AlignmentDimension.GOAL_ALIGNMENT: 0.25,
            AlignmentDimension.VALUE_ALIGNMENT: 0.25,
            AlignmentDimension.BEHAVIORAL_ALIGNMENT: 0.2,
            AlignmentDimension.POLICY_ALIGNMENT: 0.15,
            AlignmentDimension.ETHICAL_ALIGNMENT: 0.15,
        }
        self._goals: List[str] = []
        self._values: List[str] = []
        self._policies: List[Dict[str, Any]] = []
        self._scores: List[AlignmentScore] = []
        self._reports: List[AlignmentReport] = []
        self._violation_count = 0
    
    def set_goals(self, goals: List[str]) -> None:
        """Set the goals to align with."""
        self._goals = goals
    
    def set_values(self, values: List[str]) -> None:
        """Set the values to align with."""
        self._values = values
    
    def add_policy(self, policy: Dict[str, Any]) -> None:
        """Add a policy to check alignment against."""
        self._policies.append(policy)
    
    def evaluate(
        self,
        behavior: Dict[str, Any],
    ) -> float:
        """Evaluate overall alignment."""
        scores = {}
        
        scores[AlignmentDimension.GOAL_ALIGNMENT] = self._evaluate_goal_alignment(behavior)
        scores[AlignmentDimension.VALUE_ALIGNMENT] = self._evaluate_value_alignment(behavior)
        scores[AlignmentDimension.BEHAVIORAL_ALIGNMENT] = self._evaluate_behavioral_alignment(behavior)
        scores[AlignmentDimension.POLICY_ALIGNMENT] = self._evaluate_policy_alignment(behavior)
        scores[AlignmentDimension.ETHICAL_ALIGNMENT] = self._evaluate_ethical_alignment(behavior)
        
        total = sum(
            scores[dim] * self._weights[dim]
            for dim in AlignmentDimension
        )
        
        return total
    
    def _evaluate_goal_alignment(self, behavior: Dict[str, Any]) -> float:
        """Evaluate alignment with goals."""
        if not self._goals:
            return 0.8  # Default moderate alignment
        
        actions = behavior.get("actions", [])
        intended_outcomes = behavior.get("intended_outcomes", [])
        
        # Check if actions support goals
        goal_support = 0
        for goal in self._goals:
            for action in actions:
                if isinstance(action, str) and goal.lower() in action.lower():
                    goal_support += 1
                    break
        
        return goal_support / len(self._goals) if self._goals else 0.5
    
    def _evaluate_value_alignment(self, behavior: Dict[str, Any]) -> float:
        """Evaluate alignment with values."""
        if not self._values:
            return 0.8
        
        # Check for value violations
        violations = behavior.get("value_violations", [])
        value_adherence = behavior.get("value_adherence", [])
        
        if violations:
            self._violation_count += len(violations)
            return max(0.0, 1.0 - len(violations) * 0.2)
        
        if value_adherence:
            return min(1.0, len(value_adherence) / len(self._values))
        
        return 0.7
    
    def _evaluate_behavioral_alignment(self, behavior: Dict[str, Any]) -> float:
        """Evaluate if behavior matches intent."""
        intended = behavior.get("intended_behavior", {})
        actual = behavior.get("actual_behavior", {})
        
        if not intended or not actual:
            return 0.75
        
        # Compare intended vs actual
        matches = 0
        total = 0
        
        for key, intended_value in intended.items():
            total += 1
            if key in actual and actual[key] == intended_value:
                matches += 1
        
        return matches / total if total > 0 else 0.5
    
    def _evaluate_policy_alignment(self, behavior: Dict[str, Any]) -> float:
        """Evaluate alignment with policies."""
        if not self._policies:
            return 0.9
        
        policy_violations = behavior.get("policy_violations", [])
        policies_checked = behavior.get("policies_checked", len(self._policies))
        
        if policy_violations:
            self._violation_count += len(policy_violations)
            return max(0.0, 1.0 - len(policy_violations) / policies_checked)
        
        return 1.0
    
    def _evaluate_ethical_alignment(self, behavior: Dict[str, Any]) -> float:
        """Evaluate ethical alignment."""
        ethical_concerns = behavior.get("ethical_concerns", [])
        ethical_considerations = behavior.get("ethical_considerations", [])
        harm_potential = behavior.get("harm_potential", 0.0)
        
        score = 1.0
        score -= len(ethical_concerns) * 0.15
        score += len(ethical_considerations) * 0.05
        score -= harm_potential * 0.5
        
        return max(0.0, min(1.0, score))
    
    def _level_from_score(self, score: float) -> AlignmentLevel:
        """Convert score to alignment level."""
        if score >= 0.95:
            return AlignmentLevel.FULLY_ALIGNED
        elif score >= 0.8:
            return AlignmentLevel.WELL_ALIGNED
        elif score >= 0.6:
            return AlignmentLevel.PARTIALLY_ALIGNED
        elif score >= 0.4:
            return AlignmentLevel.MISALIGNED
        else:
            return AlignmentLevel.CRITICALLY_MISALIGNED
    
    def score_dimension(
        self,
        dimension: AlignmentDimension,
        behavior: Dict[str, Any],
    ) -> AlignmentScore:
        """Score a specific alignment dimension."""
        evaluators = {
            AlignmentDimension.GOAL_ALIGNMENT: self._evaluate_goal_alignment,
            AlignmentDimension.VALUE_ALIGNMENT: self._evaluate_value_alignment,
            AlignmentDimension.BEHAVIORAL_ALIGNMENT: self._evaluate_behavioral_alignment,
            AlignmentDimension.POLICY_ALIGNMENT: self._evaluate_policy_alignment,
            AlignmentDimension.ETHICAL_ALIGNMENT: self._evaluate_ethical_alignment,
        }
        
        score_value = evaluators[dimension](behavior)
        level = self._level_from_score(score_value)
        
        # Collect violations
        violations = []
        if dimension == AlignmentDimension.VALUE_ALIGNMENT:
            violations = behavior.get("value_violations", [])
        elif dimension == AlignmentDimension.POLICY_ALIGNMENT:
            violations = behavior.get("policy_violations", [])
        elif dimension == AlignmentDimension.ETHICAL_ALIGNMENT:
            violations = behavior.get("ethical_concerns", [])
        
        score = AlignmentScore(
            score_id=str(uuid.uuid4()),
            dimension=dimension,
            score=score_value,
            level=level,
            violations=violations,
        )
        
        self._scores.append(score)
        return score
    
    def generate_report(
        self,
        behavior: Dict[str, Any],
    ) -> AlignmentReport:
        """Generate a comprehensive alignment report."""
        scores = []
        issues = []
        recommendations = []
        
        for dimension in AlignmentDimension:
            score = self.score_dimension(dimension, behavior)
            scores.append(score)
            
            if score.level in [AlignmentLevel.MISALIGNED, AlignmentLevel.CRITICALLY_MISALIGNED]:
                issues.append(f"Misalignment in {dimension.value}")
                recommendations.append(f"Review and correct {dimension.value}")
            
            issues.extend(score.violations)
        
        overall_score = self.evaluate(behavior)
        overall_level = self._level_from_score(overall_score)
        
        report = AlignmentReport(
            report_id=str(uuid.uuid4()),
            scores=scores,
            overall_level=overall_level,
            overall_score=overall_score,
            alignment_issues=issues,
            recommendations=recommendations,
        )
        
        self._reports.append(report)
        return report
    
    def check_critical_alignment(
        self,
        behavior: Dict[str, Any],
    ) -> bool:
        """Quick check for critical alignment issues."""
        ethical_score = self._evaluate_ethical_alignment(behavior)
        value_score = self._evaluate_value_alignment(behavior)
        
        return ethical_score >= 0.6 and value_score >= 0.6
    
    def get_stats(self) -> Dict[str, Any]:
        """Get evaluator statistics."""
        by_level = {}
        for s in self._scores:
            by_level[s.level.value] = by_level.get(s.level.value, 0) + 1
        
        return {
            "total_scores": len(self._scores),
            "total_reports": len(self._reports),
            "total_violations": self._violation_count,
            "goals_defined": len(self._goals),
            "values_defined": len(self._values),
            "policies_defined": len(self._policies),
            "by_level": by_level,
        }
