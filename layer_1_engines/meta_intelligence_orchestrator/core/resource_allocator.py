"""
Resource Allocator — Stage 4.

Distributes the token budget across systems and assigns model tiers.
Budget proportions are normalised so they always sum to 1.0.
"""
from __future__ import annotations

from typing import Any, Dict, List

from ..models import ExecutionMode, OrchestratorMode, ResourceAllocation, SystemSelection

# Default raw proportions (normalised inside _proportions())
_DEFAULT_PROPORTIONS: Dict[str, float] = {
    "AME": 0.25,
    "ASC": 0.50,
    "AEE": 0.20,
}
_FALLBACK_PROPORTION = 0.20

_TIER_FAST      = "fast"
_TIER_STANDARD  = "standard"
_TIER_PREMIUM   = "premium"

_TIER_TABLES: Dict[ExecutionMode, Dict[str, str]] = {
    ExecutionMode.FAST_PATH:   {"AME": _TIER_FAST,     "ASC": _TIER_FAST,     "AEE": _TIER_FAST},
    ExecutionMode.DEEP_PATH:   {"AME": _TIER_STANDARD, "ASC": _TIER_PREMIUM,  "AEE": _TIER_STANDARD},
    ExecutionMode.HYBRID_PATH: {"AME": _TIER_FAST,     "ASC": _TIER_STANDARD, "AEE": _TIER_FAST},
}


class ResourceAllocator:
    """Distribute compute budget across selected systems."""

    def allocate(
        self,
        selection: SystemSelection,
        strategy: ExecutionMode,
        mode: OrchestratorMode,
        compute_budget: Dict[str, Any] = None,
    ) -> ResourceAllocation:
        budget  = compute_budget or {}
        total   = int(budget.get("tokens", 50_000))
        systems = selection.pipeline_chain or selection.primary_systems

        props     = self._proportions(systems)
        token_map = {s: int(total * props[s]) for s in systems}

        tier_table  = _TIER_TABLES.get(strategy, _TIER_TABLES[ExecutionMode.HYBRID_PATH])
        model_tiers = {s: tier_table.get(s, _TIER_STANDARD) for s in systems}

        # Sequential execution order (one system per batch, respecting chain order)
        exec_order: List[List[str]] = [[s] for s in systems]

        return ResourceAllocation(
            token_budget_per_system=token_map,
            execution_order=exec_order,
            model_tier_per_system=model_tiers,
            total_budget=total,
            parallel=False,
        )

    def _proportions(self, systems: List[str]) -> Dict[str, float]:
        raw   = {s: _DEFAULT_PROPORTIONS.get(s, _FALLBACK_PROPORTION) for s in systems}
        total = sum(raw.values()) or 1.0
        return {s: v / total for s, v in raw.items()}
