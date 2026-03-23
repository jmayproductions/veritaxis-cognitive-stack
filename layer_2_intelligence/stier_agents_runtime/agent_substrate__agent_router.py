"""
Agent Router

Intelligent agent routing based on capabilities, trust, and load.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any
from collections import defaultdict
import logging

from .schemas import (
    AgentRoutingDecision,
    AgentCapabilityMatch,
    AgentState,
    TrustLevel,
)


class AgentRouter:
    """
    Intelligent routing for agent selection.
    
    Features:
    - Capability-based routing
    - Trust-based selection
    - Load balancing
    - Affinity routing
    - Fallback strategies
    - Performance tracking
    - Dynamic routing rules
    - Integration with CognitiveRouter
    
    Routing Strategies:
    - CAPABILITY: Match required capabilities
    - TRUST: Select most trusted agents
    - LOAD: Balance workload across agents
    - AFFINITY: Prefer agents with history
    - ROUND_ROBIN: Distribute evenly
    - RANDOM: Random selection
    
    Usage:
        router = AgentRouter()
        
        # Route task
        decision = await router.route_task(
            task_type="data_analysis",
            required_capabilities=["data_analysis", "visualization"],
            min_trust_level=TrustLevel.HIGH,
        )
        
        # Register agent
        await router.register_agent(
            agent_id="agent_123",
            capabilities=["data_analysis", "statistics"],
            trust_level=TrustLevel.HIGH,
        )
    """
    
    def __init__(self):
        """Initialize router."""
        # Agent registry (simplified, integrates with AgentRegistry)
        self._agents: Dict[str, Dict[str, Any]] = {}
        
        # Capability index
        self._capability_index: Dict[str, List[str]] = defaultdict(list)
        
        # Load tracking
        self._agent_load: Dict[str, int] = defaultdict(int)
        
        # Affinity tracking
        self._task_affinity: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
        
        # Routing history
        self._routing_history: List[AgentRoutingDecision] = []
        
        # Statistics
        self._stats = {
            "total_routes": 0,
            "successful_routes": 0,
            "failed_routes": 0,
            "capability_matches": 0,
            "trust_filters": 0,
            "load_balanced": 0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def register_agent(
        self,
        agent_id: str,
        capabilities: List[str],
        trust_level: TrustLevel,
        state: AgentState = AgentState.ACTIVE,
        max_load: int = 10,
    ) -> Dict[str, Any]:
        """
        Register agent for routing.
        
        Args:
            agent_id: Agent identifier
            capabilities: Agent capabilities
            trust_level: Trust level
            state: Agent state
            max_load: Maximum concurrent tasks
            
        Returns:
            Registration result
        """
        agent_info = {
            "agent_id": agent_id,
            "capabilities": capabilities,
            "trust_level": trust_level,
            "state": state,
            "max_load": max_load,
            "registered_at": datetime.utcnow(),
        }
        
        async with self._lock:
            self._agents[agent_id] = agent_info
            
            # Index capabilities
            for capability in capabilities:
                if agent_id not in self._capability_index[capability]:
                    self._capability_index[capability].append(agent_id)
        
        self._logger.info(f"Registered agent {agent_id} with {len(capabilities)} capabilities")
        
        return {
            "success": True,
            "agent_id": agent_id,
        }
    
    async def route_task(
        self,
        task_type: str,
        required_capabilities: List[str],
        min_trust_level: Optional[TrustLevel] = None,
        strategy: str = "capability",
        affinity_context: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Route task to best agent.
        
        Args:
            task_type: Task type
            required_capabilities: Required capabilities
            min_trust_level: Minimum trust level
            strategy: Routing strategy
            affinity_context: Optional affinity context
            
        Returns:
            Routing decision
        """
        async with self._lock:
            self._stats["total_routes"] += 1
        
        # Find candidate agents
        candidates = await self._find_candidates(
            required_capabilities=required_capabilities,
            min_trust_level=min_trust_level,
        )
        
        if not candidates:
            async with self._lock:
                self._stats["failed_routes"] += 1
            
            return {
                "success": False,
                "reason": "No suitable agents found",
            }
        
        # Select best agent based on strategy
        selected = await self._select_agent(
            candidates=candidates,
            strategy=strategy,
            affinity_context=affinity_context,
        )
        
        if not selected:
            async with self._lock:
                self._stats["failed_routes"] += 1
            
            return {
                "success": False,
                "reason": "Agent selection failed",
            }
        
        # Create routing decision
        decision = AgentRoutingDecision(
            decision_id=f"route_{len(self._routing_history)}",
            task_type=task_type,
            selected_agent_id=selected["agent_id"],
            candidate_count=len(candidates),
            selection_strategy=strategy,
            timestamp=datetime.utcnow(),
            metadata={
                "required_capabilities": required_capabilities,
                "min_trust_level": min_trust_level.value if min_trust_level else None,
            },
        )
        
        async with self._lock:
            self._routing_history.append(decision)
            self._agent_load[selected["agent_id"]] += 1
            self._stats["successful_routes"] += 1
            
            # Track affinity
            if affinity_context:
                self._task_affinity[affinity_context][selected["agent_id"]] += 1
        
        self._logger.info(
            f"Routed {task_type} to {selected['agent_id']} using {strategy} strategy"
        )
        
        return {
            "success": True,
            "agent_id": selected["agent_id"],
            "decision_id": decision.decision_id,
            "match_score": selected.get("match_score", 1.0),
        }
    
    async def release_task(
        self,
        agent_id: str,
    ) -> Dict[str, Any]:
        """
        Release task from agent (decrease load).
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            Release result
        """
        async with self._lock:
            if self._agent_load[agent_id] > 0:
                self._agent_load[agent_id] -= 1
        
        return {
            "success": True,
            "agent_id": agent_id,
            "current_load": self._agent_load[agent_id],
        }
    
    async def find_agents_by_capability(
        self,
        capabilities: List[str],
        match_all: bool = True,
    ) -> List[AgentCapabilityMatch]:
        """
        Find agents by capabilities.
        
        Args:
            capabilities: Required capabilities
            match_all: All capabilities required (vs any)
            
        Returns:
            List of matching agents
        """
        matches = []
        
        for agent_id, agent_info in self._agents.items():
            agent_capabilities = set(agent_info["capabilities"])
            required_set = set(capabilities)
            
            if match_all:
                # All capabilities required
                if required_set.issubset(agent_capabilities):
                    match_score = 1.0
                    matches.append(AgentCapabilityMatch(
                        agent_id=agent_id,
                        required_capabilities=capabilities,
                        matched_capabilities=capabilities,
                        missing_capabilities=[],
                        match_score=match_score,
                    ))
            else:
                # Any capability matches
                matched = list(required_set.intersection(agent_capabilities))
                if matched:
                    match_score = len(matched) / len(required_set)
                    missing = list(required_set - agent_capabilities)
                    matches.append(AgentCapabilityMatch(
                        agent_id=agent_id,
                        required_capabilities=capabilities,
                        matched_capabilities=matched,
                        missing_capabilities=missing,
                        match_score=match_score,
                    ))
        
        # Sort by match score
        matches.sort(key=lambda m: m.match_score, reverse=True)
        
        return matches
    
    async def get_agent_load(
        self,
        agent_id: str,
    ) -> int:
        """
        Get current load for agent.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            Current load
        """
        return self._agent_load.get(agent_id, 0)
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get routing statistics."""
        async with self._lock:
            stats = dict(self._stats)
            
            # Add success rate
            if stats["total_routes"] > 0:
                stats["success_rate"] = stats["successful_routes"] / stats["total_routes"]
            
            # Add load distribution
            if self._agent_load:
                stats["avg_load"] = sum(self._agent_load.values()) / len(self._agent_load)
                stats["max_load"] = max(self._agent_load.values())
            
            return stats
    
    async def _find_candidates(
        self,
        required_capabilities: List[str],
        min_trust_level: Optional[TrustLevel] = None,
    ) -> List[Dict[str, Any]]:
        """Find candidate agents."""
        candidates = []
        
        # Find agents with all required capabilities
        candidate_ids = None
        for capability in required_capabilities:
            agent_ids = set(self._capability_index.get(capability, []))
            if candidate_ids is None:
                candidate_ids = agent_ids
            else:
                candidate_ids = candidate_ids.intersection(agent_ids)
        
        if not candidate_ids:
            return []
        
        # Filter by trust level and state
        trust_levels = {
            TrustLevel.UNTRUSTED: 0,
            TrustLevel.LOW: 1,
            TrustLevel.MEDIUM: 2,
            TrustLevel.HIGH: 3,
            TrustLevel.VERIFIED: 4,
            TrustLevel.CRITICAL: 5,
        }
        
        min_trust_value = trust_levels.get(min_trust_level, 0) if min_trust_level else 0
        
        for agent_id in candidate_ids:
            agent_info = self._agents[agent_id]
            
            # Check state (only ACTIVE or IDLE)
            if agent_info["state"] not in [AgentState.ACTIVE, AgentState.IDLE]:
                continue
            
            # Check trust level
            agent_trust_value = trust_levels[agent_info["trust_level"]]
            if agent_trust_value < min_trust_value:
                continue
            
            # Check load
            current_load = self._agent_load.get(agent_id, 0)
            if current_load >= agent_info["max_load"]:
                continue
            
            candidates.append({
                "agent_id": agent_id,
                "info": agent_info,
                "current_load": current_load,
            })
        
        async with self._lock:
            self._stats["capability_matches"] += len(candidates)
            if min_trust_level:
                self._stats["trust_filters"] += 1
        
        return candidates
    
    async def _select_agent(
        self,
        candidates: List[Dict[str, Any]],
        strategy: str,
        affinity_context: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """Select best agent from candidates."""
        if not candidates:
            return None
        
        if strategy == "load":
            # Select agent with lowest load
            candidates.sort(key=lambda c: c["current_load"])
            async with self._lock:
                self._stats["load_balanced"] += 1
            return candidates[0]
        
        elif strategy == "trust":
            # Select agent with highest trust
            trust_order = {
                TrustLevel.CRITICAL: 5,
                TrustLevel.VERIFIED: 4,
                TrustLevel.HIGH: 3,
                TrustLevel.MEDIUM: 2,
                TrustLevel.LOW: 1,
                TrustLevel.UNTRUSTED: 0,
            }
            candidates.sort(
                key=lambda c: trust_order[c["info"]["trust_level"]],
                reverse=True,
            )
            return candidates[0]
        
        elif strategy == "affinity" and affinity_context:
            # Select agent with highest affinity
            affinity_scores = self._task_affinity.get(affinity_context, {})
            candidates.sort(
                key=lambda c: affinity_scores.get(c["agent_id"], 0),
                reverse=True,
            )
            return candidates[0]
        
        else:  # capability (default)
            # Already capability-matched, return first
            return candidates[0]
