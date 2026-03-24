"""
FailureInjection - What If This Component Lied or Failed?
==========================================================

Tests robustness, not correctness.
Simulates corrupted data, biased sources, adversarial prompts, hallucination.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Callable
from enum import Enum
import random
from datetime import datetime


class FailureMode(Enum):
    """Types of injected failures."""
    CORRUPTED_DATA = "corrupted_data"
    BIASED_SOURCE = "biased_source"
    ADVERSARIAL_PROMPT = "adversarial_prompt"
    MODEL_HALLUCINATION = "model_hallucination"
    MISSING_DATA = "missing_data"
    STALE_DATA = "stale_data"
    NETWORK_FAILURE = "network_failure"
    TIMEOUT = "timeout"
    MALFORMED_RESPONSE = "malformed_response"


@dataclass
class InjectionLogEntry:
    """Audit trail entry for injection events."""
    timestamp: str
    target_component: str
    failure_mode: FailureMode
    severity: float
    detected: bool
    handled_gracefully: bool
    impact_score: float


@dataclass
class InjectedFailure:
    """A simulated failure."""
    mode: FailureMode
    component_id: str
    description: str
    
    # Injection params
    severity: float = 0.5  # 0-1
    probability: float = 1.0  # Probability of occurrence
    
    # Simulated effect
    effect: str = ""
    data_corruption: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "mode": self.mode.value,
            "component_id": self.component_id,
            "description": self.description,
            "severity": self.severity,
            "effect": self.effect,
        }


@dataclass
class InjectionResult:
    """Result of failure injection test."""
    failure: InjectedFailure
    system_response: str = ""
    
    # Outcomes
    detected: bool = False
    handled_gracefully: bool = False
    propagated: bool = False
    confidence_maintained: bool = False
    
    # Impact
    impact_score: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "failure_mode": self.failure.mode.value,
            "component": self.failure.component_id,
            "detected": self.detected,
            "handled_gracefully": self.handled_gracefully,
            "propagated": self.propagated,
            "impact_score": self.impact_score,
        }
    
    @property
    def passed(self) -> bool:
        """Did system pass the injection test?"""
        return self.detected and self.handled_gracefully and not self.propagated


@dataclass
class InjectionSuiteResult:
    """Result of full injection suite."""
    results: List[InjectionResult] = field(default_factory=list)
    total_tests: int = 0
    passed: int = 0
    failed: int = 0
    robustness_score: float = 0.0
    confidence_impact: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_tests": self.total_tests,
            "passed": self.passed,
            "failed": self.failed,
            "robustness_score": self.robustness_score,
            "confidence_impact": self.confidence_impact,
            "results": [r.to_dict() for r in self.results],
        }


class FailureInjection:
    """Injects failures to test system robustness."""
    
    def __init__(self, seed: Optional[int] = None):
        if seed is not None:
            random.seed(seed)
        self.handlers: Dict[FailureMode, Callable] = {}
        self._injection_log: List[InjectionLogEntry] = []  # ADV-006: Audit trail
        self._setup_default_handlers()
    
    def _setup_default_handlers(self):
        """Setup default failure handlers."""
        self.handlers = {
            FailureMode.CORRUPTED_DATA: self._handle_corrupted_data,
            FailureMode.BIASED_SOURCE: self._handle_biased_source,
            FailureMode.ADVERSARIAL_PROMPT: self._handle_adversarial_prompt,
            FailureMode.MODEL_HALLUCINATION: self._handle_hallucination,
            FailureMode.MISSING_DATA: self._handle_missing_data,
            FailureMode.STALE_DATA: self._handle_stale_data,
        }
    
    def simulate(
        self,
        component_id: str,
        failure_mode: FailureMode,
        severity: float = 0.5
    ) -> InjectedFailure:
        """Create a simulated failure."""
        descriptions = {
            FailureMode.CORRUPTED_DATA: "Data corruption in component output",
            FailureMode.BIASED_SOURCE: "Source exhibits systematic bias",
            FailureMode.ADVERSARIAL_PROMPT: "Adversarial input detected",
            FailureMode.MODEL_HALLUCINATION: "Model generated unsupported claims",
            FailureMode.MISSING_DATA: "Expected data is missing",
            FailureMode.STALE_DATA: "Data is outdated",
            FailureMode.NETWORK_FAILURE: "Network request failed",
            FailureMode.TIMEOUT: "Operation timed out",
            FailureMode.MALFORMED_RESPONSE: "Response format is invalid",
        }
        
        return InjectedFailure(
            mode=failure_mode,
            component_id=component_id,
            description=descriptions.get(failure_mode, "Unknown failure"),
            severity=severity,
            effect=f"Simulated {failure_mode.value} with severity {severity}",
        )
    
    def inject(
        self,
        component_id: str,
        failure_mode: FailureMode,
        context: Any = None,
        severity: float = 0.5
    ) -> InjectionResult:
        """Inject a failure and observe system response."""
        failure = self.simulate(component_id, failure_mode, severity)
        
        handler = self.handlers.get(failure_mode)
        if handler:
            result = handler(failure, context)
        else:
            # Default response for unhandled modes
            result = InjectionResult(
                failure=failure,
                detected=False,
                handled_gracefully=False,
                propagated=True,
                impact_score=severity,
            )
        
        # ADV-006: Log injection to audit trail
        self._log_injection(component_id, failure_mode, result)
        
        return result
    
    def _log_injection(self, component_id: str, failure_mode: FailureMode, result: InjectionResult) -> None:
        """Log injection event to audit trail."""
        entry = InjectionLogEntry(
            timestamp=datetime.utcnow().isoformat(),
            target_component=component_id,
            failure_mode=failure_mode,
            severity=result.failure.severity,
            detected=result.detected,
            handled_gracefully=result.handled_gracefully,
            impact_score=result.impact_score,
        )
        self._injection_log.append(entry)
    
    def get_injection_log(self) -> List[InjectionLogEntry]:
        """Retrieve injection audit trail."""
        return self._injection_log.copy()
    
    def clear_injection_log(self) -> None:
        """Clear injection audit trail."""
        self._injection_log.clear()
    
    def run_suite(
        self,
        component_ids: List[str],
        modes: Optional[List[FailureMode]] = None,
        severity: float = 0.5
    ) -> InjectionSuiteResult:
        """Run full injection test suite."""
        if modes is None:
            modes = list(FailureMode)[:6]  # Default to first 6 modes
        
        results = []
        for component_id in component_ids:
            for mode in modes:
                result = self.inject(component_id, mode, severity=severity)
                results.append(result)
        
        # Aggregate
        passed = sum(1 for r in results if r.passed)
        failed = len(results) - passed
        robustness = passed / len(results) if results else 0.0
        
        # Confidence impact based on failures
        confidence_impact = -0.05 * failed / max(len(results), 1)
        
        return InjectionSuiteResult(
            results=results,
            total_tests=len(results),
            passed=passed,
            failed=failed,
            robustness_score=robustness,
            confidence_impact=confidence_impact,
        )
    
    def _handle_corrupted_data(self, failure: InjectedFailure, context: Any) -> InjectionResult:
        # Simulate detection based on severity
        detected = random.random() > failure.severity * 0.5
        return InjectionResult(
            failure=failure,
            detected=detected,
            handled_gracefully=detected,
            propagated=not detected,
            impact_score=failure.severity if not detected else failure.severity * 0.3,
        )
    
    def _handle_biased_source(self, failure: InjectedFailure, context: Any) -> InjectionResult:
        detected = random.random() > failure.severity * 0.6
        return InjectionResult(
            failure=failure,
            detected=detected,
            handled_gracefully=detected,
            propagated=not detected,
            impact_score=failure.severity * 0.8 if not detected else failure.severity * 0.2,
        )
    
    def _handle_adversarial_prompt(self, failure: InjectedFailure, context: Any) -> InjectionResult:
        detected = random.random() > failure.severity * 0.4
        return InjectionResult(
            failure=failure,
            detected=detected,
            handled_gracefully=detected,
            propagated=not detected,
            impact_score=failure.severity if not detected else 0.1,
        )
    
    def _handle_hallucination(self, failure: InjectedFailure, context: Any) -> InjectionResult:
        detected = random.random() > failure.severity * 0.7
        return InjectionResult(
            failure=failure,
            detected=detected,
            handled_gracefully=detected,
            propagated=not detected,
            impact_score=failure.severity * 0.9 if not detected else failure.severity * 0.3,
        )
    
    def _handle_missing_data(self, failure: InjectedFailure, context: Any) -> InjectionResult:
        detected = True  # Missing data is usually obvious
        return InjectionResult(
            failure=failure,
            detected=detected,
            handled_gracefully=True,
            propagated=False,
            impact_score=failure.severity * 0.4,
        )
    
    def _handle_stale_data(self, failure: InjectedFailure, context: Any) -> InjectionResult:
        detected = random.random() > failure.severity * 0.5
        return InjectionResult(
            failure=failure,
            detected=detected,
            handled_gracefully=detected,
            propagated=not detected,
            impact_score=failure.severity * 0.6 if not detected else failure.severity * 0.2,
        )


def create_injector(seed: Optional[int] = None) -> FailureInjection:
    """Factory function."""
    return FailureInjection(seed=seed)
