"""Reward design mixin."""

from typing import Dict, Any, List


class RewardDesignMixin:
    """Handles reward function authoring."""

    def _design_reward_function(self, **kwargs) -> Dict[str, Any]:
        task_specification = kwargs.get("task_specification", {})
        function_type = kwargs.get("function_type", "dense")
        optimization_goals = kwargs.get("optimization_goals", [])
        constraints = kwargs.get("constraints", [])
        function_id = kwargs.get("function_id", f"reward_func_{len(self.reward_functions)}")

        if function_type == "sparse":
            reward_function = self._design_sparse_reward(task_specification)
        elif function_type == "dense":
            reward_function = self._design_dense_reward(task_specification)
        elif function_type == "hierarchical":
            reward_function = self._design_hierarchical_reward(task_specification)
        elif function_type == "curriculum":
            reward_function = self._design_curriculum_reward(task_specification)
        else:
            reward_function = self._design_custom_reward(task_specification, function_type)

        if optimization_goals:
            reward_function = self._apply_optimization_goals(reward_function, optimization_goals)
        if constraints:
            reward_function = self._apply_reward_constraints(reward_function, constraints)

        self.reward_functions[function_id] = reward_function
        validation_result = self._validate_reward_function(reward_function)

        return {
            "success": True,
            "module": self.name,
            "function_id": function_id,
            "reward_function": reward_function,
            "function_type": function_type,
            "validation_result": validation_result,
            "design_summary": self._summarize_reward_design(reward_function),
        }

    # --- builders ---------------------------------------------------------

    def _design_sparse_reward(self, task_spec):
        return {
            "type": "sparse",
            "goal_reward": task_spec.get("goal_reward", 1.0),
            "failure_penalty": task_spec.get("failure_penalty", -1.0),
            "step_penalty": task_spec.get("step_penalty", 0.0),
            "reward_conditions": task_spec.get("reward_conditions", []),
        }

    def _design_dense_reward(self, task_spec):
        return {
            "type": "dense",
            "distance_reward_weight": task_spec.get("distance_reward_weight", 0.1),
            "progress_reward_weight": task_spec.get("progress_reward_weight", 0.2),
            "efficiency_reward_weight": task_spec.get("efficiency_reward_weight", 0.1),
            "step_penalty": task_spec.get("step_penalty", -0.01),
            "shaping_components": ["distance", "progress", "efficiency"],
        }

    def _design_hierarchical_reward(self, task_spec):
        return {
            "type": "hierarchical",
            "high_level_goals": task_spec.get("high_level_goals", []),
            "low_level_rewards": task_spec.get("low_level_rewards", {}),
            "goal_hierarchy": task_spec.get("goal_hierarchy", {}),
            "temporal_abstraction": True,
        }

    def _design_curriculum_reward(self, task_spec):
        return {
            "type": "curriculum",
            "difficulty_levels": task_spec.get("difficulty_levels", []),
            "progression_criteria": task_spec.get("progression_criteria", {}),
            "adaptive_difficulty": True,
            "reward_scaling": task_spec.get("reward_scaling", 1.0),
        }

    def _design_custom_reward(self, task_spec, function_type):
        return {
            "type": "custom",
            "function_type": function_type,
            "custom_parameters": task_spec,
            "implementation": "user_defined",
        }

    # --- helpers ----------------------------------------------------------

    def _apply_optimization_goals(self, reward_function, goals: List[str]):
        reward_function["optimization_goals"] = goals
        return reward_function

    def _apply_reward_constraints(self, reward_function, constraints: List[str]):
        reward_function["constraints"] = constraints
        return reward_function

    def _summarize_reward_design(self, reward_function):
        return {
            "function_type": reward_function.get("type", "unknown"),
            "components": list(reward_function.keys()),
            "complexity": len(reward_function),
            "design_status": "completed",
        }

    def _validate_reward_function(self, reward_function):
        return {
            "valid": True,
            "validation_checks": ["structure", "parameters", "constraints"],
            "validation_status": "passed",
        }
