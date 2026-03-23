"""
Congressional Scorer — lifted from epstein_extract/tools/congressional_scorer.py

Scores text by crime-severity keyword density.
No database required — operates on plain text.

REVEAL_SCORE = keyword_hits × severity_weight × novelty_factor
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Tuple


# Severity tiers (lifted from congressional_scorer.py)
_SEVERE: List[str] = [
    "rape", "raped", "raping",
    "csam", "child sexual abuse",
    "child trafficking", "sex trafficking",
    "minor", "minors", "underage",
    "molest", "molested", "molestation",
]

_HIGH: List[str] = [
    "assault", "assaulted",
    "coerce", "coerced", "coercion",
    "blackmail", "extortion",
    "recruit", "grooming",
    "victim", "victims",
    "sexual abuse", "sex abuse",
    "flight log", "lolita express",
    "island", "little saint james",
]

_MEDIUM: List[str] = [
    "massage", "masseuse",
    "young girl", "teenage",
    "settlement", "nda", "confidential agreement",
    "cover up", "cover-up", "conceal", "suppress",
    "destroy evidence", "shred",
    "jeffrey", "epstein", "ghislaine", "maxwell",
]

_VIP: List[str] = [
    "president", "prince", "senator", "governor", "congressman",
    "billionaire", "ceo", "celebrity", "royalty",
    "clinton", "trump", "gates", "prince andrew",
    "prominent", "powerful", "influential",
]

_WEIGHTS = {"severe": 10, "high": 5, "medium": 2, "vip": 3}


@dataclass
class ScoreResult:
    reveal_score: float
    severity_breakdown: Dict[str, int]   # tier → hit count
    matched_keywords: List[str]
    vip_mentions: List[str]
    risk_band: str                        # "CRITICAL" / "HIGH" / "MEDIUM" / "LOW"

    @property
    def znie_entropy_boost(self) -> float:
        return min(1.0, self.reveal_score / 50.0)


class CongressionalScorer:
    """
    Score text for crime-severity keyword density using Epstein corpus keyword banks.

    Usage:
        scorer = CongressionalScorer()
        result = scorer.score("The flight log shows underage victims were transported...")
        print(result.reveal_score)   # e.g. 35.0
        print(result.risk_band)      # "CRITICAL"
    """

    def __init__(self) -> None:
        self._tiers: List[Tuple[str, List[re.Pattern], float]] = [
            ("severe", [re.compile(p, re.IGNORECASE) for p in _SEVERE], _WEIGHTS["severe"]),
            ("high",   [re.compile(p, re.IGNORECASE) for p in _HIGH],   _WEIGHTS["high"]),
            ("medium", [re.compile(p, re.IGNORECASE) for p in _MEDIUM], _WEIGHTS["medium"]),
            ("vip",    [re.compile(p, re.IGNORECASE) for p in _VIP],    _WEIGHTS["vip"]),
        ]
        self._tier_kws = {
            "severe": _SEVERE, "high": _HIGH, "medium": _MEDIUM, "vip": _VIP,
        }

    def score(self, text: str) -> ScoreResult:
        """Score a text string. Returns ScoreResult."""
        reveal_score = 0.0
        breakdown: Dict[str, int] = {}
        matched_keywords: List[str] = []
        vip_mentions: List[str] = []

        for tier_name, patterns, weight in self._tiers:
            hits = []
            for p, kw in zip(patterns, self._tier_kws[tier_name]):
                if p.search(text):
                    hits.append(kw)
                    if tier_name == "vip":
                        vip_mentions.append(kw)
                    else:
                        matched_keywords.append(kw)
            breakdown[tier_name] = len(hits)
            reveal_score += len(hits) * weight

        if reveal_score >= 40:
            band = "CRITICAL"
        elif reveal_score >= 20:
            band = "HIGH"
        elif reveal_score >= 8:
            band = "MEDIUM"
        else:
            band = "LOW"

        return ScoreResult(
            reveal_score=reveal_score,
            severity_breakdown=breakdown,
            matched_keywords=matched_keywords,
            vip_mentions=vip_mentions,
            risk_band=band,
        )
