# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Arbitration Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Callable
from enum import Enum
import uuid


class ConflictType(str, Enum):
    """Types of conflicts."""
    RESOURCE = "resource"
    AUTHORITY = "authority"
    PRIORITY = "priority"
    DATA = "data"
    DECISION = "decision"
    BEHAVIOR = "behavior"


class ResolutionStrategy(str, Enum):
    """Conflict resolution strategies."""
    TRUST_BASED = "trust_based"
    PRIORITY_BASED = "priority_based"
    VOTING = "voting"
    ESCALATION = "escalation"
    MEDIATION = "mediation"
    RULE_BASED = "rule_based"


@dataclass
class Conflict:
    """A conflict between agents."""
    conflict_id: str
    conflict_type: ConflictType
    agent_ids: List[str]
    description: str
    context: Dict[str, Any]
    created_at: datetime
    severity: float = 0.5


@dataclass
class ArbitrationResult:
    """Result of arbitration."""
    result_id: str
    conflict_id: str
    resolution: str
    winner_id: Optional[str]
    strategy_used: ResolutionStrategy
    resolved_at: datetime
    reasoning: str
    actions: List[Dict[str, Any]] = field(default_factory=list)


class ArbitrationEngine:
    """
    Resolves conflicts between agents.
    
    Provides:
    - Conflict detection
    - Resolution strategies
    - Escalation handling
    """
    
    def __init__(self):
        self._conflicts: Dict[str, Conflict] = {}
        self._results: List[ArbitrationResult] = []
        self._strategies: Dict[ConflictType, ResolutionStrategy] = {
            ConflictType.RESOURCE: ResolutionStrategy.PRIORITY_BASED,
            ConflictType.AUTHORITY: ResolutionStrategy.RULE_BASED,
            ConflictType.PRIORITY: ResolutionStrategy.TRUST_BASED,
            ConflictType.DATA: ResolutionStrategy.MEDIATION,
            ConflictType.DECISION: ResolutionStrategy.VOTING,
            ConflictType.BEHAVIOR: ResolutionStrategy.ESCALATION,
        }
        self._custom_resolvers: Dict[str, Callable] = {}
        self._escalation_handlers: List[Callable] = []
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Conflict Registration
    # ═══════════════════════════════════════════════════════════════════════════
    
    def register_conflict(
        self,
        conflict_type: ConflictType,
        agent_ids: List[str],
        description: str,
        context: Optional[Dict[str, Any]] = None,
        severity: float = 0.5,
    ) -> Conflict:
        """Register a new conflict."""
        conflict = Conflict(
            conflict_id=str(uuid.uuid4()),
            conflict_type=conflict_type,
            agent_ids=agent_ids,
            description=description,
            context=context or {},
            created_at=datetime.now(),
            severity=max(0.0, min(1.0, severity)),
        )
        
        self._conflicts[conflict.conflict_id] = conflict
        return conflict
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Arbitration
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def arbitrate(
        self,
        conflict: Dict[str, Any],
        agents: Optional[List[Any]] = None,
    ) -> ArbitrationResult:
        """Arbitrate a conflict."""
        # Parse conflict
        if isinstance(conflict, Conflict):
            c = conflict
        else:
            conflict_type = ConflictType(conflict.get("type", "decision"))
            c = self.register_conflict(
                conflict_type=conflict_type,
                agent_ids=conflict.get("agent_ids", []),
                description=conflict.get("description", ""),
                context=conflict.get("context", {}),
                severity=conflict.get("severity", 0.5),
            )
        
        # Determine strategy
        strategy = self._strategies.get(c.conflict_type, ResolutionStrategy.RULE_BASED)
        
        # Check for custom resolver
        if c.conflict_type.value in self._custom_resolvers:
            resolver = self._custom_resolvers[c.conflict_type.value]
            resolution, winner, reasoning = await self._run_resolver(resolver, c, agents)
        else:
            resolution, winner, reasoning = await self._resolve(c, strategy, agents)
        
        result = ArbitrationResult(
            result_id=str(uuid.uuid4()),
            conflict_id=c.conflict_id,
            resolution=resolution,
            winner_id=winner,
            strategy_used=strategy,
            resolved_at=datetime.now(),
            reasoning=reasoning,
        )
        
        self._results.append(result)
        
        # Remove resolved conflict
        if c.conflict_id in self._conflicts:
            del self._conflicts[c.conflict_id]
        
        return result
    
    async def _run_resolver(
        self,
        resolver: Callable,
        conflict: Conflict,
        agents: Optional[List[Any]],
    ) -> tuple:
        """Run a custom resolver."""
        import asyncio
        if asyncio.iscoroutinefunction(resolver):
            return await resolver(conflict, agents)
        return resolver(conflict, agents)
    
    async def _resolve(
        self,
        conflict: Conflict,
        strategy: ResolutionStrategy,
        agents: Optional[List[Any]],
    ) -> tuple:
        """Resolve conflict using built-in strategy."""
        if strategy == ResolutionStrategy.TRUST_BASED:
            return self._resolve_by_trust(conflict, agents)
        
        elif strategy == ResolutionStrategy.PRIORITY_BASED:
            return self._resolve_by_priority(conflict, agents)
        
        elif strategy == ResolutionStrategy.VOTING:
            return await self._resolve_by_voting(conflict, agents)
        
        elif strategy == ResolutionStrategy.ESCALATION:
            return await self._resolve_by_escalation(conflict, agents)
        
        elif strategy == ResolutionStrategy.RULE_BASED:
            return self._resolve_by_rules(conflict, agents)
        
        else:
            return self._resolve_by_default(conflict, agents)
    
    def _resolve_by_trust(
        self,
        conflict: Conflict,
        agents: Optional[List[Any]],
    ) -> tuple:
        """Resolve by trust scores."""
        if not agents:
            return "unresolved", None, "No agents provided"
        
        # Find agent with highest trust
        best = max(agents, key=lambda a: getattr(a, "trust_score", 0.5))
        winner_id = getattr(best, "agent_id", None)
        
        return (
            "resolved",
            winner_id,
            f"Agent {winner_id} selected based on highest trust score"
        )
    
    def _resolve_by_priority(
        self,
        conflict: Conflict,
        agents: Optional[List[Any]],
    ) -> tuple:
        """Resolve by priority."""
        if not agents:
            return "unresolved", None, "No agents provided"
        
        # Assume priority is in metadata or role
        def get_priority(a):
            meta = getattr(a, "metadata", {})
            return meta.get("priority", 0)
        
        best = max(agents, key=get_priority)
        winner_id = getattr(best, "agent_id", None)
        
        return (
            "resolved",
            winner_id,
            f"Agent {winner_id} selected based on highest priority"
        )
    
    async def _resolve_by_voting(
        self,
        conflict: Conflict,
        agents: Optional[List[Any]],
    ) -> tuple:
        """Resolve by voting among agents."""
        if not agents or len(agents) < 2:
            return "unresolved", None, "Insufficient agents for voting"
        
        # Simple majority: each agent votes for themselves
        # In real implementation, agents would evaluate the conflict
        votes = {}
        for a in agents:
            aid = getattr(a, "agent_id", str(a))
            votes[aid] = votes.get(aid, 0) + 1
        
        winner = max(votes.keys(), key=lambda k: votes[k])
        
        return (
            "resolved",
            winner,
            f"Agent {winner} won by vote"
        )
    
    async def _resolve_by_escalation(
        self,
        conflict: Conflict,
        agents: Optional[List[Any]],
    ) -> tuple:
        """Escalate to higher authority."""
        for handler in self._escalation_handlers:
            try:
                import asyncio
                if asyncio.iscoroutinefunction(handler):
                    result = await handler(conflict, agents)
                else:
                    result = handler(conflict, agents)
                
                if result:
                    return result
            except Exception:
                continue
        
        return "escalated", None, "Conflict escalated to higher authority"
    
    def _resolve_by_rules(
        self,
        conflict: Conflict,
        agents: Optional[List[Any]],
    ) -> tuple:
        """Resolve by predefined rules."""
        # Check context for rules
        rules = conflict.context.get("rules", [])
        for rule in rules:
            if self._rule_matches(rule, conflict):
                return (
                    "resolved",
                    rule.get("winner"),
                    f"Rule applied: {rule.get('name', 'unnamed')}"
                )
        
        return "unresolved", None, "No matching rules"
    
    def _rule_matches(self, rule: Dict[str, Any], conflict: Conflict) -> bool:
        """Check if a rule matches the conflict."""
        if rule.get("conflict_type") and rule["conflict_type"] != conflict.conflict_type.value:
            return False
        return True
    
    def _resolve_by_default(
        self,
        conflict: Conflict,
        agents: Optional[List[Any]],
    ) -> tuple:
        """Default resolution."""
        if agents:
            winner = getattr(agents[0], "agent_id", None)
            return "resolved", winner, "Default: first agent wins"
        return "unresolved", None, "No resolution strategy succeeded"
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Configuration
    # ═══════════════════════════════════════════════════════════════════════════
    
    def set_strategy(
        self,
        conflict_type: ConflictType,
        strategy: ResolutionStrategy,
    ) -> None:
        """Set resolution strategy for a conflict type."""
        self._strategies[conflict_type] = strategy
    
    def register_resolver(
        self,
        conflict_type: str,
        resolver: Callable,
    ) -> None:
        """Register a custom resolver."""
        self._custom_resolvers[conflict_type] = resolver
    
    def add_escalation_handler(self, handler: Callable) -> None:
        """Add an escalation handler."""
        self._escalation_handlers.append(handler)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # State
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_pending_conflicts(self) -> List[Conflict]:
        """Get pending conflicts."""
        return list(self._conflicts.values())
    
    def get_results(
        self,
        conflict_type: Optional[ConflictType] = None,
        limit: int = 100,
    ) -> List[ArbitrationResult]:
        """Get arbitration results."""
        results = self._results
        
        if conflict_type:
            # Would need to cross-reference with conflicts
            pass
        
        return results[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get arbitration statistics."""
        strategy_counts = {}
        for r in self._results:
            s = r.strategy_used.value
            strategy_counts[s] = strategy_counts.get(s, 0) + 1
        
        return {
            "pending_conflicts": len(self._conflicts),
            "total_resolved": len(self._results),
            "strategy_usage": strategy_counts,
            "custom_resolvers": len(self._custom_resolvers),
            "escalation_handlers": len(self._escalation_handlers),
        }
