"""
Narrative Truth Scoring System (NTS) v1.0
Layer 2 Intelligence — Stack AB: ESE → IAL → DWI → NTS → CFE → ESA → GPE

Spec source: MODULE_REGISTRY.md M-180, veritlogicaddon1.md

Core classes:
  NPRSSystem           — Narrative Propaganda Risk Score v3.1
  GaslightIndex        — 0-10 gaslighting detection (extends FallaxCore F11)
  PolitigonDriftTracker — tracks ideology/narrative drift over time (extends IJD)
  TruthAxisAugmentationEngine — multi-source truth confidence scoring
  MultiSourceValidator — cross-validates claims across source tiers
  AlgorithmicBiasMitigator — detects and corrects platform algorithmic bias
  AdversarialResilienceEngine — assesses resilience to info manipulation

Cross-hooks: M-062 DME, M-011 geo_pol, M-012 psych_module, M-179 ESA, M-181 CFE
ZNIE: NPRS > 7.0 → Entropy boost +0.3; Gaslight > 7.0 → NPRS Manipulation +0.3
"""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class NarrativeRisk(str, Enum):
    LOW        = "Low Risk"
    MODERATE   = "Moderate Risk"
    HIGH       = "High Risk"
    PROPAGANDA = "Active Propaganda"


class SourceTier(str, Enum):
    PRIMARY   = "Primary (FOIA/official)"
    SECONDARY = "Secondary (journalism)"
    TERTIARY  = "Tertiary (analysis)"
    HEARSAY   = "Hearsay"


class DriftDirection(str, Enum):
    STABLE       = "Stable"
    DRIFTING_LEFT  = "Drifting Left"
    DRIFTING_RIGHT = "Drifting Right"
    POLARIZING   = "Polarizing"
    RADICALIZING = "Radicalizing"


# ---------------------------------------------------------------------------
# NPRS System — Narrative Propaganda Risk Score v3.1
# ---------------------------------------------------------------------------

@dataclass
class NPRSInput:
    """Input for NPRS analysis of a text/narrative."""
    text: str
    source_tier: SourceTier = SourceTier.SECONDARY
    repetition_factor: float = 1.0    # 1.0 = unique, >1 = repeated narrative
    emotional_intensity: float = 0.5  # 0-1
    contradiction_count: int = 0      # # of internal contradictions
    source_diversity: float = 0.5     # 0-1 (how many independent sources)
    attribution_clarity: float = 0.5  # 0-1 (how clear are sources cited)
    manipulation_cues: int = 0        # # of detected manipulation signals
    entropy_index: float = 0.0        # from ZNIE entropy bridge
    # NPRS v4.0 axes (NPRS.md §II.A)
    physical_plausibility: float = 1.0  # 0-1 (1 = fully consistent with physics/nature)
    scientific_evidence: float = 1.0    # 0-1 (1 = strong data integrity / empirical support)


@dataclass
class NPRSResult:
    nprs_score: float           # 0-10 (higher = more propaganda risk)
    risk_band: NarrativeRisk
    component_scores: Dict[str, float]
    active_flags: List[str]
    znie_entropy_boost: float
    esa_modifier: float         # ESA transparency penalty

    @property
    def is_high_risk(self) -> bool:
        return self.nprs_score >= 7.0


class NPRSSystem:
    """
    Narrative Propaganda Risk Score v4.0.

    7-component formula (NPRS.md §II.A — v4.0):
      NPRS = (phys_implaus×0.12 + sci_absence×0.13 + rep×0.15
              + emot×0.17 + cont×0.13 + src_opacity×0.12 + manip×0.18) × 10

    New axes:
      physical_plausibility  → phys_implaus = 1 - inp.physical_plausibility
      scientific_evidence    → sci_absence  = 1 - inp.scientific_evidence

    Source tier penalty and ZNIE entropy amplifier applied on top.
    """

    TIER_WEIGHT: Dict[SourceTier, float] = {
        SourceTier.PRIMARY:   0.10,
        SourceTier.SECONDARY: 0.30,
        SourceTier.TERTIARY:  0.55,
        SourceTier.HEARSAY:   0.85,
    }

    # Axis labels for Section II report format
    AXIS_LABELS = [
        ("Physical Plausibility", "Laws of nature, physics"),
        ("Scientific Evidence",   "Data integrity"),
        ("Suppression Detection", "Redactions, source opacity"),
        ("Contradiction Pattern", "Self-inconsistency"),
        ("Manipulation Cues",     "Grooming, deflection"),
        ("Emotional Grooming",    "Outrage bait, cultic terms"),
    ]

    def analyze(self, inp: NPRSInput) -> NPRSResult:
        # --- normalize all 7 components to 0-1 risk scale ---
        phys_implaus = max(0.0, min(1.0, 1.0 - inp.physical_plausibility))
        sci_absence  = max(0.0, min(1.0, 1.0 - inp.scientific_evidence))
        rep          = max(0.0, min(1.0, (inp.repetition_factor - 1.0) / 5.0))
        emot         = inp.emotional_intensity
        cont         = min(1.0, inp.contradiction_count / 10.0)
        src_opacity  = 1.0 - (inp.attribution_clarity * inp.source_diversity)
        manip        = min(1.0, inp.manipulation_cues / 10.0)
        tier_penalty = self.TIER_WEIGHT[inp.source_tier]

        raw_score = (
            phys_implaus * 0.12 +
            sci_absence  * 0.13 +
            rep          * 0.15 +
            emot         * 0.17 +
            cont         * 0.13 +
            src_opacity  * 0.12 +
            manip        * 0.18
        )

        # Source tier penalty
        raw_score = min(1.0, raw_score + tier_penalty * 0.15)

        # ZNIE entropy amplifier
        raw_score = min(1.0, raw_score + inp.entropy_index * 0.1)

        nprs = raw_score * 10.0

        if nprs < 3.0:
            band = NarrativeRisk.LOW
        elif nprs < 5.5:
            band = NarrativeRisk.MODERATE
        elif nprs < 7.0:
            band = NarrativeRisk.HIGH
        else:
            band = NarrativeRisk.PROPAGANDA

        # --- Risk flags (NPRS.md §II.A + §II.B) ---
        flags: List[str] = []
        if rep > 0.5:
            flags.append("NARRATIVE_REPETITION")
        if emot > 0.7:
            flags.append("EMOTIONAL_MANIPULATION")
        if cont > 0.3:
            flags.append("INTERNAL_CONTRADICTION")
        if manip > 0.4:
            flags.append("MANIPULATION_CUES")
        if tier_penalty > 0.50:
            flags.append("UNVERIFIED_SOURCE")
        if phys_implaus > 0.6:
            flags.append("PHYSICAL_IMPLAUSIBILITY")
        if sci_absence > 0.6:
            flags.append("SCIENTIFIC_EVIDENCE_ABSENT")
        # Section II.B risk tags
        if emot > 0.7 and manip > 0.4:
            flags.append("GASLIGHTING_DETECTED")
        if manip > 0.5 and cont > 0.5:
            flags.append("RED_HERRING_WHATABOUTISM")
        if rep > 0.5 and cont > 0.3:
            flags.append("NARRATIVE_ANCHORED_CONTRADICTION")

        znie_boost = 0.3 if nprs >= 7.0 else 0.1 if nprs >= 5.5 else 0.0
        esa_mod = -min(20.0, raw_score * 20.0)

        # Mean entropy score = mean of the 6 NPRS.md axes (excl. repetition/tier)
        mean_entropy = (phys_implaus + sci_absence + src_opacity + cont + manip + emot) / 6.0

        return NPRSResult(
            nprs_score=nprs,
            risk_band=band,
            component_scores={
                "physical_plausibility": phys_implaus,
                "scientific_evidence":   sci_absence,
                "repetition":            rep,
                "emotion":               emot,
                "contradiction":         cont,
                "source_opacity":        src_opacity,
                "manipulation":          manip,
                "tier_penalty":          tier_penalty,
                "mean_entropy":          round(mean_entropy, 4),
            },
            active_flags=flags,
            znie_entropy_boost=znie_boost,
            esa_modifier=esa_mod,
        )

    def format_report(self, inp: NPRSInput, result: NPRSResult, narrative_label: str = "") -> str:
        """Render NPRS text report matching NPRS.md §II format."""
        cs = result.component_scores
        label = narrative_label or inp.text[:80].replace("\n", " ")
        lines = [
            "╔══ NPRS™ NARRATIVE REPORT ═══════════════════════════════════════",
            f'║  Narrative   : "{label}"',
            f"║  Entropy Idx : {cs['mean_entropy']:.4f} / 1.00",
            f"║  Final Rating: {result.risk_band.value}  ({result.nprs_score:.2f} / 10.00)",
            "╠══ II.A AXIAL SCORING ════════════════════════════════════════════",
            f"║  {'Axis':<28} {'Desc':<30} {'Score':>6}",
            "║  " + "─" * 68,
        ]
        axis_data = [
            ("Physical Plausibility", "Laws of nature, physics",     cs["physical_plausibility"]),
            ("Scientific Evidence",   "Data integrity",              cs["scientific_evidence"]),
            ("Suppression Detection", "Redactions, source opacity",  cs["source_opacity"]),
            ("Contradiction Pattern", "Self-inconsistency",          cs["contradiction"]),
            ("Manipulation Cues",     "Grooming, deflection",        cs["manipulation"]),
            ("Emotional Grooming",    "Outrage bait, cultic terms",  cs["emotion"]),
        ]
        for axis, desc, score in axis_data:
            lines.append(f"║  {axis:<28} {desc:<30} {score:>6.4f}")
        lines += [
            "║  " + "─" * 68,
            f"║  {'Mean Entropy Score':<28} {'':30} {cs['mean_entropy']:>6.4f}",
            "╠══ II.B RISK TAGS ════════════════════════════════════════════════",
        ]
        tag_map = {
            "GASLIGHTING_DETECTED":            "☑ Gaslighting Detected",
            "RED_HERRING_WHATABOUTISM":         "☑ Red Herring / Whataboutism",
            "NARRATIVE_ANCHORED_CONTRADICTION": "☑ Narrative Anchored / Contradiction Flagged",
        }
        for key, label_str in tag_map.items():
            prefix = "☑" if key in result.active_flags else "☐"
            lines.append(f"║  {prefix} {label_str[2:].strip()}")
        other_flags = [f for f in result.active_flags if f not in tag_map]
        if other_flags:
            lines.append(f"║  Additional: {', '.join(other_flags)}")
        lines.append("╚══════════════════════════════════════════════════════════════════")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Gaslight Index
# ---------------------------------------------------------------------------

@dataclass
class GaslightIndicator:
    """Single observed gaslighting instance."""
    category: str    # "reality_denial" / "memory_manipulation" / "perception_distortion"
                     # / "emotional_invalidation" / "projection" / "triangulation"
    intensity: float  # 0-10
    corroboration_count: int   # # of independent sources confirming the gaslighting


@dataclass
class GaslightIndexResult:
    gaslight_score: float      # 0-10
    gaslight_band: str         # "Low" / "Moderate" / "Confirmed"
    dominant_category: Optional[str]
    confidence: float          # Wilson CI center
    flags: List[str]
    znie_nprs_boost: float     # NPRS Manipulation Cues delta


class GaslightIndex:
    """
    Gaslight Index — 0-10 aggregate gaslighting detection.
    Extends FallaxCore F11 with multi-indicator accumulation.

    score = mean(intensity × log1p(corroboration)) per indicator, capped at 10
    """

    CATEGORY_WEIGHTS = {
        "reality_denial":       1.3,
        "memory_manipulation":  1.2,
        "perception_distortion": 1.1,
        "emotional_invalidation": 0.9,
        "projection":           0.8,
        "triangulation":        0.7,
    }

    def compute(self, indicators: List[GaslightIndicator]) -> GaslightIndexResult:
        if not indicators:
            return GaslightIndexResult(
                gaslight_score=0.0, gaslight_band="Low",
                dominant_category=None, confidence=0.0,
                flags=[], znie_nprs_boost=0.0,
            )

        weighted_scores = []
        for ind in indicators:
            w = self.CATEGORY_WEIGHTS.get(ind.category, 1.0)
            ws = ind.intensity * w * math.log1p(ind.corroboration_count + 1)
            weighted_scores.append((ind.category, ws))

        raw = sum(s for _, s in weighted_scores) / len(weighted_scores)
        score = min(10.0, raw)

        if score < 3.0:
            band = "Low"
        elif score < 7.0:
            band = "Moderate"
        else:
            band = "Confirmed"

        # Dominant category
        cat_totals: Dict[str, float] = {}
        for cat, ws in weighted_scores:
            cat_totals[cat] = cat_totals.get(cat, 0) + ws
        dominant = max(cat_totals, key=cat_totals.__getitem__) if cat_totals else None

        # Wilson CI for confidence (n = corroboration count)
        n = sum(i.corroboration_count for i in indicators)
        p = score / 10.0
        z = 1.96
        if n > 0:
            center = (p + z**2 / (2 * n)) / (1 + z**2 / n)
        else:
            center = p

        flags: List[str] = []
        if score >= 7.0:
            flags.append("GASLIGHTING_CONFIRMED")
        if dominant == "reality_denial" and score >= 5.0:
            flags.append("REALITY_DENIAL_DOMINANT")

        return GaslightIndexResult(
            gaslight_score=score,
            gaslight_band=band,
            dominant_category=dominant,
            confidence=center,
            flags=flags,
            znie_nprs_boost=0.3 if score >= 7.0 else 0.1 if score >= 4.0 else 0.0,
        )


# ---------------------------------------------------------------------------
# Politigon Drift Tracker
# ---------------------------------------------------------------------------

@dataclass
class DriftPoint:
    period: str
    ideology_score: float     # -1 (far-left) to +1 (far-right)
    narrative_score: float    # 0-10 (NPRS)
    trust_score: float        # 0-10


@dataclass
class DriftTrack:
    entity_id: str
    history: List[DriftPoint] = field(default_factory=list)

    def add(self, point: DriftPoint) -> None:
        self.history.append(point)

    @property
    def ideology_drift_velocity(self) -> float:
        """Mean per-period change in ideology score."""
        if len(self.history) < 2:
            return 0.0
        deltas = [
            self.history[i].ideology_score - self.history[i-1].ideology_score
            for i in range(1, len(self.history))
        ]
        return sum(deltas) / len(deltas)

    @property
    def current_direction(self) -> DriftDirection:
        v = self.ideology_drift_velocity
        if abs(v) < 0.02:
            return DriftDirection.STABLE
        if v < -0.05:
            return DriftDirection.DRIFTING_LEFT
        if v > 0.05:
            return DriftDirection.DRIFTING_RIGHT
        if abs(v) > 0.10:
            return DriftDirection.RADICALIZING
        return DriftDirection.POLARIZING

    @property
    def narrative_risk_trend(self) -> float:
        """Mean NPRS score over last 3 periods."""
        recent = self.history[-3:]
        return sum(p.narrative_score for p in recent) / len(recent) if recent else 0.0


class PolitigonDriftTracker:
    """
    Tracks ideology and narrative drift over time for a set of entities.
    Feeds PolitigonCard drift radar.
    """

    def __init__(self) -> None:
        self._tracks: Dict[str, DriftTrack] = {}

    def track(self, entity_id: str, point: DriftPoint) -> None:
        if entity_id not in self._tracks:
            self._tracks[entity_id] = DriftTrack(entity_id=entity_id)
        self._tracks[entity_id].add(point)

    def get_track(self, entity_id: str) -> Optional[DriftTrack]:
        return self._tracks.get(entity_id)

    def rank_by_drift(self) -> List[Tuple[str, float]]:
        """Returns (entity_id, |drift_velocity|) sorted descending."""
        return sorted(
            [(eid, abs(t.ideology_drift_velocity)) for eid, t in self._tracks.items()],
            key=lambda x: x[1], reverse=True,
        )

    def high_risk_entities(self, nprs_threshold: float = 6.0) -> List[str]:
        return [
            eid for eid, t in self._tracks.items()
            if t.narrative_risk_trend >= nprs_threshold
        ]


# ---------------------------------------------------------------------------
# Truth Axis Augmentation Engine
# ---------------------------------------------------------------------------

@dataclass
class ClaimEvaluation:
    claim_id: str
    sources_supporting: int
    sources_contradicting: int
    primary_source_fraction: float   # 0-1
    recency_score: float             # 0-1 (1 = very recent, 0 = old)
    expert_consensus: float          # 0-1


@dataclass
class TruthConfidence:
    claim_id: str
    confidence: float       # 0-1
    reliability_tier: str   # "Verified" / "Probable" / "Uncertain" / "Contested"
    wilson_lower: float
    wilson_upper: float


class TruthAxisAugmentationEngine:
    """
    Multi-source truth confidence scoring.
    confidence = (sup / (sup + contra + 1)) * primary_weight * recency * consensus
    Wilson 95% CI on the supporting fraction.
    """

    def evaluate(self, claim: ClaimEvaluation) -> TruthConfidence:
        total = claim.sources_supporting + claim.sources_contradicting + 1
        base  = claim.sources_supporting / total

        confidence = (
            base * 0.40 +
            claim.primary_source_fraction * 0.30 +
            claim.recency_score * 0.15 +
            claim.expert_consensus * 0.15
        )

        if confidence >= 0.80:
            tier = "Verified"
        elif confidence >= 0.60:
            tier = "Probable"
        elif confidence >= 0.40:
            tier = "Uncertain"
        else:
            tier = "Contested"

        # Wilson CI
        n = total - 1
        p = base
        z = 1.96
        if n > 0:
            center = (p + z**2/(2*n)) / (1 + z**2/n)
            margin = z * math.sqrt(p*(1-p)/n + z**2/(4*n**2)) / (1 + z**2/n)
        else:
            center = p
            margin = 0.5

        return TruthConfidence(
            claim_id=claim.claim_id,
            confidence=confidence,
            reliability_tier=tier,
            wilson_lower=max(0.0, center - margin),
            wilson_upper=min(1.0, center + margin),
        )


# ---------------------------------------------------------------------------
# Multi-Source Validator
# ---------------------------------------------------------------------------

class MultiSourceValidator:
    """Cross-validates claims across source tiers. Builds consensus matrix."""

    def validate(
        self,
        claim_evaluations: List[ClaimEvaluation],
    ) -> Dict[str, TruthConfidence]:
        engine = TruthAxisAugmentationEngine()
        return {ev.claim_id: engine.evaluate(ev) for ev in claim_evaluations}

    def consensus_score(self, validations: Dict[str, TruthConfidence]) -> float:
        if not validations:
            return 0.0
        return sum(v.confidence for v in validations.values()) / len(validations)


# ---------------------------------------------------------------------------
# Algorithmic Bias Mitigator
# ---------------------------------------------------------------------------

@dataclass
class PlatformBiasReport:
    platform: str
    amplification_bias: float    # -1 (left-biased) to +1 (right-biased)
    suppression_pattern: str     # "None" / "Progressive" / "Conservative" / "Dissident"
    echo_chamber_score: float    # 0-1
    ad_revenue_alignment: float  # -1 to +1 (alignment with political donors)
    recommendation_skew: float   # -1 to +1


class AlgorithmicBiasMitigator:
    """Detects and scores platform algorithmic bias."""

    def analyze(
        self,
        platform: str,
        content_samples: List[Dict],    # each: {ideology: float(-1,1), reach: int, suppressed: bool}
    ) -> PlatformBiasReport:
        if not content_samples:
            return PlatformBiasReport(
                platform=platform, amplification_bias=0.0, suppression_pattern="None",
                echo_chamber_score=0.0, ad_revenue_alignment=0.0, recommendation_skew=0.0,
            )

        # Mean ideology of amplified (non-suppressed) content
        amplified = [s for s in content_samples if not s.get("suppressed", False)]
        suppressed = [s for s in content_samples if s.get("suppressed", False)]

        amp_mean = (
            sum(s["ideology"] * s.get("reach", 1) for s in amplified) /
            max(sum(s.get("reach", 1) for s in amplified), 1)
        ) if amplified else 0.0

        sup_mean = (
            sum(s["ideology"] for s in suppressed) / len(suppressed)
        ) if suppressed else 0.0

        bias = amp_mean  # positive = right-amplifying
        skew = -sup_mean  # positive = left-suppressing → right-skewing

        if abs(sup_mean) < 0.1:
            pattern = "None"
        elif sup_mean < 0:
            pattern = "Conservative"
        else:
            pattern = "Progressive"

        # Echo chamber: stdev of ideology among amplified content
        if len(amplified) > 1:
            ideologies = [s["ideology"] for s in amplified]
            std = statistics.stdev(ideologies)
            echo = max(0.0, 1.0 - std)
        else:
            echo = 1.0

        return PlatformBiasReport(
            platform=platform,
            amplification_bias=bias,
            suppression_pattern=pattern,
            echo_chamber_score=echo,
            ad_revenue_alignment=bias * 0.7,  # proxy
            recommendation_skew=skew,
        )


# ---------------------------------------------------------------------------
# Adversarial Resilience Engine
# ---------------------------------------------------------------------------

@dataclass
class ResilienceReport:
    entity_id: str
    resilience_score: float    # 0-10 (higher = more resilient to manipulation)
    vulnerability_profile: Dict[str, float]   # attack_vector → vulnerability 0-1
    recommended_mitigations: List[str]


class AdversarialResilienceEngine:
    """
    Assesses how resilient an information environment is to manipulation.
    resilience = 10 - mean(vulnerabilities) * 10
    """

    ATTACK_VECTORS = [
        "social_engineering", "source_flooding", "narrative_substitution",
        "authority_spoofing", "emotional_priming", "echo_chamber_seeding",
        "timing_manipulation", "cross_platform_coordination",
    ]

    def assess(
        self,
        entity_id: str,
        media_trust: float = 0.5,        # 0-1
        source_diversity: float = 0.5,   # 0-1
        critical_thinking_adoption: float = 0.5,  # 0-1 (population fraction)
        counter_narrative_strength: float = 0.5,  # 0-1
    ) -> ResilienceReport:
        # Vulnerability per vector (simplified)
        vulnerabilities = {
            "social_engineering":      (1 - critical_thinking_adoption),
            "source_flooding":         (1 - source_diversity),
            "narrative_substitution":  (1 - counter_narrative_strength),
            "authority_spoofing":      (1 - media_trust) * 0.8,
            "emotional_priming":       (1 - critical_thinking_adoption) * 0.9,
            "echo_chamber_seeding":    (1 - source_diversity) * 0.9,
            "timing_manipulation":     0.5,   # constant baseline
            "cross_platform_coordination": (1 - media_trust) * 0.7,
        }

        resilience = 10.0 - sum(vulnerabilities.values()) / len(vulnerabilities) * 10.0

        mitigations: List[str] = []
        for vec, vuln in vulnerabilities.items():
            if vuln > 0.6:
                mitigations.append(f"Address high vulnerability: {vec.replace('_', ' ')}")

        return ResilienceReport(
            entity_id=entity_id,
            resilience_score=max(0.0, min(10.0, resilience)),
            vulnerability_profile=vulnerabilities,
            recommended_mitigations=mitigations,
        )


# ---------------------------------------------------------------------------
# Narrative Risk Composite — master output
# ---------------------------------------------------------------------------

@dataclass
class NarrativeRiskComposite:
    entity_id: str
    nprs: NPRSResult
    gaslight: GaslightIndexResult
    truth_consensus: float
    resilience: ResilienceReport
    composite_risk: float      # 0-10
    risk_label: NarrativeRisk


class NarrativeTruthSystem:
    """
    NTS master orchestrator — Stack AB NTS stage.
    Coordinates NPRS, GaslightIndex, Drift Tracker, and resilience scoring.
    """

    def __init__(self) -> None:
        self.nprs_system    = NPRSSystem()
        self.gaslight_index = GaslightIndex()
        self.drift_tracker  = PolitigonDriftTracker()
        self.validator      = MultiSourceValidator()
        self.bias_mitigator = AlgorithmicBiasMitigator()
        self.resilience_engine = AdversarialResilienceEngine()

    def analyze(
        self,
        entity_id: str,
        nprs_input: NPRSInput,
        gaslight_indicators: Optional[List[GaslightIndicator]] = None,
        claim_evaluations: Optional[List[ClaimEvaluation]] = None,
        media_trust: float = 0.5,
        source_diversity: float = 0.5,
    ) -> NarrativeRiskComposite:
        nprs_r    = self.nprs_system.analyze(nprs_input)
        gaslight_r = self.gaslight_index.compute(gaslight_indicators or [])

        validations = self.validator.validate(claim_evaluations or [])
        truth_cons  = self.validator.consensus_score(validations)

        resilience = self.resilience_engine.assess(
            entity_id, media_trust, source_diversity
        )

        composite = (
            nprs_r.nprs_score * 0.40 +
            gaslight_r.gaslight_score * 0.30 +
            (1 - truth_cons) * 10.0 * 0.20 +
            (10 - resilience.resilience_score) * 0.10
        )
        composite = max(0.0, min(10.0, composite))

        if composite < 3.5:
            risk_label = NarrativeRisk.LOW
        elif composite < 5.5:
            risk_label = NarrativeRisk.MODERATE
        elif composite < 7.5:
            risk_label = NarrativeRisk.HIGH
        else:
            risk_label = NarrativeRisk.PROPAGANDA

        return NarrativeRiskComposite(
            entity_id=entity_id,
            nprs=nprs_r,
            gaslight=gaslight_r,
            truth_consensus=truth_cons,
            resilience=resilience,
            composite_risk=composite,
            risk_label=risk_label,
        )


def create_narrative_truth_system() -> NarrativeTruthSystem:
    return NarrativeTruthSystem()


# ---------------------------------------------------------------------------
# Combined ESA + NPRS + Politigon Report (NPRS.md §IV)
# ---------------------------------------------------------------------------

class CombinedReportRenderer:
    """
    Renders Section IV Combined Report — synthesises ESA, NPRS, and Politigon
    findings into a single archetype profile with cross-mode findings.

    Accepts any combination of the three result objects; missing modes are noted.

    Usage::
        renderer = CombinedReportRenderer()
        report = renderer.render(
            subject="Jane Smith",
            role="Senator",
            esa_result=esa100_result,       # ESA100Result (esa.py)
            nprs_result=nprs_result,        # NPRSResult
            nprs_input=nprs_input,          # NPRSInput (for score display)
            politigon_card=card,            # PolitigonCard
        )
        print(report.text)
    """

    @dataclass
    class CombinedResult:
        subject: str
        combined_archetype: str
        consistency_note: str   # max 50 words
        contradictions: str     # max 50 words
        legacy_forecast: str    # max 50 words
        text: str

    def render(
        self,
        subject: str,
        role: str = "",
        esa_result=None,         # ESA100Result from esa.py
        nprs_result: Optional[NPRSResult] = None,
        nprs_input: Optional[NPRSInput] = None,
        politigon_card=None,     # PolitigonCard from corruption_engine.py
    ) -> "CombinedReportRenderer.CombinedResult":

        # ── Collect mode summaries ────────────────────────────────────────────
        esa_line   = "—"
        nprs_line  = "—"
        pol_line   = "—"
        esa_score_f  = None
        nprs_score_f = None
        pol_score_f  = None

        if esa_result is not None:
            esa_score_f = getattr(esa_result, "final_score", None)
            esa_band    = getattr(esa_result, "classification_band", "—")
            esa_line    = f"{esa_score_f:.2f} / 100" if esa_score_f is not None else "—"
            esa_label   = esa_band
        else:
            esa_label   = "N/A"

        if nprs_result is not None:
            nprs_score_f = nprs_result.nprs_score
            nprs_line    = f"{nprs_score_f:.2f} / 10.00"
            nprs_label   = nprs_result.risk_band.value
        else:
            nprs_label   = "N/A"

        if politigon_card is not None:
            pol_score_f = getattr(politigon_card, "composite_corruption", None)
            pol_line    = f"{pol_score_f:.2f} / 10.00" if pol_score_f is not None else "—"
            pol_label   = politigon_card._class_band() if hasattr(politigon_card, "_class_band") else "—"
        else:
            pol_label   = "N/A"

        # ── Combined archetype determination ──────────────────────────────────
        archetype = self._derive_archetype(
            esa_score_f, nprs_score_f, pol_score_f,
            esa_label, nprs_label, pol_label,
        )

        # ── Cross-mode analysis (max 50 words each) ───────────────────────────
        consistency = self._consistency_note(esa_score_f, nprs_score_f, pol_score_f)
        contras     = self._contradiction_note(nprs_result, esa_result, politigon_card)
        legacy      = self._legacy_forecast(esa_score_f, nprs_score_f, pol_score_f)

        # ── Render text ───────────────────────────────────────────────────────
        lines = [
            "╔══ COMBINED REPORT: ESA + NPRS + POLITIGON™ (§IV) ══════════════",
            f"║  Subject          : {subject}",
            f"║  Role             : {role or 'Unspecified'}",
            f"║  Combined Archetype: {archetype}",
            "╠══ IV.A OVERVIEW ═════════════════════════════════════════════════",
            f"║  {'Mode':<12} {'Score':<18} {'Band / Label'}",
            "║  " + "─" * 55,
            f"║  {'ESA-100+':<12} {esa_line:<18} {esa_label}",
            f"║  {'NPRS':<12} {nprs_line:<18} {nprs_label}",
            f"║  {'Politigon':<12} {pol_line:<18} {pol_label}",
            "╠══ IV.B CROSS-MODE FINDINGS ══════════════════════════════════════",
            f"║  Consistency   : {consistency}",
            f"║  Contradictions: {contras}",
            f"║  Legacy Forecast: {legacy}",
            "╚══════════════════════════════════════════════════════════════════",
        ]
        text = "\n".join(lines)

        return CombinedReportRenderer.CombinedResult(
            subject=subject,
            combined_archetype=archetype,
            consistency_note=consistency,
            contradictions=contras,
            legacy_forecast=legacy,
            text=text,
        )

    def _derive_archetype(
        self,
        esa: Optional[float], nprs: Optional[float], pol: Optional[float],
        esa_label: str, nprs_label: str, pol_label: str,
    ) -> str:
        """Derive combined archetype string from available mode scores."""
        signals = []
        if esa is not None:
            if esa >= 80:   signals.append("Ethical")
            elif esa >= 50: signals.append("Mixed-Ethical")
            else:           signals.append("Unethical")
        if nprs is not None:
            if nprs <= 3.5: signals.append("High-Credibility")
            elif nprs <= 6: signals.append("Moderate-Risk")
            else:           signals.append("Propaganda-Vector")
        if pol is not None:
            if pol <= 3.0:  signals.append("Institutional Servant")
            elif pol <= 6.0: signals.append("Reformist Dual-Mode")
            else:           signals.append("Capture Agent")
        if not signals:
            return "Insufficient Data"
        return " / ".join(dict.fromkeys(signals))  # deduplicated

    def _consistency_note(
        self, esa: Optional[float], nprs: Optional[float], pol: Optional[float]
    ) -> str:
        parts = []
        if esa is not None and pol is not None:
            if (esa >= 60) == (pol <= 4.0):
                parts.append("ESA and Politigon scores are directionally consistent.")
            else:
                parts.append("ESA and Politigon diverge — ethical claims vs. political behaviour differ.")
        if nprs is not None:
            if nprs < 4.0:
                parts.append("Narrative integrity is high.")
            elif nprs > 7.0:
                parts.append("Narrative shows active propaganda markers.")
        return " ".join(parts)[:300] or "Insufficient data for consistency analysis."

    def _contradiction_note(self, nprs_result, esa_result, pol_card) -> str:
        flags = []
        if nprs_result and "GASLIGHTING_DETECTED" in nprs_result.active_flags:
            flags.append("Gaslighting detected in narrative.")
        if nprs_result and "NARRATIVE_ANCHORED_CONTRADICTION" in nprs_result.active_flags:
            flags.append("Narrative anchored but internally contradictory.")
        if esa_result and getattr(esa_result, "contradiction_summary", []):
            flags.append(f"ESA CDF-9: {esa_result.contradiction_summary[0]}.")
        if pol_card and getattr(pol_card, "warnings", []):
            flags.append(f"Politigon: {pol_card.warnings[0]}.")
        return " ".join(flags)[:300] or "No significant cross-mode contradictions detected."

    def _legacy_forecast(
        self, esa: Optional[float], nprs: Optional[float], pol: Optional[float]
    ) -> str:
        if esa is None and nprs is None and pol is None:
            return "Insufficient data."
        risk_count = sum([
            (nprs or 0) > 7.0,
            (pol or 0) > 6.5,
            (esa or 50) < 30,
        ])
        if risk_count == 0:
            return "Trend indicates durable ethical standing; low systemic risk to legacy."
        if risk_count == 1:
            return "Mixed signals; legacy contingent on resolution of flagged dimension."
        if risk_count == 2:
            return "Two high-risk dimensions converge; legacy likely defined by damage mitigation."
        return "All three modes flag systemic risk; legacy trajectory is strongly negative without structural change."

    def render_from_pipeline_dicts(
        self,
        subject: str,
        role: str = "",
        nts_dict: Optional[dict] = None,
        esa_dict: Optional[dict] = None,
        polnet_dict: Optional[dict] = None,
        rel_ethics_dict: Optional[dict] = None,
    ) -> "CombinedReportRenderer.CombinedResult":
        """
        Pipeline-friendly entry point.  Takes the result dicts as stored by
        the _run_stack_* methods and synthesises a Section IV report.

        nts_dict    : results["nts"]    — keys: nprs, risk_band, active_flags, axial
        esa_dict    : results["esa"]    — keys: v40_score, v40_band, v40_archetype
        polnet_dict : results["polnet"] — keys: ideology_score, igm_coherence, igm_polarization
        rel_ethics_dict: results["crpi"] — keys: rel_ethics_modifier (optional)
        """
        nts    = nts_dict    or {}
        esa    = esa_dict    or {}
        pol    = polnet_dict or {}
        rel    = rel_ethics_dict or {}

        # Build lightweight proxy objects so existing render() logic reuses cleanly
        class _ESAProxy:
            final_score          = esa.get("v40_score")
            classification_band  = esa.get("v40_band", "—")
            archetype            = esa.get("v40_archetype", "—")
            contradiction_summary: list = []

        class _NPRSProxy:
            nprs_score   = nts.get("nprs")
            active_flags = nts.get("active_flags", [])
            class risk_band:
                value = nts.get("risk_band", "—")

        class _PolProxy:
            composite_corruption = pol.get("ideology_score")
            warnings: list = []
            def _class_band(self):
                s = pol.get("ideology_score") or 0
                if s <= 3.0:   return "Institutional Servant"
                if s <= 6.0:   return "Reformist Dual-Mode"
                return "Capture Agent"

        esa_proxy  = _ESAProxy()  if esa  else None
        nprs_proxy = _NPRSProxy() if nts  else None
        pol_proxy  = _PolProxy()  if pol  else None

        result = self.render(
            subject=subject,
            role=role,
            esa_result=esa_proxy,
            nprs_result=nprs_proxy,
            nprs_input=None,
            politigon_card=pol_proxy,
        )

        # Append religious ethics modifier note if present
        rel_adj = rel.get("rel_ethics_modifier")
        if rel_adj is not None:
            rel_note = (
                f"  Religious Ethics Modifier (CRPI→ESA): {rel_adj:+.2f} pts  "
                f"[deity={rel.get('deity_type','—')}, "
                f"faction={rel.get('dominant_faction','—')}, "
                f"tension={rel.get('faction_tension','—')}]"
            )
            result = CombinedReportRenderer.CombinedResult(
                subject=result.subject,
                combined_archetype=result.combined_archetype,
                consistency_note=result.consistency_note,
                contradictions=result.contradictions,
                legacy_forecast=result.legacy_forecast,
                text=result.text + "\n" + rel_note,
            )
        return result
