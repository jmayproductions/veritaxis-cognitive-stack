"""mpcoes/agents/narrative_lock_agent.py — NarrativeLockAgent: computes Narrative Lock-In Score."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from ..models import MPCOESRegistry, NLISLevel
from ..scoring_engine import NLISEngine


@dataclass
class NLISReport:
    event_id: str
    nlis_score: float
    nlis_level: NLISLevel
    component_breakdown: Dict[str, float]
    permanently_locked: bool
    interpretation: str


class NarrativeLockAgent:
    KEY = "narrative_lock"
    DESCRIPTION = (
        "Computes Narrative Lock-In Score (NLIS) measuring how post-event narratives "
        "became permanently embedded in policy, culture, and media. "
        "Formula: (MediaRepetition + PolicyEmbedding + CulturalAdoption + OppositionSuppression) / 4. "
        "Bridges MSIS + DCDS into long-term perception control analysis."
    )

    _INTERPRETATIONS = {
        NLISLevel.MINIMAL: "Narrative impact was minimal — alternative framings remained dominant.",
        NLISLevel.EMBEDDED: "Narrative embedded in some policy and media channels but challengeable.",
        NLISLevel.ENTRENCHED: "Narrative entrenched — deeply embedded in policy, education, and media systems.",
        NLISLevel.PERMANENT: "Narrative permanently locked — alternative framings suppressed across all major channels.",
    }

    def __init__(self, registry: MPCOESRegistry) -> None:
        self._engine = NLISEngine(registry)
        self._reg = registry
        self._reports: Dict[str, NLISReport] = {}

    def describe(self) -> dict:
        return {
            "agent": self.KEY,
            "function": self.DESCRIPTION,
            "formula": "NLIS = (MR + PE + CA + OS) / 4",
            "output": "NLISReport per event — Narrative Lock-In Score data unit",
        }

    def run(self) -> Dict[str, NLISReport]:
        for event_id in self._reg.nlis_records:
            r = self._engine.compute_nlis(event_id)
            self._reports[event_id] = NLISReport(
                event_id=event_id,
                nlis_score=r.nlis_score,
                nlis_level=r.nlis_level,
                component_breakdown={
                    "media_repetition": r.media_repetition,
                    "policy_embedding": r.policy_embedding,
                    "cultural_adoption": r.cultural_adoption,
                    "opposition_suppression": r.opposition_suppression,
                },
                permanently_locked=r.nlis_level == NLISLevel.PERMANENT,
                interpretation=self._INTERPRETATIONS[r.nlis_level],
            )
        return self._reports

    def get_report(self, event_id: str) -> NLISReport:
        return self._reports[event_id]

    def rank(self) -> List[Tuple[str, float]]:
        return self._engine.rank_by_nlis()

    def permanent_narratives(self) -> List[str]:
        return self._engine.permanent_narratives()
