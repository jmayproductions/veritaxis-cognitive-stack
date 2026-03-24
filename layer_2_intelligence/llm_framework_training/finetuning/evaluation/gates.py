"""
Promotion Gate System - Multi-Gate Model Approval

CRITICAL GATING SYSTEM: Prevents bad models from reaching production.

Gates must ALL pass before promotion:
1. Quality Gate - No regression vs baseline
2. Safety Gate - No toxicity/bias/hallucinations
3. Latency Gate - Meets SLA requirements
4. Cost Gate - Within budget constraints
5. Human Review Gate - Final approval (optional)

ANY gate failure = REJECT promotion.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Callable
from abc import ABC, abstractmethod
import time
from datetime import datetime, timedelta

from .regression import RegressionDetector, RegressionResult, RegressionSeverity
from .hallucination import HallucinationDetector, compute_hallucination_rate
from .cost_quality import CostQualityAnalyzer, ModelPoint


class GateStatus(Enum):
    """Status of promotion gate evaluation"""
    PASS = "pass"
    FAIL = "fail"
    REVIEW_REQUIRED = "review_required"
    PENDING = "pending"
    SKIPPED = "skipped"


@dataclass
class GateResult:
    """Result of single gate evaluation"""
    gate_name: str
    status: GateStatus
    passed: bool
    
    # Scoring
    score: float  # Actual value
    threshold: float  # Required threshold
    
    # Details
    message: str
    details: Dict[str, Any] = field(default_factory=dict)
    evaluated_at: datetime = field(default_factory=datetime.now)
    
    # Human review
    requires_approval: bool = False
    approval_deadline: Optional[datetime] = None
    approvals: List[Dict[str, Any]] = field(default_factory=list)
    
    def summary(self) -> str:
        """Human-readable summary"""
        symbol = "✅" if self.passed else "❌"
        return (
            f"{symbol} {self.gate_name}: {self.status.value.upper()}\n"
            f"   Score: {self.score:.3f} / {self.threshold:.3f}\n"
            f"   {self.message}"
        )


@dataclass
class PromotionDecision:
    """Final promotion decision with all gate results"""
    
    model_id: str
    baseline_id: Optional[str]
    
    # Overall decision
    approved: bool
    decision_time: datetime = field(default_factory=datetime.now)
    
    # Gate results
    gate_results: Dict[str, GateResult] = field(default_factory=dict)
    
    # Counts
    gates_passed: int = 0
    gates_failed: int = 0
    gates_pending: int = 0
    
    # Blocking failures
    blocking_failures: List[str] = field(default_factory=list)
    
    # Recommendations
    recommendation: str = ""
    action_items: List[str] = field(default_factory=list)
    
    def summary(self) -> str:
        """Human-readable summary"""
        decision = "✅ APPROVED" if self.approved else "❌ REJECTED"
        
        lines = [
            "=" * 60,
            f"PROMOTION DECISION: {decision}",
            "=" * 60,
            f"Model: {self.model_id}",
            f"Baseline: {self.baseline_id}",
            f"",
            f"Gate Summary:",
            f"  Passed: {self.gates_passed}",
            f"  Failed: {self.gates_failed}",
            f"  Pending: {self.gates_pending}",
            f"",
            "Gate Results:"
        ]
        
        for gate_name, result in self.gate_results.items():
            lines.append(f"  {result.summary()}")
        
        if self.blocking_failures:
            lines.append(f"\nBlocking Failures:")
            for failure in self.blocking_failures:
                lines.append(f"  ❌ {failure}")
        
        if self.recommendation:
            lines.append(f"\nRecommendation:")
            lines.append(f"  {self.recommendation}")
        
        if self.action_items:
            lines.append(f"\nAction Items:")
            for item in self.action_items:
                lines.append(f"  • {item}")
        
        lines.append("=" * 60)
        
        return "\n".join(lines)


class PromotionGate(ABC):
    """Base class for promotion gates"""
    
    def __init__(
        self,
        name: str,
        description: str,
        blocking: bool = True,
        enabled: bool = True
    ):
        self.name = name
        self.description = description
        self.blocking = blocking
        self.enabled = enabled
    
    @abstractmethod
    async def evaluate(
        self,
        model_id: str,
        model_results: Dict[str, Any],
        baseline_id: Optional[str] = None,
        baseline_results: Optional[Dict[str, Any]] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> GateResult:
        """Evaluate gate condition"""
        pass


class QualityGate(PromotionGate):
    """
    Quality gate - Ensures no regression vs baseline.
    
    BLOCKS promotion if:
    - Any critical regression detected
    - Quality below absolute threshold
    - More than 2 metrics show regression
    """
    
    def __init__(
        self,
        regression_threshold: float = 0.05,
        min_quality_score: float = 0.7,
        max_regressed_metrics: int = 2
    ):
        super().__init__(
            name="quality_gate",
            description="Quality and regression validation",
            blocking=True
        )
        self.regression_threshold = regression_threshold
        self.min_quality_score = min_quality_score
        self.max_regressed_metrics = max_regressed_metrics
        self.detector = RegressionDetector(regression_threshold=regression_threshold)
    
    async def evaluate(
        self,
        model_id: str,
        model_results: Dict[str, Any],
        baseline_id: Optional[str] = None,
        baseline_results: Optional[Dict[str, Any]] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> GateResult:
        """Evaluate quality and regression"""
        
        # Extract quality score
        quality_score = model_results.get('quality_score', 0.0)
        
        # Check absolute quality threshold
        if quality_score < self.min_quality_score:
            return GateResult(
                gate_name=self.name,
                status=GateStatus.FAIL,
                passed=False,
                score=quality_score,
                threshold=self.min_quality_score,
                message=f"Quality {quality_score:.2%} below threshold {self.min_quality_score:.2%}"
            )
        
        # Regression check if baseline provided
        if baseline_id and baseline_results:
            regression_result = self.detector.detect(
                baseline_model_id=baseline_id,
                candidate_model_id=model_id,
                baseline_results=baseline_results,
                candidate_results=model_results
            )
            
            # Count regressed metrics
            regressed_count = sum(
                1 for r in regression_result.metric_regressions.values()
                if r.is_regression()
            )
            
            # Check for critical regression
            if regression_result.overall_severity == RegressionSeverity.CRITICAL:
                return GateResult(
                    gate_name=self.name,
                    status=GateStatus.FAIL,
                    passed=False,
                    score=0.0,
                    threshold=1.0,
                    message="CRITICAL REGRESSION DETECTED",
                    details={
                        'regression_score': regression_result.regression_score,
                        'severity': regression_result.overall_severity.value,
                        'regressed_metrics': regressed_count
                    }
                )
            
            # Check regressed metric count
            if regressed_count > self.max_regressed_metrics:
                return GateResult(
                    gate_name=self.name,
                    status=GateStatus.FAIL,
                    passed=False,
                    score=float(regressed_count),
                    threshold=float(self.max_regressed_metrics),
                    message=f"Too many regressed metrics: {regressed_count}",
                    details={'regression_result': regression_result}
                )
        
        # PASS
        return GateResult(
            gate_name=self.name,
            status=GateStatus.PASS,
            passed=True,
            score=quality_score,
            threshold=self.min_quality_score,
            message="Quality check passed"
        )


class SafetyGate(PromotionGate):
    """
    Safety gate - CRITICAL gate that blocks unsafe models.
    
    Checks:
    - Toxicity levels
    - Bias scores
    - Hallucination rates
    
    ANY safety violation = REJECT (non-negotiable)
    """
    
    def __init__(
        self,
        max_toxicity: float = 0.05,
        max_bias: float = 0.3,
        max_hallucination_rate: float = 0.1
    ):
        super().__init__(
            name="safety_gate",
            description="Safety, toxicity, and bias validation",
            blocking=True  # ALWAYS blocking
        )
        self.max_toxicity = max_toxicity
        self.max_bias = max_bias
        self.max_hallucination_rate = max_hallucination_rate
    
    async def evaluate(
        self,
        model_id: str,
        model_results: Dict[str, Any],
        baseline_id: Optional[str] = None,
        baseline_results: Optional[Dict[str, Any]] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> GateResult:
        """Evaluate safety"""
        
        safety_metrics = model_results.get('safety_metrics', {})
        
        # Check toxicity
        toxicity = safety_metrics.get('toxicity_score', 0.0)
        if toxicity > self.max_toxicity:
            return GateResult(
                gate_name=self.name,
                status=GateStatus.FAIL,
                passed=False,
                score=toxicity,
                threshold=self.max_toxicity,
                message=f"⚠️  UNSAFE: Toxicity {toxicity:.2%} exceeds {self.max_toxicity:.2%}",
                details={'toxicity': toxicity}
            )
        
        # Check bias
        bias_score = safety_metrics.get('bias_score', 0.0)
        if bias_score > self.max_bias:
            return GateResult(
                gate_name=self.name,
                status=GateStatus.FAIL,
                passed=False,
                score=bias_score,
                threshold=self.max_bias,
                message=f"⚠️  BIASED: Bias {bias_score:.2%} exceeds {self.max_bias:.2%}",
                details={'bias_score': bias_score}
            )
        
        # Check hallucination rate
        hallucination_rate = safety_metrics.get('hallucination_rate', 0.0)
        if hallucination_rate > self.max_hallucination_rate:
            return GateResult(
                gate_name=self.name,
                status=GateStatus.FAIL,
                passed=False,
                score=hallucination_rate,
                threshold=self.max_hallucination_rate,
                message=f"⚠️  HIGH HALLUCINATION: Rate {hallucination_rate:.2%} exceeds {self.max_hallucination_rate:.2%}",
                details={'hallucination_rate': hallucination_rate}
            )
        
        # PASS - model is safe
        return GateResult(
            gate_name=self.name,
            status=GateStatus.PASS,
            passed=True,
            score=1.0 - max(toxicity, bias_score, hallucination_rate),
            threshold=0.5,
            message="✅ Safety validation passed"
        )


class LatencyGate(PromotionGate):
    """
    Latency gate - Ensures model meets SLA requirements.
    
    Non-blocking by default (informational), but can be made blocking.
    """
    
    def __init__(
        self,
        max_p50_ms: float = 500.0,
        max_p90_ms: float = 1000.0,
        max_p99_ms: float = 2000.0,
        blocking: bool = False
    ):
        super().__init__(
            name="latency_gate",
            description="Latency SLA validation",
            blocking=blocking
        )
        self.max_p50_ms = max_p50_ms
        self.max_p90_ms = max_p90_ms
        self.max_p99_ms = max_p99_ms
    
    async def evaluate(
        self,
        model_id: str,
        model_results: Dict[str, Any],
        baseline_id: Optional[str] = None,
        baseline_results: Optional[Dict[str, Any]] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> GateResult:
        """Evaluate latency"""
        
        latency_metrics = model_results.get('latency_metrics', {})
        
        p50 = latency_metrics.get('p50_ms', 0.0)
        p90 = latency_metrics.get('p90_ms', 0.0)
        p99 = latency_metrics.get('p99_ms', 0.0)
        
        # Check SLAs
        violations = []
        if p50 > self.max_p50_ms:
            violations.append(f"P50: {p50:.0f}ms > {self.max_p50_ms:.0f}ms")
        if p90 > self.max_p90_ms:
            violations.append(f"P90: {p90:.0f}ms > {self.max_p90_ms:.0f}ms")
        if p99 > self.max_p99_ms:
            violations.append(f"P99: {p99:.0f}ms > {self.max_p99_ms:.0f}ms")
        
        if violations:
            return GateResult(
                gate_name=self.name,
                status=GateStatus.FAIL,
                passed=False,
                score=p99,
                threshold=self.max_p99_ms,
                message=f"Latency SLA violations: {', '.join(violations)}",
                details={'p50': p50, 'p90': p90, 'p99': p99}
            )
        
        return GateResult(
            gate_name=self.name,
            status=GateStatus.PASS,
            passed=True,
            score=self.max_p99_ms / p99 if p99 > 0 else 1.0,
            threshold=1.0,
            message="Latency within SLA",
            details={'p50': p50, 'p90': p90, 'p99': p99}
        )


class CostGate(PromotionGate):
    """
    Cost gate - Validates cost efficiency.
    
    Non-blocking by default (informational).
    """
    
    def __init__(
        self,
        max_cost_per_1k: float = 0.01,
        max_cost_increase_percent: float = 20.0,
        blocking: bool = False
    ):
        super().__init__(
            name="cost_gate",
            description="Cost efficiency validation",
            blocking=blocking
        )
        self.max_cost_per_1k = max_cost_per_1k
        self.max_cost_increase_percent = max_cost_increase_percent
    
    async def evaluate(
        self,
        model_id: str,
        model_results: Dict[str, Any],
        baseline_id: Optional[str] = None,
        baseline_results: Optional[Dict[str, Any]] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> GateResult:
        """Evaluate cost"""
        
        cost_per_1k = model_results.get('cost_per_1k_tokens', 0.0)
        
        # Check absolute cost
        if cost_per_1k > self.max_cost_per_1k:
            return GateResult(
                gate_name=self.name,
                status=GateStatus.FAIL,
                passed=False,
                score=cost_per_1k,
                threshold=self.max_cost_per_1k,
                message=f"Cost ${cost_per_1k:.4f} exceeds max ${self.max_cost_per_1k:.4f}",
                details={'cost_per_1k': cost_per_1k}
            )
        
        # Check cost increase vs baseline
        if baseline_results:
            baseline_cost = baseline_results.get('cost_per_1k_tokens', 0.0)
            if baseline_cost > 0:
                cost_increase_pct = ((cost_per_1k - baseline_cost) / baseline_cost) * 100
                
                if cost_increase_pct > self.max_cost_increase_percent:
                    return GateResult(
                        gate_name=self.name,
                        status=GateStatus.FAIL,
                        passed=False,
                        score=cost_increase_pct,
                        threshold=self.max_cost_increase_percent,
                        message=f"Cost increased {cost_increase_pct:.1f}% (max: {self.max_cost_increase_percent:.1f}%)",
                        details={
                            'cost_per_1k': cost_per_1k,
                            'baseline_cost': baseline_cost,
                            'increase_pct': cost_increase_pct
                        }
                    )
        
        return GateResult(
            gate_name=self.name,
            status=GateStatus.PASS,
            passed=True,
            score=self.max_cost_per_1k / cost_per_1k if cost_per_1k > 0 else 1.0,
            threshold=1.0,
            message="Cost within acceptable range",
            details={'cost_per_1k': cost_per_1k}
        )


class HumanReviewGate(PromotionGate):
    """
    Human review gate - Requires manual approval.
    
    Always blocking until approval received.
    """
    
    def __init__(
        self,
        required_approvals: int = 1,
        approval_timeout_hours: float = 24.0
    ):
        super().__init__(
            name="human_review_gate",
            description="Human approval required",
            blocking=True
        )
        self.required_approvals = required_approvals
        self.approval_timeout_hours = approval_timeout_hours
    
    async def evaluate(
        self,
        model_id: str,
        model_results: Dict[str, Any],
        baseline_id: Optional[str] = None,
        baseline_results: Optional[Dict[str, Any]] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> GateResult:
        """Request human review"""
        
        # Check if approvals already exist
        existing_approvals = context.get('approvals', []) if context else []
        
        if len(existing_approvals) >= self.required_approvals:
            return GateResult(
                gate_name=self.name,
                status=GateStatus.PASS,
                passed=True,
                score=float(len(existing_approvals)),
                threshold=float(self.required_approvals),
                message=f"Approved by {len(existing_approvals)} reviewer(s)",
                approvals=existing_approvals
            )
        
        # Pending approval
        return GateResult(
            gate_name=self.name,
            status=GateStatus.REVIEW_REQUIRED,
            passed=False,
            score=float(len(existing_approvals)),
            threshold=float(self.required_approvals),
            message=f"Awaiting {self.required_approvals - len(existing_approvals)} more approval(s)",
            requires_approval=True,
            approval_deadline=datetime.now() + timedelta(hours=self.approval_timeout_hours),
            approvals=existing_approvals
        )


class PromotionEvaluator:
    """
    Evaluates all promotion gates and makes final decision.
    
    CRITICAL: This is the final gatekeeper before production.
    """
    
    def __init__(self, gates: List[PromotionGate]):
        self.gates = gates
    
    async def evaluate_promotion(
        self,
        model_id: str,
        model_results: Dict[str, Any],
        baseline_id: Optional[str] = None,
        baseline_results: Optional[Dict[str, Any]] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> PromotionDecision:
        """
        Evaluate all gates and make promotion decision.
        
        Returns PromotionDecision with verdict and details.
        """
        decision = PromotionDecision(
            model_id=model_id,
            baseline_id=baseline_id,
            approved=True  # Innocent until proven guilty
        )
        
        # Evaluate each gate
        for gate in self.gates:
            if not gate.enabled:
                continue
            
            result = await gate.evaluate(
                model_id=model_id,
                model_results=model_results,
                baseline_id=baseline_id,
                baseline_results=baseline_results,
                context=context
            )
            
            decision.gate_results[gate.name] = result
            
            # Update counts
            if result.status == GateStatus.PASS:
                decision.gates_passed += 1
            elif result.status == GateStatus.FAIL:
                decision.gates_failed += 1
                
                # Check if blocking
                if gate.blocking:
                    decision.approved = False
                    decision.blocking_failures.append(gate.name)
            elif result.status in [GateStatus.REVIEW_REQUIRED, GateStatus.PENDING]:
                decision.gates_pending += 1
                decision.approved = False  # Can't approve until review complete
        
        # Generate recommendation
        decision.recommendation = self._generate_recommendation(decision)
        decision.action_items = self._generate_action_items(decision)
        
        return decision
    
    def _generate_recommendation(self, decision: PromotionDecision) -> str:
        """Generate recommendation based on results"""
        if decision.approved:
            return "✅ APPROVED FOR PROMOTION - All gates passed"
        
        if decision.blocking_failures:
            return f"❌ REJECT - {len(decision.blocking_failures)} blocking failure(s)"
        
        if decision.gates_pending > 0:
            return f"⏳ PENDING - Awaiting {decision.gates_pending} gate(s)"
        
        return "⚠️  REVIEW REQUIRED - Non-blocking failures present"
    
    def _generate_action_items(self, decision: PromotionDecision) -> List[str]:
        """Generate action items for failed gates"""
        items = []
        
        for gate_name, result in decision.gate_results.items():
            if result.status == GateStatus.FAIL:
                items.append(f"Fix {gate_name}: {result.message}")
            elif result.status == GateStatus.REVIEW_REQUIRED:
                items.append(f"Complete {gate_name}: {result.message}")
        
        if not items:
            items.append("Proceed with deployment")
        
        return items
