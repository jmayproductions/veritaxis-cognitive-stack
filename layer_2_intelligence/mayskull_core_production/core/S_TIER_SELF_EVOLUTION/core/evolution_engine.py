# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Evolution Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class EvolutionPhase(str, Enum):
    """Phases of the evolution cycle."""
    OBSERVE = "observe"
    EVALUATE = "evaluate"
    LEARN = "learn"
    SIMULATE = "simulate"
    VALIDATE = "validate"
    APPROVE = "approve"
    APPLY = "apply"
    MONITOR = "monitor"
    ROLLBACK = "rollback"


class EvolutionOutcome(str, Enum):
    """Possible evolution outcomes."""
    SUCCESS = "success"
    PARTIAL = "partial"
    REJECTED = "rejected"
    ROLLED_BACK = "rolled_back"
    BLOCKED = "blocked"


@dataclass
class EvolutionResult:
    """Result of an evolution attempt."""
    result_id: str
    outcome: EvolutionOutcome
    phase_reached: EvolutionPhase
    changes_applied: List[str]
    metrics_before: Dict[str, float]
    metrics_after: Dict[str, float]
    timestamp: datetime = field(default_factory=datetime.now)
    rollback_available: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SystemState:
    """Snapshot of system state."""
    state_id: str
    version: str
    metrics: Dict[str, float]
    configuration: Dict[str, Any]
    components: List[str]
    timestamp: datetime = field(default_factory=datetime.now)
    
    def adapt(self, feedback: Dict[str, Any]) -> "SystemState":
        """Create adapted state based on feedback."""
        new_metrics = dict(self.metrics)
        for key, adjustment in feedback.get("adjustments", {}).items():
            if key in new_metrics:
                new_metrics[key] = new_metrics[key] * adjustment
        
        return SystemState(
            state_id=str(uuid.uuid4()),
            version=f"{self.version}.evolved",
            metrics=new_metrics,
            configuration=self.configuration,
            components=self.components,
        )


class EvolutionEngine:
    """
    Core evolution engine for governed self-improvement.
    
    Evolution cycle:
    Observe → Evaluate → Learn → Simulate → Validate → Approve → Apply → Monitor → Rollback(if needed)
    
    No blind self-modification.
    No autonomous chaos.
    No unbounded learning.
    No recursive runaway.
    """
    
    def __init__(
        self,
        constraints: Optional[Any] = None,
        governance: Optional[Any] = None,
    ):
        self._constraints = constraints
        self._governance = governance
        self._history: List[EvolutionResult] = []
        self._current_phase: EvolutionPhase = EvolutionPhase.OBSERVE
        self._state_snapshots: Dict[str, SystemState] = {}
        self._phase_handlers: Dict[EvolutionPhase, Callable] = {}
        self._evolution_count = 0
        self._rollback_count = 0
    
    def evolve(
        self,
        system_state: SystemState,
        feedback: Dict[str, Any],
    ) -> EvolutionResult:
        """
        Execute a full evolution cycle.
        
        Returns the original state if constraints block evolution.
        """
        result_id = str(uuid.uuid4())
        metrics_before = dict(system_state.metrics)
        changes_applied = []
        
        # Phase 1: OBSERVE
        self._current_phase = EvolutionPhase.OBSERVE
        observations = self._observe(system_state, feedback)
        
        # Phase 2: EVALUATE
        self._current_phase = EvolutionPhase.EVALUATE
        evaluation = self._evaluate(observations)
        
        if not evaluation.get("should_evolve", False):
            return EvolutionResult(
                result_id=result_id,
                outcome=EvolutionOutcome.REJECTED,
                phase_reached=EvolutionPhase.EVALUATE,
                changes_applied=[],
                metrics_before=metrics_before,
                metrics_after=metrics_before,
            )
        
        # Phase 3: LEARN
        self._current_phase = EvolutionPhase.LEARN
        learnings = self._learn(feedback, evaluation)
        
        # Phase 4: SIMULATE
        self._current_phase = EvolutionPhase.SIMULATE
        simulated_state = self._simulate(system_state, learnings)
        
        # Phase 5: VALIDATE
        self._current_phase = EvolutionPhase.VALIDATE
        if not self._validate(simulated_state, system_state):
            return EvolutionResult(
                result_id=result_id,
                outcome=EvolutionOutcome.REJECTED,
                phase_reached=EvolutionPhase.VALIDATE,
                changes_applied=[],
                metrics_before=metrics_before,
                metrics_after=metrics_before,
            )
        
        # Phase 6: APPROVE
        self._current_phase = EvolutionPhase.APPROVE
        if not self._approve(simulated_state, learnings):
            return EvolutionResult(
                result_id=result_id,
                outcome=EvolutionOutcome.BLOCKED,
                phase_reached=EvolutionPhase.APPROVE,
                changes_applied=[],
                metrics_before=metrics_before,
                metrics_after=metrics_before,
            )
        
        # Save snapshot for rollback
        self._state_snapshots[result_id] = system_state
        
        # Phase 7: APPLY
        self._current_phase = EvolutionPhase.APPLY
        evolved_state = self._apply(system_state, learnings)
        changes_applied = learnings.get("changes", [])
        
        # Phase 8: MONITOR
        self._current_phase = EvolutionPhase.MONITOR
        monitoring = self._monitor(evolved_state, system_state)
        
        # Check if rollback needed
        if monitoring.get("needs_rollback", False):
            self._current_phase = EvolutionPhase.ROLLBACK
            self._rollback(result_id)
            self._rollback_count += 1
            
            return EvolutionResult(
                result_id=result_id,
                outcome=EvolutionOutcome.ROLLED_BACK,
                phase_reached=EvolutionPhase.ROLLBACK,
                changes_applied=changes_applied,
                metrics_before=metrics_before,
                metrics_after=metrics_before,
                rollback_available=False,
            )
        
        self._evolution_count += 1
        
        result = EvolutionResult(
            result_id=result_id,
            outcome=EvolutionOutcome.SUCCESS,
            phase_reached=EvolutionPhase.MONITOR,
            changes_applied=changes_applied,
            metrics_before=metrics_before,
            metrics_after=evolved_state.metrics,
            rollback_available=True,
        )
        
        self._history.append(result)
        return result
    
    def _observe(
        self,
        state: SystemState,
        feedback: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Observe current state and feedback."""
        return {
            "state_metrics": state.metrics,
            "feedback_signals": feedback,
            "component_count": len(state.components),
            "timestamp": datetime.now().isoformat(),
        }
    
    def _evaluate(self, observations: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate whether evolution is warranted."""
        feedback = observations.get("feedback_signals", {})
        
        # Check if feedback suggests improvement
        improvement_signals = feedback.get("improvement_signals", [])
        degradation_signals = feedback.get("degradation_signals", [])
        
        should_evolve = len(improvement_signals) > 0 or len(degradation_signals) > 0
        
        return {
            "should_evolve": should_evolve,
            "improvement_potential": len(improvement_signals),
            "degradation_risk": len(degradation_signals),
            "priority": "high" if degradation_signals else "normal",
        }
    
    def _learn(
        self,
        feedback: Dict[str, Any],
        evaluation: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Extract learnings from feedback."""
        changes = []
        adjustments = {}
        
        for signal in feedback.get("improvement_signals", []):
            changes.append(f"improve_{signal}")
            adjustments[signal] = 1.05  # 5% improvement
        
        for signal in feedback.get("degradation_signals", []):
            changes.append(f"repair_{signal}")
            adjustments[signal] = 1.1  # 10% repair boost
        
        return {
            "changes": changes,
            "adjustments": adjustments,
            "confidence": 0.8,
        }
    
    def _simulate(
        self,
        state: SystemState,
        learnings: Dict[str, Any],
    ) -> SystemState:
        """Simulate evolution before applying."""
        return state.adapt({"adjustments": learnings.get("adjustments", {})})
    
    def _validate(
        self,
        simulated: SystemState,
        original: SystemState,
    ) -> bool:
        """Validate that simulated state is acceptable."""
        if self._constraints:
            return self._constraints.allow(simulated, original)
        
        # Default validation: no metric should degrade by more than 10%
        for key, value in original.metrics.items():
            if key in simulated.metrics:
                if simulated.metrics[key] < value * 0.9:
                    return False
        
        return True
    
    def _approve(
        self,
        simulated: SystemState,
        learnings: Dict[str, Any],
    ) -> bool:
        """Get governance approval for changes."""
        if self._governance:
            return self._governance.approve(simulated, learnings)
        return True
    
    def _apply(
        self,
        state: SystemState,
        learnings: Dict[str, Any],
    ) -> SystemState:
        """Apply evolution to state."""
        return state.adapt({"adjustments": learnings.get("adjustments", {})})
    
    def _monitor(
        self,
        evolved: SystemState,
        original: SystemState,
    ) -> Dict[str, Any]:
        """Monitor evolved state for issues."""
        issues = []
        
        for key, value in original.metrics.items():
            if key in evolved.metrics:
                if evolved.metrics[key] < value * 0.8:
                    issues.append(f"significant_degradation_{key}")
        
        return {
            "issues": issues,
            "needs_rollback": len(issues) > 0,
        }
    
    def _rollback(self, result_id: str) -> Optional[SystemState]:
        """Rollback to previous state."""
        return self._state_snapshots.pop(result_id, None)
    
    def rollback(self, result_id: str) -> bool:
        """Public rollback interface."""
        if result_id in self._state_snapshots:
            self._state_snapshots.pop(result_id)
            self._rollback_count += 1
            return True
        return False
    
    def register_phase_handler(
        self,
        phase: EvolutionPhase,
        handler: Callable,
    ) -> None:
        """Register a custom handler for a phase."""
        self._phase_handlers[phase] = handler
    
    def get_history(self) -> List[EvolutionResult]:
        """Get evolution history."""
        return list(self._history)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get evolution statistics."""
        by_outcome = {}
        for result in self._history:
            by_outcome[result.outcome.value] = by_outcome.get(result.outcome.value, 0) + 1
        
        return {
            "total_evolutions": self._evolution_count,
            "total_rollbacks": self._rollback_count,
            "history_size": len(self._history),
            "snapshots_available": len(self._state_snapshots),
            "by_outcome": by_outcome,
            "current_phase": self._current_phase.value,
        }
