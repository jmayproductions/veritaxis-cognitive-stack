"""
Conflict Resolution Integration Adapter

Wires conflict resolution capabilities into multi-agent systems
for handling inter-agent disputes, resource contention, and decision conflicts.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Protocol, Set, TypeVar
import asyncio
import logging

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class ConflictType(str, Enum):
    """Types of conflicts."""
    RESOURCE = "resource"           # Resource contention
    DECISION = "decision"           # Conflicting decisions
    PRIORITY = "priority"           # Priority disputes
    OUTPUT = "output"               # Conflicting outputs
    STATE = "state"                 # State inconsistency
    TEMPORAL = "temporal"           # Timing conflicts
    POLICY = "policy"               # Policy violations


class ResolutionMethod(str, Enum):
    """Methods for resolving conflicts."""
    PRIORITY = "priority"           # Higher priority wins
    TRUST = "trust"                 # Higher trust score wins
    VOTING = "voting"               # Democratic vote
    FIRST_COME = "first_come"       # First to claim wins
    HIERARCHICAL = "hierarchical"   # Hierarchy-based
    NEGOTIATION = "negotiation"     # Agents negotiate
    MEDIATION = "mediation"         # Third-party mediates
    RULE_BASED = "rule_based"       # Apply rules


class ConflictStatus(str, Enum):
    """Status of a conflict."""
    DETECTED = "detected"
    ANALYZING = "analyzing"
    RESOLVING = "resolving"
    RESOLVED = "resolved"
    ESCALATED = "escalated"
    DEADLOCK = "deadlock"


@dataclass
class Conflict:
    """A detected conflict."""
    conflict_id: str
    conflict_type: ConflictType
    agents: List[str]
    resource: Optional[str] = None
    description: str = ""
    priority: int = 0
    status: ConflictStatus = ConflictStatus.DETECTED
    detected_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Resolution:
    """A conflict resolution."""
    resolution_id: str
    conflict_id: str
    method: ResolutionMethod
    winner: Optional[str] = None
    losers: List[str] = field(default_factory=list)
    decision: str = ""
    rationale: str = ""
    resolved_at: datetime = field(default_factory=datetime.utcnow)
    compensations: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentClaim:
    """An agent's claim on a resource or decision."""
    agent_id: str
    claim_type: str  # "resource", "decision", etc.
    target: str
    priority: int
    timestamp: datetime = field(default_factory=datetime.utcnow)
    arguments: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ConflictConfig:
    """Configuration for conflict resolution."""
    default_method: ResolutionMethod = ResolutionMethod.PRIORITY
    enable_negotiation: bool = True
    max_negotiation_rounds: int = 5
    deadlock_timeout_seconds: float = 30.0
    escalation_enabled: bool = True
    require_rationale: bool = True
    log_all_conflicts: bool = True


# ═══════════════════════════════════════════════════════════════════════════════
# PROTOCOLS
# ═══════════════════════════════════════════════════════════════════════════════

class AgentProtocol(Protocol):
    """Protocol for agents."""
    @property
    def agent_id(self) -> str: ...


class MediatorProtocol(Protocol):
    """Protocol for mediators."""
    async def mediate(self, conflict: Conflict) -> Resolution: ...


# ═══════════════════════════════════════════════════════════════════════════════
# CONFLICT DETECTOR
# ═══════════════════════════════════════════════════════════════════════════════

class ConflictDetector:
    """
    Detects conflicts between agents.
    
    Monitors:
    - Resource claims
    - Decision outputs
    - State changes
    """
    
    def __init__(self):
        self._resource_claims: Dict[str, List[AgentClaim]] = {}  # resource -> claims
        self._decision_outputs: Dict[str, Dict[str, Any]] = {}   # topic -> agent outputs
        self._watchers: List[Callable[[Conflict], None]] = []
    
    def register_claim(self, claim: AgentClaim) -> Optional[Conflict]:
        """
        Register a resource claim and detect conflicts.
        
        Args:
            claim: The agent's claim
            
        Returns:
            Conflict if detected, None otherwise
        """
        import uuid
        
        target = claim.target
        
        if target not in self._resource_claims:
            self._resource_claims[target] = []
        
        existing = self._resource_claims[target]
        
        # Check for conflict with existing claims
        for existing_claim in existing:
            if existing_claim.agent_id != claim.agent_id:
                # Conflict detected
                conflict = Conflict(
                    conflict_id=f"conf_{uuid.uuid4().hex[:12]}",
                    conflict_type=ConflictType.RESOURCE,
                    agents=[existing_claim.agent_id, claim.agent_id],
                    resource=target,
                    description=f"Resource contention on '{target}'",
                )
                self._notify_watchers(conflict)
                return conflict
        
        self._resource_claims[target].append(claim)
        return None
    
    def register_output(
        self,
        topic: str,
        agent_id: str,
        output: Any,
    ) -> Optional[Conflict]:
        """
        Register a decision output and detect conflicts.
        
        Args:
            topic: The decision topic
            agent_id: The agent producing output
            output: The output/decision
            
        Returns:
            Conflict if outputs conflict, None otherwise
        """
        import uuid
        
        if topic not in self._decision_outputs:
            self._decision_outputs[topic] = {}
        
        outputs = self._decision_outputs[topic]
        
        # Check for conflicting outputs
        for other_agent, other_output in outputs.items():
            if other_agent != agent_id and self._outputs_conflict(output, other_output):
                conflict = Conflict(
                    conflict_id=f"conf_{uuid.uuid4().hex[:12]}",
                    conflict_type=ConflictType.DECISION,
                    agents=[other_agent, agent_id],
                    description=f"Conflicting decisions on '{topic}'",
                    metadata={"outputs": {other_agent: other_output, agent_id: output}},
                )
                self._notify_watchers(conflict)
                return conflict
        
        outputs[agent_id] = output
        return None
    
    def _outputs_conflict(self, output1: Any, output2: Any) -> bool:
        """Check if two outputs conflict."""
        # Simple inequality check - can be made more sophisticated
        if isinstance(output1, dict) and isinstance(output2, dict):
            # Check for contradicting keys
            common_keys = set(output1.keys()) & set(output2.keys())
            for key in common_keys:
                if output1[key] != output2[key]:
                    return True
            return False
        return output1 != output2
    
    def watch(self, callback: Callable[[Conflict], None]) -> None:
        """Register a conflict watcher."""
        self._watchers.append(callback)
    
    def _notify_watchers(self, conflict: Conflict) -> None:
        """Notify all watchers of a conflict."""
        for watcher in self._watchers:
            try:
                watcher(conflict)
            except Exception as e:
                logger.error(f"Watcher error: {e}")
    
    def clear_claims(self, resource: Optional[str] = None) -> None:
        """Clear resource claims."""
        if resource:
            self._resource_claims.pop(resource, None)
        else:
            self._resource_claims.clear()


# ═══════════════════════════════════════════════════════════════════════════════
# CONFLICT RESOLVER
# ═══════════════════════════════════════════════════════════════════════════════

class ConflictResolver:
    """
    Resolves conflicts between agents.
    
    Supports multiple resolution strategies:
    - Priority-based
    - Trust-based
    - Voting
    - Rule-based
    - Negotiation
    """
    
    def __init__(self, config: Optional[ConflictConfig] = None):
        self._config = config or ConflictConfig()
        self._priorities: Dict[str, int] = {}        # agent -> priority
        self._trust_scores: Dict[str, float] = {}    # agent -> trust
        self._hierarchy: Dict[str, int] = {}         # agent -> level
        self._rules: List[Callable[[Conflict], Optional[Resolution]]] = []
        self._resolutions: Dict[str, Resolution] = {}
    
    def set_priority(self, agent_id: str, priority: int) -> None:
        """Set agent priority."""
        self._priorities[agent_id] = priority
    
    def set_trust_score(self, agent_id: str, score: float) -> None:
        """Set agent trust score (0.0 - 1.0)."""
        self._trust_scores[agent_id] = max(0.0, min(1.0, score))
    
    def set_hierarchy_level(self, agent_id: str, level: int) -> None:
        """Set agent hierarchy level (lower = more authority)."""
        self._hierarchy[agent_id] = level
    
    def add_rule(self, rule: Callable[[Conflict], Optional[Resolution]]) -> None:
        """Add a resolution rule."""
        self._rules.append(rule)
    
    async def resolve(
        self,
        conflict: Conflict,
        method: Optional[ResolutionMethod] = None,
    ) -> Resolution:
        """
        Resolve a conflict.
        
        Args:
            conflict: The conflict to resolve
            method: Resolution method (uses default if not specified)
            
        Returns:
            Resolution decision
        """
        import uuid
        
        method = method or self._config.default_method
        conflict.status = ConflictStatus.RESOLVING
        
        resolution = Resolution(
            resolution_id=f"res_{uuid.uuid4().hex[:12]}",
            conflict_id=conflict.conflict_id,
            method=method,
        )
        
        if method == ResolutionMethod.PRIORITY:
            resolution = self._resolve_by_priority(conflict, resolution)
        elif method == ResolutionMethod.TRUST:
            resolution = self._resolve_by_trust(conflict, resolution)
        elif method == ResolutionMethod.HIERARCHICAL:
            resolution = self._resolve_by_hierarchy(conflict, resolution)
        elif method == ResolutionMethod.FIRST_COME:
            resolution = self._resolve_first_come(conflict, resolution)
        elif method == ResolutionMethod.RULE_BASED:
            resolution = self._resolve_by_rules(conflict, resolution)
        elif method == ResolutionMethod.VOTING:
            resolution = await self._resolve_by_voting(conflict, resolution)
        else:
            # Default to priority
            resolution = self._resolve_by_priority(conflict, resolution)
        
        conflict.status = ConflictStatus.RESOLVED
        self._resolutions[resolution.resolution_id] = resolution
        
        return resolution
    
    def _resolve_by_priority(
        self,
        conflict: Conflict,
        resolution: Resolution,
    ) -> Resolution:
        """Resolve by agent priority."""
        agents = conflict.agents
        priorities = [(a, self._priorities.get(a, 0)) for a in agents]
        priorities.sort(key=lambda x: x[1], reverse=True)
        
        winner = priorities[0][0]
        losers = [a for a, _ in priorities[1:]]
        
        resolution.winner = winner
        resolution.losers = losers
        resolution.decision = f"Agent {winner} wins by priority ({priorities[0][1]})"
        resolution.rationale = "Highest priority agent prevails"
        
        return resolution
    
    def _resolve_by_trust(
        self,
        conflict: Conflict,
        resolution: Resolution,
    ) -> Resolution:
        """Resolve by trust score."""
        agents = conflict.agents
        scores = [(a, self._trust_scores.get(a, 0.5)) for a in agents]
        scores.sort(key=lambda x: x[1], reverse=True)
        
        winner = scores[0][0]
        losers = [a for a, _ in scores[1:]]
        
        resolution.winner = winner
        resolution.losers = losers
        resolution.decision = f"Agent {winner} wins by trust score ({scores[0][1]:.2f})"
        resolution.rationale = "Highest trust score agent prevails"
        
        return resolution
    
    def _resolve_by_hierarchy(
        self,
        conflict: Conflict,
        resolution: Resolution,
    ) -> Resolution:
        """Resolve by hierarchy level."""
        agents = conflict.agents
        levels = [(a, self._hierarchy.get(a, 100)) for a in agents]
        levels.sort(key=lambda x: x[1])  # Lower level = more authority
        
        winner = levels[0][0]
        losers = [a for a, _ in levels[1:]]
        
        resolution.winner = winner
        resolution.losers = losers
        resolution.decision = f"Agent {winner} wins by hierarchy (level {levels[0][1]})"
        resolution.rationale = "Higher authority (lower level) agent prevails"
        
        return resolution
    
    def _resolve_first_come(
        self,
        conflict: Conflict,
        resolution: Resolution,
    ) -> Resolution:
        """First agent wins."""
        winner = conflict.agents[0]
        losers = conflict.agents[1:]
        
        resolution.winner = winner
        resolution.losers = losers
        resolution.decision = f"Agent {winner} wins (first to claim)"
        resolution.rationale = "First-come-first-served"
        
        return resolution
    
    def _resolve_by_rules(
        self,
        conflict: Conflict,
        resolution: Resolution,
    ) -> Resolution:
        """Apply rules to resolve."""
        for rule in self._rules:
            try:
                result = rule(conflict)
                if result:
                    return result
            except Exception as e:
                logger.warning(f"Rule failed: {e}")
        
        # Fallback to priority
        return self._resolve_by_priority(conflict, resolution)
    
    async def _resolve_by_voting(
        self,
        conflict: Conflict,
        resolution: Resolution,
    ) -> Resolution:
        """Resolve by voting (placeholder for agent voting)."""
        # In a real implementation, this would collect votes from agents
        # For now, fall back to priority
        return self._resolve_by_priority(conflict, resolution)
    
    def get_resolution(self, resolution_id: str) -> Optional[Resolution]:
        """Get a resolution by ID."""
        return self._resolutions.get(resolution_id)


# ═══════════════════════════════════════════════════════════════════════════════
# CONFLICT ADAPTER
# ═══════════════════════════════════════════════════════════════════════════════

class ConflictAdapter:
    """
    Main adapter for conflict resolution integration.
    
    Combines detection and resolution for easy integration
    with multi-agent systems.
    
    Example:
        adapter = ConflictAdapter()
        adapter.set_priority("agent_1", 10)
        adapter.set_priority("agent_2", 5)
        
        # Will auto-detect and resolve conflicts
        safe_system = adapter.wrap(multi_agent_system)
    """
    
    def __init__(self, config: Optional[ConflictConfig] = None):
        self._config = config or ConflictConfig()
        self._detector = ConflictDetector()
        self._resolver = ConflictResolver(config)
        self._pending_conflicts: Dict[str, Conflict] = {}
        self._resolved_count = 0
    
    # Delegation to resolver
    def set_priority(self, agent_id: str, priority: int) -> None:
        self._resolver.set_priority(agent_id, priority)
    
    def set_trust_score(self, agent_id: str, score: float) -> None:
        self._resolver.set_trust_score(agent_id, score)
    
    def set_hierarchy_level(self, agent_id: str, level: int) -> None:
        self._resolver.set_hierarchy_level(agent_id, level)
    
    def add_rule(self, rule: Callable[[Conflict], Optional[Resolution]]) -> None:
        self._resolver.add_rule(rule)
    
    async def claim_resource(
        self,
        agent_id: str,
        resource: str,
        priority: int = 0,
    ) -> Optional[Resolution]:
        """
        Claim a resource, auto-resolving any conflicts.
        
        Args:
            agent_id: The claiming agent
            resource: The resource to claim
            priority: Claim priority
            
        Returns:
            Resolution if conflict occurred, None otherwise
        """
        claim = AgentClaim(
            agent_id=agent_id,
            claim_type="resource",
            target=resource,
            priority=priority,
        )
        
        conflict = self._detector.register_claim(claim)
        
        if conflict:
            self._pending_conflicts[conflict.conflict_id] = conflict
            resolution = await self._resolver.resolve(conflict)
            self._resolved_count += 1
            del self._pending_conflicts[conflict.conflict_id]
            return resolution
        
        return None
    
    async def register_decision(
        self,
        topic: str,
        agent_id: str,
        decision: Any,
    ) -> Optional[Resolution]:
        """
        Register a decision, auto-resolving any conflicts.
        
        Args:
            topic: Decision topic
            agent_id: The deciding agent
            decision: The decision/output
            
        Returns:
            Resolution if conflict occurred, None otherwise
        """
        conflict = self._detector.register_output(topic, agent_id, decision)
        
        if conflict:
            self._pending_conflicts[conflict.conflict_id] = conflict
            resolution = await self._resolver.resolve(conflict)
            self._resolved_count += 1
            del self._pending_conflicts[conflict.conflict_id]
            return resolution
        
        return None
    
    def release_resource(self, resource: str) -> None:
        """Release a resource, clearing all claims."""
        self._detector.clear_claims(resource)
    
    def watch(self, callback: Callable[[Conflict], None]) -> None:
        """Register a conflict watcher."""
        self._detector.watch(callback)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get conflict statistics."""
        return {
            "pending_conflicts": len(self._pending_conflicts),
            "resolved_count": self._resolved_count,
        }


# ═══════════════════════════════════════════════════════════════════════════════
# FACTORY
# ═══════════════════════════════════════════════════════════════════════════════

def create_conflict_resolver(
    default_method: ResolutionMethod = ResolutionMethod.PRIORITY,
    enable_negotiation: bool = True,
) -> ConflictAdapter:
    """
    Factory for creating conflict resolution adapter.
    
    Args:
        default_method: Default resolution method
        enable_negotiation: Enable negotiation
        
    Returns:
        Configured ConflictAdapter
    """
    config = ConflictConfig(
        default_method=default_method,
        enable_negotiation=enable_negotiation,
    )
    return ConflictAdapter(config)


__all__ = [
    "ConflictAdapter",
    "ConflictConfig",
    "ConflictDetector",
    "ConflictResolver",
    "Conflict",
    "Resolution",
    "AgentClaim",
    "ConflictType",
    "ResolutionMethod",
    "ConflictStatus",
    "create_conflict_resolver",
]
