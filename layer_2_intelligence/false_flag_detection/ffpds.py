"""
False Flag & PsyOps Detection System (FFPDS™) v2.0
===================================================
8-pillar detection framework for identifying manufactured events, state-sponsored
false flags, and psychological operations embedded in media narratives.

Source: veritlogicaddon1.md — FFPDS™ v2.0

The 8 Pillars:
  P1 — Beneficiary Analysis (Cui Bono)
  P2 — Timeline & Sequence Anomalies
  P3 — Narrative Control Speed
  P4 — Official Story Contradictions
  P5 — Prior Intelligence Warnings (Failure to Act)
  P6 — Geopolitical Positioning
  P7 — Historical Pattern Matching
  P8 — Media Amplification & Coordination

Score: 0.0–1.0 (FFP likelihood)
Classification: GREEN | YELLOW | RED | BLUE

Cross-integration:
  - GIM NarrativeDecoder  : share contradiction and suppression signals
  - CULTURAXIS            : flag narrative fallacies co-occurring with FFP signals
  - ZNIE score engine     : weight FFP score into narrative entropy
  - Politigon VMM         : voter manipulation patterns overlap with PsyOps
  - actor_extractor       : link beneficiary actors to FFP events
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Set, Tuple


class FFPClassification(Enum):
    GREEN  = "green"    # 0.00–0.25 — Likely organic event
    YELLOW = "yellow"   # 0.25–0.50 — Suspicious — warrants investigation
    RED    = "red"      # 0.50–0.75 — High probability false flag / staged
    BLUE   = "blue"     # 0.75–1.00 — Near-certain PsyOp / state-sponsored


class PillarStatus(Enum):
    CLEAR    = "clear"
    ELEVATED = "elevated"
    HIGH     = "high"
    CRITICAL = "critical"


# ── Pillar 1: Beneficiary signals ─────────────────────────────────────────────

_BENEFICIARY_SIGNALS = [
    "war was declared", "invasion justified", "sanctions imposed",
    "regime change", "military intervention", "nato response",
    "emergency powers", "patriot act", "surveillance expanded",
    "arms deal", "defense contract", "oil field", "pipeline route",
    "election cancelled", "opposition arrested", "protest banned",
]

# ── Pillar 2: Timeline anomalies ─────────────────────────────────────────────

_TIMELINE_ANOMALIES = [
    "within minutes", "immediately blamed", "passport found",
    "identified within hours", "suspect named before investigation",
    "drills scheduled", "training exercise", "coincidentally",
    "war game", "simultaneous", "same day as",
]

# ── Pillar 3: Narrative control speed ─────────────────────────────────────────

_NARRATIVE_SPEED = [
    "official story", "authorities confirm", "experts agree",
    "debunked", "conspiracy theory", "without evidence",
    "fact-check", "misinformation", "social media ban",
    "account suspended", "search results", "algorithm",
    "coordinated inauthentic", "state media",
]

# ── Pillar 4: Official story contradictions ───────────────────────────────────

_CONTRADICTION_SIGNALS = [
    "contradicts earlier", "changed their story", "revised account",
    "memory hole", "retracted", "correction issued", "footage missing",
    "evidence destroyed", "chain of custody", "sealed records",
    "national security exemption", "classified", "redacted",
    "eyewitness testimony contradicts", "physics impossible",
]

# ── Pillar 5: Prior warnings ──────────────────────────────────────────────────

_PRIOR_WARNING_SIGNALS = [
    "warned in advance", "intelligence failure", "ignored warnings",
    "known to the fbi", "known to the cia", "on the watchlist",
    "monitored by", "prior contact with", "informant",
    "stand down order", "security failure", "let it happen",
    "pnac", "predictive programming", "simulated scenario",
]

# ── Pillar 6: Geopolitical positioning ───────────────────────────────────────

_GEOPOLITICAL_SIGNALS = [
    "strategic timing", "election interference", "competing pipeline",
    "resource access", "rival power", "proxy war", "hegemon",
    "great game", "color revolution", "regime destabilization",
    "ned funding", "usaid", "ngo front", "cia asset",
    "mossad operation", "mi6", "bnd", "false flag history",
]

# ── Pillar 7: Historical pattern matching ─────────────────────────────────────

_HISTORICAL_PATTERNS = [
    "gulf of tonkin", "operation northwoods", "gladio",
    "reichstag fire", "lavon affair", "operation ajax",
    "operation mockingbird", "mh17", "novichok", "sarin",
    "wmd claim", "yellow cake uranium", "curveball",
    "munich 1972", "9/11", "7/7", "madrid bombing",
    "oklahoma city", "patriot act precedent",
]

# ── Pillar 8: Media coordination ─────────────────────────────────────────────

_MEDIA_COORDINATION = [
    "all networks report", "breaking simultaneously", "scripted response",
    "same talking points", "embedded journalist", "pentagon source",
    "anonymous official", "intelligence assessment", "coordinated coverage",
    "suppressed footage", "banned video", "youtube removed",
    "twitter suspended", "fact-checkers say", "mainstream consensus",
]


@dataclass
class PillarScore:
    pillar_id:   int
    pillar_name: str
    score:       float          # 0.0–1.0
    status:      PillarStatus
    evidence:    List[str]      = field(default_factory=list)
    excerpt:     str            = ""

    def to_dict(self) -> dict:
        return {
            "pillar":   self.pillar_id,
            "name":     self.pillar_name,
            "score":    round(self.score, 3),
            "status":   self.status.value,
            "evidence": self.evidence[:5],
        }


@dataclass
class FFPEvent:
    """A detected potential false flag / PsyOp event."""
    event_description: str
    ffp_score:         float           # 0.0–1.0
    classification:    FFPClassification
    pillars:           List[PillarScore] = field(default_factory=list)
    beneficiary_actors:List[str]         = field(default_factory=list)
    historical_analogs:List[str]         = field(default_factory=list)
    geopolitical_context: str            = ""
    confidence:        float             = 0.7
    source_excerpt:    str               = ""

    # Cross-system hooks
    culturaxis_flags:  List[str]         = field(default_factory=list)  # CX flags
    znie_entropy_boost:float             = 0.0
    gim_narrative_overlap: List[str]     = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "event":          self.event_description[:200],
            "ffp_score":      round(self.ffp_score, 3),
            "classification": self.classification.value,
            "pillars":        [p.to_dict() for p in self.pillars],
            "beneficiaries":  self.beneficiary_actors[:6],
            "analogs":        self.historical_analogs[:4],
            "confidence":     self.confidence,
            "culturaxis_flags": self.culturaxis_flags,
            "znie_entropy_boost": self.znie_entropy_boost,
        }


class FFPDS:
    """
    False Flag & PsyOps Detection System v2.0.

    Usage::
        detector = FFPDS()
        events = detector.analyze(text)
        for event in events:
            print(event.ffp_score, event.classification.value)
            print(detector.format_report(event))

    Cross-integration::
        # Pull GIM narratives to cross-check
        from layer_2_intelligence.geo_pol.intel_miner import GeopoliticalIntelligenceMiner
        gim = GeopoliticalIntelligenceMiner()
        report = gim.mine_text(text)
        events = detector.analyze_with_gim(text, report)
    """

    # Pillar weights (P5 Prior Warnings and P6 Geopolitical weighted highest)
    _WEIGHTS = {1: 0.12, 2: 0.12, 3: 0.10, 4: 0.14,
                5: 0.16, 6: 0.16, 7: 0.10, 8: 0.10}

    def analyze(self, text: str, min_score: float = 0.25) -> List[FFPEvent]:
        """Run 8-pillar analysis. Returns events above min_score threshold."""
        text_lower = text.lower()

        pillars = [
            self._score_pillar(1, "Beneficiary Analysis",      _BENEFICIARY_SIGNALS,  text_lower, text),
            self._score_pillar(2, "Timeline Anomalies",        _TIMELINE_ANOMALIES,   text_lower, text),
            self._score_pillar(3, "Narrative Control Speed",   _NARRATIVE_SPEED,      text_lower, text),
            self._score_pillar(4, "Official Story Contradictions", _CONTRADICTION_SIGNALS, text_lower, text),
            self._score_pillar(5, "Prior Intelligence Warnings",   _PRIOR_WARNING_SIGNALS, text_lower, text),
            self._score_pillar(6, "Geopolitical Positioning",  _GEOPOLITICAL_SIGNALS, text_lower, text),
            self._score_pillar(7, "Historical Pattern Match",  _HISTORICAL_PATTERNS,  text_lower, text),
            self._score_pillar(8, "Media Coordination",        _MEDIA_COORDINATION,   text_lower, text),
        ]

        # Weighted composite
        ffp_score = sum(
            pillars[i].score * self._WEIGHTS[i + 1]
            for i in range(8)
        )

        if ffp_score < min_score:
            return []

        classification = self._classify(ffp_score)
        beneficiaries  = self._extract_beneficiaries(text, text_lower)
        analogs        = self._find_historical_analogs(text_lower)
        geo_context    = self._extract_geopolitical_context(text_lower)

        # CULTURAXIS cross-reference flags
        cx_flags = self._detect_cx_flags(text_lower, pillars)

        # ZNIE entropy boost (high P5/P6 = high narrative entropy)
        entropy_boost = (pillars[4].score * 0.5 + pillars[5].score * 0.5) * 0.3

        confidence = self._confidence(pillars)

        event = FFPEvent(
            event_description   = self._extract_event_description(text),
            ffp_score           = ffp_score,
            classification      = classification,
            pillars             = pillars,
            beneficiary_actors  = beneficiaries,
            historical_analogs  = analogs,
            geopolitical_context= geo_context,
            confidence          = confidence,
            source_excerpt      = text[:400],
            culturaxis_flags    = cx_flags,
            znie_entropy_boost  = entropy_boost,
        )

        return [event]

    def analyze_with_gim(self, text: str, gim_report) -> List[FFPEvent]:
        """Enhanced analysis using pre-computed GIM report for cross-referencing."""
        events = self.analyze(text)
        for event in events:
            # Pull GIM narrative markers into FFP evidence
            for narrative in getattr(gim_report, 'narratives', []):
                event.gim_narrative_overlap.append(narrative.topic)
            # Epstein actors as beneficiaries
            for entity in getattr(gim_report, 'epstein_entities', []):
                if entity not in event.beneficiary_actors:
                    event.beneficiary_actors.append(entity)
        return events

    def format_report(self, event: FFPEvent) -> str:
        tier_symbol = {"green": "GREEN", "yellow": "YELLOW",
                       "red": "RED/HIGH", "blue": "BLUE/PSYOP"}
        lines = [
            f"╔══ FALSE FLAG / PSYOP ANALYSIS ════════════════════════════════",
            f"║  Score  : {event.ffp_score:.3f}  [{tier_symbol.get(event.classification.value, '?')}]",
            f"║  Conf.  : {event.confidence:.2f}",
            f"╚═══════════════════════════════════════════════════════════════",
            "",
            "PILLAR SCORES",
            "─────────────",
        ]
        for p in event.pillars:
            bar = "#" * int(p.score * 20)
            lines.append(f"  P{p.pillar_id} {p.pillar_name[:30]:<30} [{bar:<20}] {p.score:.2f}")

        if event.beneficiary_actors:
            lines += ["", "BENEFICIARY ACTORS"]
            for a in event.beneficiary_actors[:6]:
                lines.append(f"  - {a}")

        if event.historical_analogs:
            lines += ["", "HISTORICAL ANALOGS"]
            for h in event.historical_analogs[:4]:
                lines.append(f"  ~ {h}")

        if event.culturaxis_flags:
            lines += ["", f"CULTURAXIS FLAGS: {', '.join(event.culturaxis_flags)}"]

        return "\n".join(lines)

    # ── Private ───────────────────────────────────────────────────────────────

    def _score_pillar(
        self, pid: int, name: str, signals: List[str],
        text_lower: str, text: str,
    ) -> PillarScore:
        hits    = [s for s in signals if s in text_lower]
        score   = min(len(hits) / max(len(signals) * 0.3, 1), 1.0)
        # Logistic boost for high-density signals
        score   = 1 / (1 + math.exp(-6 * (score - 0.3)))

        if score < 0.25:   status = PillarStatus.CLEAR
        elif score < 0.50: status = PillarStatus.ELEVATED
        elif score < 0.75: status = PillarStatus.HIGH
        else:              status = PillarStatus.CRITICAL

        # Extract excerpt near first hit
        excerpt = ""
        if hits:
            idx = text_lower.find(hits[0])
            excerpt = text[max(0, idx-100): idx+200].strip()

        return PillarScore(pid, name, score, status, hits[:5], excerpt[:200])

    def _classify(self, score: float) -> FFPClassification:
        if score >= 0.75: return FFPClassification.BLUE
        if score >= 0.50: return FFPClassification.RED
        if score >= 0.25: return FFPClassification.YELLOW
        return FFPClassification.GREEN

    def _extract_beneficiaries(self, text: str, text_lower: str) -> List[str]:
        # Named entities near beneficiary signals
        actors = re.findall(r'\b([A-Z][a-z]{2,}(?:\s+[A-Z][a-z]{2,}){0,2})\b', text)
        # Filter near "benefit", "justify", "use as pretext"
        seen: Set[str] = set()
        result = []
        for a in actors:
            if a not in seen and a not in {"United States", "White House",
                                            "Middle East", "New York"}:
                seen.add(a)
                result.append(a)
        return result[:8]

    def _find_historical_analogs(self, text_lower: str) -> List[str]:
        analogs = []
        for pattern in _HISTORICAL_PATTERNS:
            if pattern in text_lower:
                analogs.append(pattern.title())
        return analogs[:5]

    def _extract_geopolitical_context(self, text_lower: str) -> str:
        for signal in _GEOPOLITICAL_SIGNALS:
            if signal in text_lower:
                return signal
        return ""

    def _detect_cx_flags(self, text_lower: str, pillars: List[PillarScore]) -> List[str]:
        """Map high-scoring pillars to CULTURAXIS narrative flags."""
        flags = []
        if pillars[4].score > 0.5:  # P5 Prior Warnings
            flags.append("FLAG:CIA_NARRATIVE")
        if pillars[5].score > 0.5:  # P6 Geopolitical
            flags.append("FLAG:REGIME_CHANGE")
        if pillars[3].score > 0.5:  # P4 Contradictions
            flags.append("FLAG:MEMORY_HOLE")
        if "israel" in text_lower or "mossad" in text_lower:
            flags.append("FLAG:ZIONIST_SHIELD")
        if pillars[2].score > 0.5:  # P3 Narrative Speed
            flags.append("FLAG:MANUFACTURED_CONSENSUS")
        return flags

    def _confidence(self, pillars: List[PillarScore]) -> float:
        active = sum(1 for p in pillars if p.score > 0.1)
        return 0.5 + (active / len(pillars)) * 0.5

    def _extract_event_description(self, text: str) -> str:
        # First non-empty sentence
        sentences = re.split(r'[.!?]\s+', text.strip())
        for s in sentences:
            if len(s) > 20:
                return s[:200]
        return text[:200]
