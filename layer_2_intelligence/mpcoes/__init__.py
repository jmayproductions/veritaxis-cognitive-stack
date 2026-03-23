"""mpcoes/__init__.py — Meta Power Consolidation & Opportunity Exploitation System public facade.

The terminal layer of the Veritaxis geopolitical-financial-media-power stack.

Full stack flow:
  MPSS (media baseline) → NGIDS (origin) → MSIS (analysis) →
  BSEWS (black swan) → DCDS (who benefits) → MPCOES (who keeps power)

Usage:
    from layer_2_intelligence.mpcoes import MPCOESSystem
    m = MPCOESSystem()
    m.load()
    print(m.mps("911_attacks").mps_score)               # 81.21
    print(m.rank_by_mps()[0])                            # ("napoleonic_wars", 83.29)
    print(m.systemic_transforms())                       # ["napoleonic_wars", "911_attacks"]
    print(m.power_shift_timeline("911_attacks"))         # full timeline dict
    print(m.archetype("lincoln_assassination"))          # REGULATORY_CAPTURE_LOOP
"""
from __future__ import annotations

from typing import Dict, List, Tuple, Any

from .data_loader import populate_mpcoes_registry
from .models import (
    MPCOESRegistry,
    PCIRecord, OWDRecord, ICSRecord, NLISRecord, MPSRecord,
    PowerShiftRecord, PowerEventRecord,
    MPSLevel, MetaPowerArchetype,
)
from .scoring_engine import MPCOESEngine
from .agents import (
    ConsolidationAgent, InstitutionAgent, NarrativeLockAgent,
    WindowAgent, MetaScoreAgent,
)
from .agents.meta_score_agent import MPSReport


class MPCOESSystem:
    """Public API for the Meta Power Consolidation & Opportunity Exploitation System.

    Pipeline:
        consolidation (PCI) → institution (ICS) → narrative_lock (NLIS)
        → window (OWD) → meta_score (MPS)
    """

    def __init__(self) -> None:
        self.registry: MPCOESRegistry | None = None
        self.engine: MPCOESEngine | None = None
        self.agents: Dict[str, Any] = {}
        self._loaded = False

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    def load(self, verbose: bool = True) -> "MPCOESSystem":
        """Seed registry, initialise engines, run agent pipeline."""
        self.registry = populate_mpcoes_registry()
        self.engine = MPCOESEngine(self.registry)

        agent_order = [
            ConsolidationAgent(self.registry),
            InstitutionAgent(self.registry),
            NarrativeLockAgent(self.registry),
            WindowAgent(self.registry),
            MetaScoreAgent(self.registry),
        ]
        for agent in agent_order:
            agent.run()
            self.agents[agent.KEY] = agent

        self._loaded = True
        if verbose:
            n = len(self.registry.events)
            print(f"[MPCOES] Loaded — {n} events, {len(self.agents)} agents")
        return self

    def _check(self) -> None:
        if not self._loaded:
            raise RuntimeError("Call .load() before using MPCOESSystem.")

    # ── Core Accessors ────────────────────────────────────────────────────────

    def mps(self, event_id: str) -> MPSReport:
        self._check()
        return self.agents["meta_score"].get_report(event_id)

    def pci(self, event_id: str) -> PCIRecord:
        self._check()
        return self.registry.pci_records[event_id]

    def ics(self, event_id: str) -> ICSRecord:
        self._check()
        return self.registry.ics_records[event_id]

    def nlis(self, event_id: str) -> NLISRecord:
        self._check()
        return self.registry.nlis_records[event_id]

    def owd(self, event_id: str) -> OWDRecord:
        self._check()
        return self.registry.owd_records[event_id]

    def archetype(self, event_id: str) -> MetaPowerArchetype:
        self._check()
        return self.engine.archetype.classify(event_id)

    def power_shift(self, event_id: str) -> PowerShiftRecord:
        self._check()
        return self.registry.power_shift_records[event_id]

    # ── Rankings ──────────────────────────────────────────────────────────────

    def rank_by_mps(self) -> List[Tuple[str, float]]:
        self._check()
        return self.engine.rank_by_mps()

    def rank_by_pci(self) -> List[Tuple[str, float]]:
        self._check()
        return self.engine.rank_by_pci()

    def rank_by_ics(self) -> List[Tuple[str, float]]:
        self._check()
        return self.engine.rank_by_ics()

    def rank_by_nlis(self) -> List[Tuple[str, float]]:
        self._check()
        return self.engine.rank_by_nlis()

    # ── Classification Helpers ────────────────────────────────────────────────

    def systemic_transforms(self) -> List[str]:
        self._check()
        return self.engine.systemic_transform_events()

    def strong_consolidations(self) -> List[str]:
        self._check()
        return self.engine.strong_consolidation_events()

    def group_by_archetype(self) -> Dict[MetaPowerArchetype, List[str]]:
        self._check()
        return self.engine.group_by_archetype()

    def long_windows(self) -> List[str]:
        self._check()
        return self.agents["window"].long_windows()

    def permanent_narratives(self) -> List[str]:
        self._check()
        return self.agents["narrative_lock"].permanent_narratives()

    # ── Power Shift Timeline (MPCOES-009) ─────────────────────────────────────

    def power_shift_timeline(self, event_id: str) -> Dict:
        """Full power shift timeline from shock year → analysis year."""
        self._check()
        return self.agents["meta_score"].power_shift_timeline(event_id)

    def all_timelines(self) -> List[Dict]:
        self._check()
        return [self.power_shift_timeline(eid) for eid in self.registry.events]

    # ── Total System Intelligence Report (TSIR) — MPCOES-010 ─────────────────

    def tsir(self) -> Dict:
        """Total System Intelligence Report — final output of the full stack."""
        self._check()
        top_event = self.rank_by_mps()[0]
        return {
            "module": "MPCOES v1.0",
            "stack_layer": "6/6 — Terminal (Who Keeps Power)",
            "full_stack": [
                "MPSS → Media Baseline",
                "NGIDS → Event Origin",
                "MSIS → Narrative Analysis",
                "BSEWS → Black Swan Detection",
                "DCDS → Who Benefits",
                "MPCOES → Who Keeps Power",
            ],
            "events_analyzed": len(self.registry.events),
            "systemic_transforms": self.systemic_transforms(),
            "strong_consolidations": self.strong_consolidations(),
            "top_mps": {"event_id": top_event[0], "mps_score": top_event[1]},
            "archetype_distribution": {
                k.value: v for k, v in self.group_by_archetype().items() if v
            },
            "permanent_narratives": self.permanent_narratives(),
            "long_windows": self.long_windows(),
            "timelines": self.all_timelines(),
            "governance": [
                "probabilistic_only",
                "no_causation_claims",
                "pattern_detection",
                "academic_sourced",
            ],
        }

    # ── Veritaxis Registry Entry ───────────────────────────────────────────────

    def veritaxis_entry(self) -> Dict:
        self._check()
        return {
            "module_id": "mpcoes",
            "name": "Meta Power Consolidation & Opportunity Exploitation System",
            "version": "1.0",
            "status": "production",
            "layer": "layer_2_intelligence",
            "stack_position": 6,
            "agents": list(self.agents.keys()),
            "algorithms": [
                "Power Consolidation Index (PCI)",
                "Opportunity Window Duration (OWD)",
                "Institutional Capture Score (ICS)",
                "Narrative Lock-In Score (NLIS)",
                "Meta Power Score (MPS)",
                "Archetype Classification Engine",
                "Power Shift Timeline Engine",
            ],
            "archetypes": [a.value for a in MetaPowerArchetype],
            "mps_levels": [
                "Temporary Impact",
                "Moderate Shift",
                "Strong Consolidation",
                "Systemic Transformation",
            ],
            "integration_targets": ["dcds", "bsews", "msis", "ngids", "mpss"],
            "tsir_output": True,
            "governance": [
                "probabilistic_only",
                "no_causation_claims",
                "pattern_detection",
                "academic_sourced",
            ],
        }
