# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Society Simulator
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class SimulationPhase(str, Enum):
    """Phases of simulation."""
    SETUP = "setup"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"


class EventType(str, Enum):
    """Types of simulation events."""
    AGENT_JOINED = "agent_joined"
    AGENT_LEFT = "agent_left"
    TASK_ASSIGNED = "task_assigned"
    TASK_COMPLETED = "task_completed"
    CONFLICT_DETECTED = "conflict_detected"
    CONFLICT_RESOLVED = "conflict_resolved"
    CONSENSUS_REACHED = "consensus_reached"
    DELEGATION_OCCURRED = "delegation_occurred"
    ESCALATION_OCCURRED = "escalation_occurred"
    PENALTY_APPLIED = "penalty_applied"
    REWARD_GRANTED = "reward_granted"


@dataclass
class SimulationEvent:
    """A simulation event."""
    event_id: str
    event_type: EventType
    tick: int
    agent_ids: List[str]
    data: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class SimulationState:
    """State of the simulation."""
    state_id: str
    tick: int
    phase: SimulationPhase
    agents: Dict[str, Dict[str, Any]]
    metrics: Dict[str, float]
    events: List[SimulationEvent]
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class SimulationConfig:
    """Configuration for simulation."""
    name: str
    max_ticks: int
    tick_duration_ms: int
    initial_agents: int
    random_seed: Optional[int] = None
    event_probability: float = 0.1
    parameters: Dict[str, Any] = field(default_factory=dict)


class SocietySimulator:
    """
    Society simulation engine.
    
    Provides:
    - Agent society simulation
    - Event generation
    - Metrics tracking
    """
    
    def __init__(self, config: Optional[SimulationConfig] = None):
        self._config = config or SimulationConfig(
            name="default",
            max_ticks=1000,
            tick_duration_ms=100,
            initial_agents=10,
        )
        self._current_tick = 0
        self._phase = SimulationPhase.SETUP
        self._agents: Dict[str, Dict[str, Any]] = {}
        self._events: List[SimulationEvent] = []
        self._metrics: Dict[str, List[float]] = {}
        self._event_handlers: Dict[EventType, List[Callable]] = {}
    
    def configure(self, config: SimulationConfig) -> None:
        """Update configuration."""
        self._config = config
    
    def register_event_handler(
        self,
        event_type: EventType,
        handler: Callable[[SimulationEvent], None],
    ) -> None:
        """Register an event handler."""
        if event_type not in self._event_handlers:
            self._event_handlers[event_type] = []
        self._event_handlers[event_type].append(handler)
    
    def add_agent(
        self,
        agent_id: str,
        properties: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Add an agent to simulation."""
        self._agents[agent_id] = {
            "id": agent_id,
            "joined_tick": self._current_tick,
            "status": "active",
            "properties": properties or {},
            "tasks_completed": 0,
            "conflicts": 0,
            "reputation": 0.5,
        }
        
        self._emit_event(EventType.AGENT_JOINED, [agent_id], {})
    
    def remove_agent(self, agent_id: str) -> bool:
        """Remove an agent from simulation."""
        if agent_id not in self._agents:
            return False
        
        self._agents[agent_id]["status"] = "left"
        self._emit_event(EventType.AGENT_LEFT, [agent_id], {})
        
        return True
    
    def _emit_event(
        self,
        event_type: EventType,
        agent_ids: List[str],
        data: Dict[str, Any],
    ) -> SimulationEvent:
        """Emit a simulation event."""
        event = SimulationEvent(
            event_id=str(uuid.uuid4()),
            event_type=event_type,
            tick=self._current_tick,
            agent_ids=agent_ids,
            data=data,
        )
        
        self._events.append(event)
        
        # Call handlers
        for handler in self._event_handlers.get(event_type, []):
            try:
                handler(event)
            except Exception:
                pass
        
        return event
    
    def start(self) -> None:
        """Start the simulation."""
        self._phase = SimulationPhase.RUNNING
        
        # Initialize agents
        for i in range(self._config.initial_agents):
            self.add_agent(f"agent_{i}")
    
    def pause(self) -> None:
        """Pause the simulation."""
        if self._phase == SimulationPhase.RUNNING:
            self._phase = SimulationPhase.PAUSED
    
    def resume(self) -> None:
        """Resume the simulation."""
        if self._phase == SimulationPhase.PAUSED:
            self._phase = SimulationPhase.RUNNING
    
    def tick(self) -> SimulationState:
        """Advance simulation by one tick."""
        if self._phase != SimulationPhase.RUNNING:
            return self.get_state()
        
        self._current_tick += 1
        
        # Generate random events
        import random
        
        if random.random() < self._config.event_probability:
            self._generate_random_event()
        
        # Update metrics
        self._update_metrics()
        
        # Check completion
        if self._current_tick >= self._config.max_ticks:
            self._phase = SimulationPhase.COMPLETED
        
        return self.get_state()
    
    def _generate_random_event(self) -> None:
        """Generate a random simulation event."""
        import random
        
        active_agents = [
            aid for aid, a in self._agents.items()
            if a["status"] == "active"
        ]
        
        if not active_agents:
            return
        
        event_types = [
            EventType.TASK_ASSIGNED,
            EventType.TASK_COMPLETED,
            EventType.CONFLICT_DETECTED,
            EventType.DELEGATION_OCCURRED,
        ]
        
        event_type = random.choice(event_types)
        agent_id = random.choice(active_agents)
        
        if event_type == EventType.TASK_COMPLETED:
            self._agents[agent_id]["tasks_completed"] += 1
        elif event_type == EventType.CONFLICT_DETECTED:
            self._agents[agent_id]["conflicts"] += 1
        
        self._emit_event(event_type, [agent_id], {})
    
    def _update_metrics(self) -> None:
        """Update simulation metrics."""
        active = sum(1 for a in self._agents.values() if a["status"] == "active")
        total_tasks = sum(a["tasks_completed"] for a in self._agents.values())
        total_conflicts = sum(a["conflicts"] for a in self._agents.values())
        avg_reputation = sum(a["reputation"] for a in self._agents.values()) / len(self._agents) if self._agents else 0
        
        for metric, value in [
            ("active_agents", float(active)),
            ("total_tasks", float(total_tasks)),
            ("total_conflicts", float(total_conflicts)),
            ("avg_reputation", avg_reputation),
        ]:
            if metric not in self._metrics:
                self._metrics[metric] = []
            self._metrics[metric].append(value)
    
    def get_state(self) -> SimulationState:
        """Get current simulation state."""
        current_metrics = {
            k: v[-1] if v else 0 for k, v in self._metrics.items()
        }
        
        return SimulationState(
            state_id=str(uuid.uuid4()),
            tick=self._current_tick,
            phase=self._phase,
            agents=dict(self._agents),
            metrics=current_metrics,
            events=self._events[-100:],  # Last 100 events
        )
    
    def run(self, ticks: Optional[int] = None) -> SimulationState:
        """Run simulation for specified ticks."""
        if self._phase == SimulationPhase.SETUP:
            self.start()
        
        ticks = ticks or self._config.max_ticks
        
        for _ in range(ticks):
            if self._phase != SimulationPhase.RUNNING:
                break
            self.tick()
        
        return self.get_state()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get simulation statistics."""
        return {
            "name": self._config.name,
            "current_tick": self._current_tick,
            "max_ticks": self._config.max_ticks,
            "phase": self._phase.value,
            "total_agents": len(self._agents),
            "active_agents": sum(1 for a in self._agents.values() if a["status"] == "active"),
            "total_events": len(self._events),
            "metrics": {k: v[-1] if v else 0 for k, v in self._metrics.items()},
        }
