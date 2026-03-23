"""
Policy Optimizer Module for Veritaxis Chain Mesh
Reinforcement Learning System for Advanced Policy Optimization

Provides policy gradient methods and advanced optimization techniques including
Actor-Critic, PPO-style updates, and policy search for LLM fine-tuning and
adaptive decision making in complex environments.
"""

import json
from typing import Dict, List, Any, Optional, Tuple, Union, Callable
from ..base_module import BaseModule

try:
    import numpy as np
    import random
    from collections import deque, defaultdict
    import copy
    import math
except ImportError:
    np = None
    random = None
    deque = None
    defaultdict = None


class PolicyOptimizerModule(BaseModule):
    """
    Policy optimization module for advanced reinforcement learning.
    
    Capabilities:
    - Policy gradient estimation and updates
    - Actor-Critic architecture with value function approximation
    - Proximal Policy Optimization (PPO) style updates
    - Trust region methods for stable policy improvement
    - Advantage estimation and baseline subtraction
    - Policy rollout generation and analysis
    """
    
    def __init__(self):
        super().__init__()
        self.name = "PolicyOptimizerModule"
        self.version = "1.0.0"
        self.description = "Advanced policy optimization for reinforcement learning"
        
        # Policy representation (simplified tabular for demonstration)
        self.policy_table = defaultdict(lambda: defaultdict(float)) if defaultdict else {}
        self.value_function = defaultdict(float) if defaultdict else {}
        
        # Optimizer parameters
        self.policy_learning_rate = 0.01
        self.value_learning_rate = 0.05
        self.discount_factor = 0.99
        self.gae_lambda = 0.95  # Generalized Advantage Estimation
        self.clip_epsilon = 0.2  # PPO clipping parameter
        self.entropy_coefficient = 0.01
        
        # Experience storage for policy updates
        self.trajectory_buffer = deque(maxlen=1000) if deque else []
        self.optimization_history = []
        
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute policy optimization operations.
        
        Args:
            operation (str): 'optimize_policy', 'evaluate_policy', 'generate_rollout', 'update_value_function'
            trajectory_data (List): Episode trajectory data
            states (List): State sequence
            actions (List): Action sequence  
            rewards (List): Reward sequence
            policy_type (str): 'stochastic', 'deterministic'
            optimization_method (str): 'policy_gradient', 'actor_critic', 'ppo'
            baseline_method (str): 'none', 'average_reward', 'value_function'
            
        Returns:
            Dict containing optimization results and policy improvements
        """
        try:
            if np is None:
                return {
                    'success': False,
                    'error': 'NumPy not available for policy optimization',
                    'module': self.name
                }
            
            operation = kwargs.get('operation', 'optimize_policy')
            
            if operation == 'optimize_policy':
                return self._optimize_policy(**kwargs)
            elif operation == 'evaluate_policy':
                return self._evaluate_policy(**kwargs)
            elif operation == 'generate_rollout':
                return self._generate_rollout(**kwargs)
            elif operation == 'update_value_function':
                return self._update_value_function(**kwargs)
            elif operation == 'calculate_advantages':
                return self._calculate_advantages(**kwargs)
            else:
                return {
                    'success': False,
                    'error': f'Unknown operation: {operation}',
                    'supported_operations': ['optimize_policy', 'evaluate_policy', 'generate_rollout', 
                                           'update_value_function', 'calculate_advantages'],
                    'module': self.name
                }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Policy optimization failed: {str(e)}',
                'module': self.name
            }
    
    def _optimize_policy(self, **kwargs) -> Dict[str, Any]:
        """Optimize policy using specified method."""
        try:
            trajectory_data = kwargs.get('trajectory_data', [])
            optimization_method = kwargs.get('optimization_method', 'policy_gradient')
            baseline_method = kwargs.get('baseline_method', 'value_function')
            
            if not trajectory_data:
                return {
                    'success': False,
                    'error': 'Trajectory data required for policy optimization',
                    'module': self.name
                }
            
            # Process trajectories
            processed_trajectories = self._process_trajectories(trajectory_data)
            
            # Calculate advantages based on baseline method
            advantages = self._calculate_trajectory_advantages(
                processed_trajectories, baseline_method)
            
            # Perform policy update based on method
            if optimization_method == 'policy_gradient':
                update_result = self._vanilla_policy_gradient_update(
                    processed_trajectories, advantages)
            elif optimization_method == 'actor_critic':
                update_result = self._actor_critic_update(
                    processed_trajectories, advantages)
            elif optimization_method == 'ppo':
                update_result = self._ppo_update(
                    processed_trajectories, advantages)
            else:
                return {
                    'success': False,
                    'error': f'Unknown optimization method: {optimization_method}',
                    'module': self.name
                }
            
            # Update value function if using it as baseline
            if baseline_method == 'value_function':
                value_update = self._update_value_function_from_trajectories(processed_trajectories)
                update_result['value_function_update'] = value_update
            
            # Store optimization history
            optimization_record = {
                'method': optimization_method,
                'baseline': baseline_method,
                'trajectories_used': len(processed_trajectories),
                'policy_improvement': update_result.get('policy_improvement', 0.0),
                'average_advantage': float(np.mean(advantages)) if advantages else 0.0
            }
            self.optimization_history.append(optimization_record)
            
            return {
                'success': True,
                'module': self.name,
                'optimization_result': update_result,
                'optimization_record': optimization_record,
                'policy_summary': self._get_policy_summary(),
                'convergence_metrics': self._assess_policy_convergence()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Policy optimization failed: {str(e)}',
                'module': self.name
            }
    
    def _evaluate_policy(self, **kwargs) -> Dict[str, Any]:
        """Evaluate current policy performance."""
        try:
            evaluation_trajectories = kwargs.get('evaluation_trajectories', [])
            policy_type = kwargs.get('policy_type', 'stochastic')
            
            if not evaluation_trajectories:
                return {
                    'success': False,
                    'error': 'Evaluation trajectories required',
                    'module': self.name
                }
            
            total_returns = []
            trajectory_lengths = []
            action_entropies = []
            value_estimates = []
            
            for trajectory in evaluation_trajectories:
                # Calculate return for this trajectory
                trajectory_return = 0.0
                discounted_return = 0.0
                
                for i, step in enumerate(trajectory):
                    reward = step.get('reward', 0.0)
                    trajectory_return += reward
                    discounted_return += reward * (self.discount_factor ** i)
                
                total_returns.append(trajectory_return)
                trajectory_lengths.append(len(trajectory))
                
                # Calculate policy entropy and value estimates
                if trajectory:
                    first_state = trajectory[0].get('state')
                    if first_state:
                        state_key = self._state_to_key(first_state)
                        
                        # Policy entropy
                        policy_probs = self._get_action_probabilities(state_key)
                        entropy = self._calculate_entropy(policy_probs)
                        action_entropies.append(entropy)
                        
                        # Value estimate
                        value_estimate = self.value_function.get(state_key, 0.0)
                        value_estimates.append(value_estimate)
            
            # Calculate evaluation metrics
            evaluation_metrics = {
                'average_return': float(np.mean(total_returns)) if total_returns else 0.0,
                'return_std': float(np.std(total_returns)) if total_returns else 0.0,
                'average_length': float(np.mean(trajectory_lengths)) if trajectory_lengths else 0.0,
                'average_entropy': float(np.mean(action_entropies)) if action_entropies else 0.0,
                'average_value_estimate': float(np.mean(value_estimates)) if value_estimates else 0.0,
                'trajectories_evaluated': len(evaluation_trajectories)
            }
            
            # Policy quality assessment
            policy_quality = self._assess_policy_quality(evaluation_metrics)
            
            return {
                'success': True,
                'module': self.name,
                'evaluation_metrics': evaluation_metrics,
                'policy_quality': policy_quality,
                'performance_trends': self._analyze_performance_trends(),
                'recommendations': self._generate_optimization_recommendations(evaluation_metrics)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Policy evaluation failed: {str(e)}',
                'module': self.name
            }
    
    def _generate_rollout(self, **kwargs) -> Dict[str, Any]:
        """Generate policy rollout for specified environment."""
        try:
            initial_state = kwargs.get('initial_state')
            max_steps = kwargs.get('max_steps', 100)
            environment_simulator = kwargs.get('environment_simulator')
            rollout_type = kwargs.get('rollout_type', 'stochastic')
            
            if initial_state is None:
                return {
                    'success': False,
                    'error': 'Initial state required for rollout generation',
                    'module': self.name
                }
            
            # Generate rollout using current policy
            rollout_trajectory = []
            current_state = initial_state
            total_reward = 0.0
            
            for step in range(max_steps):
                # Get action from policy
                action_result = self._sample_action_from_policy(current_state, rollout_type)
                
                if not action_result['success']:
                    break
                
                action = action_result['action']
                action_prob = action_result['probability']
                
                # Simulate environment step (placeholder - would integrate with environment simulator)
                if environment_simulator:
                    # Would call environment_simulator.step(current_state, action)
                    next_state, reward, done = self._simulate_environment_step(current_state, action)
                else:
                    # Simple placeholder environment
                    next_state, reward, done = self._placeholder_environment_step(current_state, action)
                
                # Record step
                step_data = {
                    'state': current_state,
                    'action': action,
                    'action_probability': action_prob,
                    'reward': reward,
                    'next_state': next_state,
                    'done': done,
                    'step_number': step
                }
                
                rollout_trajectory.append(step_data)
                total_reward += reward
                
                if done:
                    break
                
                current_state = next_state
            
            # Analyze rollout
            rollout_analysis = self._analyze_rollout(rollout_trajectory)
            
            return {
                'success': True,
                'module': self.name,
                'rollout_trajectory': rollout_trajectory,
                'total_reward': float(total_reward),
                'trajectory_length': len(rollout_trajectory),
                'rollout_analysis': rollout_analysis,
                'policy_performance': self._assess_rollout_performance(rollout_trajectory)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Rollout generation failed: {str(e)}',
                'module': self.name
            }
    
    def _process_trajectories(self, trajectory_data):
        """Process raw trajectory data for optimization."""
        processed = []
        
        for trajectory in trajectory_data:
            processed_trajectory = []
            
            for step in trajectory:
                processed_step = {
                    'state': step.get('state'),
                    'action': step.get('action'),
                    'reward': float(step.get('reward', 0.0)),
                    'next_state': step.get('next_state'),
                    'done': step.get('done', False),
                    'action_probability': step.get('action_probability', 0.5)
                }
                processed_trajectory.append(processed_step)
            
            if processed_trajectory:
                processed.append(processed_trajectory)
        
        return processed
    
    def _calculate_trajectory_advantages(self, trajectories, baseline_method):
        """Calculate advantages for all steps in trajectories."""
        all_advantages = []
        
        for trajectory in trajectories:
            # Calculate returns
            returns = self._calculate_returns(trajectory)
            
            # Calculate baselines
            if baseline_method == 'none':
                baselines = [0.0] * len(trajectory)
            elif baseline_method == 'average_reward':
                avg_reward = np.mean([step['reward'] for step in trajectory])
                baselines = [avg_reward] * len(trajectory)
            elif baseline_method == 'value_function':
                baselines = []
                for step in trajectory:
                    state_key = self._state_to_key(step['state'])
                    baseline = self.value_function.get(state_key, 0.0)
                    baselines.append(baseline)
            else:
                baselines = [0.0] * len(trajectory)
            
            # Calculate advantages
            trajectory_advantages = []
            for i, (ret, baseline) in enumerate(zip(returns, baselines)):
                advantage = ret - baseline
                trajectory_advantages.append(advantage)
            
            all_advantages.extend(trajectory_advantages)
        
        return all_advantages
    
    def _calculate_returns(self, trajectory):
        """Calculate discounted returns for trajectory."""
        returns = []
        cumulative_return = 0.0
        
        # Calculate returns backward
        for step in reversed(trajectory):
            cumulative_return = step['reward'] + self.discount_factor * cumulative_return
            returns.append(cumulative_return)
        
        # Reverse to get forward order
        return list(reversed(returns))
    
    def _vanilla_policy_gradient_update(self, trajectories, advantages):
        """Perform vanilla policy gradient update (REINFORCE)."""
        try:
            policy_gradients = defaultdict(lambda: defaultdict(float)) if defaultdict else {}
            gradient_steps = 0
            
            advantage_idx = 0
            for trajectory in trajectories:
                for step in trajectory:
                    state = step['state']
                    action = step['action']
                    action_prob = step.get('action_probability', 0.5)
                    
                    if advantage_idx < len(advantages):
                        advantage = advantages[advantage_idx]
                        advantage_idx += 1
                    else:
                        advantage = 0.0
                    
                    state_key = self._state_to_key(state)
                    action_key = self._action_to_key(action)
                    
                    # Policy gradient: ∇log π(a|s) * A(s,a)
                    if action_prob > 1e-8:  # Avoid log(0)
                        gradient = advantage / action_prob
                        if hasattr(policy_gradients, '__setitem__'):
                            policy_gradients[state_key][action_key] += gradient
                        gradient_steps += 1
            
            # Apply gradients to policy
            policy_improvement = 0.0
            updates_applied = 0
            
            for state_key, action_gradients in (policy_gradients.items() if hasattr(policy_gradients, 'items') else []):
                for action_key, gradient in (action_gradients.items() if hasattr(action_gradients, 'items') else []):
                    # Update policy parameters (simplified)
                    old_value = self.policy_table[state_key][action_key]
                    self.policy_table[state_key][action_key] += self.policy_learning_rate * gradient
                    
                    policy_improvement += abs(self.policy_table[state_key][action_key] - old_value)
                    updates_applied += 1
            
            # Normalize policy probabilities
            self._normalize_policy()
            
            return {
                'method': 'vanilla_policy_gradient',
                'gradient_steps': gradient_steps,
                'updates_applied': updates_applied,
                'policy_improvement': float(policy_improvement),
                'average_advantage': float(np.mean(advantages)) if advantages else 0.0
            }
            
        except Exception as e:
            return {
                'method': 'vanilla_policy_gradient',
                'error': str(e),
                'gradient_steps': 0,
                'updates_applied': 0
            }
    
    def _actor_critic_update(self, trajectories, advantages):
        """Perform Actor-Critic policy update."""
        try:
            # Update both policy (actor) and value function (critic)
            policy_update = self._vanilla_policy_gradient_update(trajectories, advantages)
            value_update = self._update_value_function_from_trajectories(trajectories)
            
            return {
                'method': 'actor_critic',
                'policy_update': policy_update,
                'value_update': value_update,
                'combined_improvement': policy_update.get('policy_improvement', 0.0) + 
                                      value_update.get('value_improvement', 0.0)
            }
            
        except Exception as e:
            return {
                'method': 'actor_critic',
                'error': str(e)
            }
    
    def _ppo_update(self, trajectories, advantages):
        """Perform Proximal Policy Optimization update."""
        try:
            # Store old policy for clipping
            old_policy = copy.deepcopy(self.policy_table) if copy else self.policy_table
            
            # Calculate probability ratios and clipped objectives
            total_objective = 0.0
            clipped_steps = 0
            total_steps = 0
            
            advantage_idx = 0
            for trajectory in trajectories:
                for step in trajectory:
                    state = step['state']
                    action = step['action']
                    old_action_prob = step.get('action_probability', 0.5)
                    
                    if advantage_idx < len(advantages):
                        advantage = advantages[advantage_idx]
                        advantage_idx += 1
                    else:
                        advantage = 0.0
                    
                    state_key = self._state_to_key(state)
                    action_key = self._action_to_key(action)
                    
                    # Get current action probability
                    current_action_prob = self._get_action_probability(state_key, action_key)
                    
                    # Calculate probability ratio
                    if old_action_prob > 1e-8:
                        ratio = current_action_prob / old_action_prob
                        
                        # PPO clipped objective
                        clipped_ratio = np.clip(ratio, 1 - self.clip_epsilon, 1 + self.clip_epsilon)
                        objective1 = ratio * advantage
                        objective2 = clipped_ratio * advantage
                        
                        clipped_objective = min(objective1, objective2)
                        total_objective += clipped_objective
                        
                        if abs(ratio - clipped_ratio) > 1e-6:
                            clipped_steps += 1
                    
                    total_steps += 1
            
            # Apply PPO update (simplified)
            if total_steps > 0:
                avg_objective = total_objective / total_steps
                
                # Update policy with clipping awareness
                for state_key in self.policy_table:
                    for action_key in self.policy_table[state_key]:
                        self.policy_table[state_key][action_key] += self.policy_learning_rate * avg_objective
            
            # Normalize policy
            self._normalize_policy()
            
            return {
                'method': 'ppo',
                'total_steps': total_steps,
                'clipped_steps': clipped_steps,
                'clip_fraction': clipped_steps / total_steps if total_steps > 0 else 0.0,
                'average_objective': float(avg_objective) if total_steps > 0 else 0.0,
                'policy_improvement': float(total_objective)
            }
            
        except Exception as e:
            return {
                'method': 'ppo',
                'error': str(e)
            }
    
    def _update_value_function_from_trajectories(self, trajectories):
        """Update value function from trajectory data."""
        try:
            value_updates = 0
            total_error = 0.0
            
            for trajectory in trajectories:
                returns = self._calculate_returns(trajectory)
                
                for step, target_return in zip(trajectory, returns):
                    state_key = self._state_to_key(step['state'])
                    
                    old_value = self.value_function.get(state_key, 0.0)
                    td_error = target_return - old_value
                    
                    # Value function update
                    self.value_function[state_key] = old_value + self.value_learning_rate * td_error
                    
                    total_error += abs(td_error)
                    value_updates += 1
            
            avg_error = total_error / value_updates if value_updates > 0 else 0.0
            
            return {
                'value_updates': value_updates,
                'average_td_error': float(avg_error),
                'value_improvement': float(total_error)
            }
            
        except Exception as e:
            return {
                'error': str(e),
                'value_updates': 0
            }
    
    def _sample_action_from_policy(self, state, rollout_type='stochastic'):
        """Sample action from current policy."""
        try:
            state_key = self._state_to_key(state)
            
            if state_key not in self.policy_table or not self.policy_table[state_key]:
                # Random action if state not in policy
                return {
                    'success': False,
                    'error': 'State not in policy table'
                }
            
            action_probs = self._get_action_probabilities(state_key)
            
            if rollout_type == 'stochastic':
                # Sample according to probabilities
                actions = list(action_probs.keys())
                probabilities = list(action_probs.values())
                
                if random:
                    chosen_action = random.choices(actions, weights=probabilities)[0]
                else:
                    # Fallback to greedy if random not available
                    chosen_action = max(action_probs.items(), key=lambda x: x[1])[0]
                
                action_prob = action_probs[chosen_action]
            else:
                # Deterministic (greedy)
                chosen_action = max(action_probs.items(), key=lambda x: x[1])[0]
                action_prob = action_probs[chosen_action]
            
            return {
                'success': True,
                'action': chosen_action,
                'probability': action_prob,
                'all_probabilities': action_probs
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _simulate_environment_step(self, state, action):
        """Placeholder environment simulation."""
        # This would integrate with actual environment simulator
        # For now, return placeholder values
        next_state = f"next_{state}_{action}"
        reward = random.random() if random else 0.5  # Random reward
        done = random.random() < 0.1 if random else False  # 10% chance of episode end
        
        return next_state, reward, done
    
    def _placeholder_environment_step(self, state, action):
        """Simple placeholder environment for testing."""
        # Simple deterministic environment
        next_state = f"{state}_after_{action}"
        reward = 1.0 if str(action) == 'good_action' else 0.0
        done = len(str(state)) > 20  # Episode ends when state string gets long
        
        return next_state, reward, done
    
    def _state_to_key(self, state) -> str:
        """Convert state to string key."""
        if isinstance(state, (str, int, float)):
            return str(state)
        elif isinstance(state, (list, tuple)):
            return str(tuple(state))
        elif isinstance(state, dict):
            return str(sorted(state.items()))
        else:
            return str(state)
    
    def _action_to_key(self, action) -> str:
        """Convert action to string key."""
        return self._state_to_key(action)
    
    def _get_action_probabilities(self, state_key):
        """Get normalized action probabilities for a state."""
        if state_key not in self.policy_table:
            return {}
        
        raw_values = dict(self.policy_table[state_key])
        
        # Convert to probabilities using softmax
        if raw_values:
            # Apply softmax
            max_val = max(raw_values.values())
            exp_values = {action: math.exp(value - max_val) for action, value in raw_values.items()}
            sum_exp = sum(exp_values.values())
            
            if sum_exp > 0:
                probabilities = {action: exp_val / sum_exp for action, exp_val in exp_values.items()}
            else:
                # Uniform if all zero
                num_actions = len(raw_values)
                probabilities = {action: 1.0 / num_actions for action in raw_values.keys()}
        else:
            probabilities = {}
        
        return probabilities
    
    def _get_action_probability(self, state_key, action_key):
        """Get probability of specific action in state."""
        action_probs = self._get_action_probabilities(state_key)
        return action_probs.get(action_key, 0.0)
    
    def _calculate_entropy(self, probabilities):
        """Calculate entropy of probability distribution."""
        if not probabilities:
            return 0.0
        
        entropy = 0.0
        for prob in probabilities.values():
            if prob > 1e-8:
                entropy -= prob * math.log(prob)
        
        return entropy
    
    def _normalize_policy(self):
        """Normalize policy to ensure valid probability distributions."""
        for state_key in self.policy_table:
            # Normalization happens in _get_action_probabilities via softmax
            # This is a placeholder for more complex normalization if needed
            pass
    
    def _get_policy_summary(self):
        """Get summary of current policy."""
        if not self.policy_table:
            return {'states_covered': 0, 'total_actions': 0}
        
        states_covered = len(self.policy_table)
        total_actions = sum(len(actions) for actions in self.policy_table.values())
        
        # Calculate average entropy
        entropies = []
        for state_key in self.policy_table:
            action_probs = self._get_action_probabilities(state_key)
            entropy = self._calculate_entropy(action_probs)
            entropies.append(entropy)
        
        avg_entropy = np.mean(entropies) if entropies else 0.0
        
        return {
            'states_covered': states_covered,
            'total_actions': total_actions,
            'average_entropy': float(avg_entropy),
            'policy_determinism': 1.0 - avg_entropy if entropies else 0.0
        }
    
    def _assess_policy_convergence(self):
        """Assess policy convergence based on optimization history."""
        if len(self.optimization_history) < 3:
            return {'status': 'insufficient_data'}
        
        recent_improvements = [opt['policy_improvement'] for opt in self.optimization_history[-5:]]
        
        if recent_improvements:
            avg_improvement = np.mean(recent_improvements)
            improvement_trend = 'decreasing' if recent_improvements[-1] < recent_improvements[0] else 'stable'
            
            convergence_score = 1.0 / (1.0 + avg_improvement)  # Higher score for lower improvements
            
            return {
                'status': 'converging' if convergence_score > 0.8 else 'learning',
                'convergence_score': float(convergence_score),
                'improvement_trend': improvement_trend,
                'recent_avg_improvement': float(avg_improvement)
            }
        
        return {'status': 'unknown'}
    
    def _assess_policy_quality(self, evaluation_metrics):
        """Assess overall policy quality."""
        avg_return = evaluation_metrics.get('average_return', 0.0)
        return_std = evaluation_metrics.get('return_std', 0.0)
        avg_entropy = evaluation_metrics.get('average_entropy', 0.0)
        
        # Quality score based on return and consistency
        return_score = max(0.0, min(1.0, (avg_return + 10) / 20))  # Normalize to 0-1
        consistency_score = 1.0 / (1.0 + return_std)  # Lower std is better
        exploration_score = min(1.0, avg_entropy)  # Entropy indicates good exploration
        
        overall_quality = (return_score * 0.5 + consistency_score * 0.3 + exploration_score * 0.2)
        
        return {
            'overall_quality_score': float(overall_quality),
            'return_quality': float(return_score),
            'consistency': float(consistency_score),
            'exploration_adequacy': float(exploration_score),
            'quality_category': 'excellent' if overall_quality > 0.8 else 
                              'good' if overall_quality > 0.6 else 
                              'fair' if overall_quality > 0.4 else 'poor'
        }
    
    def _analyze_performance_trends(self):
        """Analyze performance trends over optimization history."""
        if len(self.optimization_history) < 5:
            return {'trend': 'insufficient_data'}
        
        improvements = [opt['policy_improvement'] for opt in self.optimization_history]
        
        # Simple trend analysis
        recent_improvements = improvements[-5:]
        earlier_improvements = improvements[-10:-5] if len(improvements) >= 10 else improvements[:-5]
        
        if earlier_improvements:
            recent_avg = np.mean(recent_improvements)
            earlier_avg = np.mean(earlier_improvements)
            
            if recent_avg > earlier_avg * 1.1:
                trend = 'improving'
            elif recent_avg < earlier_avg * 0.9:
                trend = 'declining'
            else:
                trend = 'stable'
        else:
            trend = 'early_learning'
        
        return {
            'trend': trend,
            'recent_performance': float(np.mean(recent_improvements)),
            'performance_variance': float(np.var(improvements))
        }
    
    def _generate_optimization_recommendations(self, evaluation_metrics):
        """Generate recommendations for policy optimization."""
        recommendations = []
        
        avg_return = evaluation_metrics.get('average_return', 0.0)
        avg_entropy = evaluation_metrics.get('average_entropy', 0.0)
        return_std = evaluation_metrics.get('return_std', 0.0)
        
        if avg_return < 0:
            recommendations.append("Consider increasing learning rate or changing reward structure")
        
        if avg_entropy < 0.1:
            recommendations.append("Policy may be too deterministic - increase exploration")
        elif avg_entropy > 2.0:
            recommendations.append("Policy may be too random - decrease exploration")
        
        if return_std > abs(avg_return):
            recommendations.append("High variance in returns - consider using baseline or advantage estimation")
        
        if not recommendations:
            recommendations.append("Policy performing well - continue current optimization approach")
        
        return recommendations
    
    def _analyze_rollout(self, trajectory):
        """Analyze a generated rollout trajectory."""
        if not trajectory:
            return {'analysis': 'empty_trajectory'}
        
        total_reward = sum(step['reward'] for step in trajectory)
        action_entropy = np.mean([
            -math.log(step['action_probability']) if step['action_probability'] > 1e-8 else 0
            for step in trajectory
        ])
        
        return {
            'total_reward': float(total_reward),
            'trajectory_length': len(trajectory),
            'average_reward': float(total_reward / len(trajectory)),
            'action_entropy': float(action_entropy),
            'exploration_level': 'high' if action_entropy > 1.0 else 'medium' if action_entropy > 0.5 else 'low'
        }
    
    def _assess_rollout_performance(self, trajectory):
        """Assess performance of a rollout."""
        analysis = self._analyze_rollout(trajectory)
        
        total_reward = analysis.get('total_reward', 0.0)
        trajectory_length = analysis.get('trajectory_length', 0)
        
        if total_reward > 0 and trajectory_length > 10:
            performance = 'good'
        elif total_reward >= 0:
            performance = 'fair'
        else:
            performance = 'poor'
        
        return {
            'performance_category': performance,
            'reward_efficiency': total_reward / trajectory_length if trajectory_length > 0 else 0.0,
            'exploration_balance': analysis.get('exploration_level', 'unknown')
        }