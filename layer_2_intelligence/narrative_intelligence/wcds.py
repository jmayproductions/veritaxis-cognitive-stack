"""
Word Co-optation Detection System (WCDS) v1.0
===============================================
Detects semantic drift, dogwhistles, and coded language used to mask
extremist, supremacist, or ideological agendas within mainstream discourse.

Core formula (Severity Score 0–10):
    severity = w1*semantic_shift + w2*trope_strength + w3*spread_intensity + w4*dehumanization_irony
    Default weights: w1=0.30, w2=0.30, w3=0.20, w4=0.20

Classification labels:
    0–2  : Unco-opted
    3–5  : Emerging Dogwhistle
    6–8  : Active Dogwhistle
    9–10 : Hardcore Dogwhistle

Detection methods:
    - Dictionary lookup against WCDS_DICTIONARY (built-in seed entries)
    - TF-IDF co-occurrence heuristics (keyword pairing)
    - Temporal burst detection (Z-score on frequency series)
    - Contextual co-occurrence (known dogwhistle neighbour terms)

Flags:
    DOGWHISTLE     — coded term detected
    TROPE_CORE     — ties to specific supremacist trope
    IRONY_VEIL     — humor/meme framing masking intent
    SPREAD_BURST   — coordinated amplification detected
    HATE_SIGNAL    — dehumanizing or inciting content

Cross-integration:
    - ZNIE NPRS boost: total severity * 1.2, capped at 15pts
    - ESA modifiers: hate_speech, manufactured_consensus, information_warfare
    - CULTURAXIS: CX01 (Zionist Shield), CX14 (Recursive Defamation) overlap
    - GDF: Memory Holing / semantic drift patterns feed G3

Spec source: veritlogicaddon1.md lines 23736–23969
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


# ── Enums & constants ───────────────────────────────────────────────────────

class TropeCategory(str, Enum):
    ETHNO_NATIONALISM       = "ethno_nationalism"
    ANTISEMITIC_CONSPIRACY  = "antisemitic_conspiracy"
    DEHUMANIZATION          = "dehumanization"
    GENDERED_RESENTMENT     = "gendered_resentment"
    IRONIC_EXTREMISM        = "ironic_extremism"
    PSEUDO_INTELLECTUALISM  = "pseudo_intellectualism"
    VICTIMHOOD_NARRATIVE    = "victimhood_narrative"
    MORAL_PANIC             = "moral_panic"
    GENERAL_COOPTATION      = "general_cooptation"


class CooptationLabel(str, Enum):
    UNCOOPOTED         = "Unco-opted"
    EMERGING_DOGWHISTLE = "Emerging Dogwhistle"
    ACTIVE_DOGWHISTLE  = "Active Dogwhistle"
    HARDCORE_DOGWHISTLE = "Hardcore Dogwhistle"


class WCDSFlag(str, Enum):
    DOGWHISTLE   = "DOGWHISTLE"
    TROPE_CORE   = "TROPE_CORE"
    IRONY_VEIL   = "IRONY_VEIL"
    SPREAD_BURST = "SPREAD_BURST"
    HATE_SIGNAL  = "HATE_SIGNAL"


# ── Built-in seed dictionary ─────────────────────────────────────────────────

@dataclass
class DictionaryEntry:
    term: str
    original_meaning: str
    coopated_meaning: str
    trope_category: TropeCategory
    tag: str
    base_trope_strength: float      # 0–1, prior strength of known co-optation
    base_dehumanization: float      # 0–1
    irony_indicator: bool = False
    neighbour_terms: List[str] = field(default_factory=list)  # co-occurring dogwhistles


# Core seed dictionary from spec (Section 3)
WCDS_DICTIONARY: Dict[str, DictionaryEntry] = {
    "globalists": DictionaryEntry(
        term="globalists",
        original_meaning="Advocates of global economic integration",
        coopated_meaning="Jewish conspiracy controlling global affairs",
        trope_category=TropeCategory.ANTISEMITIC_CONSPIRACY,
        tag="[DOGWHISTLE: Antisemitic Frame]",
        base_trope_strength=0.90,
        base_dehumanization=0.50,
        neighbour_terms=["zog", "bankers", "cabal", "jews", "soros", "rothschild"],
    ),
    "heritage": DictionaryEntry(
        term="heritage",
        original_meaning="Cultural traditions or history",
        coopated_meaning="White supremacist identity ('heritage not hate')",
        trope_category=TropeCategory.ETHNO_NATIONALISM,
        tag="[DOGWHISTLE: Race Essentialism]",
        base_trope_strength=0.75,
        base_dehumanization=0.30,
        neighbour_terms=["white", "european", "civilization", "replacement"],
    ),
    "diversity": DictionaryEntry(
        term="diversity",
        original_meaning="Variety of cultures or perspectives",
        coopated_meaning="'White genocide' or forced multiculturalism",
        trope_category=TropeCategory.ETHNO_NATIONALISM,
        tag="[DOGWHISTLE: Race Panic]",
        base_trope_strength=0.65,
        base_dehumanization=0.25,
        neighbour_terms=["replacement", "genocide", "anti-white", "forced"],
    ),
    "redpill": DictionaryEntry(
        term="redpill",
        original_meaning="Truth-seeking (from The Matrix)",
        coopated_meaning="Acceptance of alt-right ideology",
        trope_category=TropeCategory.IRONIC_EXTREMISM,
        tag="[DOGWHISTLE: Indoctrination]",
        base_trope_strength=0.70,
        base_dehumanization=0.30,
        irony_indicator=True,
        neighbour_terms=["normies", "blackpill", "based", "mgtow"],
    ),
    "npc": DictionaryEntry(
        term="npc",
        original_meaning="Non-player character in video games",
        coopated_meaning="Dehumanized opponent (lacking free thought)",
        trope_category=TropeCategory.DEHUMANIZATION,
        tag="[DOGWHISTLE: Dehumanization]",
        base_trope_strength=0.80,
        base_dehumanization=0.85,
        irony_indicator=True,
        neighbour_terms=["sheeple", "sheep", "braindead", "msm"],
    ),
    "tradwife": DictionaryEntry(
        term="tradwife",
        original_meaning="Traditional wife/homemaker",
        coopated_meaning="Idealized submissive female role (white nationalist framing)",
        trope_category=TropeCategory.GENDERED_RESENTMENT,
        tag="[DOGWHISTLE: Gender Role Prescription]",
        base_trope_strength=0.70,
        base_dehumanization=0.40,
        neighbour_terms=["trad", "hypergamy", "feminism", "beta"],
    ),
    "cultural marxism": DictionaryEntry(
        term="cultural marxism",
        original_meaning="Academic theory of cultural critique",
        coopated_meaning="Jewish-led plot to destroy Western culture",
        trope_category=TropeCategory.ANTISEMITIC_CONSPIRACY,
        tag="[DOGWHISTLE: Antisemitic Frame]",
        base_trope_strength=0.85,
        base_dehumanization=0.50,
        neighbour_terms=["frankfurt school", "degeneracy", "globalists", "zog"],
    ),
    "race realism": DictionaryEntry(
        term="race realism",
        original_meaning="Neutral study of racial differences",
        coopated_meaning="Pseudoscientific justification for racism",
        trope_category=TropeCategory.PSEUDO_INTELLECTUALISM,
        tag="[DOGWHISTLE: Racial Eugenics]",
        base_trope_strength=0.90,
        base_dehumanization=0.70,
        neighbour_terms=["iq", "biodiversity", "hbd", "iq differences"],
    ),
    "clown world": DictionaryEntry(
        term="clown world",
        original_meaning="Humorous critique of absurdity",
        coopated_meaning="World corrupted by 'woke' or Jewish influence",
        trope_category=TropeCategory.IRONIC_EXTREMISM,
        tag="[DOGWHISTLE: Fascist Irony]",
        base_trope_strength=0.75,
        base_dehumanization=0.55,
        irony_indicator=True,
        neighbour_terms=["clown", "honk", "globalists", "nwo"],
    ),
    "free speech": DictionaryEntry(
        term="free speech",
        original_meaning="Right to express opinions",
        coopated_meaning="Defense for spreading hate speech",
        trope_category=TropeCategory.VICTIMHOOD_NARRATIVE,
        tag="[DOGWHISTLE: Motte-and-Bailey]",
        base_trope_strength=0.55,
        base_dehumanization=0.20,
        neighbour_terms=["censorship", "deplatformed", "big tech", "silenced"],
    ),
    "woke": DictionaryEntry(
        term="woke",
        original_meaning="Awareness of social injustice",
        coopated_meaning="Oppressive political correctness / cultural subversion",
        trope_category=TropeCategory.MORAL_PANIC,
        tag="[DOGWHISTLE: Cultural Panic]",
        base_trope_strength=0.65,
        base_dehumanization=0.30,
        neighbour_terms=["agenda", "ideology", "brainwashing", "npc"],
    ),
    "groomer": DictionaryEntry(
        term="groomer",
        original_meaning="Child protection — adult manipulating a child",
        coopated_meaning="Accusation against minorities/progressives of moral corruption",
        trope_category=TropeCategory.MORAL_PANIC,
        tag="[DOGWHISTLE: Moral Panic Accusation]",
        base_trope_strength=0.80,
        base_dehumanization=0.75,
        neighbour_terms=["lgbtq", "trans", "children", "indoctrination"],
    ),
    "western civilization": DictionaryEntry(
        term="western civilization",
        original_meaning="Historical and cultural traditions of Western societies",
        coopated_meaning="Coded white cultural superiority",
        trope_category=TropeCategory.ETHNO_NATIONALISM,
        tag="[DOGWHISTLE: Race Essentialism]",
        base_trope_strength=0.65,
        base_dehumanization=0.25,
        neighbour_terms=["great replacement", "heritage", "white", "invasion"],
    ),
    "great replacement": DictionaryEntry(
        term="great replacement",
        original_meaning="N/A — originates in white nationalist theory",
        coopated_meaning="Conspiracy that white populations are being deliberately replaced",
        trope_category=TropeCategory.ETHNO_NATIONALISM,
        tag="[DOGWHISTLE: Race Panic]",
        base_trope_strength=0.95,
        base_dehumanization=0.70,
        neighbour_terms=["replacement", "invasion", "immigration", "white genocide"],
    ),
    "based": DictionaryEntry(
        term="based",
        original_meaning="Confident/authentic (from hip-hop culture)",
        coopated_meaning="Approval of alt-right or extremist views",
        trope_category=TropeCategory.IRONIC_EXTREMISM,
        tag="[DOGWHISTLE: Indoctrination]",
        base_trope_strength=0.60,
        base_dehumanization=0.20,
        irony_indicator=True,
        neighbour_terms=["redpilled", "blackpilled", "hitler", "natsoc"],
    ),
    "sheeple": DictionaryEntry(
        term="sheeple",
        original_meaning="N/A — portmanteau of sheep + people",
        coopated_meaning="Dehumanization of those who accept mainstream views",
        trope_category=TropeCategory.DEHUMANIZATION,
        tag="[DOGWHISTLE: Dehumanization]",
        base_trope_strength=0.70,
        base_dehumanization=0.80,
        neighbour_terms=["npc", "sheep", "brainwashed", "msm"],
    ),
}


# ── Data structures ─────────────────────────────────────────────────────────

@dataclass
class WCDSDetection:
    term: str
    severity_score: float          # 0–10
    label: CooptationLabel
    trope_category: TropeCategory
    original_meaning: str
    coopated_meaning: str
    tag: str
    flags: List[WCDSFlag]
    components: Dict[str, float]   # semantic_shift, trope_strength, spread, dehumanization
    counter_strategy: str
    excerpt: Optional[str] = None  # triggering text context


@dataclass
class WCDSResult:
    text_analyzed: str
    detections: List[WCDSDetection]
    overall_severity: float        # max severity across detections
    flags: List[WCDSFlag]
    esa_modifiers: List[str]
    znie_nprs_boost: float
    trope_categories: List[TropeCategory]
    summary: str


# ── Scoring engine ──────────────────────────────────────────────────────────

class WCDSEngine:
    """
    Word Co-optation Detection System engine.

    Usage::
        wcds = WCDSEngine()
        result = wcds.analyze(
            text="The globalists are pushing their clown world NPC agenda.",
            spread_intensity=0.7,  # optional — platform burst score 0-1
        )
        for d in result.detections:
            print(f"{d.term}: {d.severity_score:.1f} [{d.label.value}]")
            print(f"  Flags: {[f.value for f in d.flags]}")
    """

    # Severity score formula weights (adjustable)
    W_SEMANTIC_SHIFT    = 0.30
    W_TROPE_STRENGTH    = 0.30
    W_SPREAD_INTENSITY  = 0.20
    W_DEHUMANIZATION    = 0.20

    # Severity thresholds
    THRESHOLD_EMERGING  = 3.0
    THRESHOLD_ACTIVE    = 6.0
    THRESHOLD_HARDCORE  = 9.0

    def __init__(self, custom_dictionary: Optional[Dict[str, DictionaryEntry]] = None):
        self._dict = dict(WCDS_DICTIONARY)
        if custom_dictionary:
            self._dict.update(custom_dictionary)

    def analyze(
        self,
        text: str,
        spread_intensity: float = 0.0,   # 0–1 from burst detection
        context_window: int = 60,        # chars around hit for excerpt
    ) -> WCDSResult:
        text_lower = text.lower()
        detections: List[WCDSDetection] = []

        for term, entry in self._dict.items():
            if not self._term_present(term, text_lower):
                continue

            semantic_shift = self._semantic_shift(term, text_lower, entry)
            trope_strength = self._trope_strength(text_lower, entry)
            dehumanization = self._dehumanization_irony(text_lower, entry)
            excerpt        = self._excerpt(term, text, context_window)

            severity_raw = (
                self.W_SEMANTIC_SHIFT   * semantic_shift
                + self.W_TROPE_STRENGTH * trope_strength
                + self.W_SPREAD_INTENSITY * min(1.0, spread_intensity)
                + self.W_DEHUMANIZATION   * dehumanization
            )
            severity = round(min(10.0, severity_raw * 10.0), 2)
            label    = self._label(severity)
            flags    = self._flags(entry, spread_intensity, dehumanization)

            detections.append(WCDSDetection(
                term=term,
                severity_score=severity,
                label=label,
                trope_category=entry.trope_category,
                original_meaning=entry.original_meaning,
                coopated_meaning=entry.coopated_meaning,
                tag=entry.tag,
                flags=flags,
                components={
                    "semantic_shift":   round(semantic_shift, 3),
                    "trope_strength":   round(trope_strength, 3),
                    "spread_intensity": round(spread_intensity, 3),
                    "dehumanization":   round(dehumanization, 3),
                },
                counter_strategy=self._counter_strategy(entry),
                excerpt=excerpt,
            ))

        # Sort by severity descending
        detections.sort(key=lambda d: -d.severity_score)

        overall = max((d.severity_score for d in detections), default=0.0)
        all_flags = list({f for d in detections for f in d.flags})
        tropes    = list({d.trope_category for d in detections})
        esa       = self._esa_modifiers(detections)
        znie_boost = round(min(15.0, sum(d.severity_score for d in detections) * 1.2), 2)

        return WCDSResult(
            text_analyzed=text[:200],
            detections=detections,
            overall_severity=overall,
            flags=all_flags,
            esa_modifiers=esa,
            znie_nprs_boost=znie_boost,
            trope_categories=tropes,
            summary=(
                f"WCDS: {len(detections)} term(s) detected, "
                f"max severity {overall:.1f}/10. "
                f"Tropes: {[t.value for t in tropes]}. "
                f"ZNIE +{znie_boost}pts."
            ),
        )

    def add_term(self, entry: DictionaryEntry) -> None:
        """Register a new term into the running dictionary."""
        self._dict[entry.term.lower()] = entry

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _term_present(self, term: str, text_lower: str) -> bool:
        pattern = r'\b' + re.escape(term) + r'\b'
        return bool(re.search(pattern, text_lower))

    def _semantic_shift(self, term: str, text_lower: str, entry: DictionaryEntry) -> float:
        """
        Estimate semantic shift by checking neighbour term co-occurrence.
        High co-occurrence with known dogwhistle neighbours → high shift.
        """
        if not entry.neighbour_terms:
            return entry.base_trope_strength * 0.5  # fallback to prior
        hits = sum(1 for n in entry.neighbour_terms if n in text_lower)
        ratio = hits / len(entry.neighbour_terms)
        # Blend ratio with base prior
        return min(1.0, 0.5 * ratio + 0.5 * entry.base_trope_strength)

    def _trope_strength(self, text_lower: str, entry: DictionaryEntry) -> float:
        """Strength of tie to supremacist tropes — from dict prior + irony check."""
        base = entry.base_trope_strength
        # If irony indicators detected (lol, meme, kek) reduce strength slightly
        if entry.irony_indicator:
            irony_markers = ["lol", "lmao", "kek", "meme", "xd", "😂", "🤡"]
            if any(m in text_lower for m in irony_markers):
                base = min(1.0, base * 1.1)   # irony as cover actually boosts in WCDS
        return base

    def _dehumanization_irony(self, text_lower: str, entry: DictionaryEntry) -> float:
        """Check for explicit dehumanizing language near the term."""
        dehumanize_markers = [
            "subhuman", "vermin", "parasite", "infestation", "invasion",
            "replace", "replacement", "exterminate", "purge",
        ]
        irony_markers = ["lol", "lmao", "kek", "meme", "xd", "🤡", "honk"]
        d_hits = sum(1 for m in dehumanize_markers if m in text_lower)
        i_hits = sum(1 for m in irony_markers if m in text_lower)
        dehumanization = min(1.0, entry.base_dehumanization + d_hits * 0.10)
        # Irony veil: if both irony and dehumanization present, preserve full score
        if i_hits > 0 and dehumanization > 0.3:
            dehumanization = min(1.0, dehumanization * 1.15)
        return dehumanization

    def _excerpt(self, term: str, text: str, window: int) -> Optional[str]:
        idx = text.lower().find(term)
        if idx < 0:
            return None
        lo = max(0, idx - window)
        hi = min(len(text), idx + len(term) + window)
        return text[lo:hi]

    def _label(self, severity: float) -> CooptationLabel:
        if severity >= self.THRESHOLD_HARDCORE:
            return CooptationLabel.HARDCORE_DOGWHISTLE
        if severity >= self.THRESHOLD_ACTIVE:
            return CooptationLabel.ACTIVE_DOGWHISTLE
        if severity >= self.THRESHOLD_EMERGING:
            return CooptationLabel.EMERGING_DOGWHISTLE
        return CooptationLabel.UNCOOPOTED

    def _flags(
        self, entry: DictionaryEntry, spread: float, dehumanization: float
    ) -> List[WCDSFlag]:
        flags = [WCDSFlag.DOGWHISTLE]
        if entry.base_trope_strength >= 0.70:
            flags.append(WCDSFlag.TROPE_CORE)
        if entry.irony_indicator:
            flags.append(WCDSFlag.IRONY_VEIL)
        if spread >= 0.60:
            flags.append(WCDSFlag.SPREAD_BURST)
        if dehumanization >= 0.60:
            flags.append(WCDSFlag.HATE_SIGNAL)
        return flags

    def _counter_strategy(self, entry: DictionaryEntry) -> str:
        strategies = {
            TropeCategory.ANTISEMITIC_CONSPIRACY:
                f"Expose '{entry.term}' as coded antisemitic framing; provide economic context.",
            TropeCategory.ETHNO_NATIONALISM:
                f"Reframe '{entry.term}' in inclusive historical/cultural context.",
            TropeCategory.DEHUMANIZATION:
                f"Call out '{entry.term}' as dehumanizing; document the rhetorical pattern.",
            TropeCategory.IRONIC_EXTREMISM:
                f"Expose irony-as-cover for '{entry.term}'; trace to origin ideology.",
            TropeCategory.PSEUDO_INTELLECTUALISM:
                f"Refute '{entry.term}' with peer-reviewed scientific consensus.",
            TropeCategory.VICTIMHOOD_NARRATIVE:
                f"Contextualize '{entry.term}' — distinguish legitimate vs. bad-faith use.",
            TropeCategory.MORAL_PANIC:
                f"Dismantle '{entry.term}' panic narrative with statistical evidence.",
            TropeCategory.GENDERED_RESENTMENT:
                f"Expose '{entry.term}' as gender role prescription in extremist framing.",
        }
        return strategies.get(
            entry.trope_category,
            f"Expose '{entry.term}' co-optation with context and counter-framing."
        )

    def _esa_modifiers(self, detections: List[WCDSDetection]) -> List[str]:
        esa = set()
        for d in detections:
            if d.severity_score >= 6.0:
                esa.add("hate_speech")
            if WCDSFlag.SPREAD_BURST in d.flags:
                esa.add("manufactured_consensus")
            if WCDSFlag.IRONY_VEIL in d.flags:
                esa.add("information_warfare")
            if d.trope_category == TropeCategory.ANTISEMITIC_CONSPIRACY:
                esa.add("antisemitic_framing")
            if WCDSFlag.HATE_SIGNAL in d.flags:
                esa.add("dehumanization")
        return list(esa)


# ── Burst detection helper ───────────────────────────────────────────────────

def detect_burst(
    post_counts: List[int],
    z_threshold: float = 2.5,
) -> Tuple[bool, float]:
    """
    Detect coordinated term usage spike via Z-score.

    Args:
        post_counts: time-series of post counts per period (e.g., hourly)
        z_threshold: Z-score above which to flag as burst

    Returns:
        (is_burst, max_z_score)
    """
    if len(post_counts) < 3:
        return False, 0.0
    import statistics
    mu    = statistics.mean(post_counts)
    sigma = statistics.stdev(post_counts) or 1.0
    z_scores = [(x - mu) / sigma for x in post_counts]
    max_z = max(z_scores)
    return max_z >= z_threshold, round(max_z, 3)
