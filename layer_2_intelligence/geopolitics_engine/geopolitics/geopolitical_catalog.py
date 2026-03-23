"""Catalog module for nations.json geopolitical systems."""

from __future__ import annotations

from fnmatch import fnmatch
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from ..base_module import BaseModule
from ._data_loader import default_data_file, load_systems


class GeopoliticalSystemCatalogModule(BaseModule):
    """Expose metadata about the available geopolitical rule systems."""

    def __init__(self) -> None:
        super().__init__(
            name="GeopoliticalSystemCatalogModule",
            version="1.0.0",
            category="geopolitics",
        )
        self.description = (
            "Lists available geopolitical systems, inputs, and domains from "
            "nations.json"
        )
        self.required_inputs: List[str] = []
        self.tags = ["geopolitics", "catalog", "metadata"]
        self.dependencies = ["nations.json"]
        self.input_schema = {
            "filters": {
                "type": "object",
                "description": "Optional filtering rules (domain, output_type, pattern).",
            }
        }
        self._data_file = default_data_file()
        self._systems_cache, self._data_file, self._load_error = load_systems(
            self._data_file
        )

    def get_output_schema(self) -> Dict[str, Any]:
        return {
            "status": "success|error",
            "data": {
                "systems": [
                    {
                        "system_name": "str",
                        "domain": "str",
                        "output_type": "str",
                        "inputs": ["str"],
                        "rule_count": "int",
                        "fail_safe_count": "int",
                        "log_destination": "str",
                    }
                ],
            },
            "metadata": {
                "total_systems": "int",
                "filtered_systems": "int",
                "data_file": "str",
                "applied_filters": "object",
            },
        }

    def validate_inputs(self, inputs: Dict[str, Any]) -> bool:
        return isinstance(inputs, dict)

    def list_systems(self) -> List[str]:
        return sorted(self._systems_cache.keys())

    def reload_data(self, path: Optional[str] = None) -> None:
        data_path = Path(path) if path else self._data_file
        systems, resolved, error = load_systems(data_path)
        self._systems_cache = systems
        self._data_file = resolved
        self._load_error = error

    def execute(self, inputs: Optional[Dict[str, Any]] = None, config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        inputs = inputs or {}
        config = config or {}

        if config.get("reload", False):
            self.reload_data(config.get("data_path"))

        if not self._systems_cache:
            message = self._load_error or "No geopolitical systems available"
            return self.format_output(
                data={"systems": []},
                status="error",
                metadata={"reason": message, "data_file": str(self._data_file)},
            )

        filters = inputs.get("filters") if isinstance(inputs, dict) else None
        systems = self._apply_filters(self._systems_cache.values(), filters)
        payload = {
            "systems": [
                {
                    "system_name": system.get("system_name"),
                    "domain": system.get("domain"),
                    "output_type": system.get("output_type"),
                    "inputs": system.get("inputs", []),
                    "rule_count": len(system.get("rules", [])),
                    "fail_safe_count": len(system.get("fail_safes", [])),
                    "log_destination": system.get("log_destination"),
                }
                for system in systems
            ]
        }

        metadata = {
            "total_systems": len(self._systems_cache),
            "filtered_systems": len(payload["systems"]),
            "data_file": str(self._data_file),
            "applied_filters": filters or {},
        }

        self.log_execution(inputs, payload)
        return self.format_output(data=payload, metadata=metadata)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _apply_filters(self, systems: Iterable[Dict[str, Any]], filters: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not filters:
            return list(systems)

        domain_filter = filters.get("domain")
        output_filter = filters.get("output_type")
        name_pattern = filters.get("name_pattern")
        includes_inputs = filters.get("requires_inputs")

        if isinstance(domain_filter, str):
            domain_filter = {domain_filter}
        elif isinstance(domain_filter, list):
            domain_filter = set(domain_filter)

        if isinstance(output_filter, str):
            output_filter = {output_filter}
        elif isinstance(output_filter, list):
            output_filter = set(output_filter)

        required_inputs = set(includes_inputs or [])

        result: List[Dict[str, Any]] = []
        for system in systems:
            if domain_filter and system.get("domain") not in domain_filter:
                continue
            if output_filter and system.get("output_type") not in output_filter:
                continue
            if name_pattern and not fnmatch(system.get("system_name", ""), name_pattern):
                continue
            system_inputs = set(system.get("inputs", []))
            if required_inputs and not required_inputs.issubset(system_inputs):
                continue
            result.append(system)
        limit = filters.get("limit")
        if isinstance(limit, int) and limit >= 0:
            return result[:limit]
        return result
