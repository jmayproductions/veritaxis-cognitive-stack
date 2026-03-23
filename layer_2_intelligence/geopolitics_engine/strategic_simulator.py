"""Strategic policy simulation for geopolitical MDP systems."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

from ..base_module import BaseModule
from ._data_loader import default_data_file, load_systems


class StrategicPolicySimulatorModule(BaseModule):
	"""Aggregates rule scores into strategic action recommendations."""

	def __init__(self) -> None:
		super().__init__(
			name="StrategicPolicySimulatorModule",
			version="1.0.0",
			category="geopolitics",
		)
		self.description = (
			"Maps current signals to policy action groupings using MDP-style "
			"systems defined in nations.json."
		)
		self.required_inputs = ["system_name", "signals"]
		self.tags = ["geopolitics", "simulation", "policy"]
		self.dependencies = ["nations.json"]
		self.input_schema = {
			"system_name": {
				"type": "string",
				"description": "Strategic simulation system name (e.g., RussiaForeignPolicyMDP)",
			},
			"signals": {
				"type": "object",
				"description": "Signal strength map (0-1 floats)",
			},
			"action_groups": {
				"type": "object",
				"description": "Optional mapping of action labels to rule_id lists",
			},
		}
		self._data_file = default_data_file()
		self._systems_cache, self._data_file, self._load_error = load_systems(
			self._data_file
		)

	def get_output_schema(self) -> Dict[str, Any]:
		return {
			"status": "success|error",
			"data": {
				"system_name": "str",
				"domain": "str",
				"actions": [
					{
						"action": "str",
						"rules": [
							{
								"rule_id": "str",
								"description": "str",
								"score": "float",
								"matched_signals": ["str"],
								"missing_signals": ["str"],
							}
						],
						"aggregate_score": "float",
						"rationale": "str",
					}
				],
			},
			"diagnostics": {
				"missing_rules": ["str"],
				"missing_signals": ["str"],
				"notes": ["str"],
			},
		}

	def execute(self, **kwargs: Any) -> Dict[str, Any]:
		if self._load_error:
			return {
				"status": "error",
				"message": f"Failed to load systems: {self._load_error}",
			}

		system_name = kwargs.get("system_name")
		if not system_name:
			return {"status": "error", "message": "system_name is required"}

		signals = kwargs.get("signals")
		if not isinstance(signals, dict):
			return {"status": "error", "message": "signals must be a dict"}

		action_groups = kwargs.get("action_groups")
		if action_groups is not None and not isinstance(action_groups, dict):
			return {
				"status": "error",
				"message": "action_groups must be a dict when provided",
			}

		system = self._systems_cache.get(system_name)
		if not system:
			return {
				"status": "error",
				"message": f"System '{system_name}' not found in nations.json",
			}

		action_groups = action_groups or system.get("action_groups")
		if not action_groups:
			return {
				"status": "error",
				"message": "No action_groups defined; provide them explicitly",
			}

		rules_index = {rule.get("rule_id"): rule for rule in system.get("rules", [])}
		evaluations: Dict[str, Dict[str, Any]] = {}
		diagnostics = {"missing_rules": [], "missing_signals": [], "notes": []}

		for action, rule_ids in action_groups.items():
			matched_rules = []
			aggregate_score = 0.0
			missing_rules = []

			for rule_id in rule_ids or []:
				rule = rules_index.get(rule_id)
				if not rule:
					missing_rules.append(rule_id)
					continue

				evaluation = self._evaluate_rule(rule, signals, diagnostics)
				aggregate_score += evaluation["score"]
				matched_rules.append(
					{
						"rule_id": rule_id,
						"description": rule.get("description", ""),
						"score": evaluation["score"],
						"matched_signals": evaluation["matched_signals"],
						"missing_signals": evaluation["missing_signals"],
					}
				)

			if missing_rules:
				diagnostics["missing_rules"].extend(missing_rules)

			evaluations[action] = {
				"action": action,
				"rules": matched_rules,
				"aggregate_score": aggregate_score,
				"rationale": self._build_rationale(matched_rules, aggregate_score),
			}

		ranked_actions = self._rank_actions(evaluations)

		return {
			"status": "success",
			"data": {
				"system_name": system_name,
				"domain": system.get("domain", "unknown"),
				"actions": ranked_actions,
			},
			"diagnostics": diagnostics,
		}

	def get_dependencies(self) -> List[str]:
		deps = super().get_dependencies()
		if self._data_file:
			deps.append(str(self._data_file))
		return deps

	def reload_systems(self, data_file: Optional[Path] = None) -> None:
		self._systems_cache, self._data_file, self._load_error = load_systems(
			data_file or self._data_file
		)

	def _evaluate_rule(
		self,
		rule: Dict[str, Any],
		signals: Dict[str, float],
		diagnostics: Dict[str, List[str]],
	) -> Dict[str, Any]:
		weight = float(rule.get("weight", 1.0))
		signal_refs = rule.get("signals") or {}

		matched_signals: List[str] = []
		missing_signals: List[str] = []
		score = 0.0

		for signal_key, threshold in signal_refs.items():
			value = signals.get(signal_key)
			if value is None:
				missing_signals.append(signal_key)
				continue

			if value >= float(threshold):
				matched_signals.append(signal_key)
				score += value

		if missing_signals:
			diagnostics["missing_signals"].extend(missing_signals)

		normalized_score = score / max(len(signal_refs), 1)
		return {
			"score": normalized_score * weight,
			"matched_signals": matched_signals,
			"missing_signals": missing_signals,
		}

	def _build_rationale(
		self, matched_rules: List[Dict[str, Any]], aggregate_score: float
	) -> str:
		if not matched_rules:
			return "No supporting rules triggered."

		top_rules = sorted(
			matched_rules,
			key=lambda rule: rule.get("score", 0.0),
			reverse=True,
		)[:3]

		parts = [
			f"Aggregate score: {aggregate_score:.2f}",
			"Top supporting rules:",
		]

		for rule in top_rules:
			description = rule.get("description", "") or "No description"
			score = rule.get("score", 0.0)
			matched = ", ".join(rule.get("matched_signals", [])) or "none"
			parts.append(f"- {description} (score {score:.2f}; signals: {matched})")

		return " \n".join(parts)

	def _rank_actions(
		self, evaluations: Dict[str, Dict[str, Any]]
	) -> List[Dict[str, Any]]:
		return sorted(
			evaluations.values(),
			key=lambda item: item.get("aggregate_score", 0.0),
			reverse=True,
		)
