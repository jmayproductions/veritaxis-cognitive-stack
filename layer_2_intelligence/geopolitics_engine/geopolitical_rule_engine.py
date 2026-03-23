"""Geopolitical rule evaluation module.

Loads nation-state rule systems from ``nations.json`` and evaluates which
narratives or strategic responses should activate for the provided signal map.
"""

from __future__ import annotations

import math
import operator
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from ..base_module import BaseModule
from ._data_loader import default_data_file, load_systems


@dataclass
class RuleEvaluation:
    """Container for per-rule evaluation results."""

    rule_id: str
    description: str
    logic_type: str
    activation_score: float
    threshold: float
    activated: bool
    missing_inputs: List[str]
    exceptions_triggered: List[str]
    contradiction_flags: List[str]
    coverage: float

    def to_dict(self) -> Dict[str, Any]:
        """Expose the evaluation as a serialisable dictionary."""

        return {
            "rule_id": self.rule_id,
            "description": self.description,
            "logic_type": self.logic_type,
            "activation_score": round(self.activation_score, 4),
            "threshold": self.threshold,
            "activated": self.activated,
            "missing_inputs": self.missing_inputs,
            "exceptions_triggered": self.exceptions_triggered,
            "contradiction_flags": self.contradiction_flags,
            "coverage": round(self.coverage, 4),
        }


class GeopoliticalRuleEngineModule(BaseModule):
    """Evaluate nation-state rule systems defined in ``nations.json``."""

    def __init__(self) -> None:
        super().__init__(
            name="GeopoliticalRuleEngineModule",
            version="1.0.0",
            category="geopolitics",
        )
        self.description = (
            "Evaluates nation-state narrative and doctrine rules using "
            "signal strength maps."
        )
        self.required_inputs = ["system_name", "signals"]
        self.tags = ["geopolitics", "rule_engine", "narrative"]
        self.dependencies = ["nations.json"]
        self.input_schema = {
            "system_name": {
                "type": "string",
                "description": "Name of the geopolitical system to evaluate.",
            },
            "signals": {
                "type": "object",
                "description": "Dictionary of signal strengths and flags (0-1).",
            },
        }
        self._data_file = default_data_file()
        self._load_error: Optional[str] = None
        self._systems_cache, self._data_file, self._load_error = load_systems(
            self._data_file
        )

    def get_output_schema(self) -> Dict[str, Any]:
        return {
            "status": "success|error",
            "data": {
                "system_name": "str",
                "domain": "str",
                "output_type": "str",
                "rules": [
                    {
                        "rule_id": "str",
                        "description": "str",
                        "logic_type": "str",
                        "activation_score": "float",
                        "threshold": "float",
                        "activated": "bool",
                        "missing_inputs": ["str"],
                        "exceptions_triggered": ["str"],
                        "contradiction_flags": ["str"],
                        "coverage": "float",
                    }
                ],
                "fail_safes": [
                    {
                        "rule": "str",
                        "triggered": "bool",
                    }
                ],
                "log_destination": "str",
            },
            "metadata": {
                "evaluated_rules": "int",
                "activated_rules": "int",
                "activation_ratio": "float",
                "missing_inputs": ["str"],
                "data_file": "str",
            },
        }

    def validate_inputs(self, inputs: Dict[str, Any]) -> bool:
        if not super().validate_inputs(inputs):
            return False
        if not isinstance(inputs.get("system_name"), str):
            return False
        if not isinstance(inputs.get("signals"), dict):
            return False
        return True

    def list_systems(self) -> List[str]:
        """Expose the available system names."""

        return sorted(self._systems_cache.keys())

    def reload_data(self, path: Optional[str] = None) -> None:
        """Reload the JSON definitions from disk."""

        data_path = Path(path) if path else self._data_file
        systems, resolved, error = load_systems(data_path)
        self._systems_cache = systems
        self._data_file = resolved
        self._load_error = error

    def execute(self, inputs: Dict[str, Any], config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        config = config or {}

        if not self.validate_inputs(inputs):
            return self.format_output(
                data={},
                status="error",
                metadata={"reason": "Invalid inputs", "module": self.name},
            )

        if config.get("reload", False):
            custom_path = config.get("data_path")
            self.reload_data(custom_path)

        if not self._systems_cache:
            message = self._load_error or "No geopolitical systems available"
            return self.format_output(
                data={},
                status="error",
                metadata={"reason": message, "module": self.name},
            )

        system_name: str = inputs["system_name"]
        signals: Dict[str, Any] = inputs["signals"]
        system = self._systems_cache.get(system_name)

        if not system:
            return self.format_output(
                data={},
                status="error",
                metadata={
                    "reason": f"Unknown system: {system_name}",
                    "available_systems": self.list_systems(),
                },
            )

        activation_threshold_override = config.get("activation_threshold")
        strict_inputs = config.get("strict_input_check", False)

        evaluated_rules: List[RuleEvaluation] = []
        missing_inputs: set[str] = set()

        for rule in system.get("rules", []):
            evaluation = self._evaluate_rule(
                rule,
                signals,
                activation_threshold_override,
                strict_inputs,
            )
            evaluated_rules.append(evaluation)
            missing_inputs.update(evaluation.missing_inputs)

        activated_rules = [rule for rule in evaluated_rules if rule.activated]
        activation_ratio = (
            len(activated_rules) / len(evaluated_rules)
            if evaluated_rules
            else 0.0
        )

        fail_safes = self._evaluate_fail_safes(system.get("fail_safes", []), signals)

        output_payload = {
            "system_name": system_name,
            "domain": system.get("domain"),
            "output_type": system.get("output_type"),
            "rules": [rule.to_dict() for rule in evaluated_rules],
            "fail_safes": fail_safes,
            "log_destination": system.get("log_destination"),
        }

        metadata = {
            "evaluated_rules": len(evaluated_rules),
            "activated_rules": len(activated_rules),
            "activation_ratio": round(activation_ratio, 4),
            "missing_inputs": sorted(missing_inputs),
            "data_file": str(self._data_file),
        }

        self.log_execution(inputs, output_payload)
        return self.format_output(data=output_payload, metadata=metadata)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _evaluate_rule(
        self,
        rule: Dict[str, Any],
        signals: Dict[str, Any],
        threshold_override: Optional[float],
        strict_inputs: bool,
    ) -> RuleEvaluation:
        rule_id = rule.get("rule_id", "unknown")
        threshold = threshold_override or rule.get("confidence_threshold", 0.5)
        required_inputs: List[str] = rule.get("inputs_required", [])
        weights: Dict[str, float] = rule.get("weights", {})

        coverage_count = 0
        weighted_sum = 0.0
        weight_total = 0.0
        missing_inputs: List[str] = []

        for key in required_inputs:
            value = self._lookup_signal(signals, key)
            weight = weights.get(key, 1.0)
            if value is None:
                missing_inputs.append(self._normalise_key(key))
                continue
            coverage_count += 1
            normalised_value = self._normalise_value(value)
            weighted_sum += weight * normalised_value
            weight_total += weight

        coverage = coverage_count / len(required_inputs) if required_inputs else 1.0
        if strict_inputs and missing_inputs:
            activation_score = 0.0
        else:
            denominator = weight_total if weight_total else max(len(required_inputs), 1)
            activation_score = weighted_sum / denominator

        exceptions_triggered = self._process_conditions(
            rule.get("exceptions", []),
            signals,
        )
        contradiction_flags_triggered = self._process_conditions(
            rule.get("contradiction_flags", []),
            signals,
        )

        activated = activation_score >= threshold and (coverage > 0 or not required_inputs)
        if strict_inputs and missing_inputs:
            activated = False

        return RuleEvaluation(
            rule_id=rule_id,
            description=rule.get("description", ""),
            logic_type=rule.get("logic_type", "if-then"),
            activation_score=activation_score,
            threshold=threshold,
            activated=activated,
            missing_inputs=sorted(set(missing_inputs)),
            exceptions_triggered=exceptions_triggered,
            contradiction_flags=contradiction_flags_triggered,
            coverage=coverage,
        )

    def _process_conditions(
        self,
        conditions: Iterable[str],
        signals: Dict[str, Any],
    ) -> List[str]:
        triggered: List[str] = []
        for condition in conditions or []:
            if self._condition_satisfied(condition, signals):
                triggered.append(condition)
        return triggered

    def _evaluate_fail_safes(
        self,
        fail_safes: Iterable[str],
        signals: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        for entry in fail_safes or []:
            condition = entry
            check = entry
            lower = entry.lower()
            if lower.startswith("if "):
                check = entry[3:]
                if "," in check:
                    check = check.split(",", 1)[0]
            triggered = self._condition_satisfied(check, signals)
            results.append({"rule": condition, "triggered": triggered})
        return results

    def _condition_satisfied(self, expression: str, signals: Dict[str, Any]) -> bool:
        expr = expression.strip()
        if not expr:
            return False

        operators_order = ["<=", ">=", "==", "!=", ">", "<"]
        for op_symbol in operators_order:
            if op_symbol in expr:
                left, right = expr.split(op_symbol, 1)
                left_value = self._lookup_signal(signals, left.strip())
                if left_value is None:
                    return False
                comparator = self._coerce_value(right.strip())
                if comparator is None:
                    return False
                try:
                    return self._compare(left_value, comparator, op_symbol)
                except Exception:
                    return False
        value = self._lookup_signal(signals, expr)
        if value is None:
            return False
        return bool(self._normalise_value(value))

    def _compare(self, left: Any, right: Any, operator_symbol: str) -> bool:
        ops = {
            "<=": operator.le,
            ">=": operator.ge,
            "==": operator.eq,
            "!=": operator.ne,
            ">": operator.gt,
            "<": operator.lt,
        }
        op = ops[operator_symbol]
        left_val = self._coerce_value(left)
        right_val = self._coerce_value(right)
        if left_val is None or right_val is None:
            return False
        return op(left_val, right_val)

    def _lookup_signal(self, signals: Dict[str, Any], key: str) -> Any:
        normalised_key = self._normalise_key(key)
        if normalised_key in signals:
            return signals[normalised_key]
        if key in signals:
            return signals[key]
        if "[" in key and "]" in key:
            base, remainder = key.split("[", 1)
            inner_key = remainder.rstrip("]")
            base_value = self._lookup_signal(signals, base.strip())
            if isinstance(base_value, dict):
                candidates = [inner_key, self._normalise_key(inner_key)]
                for candidate in candidates:
                    if candidate in base_value:
                        return base_value[candidate]
        return None

    def _coerce_value(self, value: Any) -> Optional[float]:
        if isinstance(value, bool):
            return 1.0 if value else 0.0
        if isinstance(value, (int, float)):
            if isinstance(value, float) and not math.isfinite(value):
                return None
            return float(value)
        if isinstance(value, str):
            stripped = value.strip().strip("'\"")
            try:
                return float(stripped)
            except ValueError:
                lowered = stripped.lower()
                if lowered in {"true", "yes", "on"}:
                    return 1.0
                if lowered in {"false", "no", "off"}:
                    return 0.0
                return None
        return None

    def _normalise_value(self, value: Any) -> float:
        if isinstance(value, bool):
            return 1.0 if value else 0.0
        if isinstance(value, (int, float)):
            if isinstance(value, float) and not math.isfinite(value):
                return 0.0
            return float(max(0.0, min(1.0, float(value))))
        if isinstance(value, str):
            return 1.0 if value.strip() else 0.0
        if isinstance(value, Iterable):
            try:
                length = len(value)  # type: ignore[arg-type]
            except TypeError:
                return 0.0
            return 1.0 if length > 0 else 0.0
        return 0.0

    def _normalise_key(self, key: str) -> str:
        return key.strip().replace(" ", "_").replace("-", "_")
