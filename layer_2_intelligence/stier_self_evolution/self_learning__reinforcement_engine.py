# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Reinforcement Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Tuple
import uuid
import random


class RewardType(str, Enum):
    """Types of rewards."""
    IMMEDIATE = "immediate"      # Instant reward
    DELAYED = "delayed"          # Delayed reward
    SPARSE = "sparse"            # Infrequent reward
    SHAPED = "shaped"            # Shaped reward
    INTRINSIC = "intrinsic"      # Self-generated reward


class PolicyType(str, Enum):
    """Types of reinforcement policies."""
    EPSILON_GREEDY = "epsilon_greedy"
    SOFTMAX = "softmax"
    UCB = "ucb"  # Upper Confidence Bound
    THOMPSON = "thompson"  # Thompson sampling
    GREEDY = "greedy"


@dataclass
class RewardSignal:
    """A reward signal."""
    reward_id: str
    reward_type: RewardType
    value: float
    state: str
    action: str
    next_state: Optional[str]
    timestamp: datetime = field(default_factory=datetime.now)
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ReinforcementPolicy:
    """A reinforcement policy configuration."""
    policy_id: str
    policy_type: PolicyType
    parameters: Dict[str, Any]
    created: datetime = field(default_factory=datetime.now)


@dataclass
class ActionValue:
    """Q-value for a state-action pair."""
    state: str
    action: str
    value: float
    visits: int
    last_update: datetime = field(default_factory=datetime.now)


class ReinforcementEngine:
    """
    Engine for reinforcement learning.
    
    Implements:
    - Q-learning
    - Policy selection
    - Reward processing
    - Value function updates
    """
    
    def __init__(
        self,
        learning_rate: float = 0.1,
        discount_factor: float = 0.95,
        epsilon: float = 0.1,
    ):
        self._learning_rate = learning_rate
        self._discount_factor = discount_factor
        self._epsilon = epsilon
        
        self._q_table: Dict[Tuple[str, str], ActionValue] = {}
        self._rewards: List[RewardSignal] = []
        self._policy = ReinforcementPolicy(
            policy_id=str(uuid.uuid4()),
            policy_type=PolicyType.EPSILON_GREEDY,
            parameters={"epsilon": epsilon},
        )
        self._available_actions: Dict[str, List[str]] = {}
        self._episode_rewards: List[float] = []
        self._current_episode_reward = 0.0
    
    def set_actions(self, state: str, actions: List[str]) -> None:
        """Set available actions for a state."""
        self._available_actions[state] = actions
        
        # Initialize Q-values
        for action in actions:
            key = (state, action)
            if key not in self._q_table:
                self._q_table[key] = ActionValue(
                    state=state,
                    action=action,
                    value=0.0,
                    visits=0,
                )
    
    def select_action(self, state: str) -> str:
        """Select an action based on policy."""
        actions = self._available_actions.get(state, [])
        
        if not actions:
            return ""
        
        if self._policy.policy_type == PolicyType.EPSILON_GREEDY:
            return self._epsilon_greedy_select(state, actions)
        elif self._policy.policy_type == PolicyType.SOFTMAX:
            return self._softmax_select(state, actions)
        elif self._policy.policy_type == PolicyType.GREEDY:
            return self._greedy_select(state, actions)
        else:
            return random.choice(actions)
    
    def _epsilon_greedy_select(self, state: str, actions: List[str]) -> str:
        """Epsilon-greedy action selection."""
        if random.random() < self._epsilon:
            return random.choice(actions)
        return self._greedy_select(state, actions)
    
    def _greedy_select(self, state: str, actions: List[str]) -> str:
        """Greedy action selection."""
        best_action = actions[0]
        best_value = float("-inf")
        
        for action in actions:
            key = (state, action)
            value = self._q_table.get(key, ActionValue(state, action, 0.0, 0)).value
            if value > best_value:
                best_value = value
                best_action = action
        
        return best_action
    
    def _softmax_select(self, state: str, actions: List[str]) -> str:
        """Softmax action selection."""
        import math
        
        temperature = self._policy.parameters.get("temperature", 1.0)
        
        values = []
        for action in actions:
            key = (state, action)
            value = self._q_table.get(key, ActionValue(state, action, 0.0, 0)).value
            values.append(value)
        
        # Softmax probabilities
        max_val = max(values)
        exp_values = [math.exp((v - max_val) / temperature) for v in values]
        sum_exp = sum(exp_values)
        probs = [e / sum_exp for e in exp_values]
        
        # Sample
        r = random.random()
        cumulative = 0.0
        for i, prob in enumerate(probs):
            cumulative += prob
            if r <= cumulative:
                return actions[i]
        
        return actions[-1]
    
    def receive_reward(
        self,
        state: str,
        action: str,
        reward: float,
        next_state: Optional[str] = None,
        reward_type: RewardType = RewardType.IMMEDIATE,
    ) -> RewardSignal:
        """Receive and process a reward signal."""
        signal = RewardSignal(
            reward_id=str(uuid.uuid4()),
            reward_type=reward_type,
            value=reward,
            state=state,
            action=action,
            next_state=next_state,
        )
        
        self._rewards.append(signal)
        self._current_episode_reward += reward
        
        # Update Q-value
        self._update_q_value(state, action, reward, next_state)
        
        return signal
    
    def _update_q_value(
        self,
        state: str,
        action: str,
        reward: float,
        next_state: Optional[str],
    ) -> None:
        """Update Q-value using Q-learning."""
        key = (state, action)
        
        if key not in self._q_table:
            self._q_table[key] = ActionValue(state, action, 0.0, 0)
        
        current_q = self._q_table[key].value
        
        # Calculate max Q for next state
        next_max_q = 0.0
        if next_state and next_state in self._available_actions:
            next_actions = self._available_actions[next_state]
            for next_action in next_actions:
                next_key = (next_state, next_action)
                next_q = self._q_table.get(next_key, ActionValue(next_state, next_action, 0.0, 0)).value
                next_max_q = max(next_max_q, next_q)
        
        # Q-learning update
        new_q = current_q + self._learning_rate * (
            reward + self._discount_factor * next_max_q - current_q
        )
        
        self._q_table[key] = ActionValue(
            state=state,
            action=action,
            value=new_q,
            visits=self._q_table[key].visits + 1,
        )
    
    def end_episode(self) -> float:
        """End current episode and return total reward."""
        total_reward = self._current_episode_reward
        self._episode_rewards.append(total_reward)
        self._current_episode_reward = 0.0
        return total_reward
    
    def set_policy(
        self,
        policy_type: PolicyType,
        parameters: Optional[Dict[str, Any]] = None,
    ) -> ReinforcementPolicy:
        """Set the reinforcement policy."""
        self._policy = ReinforcementPolicy(
            policy_id=str(uuid.uuid4()),
            policy_type=policy_type,
            parameters=parameters or {},
        )
        
        if policy_type == PolicyType.EPSILON_GREEDY:
            self._epsilon = parameters.get("epsilon", 0.1) if parameters else 0.1
        
        return self._policy
    
    def decay_epsilon(self, decay_rate: float = 0.995) -> float:
        """Decay epsilon for exploration reduction."""
        self._epsilon *= decay_rate
        self._epsilon = max(0.01, self._epsilon)  # Minimum exploration
        return self._epsilon
    
    def get_q_value(self, state: str, action: str) -> float:
        """Get Q-value for a state-action pair."""
        key = (state, action)
        return self._q_table.get(key, ActionValue(state, action, 0.0, 0)).value
    
    def get_best_action(self, state: str) -> Optional[str]:
        """Get best action for a state."""
        actions = self._available_actions.get(state, [])
        if not actions:
            return None
        return self._greedy_select(state, actions)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get reinforcement engine statistics."""
        return {
            "total_rewards": len(self._rewards),
            "total_episodes": len(self._episode_rewards),
            "states_tracked": len(self._available_actions),
            "q_entries": len(self._q_table),
            "current_epsilon": self._epsilon,
            "learning_rate": self._learning_rate,
            "discount_factor": self._discount_factor,
            "avg_episode_reward": sum(self._episode_rewards) / len(self._episode_rewards) if self._episode_rewards else 0.0,
        }
