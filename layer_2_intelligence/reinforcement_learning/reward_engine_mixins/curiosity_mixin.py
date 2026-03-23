"""Curiosity management mixin."""

from typing import Dict, Any

from .common import defaultdict


class CuriosityMixin:
    """Configures intrinsic motivation utilities."""

    def _enable_curiosity(self, **kwargs) -> Dict[str, Any]:
        curiosity_config = kwargs.get("curiosity_config", {})
        novelty_method = kwargs.get("novelty_method", "state_visitation")
        exploration_strategy = kwargs.get("exploration_strategy", "count_based")

        self.curiosity_enabled = True

        if novelty_method == "state_visitation":
            novelty_detector = self._setup_state_visitation_novelty()
        elif novelty_method == "prediction_error":
            novelty_detector = self._setup_prediction_error_novelty()
        elif novelty_method == "information_gain":
            novelty_detector = self._setup_information_gain_novelty()
        else:
            novelty_detector = self._setup_custom_novelty(novelty_method)

        if exploration_strategy == "count_based":
            exploration_bonus_system = self._setup_count_based_exploration()
        elif exploration_strategy == "pseudo_count":
            exploration_bonus_system = self._setup_pseudo_count_exploration()
        elif exploration_strategy == "curiosity_driven":
            exploration_bonus_system = self._setup_curiosity_driven_exploration()
        else:
            exploration_bonus_system = self._setup_custom_exploration(exploration_strategy)

        self.novelty_tracker = {
            "method": novelty_method,
            "detector": novelty_detector,
            "state_counts": defaultdict(int) if defaultdict else {},
            "novelty_scores": [],
        }
        self.exploration_bonuses = {
            "strategy": exploration_strategy,
            "bonus_system": exploration_bonus_system,
            "bonus_history": [],
            "exploration_effectiveness": 0.0,
        }

        return {
            "success": True,
            "module": self.name,
            "curiosity_enabled": self.curiosity_enabled,
            "novelty_method": novelty_method,
            "exploration_strategy": exploration_strategy,
            "curiosity_configuration": {
                "novelty_detector": novelty_detector,
                "exploration_bonus_system": exploration_bonus_system,
            },
        }

    # --- novelty helpers --------------------------------------------------

    def _setup_state_visitation_novelty(self):
        return {"type": "state_visitation", "threshold": 0.1}

    def _setup_prediction_error_novelty(self):
        return {"type": "prediction_error", "model": "simple_predictor"}

    def _setup_information_gain_novelty(self):
        return {"type": "information_gain", "method": "entropy_based"}

    def _setup_custom_novelty(self, method):
        return {"type": "custom", "method": method}

    # --- exploration helpers ---------------------------------------------

    def _setup_count_based_exploration(self):
        return {"type": "count_based", "decay_rate": 0.1}

    def _setup_pseudo_count_exploration(self):
        return {"type": "pseudo_count", "density_model": "simple"}

    def _setup_curiosity_driven_exploration(self):
        return {"type": "curiosity_driven", "prediction_network": "basic"}

    def _setup_custom_exploration(self, strategy):
        return {"type": "custom", "strategy": strategy}
