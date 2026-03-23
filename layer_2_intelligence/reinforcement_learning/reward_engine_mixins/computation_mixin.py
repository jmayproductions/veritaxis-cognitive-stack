"""Computation mixin for RewardEngineModule."""

from typing import Dict, Any

from .common import np


class RewardComputationMixin:
    """Provides reward computation primitives."""

    def _calculate_reward(self, **kwargs) -> Dict[str, Any]:
        """Calculate reward for current state-action transition."""
        state = kwargs.get("state", {})
        action = kwargs.get("action", None)
        next_state = kwargs.get("next_state", {})
        reward_type = kwargs.get("reward_type", "standard")
        context = kwargs.get("context", {})

        total_reward = 0.0
        reward_breakdown = {}

        base_reward = self._calculate_base_reward(state, action, next_state, context)
        total_reward += base_reward
        reward_breakdown["base_reward"] = base_reward

        if reward_type in ["shaped", "adaptive"]:
            shaped_reward = self._calculate_shaped_reward(state, action, next_state, context)
            total_reward += shaped_reward
            reward_breakdown["shaped_reward"] = shaped_reward

        if getattr(self, "curiosity_enabled", False):
            exploration_bonus = self._calculate_exploration_bonus(state, action, next_state)
            total_reward += exploration_bonus
            reward_breakdown["exploration_bonus"] = exploration_bonus

        if getattr(self, "objectives", {}):
            multi_obj_reward = self._calculate_multi_objective_reward(state, action, next_state)
            total_reward += multi_obj_reward
            reward_breakdown["multi_objective_reward"] = multi_obj_reward

        reward_record = {
            "state": state,
            "action": action,
            "next_state": next_state,
            "reward": total_reward,
            "breakdown": reward_breakdown,
            "timestamp": len(self.reward_history),
        }
        self.reward_history.append(reward_record)

        return {
            "success": True,
            "module": self.name,
            "total_reward": float(total_reward),
            "reward_breakdown": reward_breakdown,
            "reward_type": reward_type,
            "reward_quality": self._assess_reward_quality(reward_breakdown),
        }

    def _calculate_base_reward(self, state, action, next_state, context):
        task_type = context.get("task_type", "unknown")

        if task_type == "goal_reaching":
            return self._goal_reaching_reward(state, next_state, context)
        if task_type == "optimization":
            return self._optimization_reward(state, action, next_state, context)
        if task_type == "survival":
            return self._survival_reward(state, next_state, context)
        return self._generic_base_reward(state, action, next_state)

    def _calculate_shaped_reward(self, state, action, next_state, context):
        shaped_reward = 0.0
        shaped_reward += self._calculate_progress_reward(state, next_state, context)
        shaped_reward += self._calculate_efficiency_reward(state, action, context)
        shaped_reward += self._calculate_safety_reward(state, action, next_state)
        return shaped_reward

    def _calculate_exploration_bonus(self, state, action, next_state):
        if not getattr(self, "curiosity_enabled", False):
            return 0.0

        state_key = self._state_to_key(state)
        tracker = getattr(self, "novelty_tracker", {})
        state_counts = tracker.get("state_counts")

        if state_counts is not None and hasattr(state_counts, "__getitem__"):
            visit_count = state_counts[state_key]
            state_counts[state_key] = visit_count + 1
        else:
            visit_count = 0

        bonus = self.adaptation_parameters.get("exploration_bonus", 0.0)
        return bonus / (1 + visit_count)

    def _calculate_multi_objective_reward(self, state, action, next_state):
        objectives = getattr(self, "objectives", {})
        if not objectives:
            return 0.0

        total = 0.0
        for name, config in objectives.items():
            weight = self.objective_weights.get(name, 1.0)
            total += weight * self._evaluate_objective(name, config, state, action, next_state)
        return total

    # --- reward primitives -------------------------------------------------

    def _goal_reaching_reward(self, state, next_state, context):
        if np is None:
            return 0.0
        goal_position = context.get("goal_position", [0, 0])
        agent_position = next_state.get("position", [0, 0])
        distance = np.linalg.norm(np.array(agent_position) - np.array(goal_position))
        return 1.0 if distance < 0.1 else -distance * 0.01

    def _optimization_reward(self, state, action, next_state, context):
        objective_value = next_state.get("objective_value", 0.0)
        previous_value = state.get("objective_value", 0.0)
        improvement = objective_value - previous_value
        return improvement * 0.1

    def _survival_reward(self, state, next_state, context):
        agent_health = next_state.get("health", 1.0)
        return -1.0 if agent_health <= 0 else 0.01

    def _generic_base_reward(self, state, action, next_state):
        return 0.0

    def _calculate_progress_reward(self, state, next_state, context):
        if "progress_metric" not in context:
            return 0.0
        current_progress = next_state.get("progress", 0.0)
        previous_progress = state.get("progress", 0.0)
        return (current_progress - previous_progress) * 0.1

    def _calculate_efficiency_reward(self, state, action, context):
        action_cost = context.get("action_cost", 0.0)
        efficiency_weight = context.get("efficiency_weight", 0.01)
        return -action_cost * efficiency_weight

    def _calculate_safety_reward(self, state, action, next_state):
        return -0.1 if next_state.get("safety_violation", False) else 0.0

    def _state_to_key(self, state):
        if isinstance(state, dict):
            position = state.get("position", [0, 0])
            return tuple(position)
        return str(state)

    def _evaluate_objective(self, name, config, state, action, next_state):
        if np is None:
            return 0.0
        obj_type = config.get("type", "unknown")
        if obj_type == "distance":
            target = config.get("target", [0, 0])
            position = next_state.get("position", [0, 0])
            distance = np.linalg.norm(np.array(position) - np.array(target))
            return -distance
        if obj_type == "efficiency":
            return -config.get("action_cost", 0.1)
        return 0.0

    def _assess_reward_quality(self, reward_breakdown):
        total = len(reward_breakdown)
        if total == 0:
            return {"reward_quality_score": 0.0, "active_components": 0, "total_components": 0}
        non_zero = sum(1 for value in reward_breakdown.values() if abs(value) > 1e-6)
        quality = non_zero / total
        return {
            "reward_quality_score": float(quality),
            "active_components": non_zero,
            "total_components": total,
        }
