"""
Value Estimation
================

Estimate state and action values.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
import uuid


@dataclass
class StateValue:
    """Value of a state"""
    state_id: str
    value: float = 0.0
    
    # Statistics
    n_updates: int = 0
    
    def update(self, new_value: float, learning_rate: float = 0.1):
        """Update value"""
        self.value = (1 - learning_rate) * self.value + learning_rate * new_value
        self.n_updates += 1


@dataclass
class ActionValue:
    """Value of state-action pair"""
    state_id: str
    action_id: str
    value: float = 0.0
    
    # Statistics
    n_updates: int = 0
    
    def update(self, new_value: float, learning_rate: float = 0.1):
        """Update Q-value"""
        self.value = (1 - learning_rate) * self.value + learning_rate * new_value
        self.n_updates += 1


class QTable:
    """
    Q-table for storing action values
    
    Maps (state, action) -> value
    """
    
    def __init__(self):
        # Q-values
        self.q_values: Dict[Tuple[str, str], ActionValue] = {}
        
        # Statistics
        self.stats = {
            'total_updates': 0,
            'n_states': 0,
            'n_actions': 0
        }
    
    def get_q_value(self, state_id: str, action_id: str) -> float:
        """Get Q-value"""
        key = (state_id, action_id)
        
        if key not in self.q_values:
            self.q_values[key] = ActionValue(state_id, action_id)
        
        return self.q_values[key].value
    
    def set_q_value(self, state_id: str, action_id: str, value: float):
        """Set Q-value"""
        key = (state_id, action_id)
        
        if key not in self.q_values:
            self.q_values[key] = ActionValue(state_id, action_id)
        
        self.q_values[key].value = value
    
    def update_q_value(
        self,
        state_id: str,
        action_id: str,
        new_value: float,
        learning_rate: float = 0.1
    ):
        """Update Q-value"""
        key = (state_id, action_id)
        
        if key not in self.q_values:
            self.q_values[key] = ActionValue(state_id, action_id)
        
        self.q_values[key].update(new_value, learning_rate)
        
        # Update statistics
        self.stats['total_updates'] += 1
    
    def get_best_action(self, state_id: str, actions: List[str]) -> Optional[str]:
        """Get action with highest Q-value for state"""
        best_action = None
        best_value = float('-inf')
        
        for action_id in actions:
            value = self.get_q_value(state_id, action_id)
            
            if value > best_value:
                best_value = value
                best_action = action_id
        
        return best_action
    
    def get_state_value(self, state_id: str, actions: List[str]) -> float:
        """Get state value as max Q-value"""
        if not actions:
            return 0.0
        
        return max(self.get_q_value(state_id, a) for a in actions)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        # Count unique states and actions
        states = set()
        actions = set()
        
        for (state_id, action_id) in self.q_values.keys():
            states.add(state_id)
            actions.add(action_id)
        
        self.stats['n_states'] = len(states)
        self.stats['n_actions'] = len(actions)
        
        return self.stats.copy()


class ValueEstimator:
    """
    Value function estimator
    
    Estimates state or action values
    """
    
    def __init__(self):
        # State values
        self.state_values: Dict[str, StateValue] = {}
        
        # Statistics
        self.stats = {
            'total_updates': 0,
            'n_states': 0
        }
    
    def get_value(self, state_id: str) -> float:
        """Get state value"""
        if state_id not in self.state_values:
            self.state_values[state_id] = StateValue(state_id)
        
        return self.state_values[state_id].value
    
    def update_value(
        self,
        state_id: str,
        new_value: float,
        learning_rate: float = 0.1
    ):
        """Update state value"""
        if state_id not in self.state_values:
            self.state_values[state_id] = StateValue(state_id)
        
        self.state_values[state_id].update(new_value, learning_rate)
        
        # Update statistics
        self.stats['total_updates'] += 1
        self.stats['n_states'] = len(self.state_values)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()


class TemporalDifference:
    """
    Temporal difference learning
    
    Update values using TD error
    """
    
    def __init__(
        self,
        learning_rate: float = 0.1,
        discount_factor: float = 0.9
    ):
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        
        # Value estimator
        self.value_estimator = ValueEstimator()
        
        # Statistics
        self.stats = {
            'total_updates': 0,
            'avg_td_error': 0.0
        }
    
    def compute_td_error(
        self,
        state_id: str,
        reward: float,
        next_state_id: str,
        done: bool
    ) -> float:
        """Compute TD error"""
        current_value = self.value_estimator.get_value(state_id)
        next_value = 0.0 if done else self.value_estimator.get_value(next_state_id)
        
        td_target = reward + self.discount_factor * next_value
        td_error = td_target - current_value
        
        return td_error
    
    def update(
        self,
        state_id: str,
        reward: float,
        next_state_id: str,
        done: bool
    ):
        """Update value using TD"""
        # Compute TD error
        td_error = self.compute_td_error(state_id, reward, next_state_id, done)
        
        # Update value
        current_value = self.value_estimator.get_value(state_id)
        new_value = current_value + self.learning_rate * td_error
        
        self.value_estimator.update_value(state_id, new_value, 1.0)
        
        # Update statistics
        self.stats['total_updates'] += 1
        
        n = self.stats['total_updates']
        prev_avg = self.stats['avg_td_error']
        self.stats['avg_td_error'] = (prev_avg * (n - 1) + abs(td_error)) / n
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()


class QLearning:
    """
    Q-learning algorithm
    
    Off-policy TD control
    """
    
    def __init__(
        self,
        learning_rate: float = 0.1,
        discount_factor: float = 0.9
    ):
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        
        # Q-table
        self.q_table = QTable()
        
        # Statistics
        self.stats = {
            'total_updates': 0,
            'avg_td_error': 0.0
        }
    
    def update(
        self,
        state_id: str,
        action_id: str,
        reward: float,
        next_state_id: str,
        next_actions: List[str],
        done: bool
    ):
        """Update Q-value using Q-learning"""
        # Current Q-value
        current_q = self.q_table.get_q_value(state_id, action_id)
        
        # Max Q-value for next state
        if done:
            max_next_q = 0.0
        else:
            max_next_q = self.q_table.get_state_value(next_state_id, next_actions)
        
        # TD target
        td_target = reward + self.discount_factor * max_next_q
        
        # TD error
        td_error = td_target - current_q
        
        # Update Q-value
        new_q = current_q + self.learning_rate * td_error
        self.q_table.update_q_value(state_id, action_id, new_q, 1.0)
        
        # Update statistics
        self.stats['total_updates'] += 1
        
        n = self.stats['total_updates']
        prev_avg = self.stats['avg_td_error']
        self.stats['avg_td_error'] = (prev_avg * (n - 1) + abs(td_error)) / n
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()


class SARSA:
    """
    SARSA algorithm
    
    On-policy TD control
    """
    
    def __init__(
        self,
        learning_rate: float = 0.1,
        discount_factor: float = 0.9
    ):
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        
        # Q-table
        self.q_table = QTable()
        
        # Statistics
        self.stats = {
            'total_updates': 0,
            'avg_td_error': 0.0
        }
    
    def update(
        self,
        state_id: str,
        action_id: str,
        reward: float,
        next_state_id: str,
        next_action_id: str,
        done: bool
    ):
        """Update Q-value using SARSA"""
        # Current Q-value
        current_q = self.q_table.get_q_value(state_id, action_id)
        
        # Q-value for next state-action
        if done:
            next_q = 0.0
        else:
            next_q = self.q_table.get_q_value(next_state_id, next_action_id)
        
        # TD target
        td_target = reward + self.discount_factor * next_q
        
        # TD error
        td_error = td_target - current_q
        
        # Update Q-value
        new_q = current_q + self.learning_rate * td_error
        self.q_table.update_q_value(state_id, action_id, new_q, 1.0)
        
        # Update statistics
        self.stats['total_updates'] += 1
        
        n = self.stats['total_updates']
        prev_avg = self.stats['avg_td_error']
        self.stats['avg_td_error'] = (prev_avg * (n - 1) + abs(td_error)) / n
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()
