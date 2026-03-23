# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Knowledge Growth Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Set
import uuid


class GrowthPattern(str, Enum):
    """Patterns of knowledge growth."""
    ACCRETION = "accretion"        # Adding new knowledge
    TUNING = "tuning"              # Refining existing
    RESTRUCTURING = "restructuring"  # Reorganizing structure
    CONSOLIDATION = "consolidation"  # Merging related
    PRUNING = "pruning"            # Removing obsolete


class KnowledgeState(str, Enum):
    """States of knowledge."""
    NASCENT = "nascent"            # Just learned
    DEVELOPING = "developing"      # Being reinforced
    ESTABLISHED = "established"    # Well-known
    CORE = "core"                  # Fundamental
    DEPRECATED = "deprecated"      # Outdated


@dataclass
class KnowledgeNode:
    """A node in the knowledge graph."""
    node_id: str
    concept: str
    content: Any
    state: KnowledgeState
    confidence: float
    connections: Set[str]  # Connected node IDs
    access_count: int = 0
    last_accessed: datetime = field(default_factory=datetime.now)
    created: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GrowthEvent:
    """A knowledge growth event."""
    event_id: str
    pattern: GrowthPattern
    affected_nodes: List[str]
    description: str
    timestamp: datetime = field(default_factory=datetime.now)


class KnowledgeGrowth:
    """
    Engine for managing knowledge growth.
    
    Handles:
    - Knowledge acquisition
    - Knowledge refinement
    - Knowledge organization
    - Knowledge consolidation
    """
    
    def __init__(self):
        self._nodes: Dict[str, KnowledgeNode] = {}
        self._events: List[GrowthEvent] = []
        self._confidence_threshold = 0.8
        self._consolidation_threshold = 0.7
    
    def acquire(
        self,
        concept: str,
        content: Any,
        confidence: float = 0.5,
        connections: Optional[Set[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> KnowledgeNode:
        """Acquire new knowledge."""
        node = KnowledgeNode(
            node_id=str(uuid.uuid4()),
            concept=concept,
            content=content,
            state=KnowledgeState.NASCENT,
            confidence=confidence,
            connections=connections or set(),
            metadata=metadata or {},
        )
        
        self._nodes[node.node_id] = node
        
        # Record growth event
        self._record_event(
            GrowthPattern.ACCRETION,
            [node.node_id],
            f"Acquired new knowledge: {concept}",
        )
        
        return node
    
    def reinforce(
        self,
        node_id: str,
        boost: float = 0.1,
    ) -> Optional[KnowledgeNode]:
        """Reinforce existing knowledge."""
        if node_id not in self._nodes:
            return None
        
        node = self._nodes[node_id]
        node.confidence = min(1.0, node.confidence + boost)
        node.access_count += 1
        node.last_accessed = datetime.now()
        
        # Update state based on confidence
        self._update_state(node)
        
        self._record_event(
            GrowthPattern.TUNING,
            [node_id],
            f"Reinforced knowledge: {node.concept}",
        )
        
        return node
    
    def _update_state(self, node: KnowledgeNode) -> None:
        """Update knowledge state based on confidence and access."""
        if node.confidence >= 0.95 and node.access_count >= 20:
            node.state = KnowledgeState.CORE
        elif node.confidence >= self._confidence_threshold:
            node.state = KnowledgeState.ESTABLISHED
        elif node.confidence >= 0.5:
            node.state = KnowledgeState.DEVELOPING
        else:
            node.state = KnowledgeState.NASCENT
    
    def connect(
        self,
        node_id_a: str,
        node_id_b: str,
    ) -> bool:
        """Connect two knowledge nodes."""
        if node_id_a not in self._nodes or node_id_b not in self._nodes:
            return False
        
        self._nodes[node_id_a].connections.add(node_id_b)
        self._nodes[node_id_b].connections.add(node_id_a)
        
        self._record_event(
            GrowthPattern.RESTRUCTURING,
            [node_id_a, node_id_b],
            f"Connected knowledge nodes",
        )
        
        return True
    
    def consolidate(
        self,
        node_ids: List[str],
        new_concept: str,
    ) -> Optional[KnowledgeNode]:
        """Consolidate multiple knowledge nodes into one."""
        nodes = [self._nodes.get(nid) for nid in node_ids if nid in self._nodes]
        
        if len(nodes) < 2:
            return None
        
        # Merge content
        merged_content = {
            "consolidated_from": [n.concept for n in nodes],
            "contents": [n.content for n in nodes],
        }
        
        # Average confidence
        avg_confidence = sum(n.confidence for n in nodes) / len(nodes)
        
        # Merge connections
        all_connections: Set[str] = set()
        for n in nodes:
            all_connections.update(n.connections)
        # Remove self-references
        all_connections -= set(node_ids)
        
        # Create consolidated node
        consolidated = self.acquire(
            concept=new_concept,
            content=merged_content,
            confidence=avg_confidence,
            connections=all_connections,
        )
        
        # Mark old nodes as deprecated
        for n in nodes:
            n.state = KnowledgeState.DEPRECATED
        
        self._record_event(
            GrowthPattern.CONSOLIDATION,
            node_ids + [consolidated.node_id],
            f"Consolidated {len(nodes)} nodes into: {new_concept}",
        )
        
        return consolidated
    
    def prune(
        self,
        node_id: str,
    ) -> bool:
        """Prune (deprecate) a knowledge node."""
        if node_id not in self._nodes:
            return False
        
        node = self._nodes[node_id]
        node.state = KnowledgeState.DEPRECATED
        
        self._record_event(
            GrowthPattern.PRUNING,
            [node_id],
            f"Pruned knowledge: {node.concept}",
        )
        
        return True
    
    def prune_weak(self, threshold: float = 0.2) -> List[str]:
        """Prune all weak knowledge below threshold."""
        pruned = []
        
        for node in self._nodes.values():
            if node.confidence < threshold and node.state != KnowledgeState.DEPRECATED:
                node.state = KnowledgeState.DEPRECATED
                pruned.append(node.node_id)
        
        if pruned:
            self._record_event(
                GrowthPattern.PRUNING,
                pruned,
                f"Bulk pruned {len(pruned)} weak knowledge nodes",
            )
        
        return pruned
    
    def _record_event(
        self,
        pattern: GrowthPattern,
        affected_nodes: List[str],
        description: str,
    ) -> GrowthEvent:
        """Record a growth event."""
        event = GrowthEvent(
            event_id=str(uuid.uuid4()),
            pattern=pattern,
            affected_nodes=affected_nodes,
            description=description,
        )
        self._events.append(event)
        return event
    
    def search(
        self,
        query: str,
        max_results: int = 10,
    ) -> List[KnowledgeNode]:
        """Search knowledge by concept."""
        matches = []
        
        for node in self._nodes.values():
            if node.state != KnowledgeState.DEPRECATED:
                if query.lower() in node.concept.lower():
                    matches.append(node)
        
        # Sort by confidence
        matches.sort(key=lambda n: n.confidence, reverse=True)
        return matches[:max_results]
    
    def get_connected(
        self,
        node_id: str,
        depth: int = 1,
    ) -> List[KnowledgeNode]:
        """Get connected knowledge nodes."""
        if node_id not in self._nodes:
            return []
        
        visited: Set[str] = set()
        to_visit = [node_id]
        result = []
        
        for _ in range(depth):
            next_level = []
            for nid in to_visit:
                if nid in visited:
                    continue
                visited.add(nid)
                
                if nid in self._nodes:
                    node = self._nodes[nid]
                    if nid != node_id:  # Don't include the starting node
                        result.append(node)
                    next_level.extend(node.connections)
            
            to_visit = next_level
        
        return result
    
    def get_core_knowledge(self) -> List[KnowledgeNode]:
        """Get all core knowledge nodes."""
        return [
            n for n in self._nodes.values()
            if n.state == KnowledgeState.CORE
        ]
    
    def get_recent_events(self, count: int = 10) -> List[GrowthEvent]:
        """Get recent growth events."""
        return self._events[-count:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get knowledge growth statistics."""
        by_state = {}
        by_pattern = {}
        total_confidence = 0.0
        total_connections = 0
        
        for node in self._nodes.values():
            by_state[node.state.value] = by_state.get(node.state.value, 0) + 1
            total_confidence += node.confidence
            total_connections += len(node.connections)
        
        for event in self._events:
            by_pattern[event.pattern.value] = by_pattern.get(event.pattern.value, 0) + 1
        
        active_nodes = [n for n in self._nodes.values() if n.state != KnowledgeState.DEPRECATED]
        
        return {
            "total_nodes": len(self._nodes),
            "active_nodes": len(active_nodes),
            "total_events": len(self._events),
            "by_state": by_state,
            "by_pattern": by_pattern,
            "avg_confidence": total_confidence / len(self._nodes) if self._nodes else 0.0,
            "total_connections": total_connections // 2,  # Each connection counted twice
        }
