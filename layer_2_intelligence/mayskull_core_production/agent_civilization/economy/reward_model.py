# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Reward Model
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class RewardType(str, Enum):
    """Types of rewards."""
    PERFORMANCE = "performance"
    COOPERATION = "cooperation"
    INNOVATION = "innovation"
    COMPLIANCE = "compliance"
    EFFICIENCY = "efficiency"
    QUALITY = "quality"


class RewardTier(str, Enum):
    """Reward tiers."""
    BRONZE = "bronze"
    SILVER = "silver"
    GOLD = "gold"
    PLATINUM = "platinum"
    DIAMOND = "diamond"


@dataclass
class Reward:
    """A reward granted to an agent."""
    reward_id: str
    agent_id: str
    reward_type: RewardType
    tier: RewardTier
    points: float
    reason: str
    granted_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    consumed: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RewardPolicy:
    """A policy for granting rewards."""
    policy_id: str
    name: str
    reward_type: RewardType
    base_points: float
    tier_multipliers: Dict[RewardTier, float]
    conditions: Dict[str, Any]
    is_active: bool = True


class RewardModel:
    """
    Reward management model.
    
    Provides:
    - Reward granting
    - Point tracking
    - Tier management
    """
    
    def __init__(self):
        self._rewards: Dict[str, Reward] = {}
        self._policies: Dict[str, RewardPolicy] = {}
        self._agent_points: Dict[str, float] = {}
        self._agent_tiers: Dict[str, RewardTier] = {}
        
        # Default tier thresholds
        self._tier_thresholds = {
            RewardTier.BRONZE: 0,
            RewardTier.SILVER: 100,
            RewardTier.GOLD: 500,
            RewardTier.PLATINUM: 1000,
            RewardTier.DIAMOND: 5000,
        }
    
    def set_tier_threshold(self, tier: RewardTier, threshold: float) -> None:
        """Set threshold for a tier."""
        self._tier_thresholds[tier] = threshold
    
    def create_policy(
        self,
        name: str,
        reward_type: RewardType,
        base_points: float,
        tier_multipliers: Optional[Dict[RewardTier, float]] = None,
        conditions: Optional[Dict[str, Any]] = None,
    ) -> RewardPolicy:
        """Create a reward policy."""
        policy = RewardPolicy(
            policy_id=str(uuid.uuid4()),
            name=name,
            reward_type=reward_type,
            base_points=base_points,
            tier_multipliers=tier_multipliers or {
                RewardTier.BRONZE: 1.0,
                RewardTier.SILVER: 1.25,
                RewardTier.GOLD: 1.5,
                RewardTier.PLATINUM: 2.0,
                RewardTier.DIAMOND: 3.0,
            },
            conditions=conditions or {},
        )
        
        self._policies[policy.policy_id] = policy
        return policy
    
    def grant_reward(
        self,
        agent_id: str,
        reward_type: RewardType,
        reason: str,
        points: Optional[float] = None,
        policy_id: Optional[str] = None,
    ) -> Reward:
        """Grant a reward to an agent."""
        current_tier = self.get_tier(agent_id)
        
        # Calculate points
        if points is None:
            if policy_id and policy_id in self._policies:
                policy = self._policies[policy_id]
                multiplier = policy.tier_multipliers.get(current_tier, 1.0)
                points = policy.base_points * multiplier
            else:
                points = 10.0  # Default
        
        reward = Reward(
            reward_id=str(uuid.uuid4()),
            agent_id=agent_id,
            reward_type=reward_type,
            tier=current_tier,
            points=points,
            reason=reason,
        )
        
        self._rewards[reward.reward_id] = reward
        
        # Update agent points
        if agent_id not in self._agent_points:
            self._agent_points[agent_id] = 0
        self._agent_points[agent_id] += points
        
        # Update tier
        self._update_tier(agent_id)
        
        return reward
    
    def _update_tier(self, agent_id: str) -> None:
        """Update agent tier based on points."""
        points = self._agent_points.get(agent_id, 0)
        
        new_tier = RewardTier.BRONZE
        for tier, threshold in sorted(self._tier_thresholds.items(), key=lambda x: x[1], reverse=True):
            if points >= threshold:
                new_tier = tier
                break
        
        self._agent_tiers[agent_id] = new_tier
    
    def get_tier(self, agent_id: str) -> RewardTier:
        """Get current tier for an agent."""
        return self._agent_tiers.get(agent_id, RewardTier.BRONZE)
    
    def get_points(self, agent_id: str) -> float:
        """Get total points for an agent."""
        return self._agent_points.get(agent_id, 0)
    
    def consume_reward(
        self,
        reward_id: str,
        for_benefit: str,
    ) -> bool:
        """Consume a reward for a benefit."""
        if reward_id not in self._rewards:
            return False
        
        reward = self._rewards[reward_id]
        
        if reward.consumed:
            return False
        
        if reward.expires_at and datetime.now() > reward.expires_at:
            return False
        
        reward.consumed = True
        reward.metadata["consumed_for"] = for_benefit
        reward.metadata["consumed_at"] = datetime.now().isoformat()
        
        return True
    
    def get_agent_rewards(
        self,
        agent_id: str,
        unconsumed_only: bool = False,
    ) -> List[Reward]:
        """Get rewards for an agent."""
        rewards = [r for r in self._rewards.values() if r.agent_id == agent_id]
        
        if unconsumed_only:
            rewards = [r for r in rewards if not r.consumed]
        
        return rewards
    
    def get_leaderboard(self, top_n: int = 10) -> List[Dict[str, Any]]:
        """Get top agents by points."""
        sorted_agents = sorted(
            self._agent_points.items(),
            key=lambda x: x[1],
            reverse=True
        )[:top_n]
        
        return [
            {
                "agent_id": agent_id,
                "points": points,
                "tier": self.get_tier(agent_id).value,
            }
            for agent_id, points in sorted_agents
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get reward model statistics."""
        by_type = {}
        by_tier = {}
        
        for r in self._rewards.values():
            by_type[r.reward_type.value] = by_type.get(r.reward_type.value, 0) + 1
            by_tier[r.tier.value] = by_tier.get(r.tier.value, 0) + 1
        
        return {
            "total_rewards": len(self._rewards),
            "total_points_distributed": sum(self._agent_points.values()),
            "agents_rewarded": len(self._agent_points),
            "by_type": by_type,
            "by_tier": by_tier,
        }
