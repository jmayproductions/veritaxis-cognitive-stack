"""agents/incentive_agent.py — IncentiveAgent.

Runs ISIEngine for both ecosystems and produces a comparative Incentive
Structure Index report revealing the different drivers behind similarly
high ISI scores in independent vs mainstream ecosystems.
"""
from __future__ import annotations

from typing import Dict

from ..models import IPMSISRegistry
from ..scoring_engine import ISIEngine


class IncentiveAgent:
    KEY = "incentive"

    def __init__(self, registry: IPMSISRegistry) -> None:
        self.registry = registry
        self._isi = ISIEngine()

    def run(self) -> Dict:
        reg = self.registry
        indep_rec = reg.isi_records["INDEPENDENT"]
        ms_rec = reg.isi_records["MAINSTREAM"]

        indep_v = self._isi.validate_record("INDEPENDENT", reg)
        ms_v = self._isi.validate_record("MAINSTREAM", reg)

        # Driver comparison
        driver_deltas = {
            "revenue_dependence": (
                indep_rec.revenue_dependence - ms_rec.revenue_dependence
            ),
            "audience_sensitivity": (
                indep_rec.audience_sensitivity - ms_rec.audience_sensitivity
            ),
            "institutional_constraint": (
                indep_rec.institutional_constraint - ms_rec.institutional_constraint
            ),
        }

        # Key insight: both ecosystems are HIGH ISI, but through different drivers
        isi_gap = round(indep_rec.raw_isi - ms_rec.raw_isi, 2)

        return {
            "agent": self.KEY,
            "INDEPENDENT": {
                "isi": indep_rec.raw_isi,
                "level": indep_rec.isi_level.value,
                "drivers": {
                    "revenue_dependence": indep_rec.revenue_dependence,
                    "audience_sensitivity": indep_rec.audience_sensitivity,
                    "institutional_constraint": indep_rec.institutional_constraint,
                },
                "validated": indep_v["match"],
                "signature": "Audience-dependent: HIGH revenue sensitivity, EXTREME audience feedback loop, LOW institutional constraint",
            },
            "MAINSTREAM": {
                "isi": ms_rec.raw_isi,
                "level": ms_rec.isi_level.value,
                "drivers": {
                    "revenue_dependence": ms_rec.revenue_dependence,
                    "audience_sensitivity": ms_rec.audience_sensitivity,
                    "institutional_constraint": ms_rec.institutional_constraint,
                },
                "validated": ms_v["match"],
                "signature": "Institution-dependent: MODERATE revenue sensitivity, LOW audience feedback sensitivity, EXTREME institutional constraint",
            },
            "isi_gap": isi_gap,
            "driver_deltas": driver_deltas,
            "insight": (
                "Both ecosystems score HIGH on ISI (65.0 vs 67.33) but through opposite incentive mixes. "
                "Independent press is optimized by audience engagement (+38 revenue dep, +38 audience sensitivity). "
                "Mainstream media is optimized by institutional compliance (+62 institutional constraint). "
                "Neither is 'more free' — they are differently constrained."
            ),
        }

    def describe(self) -> str:
        return (
            "IncentiveAgent: Computes Incentive Structure Index (ISI) for both ecosystems, "
            "revealing the distinct incentive driver profiles behind comparably high ISI totals."
        )
