"""
SourceProfilerAgent — MSIS-011 Agent 3

Responsibilities:
  - Update SPAV (Source Political Alignment Vector) for each outlet
  - Detect drift: compare current vector to EMA baseline
  - Flag outlets whose alignment has shifted beyond drift_threshold
  - Compute vector magnitude and confidence decay over time

SPAV: 5 axes, each –100..+100
  economic_policy_axis  : –100 = strong state; +100 = pure market
  governance_axis       : –100 = anarchist; +100 = authoritarian
  cultural_axis         : –100 = progressive; +100 = conservative
  foreign_policy_axis   : –100 = isolationist; +100 = interventionist
  institutional_trust_axis: –100 = anti-institution; +100 = pro-institution

EMA drift: new_ema = alpha * current_value + (1 - alpha) * old_ema
           drift = |new_ema - old_ema| per axis
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from ..models import MSISRegistry, SPAVVector


@dataclass
class DriftReport:
    outlet_id: str
    axis_deltas: Dict[str, float]   # axis_name → absolute change
    max_drift: float
    drifted: bool                   # True if any axis exceeded threshold
    flags: List[str] = field(default_factory=list)


class SourceProfilerAgent:
    """
    Agent 3 — SPAV update and drift detection.

    Usage::
        agent = SourceProfilerAgent(registry)
        reports = agent.run()
    """

    EMA_ALPHA     = 0.30   # smoothing factor (0=frozen, 1=instant)
    DRIFT_THRESHOLD = 10.0  # axis units — flag if any axis shifts more than this

    AXES = [
        "economic_policy_axis",
        "governance_axis",
        "cultural_axis",
        "foreign_policy_axis",
        "institutional_trust_axis",
    ]

    def __init__(self, registry: MSISRegistry) -> None:
        self.registry = registry
        # Stores previous EMA snapshots per outlet: {outlet_id: {axis: ema_value}}
        self._ema_state: Dict[str, Dict[str, float]] = {}

    # ── Public API ──────────────────────────────────────────────────────────

    def run(self) -> List[DriftReport]:
        """
        Run profiling over all SPAV vectors in registry.
        Initialises EMA on first call; computes drift on subsequent calls.
        """
        reports: List[DriftReport] = []

        for outlet_id, vec in self.registry.spav_vectors.items():
            if outlet_id not in self._ema_state:
                self._ema_state[outlet_id] = self._snapshot(vec)
                # First run — no drift yet
                reports.append(DriftReport(
                    outlet_id=outlet_id,
                    axis_deltas={ax: 0.0 for ax in self.AXES},
                    max_drift=0.0,
                    drifted=False,
                    flags=["FIRST_PROFILE"],
                ))
            else:
                report = self._compute_drift(outlet_id, vec)
                self._update_ema(outlet_id, vec)
                reports.append(report)

        return reports

    def update_vector(self, outlet_id: str, updates: Dict[str, float]) -> SPAVVector:
        """
        Apply partial axis updates to an outlet's SPAV vector.
        Values are clamped to –100..+100.
        """
        vec = self.registry.spav_vectors.get(outlet_id)
        if vec is None:
            raise KeyError(f"No SPAV vector for outlet '{outlet_id}'")

        for axis, value in updates.items():
            if axis not in self.AXES:
                raise ValueError(f"Unknown axis '{axis}'")
            clamped = max(-100.0, min(100.0, value))
            setattr(vec, axis, clamped)

        return vec

    def magnitude(self, outlet_id: str) -> float:
        """Euclidean magnitude of SPAV vector (0–~224 for 5 axes at ±100)."""
        vec = self.registry.spav_vectors.get(outlet_id)
        if vec is None:
            raise KeyError(f"No SPAV vector for '{outlet_id}'")
        return vec.magnitude()

    def most_extreme(self, top_n: int = 3) -> List[Tuple[str, float]]:
        """Return (outlet_id, magnitude) sorted descending — highest alignment extremity."""
        ranked = [
            (oid, self.magnitude(oid))
            for oid in self.registry.spav_vectors
        ]
        return sorted(ranked, key=lambda x: x[1], reverse=True)[:top_n]

    def describe(self) -> dict:
        return {
            "agent": "SourceProfilerAgent",
            "role": "MSIS-011 Agent 3 — SPAV update and drift detection",
            "outlets_tracked": len(self.registry.spav_vectors),
            "ema_alpha": self.EMA_ALPHA,
            "drift_threshold": self.DRIFT_THRESHOLD,
        }

    # ── Internals ───────────────────────────────────────────────────────────

    def _snapshot(self, vec: SPAVVector) -> Dict[str, float]:
        return {ax: getattr(vec, ax) for ax in self.AXES}

    def _compute_drift(self, outlet_id: str, vec: SPAVVector) -> DriftReport:
        old_ema = self._ema_state[outlet_id]
        current = self._snapshot(vec)

        new_ema = {
            ax: self.EMA_ALPHA * current[ax] + (1 - self.EMA_ALPHA) * old_ema[ax]
            for ax in self.AXES
        }

        deltas = {ax: abs(new_ema[ax] - old_ema[ax]) for ax in self.AXES}
        max_drift = max(deltas.values())
        drifted = max_drift >= self.DRIFT_THRESHOLD

        flags: List[str] = []
        if drifted:
            worst = max(deltas, key=deltas.get)  # type: ignore[arg-type]
            flags.append(f"DRIFT_DETECTED:{outlet_id}:axis={worst}:delta={deltas[worst]:.2f}")

        magnitude = math.sqrt(sum(v ** 2 for v in current.values()))
        if magnitude < 20.0:
            flags.append(f"LOW_MAGNITUDE:{outlet_id}:{magnitude:.2f}")

        return DriftReport(
            outlet_id  = outlet_id,
            axis_deltas= deltas,
            max_drift  = round(max_drift, 3),
            drifted    = drifted,
            flags      = flags,
        )

    def _update_ema(self, outlet_id: str, vec: SPAVVector) -> None:
        old_ema = self._ema_state[outlet_id]
        current = self._snapshot(vec)
        self._ema_state[outlet_id] = {
            ax: self.EMA_ALPHA * current[ax] + (1 - self.EMA_ALPHA) * old_ema[ax]
            for ax in self.AXES
        }
