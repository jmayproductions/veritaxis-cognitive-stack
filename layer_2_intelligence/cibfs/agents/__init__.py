"""CIBFS agents — 6 agents covering all cognitive influence dimensions."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any
from ..models import CIBFSRegistry, CPSLevel, IASLevel, EAILevel, BRLSLevel, CDRLevel, BISLevel
from ..scoring_engine import CIBFSEngine


# ── PenetrationAgent ──────────────────────────────────────────────────────────

@dataclass
class PenetrationAgent:
    KEY = "penetration"
    engine: CIBFSEngine

    def run(self) -> dict[str, Any]:
        reg = self.engine.registry
        deep = [sid for sid, r in reg.cps_records.items() if r.cps_level == CPSLevel.DEEP_INTEGRATION]
        strong_or_deep = [
            sid for sid, r in reg.cps_records.items()
            if r.cps_level in (CPSLevel.STRONG, CPSLevel.DEEP_INTEGRATION)
        ]
        rank = self.engine.rank_by_cps()
        return {
            "agent": self.KEY,
            "deep_penetration_count": len(deep),
            "strong_or_deep_count": len(strong_or_deep),
            "top_subject": rank[0][0] if rank else None,
            "top_cps": rank[0][1] if rank else None,
            "deep_penetration_subjects": deep,
        }


# ── IdentityAgent ─────────────────────────────────────────────────────────────

@dataclass
class IdentityAgent:
    KEY = "identity"
    engine: CIBFSEngine

    def run(self) -> dict[str, Any]:
        reg = self.engine.registry
        total = [sid for sid, r in reg.ias_records.items() if r.ias_level == IASLevel.TOTAL_ALIGNMENT]
        high_or_total = [
            sid for sid, r in reg.ias_records.items()
            if r.ias_level in (IASLevel.HIGH_ALIGNMENT, IASLevel.TOTAL_ALIGNMENT)
        ]
        rank = self.engine.rank_by_ias()
        return {
            "agent": self.KEY,
            "total_alignment_count": len(total),
            "high_or_total_count": len(high_or_total),
            "top_subject": rank[0][0] if rank else None,
            "top_ias": rank[0][1] if rank else None,
            "total_alignment_subjects": total,
        }


# ── EmotionAgent ──────────────────────────────────────────────────────────────

@dataclass
class EmotionAgent:
    KEY = "emotion"
    engine: CIBFSEngine

    def run(self) -> dict[str, Any]:
        reg = self.engine.registry
        extreme = [sid for sid, r in reg.eai_records.items() if r.eai_level == EAILevel.EXTREME_ACTIVATION]
        high_or_extreme = [
            sid for sid, r in reg.eai_records.items()
            if r.eai_level in (EAILevel.HIGH_ACTIVATION, EAILevel.EXTREME_ACTIVATION)
        ]
        rank = self.engine.rank_by_eai()
        return {
            "agent": self.KEY,
            "extreme_activation_count": len(extreme),
            "high_or_extreme_count": len(high_or_extreme),
            "top_subject": rank[0][0] if rank else None,
            "top_eai": rank[0][1] if rank else None,
            "extreme_activation_subjects": extreme,
        }


# ── ReinforcementAgent ───────────────────────────────────────────────────────

@dataclass
class ReinforcementAgent:
    KEY = "reinforcement"
    engine: CIBFSEngine

    def run(self) -> dict[str, Any]:
        reg = self.engine.registry
        closed = [sid for sid, r in reg.brls_records.items() if r.brls_level == BRLSLevel.CLOSED_LOOP]
        strong_or_closed = [
            sid for sid, r in reg.brls_records.items()
            if r.brls_level in (BRLSLevel.STRONG_LOOP, BRLSLevel.CLOSED_LOOP)
        ]
        rank = self.engine.rank_by_brls()
        return {
            "agent": self.KEY,
            "closed_loop_count": len(closed),
            "strong_or_closed_count": len(strong_or_closed),
            "top_subject": rank[0][0] if rank else None,
            "top_brls": rank[0][1] if rank else None,
            "closed_loop_subjects": closed,
        }


# ── ResistanceAgent ──────────────────────────────────────────────────────────

@dataclass
class ResistanceAgent:
    KEY = "resistance"
    engine: CIBFSEngine

    def run(self) -> dict[str, Any]:
        reg = self.engine.registry
        total = [sid for sid, r in reg.cdr_records.items() if r.cdr_level == CDRLevel.TOTAL_RESISTANCE]
        high_or_total = [
            sid for sid, r in reg.cdr_records.items()
            if r.cdr_level in (CDRLevel.HIGH_RESISTANCE, CDRLevel.TOTAL_RESISTANCE)
        ]
        rank = self.engine.rank_by_cdr()
        return {
            "agent": self.KEY,
            "total_resistance_count": len(total),
            "high_or_total_count": len(high_or_total),
            "top_subject": rank[0][0] if rank else None,
            "top_cdr": rank[0][1] if rank else None,
            "total_resistance_subjects": total,
        }


# ── BehaviorAgent ────────────────────────────────────────────────────────────

@dataclass
class BehaviorAgent:
    KEY = "behavior"
    engine: CIBFSEngine

    def run(self) -> dict[str, Any]:
        reg = self.engine.registry
        lock = [sid for sid, r in reg.bis_records.items() if r.bis_level == BISLevel.BEHAVIORAL_LOCK]
        strong_or_lock = [
            sid for sid, r in reg.bis_records.items()
            if r.bis_level in (BISLevel.STRONG_INFLUENCE, BISLevel.BEHAVIORAL_LOCK)
        ]
        rank = self.engine.rank_by_bis()
        return {
            "agent": self.KEY,
            "behavioral_lock_count": len(lock),
            "strong_or_lock_count": len(strong_or_lock),
            "top_subject": rank[0][0] if rank else None,
            "top_bis": rank[0][1] if rank else None,
            "behavioral_lock_subjects": lock,
        }


# ── Factory functions ─────────────────────────────────────────────────────────

def build_agents(engine: CIBFSEngine) -> dict[str, object]:
    return {
        PenetrationAgent.KEY: PenetrationAgent(engine),
        IdentityAgent.KEY: IdentityAgent(engine),
        EmotionAgent.KEY: EmotionAgent(engine),
        ReinforcementAgent.KEY: ReinforcementAgent(engine),
        ResistanceAgent.KEY: ResistanceAgent(engine),
        BehaviorAgent.KEY: BehaviorAgent(engine),
    }


def run_all_agents(engine: CIBFSEngine) -> dict[str, dict]:
    agents = build_agents(engine)
    return {key: agent.run() for key, agent in agents.items()}