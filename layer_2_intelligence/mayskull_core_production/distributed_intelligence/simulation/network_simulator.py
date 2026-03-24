# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Network Simulator
# ═══════════════════════════════════════════════════════════════════════════════

"""
Network simulator.

Simulates distributed intelligence networks.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
import random


class SimulationState(Enum):
    """Simulation states."""
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"


class NetworkEvent(Enum):
    """Network events."""
    NODE_JOIN = "node_join"
    NODE_LEAVE = "node_leave"
    MESSAGE_SENT = "message_sent"
    MESSAGE_RECEIVED = "message_received"
    LATENCY_SPIKE = "latency_spike"
    PACKET_LOSS = "packet_loss"


@dataclass
class SimulatedNode:
    """Simulated network node."""
    id: str
    capabilities: List[str]
    latency_ms: float = 10.0
    packet_loss_rate: float = 0.0
    is_online: bool = True


@dataclass
class SimulationEvent:
    """Simulation event."""
    id: str
    type: NetworkEvent
    source: str
    target: Optional[str]
    data: Dict[str, Any]
    tick: int
    timestamp: datetime = field(default_factory=datetime.now)


class NetworkSimulator:
    """
    Network simulator.
    
    Simulates distributed networks.
    """
    
    def __init__(self, seed: Optional[int] = None):
        if seed:
            random.seed(seed)
        
        self._nodes: Dict[str, SimulatedNode] = {}
        self._connections: Dict[str, List[str]] = {}
        self._events: List[SimulationEvent] = []
        
        # Simulation state
        self._state = SimulationState.IDLE
        self._tick = 0
        
        # Network parameters
        self._base_latency = 10.0
        self._jitter = 5.0
        self._global_packet_loss = 0.01
        
        # Statistics
        self._stats = {
            "nodes_added": 0,
            "messages_simulated": 0,
            "events_generated": 0,
        }
    
    def add_node(
        self,
        node_id: str,
        capabilities: List[str],
        latency_ms: float = 10.0,
    ) -> SimulatedNode:
        """Add node to simulation."""
        node = SimulatedNode(
            id=node_id,
            capabilities=capabilities,
            latency_ms=latency_ms,
        )
        
        self._nodes[node_id] = node
        self._connections[node_id] = []
        self._stats["nodes_added"] += 1
        
        self._generate_event(
            NetworkEvent.NODE_JOIN,
            node_id,
            None,
            {"capabilities": capabilities},
        )
        
        return node
    
    def connect_nodes(
        self,
        node_a: str,
        node_b: str,
    ) -> bool:
        """Connect two nodes."""
        if node_a not in self._nodes or node_b not in self._nodes:
            return False
        
        if node_b not in self._connections[node_a]:
            self._connections[node_a].append(node_b)
        
        if node_a not in self._connections[node_b]:
            self._connections[node_b].append(node_a)
        
        return True
    
    def simulate_message(
        self,
        source: str,
        target: str,
        payload: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Simulate message transmission."""
        if source not in self._nodes or target not in self._nodes:
            return {"delivered": False, "reason": "node_not_found"}
        
        source_node = self._nodes[source]
        target_node = self._nodes[target]
        
        # Check online status
        if not source_node.is_online or not target_node.is_online:
            return {"delivered": False, "reason": "node_offline"}
        
        # Calculate latency
        latency = self._calculate_latency(source_node, target_node)
        
        # Check packet loss
        combined_loss = self._global_packet_loss + source_node.packet_loss_rate + target_node.packet_loss_rate
        if random.random() < combined_loss:
            self._generate_event(
                NetworkEvent.PACKET_LOSS,
                source,
                target,
                {"payload_size": len(str(payload))},
            )
            return {"delivered": False, "reason": "packet_loss"}
        
        # Generate events
        self._generate_event(
            NetworkEvent.MESSAGE_SENT,
            source,
            target,
            {"payload": payload},
        )
        
        self._stats["messages_simulated"] += 1
        
        return {
            "delivered": True,
            "latency_ms": latency,
            "tick": self._tick,
        }
    
    def _calculate_latency(
        self,
        source: SimulatedNode,
        target: SimulatedNode,
    ) -> float:
        """Calculate message latency."""
        base = (source.latency_ms + target.latency_ms) / 2
        jitter = random.uniform(-self._jitter, self._jitter)
        return max(1.0, base + jitter)
    
    def _generate_event(
        self,
        event_type: NetworkEvent,
        source: str,
        target: Optional[str],
        data: Dict[str, Any],
    ) -> SimulationEvent:
        """Generate simulation event."""
        event = SimulationEvent(
            id=f"evt-{len(self._events):06d}",
            type=event_type,
            source=source,
            target=target,
            data=data,
            tick=self._tick,
        )
        
        self._events.append(event)
        self._stats["events_generated"] += 1
        
        return event
    
    def tick(self) -> int:
        """Advance simulation by one tick."""
        if self._state != SimulationState.RUNNING:
            return self._tick
        
        self._tick += 1
        
        # Simulate random events
        for node_id, node in self._nodes.items():
            if random.random() < 0.01:  # 1% chance of latency spike
                self._generate_event(
                    NetworkEvent.LATENCY_SPIKE,
                    node_id,
                    None,
                    {"original_latency": node.latency_ms},
                )
        
        return self._tick
    
    def run(
        self,
        ticks: int,
    ) -> Dict[str, Any]:
        """Run simulation for N ticks."""
        self._state = SimulationState.RUNNING
        
        start_tick = self._tick
        
        for _ in range(ticks):
            self.tick()
        
        return {
            "ticks_run": self._tick - start_tick,
            "events_generated": len([e for e in self._events if e.tick >= start_tick]),
        }
    
    def pause(self) -> None:
        """Pause simulation."""
        self._state = SimulationState.PAUSED
    
    def resume(self) -> None:
        """Resume simulation."""
        self._state = SimulationState.RUNNING
    
    def set_node_offline(
        self,
        node_id: str,
    ) -> bool:
        """Set node offline."""
        if node_id not in self._nodes:
            return False
        
        self._nodes[node_id].is_online = False
        
        self._generate_event(
            NetworkEvent.NODE_LEAVE,
            node_id,
            None,
            {"reason": "offline"},
        )
        
        return True
    
    def set_node_online(
        self,
        node_id: str,
    ) -> bool:
        """Set node online."""
        if node_id not in self._nodes:
            return False
        
        self._nodes[node_id].is_online = True
        
        self._generate_event(
            NetworkEvent.NODE_JOIN,
            node_id,
            None,
            {"reason": "online"},
        )
        
        return True
    
    def get_events(
        self,
        since_tick: int = 0,
    ) -> List[SimulationEvent]:
        """Get events since tick."""
        return [e for e in self._events if e.tick >= since_tick]
    
    def get_node(
        self,
        node_id: str,
    ) -> Optional[SimulatedNode]:
        """Get simulated node."""
        return self._nodes.get(node_id)
    
    def get_topology(self) -> Dict[str, List[str]]:
        """Get network topology."""
        return self._connections.copy()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get simulation statistics."""
        return {
            "state": self._state.value,
            "tick": self._tick,
            "nodes": len(self._nodes),
            "connections": sum(len(c) for c in self._connections.values()) // 2,
            "events": len(self._events),
            **self._stats,
        }
