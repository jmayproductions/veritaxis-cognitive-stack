# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Chaos Simulator
# ═══════════════════════════════════════════════════════════════════════════════

"""
Chaos simulator.

Chaos engineering for distributed systems.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import random


class ChaosType(Enum):
    """Chaos types."""
    LATENCY = "latency"
    EXCEPTION = "exception"
    BLACKHOLE = "blackhole"
    CORRUPTION = "corruption"
    RESOURCE_EXHAUSTION = "resource_exhaustion"
    CLOCK_SKEW = "clock_skew"


class ChaosScope(Enum):
    """Chaos scope."""
    NODE = "node"
    NETWORK = "network"
    CLUSTER = "cluster"
    GLOBAL = "global"


@dataclass
class ChaosExperiment:
    """Chaos experiment."""
    id: str
    name: str
    chaos_type: ChaosType
    scope: ChaosScope
    targets: List[str]
    parameters: Dict[str, Any]
    duration_seconds: int
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None


@dataclass
class ExperimentResult:
    """Experiment result."""
    experiment_id: str
    success: bool
    hypothesis_validated: bool
    observations: List[str]
    metrics: Dict[str, Any]


class ChaosSimulator:
    """
    Chaos simulator.
    
    Chaos engineering simulation.
    """
    
    def __init__(self, seed: Optional[int] = None):
        if seed:
            random.seed(seed)
        
        self._experiments: Dict[str, ChaosExperiment] = {}
        self._results: Dict[str, ExperimentResult] = {}
        self._active_experiments: List[str] = []
        
        # Chaos hooks
        self._hooks: Dict[ChaosType, List[Callable]] = {
            t: [] for t in ChaosType
        }
        
        # System state
        self._nodes: Dict[str, Dict[str, Any]] = {}
        
        # Statistics
        self._stats = {
            "experiments_run": 0,
            "experiments_successful": 0,
            "hypotheses_validated": 0,
        }
    
    def register_node(
        self,
        node_id: str,
        properties: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Register node for chaos testing."""
        self._nodes[node_id] = {
            "healthy": True,
            "latency_modifier": 1.0,
            "error_rate": 0.0,
            "properties": properties or {},
        }
    
    def create_experiment(
        self,
        name: str,
        chaos_type: ChaosType,
        scope: ChaosScope,
        targets: List[str],
        parameters: Optional[Dict[str, Any]] = None,
        duration_seconds: int = 60,
    ) -> ChaosExperiment:
        """Create chaos experiment."""
        experiment = ChaosExperiment(
            id=f"chaos-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            name=name,
            chaos_type=chaos_type,
            scope=scope,
            targets=targets,
            parameters=parameters or {},
            duration_seconds=duration_seconds,
        )
        
        self._experiments[experiment.id] = experiment
        
        return experiment
    
    def start_experiment(
        self,
        experiment_id: str,
    ) -> Dict[str, Any]:
        """Start chaos experiment."""
        experiment = self._experiments.get(experiment_id)
        if not experiment:
            return {"started": False, "reason": "not_found"}
        
        experiment.started_at = datetime.now()
        self._active_experiments.append(experiment_id)
        
        # Apply chaos
        self._apply_chaos(experiment)
        
        self._stats["experiments_run"] += 1
        
        return {
            "started": True,
            "experiment_id": experiment_id,
            "targets": experiment.targets,
        }
    
    def _apply_chaos(
        self,
        experiment: ChaosExperiment,
    ) -> None:
        """Apply chaos to targets."""
        for target in experiment.targets:
            if target not in self._nodes:
                continue
            
            node = self._nodes[target]
            
            if experiment.chaos_type == ChaosType.LATENCY:
                factor = experiment.parameters.get("factor", 10)
                node["latency_modifier"] = factor
            
            elif experiment.chaos_type == ChaosType.EXCEPTION:
                rate = experiment.parameters.get("rate", 0.5)
                node["error_rate"] = rate
            
            elif experiment.chaos_type == ChaosType.BLACKHOLE:
                node["healthy"] = False
            
            elif experiment.chaos_type == ChaosType.RESOURCE_EXHAUSTION:
                node["resource_exhausted"] = True
        
        # Execute hooks
        for hook in self._hooks.get(experiment.chaos_type, []):
            hook(experiment)
    
    def stop_experiment(
        self,
        experiment_id: str,
    ) -> ExperimentResult:
        """Stop chaos experiment and get results."""
        experiment = self._experiments.get(experiment_id)
        if not experiment:
            return ExperimentResult(
                experiment_id=experiment_id,
                success=False,
                hypothesis_validated=False,
                observations=["Experiment not found"],
                metrics={},
            )
        
        experiment.ended_at = datetime.now()
        
        if experiment_id in self._active_experiments:
            self._active_experiments.remove(experiment_id)
        
        # Revert chaos
        self._revert_chaos(experiment)
        
        # Analyze results
        result = self._analyze_experiment(experiment)
        self._results[experiment_id] = result
        
        if result.success:
            self._stats["experiments_successful"] += 1
        
        if result.hypothesis_validated:
            self._stats["hypotheses_validated"] += 1
        
        return result
    
    def _revert_chaos(
        self,
        experiment: ChaosExperiment,
    ) -> None:
        """Revert chaos effects."""
        for target in experiment.targets:
            if target not in self._nodes:
                continue
            
            node = self._nodes[target]
            
            node["latency_modifier"] = 1.0
            node["error_rate"] = 0.0
            node["healthy"] = True
            node.pop("resource_exhausted", None)
    
    def _analyze_experiment(
        self,
        experiment: ChaosExperiment,
    ) -> ExperimentResult:
        """Analyze experiment results."""
        observations = []
        metrics = {}
        
        # Collect observations
        affected_count = 0
        for target in experiment.targets:
            if target in self._nodes:
                affected_count += 1
                observations.append(f"Chaos applied to {target}")
        
        metrics["affected_nodes"] = affected_count
        metrics["duration_seconds"] = (
            (experiment.ended_at - experiment.started_at).total_seconds()
            if experiment.ended_at and experiment.started_at
            else 0
        )
        
        # Simulate hypothesis validation
        hypothesis_validated = random.random() > 0.3
        
        if hypothesis_validated:
            observations.append("System exhibited expected resilience")
        else:
            observations.append("System showed unexpected behavior")
        
        return ExperimentResult(
            experiment_id=experiment.id,
            success=True,
            hypothesis_validated=hypothesis_validated,
            observations=observations,
            metrics=metrics,
        )
    
    def register_hook(
        self,
        chaos_type: ChaosType,
        hook: Callable[[ChaosExperiment], None],
    ) -> None:
        """Register chaos hook."""
        self._hooks[chaos_type].append(hook)
    
    def simulate_request(
        self,
        source: str,
        target: str,
    ) -> Dict[str, Any]:
        """Simulate request under chaos conditions."""
        if target not in self._nodes:
            return {"success": False, "reason": "unknown_target"}
        
        node = self._nodes[target]
        
        # Check if healthy
        if not node["healthy"]:
            return {"success": False, "reason": "blackholed"}
        
        # Check error rate
        if random.random() < node["error_rate"]:
            return {"success": False, "reason": "chaos_exception"}
        
        # Calculate latency
        base_latency = 10.0
        actual_latency = base_latency * node["latency_modifier"]
        
        return {
            "success": True,
            "latency_ms": actual_latency,
        }
    
    def get_experiment(
        self,
        experiment_id: str,
    ) -> Optional[ChaosExperiment]:
        """Get experiment."""
        return self._experiments.get(experiment_id)
    
    def get_result(
        self,
        experiment_id: str,
    ) -> Optional[ExperimentResult]:
        """Get experiment result."""
        return self._results.get(experiment_id)
    
    def get_active_experiments(self) -> List[ChaosExperiment]:
        """Get active experiments."""
        return [self._experiments[e] for e in self._active_experiments]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get simulator statistics."""
        return {
            "nodes": len(self._nodes),
            "experiments": len(self._experiments),
            "active": len(self._active_experiments),
            **self._stats,
        }
