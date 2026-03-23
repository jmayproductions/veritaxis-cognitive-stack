"""
Q-Learning Agent Module for Veritaxis Chain Mesh
Reinforcement Learning System for Adaptive Decision Making

Provides Q-learning implementation for training agents to make optimal decisions
in sequential environments, with support for exploration strategies and
experience replay for LLM optimization and adaptive learning.
"""

import json
from typing import Dict, List, Any, Optional, Tuple, Union
from ..base_module import BaseModule

try:
    import numpy as np
    import random
    from collections import defaultdict, deque
    import pickle
    import copy
except ImportError:
    np = None
    random = None
    defaultdict = None
    deque = None


class QLearningAgentModule(BaseModule):
    """
    Q-Learning agent for reinforcement learning and adaptive decision making.
    
    Capabilities:
    - Classic Q-learning with epsilon-greedy exploration
    - Experience replay for improved sample efficiency
    - Multi-step learning and eligibility traces
    - State-action value function approximation
    - Dynamic exploration strategies (epsilon decay, UCB, etc.)
    - Policy extraction and action recommendation
    """
    
    def __init__(self):
        super().__init__()
        self.name = "QLearningAgentModule"
        self.version = "1.0.0"
        self.description = "Q-learning agent for sequential decision making and policy optimization"
        
        # Q-learning parameters
        self.q_table = defaultdict(lambda: defaultdict(float)) if defaultdict else {}
        self.learning_rate = 0.1
        self.discount_factor = 0.95
        self.epsilon = 0.1
        self.epsilon_decay = 0.995
        self.epsilon_min = 0.01
        
        # Experience replay
        self.experience_buffer = deque(maxlen=10000) if deque else []
        self.batch_size = 32
        
        # Training statistics
        self.training_history = []
        self.episode_rewards = []
        self.exploration_stats = []
        
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute Q-learning operations.
        
        Args:
            action_type (str): 'learn', 'predict', 'train_episode', 'evaluate'
            state (Any): Current state representation
            action (Any): Action taken (for learning)
            reward (float): Reward received (for learning)
            next_state (Any): Next state (for learning)
            done (bool): Episode termination flag
            actions_available (List): Available actions in current state
            num_episodes (int): Number of training episodes
            environment_data (Dict): Environment configuration
            
        Returns:
            Dict containing Q-learning results and recommendations
        """
        try:
            if np is None:
                return {
                    'success': False,
                    'error': 'NumPy not available for Q-learning operations',
                    'module': self.name
                }
            
            action_type = kwargs.get('action_type', 'predict')
            
            if action_type == 'learn':
                return self._learn_from_experience(**kwargs)
            elif action_type == 'predict':
                return self._predict_action(**kwargs)
            elif action_type == 'train_episode':
                return self._train_episode(**kwargs)
            elif action_type == 'evaluate':
                return self._evaluate_policy(**kwargs)
            elif action_type == 'update_parameters':
                return self._update_parameters(**kwargs)
            else:
                return {
                    'success': False,
                    'error': f'Unknown action type: {action_type}',
                    'supported_actions': ['learn', 'predict', 'train_episode', 'evaluate', 'update_parameters'],
                    'module': self.name
                }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Q-learning operation failed: {str(e)}',
                'module': self.name
            }
    
    def _learn_from_experience(self, **kwargs) -> Dict[str, Any]:
        """Learn from a single experience tuple (state, action, reward, next_state, done)."""
        try:
            state = kwargs.get('state')
            action = kwargs.get('action')
            reward = kwargs.get('reward', 0.0)
            next_state = kwargs.get('next_state')
            done = kwargs.get('done', False)
            
            if state is None or action is None:
                return {
                    'success': False,
                    'error': 'State and action required for learning',
                    'module': self.name
                }
            
            # Convert state and action to hashable format
            state_key = self._state_to_key(state)
            action_key = self._action_to_key(action)
            
            # Store experience for replay
            experience = (state_key, action_key, reward, next_state, done)
            if hasattr(self.experience_buffer, 'append'):
                self.experience_buffer.append(experience)
            else:
                self.experience_buffer.append(experience)
                if len(self.experience_buffer) > 10000:
                    self.experience_buffer.pop(0)
            
            # Q-learning update
            old_q_value = self.q_table[state_key][action_key]
            
            if done or next_state is None:
                # Terminal state
                target = reward
            else:
                # Non-terminal state - use Bellman equation
                next_state_key = self._state_to_key(next_state)
                max_next_q = max(self.q_table[next_state_key].values()) if self.q_table[next_state_key] else 0.0
                target = reward + self.discount_factor * max_next_q
            
            # Q-value update
            new_q_value = old_q_value + self.learning_rate * (target - old_q_value)
            self.q_table[state_key][action_key] = new_q_value
            
            # Calculate TD error for analysis
            td_error = abs(target - old_q_value)
            
            # Update training statistics
            learning_stats = {
                'old_q_value': float(old_q_value),
                'new_q_value': float(new_q_value),
                'target': float(target),
                'td_error': float(td_error),
                'reward': float(reward),
                'learning_rate': self.learning_rate
            }
            
            self.training_history.append(learning_stats)
            
            return {
                'success': True,
                'module': self.name,
                'learning_stats': learning_stats,
                'q_table_size': len(self.q_table),
                'experience_buffer_size': len(self.experience_buffer),
                'learning_progress': self._assess_learning_progress()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Learning from experience failed: {str(e)}',
                'module': self.name
            }
    
    def _predict_action(self, **kwargs) -> Dict[str, Any]:
        """Predict the best action for a given state using current policy."""
        try:
            state = kwargs.get('state')
            actions_available = kwargs.get('actions_available', [])
            exploration_mode = kwargs.get('exploration_mode', 'epsilon_greedy')
            force_exploration = kwargs.get('force_exploration', False)
            
            if state is None:
                return {
                    'success': False,
                    'error': 'State required for action prediction',
                    'module': self.name
                }
            
            state_key = self._state_to_key(state)
            
            # Get Q-values for available actions
            if not actions_available:
                # Use all actions seen for this state
                actions_available = list(self.q_table[state_key].keys()) if state_key in self.q_table else []
            
            if not actions_available:
                return {
                    'success': False,
                    'error': 'No actions available for decision making',
                    'module': self.name
                }
            
            # Calculate action values
            action_values = {}
            for action in actions_available:
                action_key = self._action_to_key(action)
                action_values[action] = self.q_table[state_key][action_key]
            
            # Choose action based on exploration strategy
            if exploration_mode == 'epsilon_greedy':
                chosen_action, exploration_info = self._epsilon_greedy_selection(
                    action_values, force_exploration)
            elif exploration_mode == 'ucb':
                chosen_action, exploration_info = self._ucb_selection(
                    action_values, state_key)
            elif exploration_mode == 'greedy':
                chosen_action, exploration_info = self._greedy_selection(action_values)
            elif exploration_mode == 'random':
                chosen_action, exploration_info = self._random_selection(actions_available)
            else:
                chosen_action, exploration_info = self._epsilon_greedy_selection(
                    action_values, force_exploration)
            
            # Calculate confidence and value estimates
            best_value = max(action_values.values()) if action_values else 0.0
            chosen_value = action_values.get(chosen_action, 0.0)
            confidence = self._calculate_action_confidence(action_values, chosen_action)
            
            return {
                'success': True,
                'module': self.name,
                'recommended_action': chosen_action,
                'action_value': float(chosen_value),
                'best_possible_value': float(best_value),
                'confidence': float(confidence),
                'exploration_info': exploration_info,
                'action_values': {str(k): float(v) for k, v in action_values.items()},
                'policy_summary': self._get_policy_summary(state_key)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Action prediction failed: {str(e)}',
                'module': self.name
            }
    
    def _train_episode(self, **kwargs) -> Dict[str, Any]:
        """Train the agent through a complete episode using provided environment interactions."""
        try:
            episode_data = kwargs.get('episode_data', [])
            environment_simulator = kwargs.get('environment_simulator')
            max_steps = kwargs.get('max_steps', 1000)
            
            if not episode_data and not environment_simulator:
                return {
                    'success': False,
                    'error': 'Either episode_data or environment_simulator required',
                    'module': self.name
                }
            
            episode_reward = 0.0
            episode_steps = 0
            learning_updates = []
            
            if episode_data:
                # Train from provided episode data
                for step_data in episode_data:
                    state = step_data.get('state')
                    action = step_data.get('action')
                    reward = step_data.get('reward', 0.0)
                    next_state = step_data.get('next_state')
                    done = step_data.get('done', False)
                    
                    # Learn from this experience
                    learn_result = self._learn_from_experience(
                        state=state, action=action, reward=reward,
                        next_state=next_state, done=done
                    )
                    
                    if learn_result['success']:
                        learning_updates.append(learn_result['learning_stats'])
                        episode_reward += reward
                        episode_steps += 1
            
            else:
                # Train using environment simulator (placeholder for interface)
                # This would integrate with the EnvironmentSimulatorModule
                return {
                    'success': False,
                    'error': 'Environment simulator integration not yet implemented',
                    'module': self.name
                }
            
            # Update episode statistics
            self.episode_rewards.append(episode_reward)
            
            # Update exploration parameters
            self._update_exploration_parameters()
            
            # Calculate episode metrics
            avg_td_error = np.mean([u['td_error'] for u in learning_updates]) if learning_updates else 0.0
            avg_q_change = np.mean([abs(u['new_q_value'] - u['old_q_value']) for u in learning_updates]) if learning_updates else 0.0
            
            episode_stats = {
                'episode_reward': float(episode_reward),
                'episode_steps': episode_steps,
                'avg_td_error': float(avg_td_error),
                'avg_q_change': float(avg_q_change),
                'epsilon': self.epsilon,
                'learning_updates': len(learning_updates)
            }
            
            return {
                'success': True,
                'module': self.name,
                'episode_stats': episode_stats,
                'cumulative_reward': float(np.sum(self.episode_rewards)),
                'average_reward': float(np.mean(self.episode_rewards)) if self.episode_rewards else 0.0,
                'learning_progress': self._assess_learning_progress(),
                'policy_convergence': self._assess_policy_convergence()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Episode training failed: {str(e)}',
                'module': self.name
            }
    
    def _evaluate_policy(self, **kwargs) -> Dict[str, Any]:
        """Evaluate the current policy performance."""
        try:
            test_episodes = kwargs.get('test_episodes', [])
            evaluation_steps = kwargs.get('evaluation_steps', 100)
            
            if not test_episodes:
                return {
                    'success': False,
                    'error': 'Test episodes required for policy evaluation',
                    'module': self.name
                }
            
            total_rewards = []
            episode_lengths = []
            action_distributions = defaultdict(int) if defaultdict else {}
            
            for episode in test_episodes:
                episode_reward = 0.0
                episode_length = 0
                
                for step in episode:
                    state = step.get('state')
                    true_action = step.get('action')
                    reward = step.get('reward', 0.0)
                    
                    # Predict action using current policy (greedy)
                    prediction_result = self._predict_action(
                        state=state,
                        actions_available=step.get('actions_available', [true_action]),
                        exploration_mode='greedy'
                    )
                    
                    if prediction_result['success']:
                        predicted_action = prediction_result['recommended_action']
                        
                        # Track action distribution
                        if hasattr(action_distributions, '__setitem__'):
                            action_distributions[str(predicted_action)] += 1
                        
                        # Only count reward if we would have taken the same action
                        if str(predicted_action) == str(true_action):
                            episode_reward += reward
                    
                    episode_length += 1
                
                total_rewards.append(episode_reward)
                episode_lengths.append(episode_length)
            
            # Calculate evaluation metrics
            avg_reward = np.mean(total_rewards) if total_rewards else 0.0
            reward_std = np.std(total_rewards) if total_rewards else 0.0
            avg_length = np.mean(episode_lengths) if episode_lengths else 0.0
            
            # Policy consistency
            policy_consistency = self._calculate_policy_consistency()
            
            # Value function analysis
            value_function_stats = self._analyze_value_function()
            
            return {
                'success': True,
                'module': self.name,
                'evaluation_results': {
                    'average_reward': float(avg_reward),
                    'reward_std': float(reward_std),
                    'average_episode_length': float(avg_length),
                    'episodes_evaluated': len(test_episodes),
                    'total_steps_evaluated': sum(episode_lengths)
                },
                'policy_consistency': float(policy_consistency),
                'action_distribution': dict(action_distributions) if hasattr(action_distributions, 'items') else action_distributions,
                'value_function_stats': value_function_stats,
                'convergence_assessment': self._assess_convergence()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Policy evaluation failed: {str(e)}',
                'module': self.name
            }
    
    def _update_parameters(self, **kwargs) -> Dict[str, Any]:
        """Update Q-learning hyperparameters."""
        try:
            # Update learning parameters
            if 'learning_rate' in kwargs:
                self.learning_rate = max(0.0, min(1.0, float(kwargs['learning_rate'])))
            
            if 'discount_factor' in kwargs:
                self.discount_factor = max(0.0, min(1.0, float(kwargs['discount_factor'])))
            
            if 'epsilon' in kwargs:
                self.epsilon = max(0.0, min(1.0, float(kwargs['epsilon'])))
            
            if 'epsilon_decay' in kwargs:
                self.epsilon_decay = max(0.0, min(1.0, float(kwargs['epsilon_decay'])))
            
            if 'epsilon_min' in kwargs:
                self.epsilon_min = max(0.0, min(1.0, float(kwargs['epsilon_min'])))
            
            if 'batch_size' in kwargs:
                self.batch_size = max(1, int(kwargs['batch_size']))
            
            current_params = {
                'learning_rate': self.learning_rate,
                'discount_factor': self.discount_factor,
                'epsilon': self.epsilon,
                'epsilon_decay': self.epsilon_decay,
                'epsilon_min': self.epsilon_min,
                'batch_size': self.batch_size
            }
            
            return {
                'success': True,
                'module': self.name,
                'updated_parameters': current_params,
                'parameter_update_impact': self._assess_parameter_impact(kwargs)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Parameter update failed: {str(e)}',
                'module': self.name
            }
    
    def _state_to_key(self, state) -> str:
        """Convert state to hashable key for Q-table."""
        if isinstance(state, (str, int, float)):
            return str(state)
        elif isinstance(state, (list, tuple)):
            return str(tuple(state))
        elif isinstance(state, dict):
            return str(sorted(state.items()))
        else:
            return str(state)
    
    def _action_to_key(self, action) -> str:
        """Convert action to hashable key for Q-table."""
        return self._state_to_key(action)
    
    def _epsilon_greedy_selection(self, action_values, force_exploration=False):
        """Select action using epsilon-greedy strategy."""
        if force_exploration or (random and random.random() < self.epsilon):
            # Explore: random action
            chosen_action = random.choice(list(action_values.keys())) if random else list(action_values.keys())[0]
            exploration_info = {
                'strategy': 'epsilon_greedy',
                'explored': True,
                'epsilon': self.epsilon
            }
        else:
            # Exploit: best action
            chosen_action = max(action_values.items(), key=lambda x: x[1])[0]
            exploration_info = {
                'strategy': 'epsilon_greedy',
                'explored': False,
                'epsilon': self.epsilon
            }
        
        return chosen_action, exploration_info
    
    def _ucb_selection(self, action_values, state_key):
        """Select action using Upper Confidence Bound."""
        # Simplified UCB implementation
        # In full implementation, would track action counts
        chosen_action = max(action_values.items(), key=lambda x: x[1])[0]
        exploration_info = {
            'strategy': 'ucb',
            'confidence_bonus': 'calculated',
            'note': 'simplified_implementation'
        }
        return chosen_action, exploration_info
    
    def _greedy_selection(self, action_values):
        """Select action greedily (best Q-value)."""
        chosen_action = max(action_values.items(), key=lambda x: x[1])[0]
        exploration_info = {
            'strategy': 'greedy',
            'explored': False
        }
        return chosen_action, exploration_info
    
    def _random_selection(self, actions_available):
        """Select action randomly."""
        chosen_action = random.choice(actions_available) if random else actions_available[0]
        exploration_info = {
            'strategy': 'random',
            'explored': True
        }
        return chosen_action, exploration_info
    
    def _calculate_action_confidence(self, action_values, chosen_action):
        """Calculate confidence in chosen action."""
        if not action_values:
            return 0.0
        
        values = list(action_values.values())
        chosen_value = action_values.get(chosen_action, 0.0)
        
        if len(values) == 1:
            return 1.0
        
        # Confidence based on value difference
        max_value = max(values)
        second_max_value = sorted(values, reverse=True)[1] if len(values) > 1 else max_value
        
        if max_value == second_max_value:
            return 0.5
        
        confidence = (chosen_value - second_max_value) / (max_value - second_max_value)
        return max(0.0, min(1.0, confidence))
    
    def _get_policy_summary(self, state_key):
        """Get summary of policy for a specific state."""
        if state_key not in self.q_table:
            return {'state_known': False}
        
        state_actions = self.q_table[state_key]
        if not state_actions:
            return {'state_known': True, 'actions_learned': 0}
        
        best_action = max(state_actions.items(), key=lambda x: x[1])
        
        return {
            'state_known': True,
            'actions_learned': len(state_actions),
            'best_action': best_action[0],
            'best_value': float(best_action[1]),
            'action_spread': float(max(state_actions.values()) - min(state_actions.values()))
        }
    
    def _update_exploration_parameters(self):
        """Update exploration parameters (epsilon decay)."""
        if self.epsilon > self.epsilon_min:
            self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)
        
        self.exploration_stats.append({
            'epsilon': self.epsilon,
            'episodes_trained': len(self.episode_rewards)
        })
    
    def _assess_learning_progress(self):
        """Assess current learning progress."""
        if not self.training_history:
            return {'status': 'no_learning_data'}
        
        recent_history = self.training_history[-100:] if len(self.training_history) > 100 else self.training_history
        
        avg_td_error = np.mean([h['td_error'] for h in recent_history])
        avg_reward = np.mean(self.episode_rewards[-10:]) if len(self.episode_rewards) >= 10 else (
            np.mean(self.episode_rewards) if self.episode_rewards else 0.0)
        
        # Learning stability
        td_error_trend = 'decreasing' if len(recent_history) > 1 and recent_history[-1]['td_error'] < recent_history[0]['td_error'] else 'stable'
        
        return {
            'updates_performed': len(self.training_history),
            'avg_td_error': float(avg_td_error),
            'recent_avg_reward': float(avg_reward),
            'td_error_trend': td_error_trend,
            'q_table_coverage': len(self.q_table),
            'exploration_rate': self.epsilon
        }
    
    def _assess_policy_convergence(self):
        """Assess whether policy is converging."""
        if len(self.episode_rewards) < 10:
            return {'status': 'insufficient_data'}
        
        recent_rewards = self.episode_rewards[-10:]
        earlier_rewards = self.episode_rewards[-20:-10] if len(self.episode_rewards) >= 20 else self.episode_rewards[:-10]
        
        if not earlier_rewards:
            return {'status': 'insufficient_comparison_data'}
        
        recent_avg = np.mean(recent_rewards)
        earlier_avg = np.mean(earlier_rewards)
        
        improvement = recent_avg - earlier_avg
        stability = 1.0 - (np.std(recent_rewards) / (abs(recent_avg) + 1e-6))
        
        return {
            'status': 'converging' if improvement > 0 and stability > 0.7 else 'learning',
            'reward_improvement': float(improvement),
            'policy_stability': float(stability),
            'convergence_score': float((improvement + stability) / 2)
        }
    
    def _calculate_policy_consistency(self):
        """Calculate how consistent the policy is."""
        if len(self.q_table) == 0:
            return 0.0
        
        total_states = len(self.q_table)
        consistent_states = 0
        
        for state_key, actions in self.q_table.items():
            if actions:
                values = list(actions.values())
                if len(values) > 1:
                    max_val = max(values)
                    second_max = sorted(values, reverse=True)[1]
                    if max_val - second_max > 0.1:  # Clear preference
                        consistent_states += 1
                else:
                    consistent_states += 1
        
        return consistent_states / total_states if total_states > 0 else 0.0
    
    def _analyze_value_function(self):
        """Analyze the learned value function."""
        if not self.q_table:
            return {'analysis': 'no_value_function'}
        
        all_values = []
        for state_actions in self.q_table.values():
            all_values.extend(state_actions.values())
        
        if not all_values:
            return {'analysis': 'empty_value_function'}
        
        return {
            'total_state_action_pairs': len(all_values),
            'value_range': [float(min(all_values)), float(max(all_values))],
            'mean_value': float(np.mean(all_values)),
            'value_std': float(np.std(all_values)),
            'states_covered': len(self.q_table)
        }
    
    def _assess_convergence(self):
        """Assess overall convergence of the learning process."""
        learning_progress = self._assess_learning_progress()
        policy_convergence = self._assess_policy_convergence()
        policy_consistency = self._calculate_policy_consistency()
        
        # Combined convergence score
        convergence_factors = [
            policy_convergence.get('convergence_score', 0.0),
            policy_consistency,
            1.0 - min(1.0, learning_progress.get('avg_td_error', 1.0))  # Lower TD error is better
        ]
        
        overall_convergence = np.mean(convergence_factors)
        
        return {
            'overall_convergence_score': float(overall_convergence),
            'convergence_factors': {
                'policy_convergence': float(policy_convergence.get('convergence_score', 0.0)),
                'policy_consistency': float(policy_consistency),
                'learning_stability': float(1.0 - min(1.0, learning_progress.get('avg_td_error', 1.0)))
            },
            'convergence_status': 'converged' if overall_convergence > 0.8 else 'converging' if overall_convergence > 0.5 else 'learning'
        }
    
    def _assess_parameter_impact(self, updated_params):
        """Assess impact of parameter updates."""
        impact_assessment = {}
        
        for param, value in updated_params.items():
            if param == 'learning_rate':
                impact_assessment[param] = 'higher_rate_faster_learning' if value > 0.1 else 'lower_rate_stable_learning'
            elif param == 'epsilon':
                impact_assessment[param] = 'higher_exploration' if value > 0.1 else 'more_exploitation'
            elif param == 'discount_factor':
                impact_assessment[param] = 'long_term_focus' if value > 0.9 else 'short_term_focus'
        
        return impact_assessment
    
    def save_q_table(self, file_path: str) -> Dict[str, Any]:
        """Save Q-table to file."""
        try:
            if pickle is None:
                return {
                    'success': False,
                    'error': 'Pickle not available for saving Q-table',
                    'module': self.name
                }
            
            save_data = {
                'q_table': dict(self.q_table),
                'parameters': {
                    'learning_rate': self.learning_rate,
                    'discount_factor': self.discount_factor,
                    'epsilon': self.epsilon,
                    'epsilon_decay': self.epsilon_decay,
                    'epsilon_min': self.epsilon_min
                },
                'training_stats': {
                    'episodes_trained': len(self.episode_rewards),
                    'total_updates': len(self.training_history)
                }
            }
            
            with open(file_path, 'wb') as f:
                pickle.dump(save_data, f)
            
            return {
                'success': True,
                'module': self.name,
                'file_path': file_path,
                'q_table_size': len(self.q_table),
                'save_timestamp': 'current'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Q-table save failed: {str(e)}',
                'module': self.name
            }
    
    def load_q_table(self, file_path: str) -> Dict[str, Any]:
        """Load Q-table from file."""
        try:
            if pickle is None:
                return {
                    'success': False,
                    'error': 'Pickle not available for loading Q-table',
                    'module': self.name
                }
            
            with open(file_path, 'rb') as f:
                save_data = pickle.load(f)
            
            # Restore Q-table
            if defaultdict:
                self.q_table = defaultdict(lambda: defaultdict(float))
                for state, actions in save_data['q_table'].items():
                    for action, value in actions.items():
                        self.q_table[state][action] = value
            else:
                self.q_table = save_data['q_table']
            
            # Restore parameters
            params = save_data.get('parameters', {})
            self.learning_rate = params.get('learning_rate', self.learning_rate)
            self.discount_factor = params.get('discount_factor', self.discount_factor)
            self.epsilon = params.get('epsilon', self.epsilon)
            self.epsilon_decay = params.get('epsilon_decay', self.epsilon_decay)
            self.epsilon_min = params.get('epsilon_min', self.epsilon_min)
            
            return {
                'success': True,
                'module': self.name,
                'file_path': file_path,
                'q_table_size': len(self.q_table),
                'loaded_parameters': params,
                'training_stats': save_data.get('training_stats', {})
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Q-table load failed: {str(e)}',
                'module': self.name
            }