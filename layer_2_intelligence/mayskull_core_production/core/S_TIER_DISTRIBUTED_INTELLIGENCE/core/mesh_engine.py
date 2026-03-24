# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Mesh Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Mesh intelligence engine.

Manages mesh topology for distributed cognition.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Callable


class MeshTopology(Enum):
    """Mesh topology types."""
    FULL = "full"
    PARTIAL = "partial"
    STAR = "star"
    RING = "ring"
    TREE = "tree"
    HYBRID = "hybrid"


class SignalType(Enum):
    """Types of mesh signals."""
    BROADCAST = "broadcast"
    MULTICAST = "multicast"
    UNICAST = "unicast"
    GOSSIP = "gossip"


@dataclass
class MeshSignal:
    """Signal propagated through mesh."""
    id: str
    signal_type: SignalType
    origin: str
    payload: Dict[str, Any]
    ttl: int = 5
    hops: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)


class MeshEngine:
    """
    Mesh intelligence engine.
    
    Manages mesh topology and signal propagation.
    """
    
    def __init__(self, node_id: str = "primary"):
        self._node_id = node_id
        self._topology = MeshTopology.PARTIAL
        
        self._neighbors: Set[str] = set()
        self._connections: Dict[str, Dict[str, Any]] = {}
        self._signal_handlers: Dict[str, List[Callable]] = {}
        self._seen_signals: Set[str] = set()
        
        # Mesh metrics
        self._metrics = {
            "signals_sent": 0,
            "signals_received": 0,
            "signals_propagated": 0,
            "signals_dropped": 0,
        }
    
    @property
    def node_id(self) -> str:
        """Get local node ID."""
        return self._node_id
    
    @property
    def topology(self) -> MeshTopology:
        """Get mesh topology."""
        return self._topology
    
    def add_neighbor(
        self,
        neighbor_id: str,
        connection_info: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Add mesh neighbor."""
        if neighbor_id in self._neighbors:
            return {"added": False, "reason": "already_neighbor"}
        
        self._neighbors.add(neighbor_id)
        self._connections[neighbor_id] = connection_info or {}
        
        return {
            "added": True,
            "neighbor": neighbor_id,
            "total_neighbors": len(self._neighbors),
        }
    
    def remove_neighbor(self, neighbor_id: str) -> Dict[str, Any]:
        """Remove mesh neighbor."""
        if neighbor_id not in self._neighbors:
            return {"removed": False, "reason": "not_neighbor"}
        
        self._neighbors.remove(neighbor_id)
        self._connections.pop(neighbor_id, None)
        
        return {"removed": True, "neighbor": neighbor_id}
    
    def get_neighbors(self) -> Set[str]:
        """Get all neighbors."""
        return self._neighbors.copy()
    
    def create_signal(
        self,
        signal_type: SignalType,
        payload: Dict[str, Any],
        ttl: int = 5,
    ) -> MeshSignal:
        """Create mesh signal."""
        return MeshSignal(
            id=f"SIG-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            signal_type=signal_type,
            origin=self._node_id,
            payload=payload,
            ttl=ttl,
            hops=[self._node_id],
        )
    
    def propagate(
        self,
        signal: MeshSignal,
        targets: Optional[Set[str]] = None,
    ) -> Dict[str, Any]:
        """Propagate signal through mesh."""
        if signal.ttl <= 0:
            self._metrics["signals_dropped"] += 1
            return {"propagated": False, "reason": "ttl_expired"}
        
        if signal.id in self._seen_signals:
            return {"propagated": False, "reason": "already_seen"}
        
        self._seen_signals.add(signal.id)
        
        # Determine targets
        if targets is None:
            if signal.signal_type == SignalType.BROADCAST:
                targets = self._neighbors.copy()
            elif signal.signal_type == SignalType.GOSSIP:
                # Random subset
                import random
                targets = set(random.sample(
                    list(self._neighbors),
                    min(3, len(self._neighbors)),
                ))
            else:
                targets = self._neighbors.copy()
        
        # Exclude already visited
        targets = targets - set(signal.hops)
        
        if not targets:
            return {"propagated": False, "reason": "no_targets"}
        
        # Propagate
        signal.hops.append(self._node_id)
        signal.ttl -= 1
        
        self._metrics["signals_propagated"] += 1
        
        return {
            "propagated": True,
            "signal_id": signal.id,
            "targets": list(targets),
            "remaining_ttl": signal.ttl,
        }
    
    def broadcast(
        self,
        payload: Dict[str, Any],
        ttl: int = 5,
    ) -> MeshSignal:
        """Broadcast to all mesh nodes."""
        signal = self.create_signal(
            SignalType.BROADCAST,
            payload,
            ttl,
        )
        
        self.propagate(signal)
        self._metrics["signals_sent"] += 1
        
        return signal
    
    def gossip(
        self,
        payload: Dict[str, Any],
        ttl: int = 3,
    ) -> MeshSignal:
        """Gossip to random neighbors."""
        signal = self.create_signal(
            SignalType.GOSSIP,
            payload,
            ttl,
        )
        
        self.propagate(signal)
        self._metrics["signals_sent"] += 1
        
        return signal
    
    def receive(
        self,
        signal: MeshSignal,
    ) -> Dict[str, Any]:
        """Receive signal from mesh."""
        self._metrics["signals_received"] += 1
        
        if signal.id in self._seen_signals:
            return {"received": False, "reason": "duplicate"}
        
        self._seen_signals.add(signal.id)
        
        # Process handlers
        handlers = self._signal_handlers.get(signal.signal_type.value, [])
        for handler in handlers:
            try:
                handler(signal)
            except Exception:
                pass
        
        # Continue propagation if needed
        if signal.ttl > 0 and signal.signal_type in (
            SignalType.BROADCAST,
            SignalType.GOSSIP,
        ):
            self.propagate(signal)
        
        return {
            "received": True,
            "signal_id": signal.id,
            "from": signal.hops[-1] if signal.hops else signal.origin,
        }
    
    def register_handler(
        self,
        signal_type: str,
        handler: Callable,
    ) -> None:
        """Register signal handler."""
        if signal_type not in self._signal_handlers:
            self._signal_handlers[signal_type] = []
        self._signal_handlers[signal_type].append(handler)
    
    def set_topology(self, topology: MeshTopology) -> None:
        """Set mesh topology."""
        self._topology = topology
    
    def get_mesh_info(self) -> Dict[str, Any]:
        """Get mesh information."""
        return {
            "node_id": self._node_id,
            "topology": self._topology.value,
            "neighbors": len(self._neighbors),
            "seen_signals": len(self._seen_signals),
        }
    
    def clear_seen_signals(self) -> None:
        """Clear seen signals cache."""
        self._seen_signals.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get mesh statistics."""
        return {
            "node_id": self._node_id,
            "topology": self._topology.value,
            "neighbors": len(self._neighbors),
            **self._metrics,
        }
