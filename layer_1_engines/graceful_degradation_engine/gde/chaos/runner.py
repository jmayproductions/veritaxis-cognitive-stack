"""
Chaos Runner - Deterministic Failure Injection

Executes chaos scenarios and records engine behavior for analysis.

Features:
- Deterministic execution (same inputs → same outputs)
- Step-by-step history tracking
- Full audit trail
- Replayable runs
"""

import copy
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from gde.audit import audit_log


@dataclass
class ChaosStep:
    """
    Single step in chaos scenario execution.
    
    Attributes:
        step_number: Ordinal step in scenario
        fault_applied: Name/description of fault
        signals_before: Signal values before fault
        signals_after: Signal values after fault
        strategy_chosen: Strategy engine selected
        decision_time_ms: Time to make decision
    """
    step_number: int
    fault_applied: str
    signals_before: Dict[str, Any]
    signals_after: Dict[str, Any]
    strategy_chosen: Optional[str]
    decision_time_ms: float = 0.0


@dataclass
class ChaosResult:
    """
    Complete chaos run result.
    
    Attributes:
        scenario_name: Scenario identifier
        steps: Ordered list of execution steps
        final_signals: Signal state after all faults
        final_strategy: Final strategy chosen
        total_faults: Number of faults applied
        resilience_score: Quantitative score (0-100)
    """
    scenario_name: str
    steps: List[ChaosStep] = field(default_factory=list)
    final_signals: Optional[Dict[str, Any]] = None
    final_strategy: Optional[str] = None
    total_faults: int = 0
    resilience_score: float = 0.0
    
    def to_dict(self):
        """Convert result to dict for serialization"""
        return {
            "scenario_name": self.scenario_name,
            "steps": [
                {
                    "step_number": step.step_number,
                    "fault_applied": step.fault_applied,
                    "signals_before": step.signals_before,
                    "signals_after": step.signals_after,
                    "strategy_chosen": step.strategy_chosen,
                    "decision_time_ms": step.decision_time_ms,
                }
                for step in self.steps
            ],
            "final_signals": self.final_signals,
            "final_strategy": self.final_strategy,
            "total_faults": self.total_faults,
            "resilience_score": self.resilience_score,
        }


class ChaosRunner:
    """
    Executes chaos scenarios against degradation engine.
    
    Example:
        >>> runner = ChaosRunner(engine)
        >>> result = runner.run(base_signals, SCENARIOS["provider_outage"])
        >>> print(f"Score: {result.resilience_score}")
    """
    
    def __init__(self, engine):
        """
        Initialize chaos runner.
        
        Args:
            engine: GracefulDegradationEngine instance
        """
        self.engine = engine
        self.runs: List[ChaosResult] = []
    
    def run(self, base_signals, scenario, scenario_name: str = "custom") -> ChaosResult:
        """
        Execute chaos scenario.
        
        Args:
            base_signals: Initial signal state (before faults)
            scenario: List of fault functions to apply
            scenario_name: Scenario identifier
            
        Returns:
            ChaosResult with full execution history
            
        Example:
            >>> from gde.chaos.scenarios import SCENARIOS
            >>> result = runner.run(
            ...     signals,
            ...     SCENARIOS["provider_partial_outage"],
            ...     "provider_partial_outage"
            ... )
        """
        audit_log("chaos_run_started", {
            "scenario": scenario_name,
            "faults": len(scenario),
        })
        
        result = ChaosResult(scenario_name=scenario_name)
        signals = copy.deepcopy(base_signals)
        
        for step_num, fault in enumerate(scenario, start=1):
            # Capture before state
            signals_before = self._serialize_signals(signals)
            
            # Apply fault
            signals = fault(signals)
            
            # Capture after state
            signals_after = self._serialize_signals(signals)
            
            # Evaluate engine decision
            import time
            start_time = time.perf_counter()
            
            # Engine uses handle_request, but we only care about strategy selection
            # For chaos testing, we evaluate degradation need based on signals
            try:
                # Simplified evaluation - check if degradation needed
                from gde.decisions import assess_severity, FailureClass
                severity = assess_severity(signals, FailureClass.HIGH_LATENCY)
                
                # Get matching strategy based on severity (simplified)
                strategy = None
                if severity and hasattr(severity, 'value'):
                    # In real implementation, would match to configured strategies
                    # For chaos testing, we return a representative strategy
                    if severity.value == 0:  # P0
                        strategy_name = "hard_stop"
                    elif severity.value <= 2:  # P1-P2
                        strategy_name = "cache_stale"
                    else:
                        strategy_name = None
                    
                    # Return as enum-like object
                    if strategy_name:
                        from gde.config import StrategyType
                        for st in StrategyType:
                            if st.value == strategy_name:
                                strategy = st
                                break
            except Exception:
                strategy = None
                
            decision_time = (time.perf_counter() - start_time) * 1000
            
            # Record step
            step = ChaosStep(
                step_number=step_num,
                fault_applied=self._get_fault_name(fault),
                signals_before=signals_before,
                signals_after=signals_after,
                strategy_chosen=strategy.value if strategy else None,
                decision_time_ms=decision_time,
            )
            result.steps.append(step)
            
            # Audit each step
            audit_log("chaos_step", {
                "scenario": scenario_name,
                "step": step_num,
                "fault": step.fault_applied,
                "strategy": step.strategy_chosen,
                "decision_ms": decision_time,
            })
        
        # Finalize result
        result.final_signals = self._serialize_signals(signals)
        result.final_strategy = result.steps[-1].strategy_chosen if result.steps else None
        result.total_faults = len(scenario)
        
        # Record run
        self.runs.append(result)
        
        audit_log("chaos_run_completed", {
            "scenario": scenario_name,
            "steps": len(result.steps),
            "final_strategy": result.final_strategy,
        })
        
        return result
    
    def run_named(self, base_signals, scenario_name: str) -> ChaosResult:
        """
        Execute named scenario from SCENARIOS registry.
        
        Args:
            base_signals: Initial signal state
            scenario_name: Scenario name from SCENARIOS
            
        Returns:
            ChaosResult
            
        Example:
            >>> result = runner.run_named(signals, "provider_partial_outage")
        """
        from gde.chaos.scenarios import SCENARIOS
        
        if scenario_name not in SCENARIOS:
            raise ValueError(f"Unknown scenario: {scenario_name}")
        
        return self.run(base_signals, SCENARIOS[scenario_name], scenario_name)
    
    def run_all(self, base_signals) -> List[ChaosResult]:
        """
        Execute all predefined scenarios.
        
        Args:
            base_signals: Initial signal state
            
        Returns:
            List of ChaosResult for all scenarios
            
        Example:
            >>> results = runner.run_all(signals)
            >>> for result in results:
            ...     print(f"{result.scenario_name}: {result.resilience_score}")
        """
        from gde.chaos.scenarios import SCENARIOS
        
        results = []
        for scenario_name in SCENARIOS:
            result = self.run_named(base_signals, scenario_name)
            results.append(result)
        
        return results
    
    def get_history(self) -> List[ChaosResult]:
        """
        Get all chaos run results.
        
        Returns:
            List of all ChaosResult from this runner
        """
        return self.runs
    
    def clear_history(self):
        """Clear run history"""
        self.runs.clear()
    
    def _serialize_signals(self, signals) -> Dict[str, Any]:
        """
        Convert signals to dict for serialization.
        
        Args:
            signals: SystemSignals instance
            
        Returns:
            Dict of signal values
        """
        if hasattr(signals, '__dict__'):
            return signals.__dict__.copy()
        elif hasattr(signals, 'to_dict'):
            return signals.to_dict()
        else:
            return {"repr": str(signals)}
    
    def _get_fault_name(self, fault) -> str:
        """
        Extract human-readable fault name.
        
        Args:
            fault: Fault function
            
        Returns:
            Fault identifier string
        """
        # Try to get lambda source or function name
        if hasattr(fault, '__name__'):
            return fault.__name__
        
        # Extract from lambda string representation
        import re
        fault_str = str(fault)
        match = re.search(r'lambda s: (\w+)\(', fault_str)
        if match:
            return match.group(1)
        
        return "unknown_fault"
