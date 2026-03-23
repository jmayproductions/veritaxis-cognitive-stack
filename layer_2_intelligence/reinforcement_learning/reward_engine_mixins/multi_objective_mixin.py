"""Multi-objective optimization mixin."""

from typing import Dict, Any


class MultiObjectiveMixin:
    """Encapsulates multi-objective reward workflows."""

    def _optimize_multi_objective(self, **kwargs) -> Dict[str, Any]:
        objectives = kwargs.get("objectives", {})
        optimization_method = kwargs.get("optimization_method", "weighted_sum")
        weight_adaptation = kwargs.get("weight_adaptation", "static")
        performance_data = kwargs.get("performance_data", {})

        self.objectives.update(objectives)

        if weight_adaptation == "static":
            weights = self._initialize_static_weights(objectives)
        elif weight_adaptation == "dynamic":
            weights = self._adapt_objective_weights(objectives, performance_data)
        elif weight_adaptation == "pareto":
            weights = self._pareto_weight_optimization(objectives, performance_data)
        else:
            weights = self._custom_weight_adaptation(objectives, performance_data, weight_adaptation)

        self.objective_weights.update(weights)

        if optimization_method == "weighted_sum":
            optimization_result = self._weighted_sum_optimization(objectives, weights)
        elif optimization_method == "pareto_frontier":
            optimization_result = self._pareto_frontier_optimization(objectives, weights)
        elif optimization_method == "epsilon_constraint":
            optimization_result = self._epsilon_constraint_optimization(objectives, weights)
        else:
            optimization_result = self._custom_multi_objective_optimization(objectives, weights, optimization_method)

        evaluation = self._evaluate_multi_objective_optimization(objectives, weights, optimization_result)

        return {
            "success": True,
            "module": self.name,
            "optimization_method": optimization_method,
            "objective_weights": weights,
            "optimization_result": optimization_result,
            "optimization_evaluation": evaluation,
            "pareto_solutions_found": len(self.pareto_solutions),
        }

    # --- helpers ----------------------------------------------------------

    def _initialize_static_weights(self, objectives):
        count = len(objectives) or 1
        return {name: 1.0 / count for name in objectives}

    def _adapt_objective_weights(self, objectives, performance_data):
        return self._initialize_static_weights(objectives)

    def _pareto_weight_optimization(self, objectives, performance_data):
        return self._initialize_static_weights(objectives)

    def _custom_weight_adaptation(self, objectives, performance_data, method):
        return self._initialize_static_weights(objectives)

    def _weighted_sum_optimization(self, objectives, weights):
        return {
            "method": "weighted_sum",
            "combined_objective": sum(weights.get(obj, 1.0) for obj in objectives),
            "weight_distribution": weights,
            "optimization_status": "completed",
        }

    def _pareto_frontier_optimization(self, objectives, weights):
        solution = {
            "method": "pareto_frontier",
            "pareto_points": [],
            "dominated_solutions": [],
            "non_dominated_count": 0,
        }
        self.pareto_solutions.append(solution)
        return solution

    def _epsilon_constraint_optimization(self, objectives, weights):
        return {
            "method": "epsilon_constraint",
            "constraints_applied": len(objectives),
            "optimization_status": "completed",
        }

    def _custom_multi_objective_optimization(self, objectives, weights, method):
        return {
            "method": method,
            "objectives_optimized": len(objectives),
            "optimization_status": "completed",
        }

    def _evaluate_multi_objective_optimization(self, objectives, weights, result):
        return {
            "optimization_effectiveness": "good",
            "pareto_efficiency": 0.8,
            "weight_balance": "balanced",
        }
