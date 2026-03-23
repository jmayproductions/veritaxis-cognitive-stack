"""
SpectrumInitializerAgent (MPSS-007)
Validates and registers outlets with baseline NPVs.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

from layer_2_intelligence.mpss.models import (
    MPSSRegistry, MediaOutlet, MediaTier, NarrativePositionVector, CalibrationRecord,
)


@dataclass
class InitializerResult:
    accepted: List[str] = field(default_factory=list)
    rejected: List[str] = field(default_factory=list)
    flags:    List[str] = field(default_factory=list)

    def describe(self) -> dict:
        return {
            "agent":    "SpectrumInitializerAgent",
            "accepted": len(self.accepted),
            "rejected": len(self.rejected),
            "flags":    self.flags,
        }


class SpectrumInitializerAgent:
    """Validates all outlets in registry for NPV bounds and tier integrity."""

    NPV_BOUNDS   = (-100.0, 100.0)
    VALID_TIERS  = set(MediaTier)

    def __init__(self, registry: MPSSRegistry) -> None:
        self.registry = registry
        self._result: Optional[InitializerResult] = None

    def run(self) -> InitializerResult:
        result = InitializerResult()
        for oid, outlet in self.registry.outlets.items():
            issues = self._validate(oid, outlet)
            if issues:
                result.rejected.append(oid)
                result.flags.extend(issues)
                outlet.flags.extend([f"INIT_FAIL:{i}" for i in issues])
            else:
                result.accepted.append(oid)
        self._result = result
        return result

    def _validate(self, oid: str, outlet: MediaOutlet) -> List[str]:
        issues: List[str] = []
        lo, hi = self.NPV_BOUNDS
        for i, v in enumerate(outlet.npv.as_list()):
            if not (lo <= v <= hi):
                issues.append(f"NPV_AXIS_{i}_OUT_OF_BOUNDS:{oid}:{v:.1f}")
        if outlet.audience_size_m < 0:
            issues.append(f"NEGATIVE_AUDIENCE:{oid}")
        if outlet.tier not in self.VALID_TIERS:
            issues.append(f"INVALID_TIER:{oid}")
        return issues

    def register_outlet(self, outlet: MediaOutlet, confidence: float = 0.85) -> bool:
        """Add a single new outlet to the registry with a calibration record."""
        issues = self._validate(outlet.outlet_id, outlet)
        if issues:
            return False
        self.registry.outlets[outlet.outlet_id] = outlet
        self.registry.calibrations[outlet.outlet_id] = CalibrationRecord(
            outlet_id        = outlet.outlet_id,
            multi_source     = confidence >= 0.80,
            temporal_check   = False,
            outlier_flag     = False,
            confidence_score = confidence,
        )
        return True

    def describe(self) -> dict:
        if self._result:
            return self._result.describe()
        return {"agent": "SpectrumInitializerAgent", "status": "not_run"}
