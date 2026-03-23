"""pcpps/__init__.py — Predictive Convergence & Pre-Event Positioning System.

PCPPSSystem is the module facade. Call load() to seed and run all agents, then
query pre-event scenarios, rankings, and the FSIE report.

Stack position: Forward Layer / Pre-Event (sits before BSEWS at the prediction stage).
"""
from __future__ import annotations

from typing import Dict, List

from .models import (
    PCPPSRegistry,
    PreEventArchetype,
    EPFLevel, SCILevel, BFILevel, SSILevel, PESSLevel, PPDSLevel,
)
from .data_loader import populate_pcpps_registry
from .scoring_engine import PCPPSEngine, ArchetypeEngine
from .agents import (
    SignalAgent, ConvergenceAgent, PositioningAgent,
    ForecastAgent, BeneficiaryForecastAgent, StressAgent,
    AGENTS,
)


class PCPPSSystem:
    """Predictive Convergence & Pre-Event Positioning System.

    6 scoring algorithms | 5 pre-event archetypes | 6 agents | 9 pre-event scenarios
    Forward-looking layer: detects signals BEFORE events, forecasts beneficiaries.
    """

    MODULE_ID = "pcpps"
    VERSION   = "1.0"

    def __init__(self) -> None:
        self.registry: PCPPSRegistry = PCPPSRegistry()
        self._engine  = PCPPSEngine()
        self._archetype_engine = ArchetypeEngine()

        # Agent instances
        self._signal_agent       = SignalAgent()
        self._convergence_agent  = ConvergenceAgent()
        self._positioning_agent  = PositioningAgent()
        self._forecast_agent     = ForecastAgent()
        self._beneficiary_agent  = BeneficiaryForecastAgent()
        self._stress_agent       = StressAgent()

        self._loaded = False

    def load(self) -> "PCPPSSystem":
        """Seed registry and run all 6 agents."""
        populate_pcpps_registry(self.registry)

        # Run agents (validation pass)
        self._signal_agent.run(self.registry)
        self._convergence_agent.run(self.registry)
        self._positioning_agent.run(self.registry)
        self._forecast_agent.run(self.registry)
        self._beneficiary_agent.run(self.registry)
        self._stress_agent.run(self.registry)

        self._loaded = True
        return self

    # ── Accessors ──────────────────────────────────────────────────────────────

    def pess(self, event_id: str):
        return self.registry.pess_records[event_id]

    def sci(self, event_id: str):
        return self.registry.sci_records[event_id]

    def ppds(self, event_id: str):
        return self.registry.ppds_records[event_id]

    def epf(self, event_id: str):
        return self.registry.epf_records[event_id]

    def bfi(self, event_id: str):
        return self.registry.bfi_records[event_id]

    def ssi(self, event_id: str):
        return self.registry.ssi_records[event_id]

    def archetype(self, event_id: str) -> PreEventArchetype:
        return self._archetype_engine.classify(
            self.registry.pess_records[event_id],
            self.registry.sci_records[event_id],
            self.registry.ppds_records[event_id],
        )

    # ── Rankings ───────────────────────────────────────────────────────────────

    def rank_by_epf(self) -> List[str]:
        """Event IDs sorted by EPF score descending (highest probability first)."""
        return self._engine.rank_by_epf(self.registry)

    def rank_by_sci(self) -> List[str]:
        return self._engine.rank_by_sci(self.registry)

    def rank_by_bfi(self) -> List[str]:
        return self._engine.rank_by_bfi(self.registry)

    def rank_by_ssi(self) -> List[str]:
        return self._engine.rank_by_ssi(self.registry)

    # ── Classification helpers ─────────────────────────────────────────────────

    def high_probability_events(self) -> List[str]:
        """Events where EPF level == HIGH (> 80)."""
        return self.registry.get_high_probability_events()

    def pre_event_alignment_events(self) -> List[str]:
        """Events where SCI level == PRE_EVENT_ALIGNMENT (> 80)."""
        return self.registry.get_pre_event_alignment_events()

    def critical_stress_events(self) -> List[str]:
        """Events where SSI level == CRITICAL (> 80)."""
        return self.registry.get_critical_stress_events()

    def group_by_archetype(self) -> Dict[PreEventArchetype, List[str]]:
        """Group all event IDs by their classified archetype."""
        groups: Dict[PreEventArchetype, List[str]] = {a: [] for a in PreEventArchetype}
        for eid in self.registry.events:
            groups[self.archetype(eid)].append(eid)
        return groups

    # ── Scenario engine ────────────────────────────────────────────────────────

    def scenario(self, event_id: str) -> Dict:
        """Full pre-event scenario dict for a given event_id."""
        evt   = self.registry.events[event_id]
        pess  = self.registry.pess_records[event_id]
        sci   = self.registry.sci_records[event_id]
        ppds  = self.registry.ppds_records[event_id]
        epf   = self.registry.epf_records[event_id]
        bfi   = self.registry.bfi_records[event_id]
        ssi   = self.registry.ssi_records[event_id]
        arch  = self.archetype(event_id)
        dur   = evt.observation_end_year - evt.observation_start_year

        return {
            "event_id":                event_id,
            "name":                    evt.name,
            "source_event":            evt.source_event_id,
            "region":                  evt.region,
            "observation_start_year":  evt.observation_start_year,
            "observation_end_year":    evt.observation_end_year,
            "observation_window":      f"{evt.observation_start_year}–{evt.observation_end_year}",
            "duration_years":          dur,
            "predicted_entity":        evt.predicted_entity,
            "archetype":               arch.value,
            "dominant_signals":        [s.value for s in evt.dominant_signal_types],
            # Scores
            "pess_score":  pess.pess_score,
            "pess_level":  pess.pess_level.value,
            "sci_score":   sci.sci_score,
            "sci_level":   sci.sci_level.value,
            "ppds_score":  ppds.ppds_score,
            "ppds_level":  ppds.ppds_level.value,
            "epf_score":   epf.epf_score,
            "epf_level":   epf.epf_level.value,
            "bfi_score":   bfi.bfi_score,
            "bfi_level":   bfi.bfi_level.value,
            "ssi_score":   ssi.ssi_score,
            "ssi_level":   ssi.ssi_level.value,
            "notes":       evt.notes,
        }

    def all_scenarios(self) -> List[Dict]:
        return [self.scenario(eid) for eid in self.registry.events]

    # ── FSIE — Full Spectrum Intelligence Engine ───────────────────────────────

    def fsie(self) -> Dict:
        """Full Spectrum Intelligence Engine report (PCPPS-010).

        Terminal output of the complete PCPPS analytical pipeline.
        """
        archetype_dist = {
            arch.value: eids
            for arch, eids in self.group_by_archetype().items()
        }
        top3_epf = self.rank_by_epf()[:3]
        top3_bfi = self.rank_by_bfi()[:3]

        return {
            "module":                   "PCPPS v1.0",
            "module_id":                self.MODULE_ID,
            "version":                  self.VERSION,
            "stack_position":           "Forward Layer / Pre-Event",
            "full_stack": [
                "PCPPS  → Pre-Event Prediction & Signal Convergence",
                "BSEWS  → Black Swan Early Warning",
                "NGIDS  → Event Origin & Network Analysis",
                "MSIS   → Media & Narrative Intelligence",
                "DCDS   → Death & Capital Displacement Scoring",
                "MPCOES → Multi-Power Consolidation & Event Sequencing",
            ],
            "events_analyzed":          len(self.registry.events),
            "high_probability_events":  self.high_probability_events(),
            "pre_event_alignment":      self.pre_event_alignment_events(),
            "critical_stress_events":   self.critical_stress_events(),
            "archetype_distribution":   archetype_dist,
            "top3_by_epf":              top3_epf,
            "top3_by_bfi":              top3_bfi,
            "agents": {
                key: cls().describe()
                for key, cls in AGENTS.items()
            },
            "governance": [
                "probabilistic_only",
                "no_causation_claims",
                "pattern_detection_only",
                "academic_sourced_data",
                "pre_event_window_bounded",
            ],
            "algorithms": [
                "PESS — Pre-Event Signal Score",
                "SCI  — Signal Convergence Index",
                "PPDS — Pre-Positioning Detection Score",
                "EPF  — Event Probability Forecast",
                "BFI  — Beneficiary Forecast Index",
                "SSI  — System Stress Index",
            ],
        }

    # ── Veritaxis registry entry ───────────────────────────────────────────────

    def veritaxis_entry(self) -> Dict:
        """Module record for Veritaxis registry integration."""
        return {
            "module_id":           self.MODULE_ID,
            "name":                "Predictive Convergence & Pre-Event Positioning System",
            "version":             self.VERSION,
            "stack_position":      0,
            "layer":               "layer_2_intelligence",
            "status":              "production",
            "events_covered":      len(self.registry.events),
            "agents":              list(AGENTS.keys()),
            "algorithms": [
                "PESS", "SCI", "PPDS", "EPF", "BFI", "SSI",
            ],
            "archetypes": [
                a.value for a in PreEventArchetype
            ],
            "integration_targets": [
                "dcds",
                "bsews",
                "msis",
                "ngids",
                "mpss",
                "mpcoes",
            ],
            "output_format":       "FSIE",
        }
