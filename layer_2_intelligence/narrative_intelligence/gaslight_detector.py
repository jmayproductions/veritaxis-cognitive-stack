"""
Gaslight Detection Framework (GDF) v2.0
=========================================
7-pillar detection system for identifying institutional gaslighting —
the systematic manipulation of public reality through media, officials,
and narrative control machinery.

Source: veritlogicaddon1.md — Gaslight Detection Framework (GDF) v2.0

Pillars:
  G1 — Contradiction Index        (old claim vs new claim reversals)
  G2 — Reality Distortion         (false context manufacturing)
  G3 — Memory Manipulation        (history revision, burial)
  G4 — Projection                 (accusing others of your own actions)
  G5 — Victim Blaming             (blame shifted to harmed party)
  G6 — Emotional Grooming         (manufacturing fear, dependency, outrage)
  G7 — Information Control        (suppression, platform bans, fact-check abuse)

Score: 0.0–10.0 (Gaslight Index = (G1 + G3 + G6) / 3 × 10)
Thresholds: Low 0–3 | Moderate 3.1–6 | High 6.1–10

Cross-integration:
  - GIM NarrativeDecoder  : share suppression signals, official frame substitutions
  - FFPDS P3/P4           : narrative control speed + official contradictions
  - CULTURAXIS CX04/CX14  : Memory Holing and Recursive Defamation
  - ZNIE score engine     : gaslight score → narrative entropy input
  - ESA                   : suppression_of_evidence, fabricated_evidence modifiers
  - Contradiction Logger  : G1 hits feed append-only ledger
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


class GDFTier(Enum):
    LOW      = "low"       # 0.0–3.0
    MODERATE = "moderate"  # 3.1–6.0
    HIGH     = "high"      # 6.1–10.0


# ── Pillar signal banks ────────────────────────────────────────────────────────

# G1: Contradiction signals
_G1_CONTRADICTION = [
    "now admits", "previously denied", "changed the story", "revised statement",
    "walked back", "corrected earlier", "in fact", "contrary to",
    "contradicts", "earlier claim", "initially said", "but actually",
    "no longer maintains", "updated guidance", "secret recording",
    "declassified shows", "documents reveal",
]

# G2: Reality distortion
_G2_REALITY_DISTORTION = [
    "alternative facts", "misinformation", "disinformation",
    "the science is settled", "no credible evidence",
    "this never happened", "baseless claim", "unsubstantiated",
    "there is no proof", "independent investigation found nothing",
    "thoroughly debunked", "widely discredited",
    "fringe conspiracy", "mainstream experts say",
]

# G3: Memory manipulation
_G3_MEMORY_MANIPULATION = [
    "that was long ago", "don't relitigate", "move forward",
    "focus on the future", "already investigated",
    "closed case", "settled matter", "old story",
    "no longer relevant", "ancient history", "page has turned",
    "everyone has moved on", "the record is clear",
]

# G4: Projection
_G4_PROJECTION = [
    "they are the real", "accuse others of what you do",
    "projection", "it is they who",
    "pot calling kettle", "actually it was them",
    "the real disinformation", "enemy of the people",
    "foreign interference", "domestic extremism",
    "you are the problem", "your community",
]

# G5: Victim blaming
_G5_VICTIM_BLAMING = [
    "brought it on themselves", "they provoked it",
    "if they hadn't", "what did they expect",
    "should have complied", "shouldn't have been there",
    "their fault", "asked for it",
    "inciting violence", "putting themselves at risk",
    "why were they there", "they were warned",
]

# G6: Emotional grooming
_G6_EMOTIONAL_GROOMING = [
    "be afraid", "threat to our way of life",
    "existential danger", "they want to destroy us",
    "only we can protect you", "without us",
    "unprecedented threat", "our very survival",
    "dangerous times", "chaos will follow",
    "never been more at risk", "trust us",
    "we will keep you safe", "only solution",
]

# G7: Information control
_G7_INFO_CONTROL = [
    "account suspended", "video removed", "banned for",
    "content moderated", "fact-checked", "labeled misleading",
    "search results suppressed", "deplatformed",
    "shadow banned", "algorithm changed",
    "demonetized", "taken down", "community guidelines",
    "trusted news initiative", "prebunked",
    "coordinated inauthentic behavior",
]


@dataclass
class GDFPillarScore:
    pillar_id:   int
    pillar_name: str
    score:       float       # 0.0–1.0
    hits:        List[str]   = field(default_factory=list)
    excerpt:     str         = ""

    def to_dict(self) -> dict:
        return {
            "pillar":  self.pillar_id,
            "name":    self.pillar_name,
            "score":   round(self.score, 3),
            "hits":    self.hits[:4],
        }


@dataclass
class GDFReport:
    """Full GDF analysis result."""
    gaslight_index: float        # 0.0–10.0 composite
    tier:           GDFTier
    pillars:        List[GDFPillarScore] = field(default_factory=list)
    confidence:     float                = 0.7

    # Contradiction pairs detected (for Contradiction Logger)
    contradictions: List[Dict]           = field(default_factory=list)

    # Cross-system outputs
    znie_entropy_contribution: float     = 0.0
    esa_modifiers:   List[str]           = field(default_factory=list)
    cx_flags:        List[str]           = field(default_factory=list)
    ffpds_overlap:   List[int]           = field(default_factory=list)  # FFPDS pillar IDs

    source_excerpt:  str                 = ""

    def to_dict(self) -> dict:
        return {
            "gaslight_index":   round(self.gaslight_index, 2),
            "tier":             self.tier.value,
            "pillars":          [p.to_dict() for p in self.pillars],
            "confidence":       self.confidence,
            "contradictions":   len(self.contradictions),
            "znie_contribution":round(self.znie_entropy_contribution, 3),
            "esa_modifiers":    self.esa_modifiers,
            "cx_flags":         self.cx_flags,
        }


class GashlightDetector:
    """
    Gaslight Detection Framework v2.0.

    Usage::
        gdf = GashlightDetector()
        report = gdf.analyze(text)
        print(f"Gaslight Index: {report.gaslight_index:.1f} [{report.tier.value}]")
        print(gdf.format_report(report))

    Cross-integration::
        # Feed GIM narratives into GDF for enhanced detection
        from layer_2_intelligence.geo_pol.intel_miner import GeopoliticalIntelligenceMiner
        gim_report = GeopoliticalIntelligenceMiner().mine_text(text)
        report = gdf.analyze_with_gim(text, gim_report)
    """

    def analyze(self, text: str, min_index: float = 1.0) -> Optional[GDFReport]:
        """Run 7-pillar gaslight detection."""
        text_lower = text.lower()

        pillars = [
            self._score(1, "Contradiction Index",   _G1_CONTRADICTION,    text_lower, text),
            self._score(2, "Reality Distortion",    _G2_REALITY_DISTORTION,text_lower, text),
            self._score(3, "Memory Manipulation",   _G3_MEMORY_MANIPULATION,text_lower, text),
            self._score(4, "Projection",            _G4_PROJECTION,        text_lower, text),
            self._score(5, "Victim Blaming",        _G5_VICTIM_BLAMING,    text_lower, text),
            self._score(6, "Emotional Grooming",    _G6_EMOTIONAL_GROOMING,text_lower, text),
            self._score(7, "Information Control",   _G7_INFO_CONTROL,      text_lower, text),
        ]

        # Gaslight Index = (G1 + G3 + G6) / 3 × 10  (primary triad)
        primary = (pillars[0].score + pillars[2].score + pillars[5].score) / 3 * 10
        # Secondary contribution
        secondary = sum(p.score for p in pillars[1:]) / 6 * 3
        gaslight_index = min(primary + secondary, 10.0)

        if gaslight_index < min_index:
            return None

        tier = self._tier(gaslight_index)
        contradictions = self._extract_contradictions(text, text_lower)
        esa_mods = self._esa_modifiers(pillars, gaslight_index)
        cx_flags = self._cx_flags(pillars)
        ffpds_overlap = self._ffpds_overlap(pillars)
        entropy = gaslight_index / 10 * 0.25   # up to 0.25 ZNIE entropy

        return GDFReport(
            gaslight_index            = gaslight_index,
            tier                      = tier,
            pillars                   = pillars,
            confidence                = self._confidence(pillars),
            contradictions            = contradictions,
            znie_entropy_contribution = entropy,
            esa_modifiers             = esa_mods,
            cx_flags                  = cx_flags,
            ffpds_overlap             = ffpds_overlap,
            source_excerpt            = text[:400],
        )

    def analyze_with_gim(self, text: str, gim_report) -> Optional[GDFReport]:
        """Enhanced GDF using GIM narrative report for cross-enrichment."""
        report = self.analyze(text)
        if not report:
            return None
        # Pull suppression signals from GIM narratives
        for narrative in getattr(gim_report, 'narratives', []):
            if "suppression" in getattr(narrative, 'suppression_method', ''):
                report.gaslight_index = min(report.gaslight_index + 0.5, 10.0)
                report.esa_modifiers.append("suppression_of_evidence")
        return report

    def format_report(self, report: GDFReport) -> str:
        tier_label = {"low": "LOW", "moderate": "MODERATE", "high": "HIGH/ACTIVE"}
        lines = [
            f"╔══ GASLIGHT DETECTION FRAMEWORK ════════════════════════════",
            f"║  Gaslight Index : {report.gaslight_index:.1f}/10  [{tier_label.get(report.tier.value, '?')}]",
            f"║  Contradictions : {len(report.contradictions)} detected",
            f"║  ZNIE Entropy   : +{report.znie_entropy_contribution:.3f}",
            "╚════════════════════════════════════════════════════════════",
            "",
            "PILLAR BREAKDOWN",
            "----------------",
        ]
        for p in report.pillars:
            bar = "#" * int(p.score * 20)
            lines.append(f"  G{p.pillar_id} {p.pillar_name:<25} [{bar:<20}] {p.score:.2f}")
            if p.hits:
                lines.append(f"     Hits: {', '.join(p.hits[:3])}")
        if report.esa_modifiers:
            lines += ["", f"ESA MODIFIERS: {', '.join(report.esa_modifiers)}"]
        if report.cx_flags:
            lines += [f"CX FLAGS:      {', '.join(report.cx_flags)}"]
        return "\n".join(lines)

    # ── Private ───────────────────────────────────────────────────────────────

    def _score(
        self, pid: int, name: str, signals: List[str],
        text_lower: str, text: str,
    ) -> GDFPillarScore:
        hits = [s for s in signals if s in text_lower]
        score = min(len(hits) / max(len(signals) * 0.2, 1), 1.0)
        excerpt = ""
        if hits:
            idx = text_lower.find(hits[0])
            excerpt = text[max(0, idx-80): idx+200].strip()
        return GDFPillarScore(pid, name, score, hits[:5], excerpt[:200])

    def _tier(self, index: float) -> GDFTier:
        if index > 6.0:  return GDFTier.HIGH
        if index > 3.0:  return GDFTier.MODERATE
        return GDFTier.LOW

    def _extract_contradictions(self, text: str, text_lower: str) -> List[Dict]:
        contradictions = []
        for signal in _G1_CONTRADICTION:
            if signal in text_lower:
                idx = text_lower.find(signal)
                excerpt = text[max(0, idx-100): idx+300]
                contradictions.append({
                    "signal": signal,
                    "excerpt": excerpt[:300],
                })
        return contradictions[:10]

    def _confidence(self, pillars: List[GDFPillarScore]) -> float:
        active = sum(1 for p in pillars if p.score > 0.05)
        return 0.4 + (active / len(pillars)) * 0.6

    def _esa_modifiers(self, pillars: List[GDFPillarScore], index: float) -> List[str]:
        mods = []
        if pillars[0].score > 0.3:  mods.append("suppression_of_evidence")
        if pillars[1].score > 0.3:  mods.append("fabricated_evidence")
        if pillars[5].score > 0.3:  mods.append("community_exploitation")  # fear grooming
        if index > 6.0:             mods.append("abuse_of_power")
        return mods

    def _cx_flags(self, pillars: List[GDFPillarScore]) -> List[str]:
        flags = []
        if pillars[2].score > 0.4:  flags.append("FLAG:MEMORY_HOLE")      # G3
        if pillars[6].score > 0.4:  flags.append("FLAG:MANUFACTURED_CONSENSUS")  # G7
        if pillars[3].score > 0.4:  flags.append("FLAG:GEOPOLITICAL_INVERSION")  # G4 Projection
        return flags

    def _ffpds_overlap(self, pillars: List[GDFPillarScore]) -> List[int]:
        """Map active GDF pillars to FFPDS pillar IDs for cross-referencing."""
        overlap = []
        if pillars[0].score > 0.3: overlap.append(4)  # G1 Contradiction → FFPDS P4
        if pillars[2].score > 0.3: overlap.append(4)  # G3 Memory → FFPDS P4
        if pillars[6].score > 0.3: overlap.append(3)  # G7 Info Control → FFPDS P3
        if pillars[5].score > 0.3: overlap.append(6)  # G6 Emotional → FFPDS P6
        return list(set(overlap))
