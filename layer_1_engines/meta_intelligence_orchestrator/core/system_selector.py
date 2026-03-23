"""
System Selector — Stage 2.

Maps query classification → optimal system chain.
Respects orchestrator mode (builder / production / research).
"""
from __future__ import annotations

from typing import Dict, List

from ..models import (
    Complexity, OrchestratorMode, QueryClassification,
    SystemSelection, SystemSpec, TaskType,
)

# Base task_type → systems mapping
_TASK_SYSTEM_MAP: Dict[TaskType, List[str]] = {
    TaskType.EXTRACTION: ["AME"],
    TaskType.GENERATION: ["ASC"],
    TaskType.ANALYSIS:   ["ASC"],
    TaskType.SIMULATION: ["ASC", "AEE"],
    TaskType.MULTI_STEP: ["AME", "ASC", "AEE"],
}

# Mode adjustments
_MODE_FORCE_ADD: Dict[OrchestratorMode, List[str]] = {
    OrchestratorMode.BUILDER:   ["AEE"],
    OrchestratorMode.RESEARCH:  ["AME"],
    OrchestratorMode.PRODUCTION: [],
}
_MODE_FORCE_REMOVE: Dict[OrchestratorMode, List[str]] = {
    OrchestratorMode.PRODUCTION: ["AEE"],   # no risky autonomous mutations
    OrchestratorMode.BUILDER:    [],
    OrchestratorMode.RESEARCH:   [],
}

# Canonical dependency order for pipeline chaining
_CHAIN_ORDER = ["AME", "ASC", "AEE"]


class SystemSelector:
    """Decide which systems to activate and in what order."""

    def select(
        self,
        classification: QueryClassification,
        registry: Dict[str, SystemSpec],
        mode: OrchestratorMode = OrchestratorMode.PRODUCTION,
    ) -> SystemSelection:
        # Collect from all detected task types (preserve insertion order)
        candidates: List[str] = []
        for tt in classification.task_types:
            for sys_id in _TASK_SYSTEM_MAP.get(tt, ["ASC"]):
                if sys_id not in candidates:
                    candidates.append(sys_id)

        # Cross-domain HIGH complexity → full AME → ASC → AEE pipeline
        if (
            len(classification.task_types) >= 2
            and classification.complexity == Complexity.HIGH
        ):
            for s in _CHAIN_ORDER:
                if s not in candidates:
                    candidates.append(s)

        # Apply mode modifiers
        for s in _MODE_FORCE_ADD.get(mode, []):
            if s not in candidates:
                candidates.append(s)
        remove = set(_MODE_FORCE_REMOVE.get(mode, []))
        candidates = [c for c in candidates if c not in remove]

        # Filter to registered + enabled systems only
        active = [s for s in candidates if s in registry and registry[s].enabled]
        if not active:
            # Fallback: pick first enabled system in registry
            active = [s for s, spec in registry.items() if spec.enabled][:1]

        # Build pipeline chain in canonical dependency order
        chain = (
            [s for s in _CHAIN_ORDER if s in active]
            + [s for s in active if s not in _CHAIN_ORDER]
        )

        rationale = (
            f"task_types={[t.value for t in classification.task_types]}, "
            f"complexity={classification.complexity.value}, "
            f"mode={mode.value}"
        )

        return SystemSelection(
            primary_systems=active,
            pipeline_chain=chain,
            rationale=rationale,
        )
