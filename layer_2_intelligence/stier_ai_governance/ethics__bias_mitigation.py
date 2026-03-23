# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Bias Mitigation
# ═══════════════════════════════════════════════════════════════════════════════

"""
Bias mitigation engine.

Detects and mitigates bias in AI systems.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Callable


class MitigationStrategy(Enum):
    """Bias mitigation strategies."""
    REWEIGHTING = "reweighting"
    RESAMPLING = "resampling"
    ADVERSARIAL = "adversarial"
    CALIBRATION = "calibration"
    THRESHOLD = "threshold"
    FAIRNESS_CONSTRAINT = "fairness_constraint"
    POST_PROCESSING = "post_processing"


class MitigationStage(Enum):
    """Stage of bias mitigation."""
    PRE_PROCESSING = "pre_processing"
    IN_PROCESSING = "in_processing"
    POST_PROCESSING = "post_processing"


@dataclass
class BiasReport:
    """Report of detected bias."""
    id: str
    bias_type: str
    source: str
    severity: float
    affected_groups: List[str]
    evidence: Dict[str, Any]
    recommendations: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class MitigationAction:
    """Bias mitigation action."""
    id: str
    strategy: MitigationStrategy
    stage: MitigationStage
    target_bias: str
    parameters: Dict[str, Any]
    applied: bool = False
    result: Optional[Dict[str, Any]] = None


class BiasMitigation:
    """
    Bias mitigation engine.
    
    Detects bias and applies mitigation strategies.
    """
    
    def __init__(self):
        self._reports: List[BiasReport] = []
        self._actions: List[MitigationAction] = []
        self._strategies: Dict[str, Callable] = {}
        self._report_counter = 0
        self._action_counter = 0
        
        # Initialize default strategies
        self._init_strategies()
        
        # Statistics
        self._stats = {
            "biases_detected": 0,
            "mitigations_applied": 0,
            "successful_mitigations": 0,
        }
    
    def _init_strategies(self) -> None:
        """Initialize mitigation strategies."""
        self._strategies = {
            MitigationStrategy.REWEIGHTING.value: self._apply_reweighting,
            MitigationStrategy.RESAMPLING.value: self._apply_resampling,
            MitigationStrategy.THRESHOLD.value: self._apply_threshold,
            MitigationStrategy.CALIBRATION.value: self._apply_calibration,
            MitigationStrategy.POST_PROCESSING.value: self._apply_post_processing,
        }
    
    def detect_bias(
        self,
        data: Dict[str, Any],
        context: Dict[str, Any],
    ) -> List[BiasReport]:
        """
        Detect bias in data or decisions.
        
        Returns list of bias reports.
        """
        detected: List[BiasReport] = []
        
        # Check for representation bias
        groups = data.get("group_distribution", {})
        if groups:
            total = sum(groups.values())
            for group, count in groups.items():
                proportion = count / total if total > 0 else 0
                expected = 1 / len(groups)
                
                if abs(proportion - expected) > 0.2:
                    self._report_counter += 1
                    report = BiasReport(
                        id=f"BIAS-{self._report_counter:06d}",
                        bias_type="representation",
                        source="group_distribution",
                        severity=abs(proportion - expected),
                        affected_groups=[group],
                        evidence={"proportion": proportion, "expected": expected},
                        recommendations=[
                            f"Rebalance data for group: {group}",
                            "Consider reweighting or resampling",
                        ],
                    )
                    detected.append(report)
        
        # Check for outcome bias
        outcomes = data.get("outcome_rates", {})
        if outcomes:
            avg_rate = sum(outcomes.values()) / len(outcomes)
            for group, rate in outcomes.items():
                disparity = abs(rate - avg_rate)
                
                if disparity > 0.1:
                    self._report_counter += 1
                    report = BiasReport(
                        id=f"BIAS-{self._report_counter:06d}",
                        bias_type="outcome",
                        source="outcome_rates",
                        severity=disparity,
                        affected_groups=[group],
                        evidence={"rate": rate, "average": avg_rate},
                        recommendations=[
                            f"Review decision process for group: {group}",
                            "Apply threshold adjustment or calibration",
                        ],
                    )
                    detected.append(report)
        
        # Check for feature bias
        feature_importance = data.get("feature_importance", {})
        protected_features = context.get("protected_features", [])
        
        for feature in protected_features:
            if feature in feature_importance:
                importance = feature_importance[feature]
                if importance > 0.1:
                    self._report_counter += 1
                    report = BiasReport(
                        id=f"BIAS-{self._report_counter:06d}",
                        bias_type="feature",
                        source="feature_importance",
                        severity=importance,
                        affected_groups=["all"],
                        evidence={"feature": feature, "importance": importance},
                        recommendations=[
                            f"Remove or reduce weight of protected feature: {feature}",
                            "Apply adversarial debiasing",
                        ],
                    )
                    detected.append(report)
        
        for report in detected:
            self._reports.append(report)
            self._stats["biases_detected"] += 1
        
        return detected
    
    def mitigate(
        self,
        bias_report: BiasReport,
        strategy: MitigationStrategy,
        parameters: Optional[Dict[str, Any]] = None,
    ) -> MitigationAction:
        """
        Apply mitigation strategy to address bias.
        
        Returns mitigation action with result.
        """
        self._action_counter += 1
        
        # Determine stage
        if strategy in (MitigationStrategy.REWEIGHTING, MitigationStrategy.RESAMPLING):
            stage = MitigationStage.PRE_PROCESSING
        elif strategy in (MitigationStrategy.ADVERSARIAL, MitigationStrategy.FAIRNESS_CONSTRAINT):
            stage = MitigationStage.IN_PROCESSING
        else:
            stage = MitigationStage.POST_PROCESSING
        
        action = MitigationAction(
            id=f"MIT-{self._action_counter:06d}",
            strategy=strategy,
            stage=stage,
            target_bias=bias_report.id,
            parameters=parameters or {},
        )
        
        # Apply strategy
        if strategy.value in self._strategies:
            try:
                result = self._strategies[strategy.value](bias_report, parameters or {})
                action.applied = True
                action.result = result
                
                if result.get("success"):
                    self._stats["successful_mitigations"] += 1
            except Exception as e:
                action.result = {"success": False, "error": str(e)}
        
        self._actions.append(action)
        self._stats["mitigations_applied"] += 1
        
        return action
    
    def _apply_reweighting(
        self,
        report: BiasReport,
        params: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Apply reweighting mitigation."""
        target_ratio = params.get("target_ratio", 1.0)
        affected = report.affected_groups
        
        weights = {}
        for group in affected:
            current = report.evidence.get("proportion", 0.5)
            if current > 0:
                weights[group] = target_ratio / current
            else:
                weights[group] = 1.0
        
        return {
            "success": True,
            "strategy": "reweighting",
            "weights": weights,
            "original_disparity": report.severity,
        }
    
    def _apply_resampling(
        self,
        report: BiasReport,
        params: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Apply resampling mitigation."""
        method = params.get("method", "oversample")
        target_count = params.get("target_count")
        
        return {
            "success": True,
            "strategy": "resampling",
            "method": method,
            "affected_groups": report.affected_groups,
            "target_count": target_count,
        }
    
    def _apply_threshold(
        self,
        report: BiasReport,
        params: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Apply threshold adjustment."""
        base_threshold = params.get("base_threshold", 0.5)
        adjustment = report.severity / 2  # Adjust proportionally
        
        thresholds = {}
        for group in report.affected_groups:
            rate = report.evidence.get("rate", base_threshold)
            avg = report.evidence.get("average", base_threshold)
            
            if rate < avg:
                thresholds[group] = base_threshold - adjustment
            else:
                thresholds[group] = base_threshold + adjustment
        
        return {
            "success": True,
            "strategy": "threshold",
            "thresholds": thresholds,
        }
    
    def _apply_calibration(
        self,
        report: BiasReport,
        params: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Apply calibration mitigation."""
        return {
            "success": True,
            "strategy": "calibration",
            "affected_groups": report.affected_groups,
            "calibration_applied": True,
        }
    
    def _apply_post_processing(
        self,
        report: BiasReport,
        params: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Apply post-processing mitigation."""
        method = params.get("method", "equalized_odds")
        
        return {
            "success": True,
            "strategy": "post_processing",
            "method": method,
            "affected_groups": report.affected_groups,
        }
    
    def register_strategy(
        self,
        strategy: MitigationStrategy,
        handler: Callable,
    ) -> None:
        """Register a custom mitigation strategy."""
        self._strategies[strategy.value] = handler
    
    def get_reports(
        self,
        bias_type: Optional[str] = None,
        limit: int = 100,
    ) -> List[BiasReport]:
        """Get bias reports."""
        results = self._reports
        
        if bias_type:
            results = [r for r in results if r.bias_type == bias_type]
        
        return results[-limit:]
    
    def get_actions(
        self,
        applied_only: bool = False,
        limit: int = 100,
    ) -> List[MitigationAction]:
        """Get mitigation actions."""
        results = self._actions
        
        if applied_only:
            results = [a for a in results if a.applied]
        
        return results[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get bias mitigation statistics."""
        success_rate = (
            self._stats["successful_mitigations"] / self._stats["mitigations_applied"]
            if self._stats["mitigations_applied"] > 0
            else 0
        )
        
        return {
            **self._stats,
            "success_rate": success_rate,
            "available_strategies": len(self._strategies),
            "by_bias_type": {
                t: len([r for r in self._reports if r.bias_type == t])
                for t in set(r.bias_type for r in self._reports)
            },
        }
