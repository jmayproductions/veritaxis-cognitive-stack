# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Evolution Bridge
# ═══════════════════════════════════════════════════════════════════════════════

"""
Evolution bridge.

Integrates with S_TIER_SELF_EVOLUTION.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class EvolutionComponent(Enum):
    """Evolution components."""
    GENETIC = "genetic"
    NEURAL = "neural"
    BEHAVIORAL = "behavioral"
    ARCHITECTURAL = "architectural"
    EMERGENT = "emergent"


class EvolutionSignal(Enum):
    """Evolution signals."""
    MUTATE = "mutate"
    CROSSOVER = "crossover"
    SELECT = "select"
    ADAPT = "adapt"
    STABILIZE = "stabilize"


@dataclass
class EvolutionEvent:
    """Evolution event."""
    id: str
    signal: EvolutionSignal
    component: EvolutionComponent
    data: Dict[str, Any]
    fitness: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)


class EvolutionBridge:
    """
    Evolution bridge.
    
    Connects to self-evolution systems.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._events: List[EvolutionEvent] = []
        
        # Evolution state
        self._current_generation = 0
        self._fitness_scores: Dict[str, float] = {}
        self._active_mutations: List[str] = []
        
        # Statistics
        self._stats = {
            "mutations_applied": 0,
            "crossovers_performed": 0,
            "adaptations": 0,
        }
    
    def request_mutation(
        self,
        component: EvolutionComponent,
        parameters: Dict[str, Any],
    ) -> EvolutionEvent:
        """Request mutation from evolution system."""
        event = EvolutionEvent(
            id=f"evo-{len(self._events):06d}",
            signal=EvolutionSignal.MUTATE,
            component=component,
            data={
                "parameters": parameters,
                "node_id": self._node_id,
            },
        )
        
        self._events.append(event)
        self._active_mutations.append(event.id)
        self._stats["mutations_applied"] += 1
        
        return event
    
    def request_crossover(
        self,
        source_nodes: List[str],
        target_component: EvolutionComponent,
    ) -> EvolutionEvent:
        """Request crossover between nodes."""
        event = EvolutionEvent(
            id=f"evo-{len(self._events):06d}",
            signal=EvolutionSignal.CROSSOVER,
            component=target_component,
            data={
                "source_nodes": source_nodes,
                "requesting_node": self._node_id,
            },
        )
        
        self._events.append(event)
        self._stats["crossovers_performed"] += 1
        
        return event
    
    def report_fitness(
        self,
        node_id: str,
        fitness: float,
        metrics: Optional[Dict[str, float]] = None,
    ) -> Dict[str, Any]:
        """Report fitness score."""
        self._fitness_scores[node_id] = fitness
        
        event = EvolutionEvent(
            id=f"evo-{len(self._events):06d}",
            signal=EvolutionSignal.SELECT,
            component=EvolutionComponent.GENETIC,
            data={
                "node_id": node_id,
                "metrics": metrics or {},
            },
            fitness=fitness,
        )
        
        self._events.append(event)
        
        return {
            "reported": True,
            "fitness": fitness,
        }
    
    def trigger_adaptation(
        self,
        component: EvolutionComponent,
        trigger: str,
        context: Dict[str, Any],
    ) -> EvolutionEvent:
        """Trigger adaptation."""
        event = EvolutionEvent(
            id=f"evo-{len(self._events):06d}",
            signal=EvolutionSignal.ADAPT,
            component=component,
            data={
                "trigger": trigger,
                "context": context,
                "node_id": self._node_id,
            },
        )
        
        self._events.append(event)
        self._stats["adaptations"] += 1
        
        return event
    
    def request_stabilization(
        self,
        component: EvolutionComponent,
    ) -> EvolutionEvent:
        """Request evolution stabilization."""
        event = EvolutionEvent(
            id=f"evo-{len(self._events):06d}",
            signal=EvolutionSignal.STABILIZE,
            component=component,
            data={"node_id": self._node_id},
        )
        
        self._events.append(event)
        
        return event
    
    def advance_generation(self) -> Dict[str, Any]:
        """Advance to next generation."""
        self._current_generation += 1
        self._active_mutations.clear()
        
        return {
            "generation": self._current_generation,
            "fitness_scores": self._fitness_scores.copy(),
        }
    
    def receive_evolution_signal(
        self,
        signal_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Receive evolution signal."""
        signal = EvolutionSignal(signal_data.get("signal", "adapt"))
        component = EvolutionComponent(signal_data.get("component", "behavioral"))
        
        event = EvolutionEvent(
            id=signal_data.get("id", f"evo-{len(self._events):06d}"),
            signal=signal,
            component=component,
            data=signal_data.get("data", {}),
            fitness=signal_data.get("fitness", 0.0),
        )
        
        self._events.append(event)
        
        return {
            "received": True,
            "signal": signal.value,
        }
    
    def get_fitness(
        self,
        node_id: str,
    ) -> float:
        """Get fitness score for node."""
        return self._fitness_scores.get(node_id, 0.0)
    
    def get_top_performers(
        self,
        n: int = 10,
    ) -> List[tuple]:
        """Get top performing nodes."""
        sorted_scores = sorted(
            self._fitness_scores.items(),
            key=lambda x: x[1],
            reverse=True,
        )
        return sorted_scores[:n]
    
    def get_events(
        self,
        signal: Optional[EvolutionSignal] = None,
    ) -> List[EvolutionEvent]:
        """Get evolution events."""
        if signal:
            return [e for e in self._events if e.signal == signal]
        return self._events.copy()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get bridge statistics."""
        return {
            "node_id": self._node_id,
            "generation": self._current_generation,
            "active_mutations": len(self._active_mutations),
            "tracked_nodes": len(self._fitness_scores),
            **self._stats,
        }
