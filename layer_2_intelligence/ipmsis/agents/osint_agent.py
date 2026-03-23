"""agents/osint_agent.py — OSINTAgent.

Runs OJCSEngine for both ecosystems (INDEPENDENT, MAINSTREAM) and produces a
side-by-side OSINT Journalism Capability Score analysis.
"""
from __future__ import annotations

from typing import Dict

from ..models import IPMSISRegistry
from ..scoring_engine import OJCSEngine


class OSINTAgent:
    KEY = "osint"

    def __init__(self, registry: IPMSISRegistry) -> None:
        self.registry = registry
        self._ojcs = OJCSEngine()

    def run(self) -> Dict:
        reg = self.registry
        indep_rec = reg.ojcs_records["INDEPENDENT"]
        ms_rec = reg.ojcs_records["MAINSTREAM"]

        indep_v = self._ojcs.validate_record("INDEPENDENT", reg)
        ms_v = self._ojcs.validate_record("MAINSTREAM", reg)

        score_gap = round(indep_rec.raw_ojcs - ms_rec.raw_ojcs, 2)

        # Feature-level comparison
        feature_deltas = {
            "primary_source_usage": indep_rec.primary_source_usage - ms_rec.primary_source_usage,
            "data_analysis_depth": indep_rec.data_analysis_depth - ms_rec.data_analysis_depth,
            "cross_source_synthesis": indep_rec.cross_source_synthesis - ms_rec.cross_source_synthesis,
            "audience_sourced_investigation": (
                indep_rec.audience_sourced_investigation - ms_rec.audience_sourced_investigation
            ),
            "transparency_of_evidence": (
                indep_rec.transparency_of_evidence - ms_rec.transparency_of_evidence
            ),
        }

        return {
            "agent": self.KEY,
            "INDEPENDENT": {
                "ojcs": indep_rec.raw_ojcs,
                "level": indep_rec.ojcs_level.value,
                "components": {
                    "primary_source_usage": indep_rec.primary_source_usage,
                    "data_analysis_depth": indep_rec.data_analysis_depth,
                    "cross_source_synthesis": indep_rec.cross_source_synthesis,
                    "audience_sourced_investigation": indep_rec.audience_sourced_investigation,
                    "transparency_of_evidence": indep_rec.transparency_of_evidence,
                },
                "validated": indep_v["match"],
            },
            "MAINSTREAM": {
                "ojcs": ms_rec.raw_ojcs,
                "level": ms_rec.ojcs_level.value,
                "components": {
                    "primary_source_usage": ms_rec.primary_source_usage,
                    "data_analysis_depth": ms_rec.data_analysis_depth,
                    "cross_source_synthesis": ms_rec.cross_source_synthesis,
                    "audience_sourced_investigation": ms_rec.audience_sourced_investigation,
                    "transparency_of_evidence": ms_rec.transparency_of_evidence,
                },
                "validated": ms_v["match"],
            },
            "gap": score_gap,
            "feature_deltas": feature_deltas,
            "insight": (
                "Independent ecosystem leads on audience_sourced_investigation (+63) "
                "and transparency_of_evidence (+20). Mainstream leads on data_analysis_depth (-17). "
                "OJCS gap of +17.2 points favours independent ecosystem overall."
            ),
        }

    def describe(self) -> str:
        return (
            "OSINTAgent: Computes OSINT Journalism Capability Score (OJCS) for both ecosystems, "
            "providing feature-level comparison and capability gap analysis."
        )
