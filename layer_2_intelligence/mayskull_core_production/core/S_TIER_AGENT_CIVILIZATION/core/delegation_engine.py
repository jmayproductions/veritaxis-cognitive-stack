# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Delegation Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
from enum import Enum
import uuid


class DelegationStrategy(str, Enum):
    """Delegation strategies."""
    TRUST_RANKED = "trust_ranked"
    CAPABILITY_MATCH = "capability_match"
    LOAD_BALANCED = "load_balanced"
    ROUND_ROBIN = "round_robin"
    RANDOM = "random"
    HIERARCHICAL = "hierarchical"


class DelegationStatus(str, Enum):
    """Delegation statuses."""
    PENDING = "pending"
    DELEGATED = "delegated"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    COMPLETED = "completed"
    ESCALATED = "escalated"


@dataclass
class DelegationResult:
    """Result of a delegation."""
    result_id: str
    task_id: str
    agent_id: str
    strategy: DelegationStrategy
    status: DelegationStatus
    delegated_at: datetime
    score: float = 0.0
    fallback_agents: List[str] = field(default_factory=list)


@dataclass
class DelegationRule:
    """A delegation rule."""
    rule_id: str
    name: str
    condition: Callable[[Dict[str, Any], Any], bool]
    priority: int = 0
    enabled: bool = True


class DelegationEngine:
    """
    Delegates tasks to appropriate agents.
    
    Provides:
    - Trust-based delegation
    - Capability matching
    - Load balancing
    - Fallback chains
    """
    
    def __init__(self, default_strategy: DelegationStrategy = DelegationStrategy.TRUST_RANKED):
        self._default_strategy = default_strategy
        self._rules: List[DelegationRule] = []
        self._results: List[DelegationResult] = []
        self._round_robin_index: Dict[str, int] = {}
        self._agent_loads: Dict[str, int] = {}
        self._max_load: int = 10
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Delegation
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def delegate(
        self,
        task: Dict[str, Any],
        agents: List[Any],
        strategy: Optional[DelegationStrategy] = None,
    ) -> Optional[DelegationResult]:
        """Delegate a task to an agent."""
        if not agents:
            return None
        
        task_id = task.get("task_id", str(uuid.uuid4()))
        strategy = strategy or self._default_strategy
        
        # Filter by rules
        eligible = self._apply_rules(task, agents)
        if not eligible:
            eligible = agents  # Fallback to all agents
        
        # Select agent based on strategy
        selected, score, fallbacks = self._select_agent(task, eligible, strategy)
        
        if not selected:
            return None
        
        agent_id = getattr(selected, "agent_id", str(selected))
        
        # Update load tracking
        self._agent_loads[agent_id] = self._agent_loads.get(agent_id, 0) + 1
        
        result = DelegationResult(
            result_id=str(uuid.uuid4()),
            task_id=task_id,
            agent_id=agent_id,
            strategy=strategy,
            status=DelegationStatus.DELEGATED,
            delegated_at=datetime.now(),
            score=score,
            fallback_agents=fallbacks,
        )
        
        self._results.append(result)
        return result
    
    def _apply_rules(
        self,
        task: Dict[str, Any],
        agents: List[Any],
    ) -> List[Any]:
        """Apply delegation rules to filter agents."""
        eligible = []
        
        for agent in agents:
            passes = True
            for rule in sorted(self._rules, key=lambda r: -r.priority):
                if not rule.enabled:
                    continue
                try:
                    if not rule.condition(task, agent):
                        passes = False
                        break
                except Exception:
                    pass
            
            if passes:
                eligible.append(agent)
        
        return eligible
    
    def _select_agent(
        self,
        task: Dict[str, Any],
        agents: List[Any],
        strategy: DelegationStrategy,
    ) -> tuple:
        """Select an agent using the specified strategy."""
        if strategy == DelegationStrategy.TRUST_RANKED:
            return self._select_by_trust(agents)
        
        elif strategy == DelegationStrategy.CAPABILITY_MATCH:
            return self._select_by_capability(task, agents)
        
        elif strategy == DelegationStrategy.LOAD_BALANCED:
            return self._select_by_load(agents)
        
        elif strategy == DelegationStrategy.ROUND_ROBIN:
            return self._select_round_robin(task, agents)
        
        elif strategy == DelegationStrategy.RANDOM:
            return self._select_random(agents)
        
        elif strategy == DelegationStrategy.HIERARCHICAL:
            return self._select_hierarchical(agents)
        
        else:
            return self._select_by_trust(agents)
    
    def _select_by_trust(self, agents: List[Any]) -> tuple:
        """Select agent by trust score."""
        ranked = sorted(
            agents,
            key=lambda a: getattr(a, "trust_score", 0.5),
            reverse=True
        )
        
        if not ranked:
            return None, 0.0, []
        
        selected = ranked[0]
        score = getattr(selected, "trust_score", 0.5)
        fallbacks = [getattr(a, "agent_id", str(a)) for a in ranked[1:4]]
        
        return selected, score, fallbacks
    
    def _select_by_capability(
        self,
        task: Dict[str, Any],
        agents: List[Any],
    ) -> tuple:
        """Select agent by capability match."""
        required = set(task.get("required_capabilities", []))
        
        if not required:
            return self._select_by_trust(agents)
        
        scores = []
        for agent in agents:
            caps = set(getattr(agent, "capabilities", []))
            match = len(required & caps) / len(required) if required else 0
            scores.append((agent, match))
        
        scores.sort(key=lambda x: x[1], reverse=True)
        
        if not scores or scores[0][1] == 0:
            return None, 0.0, []
        
        selected = scores[0][0]
        score = scores[0][1]
        fallbacks = [getattr(s[0], "agent_id", str(s[0])) for s in scores[1:4] if s[1] > 0]
        
        return selected, score, fallbacks
    
    def _select_by_load(self, agents: List[Any]) -> tuple:
        """Select agent by current load."""
        loads = []
        for agent in agents:
            aid = getattr(agent, "agent_id", str(agent))
            load = self._agent_loads.get(aid, 0)
            if load < self._max_load:
                loads.append((agent, load))
        
        if not loads:
            return None, 0.0, []
        
        loads.sort(key=lambda x: x[1])
        selected = loads[0][0]
        score = 1.0 - (loads[0][1] / self._max_load)
        fallbacks = [getattr(l[0], "agent_id", str(l[0])) for l in loads[1:4]]
        
        return selected, score, fallbacks
    
    def _select_round_robin(
        self,
        task: Dict[str, Any],
        agents: List[Any],
    ) -> tuple:
        """Select agent using round-robin."""
        task_type = task.get("type", "default")
        index = self._round_robin_index.get(task_type, 0)
        
        selected = agents[index % len(agents)]
        self._round_robin_index[task_type] = index + 1
        
        fallbacks = [
            getattr(agents[(index + i) % len(agents)], "agent_id", str(agents[(index + i) % len(agents)]))
            for i in range(1, min(4, len(agents)))
        ]
        
        return selected, 0.5, fallbacks
    
    def _select_random(self, agents: List[Any]) -> tuple:
        """Select agent randomly."""
        import random
        selected = random.choice(agents)
        fallbacks = [
            getattr(a, "agent_id", str(a))
            for a in random.sample(agents, min(3, len(agents)))
            if a != selected
        ]
        return selected, 0.5, fallbacks
    
    def _select_hierarchical(self, agents: List[Any]) -> tuple:
        """Select agent by hierarchy level."""
        def get_level(a):
            meta = getattr(a, "metadata", {})
            return meta.get("hierarchy_level", 0)
        
        ranked = sorted(agents, key=get_level, reverse=True)
        selected = ranked[0]
        fallbacks = [getattr(a, "agent_id", str(a)) for a in ranked[1:4]]
        
        return selected, 0.5, fallbacks
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Rules
    # ═══════════════════════════════════════════════════════════════════════════
    
    def add_rule(
        self,
        name: str,
        condition: Callable[[Dict[str, Any], Any], bool],
        priority: int = 0,
    ) -> DelegationRule:
        """Add a delegation rule."""
        rule = DelegationRule(
            rule_id=str(uuid.uuid4()),
            name=name,
            condition=condition,
            priority=priority,
        )
        self._rules.append(rule)
        return rule
    
    def remove_rule(self, rule_id: str) -> bool:
        """Remove a delegation rule."""
        for i, rule in enumerate(self._rules):
            if rule.rule_id == rule_id:
                self._rules.pop(i)
                return True
        return False
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Load Management
    # ═══════════════════════════════════════════════════════════════════════════
    
    def complete_delegation(self, agent_id: str) -> None:
        """Mark a delegation as complete, reducing load."""
        if agent_id in self._agent_loads:
            self._agent_loads[agent_id] = max(0, self._agent_loads[agent_id] - 1)
    
    def set_max_load(self, max_load: int) -> None:
        """Set maximum load per agent."""
        self._max_load = max_load
    
    def get_agent_load(self, agent_id: str) -> int:
        """Get current load for an agent."""
        return self._agent_loads.get(agent_id, 0)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # History & Stats
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_results(
        self,
        agent_id: Optional[str] = None,
        strategy: Optional[DelegationStrategy] = None,
        limit: int = 100,
    ) -> List[DelegationResult]:
        """Get delegation results."""
        results = self._results
        
        if agent_id:
            results = [r for r in results if r.agent_id == agent_id]
        if strategy:
            results = [r for r in results if r.strategy == strategy]
        
        return results[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get delegation statistics."""
        strategy_counts = {}
        for r in self._results:
            s = r.strategy.value
            strategy_counts[s] = strategy_counts.get(s, 0) + 1
        
        return {
            "total_delegations": len(self._results),
            "strategy_usage": strategy_counts,
            "active_rules": sum(1 for r in self._rules if r.enabled),
            "agent_loads": dict(self._agent_loads),
            "default_strategy": self._default_strategy.value,
        }
