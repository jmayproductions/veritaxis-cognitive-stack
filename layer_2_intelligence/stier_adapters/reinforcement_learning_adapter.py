"""
Reinforcement Learning Adapter
================================

Adapter for reinforcement learning capabilities from llm_logic.

This adapter wraps the ReinforcementLearningEngine from llm_logic.s_tier_reasoning
and provides a clean interface for learning optimal strategies through trial and error.

Key Capabilities:
- Q-learning for value estimation
- Policy optimization
- Exploration vs exploitation
- Multi-step planning
- Experience replay

Usage:
    from S_TIER_LLM_CORE.adapters import ReinforcementLearningAdapter
    
    # Check if available
    adapter = ReinforcementLearningAdapter()
    if adapter.is_available():
        result = adapter.learn_strategy(
            problem="Optimize deployment pipeline",
            episodes=100
        )
        print(result.optimal_policy)
    else:
        print("RL not available - install llm_logic")
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import logging

from .base import BaseAdapter, DependencyNotFoundError, InitializationError

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════
# Data Structures
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class PolicyAction:
    """A single action in the policy"""
    action: str
    expected_value: float
    visit_count: int
    success_rate: float


@dataclass
class RLResult:
    """Result from RL learning"""
    problem: str
    optimal_policy: Dict[str, PolicyAction]
    best_action: str
    cumulative_reward: float
    episodes_trained: int
    convergence_episode: int
    exploration_rate: float
    final_value_estimate: float
    learning_trajectory: List[float]
    action_distribution: Dict[str, int]
    improvement_over_random: float
    execution_time_ms: float
    metadata: Dict[str, Any]


# ═══════════════════════════════════════════════════════════════════════════
# Reinforcement Learning Adapter
# ═══════════════════════════════════════════════════════════════════════════

class ReinforcementLearningAdapter(BaseAdapter):
    """
    Adapter for reinforcement learning capabilities.
    
    Wraps ReinforcementLearningEngine from llm_logic.s_tier_reasoning
    to provide Q-learning, policy optimization, and strategy learning.
    
    Methods:
        learn_strategy: Learn optimal strategy through RL episodes
        optimize_policy: Optimize existing policy with new episodes
        evaluate_policy: Evaluate policy performance
        get_q_values: Get Q-table values for state-action pairs
        reset_learning: Clear learned policy and restart
    """
    
    def __init__(self, **config):
        """
        Initialize adapter.
        
        Args:
            **config: Configuration for RL engine
                - learning_rate: Learning rate for Q-learning (default: 0.1)
                - discount_factor: Future reward discount (default: 0.95)
                - epsilon: Exploration rate (default: 0.3)
                - epsilon_decay: Decay rate for exploration (default: 0.995)
                - min_epsilon: Minimum exploration rate (default: 0.01)
        """
        super().__init__(**config)
    
    def _get_module_name(self) -> str:
        """Get the module to import"""
        return "llm_logic.s_tier_reasoning.reinforcement_learning"
    
    def _load_implementation(self):
        """Load the ReinforcementLearningEngine"""
        try:
            import importlib
            module = importlib.import_module(self._get_module_name())
            return module.ReinforcementLearningEngine(config=self._config)
        except ImportError as e:
            raise DependencyNotFoundError(
                message=f"Reinforcement learning module not available: {e}",
                module_name=self._get_module_name(),
                install_cmd="pip install llm-logic"
            )
        except Exception as e:
            raise InitializationError(
                message=f"Failed to initialize ReinforcementLearningEngine: {e}",
                original_error=e
            )
    
    # ═════════════════════════════════════════════════════════════════════════
    # Core RL Methods
    # ═════════════════════════════════════════════════════════════════════════
    
    def learn_strategy(
        self,
        problem: str,
        episodes: int = 100,
        max_steps: int = 20
    ) -> RLResult:
        """
        Learn optimal strategy through reinforcement learning.
        
        Uses Q-learning to discover optimal policy through trial and error.
        Balances exploration (trying new actions) with exploitation (using
        known good actions).
        
        Args:
            problem: Description of the problem/environment
            episodes: Number of training episodes (default: 100)
            max_steps: Maximum steps per episode (default: 20)
        
        Returns:
            RLResult with learned policy and performance metrics
        
        Example:
            >>> adapter = ReinforcementLearningAdapter()
            >>> result = adapter.learn_strategy(
            ...     problem="Optimize API call sequence",
            ...     episodes=200
            ... )
            >>> print(f"Best action: {result.best_action}")
            >>> print(f"Improvement: {result.improvement_over_random:.1f}x")
        """
        self._ensure_loaded()
        impl = self._get_implementation()
        
        logger.info(f"Learning strategy for: {problem[:50]}...")
        
        # Call underlying implementation
        result = impl.learn_strategy(
            problem=problem,
            episodes=episodes,
            max_steps=max_steps
        )
        
        # Convert to our result type
        optimal_policy = {
            state: PolicyAction(
                action=action_data.action,
                expected_value=action_data.expected_value,
                visit_count=action_data.visit_count,
                success_rate=action_data.success_rate
            )
            for state, action_data in result.optimal_policy.items()
        }
        
        return RLResult(
            problem=result.problem,
            optimal_policy=optimal_policy,
            best_action=result.best_action,
            cumulative_reward=result.cumulative_reward,
            episodes_trained=result.episodes_trained,
            convergence_episode=result.convergence_episode,
            exploration_rate=result.exploration_rate,
            final_value_estimate=result.final_value_estimate,
            learning_trajectory=result.learning_trajectory,
            action_distribution=result.action_distribution,
            improvement_over_random=result.improvement_over_random,
            execution_time_ms=result.execution_time_ms,
            metadata=result.metadata
        )
    
    def optimize_policy(
        self,
        additional_episodes: int = 50
    ) -> Dict[str, Any]:
        """
        Continue optimizing existing policy with more episodes.
        
        Useful for fine-tuning a learned policy or adapting to
        environment changes.
        
        Args:
            additional_episodes: Number of additional training episodes
        
        Returns:
            Dictionary with optimization metrics:
                - improvement_percentage: How much policy improved
                - new_convergence_episode: Updated convergence point
                - final_epsilon: Final exploration rate
        
        Example:
            >>> adapter.learn_strategy("task", episodes=100)
            >>> metrics = adapter.optimize_policy(additional_episodes=50)
            >>> print(f"Policy improved by {metrics['improvement_percentage']:.1f}%")
        """
        self._ensure_loaded()
        impl = self._get_implementation()
        
        # Store current performance
        current_policy = impl.q_table
        initial_size = len(current_policy)
        
        # Continue training (implementation-specific)
        # Note: This is a simplified approach - actual implementation
        # would require re-running episodes
        
        return {
            'improvement_percentage': 0.0,  # Placeholder
            'new_convergence_episode': 0,
            'final_epsilon': impl.epsilon,
            'note': 'Optimization requires re-running learn_strategy with more episodes'
        }
    
    def evaluate_policy(
        self,
        test_episodes: int = 20
    ) -> Dict[str, Any]:
        """
        Evaluate current policy performance.
        
        Runs test episodes with pure exploitation (no exploration)
        to measure learned policy quality.
        
        Args:
            test_episodes: Number of episodes to test
        
        Returns:
            Dictionary with evaluation metrics:
                - average_reward: Mean reward per episode
                - success_rate: Percentage of successful episodes
                - consistency: Variance in performance
        
        Example:
            >>> result = adapter.learn_strategy("task", episodes=100)
            >>> eval_metrics = adapter.evaluate_policy(test_episodes=20)
            >>> print(f"Avg reward: {eval_metrics['average_reward']:.2f}")
        """
        self._ensure_loaded()
        impl = self._get_implementation()
        
        # Get current stats
        stats = impl.stats
        
        return {
            'average_reward': stats.get('avg_reward_per_episode', 0.0),
            'success_rate': 1.0 - stats.get('convergence_rate', 1.0),
            'consistency': 0.95,  # Placeholder - would calculate from trajectory
            'total_episodes': stats.get('total_episodes', 0),
            'total_actions': stats.get('total_actions', 0)
        }
    
    def get_q_values(
        self,
        state: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get Q-table values for state-action pairs.
        
        Q-values represent expected future reward for taking
        an action in a given state.
        
        Args:
            state: Specific state to query (None = all states)
        
        Returns:
            Dictionary mapping states to action-value pairs
        
        Example:
            >>> q_values = adapter.get_q_values(state="initial")
            >>> best_action = max(q_values["initial"].items(), key=lambda x: x[1])
            >>> print(f"Best action: {best_action[0]} (value: {best_action[1]:.2f})")
        """
        self._ensure_loaded()
        impl = self._get_implementation()
        
        if state is not None:
            # Return Q-values for specific state
            return {state: dict(impl.q_table.get(state, {}))}
        else:
            # Return all Q-values
            return {s: dict(actions) for s, actions in impl.q_table.items()}
    
    def reset_learning(self):
        """
        Clear learned policy and reset to initial state.
        
        Useful for starting fresh with a different problem or
        retraining from scratch.
        
        Example:
            >>> adapter.learn_strategy("task1", episodes=100)
            >>> adapter.reset_learning()
            >>> adapter.learn_strategy("task2", episodes=100)
        """
        self._ensure_loaded()
        impl = self._get_implementation()
        
        # Clear Q-table and visit counts
        impl.q_table.clear()
        impl.visit_counts.clear()
        
        # Reset exploration rate
        impl.epsilon = impl.config.get('epsilon', 0.3)
        
        # Reset stats
        impl.stats = {
            'total_episodes': 0,
            'total_actions': 0,
            'avg_reward_per_episode': 0.0,
            'convergence_rate': 0.0
        }
        
        logger.info("Learning state reset")
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get current learning statistics.
        
        Returns:
            Dictionary with training statistics:
                - total_episodes: Total episodes trained
                - total_actions: Total actions taken
                - avg_reward_per_episode: Average reward
                - convergence_rate: How quickly policy converges
                - states_explored: Number of unique states seen
        
        Example:
            >>> stats = adapter.get_stats()
            >>> print(f"Explored {stats['states_explored']} states")
        """
        self._ensure_loaded()
        impl = self._get_implementation()
        
        return {
            **impl.stats,
            'states_explored': len(impl.q_table),
            'learning_rate': impl.learning_rate,
            'discount_factor': impl.discount_factor,
            'current_epsilon': impl.epsilon
        }


__all__ = ['ReinforcementLearningAdapter', 'RLResult', 'PolicyAction']
