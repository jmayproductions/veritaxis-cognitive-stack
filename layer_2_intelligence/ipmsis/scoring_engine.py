"""ipmsis/scoring_engine.py — 7 stateless engines + IPMSISEngine facade.

Each engine reads components from the registry records and re-derives the algorithm
output for validation, ranking, and reporting.

Engines:
- NFSIEngine  — Narrative Formation Speed Index
- VVSEngine   — Verification vs Velocity Score
- NDIEngine   — Narrative Divergence Index
- NCDEngine   — Narrative Cohesion Differential
- OJCSEngine  — OSINT Journalism Capability Score
- ISIEngine   — Incentive Structure Index
- SABEngine   — Suppression vs Amplification Balance
- IPMSISEngine — Facade: ranking, cross-ecosystem comparison, MEIR report
"""
from __future__ import annotations

from typing import Dict, List, Tuple

from .models import (
    IPMSISRegistry,
    NFSILevel, VVSLevel, NDILevel, NCDLevel, OJCSLevel, ISILevel, SABLevel,
    MediaEcosystem,
)


# ─────────────────────────────────────────────────────────────────────────────
# 1. NFSIEngine
# ─────────────────────────────────────────────────────────────────────────────

class NFSIEngine:
    """Narrative Formation Speed Index.

    NFSI = (time_to_first_signal + iteration_frequency + cross_platform_latency) / 3
    Bands: LOW(0-25), MODERATE(26-50), HIGH(51-75), RAPID(76-100)
    """

    @staticmethod
    def compute(tfs: int, if_: int, cpl: int) -> float:
        return round((tfs + if_ + cpl) / 3, 2)

    @staticmethod
    def classify(nfsi: float) -> NFSILevel:
        if nfsi <= 25:
            return NFSILevel.LOW
        if nfsi <= 50:
            return NFSILevel.MODERATE
        if nfsi <= 75:
            return NFSILevel.HIGH
        return NFSILevel.RAPID

    def validate_record(self, topic_id: str, reg: IPMSISRegistry) -> Dict:
        rec = reg.nfsi_records[topic_id]
        indep_derived = self.compute(
            rec.independent_time_to_first_signal,
            rec.independent_iteration_frequency,
            rec.independent_cross_platform_latency,
        )
        ms_derived = self.compute(
            rec.mainstream_time_to_first_signal,
            rec.mainstream_iteration_frequency,
            rec.mainstream_cross_platform_latency,
        )
        return {
            "topic_id": topic_id,
            "independent": {
                "stored": rec.independent_nfsi,
                "derived": indep_derived,
                "match": abs(rec.independent_nfsi - indep_derived) < 0.01,
                "level": self.classify(indep_derived),
            },
            "mainstream": {
                "stored": rec.mainstream_nfsi,
                "derived": ms_derived,
                "match": abs(rec.mainstream_nfsi - ms_derived) < 0.01,
                "level": self.classify(ms_derived),
            },
        }


# ─────────────────────────────────────────────────────────────────────────────
# 2. VVSEngine
# ─────────────────────────────────────────────────────────────────────────────

class VVSEngine:
    """Verification vs Velocity Score.

    VVS = VerificationDepth - PublicationSpeedVariance (per ecosystem)
    Bands: EXTREME_SPEED(< -50), SPEED_WEIGHTED(-50 to -1),
           VERIFICATION_WEIGHTED(1 to 60), DEEPLY_VERIFIED(> 60)
    """

    @staticmethod
    def compute(verification_depth: int, speed_variance: int) -> int:
        return verification_depth - speed_variance

    @staticmethod
    def classify(vvs: int) -> VVSLevel:
        if vvs < -50:
            return VVSLevel.EXTREME_SPEED
        if vvs < 0:
            return VVSLevel.SPEED_WEIGHTED
        if vvs <= 60:
            return VVSLevel.VERIFICATION_WEIGHTED
        return VVSLevel.DEEPLY_VERIFIED

    def validate_record(self, topic_id: str, reg: IPMSISRegistry) -> Dict:
        rec = reg.vvs_records[topic_id]
        indep_derived = self.compute(rec.independent_verification_depth, rec.independent_speed_variance)
        ms_derived = self.compute(rec.mainstream_verification_depth, rec.mainstream_speed_variance)
        return {
            "topic_id": topic_id,
            "independent": {
                "stored": rec.independent_vvs,
                "derived": indep_derived,
                "match": rec.independent_vvs == indep_derived,
                "level": self.classify(indep_derived),
            },
            "mainstream": {
                "stored": rec.mainstream_vvs,
                "derived": ms_derived,
                "match": rec.mainstream_vvs == ms_derived,
                "level": self.classify(ms_derived),
            },
        }


# ─────────────────────────────────────────────────────────────────────────────
# 3. NDIEngine
# ─────────────────────────────────────────────────────────────────────────────

class NDIEngine:
    """Narrative Divergence Index.

    NDI = (claim_embedding_distance + topic_distribution_gap + framing_vector_distance) / 3
    Bands: ALIGNED(0-20), MODERATE_DIVERGENCE(21-50), HIGH_DIVERGENCE(51-80), OPPOSITIONAL(81-100)
    """

    @staticmethod
    def compute(ced: int, tdg: int, fvd: int) -> float:
        return round((ced + tdg + fvd) / 3, 2)

    @staticmethod
    def classify(ndi: float) -> NDILevel:
        if ndi <= 20:
            return NDILevel.ALIGNED
        if ndi <= 50:
            return NDILevel.MODERATE_DIVERGENCE
        if ndi <= 80:
            return NDILevel.HIGH_DIVERGENCE
        return NDILevel.OPPOSITIONAL

    def rank_topics(self, reg: IPMSISRegistry) -> List[str]:
        """Return topic IDs sorted by NDI descending (highest divergence first)."""
        return sorted(
            reg.ndi_records,
            key=lambda tid: reg.ndi_records[tid].raw_ndi,
            reverse=True,
        )

    def validate_record(self, topic_id: str, reg: IPMSISRegistry) -> Dict:
        rec = reg.ndi_records[topic_id]
        derived = self.compute(
            rec.claim_embedding_distance,
            rec.topic_distribution_gap,
            rec.framing_vector_distance,
        )
        return {
            "topic_id": topic_id,
            "stored": rec.raw_ndi,
            "derived": derived,
            "match": abs(rec.raw_ndi - derived) < 0.01,
            "level": self.classify(derived),
        }


# ─────────────────────────────────────────────────────────────────────────────
# 4. NCDEngine
# ─────────────────────────────────────────────────────────────────────────────

class NCDEngine:
    """Narrative Cohesion Differential.

    NCD = mainstream_nci - independent_nci
    Bands: STRONGLY_INDEPENDENT(< -20), SLIGHTLY_INDEPENDENT(-20 to -1),
           EQUAL_COHESION(0), SLIGHTLY_MAINSTREAM(1 to 20), STRONGLY_MAINSTREAM(> 20)
    """

    @staticmethod
    def compute(mainstream_nci: int, independent_nci: int) -> int:
        return mainstream_nci - independent_nci

    @staticmethod
    def classify(ncd: int) -> NCDLevel:
        if ncd < -20:
            return NCDLevel.STRONGLY_INDEPENDENT
        if ncd < 0:
            return NCDLevel.SLIGHTLY_INDEPENDENT
        if ncd == 0:
            return NCDLevel.EQUAL_COHESION
        if ncd <= 20:
            return NCDLevel.SLIGHTLY_MAINSTREAM
        return NCDLevel.STRONGLY_MAINSTREAM

    def validate_record(self, topic_id: str, reg: IPMSISRegistry) -> Dict:
        rec = reg.ncd_records[topic_id]
        derived = self.compute(rec.mainstream_nci, rec.independent_nci)
        return {
            "topic_id": topic_id,
            "stored": rec.raw_ncd,
            "derived": derived,
            "match": rec.raw_ncd == derived,
            "level": self.classify(derived),
        }


# ─────────────────────────────────────────────────────────────────────────────
# 5. OJCSEngine
# ─────────────────────────────────────────────────────────────────────────────

class OJCSEngine:
    """OSINT Journalism Capability Score.

    OJCS = (primary_source_usage + data_analysis_depth + cross_source_synthesis
            + audience_sourced_investigation + transparency_of_evidence) / 5
    Bands: LOW(0-33), MODERATE(34-55), HIGH(56-75), EXPERT(76-100)
    """

    @staticmethod
    def compute(ps: int, da: int, cs: int, aus: int, te: int) -> float:
        return round((ps + da + cs + aus + te) / 5, 2)

    @staticmethod
    def classify(ojcs: float) -> OJCSLevel:
        if ojcs <= 33:
            return OJCSLevel.LOW
        if ojcs <= 55:
            return OJCSLevel.MODERATE
        if ojcs <= 75:
            return OJCSLevel.HIGH
        return OJCSLevel.EXPERT

    def validate_record(self, ecosystem_id: str, reg: IPMSISRegistry) -> Dict:
        rec = reg.ojcs_records[ecosystem_id]
        derived = self.compute(
            rec.primary_source_usage, rec.data_analysis_depth,
            rec.cross_source_synthesis, rec.audience_sourced_investigation,
            rec.transparency_of_evidence,
        )
        return {
            "ecosystem_id": ecosystem_id,
            "stored": rec.raw_ojcs,
            "derived": derived,
            "match": abs(rec.raw_ojcs - derived) < 0.01,
            "level": self.classify(derived),
        }


# ─────────────────────────────────────────────────────────────────────────────
# 6. ISIEngine
# ─────────────────────────────────────────────────────────────────────────────

class ISIEngine:
    """Incentive Structure Index.

    ISI = (revenue_dependence + audience_sensitivity + institutional_constraint) / 3
    Bands: LOW(0-25), MODERATE(26-50), HIGH(51-75), EXTREME(76-100)
    """

    @staticmethod
    def compute(rv: int, aus: int, ic: int) -> float:
        return round((rv + aus + ic) / 3, 2)

    @staticmethod
    def classify(isi: float) -> ISILevel:
        if isi <= 25:
            return ISILevel.LOW
        if isi <= 50:
            return ISILevel.MODERATE
        if isi <= 75:
            return ISILevel.HIGH
        return ISILevel.EXTREME

    def validate_record(self, ecosystem_id: str, reg: IPMSISRegistry) -> Dict:
        rec = reg.isi_records[ecosystem_id]
        derived = self.compute(
            rec.revenue_dependence, rec.audience_sensitivity,
            rec.institutional_constraint,
        )
        return {
            "ecosystem_id": ecosystem_id,
            "stored": rec.raw_isi,
            "derived": derived,
            "match": abs(rec.raw_isi - derived) < 0.01,
            "level": self.classify(derived),
        }


# ─────────────────────────────────────────────────────────────────────────────
# 7. SABEngine
# ─────────────────────────────────────────────────────────────────────────────

class SABEngine:
    """Suppression vs Amplification Balance.

    SAB = Coverage_independent - Coverage_mainstream
    Bands: MAINSTREAM_DOMINANT(-100 to -50), MAINSTREAM_LEANING(-49 to -1),
           BALANCED(0), INDEPENDENT_LEANING(1 to 49), INDEPENDENT_DOMINANT(50 to 100)
    """

    @staticmethod
    def compute(independent_coverage: int, mainstream_coverage: int) -> int:
        return independent_coverage - mainstream_coverage

    @staticmethod
    def classify(sab: int) -> SABLevel:
        if sab <= -50:
            return SABLevel.MAINSTREAM_DOMINANT
        if sab < 0:
            return SABLevel.MAINSTREAM_LEANING
        if sab == 0:
            return SABLevel.BALANCED
        if sab < 50:
            return SABLevel.INDEPENDENT_LEANING
        return SABLevel.INDEPENDENT_DOMINANT

    def rank_topics(self, reg: IPMSISRegistry) -> List[str]:
        """Return topic IDs sorted by SAB descending (most independent-dominant first)."""
        return sorted(
            reg.sab_records,
            key=lambda tid: reg.sab_records[tid].raw_sab,
            reverse=True,
        )

    def validate_record(self, topic_id: str, reg: IPMSISRegistry) -> Dict:
        rec = reg.sab_records[topic_id]
        derived = self.compute(rec.independent_coverage, rec.mainstream_coverage)
        return {
            "topic_id": topic_id,
            "stored": rec.raw_sab,
            "derived": derived,
            "match": rec.raw_sab == derived,
            "level": self.classify(derived),
        }


# ─────────────────────────────────────────────────────────────────────────────
# 8. IPMSISEngine — Facade with rankings, comparisons, MEIR output
# ─────────────────────────────────────────────────────────────────────────────

class IPMSISEngine:
    """Facade engine combining all 7 algorithm engines.

    Provides cross-engine rankings, NFSI gap analysis, and ecosystem comparison.
    """

    def __init__(self, registry: IPMSISRegistry) -> None:
        self.registry = registry
        self.nfsi = NFSIEngine()
        self.vvs = VVSEngine()
        self.ndi = NDIEngine()
        self.ncd = NCDEngine()
        self.ojcs = OJCSEngine()
        self.isi = ISIEngine()
        self.sab = SABEngine()

    # ── Rankings ──────────────────────────────────────────────────────────────

    def rank_by_ndi(self) -> List[str]:
        """Topic IDs sorted by NDI descending (most oppositional first)."""
        return self.ndi.rank_topics(self.registry)

    def rank_by_sab(self) -> List[str]:
        """Topic IDs sorted by SAB descending (most independent-dominant first)."""
        return self.sab.rank_topics(self.registry)

    def rank_by_nfsi_gap(self) -> List[str]:
        """Topic IDs sorted by (indep_NFSI - ms_NFSI) descending."""
        return sorted(
            self.registry.nfsi_records,
            key=lambda tid: self._nfsi_gap(tid),
            reverse=True,
        )

    def _nfsi_gap(self, topic_id: str) -> float:
        rec = self.registry.nfsi_records[topic_id]
        return round(rec.independent_nfsi - rec.mainstream_nfsi, 2)

    def nfsi_gap(self, topic_id: str) -> float:
        return self._nfsi_gap(topic_id)

    # ── Ecosystem comparison ──────────────────────────────────────────────────

    def ecosystem_comparison(self) -> Dict:
        indep_ojcs = self.registry.ojcs_records["INDEPENDENT"]
        ms_ojcs = self.registry.ojcs_records["MAINSTREAM"]
        indep_isi = self.registry.isi_records["INDEPENDENT"]
        ms_isi = self.registry.isi_records["MAINSTREAM"]

        nfsi_values = {
            tid: {
                "independent": rec.independent_nfsi,
                "mainstream": rec.mainstream_nfsi,
                "gap": round(rec.independent_nfsi - rec.mainstream_nfsi, 2),
            }
            for tid, rec in self.registry.nfsi_records.items()
        }
        ndi_values = {
            tid: {"ndi": rec.raw_ndi, "level": rec.ndi_level.value}
            for tid, rec in self.registry.ndi_records.items()
        }
        sab_values = {
            tid: {"sab": rec.raw_sab, "level": rec.sab_level.value}
            for tid, rec in self.registry.sab_records.items()
        }

        return {
            "ojcs": {
                "INDEPENDENT": {
                    "score": indep_ojcs.raw_ojcs,
                    "level": indep_ojcs.ojcs_level.value,
                },
                "MAINSTREAM": {
                    "score": ms_ojcs.raw_ojcs,
                    "level": ms_ojcs.ojcs_level.value,
                },
            },
            "isi": {
                "INDEPENDENT": {
                    "score": indep_isi.raw_isi,
                    "level": indep_isi.isi_level.value,
                    "drivers": {
                        "revenue_dependence": indep_isi.revenue_dependence,
                        "audience_sensitivity": indep_isi.audience_sensitivity,
                        "institutional_constraint": indep_isi.institutional_constraint,
                    },
                },
                "MAINSTREAM": {
                    "score": ms_isi.raw_isi,
                    "level": ms_isi.isi_level.value,
                    "drivers": {
                        "revenue_dependence": ms_isi.revenue_dependence,
                        "audience_sensitivity": ms_isi.audience_sensitivity,
                        "institutional_constraint": ms_isi.institutional_constraint,
                    },
                },
            },
            "nfsi": nfsi_values,
            "ndi": ndi_values,
            "sab": sab_values,
            "rankings": {
                "by_ndi": self.rank_by_ndi(),
                "by_sab": self.rank_by_sab(),
                "by_nfsi_gap": self.rank_by_nfsi_gap(),
            },
        }

    # ── MEIR — Media Ecosystem Intelligence Report ────────────────────────────

    def meir(self) -> Dict:
        reg = self.registry
        oppositional = reg.get_oppositional_topics()
        indep_dominant = reg.get_independent_dominant_topics()
        ms_leaning = reg.get_mainstream_leaning_topics()
        high_ndi = reg.get_high_ndi_topics()

        return {
            "module": "IPMSIS v1.0",
            "report_type": "MEIR",
            "full_name": "Media Ecosystem Intelligence Report",
            "description": (
                "Probabilistic, evidence-weighted, non-normative comparison of "
                "independent creator ecosystems vs institutional mainstream media "
                "across 7 structural algorithms."
            ),
            "algorithms": {
                "NFSI": "Narrative Formation Speed Index",
                "VVS": "Verification vs Velocity Score",
                "NDI": "Narrative Divergence Index",
                "NCD": "Narrative Cohesion Differential",
                "OJCS": "OSINT Journalism Capability Score",
                "ISI": "Incentive Structure Index",
                "SAB": "Suppression vs Amplification Balance",
            },
            "entities": {
                "total": len(reg.entities),
                "independent": len(reg.get_independent_entities()),
                "mainstream": len(reg.get_mainstream_entities()),
            },
            "topics": {
                "total": len(reg.topics),
                "oppositional_ndi": oppositional,
                "independent_dominant_sab": indep_dominant,
                "mainstream_leaning_sab": ms_leaning,
                "high_divergence_ndi": high_ndi,
            },
            "ecosystem_scores": {
                "INDEPENDENT": {
                    "ojcs": reg.ojcs_records["INDEPENDENT"].raw_ojcs,
                    "ojcs_level": reg.ojcs_records["INDEPENDENT"].ojcs_level.value,
                    "isi": reg.isi_records["INDEPENDENT"].raw_isi,
                    "isi_level": reg.isi_records["INDEPENDENT"].isi_level.value,
                },
                "MAINSTREAM": {
                    "ojcs": reg.ojcs_records["MAINSTREAM"].raw_ojcs,
                    "ojcs_level": reg.ojcs_records["MAINSTREAM"].ojcs_level.value,
                    "isi": reg.isi_records["MAINSTREAM"].raw_isi,
                    "isi_level": reg.isi_records["MAINSTREAM"].isi_level.value,
                },
            },
            "rankings": {
                "by_ndi": self.rank_by_ndi(),
                "by_sab": self.rank_by_sab(),
                "by_nfsi_gap": self.rank_by_nfsi_gap(),
            },
            "integration_targets": ["mpss", "msis", "ngids", "bsews", "dcds"],
        }

    # ── Validation (all 7 engines across full registry) ───────────────────────

    def validate_all(self) -> Dict:
        reg = self.registry
        results: Dict = {
            "nfsi": {},
            "vvs": {},
            "ndi": {},
            "ncd": {},
            "ojcs": {},
            "isi": {},
            "sab": {},
        }
        for tid in reg.topics:
            results["nfsi"][tid] = self.nfsi.validate_record(tid, reg)
            results["vvs"][tid] = self.vvs.validate_record(tid, reg)
            results["ndi"][tid] = self.ndi.validate_record(tid, reg)
            results["ncd"][tid] = self.ncd.validate_record(tid, reg)
            results["sab"][tid] = self.sab.validate_record(tid, reg)
        for eid in ("INDEPENDENT", "MAINSTREAM"):
            results["ojcs"][eid] = self.ojcs.validate_record(eid, reg)
            results["isi"][eid] = self.isi.validate_record(eid, reg)
        return results
