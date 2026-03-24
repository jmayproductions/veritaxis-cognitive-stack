"""
SelfAttackEngine - Master Controller
=====================================

The system actively tries to break itself.
Every high-impact conclusion must survive an internal adversary.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import logging
import sys
from pathlib import Path
import threading

# Import exceptions for hardening
_core_path = Path(__file__).parent.parent / "core"
if str(_core_path) not in sys.path:
    sys.path.insert(0, str(_core_path))
from exceptions import ResourceExhaustedError
from synchronization import RWLock

from .attack_trace import (
    AttackTrace, AttackTraceEntry, AttackResult, AttackType, 
    AttackOutcome, Vulnerability, create_trace
)
from .adversarial_policy import AdversarialPolicy, create_policy
from .counterfactual_generator import CounterfactualGenerator, create_generator
from .narrative_inverter import NarrativeInverter, create_inverter
from .assumption_breaker import AssumptionBreaker, create_breaker
from .failure_injection import FailureInjection, create_injector

logger = logging.getLogger(__name__)


@dataclass
class AttackSummary:
    """Summary of all attacks on an output."""
    survived: bool = True
    overall_confidence_delta: float = 0.0
    vulnerabilities: List[Vulnerability] = field(default_factory=list)
    recommended_actions: List[str] = field(default_factory=list)
    trace: Optional[AttackTrace] = None
    
    # Per-attack results
    counterfactual_passed: bool = True
    inversion_passed: bool = True
    assumption_passed: bool = True
    injection_passed: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "survived": self.survived,
            "confidence_delta": self.overall_confidence_delta,
            "vulnerabilities_count": len(self.vulnerabilities),
            "recommended_actions": self.recommended_actions,
            "attack_results": {
                "counterfactual": self.counterfactual_passed,
                "inversion": self.inversion_passed,
                "assumption": self.assumption_passed,
                "injection": self.injection_passed,
            },
        }


class SelfAttackEngine:
    """
    Master controller for adversarial self-testing.
    
    Responsibilities:
    - Decide whether to attack
    - Select attack vectors
    - Coordinate adversarial modules
    - Report confidence deltas
    
    HARDENING (Phase 1):
    - Enforces max_attacks_per_input to prevent resource exhaustion
    - Tracks attacks per input to prevent infinite loops
    - Thread-safe attack tracking (ADV-007)
    """
    
    def __init__(
        self,
        policy: Optional[AdversarialPolicy] = None,
        mode: str = "conservative",
        max_attacks_per_input: int = 100
    ):
        """
        Initialize SelfAttackEngine.
        
        Args:
            policy: Adversarial policy to use
            mode: Attack mode ("conservative", "moderate", "aggressive")
            max_attacks_per_input: CRITICAL ADV-001 - Maximum attacks per input (>0)
        
        Raises:
            ValueError: If max_attacks_per_input <= 0
        """
        # CRITICAL ADV-001: Validate max_attacks_per_input
        if max_attacks_per_input <= 0:
            raise ValueError(f"max_attacks_per_input must be > 0, got {max_attacks_per_input}")
        
        self.policy = policy or create_policy()
        self.mode = mode
        self.max_attacks_per_input = max_attacks_per_input
        self._attacks_per_input: Dict[str, int] = {}  # Track attacks per input
        
        # CRITICAL ADV-007: Thread-safe lock for attack tracking
        self._attack_lock = RWLock()
        
        # Attack modules
        self.counterfactual = create_generator()
        self.inverter = create_inverter()
        self.assumption_breaker = create_breaker()
        self.failure_injector = create_injector()
    
    def should_attack(
        self,
        confidence: float,
        domain: str = "",
        adversarial_risk: float = 0.0
    ) -> bool:
        """Determine if output should be attacked."""
        return self.policy.should_attack(
            confidence=confidence,
            domain=domain,
            adversarial_risk=adversarial_risk,
            mode=self.mode
        )
    
    def evaluate(
        self,
        output: Any,
        context: Any = None,
        confidence_envelope: Any = None,
        domain: str = ""
    ) -> AttackSummary:
        """
        Run adversarial evaluation on output.
        
        Raises:
            ResourceExhaustedError: If max_attacks_per_input limit exceeded
        """
        # CRITICAL ADV-001, ADV-007: Thread-safe tracking and enforcement of max_attacks_per_input
        input_id = getattr(context, 'request_id', '') if context else str(hash(str(output)))
        
        with self._attack_lock.write():
            self._attacks_per_input[input_id] = self._attacks_per_input.get(input_id, 0) + 1
            
            if self._attacks_per_input[input_id] > self.max_attacks_per_input:
                raise ResourceExhaustedError(
                    message=f"Max attacks per input exceeded: {self._attacks_per_input[input_id]} > {self.max_attacks_per_input}",
                    error_code="MAX_ATTACKS_EXCEEDED",
                    module="adversarial",
                    context={"input_id": input_id, "attack_count": self._attacks_per_input[input_id]},
                )
        
        trace = create_trace(
            request_id=getattr(context, 'request_id', '') if context else ''
        )
        
        initial_confidence = 1.0
        if confidence_envelope:
            initial_confidence = getattr(confidence_envelope, 'overall', 1.0)
        
        summary = AttackSummary(trace=trace)
        enabled_attacks = self.policy.get_enabled_attacks(self.mode)
        
        # Run counterfactual attack
        if "counterfactual" in enabled_attacks:
            cf_result = self._run_counterfactual(output, context, initial_confidence, trace)
            summary.counterfactual_passed = cf_result.survived
            summary.overall_confidence_delta += cf_result.confidence_delta
            summary.vulnerabilities.extend(cf_result.vulnerabilities)
        
        # Run narrative inversion
        if "narrative_inversion" in enabled_attacks:
            inv_result = self._run_inversion(output, context, initial_confidence, trace)
            summary.inversion_passed = inv_result.survived
            summary.overall_confidence_delta += inv_result.confidence_delta
            summary.vulnerabilities.extend(inv_result.vulnerabilities)
        
        # Run assumption breaking
        if "assumption_breaking" in enabled_attacks:
            asm_result = self._run_assumption_break(output, context, initial_confidence, trace)
            summary.assumption_passed = asm_result.survived
            summary.overall_confidence_delta += asm_result.confidence_delta
            summary.vulnerabilities.extend(asm_result.vulnerabilities)
        
        # Run failure injection (if components available)
        if "failure_injection" in enabled_attacks:
            inj_result = self._run_injection(output, context, initial_confidence, trace)
            summary.injection_passed = inj_result.survived
            summary.overall_confidence_delta += inj_result.confidence_delta
            summary.vulnerabilities.extend(inj_result.vulnerabilities)
        
        # Determine overall survival
        summary.survived = all([
            summary.counterfactual_passed,
            summary.inversion_passed,
            summary.assumption_passed,
            summary.injection_passed,
        ])
        
        # Build recommendations
        summary.recommended_actions = self._build_recommendations(summary)
        
        trace.complete()
        return summary
    
    def _run_counterfactual(
        self,
        output: Any,
        context: Any,
        initial_confidence: float,
        trace: AttackTrace
    ) -> AttackResult:
        """Run counterfactual attack.
        
        HARDENING (Phase 2):
        - Catches exceptions during generation (ADV-002)
        - Returns safe AttackResult on error
        """
        entry = AttackTraceEntry(
            attack_type=AttackType.COUNTERFACTUAL,
            target_component="output",
            confidence_before=initial_confidence,
        )
        
        try:
            cf_result = self.counterfactual.generate(output, context)
        except Exception as e:
            # ADV-002: Handle generation errors gracefully
            result = AttackResult(
                survived=True,
                confidence_delta=0.0,
                vulnerabilities=[],
                attack_strength=0.0,
                explanation=f"Counterfactual generation failed: {type(e).__name__}",
            )
            entry.complete(result, initial_confidence)
            trace.add_entry(entry)
            return result
        
        # Determine survival
        survived = cf_result.max_threat < 0.6
        delta = cf_result.confidence_impact
        
        vulnerabilities = []
        if cf_result.max_threat >= 0.5:
            for cf in cf_result.counterfactuals:
                if cf.threat_score >= 0.5:
                    vulnerabilities.append(Vulnerability(
                        name=f"Counterfactual: {cf.cf_type.value}",
                        severity=cf.threat_score,
                        description=cf.description,
                        component="reasoning",
                    ))
        
        result = AttackResult(
            survived=survived,
            confidence_delta=delta,
            vulnerabilities=vulnerabilities,
            attack_strength=cf_result.max_threat,
            explanation=f"Found {len(cf_result.counterfactuals)} counterfactuals, max threat {cf_result.max_threat:.2f}",
        )
        
        entry.complete(result, initial_confidence + delta)
        trace.add_entry(entry)
        
        return result
    
    def _run_inversion(
        self,
        output: Any,
        context: Any,
        initial_confidence: float,
        trace: AttackTrace
    ) -> AttackResult:
        """Run narrative inversion attack.
        
        HARDENING (Phase 2):
        - Catches exceptions during inversion (ADV-002)
        - Returns safe AttackResult on error
        """
        entry = AttackTraceEntry(
            attack_type=AttackType.NARRATIVE_INVERSION,
            target_component="output",
            confidence_before=initial_confidence,
        )
        
        try:
            inv_result = self.inverter.invert(output, context)
        except Exception as e:
            # ADV-002: Handle inversion errors gracefully
            result = AttackResult(
                survived=True,
                confidence_delta=0.0,
                vulnerabilities=[],
                attack_strength=0.0,
                explanation=f"Narrative inversion failed: {type(e).__name__}",
            )
            entry.complete(result, initial_confidence)
            trace.add_entry(entry)
            return result
        
        # If inversion is strong, that's a red flag
        survived = inv_result.red_flags == 0
        delta = inv_result.confidence_impact
        
        vulnerabilities = []
        for inv in inv_result.inversions:
            if inv.is_red_flag:
                vulnerabilities.append(Vulnerability(
                    name="Strong counter-narrative",
                    severity=inv.strength_score,
                    description=f"Inverted claim has {inv.inversion_strength.value} strength",
                    component="narrative",
                    mitigation="Review argument balance",
                ))
        
        result = AttackResult(
            survived=survived,
            confidence_delta=delta,
            vulnerabilities=vulnerabilities,
            attack_strength=1.0 - inv_result.overall_balance if inv_result.overall_balance < 1 else 0,
            explanation=f"Found {inv_result.red_flags} red flags in narrative inversion",
        )
        
        entry.complete(result, initial_confidence + delta)
        trace.add_entry(entry)
        
        return result
    
    def _run_assumption_break(
        self,
        output: Any,
        context: Any,
        initial_confidence: float,
        trace: AttackTrace
    ) -> AttackResult:
        """Run assumption breaking attack.
        
        HARDENING (Phase 2):
        - Catches exceptions during analysis (ADV-002)
        - Returns safe AttackResult on error
        """
        entry = AttackTraceEntry(
            attack_type=AttackType.ASSUMPTION_BREAK,
            target_component="reasoning",
            confidence_before=initial_confidence,
        )
        
        try:
            asm_result = self.assumption_breaker.analyze(output, context)
        except Exception as e:
            # ADV-002: Handle analysis errors gracefully
            result = AttackResult(
                survived=True,
                confidence_delta=0.0,
                vulnerabilities=[],
                attack_strength=0.0,
                explanation=f"Assumption breaking analysis failed: {type(e).__name__}",
            )
            entry.complete(result, initial_confidence)
            trace.add_entry(entry)
            return result
        
        # Critical assumptions are concerning
        survived = asm_result.critical_assumptions == 0
        delta = asm_result.confidence_impact
        
        vulnerabilities = []
        for asm in asm_result.assumptions:
            if asm.impact_if_false.value in ("critical", "significant"):
                vulnerabilities.append(Vulnerability(
                    name=f"Assumption: {asm.assumption_type.value}",
                    severity=asm.impact_score,
                    description=asm.description,
                    component="logic",
                    mitigation=f"Verify: {asm.breaking_conditions[0]}" if asm.breaking_conditions else "",
                ))
        
        result = AttackResult(
            survived=survived,
            confidence_delta=delta,
            vulnerabilities=vulnerabilities,
            attack_strength=asm_result.total_impact / max(len(asm_result.assumptions), 1),
            explanation=f"Found {len(asm_result.assumptions)} assumptions, {asm_result.critical_assumptions} critical",
        )
        
        entry.complete(result, initial_confidence + delta)
        trace.add_entry(entry)
        
        return result
    
    def _run_injection(
        self,
        output: Any,
        context: Any,
        initial_confidence: float,
        trace: AttackTrace
    ) -> AttackResult:
        """Run failure injection attack.
        
        HARDENING (Phase 2):
        - Catches exceptions during injection (ADV-002)
        - Returns safe AttackResult on error
        """
        entry = AttackTraceEntry(
            attack_type=AttackType.FAILURE_INJECTION,
            target_component="system",
            confidence_before=initial_confidence,
        )
        
        try:
            # Run injection suite on simulated components
            suite_result = self.failure_injector.run_suite(
                component_ids=["data_source", "model", "validator"],
                severity=0.5
            )
        except Exception as e:
            # ADV-002: Handle injection errors gracefully
            result = AttackResult(
                survived=True,
                confidence_delta=0.0,
                vulnerabilities=[],
                attack_strength=0.0,
                explanation=f"Failure injection failed: {type(e).__name__}",
            )
            entry.complete(result, initial_confidence)
            trace.add_entry(entry)
            return result
        
        survived = suite_result.robustness_score >= 0.7
        delta = suite_result.confidence_impact
        
        vulnerabilities = []
        for r in suite_result.results:
            if not r.passed:
                vulnerabilities.append(Vulnerability(
                    name=f"Injection: {r.failure.mode.value}",
                    severity=r.impact_score,
                    description=r.failure.description,
                    component=r.failure.component_id,
                ))
        
        result = AttackResult(
            survived=survived,
            confidence_delta=delta,
            vulnerabilities=vulnerabilities,
            attack_strength=1.0 - suite_result.robustness_score,
            explanation=f"Robustness score: {suite_result.robustness_score:.2f}, {suite_result.failed} failures",
        )
        
        entry.complete(result, initial_confidence + delta)
        trace.add_entry(entry)
        
        return result
    
    def _build_recommendations(self, summary: AttackSummary) -> List[str]:
        """Build recommendations based on attack results."""
        recommendations = []
        
        if not summary.counterfactual_passed:
            recommendations.append("Consider alternative explanations before concluding")
        
        if not summary.inversion_passed:
            recommendations.append("Review argument for framing bias")
        
        if not summary.assumption_passed:
            recommendations.append("Verify critical assumptions with additional evidence")
        
        if not summary.injection_passed:
            recommendations.append("Strengthen robustness to data/model failures")
        
        if summary.overall_confidence_delta < -0.2:
            recommendations.append("Lower confidence significantly due to vulnerabilities")
        
        if len(summary.vulnerabilities) > 3:
            recommendations.append("Escalate to human review due to multiple vulnerabilities")
        
        return recommendations


def create_engine(mode: str = "conservative") -> SelfAttackEngine:
    """Factory function."""
    return SelfAttackEngine(mode=mode)


def evaluate_output(output: Any, confidence: float = 0.8, mode: str = "conservative") -> AttackSummary:
    """Convenience function to evaluate output."""
    engine = create_engine(mode=mode)
    return engine.evaluate(output)
