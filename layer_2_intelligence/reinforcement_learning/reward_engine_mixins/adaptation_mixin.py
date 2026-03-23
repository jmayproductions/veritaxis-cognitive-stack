"""Reward adaptation mixin."""

from typing import Dict, Any


class RewardAdaptationMixin:
    """Handles reward adaptation strategies."""

    def _adapt_rewards(self, **kwargs) -> Dict[str, Any]:
        learning_progress = kwargs.get("learning_progress", {})
        adaptation_strategy = kwargs.get("adaptation_strategy", "performance_based")
        adaptation_rate = kwargs.get("adaptation_rate", 0.1)

        current_performance = learning_progress.get("current_performance", 0.0)
        performance_trend = learning_progress.get("performance_trend", "stable")
        learning_efficiency = learning_progress.get("learning_efficiency", 0.5)

        adaptation_needs = self._assess_adaptation_needs(current_performance, performance_trend, learning_efficiency)
        adaptations_made = {}

        if adaptation_needs.get("adjust_weights"):
            adaptations_made["weight_adaptations"] = self._adapt_reward_weights(learning_progress, adaptation_rate)
        if adaptation_needs.get("adjust_exploration"):
            adaptations_made["exploration_adaptations"] = self._adapt_exploration_bonuses(learning_progress, adaptation_rate)
        if adaptation_needs.get("adjust_curriculum"):
            adaptations_made["curriculum_adaptations"] = self._adapt_curriculum_rewards(learning_progress, adaptation_rate)

        self._update_adaptation_parameters(adaptations_made, learning_progress)
        effectiveness = self._evaluate_adaptation_effectiveness(adaptations_made, learning_progress)

        return {
            "success": True,
            "module": self.name,
            "adaptation_strategy": adaptation_strategy,
            "adaptation_needs": adaptation_needs,
            "adaptations_made": adaptations_made,
            "adaptation_effectiveness": effectiveness,
            "updated_parameters": dict(self.adaptation_parameters),
        }

    # --- helper hooks -----------------------------------------------------

    def _assess_adaptation_needs(self, performance, trend, efficiency):
        return {
            "adjust_weights": performance < 0.5,
            "adjust_exploration": trend == "declining",
            "adjust_curriculum": efficiency < 0.3,
        }

    def _adapt_reward_weights(self, learning_progress, adaptation_rate):
        return {"weight_adjustments": adaptation_rate}

    def _adapt_exploration_bonuses(self, learning_progress, adaptation_rate):
        return {"exploration_adjustments": adaptation_rate}

    def _adapt_curriculum_rewards(self, learning_progress, adaptation_rate):
        return {"curriculum_adjustments": adaptation_rate}

    def _update_adaptation_parameters(self, adaptations, learning_progress):
        pass

    def _evaluate_adaptation_effectiveness(self, adaptations, learning_progress):
        return {"adaptation_effectiveness": "moderate"}
