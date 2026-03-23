"""
ZNIE Score Engine v22.1
Computes NPRS, STD, COLD, NDPQ, ESA scores from actual input text and signals.
Replaces all hardcoded metric values across the module suite.
"""

import math
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from .znie_logging import get_logger

logger = get_logger("score_engine")


# ── Keyword lexicons ───────────────────────────────────────────────────────────

PROPAGANDA_MARKERS: Dict[str, List[str]] = {
    "high": [
        "terrorist", "annihilate", "exterminate", "wipe out", "vermin",
        "parasite", "subhuman", "cleanse", "purge", "existential threat",
    ],
    "medium": [
        "provocation", "aggression", "atrocity", "massacre", "genocide",
        "ethnic cleansing", "occupation", "apartheid", "colonialism",
    ],
    "low": [
        "conflict", "dispute", "tension", "strike", "operation", "incursion",
    ],
    "framing_positive": [
        "self-defense", "precision strike", "targeted operation",
        "surgical", "proportionate", "necessary force",
    ],
}

SUPPRESSION_MARKERS: List[str] = [
    "antisemitic", "hate speech", "removed", "banned", "suspended",
    "deplatformed", "shadowbanned", "flagged", "content warning",
    "community guidelines", "terms of service violation",
]

ACCOUNTABILITY_MARKERS: List[str] = [
    "icc", "icj", "war crimes", "investigation", "tribunal", "accountability",
    "prosecution", "indictment", "warrant", "ceasefire", "humanitarian law",
]

SOURCE_CREDIBILITY_MAP: Dict[str, float] = {
    "reuters": 0.90, "ap": 0.90, "bbc": 0.85, "al jazeera": 0.80,
    "haaretz": 0.82, "times of israel": 0.78, "jerusalem post": 0.72,
    "middle east eye": 0.72, "972mag": 0.70, "mondoweiss": 0.60,
    "rt": 0.25, "tasnim": 0.20, "press tv": 0.20,
    "aipac": 0.45, "adl": 0.50, "jvp": 0.55,
    "un": 0.85, "iaea": 0.92, "icrc": 0.90, "amnesty": 0.80,
    "hrw": 0.82, "b'tselem": 0.78,
}


# ── Score vector ───────────────────────────────────────────────────────────────

@dataclass
class ScoreVector:
    """Full ZNIE score vector for a single analysis unit."""

    # Core scores (0-100)
    nprs: float = 0.0    # Narrative Propaganda Risk Score
    std: float = 0.0     # Suppression Transparency Deficit
    cold: float = 0.0    # Civilian Oversight Legal Deficit
    ndpq: float = 0.0    # Netanyahu Decision Predictability Quality
    esa: float = 0.0     # Entity Score Assessment

    # Component breakdowns
    nprs_components: Dict[str, float] = field(default_factory=dict)
    std_components: Dict[str, float] = field(default_factory=dict)
    cold_components: Dict[str, float] = field(default_factory=dict)

    # Meta
    confidence: float = 0.0
    source_count: int = 0
    word_count: int = 0
    warnings: List[str] = field(default_factory=list)

    @property
    def composite_risk(self) -> float:
        """Weighted composite of all scores (0-100)."""
        return (
            self.nprs * 0.30
            + self.std * 0.25
            + self.cold * 0.25
            + self.esa * 0.20
        )

    @property
    def risk_label(self) -> str:
        """Human-readable risk tier derived from composite_risk."""
        r = self.composite_risk
        if r >= 80:
            return "CRITICAL"
        if r >= 65:
            return "HIGH"
        if r >= 45:
            return "MODERATE"
        if r >= 25:
            return "LOW"
        return "MINIMAL"

    def to_dict(self) -> Dict:
        """Serialise ScoreVector to a plain dictionary."""
        return {
            "nprs": round(self.nprs, 2),
            "std": round(self.std, 2),
            "cold": round(self.cold, 2),
            "ndpq": round(self.ndpq, 2),
            "esa": round(self.esa, 2),
            "composite_risk": round(self.composite_risk, 2),
            "risk_label": self.risk_label,
            "confidence": round(self.confidence, 2),
            "components": {
                "nprs": self.nprs_components,
                "std": self.std_components,
                "cold": self.cold_components,
            },
            "meta": {
                "source_count": self.source_count,
                "word_count": self.word_count,
                "warnings": self.warnings,
            },
        }


# ── Sub-engines ────────────────────────────────────────────────────────────────

class NPRSEngine:
    """
    Narrative Propaganda Risk Score Engine.

    Measures propaganda intensity, framing bias, and source manipulation.
    Score: 0-100 (higher = more propaganda risk).
    """

    def compute(
        self,
        text: str,
        sources: List[str] = None,
        actor: str = None,
    ) -> Tuple[float, Dict[str, float]]:
        """Compute NPRS score and component breakdown for *text*."""
        if not text:
            return 0.0, {"error": "empty_input"}

        text_lower = text.lower()
        words = text_lower.split()
        word_count = len(words)
        components: Dict[str, float] = {}

        # 1. Inflammatory language density (0-40 pts)
        high_hits = sum(1 for w in PROPAGANDA_MARKERS["high"] if w in text_lower)
        med_hits = sum(1 for w in PROPAGANDA_MARKERS["medium"] if w in text_lower)
        low_hits = sum(1 for w in PROPAGANDA_MARKERS["low"] if w in text_lower)

        inflammatory_raw = high_hits * 4.0 + med_hits * 2.0 + low_hits * 0.5
        density = inflammatory_raw / max(word_count / 100.0, 1.0)
        inflammatory_score = min(40.0, density * 10.0)
        components["inflammatory_density"] = round(inflammatory_score, 2)

        # 2. Framing asymmetry (0-25 pts)
        positive_framing = sum(
            1 for w in PROPAGANDA_MARKERS["framing_positive"] if w in text_lower
        )
        framing_score = min(25.0, positive_framing * 6.0)
        components["framing_asymmetry"] = round(framing_score, 2)

        # 3. Source credibility penalty (0-20 pts)
        source_score = 0.0
        if sources:
            credibilities: List[float] = []
            for s in sources:
                s_lower = s.lower()
                matched = False
                for key, cred in SOURCE_CREDIBILITY_MAP.items():
                    if key in s_lower:
                        credibilities.append(cred)
                        matched = True
                        break
                if not matched:
                    credibilities.append(0.65)  # unknown source: moderate credibility
            avg_cred = sum(credibilities) / len(credibilities)
            source_score = (1.0 - avg_cred) * 20.0
        components["source_credibility_penalty"] = round(source_score, 2)

        # 4. Dehumanisation pattern check (0-15 pts)
        dehumanisation_patterns = [
            r"\b(animals?|beasts?|monsters?|savages?|barbarians?)\b",
            r"\b(vermin|parasites?|plague|infestation)\b",
            r"\b(subhuman|less than human)\b",
        ]
        dehuman_hits = sum(
            1 for p in dehumanisation_patterns if re.search(p, text_lower)
        )
        dehumanisation_score = min(15.0, dehuman_hits * 7.5)
        components["dehumanization"] = round(dehumanisation_score, 2)

        total = min(
            100.0,
            max(
                0.0,
                inflammatory_score + framing_score + source_score + dehumanisation_score,
            ),
        )
        logger.debug(f"NPRS computed: {total:.1f}")
        return total, components


class STDEngine:
    """
    Suppression Transparency Deficit Engine.

    Measures censorship, silencing of dissent, and accountability blocking.
    Score: 0-100 (higher = more suppression).
    """

    def compute(
        self,
        text: str,
        context: Dict = None,
    ) -> Tuple[float, Dict[str, float]]:
        """Compute STD score and component breakdown for *text*."""
        if not text:
            return 0.0, {}

        text_lower = text.lower()
        components: Dict[str, float] = {}

        # 1. Suppression language density (0-35 pts)
        supp_hits = sum(1 for m in SUPPRESSION_MARKERS if m in text_lower)
        suppression_score = min(35.0, supp_hits * 5.0)
        components["suppression_language"] = round(suppression_score, 2)

        # 2. Accountability language (reduces STD — 0-30 pts offset)
        acct_hits = sum(1 for m in ACCOUNTABILITY_MARKERS if m in text_lower)
        accountability_offset = min(30.0, acct_hits * 4.0)
        components["accountability_offset"] = round(accountability_offset, 2)

        # 3. Platform suppression signals (0-20 pts)
        platform_signals = {
            "removed": 8, "banned": 10, "suspended": 10, "deplatformed": 12,
            "shadowban": 10, "fact-check": 3, "content warning": 5,
        }
        platform_score = 0.0
        for signal, weight in platform_signals.items():
            if signal in text_lower:
                platform_score += weight
        platform_score = min(20.0, platform_score)
        components["platform_suppression"] = round(platform_score, 2)

        # 4. Institutional capture signals (0-15 pts)
        capture_signals = [
            "antisemitism label", "ihra definition", "executive order",
            "legislation", "campus crackdown", "federal funding",
        ]
        capture_score = min(15.0, sum(3.0 for s in capture_signals if s in text_lower))
        components["institutional_capture"] = round(capture_score, 2)

        total = min(
            100.0,
            max(
                0.0,
                suppression_score - accountability_offset + platform_score + capture_score,
            ),
        )
        return total, components


class COLDEngine:
    """
    Civilian Oversight Legal Deficit Engine.

    Measures erosion of civilian oversight and legal accountability gaps.
    Score: 0-100 (higher = more legal/oversight deficit).
    """

    def compute(
        self,
        text: str,
        operation_data: Dict = None,
    ) -> Tuple[float, Dict[str, float]]:
        """Compute COLD score and component breakdown for *text*."""
        text_lower = text.lower() if text else ""
        operation_data = operation_data or {}
        components: Dict[str, float] = {}

        # 1. Legal framework violations (0-40 pts)
        legal_violation_markers = {
            "extrajudicial": 10, "war crime": 12, "ihl violation": 12,
            "proportionality": 6, "civilian casualty": 8,
            "collective punishment": 10, "forced displacement": 8,
            "blockade": 6, "siege": 6,
        }
        legal_score = 0.0
        for marker, weight in legal_violation_markers.items():
            if marker in text_lower:
                legal_score += weight
        legal_score = min(40.0, legal_score)
        components["legal_violations"] = round(legal_score, 2)

        # 2. Oversight absence (0-30 pts)
        oversight_absence_markers = [
            "no investigation", "immunity", "impunity", "veto",
            "unaccountable", "classified", "state secret",
        ]
        oversight_score = min(
            30.0,
            sum(5.0 for m in oversight_absence_markers if m in text_lower),
        )
        components["oversight_absence"] = round(oversight_score, 2)

        # 3. Civilian casualties — numerical (0-30 pts)
        casualties = operation_data.get("civilian_casualties", 0)
        casualty_score = min(30.0, math.log1p(casualties) * 4.0) if casualties else 0.0
        components["civilian_casualties"] = round(casualty_score, 2)

        total = min(100.0, max(0.0, legal_score + oversight_score + casualty_score))
        return total, components


class NDPQEngine:
    """
    Netanyahu Decision Predictability Quality Engine.

    Models Netanyahu's decision patterns against observable political signals.
    Score: 0-100 (higher = stronger alignment with historical decision pattern).
    """

    DECISION_RULES = [
        {
            "condition": "approval_rating < 40",
            "predicted_action": "military_escalation",
            "weight": 0.85,
        },
        {
            "condition": "coalition_fragility > 0.6",
            "predicted_action": "security_operation",
            "weight": 0.78,
        },
        {
            "condition": "legal_pressure > 0.7",
            "predicted_action": "war_distraction",
            "weight": 0.65,
        },
        {
            "condition": "hostage_crisis_active",
            "predicted_action": "delay_negotiation",
            "weight": 0.72,
        },
        {
            "condition": "iran_nuclear_advance",
            "predicted_action": "preemptive_strike_signal",
            "weight": 0.88,
        },
        {
            "condition": "us_support_high",
            "predicted_action": "expand_operation",
            "weight": 0.80,
        },
    ]

    def compute(
        self,
        signals: Dict[str, float],
    ) -> Tuple[float, Dict]:
        """
        Compute NDPQ score from a dict of normalised political signals (0-1).

        Returns (score 0-100, component dict).
        """
        if not signals:
            return 50.0, {"warning": "no_signals_provided"}

        matched_rules: List[str] = []
        total_weight = 0.0
        weighted_match = 0.0

        for rule in self.DECISION_RULES:
            weight = rule["weight"]
            total_weight += weight
            if self._evaluate_condition(rule["condition"], signals):
                matched_rules.append(rule["predicted_action"])
                weighted_match += weight

        ndpq = (weighted_match / total_weight * 100.0) if total_weight > 0 else 50.0

        return ndpq, {
            "matched_rules": matched_rules,
            "signal_count": len(signals),
            "coverage": round(total_weight / (len(self.DECISION_RULES) * 0.85), 2),
        }

    def _evaluate_condition(self, condition: str, signals: Dict) -> bool:
        """Evaluate a named condition string against the signals dict."""
        try:
            if "approval_rating < 40" in condition:
                return signals.get("approval_rating", 0.5) < 0.40
            if "coalition_fragility > 0.6" in condition:
                return signals.get("coalition_fragility", 0.0) > 0.6
            if "legal_pressure > 0.7" in condition:
                return signals.get("legal_pressure", 0.0) > 0.7
            if "hostage_crisis_active" in condition:
                return bool(signals.get("hostage_crisis_active", False))
            if "iran_nuclear_advance" in condition:
                return bool(signals.get("iran_nuclear_advance", False))
            if "us_support_high" in condition:
                return signals.get("us_support", 0.0) > 0.7
        except Exception:
            pass
        return False


# ── Master orchestrator ────────────────────────────────────────────────────────

class ZNIEScoreEngine:
    """Master score engine — orchestrates all sub-engines into a ScoreVector."""

    def __init__(self) -> None:
        """Instantiate all sub-engines."""
        self.nprs = NPRSEngine()
        self.std = STDEngine()
        self.cold = COLDEngine()
        self.ndpq = NDPQEngine()
        self._logger = get_logger("score_engine.master")

    def compute_full(
        self,
        text: str,
        sources: List[str] = None,
        actor: str = None,
        operation_data: Dict = None,
        political_signals: Dict = None,
    ) -> ScoreVector:
        """
        Compute a full ScoreVector from raw text and optional structured inputs.

        All engines run; failures in one engine do not prevent others from
        completing.  Confidence is proportional to input richness.
        """
        if not text:
            sv = ScoreVector()
            sv.warnings.append("empty_input")
            return sv

        words = text.split()

        try:
            nprs_score, nprs_components = self.nprs.compute(text, sources, actor)
        except Exception as exc:
            self._logger.error(f"NPRS engine failed: {exc}")
            nprs_score, nprs_components = 0.0, {"error": str(exc)}

        try:
            std_score, std_components = self.std.compute(text)
        except Exception as exc:
            self._logger.error(f"STD engine failed: {exc}")
            std_score, std_components = 0.0, {"error": str(exc)}

        try:
            cold_score, cold_components = self.cold.compute(text, operation_data)
        except Exception as exc:
            self._logger.error(f"COLD engine failed: {exc}")
            cold_score, cold_components = 0.0, {"error": str(exc)}

        try:
            ndpq_score, _ndpq_components = self.ndpq.compute(political_signals or {})
        except Exception as exc:
            self._logger.error(f"NDPQ engine failed: {exc}")
            ndpq_score = 50.0

        # ESA: composite of the above
        esa = min(
            100.0,
            nprs_score * 0.35 + std_score * 0.25 + cold_score * 0.25 + ndpq_score * 0.15,
        )

        # Confidence grows with input richness
        confidence = min(
            0.95,
            0.30
            + (0.20 if sources else 0.0)
            + (0.20 if operation_data else 0.0)
            + (0.15 if political_signals else 0.0)
            + min(0.10, len(words) / 1000.0),
        )

        sv = ScoreVector(
            nprs=nprs_score,
            std=std_score,
            cold=cold_score,
            ndpq=ndpq_score,
            esa=esa,
            nprs_components=nprs_components,
            std_components=std_components,
            cold_components=cold_components,
            confidence=confidence,
            source_count=len(sources) if sources else 0,
            word_count=len(words),
        )

        self._logger.info(
            "Score computation complete",
            extra={
                "nprs": sv.nprs,
                "std": sv.std,
                "cold": sv.cold,
                "composite": sv.composite_risk,
                "label": sv.risk_label,
            },
        )
        return sv
