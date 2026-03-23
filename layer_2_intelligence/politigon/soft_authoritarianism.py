"""
Soft Authoritarianism Framework
================================
Three interlocking systems that model non-violent authoritarian control:

  1. CreditScoreControl  — financial coercion through credit/access manipulation
  2. SocialCreditSystem  — behavioral compliance scoring (CCP-model and Western analogues)
  3. CancelCultureSystem — social ostracism mechanics as population control

Score formulas from polalgo.md:
  Credit Score:  score = (ph*0.35 + (100-dl)*0.30 + min(ca*10,100)*0.15 + opaque*0.20) * 8.5
                 Clamp: 300–850
  Social Credit: rating = ((comp*0.50 + act*0.30 + min(fb*10,100)*0.10 + opaque*0.10) / 20
                 Clamp: 1.0–5.0
  Cancel Culture: propagation modeled via network cascade (reach × velocity × amplification)

Cross-integration:
  - ESA : soft_authoritarianism modifier, surveillance_state modifier
  - ZNIE: STD boost (narrative control score contribution)
  - SMIM: 5th axis (soft control index)
  - EntityLogic: DNC/RNC/CIA/NSA leverage on each system

Spec source: polalgo.md
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


# ── Enums ──────────────────────────────────────────────────────────────────

class SAControlType(str, Enum):
    CREDIT_SCORE   = "credit_score_control"
    SOCIAL_CREDIT  = "social_credit_system"
    CANCEL_CULTURE = "cancel_culture_system"


class SAImpactLevel(str, Enum):
    SEVERE   = "SEVERE"    # ≥ 0.80
    HIGH     = "HIGH"      # ≥ 0.60
    MODERATE = "MODERATE"  # ≥ 0.40
    LOW      = "LOW"       # < 0.40


# ── Credit Score Control System ─────────────────────────────────────────────

@dataclass
class CreditScoreInput:
    """
    Inputs for the Credit Score Control model.

    Fields:
      payment_history    (ph)     : 0–100, on-time payment rate
      debt_load          (dl)     : 0–100, % of income going to debt
      credit_access      (ca)     : 0–10, number of credit lines accessible
      opacity_score      (opaque) : 0–100, how opaque scoring criteria are
      political_flag     : True if subject has political dissent flag
      employment_status  : "employed", "self_employed", "unemployed", "gig"
    """
    payment_history: float      # 0–100
    debt_load: float            # 0–100
    credit_access: float        # 0–10
    opacity_score: float        # 0–100 (higher = more opaque = more control)
    political_flag: bool = False
    employment_status: str = "employed"   # employed / self_employed / unemployed / gig


@dataclass
class CreditScoreResult:
    raw_score: float            # 300–850
    normalized: float           # 0.0–1.0 (850→0, 300→1, inverted = control level)
    control_level: float        # 0.0–1.0 (high = subject under high financial coercion)
    impact: SAImpactLevel
    esa_modifiers: List[str]
    znie_std_boost: float
    flags: List[str]
    explanation: str


class CreditScoreControl:
    """
    Models how credit scoring systems are weaponized for behavioral control.

    Formula: score = (ph*0.35 + (100-dl)*0.30 + min(ca*10,100)*0.15 + opaque*0.20) * 8.5
    Clamp: 300–850
    Control level = 1 - (score - 300) / 550  (inverted: low score = high control)
    """

    SCORE_MIN = 300.0
    SCORE_MAX = 850.0
    SCALE     = 8.5

    def score(self, inp: CreditScoreInput) -> CreditScoreResult:
        ph     = max(0.0, min(100.0, inp.payment_history))
        dl     = max(0.0, min(100.0, inp.debt_load))
        ca     = max(0.0, min(10.0,  inp.credit_access))
        opaque = max(0.0, min(100.0, inp.opacity_score))

        raw = (
            ph     * 0.35
            + (100 - dl) * 0.30
            + min(ca * 10.0, 100.0) * 0.15
            + opaque * 0.20
        ) * self.SCALE

        raw = max(self.SCORE_MIN, min(self.SCORE_MAX, raw))

        # Control level: low credit score = high financial coercion
        control = 1.0 - (raw - self.SCORE_MIN) / (self.SCORE_MAX - self.SCORE_MIN)

        flags: List[str] = []
        esa: List[str] = []

        if inp.political_flag:
            raw    = max(self.SCORE_MIN, raw - 75.0)  # political penalty
            control = 1.0 - (raw - self.SCORE_MIN) / (self.SCORE_MAX - self.SCORE_MIN)
            flags.append("POLITICAL_DISSENT_PENALTY")
            esa.append("political_persecution")

        if inp.employment_status in ("unemployed", "gig"):
            flags.append("PRECARIOUS_EMPLOYMENT_LEVERAGE")
            esa.append("economic_coercion")

        if opaque >= 70.0:
            flags.append("OPAQUE_SCORING_SYSTEM")
            esa.append("lack_of_transparency")

        if control >= 0.80:
            flags.append("SEVERE_FINANCIAL_COERCION")
            esa.append("soft_authoritarianism")

        impact = (
            SAImpactLevel.SEVERE   if control >= 0.80 else
            SAImpactLevel.HIGH     if control >= 0.60 else
            SAImpactLevel.MODERATE if control >= 0.40 else
            SAImpactLevel.LOW
        )

        return CreditScoreResult(
            raw_score=round(raw, 1),
            normalized=round(raw / self.SCORE_MAX, 4),
            control_level=round(control, 4),
            impact=impact,
            esa_modifiers=list(set(esa)),
            znie_std_boost=round(control * 15.0, 2),
            flags=flags,
            explanation=(
                f"Credit score {raw:.0f}/850 → control level {control:.1%} "
                f"({impact.value}). "
                + (f"Political flag applied −75pt. " if inp.political_flag else "")
                + f"Opacity factor: {opaque:.0f}/100."
            ),
        )


# ── Social Credit System ────────────────────────────────────────────────────

@dataclass
class SocialCreditInput:
    """
    Inputs for the Social Credit System model.

    Fields:
      compliance_score   (comp) : 0–100, rule/norm compliance level
      activity_score     (act)  : 0–100, socially approved activity participation
      feedback_count     (fb)   : 0–N, positive social feedback received
      opacity_factor     (opaque): 0–100, how hidden the scoring criteria are
      dissent_flag       : True if subject has publicly dissented
      social_graph_score : 0–1, peer network compliance average
    """
    compliance_score: float     # 0–100
    activity_score: float       # 0–100
    feedback_count: int         # 0–N
    opacity_factor: float       # 0–100
    dissent_flag: bool = False
    social_graph_score: float = 0.5   # 0–1, peer network average


@dataclass
class SocialCreditResult:
    rating: float               # 1.0–5.0
    control_level: float        # 0.0–1.0 (low rating = high control)
    impact: SAImpactLevel
    esa_modifiers: List[str]
    znie_std_boost: float
    flags: List[str]
    explanation: str


class SocialCreditSystem:
    """
    Models behavioral compliance scoring systems (CCP-model and Western analogues).

    Formula: rating = (comp*0.50 + act*0.30 + min(fb*10,100)*0.10 + opaque*0.10) / 20
    Clamp: 1.0–5.0
    Control level = 1 - (rating - 1) / 4  (inverted: low rating = high control)
    """

    RATING_MIN = 1.0
    RATING_MAX = 5.0

    def score(self, inp: SocialCreditInput) -> SocialCreditResult:
        comp   = max(0.0, min(100.0, inp.compliance_score))
        act    = max(0.0, min(100.0, inp.activity_score))
        fb_cap = min(inp.feedback_count * 10.0, 100.0)
        opaque = max(0.0, min(100.0, inp.opacity_factor))

        rating = (
            comp   * 0.50
            + act  * 0.30
            + fb_cap * 0.10
            + opaque * 0.10
        ) / 20.0

        rating = max(self.RATING_MIN, min(self.RATING_MAX, rating))

        # Social graph bonus/penalty
        if inp.social_graph_score < 0.4:
            rating = max(self.RATING_MIN, rating - 0.3)
        elif inp.social_graph_score > 0.8:
            rating = min(self.RATING_MAX, rating + 0.2)

        control = 1.0 - (rating - self.RATING_MIN) / (self.RATING_MAX - self.RATING_MIN)

        flags: List[str] = []
        esa: List[str] = []

        if inp.dissent_flag:
            rating  = max(self.RATING_MIN, rating - 1.0)
            control = 1.0 - (rating - self.RATING_MIN) / (self.RATING_MAX - self.RATING_MIN)
            flags.append("DISSENT_PENALTY_APPLIED")
            esa.append("political_persecution")

        if opaque >= 60.0:
            flags.append("OPAQUE_CRITERIA")
            esa.append("lack_of_transparency")

        if control >= 0.70:
            flags.append("HIGH_BEHAVIORAL_COERCION")
            esa.append("soft_authoritarianism")
            esa.append("surveillance_state")

        if inp.social_graph_score < 0.3:
            flags.append("PEER_NETWORK_SANCTION")
            esa.append("collective_punishment")

        impact = (
            SAImpactLevel.SEVERE   if control >= 0.80 else
            SAImpactLevel.HIGH     if control >= 0.60 else
            SAImpactLevel.MODERATE if control >= 0.40 else
            SAImpactLevel.LOW
        )

        return SocialCreditResult(
            rating=round(rating, 2),
            control_level=round(control, 4),
            impact=impact,
            esa_modifiers=list(set(esa)),
            znie_std_boost=round(control * 18.0, 2),
            flags=flags,
            explanation=(
                f"Social credit rating {rating:.2f}/5.0 → control {control:.1%} "
                f"({impact.value}). "
                + (f"Dissent penalty −1.0 applied. " if inp.dissent_flag else "")
                + f"Peer network score: {inp.social_graph_score:.2f}."
            ),
        )


# ── Cancel Culture System ───────────────────────────────────────────────────

@dataclass
class CancelEvent:
    """
    Single cancel event targeting a subject.

    Fields:
      reach         : estimated unique accounts reached
      velocity      : peak hourly share rate (0–N)
      amplification : institutional/media amplification factor (0–10)
      duration_days : how many days the event persisted
      platform      : "twitter", "reddit", "facebook", "mainstream_media", etc.
      coordinated   : True if bot/coordinated amplification detected
    """
    reach: int
    velocity: float             # shares/hour at peak
    amplification: float        # 0–10
    duration_days: int
    platform: str
    coordinated: bool = False


@dataclass
class CancelCultureResult:
    cascade_score: float        # 0.0–1.0 (network cascade severity)
    control_level: float        # 0.0–1.0 (population-chilling effect)
    impact: SAImpactLevel
    esa_modifiers: List[str]
    znie_std_boost: float
    flags: List[str]
    reach_normalized: float     # 0–1, millions normalized to 1M=1.0
    chilling_effect: float      # Estimated % of observers who self-censor
    explanation: str


class CancelCultureSystem:
    """
    Models social ostracism mechanics as population-level behavioral control.

    Cascade score = tanh(log1p(reach/1M) * velocity/1000 * amplification/10)
    Control level (chilling effect) = cascade_score * duration_factor * coordination_factor
    """

    MILLION = 1_000_000.0
    VELOCITY_NORM = 1_000.0

    def score(self, events: List[CancelEvent], target_type: str = "individual") -> CancelCultureResult:
        if not events:
            return CancelCultureResult(
                cascade_score=0.0, control_level=0.0,
                impact=SAImpactLevel.LOW,
                esa_modifiers=[], znie_std_boost=0.0,
                flags=[], reach_normalized=0.0,
                chilling_effect=0.0,
                explanation="No cancel events provided.",
            )

        # Aggregate across events
        total_reach = sum(e.reach for e in events)
        peak_velocity = max(e.velocity for e in events)
        peak_amp = max(e.amplification for e in events)
        max_duration = max(e.duration_days for e in events)
        any_coordinated = any(e.coordinated for e in events)

        # Cascade formula
        reach_factor = math.log1p(total_reach / self.MILLION)
        vel_factor   = peak_velocity / self.VELOCITY_NORM
        amp_factor   = peak_amp / 10.0

        cascade = math.tanh(reach_factor * vel_factor * amp_factor)

        # Duration decay modifier (events ≥ 30 days = full impact)
        duration_factor = min(1.0, max_duration / 30.0)

        # Coordination multiplier
        coord_factor = 1.40 if any_coordinated else 1.0

        control = min(1.0, cascade * duration_factor * coord_factor)

        # Chilling effect: fraction of observers who self-censor
        chilling = control * 0.65  # empirical: ~65% of cascade converts to self-censorship

        flags: List[str] = []
        esa: List[str] = []

        if any_coordinated:
            flags.append("COORDINATED_AMPLIFICATION")
            esa.append("manufactured_consensus")
            esa.append("information_warfare")

        if target_type == "journalist":
            flags.append("PRESS_FREEDOM_ATTACK")
            esa.append("press_suppression")

        if control >= 0.60:
            flags.append("SEVERE_CHILLING_EFFECT")
            esa.append("soft_authoritarianism")
            esa.append("social_coercion")

        if peak_amp >= 7.0:
            flags.append("INSTITUTIONAL_AMPLIFICATION")
            esa.append("media_capture")

        if len(events) >= 3:
            flags.append("SERIAL_CANCELLATION")

        impact = (
            SAImpactLevel.SEVERE   if control >= 0.80 else
            SAImpactLevel.HIGH     if control >= 0.60 else
            SAImpactLevel.MODERATE if control >= 0.40 else
            SAImpactLevel.LOW
        )

        return CancelCultureResult(
            cascade_score=round(cascade, 4),
            control_level=round(control, 4),
            impact=impact,
            esa_modifiers=list(set(esa)),
            znie_std_boost=round(control * 12.0, 2),
            flags=flags,
            reach_normalized=round(total_reach / self.MILLION, 3),
            chilling_effect=round(chilling, 4),
            explanation=(
                f"Cancel cascade score {cascade:.3f} → control {control:.1%} "
                f"({impact.value}). "
                f"Reach: {total_reach:,}, peak velocity {peak_velocity:.0f}/hr, "
                f"chilling effect {chilling:.1%}."
                + (" [COORDINATED]" if any_coordinated else "")
            ),
        )


# ── Unified SA Analyzer ─────────────────────────────────────────────────────

@dataclass
class SoftAuthoritarianismResult:
    """Composite soft authoritarianism profile for a subject/actor."""
    credit_result:  Optional[CreditScoreResult]
    social_result:  Optional[SocialCreditResult]
    cancel_result:  Optional[CancelCultureResult]
    composite_control: float    # Weighted mean of available control scores
    impact: SAImpactLevel
    esa_modifiers: List[str]
    znie_std_boost: float       # Total STD boost for ZNIE
    active_systems: List[SAControlType]
    summary: str


class SoftAuthoritarianismAnalyzer:
    """
    Run one or more SA systems and produce a composite profile.

    Usage::
        sa = SoftAuthoritarianismAnalyzer()

        result = sa.analyze(
            credit_input=CreditScoreInput(payment_history=72, debt_load=55,
                                          credit_access=3, opacity_score=80,
                                          political_flag=True),
            social_input=SocialCreditInput(compliance_score=40, activity_score=30,
                                           feedback_count=2, opacity_factor=75,
                                           dissent_flag=True),
            cancel_events=[CancelEvent(reach=500_000, velocity=1200, amplification=8.5,
                                       duration_days=14, platform="twitter",
                                       coordinated=True)],
        )
        print(result.composite_control, result.impact)
    """

    def __init__(self):
        self._credit = CreditScoreControl()
        self._social = SocialCreditSystem()
        self._cancel = CancelCultureSystem()

    def analyze(
        self,
        credit_input: Optional[CreditScoreInput] = None,
        social_input: Optional[SocialCreditInput] = None,
        cancel_events: Optional[List[CancelEvent]] = None,
        cancel_target_type: str = "individual",
    ) -> SoftAuthoritarianismResult:

        credit_res = self._credit.score(credit_input) if credit_input else None
        social_res = self._social.score(social_input) if social_input else None
        cancel_res = (
            self._cancel.score(cancel_events, cancel_target_type)
            if cancel_events else None
        )

        scores: List[float] = []
        active: List[SAControlType] = []
        esa: List[str] = []
        znie_total = 0.0

        if credit_res:
            scores.append(credit_res.control_level)
            active.append(SAControlType.CREDIT_SCORE)
            esa.extend(credit_res.esa_modifiers)
            znie_total += credit_res.znie_std_boost

        if social_res:
            scores.append(social_res.control_level)
            active.append(SAControlType.SOCIAL_CREDIT)
            esa.extend(social_res.esa_modifiers)
            znie_total += social_res.znie_std_boost

        if cancel_res:
            scores.append(cancel_res.control_level)
            active.append(SAControlType.CANCEL_CULTURE)
            esa.extend(cancel_res.esa_modifiers)
            znie_total += cancel_res.znie_std_boost

        composite = sum(scores) / len(scores) if scores else 0.0
        znie_total = min(30.0, znie_total)

        # De-dup ESA modifiers
        seen = set()
        esa_dedup = []
        for m in esa:
            if m not in seen:
                seen.add(m)
                esa_dedup.append(m)

        impact = (
            SAImpactLevel.SEVERE   if composite >= 0.80 else
            SAImpactLevel.HIGH     if composite >= 0.60 else
            SAImpactLevel.MODERATE if composite >= 0.40 else
            SAImpactLevel.LOW
        )

        return SoftAuthoritarianismResult(
            credit_result=credit_res,
            social_result=social_res,
            cancel_result=cancel_res,
            composite_control=round(composite, 4),
            impact=impact,
            esa_modifiers=esa_dedup,
            znie_std_boost=round(znie_total, 2),
            active_systems=active,
            summary=(
                f"Soft Authoritarianism composite: {composite:.1%} control "
                f"({impact.value}). "
                f"Active systems: {[s.value for s in active]}. "
                f"ZNIE STD boost: +{znie_total:.1f}pts."
            ),
        )
