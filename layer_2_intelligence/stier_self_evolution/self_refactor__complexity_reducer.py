# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Complexity Reducer
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class ComplexityMetric(str, Enum):
    """Complexity metrics."""
    CYCLOMATIC = "cyclomatic"
    COGNITIVE = "cognitive"
    HALSTEAD = "halstead"
    LOC = "lines_of_code"
    COUPLING = "coupling"


class ReductionStrategy(str, Enum):
    """Complexity reduction strategies."""
    DECOMPOSE = "decompose"       # Break into smaller parts
    EXTRACT = "extract"           # Extract common logic
    SIMPLIFY = "simplify"         # Simplify logic
    DELEGATE = "delegate"         # Delegate to specialized component
    CACHE = "cache"               # Cache complex computations


@dataclass
class ComplexityScore:
    """A complexity score."""
    score_id: str
    component: str
    metric: ComplexityMetric
    value: float
    threshold: float
    exceeds_threshold: bool
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ComplexityReduction:
    """A complexity reduction result."""
    reduction_id: str
    component: str
    strategy: ReductionStrategy
    metric: ComplexityMetric
    before_value: float
    after_value: float
    reduction_percent: float
    timestamp: datetime = field(default_factory=datetime.now)


class ComplexityReducer:
    """
    Reducer for system complexity.
    
    Targets:
    - Cyclomatic complexity
    - Cognitive complexity
    - Code coupling
    """
    
    def __init__(self):
        self._scores: List[ComplexityScore] = []
        self._reductions: List[ComplexityReduction] = []
        self._thresholds: Dict[ComplexityMetric, float] = {
            ComplexityMetric.CYCLOMATIC: 10.0,
            ComplexityMetric.COGNITIVE: 15.0,
            ComplexityMetric.HALSTEAD: 100.0,
            ComplexityMetric.LOC: 200.0,
            ComplexityMetric.COUPLING: 5.0,
        }
        self._component_scores: Dict[str, Dict[ComplexityMetric, float]] = {}
    
    def set_threshold(
        self,
        metric: ComplexityMetric,
        threshold: float,
    ) -> None:
        """Set complexity threshold."""
        self._thresholds[metric] = threshold
    
    def measure(
        self,
        component: str,
        values: Dict[ComplexityMetric, float],
    ) -> List[ComplexityScore]:
        """Measure complexity for a component."""
        scores = []
        
        if component not in self._component_scores:
            self._component_scores[component] = {}
        
        for metric, value in values.items():
            threshold = self._thresholds.get(metric, 10.0)
            exceeds = value > threshold
            
            score = ComplexityScore(
                score_id=str(uuid.uuid4()),
                component=component,
                metric=metric,
                value=value,
                threshold=threshold,
                exceeds_threshold=exceeds,
            )
            
            scores.append(score)
            self._scores.append(score)
            self._component_scores[component][metric] = value
        
        return scores
    
    def analyze(self, component: str) -> Dict[str, Any]:
        """Analyze complexity for a component."""
        if component not in self._component_scores:
            return {"component": component, "status": "not_measured"}
        
        scores = self._component_scores[component]
        violations = []
        recommendations = []
        
        for metric, value in scores.items():
            threshold = self._thresholds.get(metric, 10.0)
            if value > threshold:
                violations.append({
                    "metric": metric.value,
                    "value": value,
                    "threshold": threshold,
                    "excess": value - threshold,
                })
                recommendations.append(self._recommend_strategy(metric, value))
        
        return {
            "component": component,
            "scores": {m.value: v for m, v in scores.items()},
            "violations": violations,
            "recommendations": recommendations,
            "needs_reduction": len(violations) > 0,
        }
    
    def _recommend_strategy(
        self,
        metric: ComplexityMetric,
        value: float,
    ) -> Dict[str, Any]:
        """Recommend reduction strategy for a metric."""
        strategy_map = {
            ComplexityMetric.CYCLOMATIC: ReductionStrategy.DECOMPOSE,
            ComplexityMetric.COGNITIVE: ReductionStrategy.SIMPLIFY,
            ComplexityMetric.HALSTEAD: ReductionStrategy.EXTRACT,
            ComplexityMetric.LOC: ReductionStrategy.DECOMPOSE,
            ComplexityMetric.COUPLING: ReductionStrategy.DELEGATE,
        }
        
        strategy = strategy_map.get(metric, ReductionStrategy.SIMPLIFY)
        
        return {
            "metric": metric.value,
            "strategy": strategy.value,
            "expected_reduction": 0.3,  # 30% estimated reduction
        }
    
    def reduce(
        self,
        component: str,
        metric: ComplexityMetric,
        strategy: Optional[ReductionStrategy] = None,
    ) -> ComplexityReduction:
        """Reduce complexity for a component."""
        if component not in self._component_scores:
            self.measure(component, {metric: 20.0})  # Default high value
        
        if metric not in self._component_scores[component]:
            self._component_scores[component][metric] = 20.0
        
        before_value = self._component_scores[component][metric]
        
        # Select strategy if not provided
        if strategy is None:
            rec = self._recommend_strategy(metric, before_value)
            strategy = ReductionStrategy(rec["strategy"])
        
        # Apply reduction based on strategy
        reduction_factors = {
            ReductionStrategy.DECOMPOSE: 0.5,  # 50% reduction
            ReductionStrategy.EXTRACT: 0.6,    # 40% reduction
            ReductionStrategy.SIMPLIFY: 0.7,   # 30% reduction
            ReductionStrategy.DELEGATE: 0.65,  # 35% reduction
            ReductionStrategy.CACHE: 0.8,      # 20% reduction
        }
        
        factor = reduction_factors.get(strategy, 0.7)
        after_value = before_value * factor
        reduction_percent = (1 - factor) * 100
        
        # Update stored value
        self._component_scores[component][metric] = after_value
        
        reduction = ComplexityReduction(
            reduction_id=str(uuid.uuid4()),
            component=component,
            strategy=strategy,
            metric=metric,
            before_value=before_value,
            after_value=after_value,
            reduction_percent=reduction_percent,
        )
        
        self._reductions.append(reduction)
        return reduction
    
    def reduce_all_violations(self, component: str) -> List[ComplexityReduction]:
        """Reduce all complexity violations for a component."""
        analysis = self.analyze(component)
        reductions = []
        
        for violation in analysis.get("violations", []):
            metric = ComplexityMetric(violation["metric"])
            reduction = self.reduce(component, metric)
            reductions.append(reduction)
        
        return reductions
    
    def get_high_complexity_components(
        self,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """Get components with highest complexity."""
        component_totals = []
        
        for component, scores in self._component_scores.items():
            total = sum(scores.values())
            violations = sum(
                1 for m, v in scores.items()
                if v > self._thresholds.get(m, 10.0)
            )
            component_totals.append({
                "component": component,
                "total_complexity": total,
                "violations": violations,
            })
        
        component_totals.sort(key=lambda x: x["total_complexity"], reverse=True)
        return component_totals[:limit]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get complexity reducer statistics."""
        total_reduction = sum(r.reduction_percent for r in self._reductions)
        
        by_strategy = {}
        for r in self._reductions:
            by_strategy[r.strategy.value] = by_strategy.get(r.strategy.value, 0) + 1
        
        return {
            "components_measured": len(self._component_scores),
            "total_scores": len(self._scores),
            "total_reductions": len(self._reductions),
            "avg_reduction_percent": total_reduction / len(self._reductions) if self._reductions else 0.0,
            "by_strategy": by_strategy,
        }
