"""
Core Reinforcement Learning
============================

Base structures for RL.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import uuid


@dataclass
class State:
    """State in environment"""
    state_id: str
    
    # State representation
    features: Dict[str, Any] = field(default_factory=dict)
    
    # State properties
    is_terminal: bool = False
    
    def to_vector(self) -> List[float]:
        """Convert state to feature vector"""
        return [float(v) for v in self.features.values() if isinstance(v, (int, float))]


@dataclass
class Action:
    """Action that can be taken"""
    action_id: str
    name: str
    
    # Action parameters
    parameters: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Reward:
    """Reward received"""
    value: float
    
    # Metadata
    immediate: bool = True  # Immediate vs delayed
    source: str = ""


@dataclass
class Trajectory:
    """Sequence of states, actions, rewards"""
    trajectory_id: str
    
    # Sequence
    states: List[State] = field(default_factory=list)
    actions: List[Action] = field(default_factory=list)
    rewards: List[Reward] = field(default_factory=list)
    
    # Total return
    total_return: float = 0.0
    
    def add_step(self, state: State, action: Action, reward: Reward):
        """Add step to trajectory"""
        self.states.append(state)
        self.actions.append(action)
        self.rewards.append(reward)
        self.total_return += reward.value
    
    def get_length(self) -> int:
        """Get trajectory length"""
        return len(self.actions)


@dataclass
class Episode:
    """Single episode of interaction"""
    episode_id: str
    
    # Trajectory
    trajectory: Trajectory
    
    # Episode metrics
    total_reward: float = 0.0
    n_steps: int = 0
    
    # Metadata
    started_at: datetime = field(default_factory=datetime.now)
    ended_at: Optional[datetime] = None
    
    def complete(self):
        """Mark episode as complete"""
        self.ended_at = datetime.now()
        self.total_reward = self.trajectory.total_return
        self.n_steps = self.trajectory.get_length()


class Environment:
    """
    Environment for reinforcement learning
    
    Defines states, actions, transitions, rewards
    """
    
    def __init__(self, name: str = "env"):
        self.name = name
        
        # State and action spaces
        self.states: Dict[str, State] = {}
        self.actions: Dict[str, Action] = {}
        
        # Current state
        self.current_state: Optional[State] = None
        
        # Dynamics
        self.transition_probs: Dict[Tuple[str, str, str], float] = {}  # (state, action, next_state) -> prob
        self.reward_function: Dict[Tuple[str, str], float] = {}  # (state, action) -> reward
        
        # Statistics
        self.stats = {
            'total_steps': 0,
            'total_episodes': 0,
            'avg_episode_length': 0.0
        }
    
    def add_state(self, state: State):
        """Add state to environment"""
        self.states[state.state_id] = state
    
    def add_action(self, action: Action):
        """Add action to environment"""
        self.actions[action.action_id] = action
    
    def set_transition(
        self,
        state_id: str,
        action_id: str,
        next_state_id: str,
        probability: float
    ):
        """Set transition probability"""
        key = (state_id, action_id, next_state_id)
        self.transition_probs[key] = probability
    
    def set_reward(
        self,
        state_id: str,
        action_id: str,
        reward: float
    ):
        """Set reward for state-action pair"""
        key = (state_id, action_id)
        self.reward_function[key] = reward
    
    def reset(self) -> State:
        """Reset environment to initial state"""
        # Return first state (or random)
        if self.states:
            self.current_state = list(self.states.values())[0]
            return self.current_state
        
        raise ValueError("No states in environment")
    
    def step(self, action: Action) -> Tuple[State, Reward, bool]:
        """
        Take action in environment
        
        Returns: (next_state, reward, done)
        """
        if not self.current_state:
            raise ValueError("Environment not reset")
        
        # Get reward
        reward_key = (self.current_state.state_id, action.action_id)
        reward_value = self.reward_function.get(reward_key, 0.0)
        reward = Reward(value=reward_value)
        
        # Sample next state
        next_state = self._sample_next_state(self.current_state.state_id, action.action_id)
        
        # Check if terminal
        done = next_state.is_terminal if next_state else True
        
        # Update state
        self.current_state = next_state
        
        # Update statistics
        self.stats['total_steps'] += 1
        
        return next_state, reward, done
    
    def _sample_next_state(self, state_id: str, action_id: str) -> Optional[State]:
        """Sample next state from transition probabilities"""
        # Get all possible next states
        candidates = []
        
        for (s, a, ns), prob in self.transition_probs.items():
            if s == state_id and a == action_id:
                candidates.append((ns, prob))
        
        if not candidates:
            return None
        
        # Sample based on probabilities
        import random
        rand = random.random()
        cumulative = 0.0
        
        for next_state_id, prob in candidates:
            cumulative += prob
            if rand <= cumulative:
                return self.states.get(next_state_id)
        
        # Fallback
        return self.states.get(candidates[0][0])
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get environment statistics"""
        return self.stats.copy()


class ReinforcementLearningModule:
    """
    Main reinforcement learning module
    
    Manages RL training and learning
    """
    
    def __init__(self):
        # Environments
        self.environments: Dict[str, Environment] = {}
        
        # Episodes
        self.episodes: Dict[str, Episode] = {}
        
        # Current episode
        self.current_episode: Optional[Episode] = None
        
        # Statistics
        self.stats = {
            'total_episodes': 0,
            'total_steps': 0,
            'avg_episode_reward': 0.0,
            'avg_episode_length': 0.0
        }
    
    def add_environment(self, env: Environment) -> str:
        """Add environment"""
        self.environments[env.name] = env
        
        return env.name
    
    def start_episode(self, env_name: str = "env") -> Episode:
        """Start new episode"""
        env = self.environments.get(env_name)
        
        if not env:
            raise ValueError(f"Environment {env_name} not found")
        
        # Create episode
        trajectory = Trajectory(
            trajectory_id=f"traj_{uuid.uuid4().hex[:8]}"
        )
        
        episode = Episode(
            episode_id=f"episode_{uuid.uuid4().hex[:8]}",
            trajectory=trajectory
        )
        
        # Reset environment
        initial_state = env.reset()
        
        self.current_episode = episode
        self.episodes[episode.episode_id] = episode
        
        return episode
    
    def step(
        self,
        action: Action,
        env_name: str = "env"
    ) -> Tuple[State, Reward, bool]:
        """Take step in environment"""
        env = self.environments.get(env_name)
        
        if not env or not self.current_episode:
            raise ValueError("No active episode")
        
        # Get current state
        current_state = env.current_state
        
        # Take step
        next_state, reward, done = env.step(action)
        
        # Record in trajectory
        self.current_episode.trajectory.add_step(current_state, action, reward)
        
        # Update statistics
        self.stats['total_steps'] += 1
        
        return next_state, reward, done
    
    def end_episode(self) -> Episode:
        """End current episode"""
        if not self.current_episode:
            raise ValueError("No active episode")
        
        # Complete episode
        self.current_episode.complete()
        
        # Update statistics
        self.stats['total_episodes'] += 1
        n = self.stats['total_episodes']
        
        prev_avg_reward = self.stats['avg_episode_reward']
        self.stats['avg_episode_reward'] = (
            (prev_avg_reward * (n - 1) + self.current_episode.total_reward) / n
        )
        
        prev_avg_length = self.stats['avg_episode_length']
        self.stats['avg_episode_length'] = (
            (prev_avg_length * (n - 1) + self.current_episode.n_steps) / n
        )
        
        episode = self.current_episode
        self.current_episode = None
        
        return episode
    
    def run_episode(
        self,
        env_name: str,
        policy: Any,
        max_steps: int = 1000
    ) -> Episode:
        """Run complete episode with policy"""
        # Start episode
        episode = self.start_episode(env_name)
        env = self.environments[env_name]
        
        # Run until done or max steps
        for step in range(max_steps):
            # Select action from policy
            action = policy.select_action(env.current_state)
            
            # Take step
            next_state, reward, done = self.step(action, env_name)
            
            if done:
                break
        
        # End episode
        return self.end_episode()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get module statistics"""
        return self.stats.copy()
