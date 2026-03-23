"""CNDS scoring_engine — rankings, validation, and crisis detection."""
from typing import Any, Dict, List, Tuple
from .models import (
    CNDSRegistry, NTSLevel, CNESLevel, TSSLevel, BCPLevel, RSLevel
)


class CNDSEngine:
    """CNDS scoring and analysis engine."""
    
    def __init__(self, registry: CNDSRegistry):
        self.registry = registry

    # ── Ranking methods ───────────────────────────────────────────────────────

    def rank_by_nts(self) -> List[Tuple[str, float]]:
        """Rank scenarios by Narrative Threat Score (descending)."""
        return sorted([(sid, rec.nts) for sid, rec in self.registry.nts_records.items()], 
                     key=lambda x: x[1], reverse=True)

    def rank_by_cnes(self) -> List[Tuple[str, float]]:
        """Rank scenarios by Counter-Narrative Effectiveness Score (descending)."""
        return sorted([(sid, rec.cnes) for sid, rec in self.registry.cnes_records.items()], 
                     key=lambda x: x[1], reverse=True)

    def rank_by_tss(self) -> List[Tuple[str, float]]:
        """Rank scenarios by Truth Signal Strength (descending)."""
        return sorted([(sid, rec.tss) for sid, rec in self.registry.tss_records.items()], 
                     key=lambda x: x[1], reverse=True)

    def rank_by_bcp(self) -> List[Tuple[str, float]]:
        """Rank scenarios by Belief Correction Probability (descending)."""
        return sorted([(sid, rec.bcp) for sid, rec in self.registry.bcp_records.items()], 
                     key=lambda x: x[1], reverse=True)

    def rank_by_rs(self) -> List[Tuple[str, float]]:
        """Rank scenarios by Resilience Score (descending)."""
        return sorted([(sid, rec.rs) for sid, rec in self.registry.rs_records.items()], 
                     key=lambda x: x[1], reverse=True)

    # ── Category filters ──────────────────────────────────────────────────────

    def critical_threat_scenarios(self) -> List[str]:
        return [sid for sid, rec in self.registry.nts_records.items() if rec.nts_level == NTSLevel.CRITICAL_THREAT]

    def maximum_effectiveness_scenarios(self) -> List[str]:
        return [sid for sid, rec in self.registry.cnes_records.items() if rec.cnes_level == CNESLevel.MAXIMUM_EFFECTIVENESS]

    def verified_truth_scenarios(self) -> List[str]:
        return [sid for sid, rec in self.registry.tss_records.items() if rec.tss_level == TSSLevel.VERIFIED_TRUTH]

    def certain_correction_scenarios(self) -> List[str]:
        return [sid for sid, rec in self.registry.bcp_records.items() if rec.bcp_level == BCPLevel.CERTAIN_CORRECTION]

    def maximum_resilience_scenarios(self) -> List[str]:
        return [sid for sid, rec in self.registry.rs_records.items() if rec.rs_level == RSLevel.MAXIMUM_RESILIENCE]

    def crisis_scenarios(self) -> List[str]:
        """Scenarios with critical threat AND low defense effectiveness — most dangerous."""
        critical = set(self.critical_threat_scenarios())
        low_effective = set([sid for sid, rec in self.registry.cnes_records.items() 
                           if rec.cnes_level == CNESLevel.LOW_EFFECTIVENESS])
        return list(critical & low_effective)

    def defense_gap_scenarios(self) -> List[str]:
        """High threat scenarios with poor defense effectiveness."""
        high_critical = set(self.critical_threat_scenarios() + 
                           [sid for sid, rec in self.registry.nts_records.items() 
                            if rec.nts_level == NTSLevel.HIGH_RISK])
        low_moderate_effective = set([sid for sid, rec in self.registry.cnes_records.items() 
                                    if rec.cnes_level in [CNESLevel.LOW_EFFECTIVENESS, CNESLevel.MODERATE_EFFECTIVENESS]])
        return list(high_critical & low_moderate_effective)

    # ── Aggregate validation ──────────────────────────────────────────────────

    def validate_all(self) -> Dict[str, Dict[str, int]]:
        nts_counts: Dict[str, int] = {}
        for rec in self.registry.nts_records.values():
            k = rec.nts_level.name
            nts_counts[k] = nts_counts.get(k, 0) + 1

        cnes_counts: Dict[str, int] = {}
        for rec in self.registry.cnes_records.values():
            k = rec.cnes_level.name
            cnes_counts[k] = cnes_counts.get(k, 0) + 1

        tss_counts: Dict[str, int] = {}
        for rec in self.registry.tss_records.values():
            k = rec.tss_level.name
            tss_counts[k] = tss_counts.get(k, 0) + 1

        bcp_counts: Dict[str, int] = {}
        for rec in self.registry.bcp_records.values():
            k = rec.bcp_level.name
            bcp_counts[k] = bcp_counts.get(k, 0) + 1

        rs_counts: Dict[str, int] = {}
        for rec in self.registry.rs_records.values():
            k = rec.rs_level.name
            rs_counts[k] = rs_counts.get(k, 0) + 1

        return {
            "nts": nts_counts,
            "cnes": cnes_counts,
            "tss": tss_counts,
            "bcp": bcp_counts,
            "rs": rs_counts,
        }

    # ── Report generation ─────────────────────────────────────────────────────

    def generate_cnds_report(self) -> Dict[str, Any]:
        """Generate Countermeasure & Narrative Defense Report (CNDR)."""
        nts_rank = self.rank_by_nts()
        cnes_rank = self.rank_by_cnes()
        tss_rank = self.rank_by_tss()
        bcp_rank = self.rank_by_bcp()
        rs_rank = self.rank_by_rs()
        validation = self.validate_all()

        return {
            "report_type": "CNDR",
            "module_id": "cnds",
            "stack_position": 19,
            "scenario_count": len(self.registry.scenarios),
            "top_3_nts": nts_rank[:3],
            "top_3_cnes": cnes_rank[:3],
            "top_3_tss": tss_rank[:3],
            "top_3_bcp": bcp_rank[:3],
            "top_3_rs": rs_rank[:3],
            "critical_threat_scenarios": self.critical_threat_scenarios(),
            "maximum_effectiveness_scenarios": self.maximum_effectiveness_scenarios(),
            "verified_truth_scenarios": self.verified_truth_scenarios(),
            "certain_correction_scenarios": self.certain_correction_scenarios(),
            "maximum_resilience_scenarios": self.maximum_resilience_scenarios(),
            "crisis_scenarios": self.crisis_scenarios(),
            "defense_gap_scenarios": self.defense_gap_scenarios(),
            "validation": validation,
        }

    # ── Veritaxis entry ───────────────────────────────────────────────────────

    def veritaxis_entry(self) -> Dict[str, Any]:
        return {
            "module_id": "cnds",
            "name": "Countermeasure & Narrative Defense System",
            "stack_position": 19,
            "report_type": "CNDR",
            "algorithms": ["NTS", "CNES", "TSS", "BCP", "RS"],
            "integration": ["cibfs", "smcms", "cmes", "msis", "ngids", "bsews"],
            "scenarios_tracked": list(self.registry.scenarios.keys()),
            "active_defense": True,
            "status": "active",
        }