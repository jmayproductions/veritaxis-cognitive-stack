"""
CSIADS agent swarm — 7 agents producing the Crowd Intelligence Report (CIR).
"""
from __future__ import annotations

import statistics
from typing import Dict, List

from ..models import ASLevel, BCDSLevel, CSIADSRegistry, HypothesisRecord, TCSLevel, TPSLevel


class IngestAgent:
    """Collects and summarises comment stream metadata."""

    name = "IngestAgent"
    role = "ingestion"

    def __init__(self, registry: CSIADSRegistry) -> None:
        self._reg = registry

    def run(self) -> Dict:
        total_comments = sum(
            eco.total_comments for eco in self._reg.ecosystems.values()
        )
        platforms  = list({eco.platform.value for eco in self._reg.ecosystems.values()})
        archetypes = list({eco.archetype.value for eco in self._reg.ecosystems.values()})
        return {
            "agent":            self.name,
            "total_ecosystems": len(self._reg),
            "total_comments":   total_comments,
            "platforms":        sorted(platforms),
            "archetypes":       sorted(archetypes),
        }


class AuthenticityAgent:
    """Computes AS across all ecosystems; identifies genuine vs bot-dominated."""

    name = "AuthenticityAgent"
    role = "authentication"

    def __init__(self, registry: CSIADSRegistry) -> None:
        self._reg = registry

    def run(self) -> Dict:
        ranked = sorted(
            self._reg.as_records.items(),
            key=lambda kv: kv[1].as_score,
            reverse=True,
        )
        authentic  = [k for k, r in ranked if r.as_score > 50.0]
        bot_fake   = [k for k, r in ranked if r.as_level == ASLevel.BOT_FAKE]
        avg_as     = statistics.mean(r.as_score for r in self._reg.as_records.values())
        return {
            "agent":              self.name,
            "ranked_by_as":      [k for k, _ in ranked],
            "authentic_ecosystems": authentic,
            "bot_fake_ecosystems":  bot_fake,
            "avg_as":             round(avg_as, 4),
        }


class TrollAgent:
    """Detects intentional provocation; separates authentic disagreement from manipulation."""

    name = "TrollAgent"
    role = "troll_detection"

    def __init__(self, registry: CSIADSRegistry) -> None:
        self._reg = registry

    def run(self) -> Dict:
        ranked = sorted(
            self._reg.tps_records.items(),
            key=lambda kv: kv[1].tps,
            reverse=True,
        )
        high_troll = [k for k, r in ranked
                      if r.tps_level in (TPSLevel.HIGH, TPSLevel.EXTREME_TROLL)]
        avg_tps    = statistics.mean(r.tps for r in self._reg.tps_records.values())
        return {
            "agent":          self.name,
            "ranked_by_tps":  [k for k, _ in ranked],
            "high_troll_ecosystems": high_troll,
            "avg_tps":        round(avg_tps, 4),
        }


class BotAgent:
    """Detects coordinated or automated inauthentic behavior."""

    name = "BotAgent"
    role = "bot_detection"

    def __init__(self, registry: CSIADSRegistry) -> None:
        self._reg = registry

    def run(self) -> Dict:
        ranked = sorted(
            self._reg.bcds_records.items(),
            key=lambda kv: kv[1].bcds,
            reverse=True,
        )
        high_coord  = [k for k, r in ranked
                       if r.bcds_level in (BCDSLevel.HIGH_COORDINATION, BCDSLevel.CONFIRMED_BOT)]
        confirmed   = [k for k, r in ranked if r.bcds_level == BCDSLevel.CONFIRMED_BOT]
        avg_bcds    = statistics.mean(r.bcds for r in self._reg.bcds_records.values())
        return {
            "agent":                self.name,
            "ranked_by_bcds":       [k for k, _ in ranked],
            "high_coord_ecosystems": high_coord,
            "confirmed_bot":        confirmed,
            "avg_bcds":             round(avg_bcds, 4),
        }


class SentimentAgent:
    """Computes Crowd Sentiment Vector from AS-filtered comment data."""

    name = "SentimentAgent"
    role = "sentiment_analysis"

    def __init__(self, registry: CSIADSRegistry) -> None:
        self._reg = registry

    def run(self) -> Dict:
        records = list(self._reg.csv_records.values())
        if not records:
            return {"agent": self.name, "avg_vector": []}

        avg_vector = [
            round(statistics.mean(r.positive_negative for r in records), 2),
            round(statistics.mean(r.trust_distrust     for r in records), 2),
            round(statistics.mean(r.fear_confidence    for r in records), 2),
            round(statistics.mean(r.agreement_dissent  for r in records), 2),
        ]
        most_positive   = max(self._reg.csv_records, key=lambda k: self._reg.csv_records[k].positive_negative)
        most_distrustful = min(self._reg.csv_records, key=lambda k: self._reg.csv_records[k].trust_distrust)
        return {
            "agent":           self.name,
            "avg_vector":      avg_vector,
            "dimensions":      ["positive_negative", "trust_distrust", "fear_confidence", "agreement_dissent"],
            "most_positive":   most_positive,
            "most_distrustful": most_distrustful,
        }


class ThemeAgent:
    """Computes TCS; surfaces organic crowd narratives."""

    name = "ThemeAgent"
    role = "theme_analysis"

    def __init__(self, registry: CSIADSRegistry) -> None:
        self._reg = registry

    def run(self) -> Dict:
        ranked = sorted(
            self._reg.tcs_records.items(),
            key=lambda kv: kv[1].tcs,
            reverse=True,
        )
        convergent = [k for k, r in ranked
                      if r.tcs_level in (
                          TCSLevel.MODERATE_CONVERGENCE,
                          TCSLevel.STRONG_CONVERGENCE,
                          TCSLevel.DOMINANT_NARRATIVE,
                      )]
        avg_tcs = statistics.mean(r.tcs for r in self._reg.tcs_records.values())
        return {
            "agent":               self.name,
            "ranked_by_tcs":       [k for k, _ in ranked],
            "convergent_ecosystems": convergent,
            "avg_tcs":             round(avg_tcs, 4),
        }


class HypothesisAgent:
    """Generates CHG hypotheses from high-authenticity ecosystems.

    Only ecosystems with AS > 50 (LIKELY_REAL+) are considered as signal sources.
    Hypotheses are probabilistic signals — NEVER facts.
    """

    name = "HypothesisAgent"
    role = "hypothesis_generation"

    def __init__(self, registry: CSIADSRegistry) -> None:
        self._reg = registry

    def run(self) -> Dict:
        hypotheses: List[HypothesisRecord] = []
        for eid, as_r in self._reg.as_records.items():
            if as_r.as_score <= 50.0:
                continue
            tcs_r = self._reg.tcs_records.get(eid)
            eco   = self._reg.ecosystems.get(eid)
            if not tcs_r or not eco:
                continue
            support  = round(tcs_r.tcs, 2)
            conf     = round(min(1.0, as_r.as_score / 100.0), 3)
            h = HypothesisRecord(
                source_eco_id=eid,
                hypothesis=(
                    f"Authentic crowd signal detected in '{eco.name}': "
                    f"{eco.archetype.value.replace('_', ' ')} pattern with "
                    f"theme convergence score {support}."
                ),
                support_score=support,
                confidence=conf,
                evidence_links=[eid],
                is_validated=False,
            )
            hypotheses.append(h)

        hypotheses.sort(key=lambda h: h.support_score, reverse=True)
        return {
            "agent":            self.name,
            "hypothesis_count": len(hypotheses),
            "hypotheses":       [
                {
                    "source_eco_id": h.source_eco_id,
                    "hypothesis":    h.hypothesis,
                    "support_score": h.support_score,
                    "confidence":    h.confidence,
                    "is_validated":  h.is_validated,
                }
                for h in hypotheses
            ],
        }
