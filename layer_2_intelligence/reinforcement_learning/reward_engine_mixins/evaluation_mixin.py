"""Reward evaluation mixin."""

from typing import Dict, Any, List

from .common import np


class RewardEvaluationMixin:
    """Provides evaluation utilities for reward systems."""

    def _evaluate_reward_system(self, **kwargs) -> Dict[str, Any]:
        evaluation_period = kwargs.get("evaluation_period", 100)
        metrics_to_evaluate = kwargs.get("metrics_to_evaluate", ["effectiveness", "stability", "diversity"])

        if len(self.reward_history) < evaluation_period:
            return {
                "success": False,
                "error": "Insufficient reward history for evaluation",
                "module": self.name,
            }

        recent = self.reward_history[-evaluation_period:]
        results: Dict[str, Any] = {}

        if "effectiveness" in metrics_to_evaluate:
            results["effectiveness"] = self._evaluate_reward_effectiveness(recent)
        if "stability" in metrics_to_evaluate:
            results["stability"] = self._evaluate_reward_stability(recent)
        if "diversity" in metrics_to_evaluate:
            results["diversity"] = self._evaluate_reward_diversity(recent)
        if "signal_quality" in metrics_to_evaluate:
            results["signal_quality"] = self._evaluate_signal_quality(recent)

        overall = self._assess_overall_reward_quality(results)
        recommendations = self._generate_reward_improvements(results)

        return {
            "success": True,
            "module": self.name,
            "evaluation_results": results,
            "overall_assessment": overall,
            "improvement_recommendations": recommendations,
            "evaluation_period": evaluation_period,
            "total_rewards_evaluated": len(recent),
        }

    # --- metric helpers ---------------------------------------------------

    def _evaluate_reward_effectiveness(self, reward_history: List[Dict[str, Any]]):
        rewards = [entry["reward"] for entry in reward_history]
        if not rewards or np is None:
            return {
                "signal_strength": 0.0,
                "average_reward": 0.0,
                "reward_variance": 0.0,
                "effectiveness_category": "low",
            }

        variance = float(np.var(rewards))
        mean = float(np.mean(rewards))
        signal_strength = variance / (abs(mean) + 1e-8)
        category = "high" if signal_strength > 1.0 else "medium" if signal_strength > 0.5 else "low"

        return {
            "signal_strength": signal_strength,
            "average_reward": mean,
            "reward_variance": variance,
            "effectiveness_category": category,
        }

    def _evaluate_reward_stability(self, reward_history: List[Dict[str, Any]]):
        rewards = [entry["reward"] for entry in reward_history]
        if not rewards or np is None:
            return {
                "stability_score": 0.0,
                "reward_std": 0.0,
                "reward_range": 0.0,
                "stability_category": "unstable",
            }

        reward_std = float(np.std(rewards))
        reward_range = float(np.max(rewards) - np.min(rewards))
        stability_score = 1.0 / (1.0 + reward_std)
        category = "stable" if stability_score > 0.8 else "moderate" if stability_score > 0.5 else "unstable"

        return {
            "stability_score": stability_score,
            "reward_std": reward_std,
            "reward_range": reward_range,
            "stability_category": category,
        }

    def _evaluate_reward_diversity(self, reward_history: List[Dict[str, Any]]):
        rewards = [entry["reward"] for entry in reward_history]
        if not rewards:
            return {
                "diversity_ratio": 0.0,
                "unique_reward_count": 0,
                "total_rewards": 0,
                "diversity_category": "low",
            }

        unique_rewards = len(set(rewards))
        diversity_ratio = unique_rewards / len(rewards)
        category = "high" if diversity_ratio > 0.7 else "medium" if diversity_ratio > 0.4 else "low"

        return {
            "diversity_ratio": float(diversity_ratio),
            "unique_reward_count": unique_rewards,
            "total_rewards": len(rewards),
            "diversity_category": category,
        }

    def _evaluate_signal_quality(self, reward_history: List[Dict[str, Any]]):
        rewards = [entry["reward"] for entry in reward_history]
        if len(rewards) < 2 or np is None:
            return {"gradient_information": 0.0, "signal_quality": "low"}

        gradients = np.diff(rewards)
        gradient_info = float(np.var(gradients)) if len(gradients) > 0 else 0.0
        category = "high" if gradient_info > 0.1 else "medium" if gradient_info > 0.01 else "low"
        return {"gradient_information": gradient_info, "signal_quality": category}

    def _assess_overall_reward_quality(self, evaluation_results: Dict[str, Any]):
        scores = []
        for result in evaluation_results.values():
            if isinstance(result, dict):
                for key, value in result.items():
                    if "score" in key and isinstance(value, (int, float)):
                        scores.append(value)
        overall = float(np.mean(scores)) if scores and np is not None else 0.5
        category = "excellent" if overall > 0.8 else "good" if overall > 0.6 else "needs_improvement"
        return {"overall_quality_score": overall, "quality_category": category}

    def _generate_reward_improvements(self, evaluation_results: Dict[str, Any]):
        improvements = []
        effectiveness = evaluation_results.get("effectiveness", {})
        stability = evaluation_results.get("stability", {})
        diversity = evaluation_results.get("diversity", {})

        if effectiveness.get("effectiveness_category") == "low":
            improvements.append("Increase reward signal strength with better reward shaping")
        if stability.get("stability_category") == "unstable":
            improvements.append("Stabilize rewards by reducing noise and variance")
        if diversity.get("diversity_category") == "low":
            improvements.append("Increase reward diversity with more nuanced reward components")

        if not improvements:
            improvements.append("Reward system performing well - consider advanced techniques like curriculum learning")

        return improvements
