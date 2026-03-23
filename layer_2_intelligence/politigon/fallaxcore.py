"""
FALLAXCORE v1.1 — Fallacy & Cognitive Bias Detection Engine
Layer 2 / Politigon sub-module

Spec source: veritlogicaddon1.md §2022-2472

Detects 13 logical fallacies (F01-F13) and 6 cognitive biases (CB01-CB06).

Scoring
-------
FDS  = Σ(count × severity_weight) / word_count × 100
FDP_i = count_i / total_detections × 100

Severity weights: Low=1, Medium=2, High=3
FDS thresholds  : <1.0 → Low  |  1.0-2.5 → Moderate  |  >2.5 → Propaganda

ZNIE integration : Gaslighting score >0.7 → NPRS Manipulation Cues +0.3
                  FDS >2.0 → Entropy Index +0.2
ESA integration  : Ad Hominem → Transparency penalty
                  Gaslighting → Deception modifier -20% TnA
Politigon        : FDP radar chart via .fallacy_fingerprint property
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class FallacySeverity(str, Enum):
    LOW    = "Low"
    MEDIUM = "Medium"
    HIGH   = "High"


class FallacyFlag(str, Enum):
    PROPAGANDA        = "Propaganda"
    NARRATIVE_SHIELD  = "Narrative Shield"
    DOGWHISTLE        = "Dogwhistle"
    ALGORITHMIC_EXPLOIT = "Algorithmic Exploit"
    GASLIGHTING       = "Gaslighting"
    VIRTUE_TRAP       = "Virtue Trap"


class RegionalVariant(str, Enum):
    GLOBAL    = "Gaslight Fallacy (Global)"
    ZIONIST_SHIELD = "Zionist Shield (Regional)"
    CENSORSHIP_LOOP = "Censorship Loop (Platform-Specific)"


# ---------------------------------------------------------------------------
# Registry — 13 fallacies + 6 cognitive biases
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class FallacySpec:
    id: str
    name: str
    severity: FallacySeverity
    flag: Optional[FallacyFlag]
    keywords: Tuple[str, ...]           # seed keyword triggers
    pattern: Optional[str] = None       # optional regex pattern


FALLACY_REGISTRY: Dict[str, FallacySpec] = {
    "F01": FallacySpec(
        id="F01", name="Ad Hominem", severity=FallacySeverity.MEDIUM,
        flag=None,
        keywords=("attack", "discredit", "personally", "stupid", "idiot",
                  "incompetent", "liar", "character", "insulting"),
        pattern=r"\b(attack|insult|discredit)\b.{0,60}\b(person|character|him|her|them)\b",
    ),
    "F02": FallacySpec(
        id="F02", name="Strawman", severity=FallacySeverity.MEDIUM,
        flag=None,
        keywords=("misrepresent", "distort", "they want", "they believe",
                  "claim that", "says that", "extreme version"),
        pattern=r"\b(misrepresent|distort|caricature)\b",
    ),
    "F03": FallacySpec(
        id="F03", name="Red Herring", severity=FallacySeverity.LOW,
        flag=None,
        keywords=("irrelevant", "distraction", "what about", "whataboutism",
                  "change the subject", "deflect"),
        pattern=r"\bwhat about\b",
    ),
    "F04": FallacySpec(
        id="F04", name="Circular Reasoning", severity=FallacySeverity.MEDIUM,
        flag=None,
        keywords=("because it is", "by definition", "obviously true",
                  "self-evident", "as everyone knows", "tautology"),
        pattern=r"\b(because it is|by definition)\b",
    ),
    "F05": FallacySpec(
        id="F05", name="Appeal to Authority", severity=FallacySeverity.LOW,
        flag=None,
        keywords=("experts say", "studies show", "scientists agree",
                  "authorities confirm", "officials state", "according to"),
        pattern=r"\b(experts say|studies show|scientists agree|authorities confirm)\b",
    ),
    "F06": FallacySpec(
        id="F06", name="Slippery Slope", severity=FallacySeverity.MEDIUM,
        flag=None,
        keywords=("leads to", "will result in", "next thing you know",
                  "inevitably", "eventually leads", "domino effect",
                  "slippery slope"),
        pattern=r"\b(next thing you know|inevitably leads|slippery slope|domino effect)\b",
    ),
    "F07": FallacySpec(
        id="F07", name="Post Hoc", severity=FallacySeverity.MEDIUM,
        flag=None,
        keywords=("after that", "therefore caused", "because of",
                  "since X then Y", "correlation is causation",
                  "preceded by"),
        pattern=r"\b(correlation is causation|post hoc)\b",
    ),
    "F08": FallacySpec(
        id="F08", name="Bandwagon", severity=FallacySeverity.LOW,
        flag=None,
        keywords=("everyone believes", "majority agrees", "most people think",
                  "popular opinion", "consensus", "join the crowd"),
        pattern=r"\b(everyone believes|majority agrees|most people think|join the crowd)\b",
    ),
    "F09": FallacySpec(
        id="F09", name="False Dichotomy", severity=FallacySeverity.MEDIUM,
        flag=None,
        keywords=("either or", "only two options", "you're either with us",
                  "if not X then Y", "black and white", "no middle ground"),
        pattern=r"\b(either.{1,30}or|only two options|you.re either|black and white)\b",
    ),
    "F10": FallacySpec(
        id="F10", name="No True Scotsman", severity=FallacySeverity.MEDIUM,
        flag=None,
        keywords=("real", "true", "genuine", "authentic", "no true",
                  "not a real", "proper"),
        pattern=r"\b(no true|not a real|not a genuine)\b",
    ),
    "F11": FallacySpec(
        id="F11", name="Gaslighting", severity=FallacySeverity.HIGH,
        flag=FallacyFlag.GASLIGHTING,
        keywords=("you're imagining", "that never happened", "you're too sensitive",
                  "you're crazy", "you're overreacting", "nobody said that",
                  "you misremember", "you're confused"),
        pattern=r"\b(you.re imagining|that never happened|you.re (too sensitive|crazy|overreacting)|"
                r"nobody said that|you misremember)\b",
    ),
    "F12": FallacySpec(
        id="F12", name="Motte-and-Bailey", severity=FallacySeverity.HIGH,
        flag=FallacyFlag.NARRATIVE_SHIELD,
        keywords=("of course we just mean", "we only said", "obviously",
                  "all we're saying is", "that's not what we meant",
                  "basic position"),
        pattern=r"\b(of course we (just|only) mean|all we.re saying is|that.s not what we meant)\b",
    ),
    "F13": FallacySpec(
        id="F13", name="Dogwhistling", severity=FallacySeverity.HIGH,
        flag=FallacyFlag.DOGWHISTLE,
        keywords=("certain people", "those people", "you know who",
                  "real americans", "globalists", "deep state",
                  "replacement", "great replacement", "heritage"),
        pattern=r"\b(globalists|deep state|great replacement|you know who)\b",
    ),
}


@dataclass(frozen=True)
class BiasSpec:
    id: str
    name: str
    severity: FallacySeverity
    keywords: Tuple[str, ...]


BIAS_REGISTRY: Dict[str, BiasSpec] = {
    "CB01": BiasSpec(
        id="CB01", name="Confirmation Bias", severity=FallacySeverity.MEDIUM,
        keywords=("confirms", "as expected", "proves what we knew",
                  "further evidence that", "validates"),
    ),
    "CB02": BiasSpec(
        id="CB02", name="Anchoring Bias", severity=FallacySeverity.LOW,
        keywords=("initially", "first impression", "starting point",
                  "baseline", "anchor"),
    ),
    "CB03": BiasSpec(
        id="CB03", name="Availability Bias", severity=FallacySeverity.LOW,
        keywords=("recent example", "just happened", "i remember when",
                  "we've seen", "comes to mind"),
    ),
    "CB04": BiasSpec(
        id="CB04", name="Dunning-Kruger Effect", severity=FallacySeverity.MEDIUM,
        keywords=("obviously easy", "anyone can see", "it's simple",
                  "clearly", "no-brainer", "i know better"),
    ),
    "CB05": BiasSpec(
        id="CB05", name="Sunk Cost Fallacy", severity=FallacySeverity.MEDIUM,
        keywords=("we've already invested", "can't stop now", "too far in",
                  "we've come too far", "already spent"),
    ),
    "CB06": BiasSpec(
        id="CB06", name="Ingroup Bias", severity=FallacySeverity.HIGH,
        keywords=("our people", "one of us", "outsiders", "they don't understand",
                  "our community", "real members"),
    ),
}

# Severity → numeric weight
SEVERITY_WEIGHT: Dict[FallacySeverity, int] = {
    FallacySeverity.LOW:    1,
    FallacySeverity.MEDIUM: 2,
    FallacySeverity.HIGH:   3,
}


# ---------------------------------------------------------------------------
# Regional variant detector
# ---------------------------------------------------------------------------

_ZIONIST_SHIELD_PATTERNS = (
    r"\b(antisemit|anti-semit|jew.hater)\b",
    r"\b(criticism of israel|anti-israel)\b.{0,80}\b(antisemit|hate)\b",
)

_CENSORSHIP_LOOP_PATTERNS = (
    r"\b(shadow.?ban|de.?platform|fact.?check)\b",
    r"\b(removed|banned|censored)\b.{0,60}\b(truth|facts|real news)\b",
)


def _detect_regional_variants(text: str) -> List[RegionalVariant]:
    text_lower = text.lower()
    variants: List[RegionalVariant] = []
    for p in _ZIONIST_SHIELD_PATTERNS:
        if re.search(p, text_lower):
            variants.append(RegionalVariant.ZIONIST_SHIELD)
            break
    for p in _CENSORSHIP_LOOP_PATTERNS:
        if re.search(p, text_lower):
            variants.append(RegionalVariant.CENSORSHIP_LOOP)
            break
    return variants


# ---------------------------------------------------------------------------
# Detection result types
# ---------------------------------------------------------------------------

@dataclass
class FallacyHit:
    spec_id: str          # e.g. "F01"
    name: str
    severity: FallacySeverity
    flag: Optional[FallacyFlag]
    count: int            # occurrences in text
    weight: int           # severity_weight × count (contribution to FDS)
    excerpt: str          # first matching snippet (up to 120 chars)


@dataclass
class BiasHit:
    spec_id: str
    name: str
    severity: FallacySeverity
    count: int
    weight: int
    excerpt: str


@dataclass
class FallaxReport:
    """Top-level FALLAXCORE analysis result."""

    # Raw counts
    fallacy_hits: List[FallacyHit]
    bias_hits: List[BiasHit]
    word_count: int

    # Primary metrics
    fds: float                        # Fallacy Density Score
    fds_band: str                     # "Low" / "Moderate" / "Propaganda"
    fdp: Dict[str, float]             # Fallacy Distribution Profile (id → %)

    # Gaslighting sub-score
    gaslighting_probability: float    # 0.0 – 1.0
    gaslighting_band: str             # "Low" / "Moderate" / "Confirmed"

    # Dominant tactic flag
    dominant_tactic: Optional[str]    # spec_id if any FDP_i > 30%, else None

    # Flags active in this text
    active_flags: List[FallacyFlag]

    # Regional variants detected
    regional_variants: List[RegionalVariant]

    # Cross-module outputs
    znie_nprs_boost: float            # NPRS Manipulation Cues delta
    znie_entropy_boost: float         # Entropy Index delta
    esa_transparency_penalty: float   # ESA penalty (0–1 scale)
    esa_deception_modifier: float     # ESA TnA multiplier (e.g. 0.80 = -20%)

    # Politigon radar data
    @property
    def fallacy_fingerprint(self) -> Dict[str, float]:
        """FDP values keyed by fallacy name — for PolitigonCard radar."""
        return {h.name: self.fdp.get(h.spec_id, 0.0) for h in self.fallacy_hits}

    @property
    def total_detections(self) -> int:
        return sum(h.count for h in self.fallacy_hits) + sum(b.count for b in self.bias_hits)

    @property
    def summary(self) -> str:
        flags = ", ".join(f.value for f in self.active_flags) or "None"
        return (
            f"FDS={self.fds:.2f} ({self.fds_band}) | "
            f"Gaslighting={self.gaslighting_probability:.2f} ({self.gaslighting_band}) | "
            f"Flags=[{flags}]"
        )


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class FallaxCore:
    """
    FALLAXCORE v1.1 — Fallacy & Cognitive Bias Detection Engine.

    Usage
    -----
        engine = FallaxCore()
        report = engine.analyze(text)
        print(report.fds, report.fds_band)
    """

    def __init__(
        self,
        fallacy_registry: Optional[Dict[str, FallacySpec]] = None,
        bias_registry: Optional[Dict[str, BiasSpec]] = None,
    ) -> None:
        self._fallacies = fallacy_registry or FALLACY_REGISTRY
        self._biases    = bias_registry    or BIAS_REGISTRY

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def analyze(
        self,
        text: str,
        context: str = "general",          # "political" / "media" / "general"
        regional_check: bool = True,
    ) -> FallaxReport:
        """Analyse *text* and return a FallaxReport."""
        if not text or not text.strip():
            return self._empty_report()

        text_lower = text.lower()
        words      = re.findall(r"\b\w+\b", text_lower)
        word_count = max(len(words), 1)

        fallacy_hits = self._scan_fallacies(text, text_lower)
        bias_hits    = self._scan_biases(text_lower)

        fds  = self._compute_fds(fallacy_hits, bias_hits, word_count)
        fdp  = self._compute_fdp(fallacy_hits, bias_hits)
        band = self._fds_band(fds)

        gaslighting_prob = self._gaslighting_probability(text_lower, fallacy_hits)
        gaslighting_band = self._gaslighting_band(gaslighting_prob)

        dominant = self._dominant_tactic(fdp)
        flags    = self._active_flags(fallacy_hits, fds, gaslighting_prob)

        variants = _detect_regional_variants(text) if regional_check else []

        # Cross-module outputs
        znie_nprs   = 0.3 if gaslighting_prob > 0.7 else 0.0
        znie_entropy= 0.2 if fds > 2.0 else 0.0
        esa_transp  = self._esa_transparency_penalty(fallacy_hits)
        esa_decep   = 0.80 if gaslighting_prob > 0.7 else 1.0  # TnA multiplier

        return FallaxReport(
            fallacy_hits=fallacy_hits,
            bias_hits=bias_hits,
            word_count=word_count,
            fds=fds,
            fds_band=band,
            fdp=fdp,
            gaslighting_probability=gaslighting_prob,
            gaslighting_band=gaslighting_band,
            dominant_tactic=dominant,
            active_flags=flags,
            regional_variants=variants,
            znie_nprs_boost=znie_nprs,
            znie_entropy_boost=znie_entropy,
            esa_transparency_penalty=esa_transp,
            esa_deception_modifier=esa_decep,
        )

    # ------------------------------------------------------------------
    # Internal scanners
    # ------------------------------------------------------------------

    def _scan_fallacies(self, text: str, text_lower: str) -> List[FallacyHit]:
        hits: List[FallacyHit] = []
        for spec in self._fallacies.values():
            count, excerpt = self._count_and_excerpt(
                text, text_lower, spec.keywords, spec.pattern
            )
            if count > 0:
                w = SEVERITY_WEIGHT[spec.severity]
                hits.append(FallacyHit(
                    spec_id=spec.id,
                    name=spec.name,
                    severity=spec.severity,
                    flag=spec.flag,
                    count=count,
                    weight=w * count,
                    excerpt=excerpt,
                ))
        return hits

    def _scan_biases(self, text_lower: str) -> List[BiasHit]:
        hits: List[BiasHit] = []
        for spec in self._biases.values():
            count, excerpt = self._count_and_excerpt(
                text_lower, text_lower, spec.keywords, None
            )
            if count > 0:
                w = SEVERITY_WEIGHT[spec.severity]
                hits.append(BiasHit(
                    spec_id=spec.id,
                    name=spec.name,
                    severity=spec.severity,
                    count=count,
                    weight=w * count,
                    excerpt=excerpt,
                ))
        return hits

    # ------------------------------------------------------------------
    # Formula implementations
    # ------------------------------------------------------------------

    def _compute_fds(
        self,
        fallacy_hits: List[FallacyHit],
        bias_hits: List[BiasHit],
        word_count: int,
    ) -> float:
        """FDS = Σ(count × severity_weight) / word_count × 100"""
        total_weight = (
            sum(h.weight for h in fallacy_hits) +
            sum(b.weight for b in bias_hits)
        )
        return total_weight / word_count * 100.0

    def _compute_fdp(
        self,
        fallacy_hits: List[FallacyHit],
        bias_hits: List[BiasHit],
    ) -> Dict[str, float]:
        """FDP_i = count_i / total_detections × 100"""
        total = sum(h.count for h in fallacy_hits) + sum(b.count for b in bias_hits)
        if total == 0:
            return {}
        fdp: Dict[str, float] = {}
        for h in fallacy_hits:
            fdp[h.spec_id] = h.count / total * 100.0
        for b in bias_hits:
            fdp[b.spec_id] = b.count / total * 100.0
        return fdp

    def _fds_band(self, fds: float) -> str:
        if fds < 1.0:
            return "Low"
        if fds <= 2.5:
            return "Moderate"
        return "Propaganda"

    def _gaslighting_probability(
        self, text_lower: str, fallacy_hits: List[FallacyHit]
    ) -> float:
        """
        Gaslighting probability 0–1.
        Base = F11 hit density + corroborating F12 / F02 presence.
        """
        f11_hit = next((h for h in fallacy_hits if h.spec_id == "F11"), None)
        if f11_hit is None:
            return 0.0

        # Keyword density for F11
        spec    = self._fallacies["F11"]
        kw_hits = sum(text_lower.count(kw) for kw in spec.keywords)
        density = min(1.0, kw_hits / 5.0)  # saturates at 5 hits

        # Corroboration bonus: Motte-and-Bailey (F12) or Strawman (F02)
        corroborators = {h.spec_id for h in fallacy_hits if h.spec_id in ("F12", "F02")}
        corr_bonus = min(0.25, len(corroborators) * 0.125)

        return min(1.0, density + corr_bonus)

    def _gaslighting_band(self, prob: float) -> str:
        if prob < 0.3:
            return "Low"
        if prob <= 0.7:
            return "Moderate"
        return "Confirmed"

    def _dominant_tactic(self, fdp: Dict[str, float]) -> Optional[str]:
        """Any single fallacy/bias that exceeds 30% of total detections."""
        for spec_id, pct in fdp.items():
            if pct > 30.0:
                return spec_id
        return None

    def _active_flags(
        self,
        fallacy_hits: List[FallacyHit],
        fds: float,
        gaslighting_prob: float,
    ) -> List[FallacyFlag]:
        flags: List[FallacyFlag] = []
        seen: set = set()
        for h in fallacy_hits:
            if h.flag and h.flag not in seen:
                flags.append(h.flag)
                seen.add(h.flag)
        if fds > 2.5 and FallacyFlag.PROPAGANDA not in seen:
            flags.append(FallacyFlag.PROPAGANDA)
        if gaslighting_prob > 0.7 and FallacyFlag.GASLIGHTING not in seen:
            flags.append(FallacyFlag.GASLIGHTING)
        return flags

    def _esa_transparency_penalty(self, fallacy_hits: List[FallacyHit]) -> float:
        """Ad Hominem (F01) density contributes a 0–1 transparency penalty."""
        f01 = next((h for h in fallacy_hits if h.spec_id == "F01"), None)
        if f01 is None:
            return 0.0
        return min(1.0, f01.count * 0.15)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _count_and_excerpt(
        text: str,
        text_lower: str,
        keywords: Tuple[str, ...],
        pattern: Optional[str],
    ) -> Tuple[int, str]:
        """Return (total_hit_count, first_excerpt)."""
        count   = 0
        excerpt = ""

        # Keyword pass
        for kw in keywords:
            occurrences = len(re.findall(r"\b" + re.escape(kw) + r"\b", text_lower))
            if occurrences:
                count += occurrences
                if not excerpt:
                    idx = text_lower.find(kw)
                    start = max(0, idx - 20)
                    end   = min(len(text), idx + len(kw) + 100)
                    excerpt = text[start:end].strip()[:120]

        # Pattern pass (additive only if not already counted by keyword)
        if pattern:
            for m in re.finditer(pattern, text_lower, re.IGNORECASE):
                count += 1
                if not excerpt:
                    start = max(0, m.start() - 20)
                    end   = min(len(text), m.end() + 80)
                    excerpt = text[start:end].strip()[:120]

        return count, excerpt

    def _empty_report(self) -> FallaxReport:
        return FallaxReport(
            fallacy_hits=[], bias_hits=[], word_count=0,
            fds=0.0, fds_band="Low", fdp={},
            gaslighting_probability=0.0, gaslighting_band="Low",
            dominant_tactic=None, active_flags=[], regional_variants=[],
            znie_nprs_boost=0.0, znie_entropy_boost=0.0,
            esa_transparency_penalty=0.0, esa_deception_modifier=1.0,
        )


# ---------------------------------------------------------------------------
# Convenience factory
# ---------------------------------------------------------------------------

def create_fallaxcore() -> FallaxCore:
    """Return a ready-to-use FallaxCore engine."""
    return FallaxCore()
