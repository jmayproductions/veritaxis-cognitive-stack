"""
Behavioral Profiling Engine (BPE) v1.0 — M-190
================================================
Behavioral forensics: pattern matching against known behavioral signatures,
anomaly detection via Z-score deviation from rolling baseline, and behavioral
timeline construction for longitudinal analysis.

Cross-integrates with:
  - psych_module (M-012)      : psychological overlay on behavioral patterns
  - social_network_intelligence (M-192) : network context for behavioral clusters
  - mindforge_osint (M-109)   : OSINT-sourced behavioral evidence

Output fields:
  znie_entropy_boost        : severity-weighted entropy contribution
  esa_deception_modifier    : ethical deception penalty
  politigon_composite       : political behavioral composite (0–10)
"""
from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------

class BehaviorType(Enum):
    COMMUNICATION     = "communication"
    RESOURCE_MOVEMENT = "resource_movement"
    SOCIAL_SIGNALING  = "social_signaling"
    DECEPTION         = "deception"
    ESCALATION        = "escalation"
    SUPPRESSION       = "suppression"
    COALITION_FORMING = "coalition_forming"
    INFORMATION_OPS   = "information_ops"
    PHYSICAL_ACTION   = "physical_action"
    FINANCIAL         = "financial"


class AnomalyLevel(Enum):
    NORMAL   = "normal"    # |z| < 1.5
    ELEVATED = "elevated"  # 1.5 ≤ |z| < 2.5
    HIGH     = "high"      # 2.5 ≤ |z| < 3.5
    CRITICAL = "critical"  # |z| ≥ 3.5


class RiskBand(Enum):
    LOW      = "low"      # 0.0–0.3
    MODERATE = "moderate" # 0.3–0.5
    HIGH     = "high"     # 0.5–0.75
    CRITICAL = "critical" # 0.75–1.0


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------

@dataclass
class BehavioralSignature:
    """A known behavioral pattern with weighted indicator set."""
    name:        str
    description: str
    behavior_types: List[BehaviorType]
    indicators:  List[str]
    weight:      float = 1.0   # 0.5–2.0 severity multiplier
    category:    str   = "general"

    def matches(self, observation: "BehavioralObservation", text: str = "") -> float:
        """Return match confidence 0.0–1.0 based on indicator keyword overlap."""
        if observation.behavior_type not in self.behavior_types:
            return 0.0
        combined = (text + " " + observation.context).lower()
        hits = sum(1 for kw in self.indicators if kw.lower() in combined)
        return min(hits / max(len(self.indicators), 1), 1.0)


@dataclass
class BehavioralObservation:
    """A single observed behavioral event."""
    actor_id:      str
    behavior_type: BehaviorType
    timestamp:     float          # Unix epoch or ordinal
    intensity:     float = 0.5   # 0.0 (subtle) – 1.0 (overt)
    context:       str   = ""
    source:        str   = "unknown"


@dataclass
class AnomalyFlag:
    """Z-score anomaly detection result for one observation."""
    observation:   BehavioralObservation
    z_score:       float
    baseline_mean: float
    baseline_std:  float
    level:         AnomalyLevel

    @classmethod
    def from_z(cls, obs: BehavioralObservation, z: float, mean: float, std: float) -> "AnomalyFlag":
        az = abs(z)
        if az < 1.5:
            level = AnomalyLevel.NORMAL
        elif az < 2.5:
            level = AnomalyLevel.ELEVATED
        elif az < 3.5:
            level = AnomalyLevel.HIGH
        else:
            level = AnomalyLevel.CRITICAL
        return cls(obs, round(z, 3), round(mean, 4), round(std, 4), level)


@dataclass
class PatternMatch:
    """Result of matching an observation against a known signature."""
    signature_name: str
    confidence:     float       # 0.0–1.0
    weight:         float
    category:       str


@dataclass
class TimelineEntry:
    """One entry in a behavioral timeline."""
    timestamp:      float
    behavior_type:  BehaviorType
    intensity:      float
    anomaly:        Optional[AnomalyFlag]
    patterns:       List[PatternMatch]
    context:        str


@dataclass
class BehavioralProfile:
    """Full behavioral forensic profile for one actor."""
    actor_id:            str
    observation_count:   int
    timeline:            List[TimelineEntry]
    anomalies:           List[AnomalyFlag]
    matched_patterns:    List[Tuple[str, float]]   # (name, cumulative_confidence)
    risk_score:          float                      # 0.0–1.0
    risk_band:           RiskBand
    dominant_behavior:   Optional[BehaviorType]
    escalation_detected: bool
    deception_detected:  bool

    # Cross-system outputs
    znie_entropy_boost:     float = 0.0
    esa_deception_modifier: float = 0.0
    politigon_composite:    float = 0.0

    def summary(self) -> Dict:
        return {
            "actor_id":          self.actor_id,
            "observations":      self.observation_count,
            "risk_score":        round(self.risk_score, 3),
            "risk_band":         self.risk_band.value,
            "anomaly_count":     len(self.anomalies),
            "critical_anomalies": sum(1 for a in self.anomalies if a.level == AnomalyLevel.CRITICAL),
            "dominant_behavior": self.dominant_behavior.value if self.dominant_behavior else None,
            "escalation":        self.escalation_detected,
            "deception":         self.deception_detected,
            "top_patterns":      self.matched_patterns[:5],
            "znie_entropy_boost": round(self.znie_entropy_boost, 4),
            "esa_deception_modifier": round(self.esa_deception_modifier, 4),
            "politigon_composite": round(self.politigon_composite, 3),
        }


# ---------------------------------------------------------------------------
# Known behavioral signatures registry
# ---------------------------------------------------------------------------

BEHAVIORAL_SIGNATURES: Dict[str, BehavioralSignature] = {
    "narrative_ops": BehavioralSignature(
        name="Narrative Operations",
        description="Coordinated information operations to shape public perception",
        behavior_types=[BehaviorType.INFORMATION_OPS, BehaviorType.COMMUNICATION],
        indicators=["disinformation", "coordinated", "amplify", "bot", "astroturf",
                    "planted", "leak", "spin", "narrative", "talking points"],
        weight=1.8, category="deception",
    ),
    "escalation_ladder": BehavioralSignature(
        name="Escalation Ladder",
        description="Sequential escalation of threats or actions toward a target",
        behavior_types=[BehaviorType.ESCALATION, BehaviorType.PHYSICAL_ACTION],
        indicators=["escalate", "threat", "warning", "ultimatum", "mobilize",
                    "deploy", "red line", "retaliate", "provocat"],
        weight=2.0, category="conflict",
    ),
    "financial_concealment": BehavioralSignature(
        name="Financial Concealment",
        description="Dark money flows, shell companies, offshore routing",
        behavior_types=[BehaviorType.FINANCIAL, BehaviorType.RESOURCE_MOVEMENT],
        indicators=["shell", "offshore", "dark money", "llc", "trust", "wire",
                    "crypto", "obscure", "conceal", "launder", "hidden"],
        weight=1.6, category="financial",
    ),
    "coalition_building": BehavioralSignature(
        name="Coalition Building",
        description="Active recruitment and consolidation of allies",
        behavior_types=[BehaviorType.COALITION_FORMING, BehaviorType.COMMUNICATION],
        indicators=["alliance", "coalition", "partnership", "coordinate", "bloc",
                    "united", "joint", "multilateral", "recruit", "enlist"],
        weight=1.0, category="political",
    ),
    "suppression_campaign": BehavioralSignature(
        name="Suppression Campaign",
        description="Systematic suppression of opposition voices or evidence",
        behavior_types=[BehaviorType.SUPPRESSION, BehaviorType.INFORMATION_OPS],
        indicators=["suppress", "censor", "silence", "deplatform", "ban", "remove",
                    "discredit", "smear", "arrest", "intimidate", "harass"],
        weight=1.9, category="authoritarian",
    ),
    "social_engineering": BehavioralSignature(
        name="Social Engineering",
        description="Manipulation of individuals via psychological exploitation",
        behavior_types=[BehaviorType.DECEPTION, BehaviorType.SOCIAL_SIGNALING],
        indicators=["manipulate", "exploit", "groom", "leverage", "honey", "entrap",
                    "blackmail", "coerce", "pressure", "cultivat"],
        weight=2.0, category="deception",
    ),
    "virtue_signaling": BehavioralSignature(
        name="Performative Virtue",
        description="Public moral posturing without substantive action",
        behavior_types=[BehaviorType.SOCIAL_SIGNALING, BehaviorType.COMMUNICATION],
        indicators=["virtue", "signal", "performative", "statement", "solidarity",
                    "hashtag", "awareness", "optics", "image", "brand"],
        weight=0.8, category="performative",
    ),
    "resource_weaponization": BehavioralSignature(
        name="Resource Weaponization",
        description="Using control of resources as coercive leverage",
        behavior_types=[BehaviorType.RESOURCE_MOVEMENT, BehaviorType.ESCALATION],
        indicators=["sanction", "embargo", "blockade", "cut off", "withhold",
                    "leverage", "coerce", "supply", "energy", "food", "water"],
        weight=1.7, category="conflict",
    ),
    "deception_layering": BehavioralSignature(
        name="Deception Layering",
        description="Multi-layer deception with false fronts and deniable assets",
        behavior_types=[BehaviorType.DECEPTION, BehaviorType.INFORMATION_OPS],
        indicators=["deniable", "cutout", "proxy", "front", "false flag", "cover",
                    "divert", "misdirect", "layer", "firewall", "plausible"],
        weight=2.0, category="deception",
    ),
    "kompromat_play": BehavioralSignature(
        name="Kompromat Play",
        description="Use or threat of compromising material as leverage",
        behavior_types=[BehaviorType.DECEPTION, BehaviorType.SOCIAL_SIGNALING],
        indicators=["kompromat", "blackmail", "expose", "leak", "scandal", "affair",
                    "compromis", "leverage", "threaten", "material"],
        weight=2.0, category="deception",
    ),
}


# ---------------------------------------------------------------------------
# PatternMatcher
# ---------------------------------------------------------------------------

class PatternMatcher:
    """Match behavioral observations against the known signature registry."""

    def __init__(self, signatures: Optional[Dict[str, BehavioralSignature]] = None) -> None:
        self._sigs = signatures or BEHAVIORAL_SIGNATURES

    def match(self, observation: BehavioralObservation, text: str = "") -> List[PatternMatch]:
        """Return all signatures with match confidence > 0."""
        results: List[PatternMatch] = []
        for sig_id, sig in self._sigs.items():
            conf = sig.matches(observation, text)
            if conf > 0.0:
                results.append(PatternMatch(
                    signature_name=sig.name,
                    confidence=round(conf, 3),
                    weight=sig.weight,
                    category=sig.category,
                ))
        results.sort(key=lambda m: m.confidence * m.weight, reverse=True)
        return results

    @property
    def signature_count(self) -> int:
        return len(self._sigs)


# ---------------------------------------------------------------------------
# Baseline model (rolling window per actor × behavior_type)
# ---------------------------------------------------------------------------

class BaselineModel:
    """
    Per-actor rolling baseline using a sliding window of intensity values.
    Window size: 20 observations per behavior_type key.
    """
    WINDOW = 20
    DEFAULT_MEAN = 0.5
    DEFAULT_STD  = 0.15

    def __init__(self) -> None:
        # {actor_id: {behavior_type_value: [intensities]}}
        self._windows: Dict[str, Dict[str, List[float]]] = {}

    def update(self, observation: BehavioralObservation) -> None:
        a = observation.actor_id
        bt = observation.behavior_type.value
        if a not in self._windows:
            self._windows[a] = {}
        if bt not in self._windows[a]:
            self._windows[a][bt] = []
        win = self._windows[a][bt]
        win.append(observation.intensity)
        if len(win) > self.WINDOW:
            self._windows[a][bt] = win[-self.WINDOW:]

    def stats(self, actor_id: str, behavior_type: BehaviorType) -> Tuple[float, float]:
        """Return (mean, std) for actor+behavior_type baseline."""
        win = self._windows.get(actor_id, {}).get(behavior_type.value, [])
        if len(win) < 2:
            return self.DEFAULT_MEAN, self.DEFAULT_STD
        mean = statistics.mean(win)
        std  = statistics.stdev(win) or 0.01
        return mean, std

    def z_score(self, observation: BehavioralObservation) -> float:
        mean, std = self.stats(observation.actor_id, observation.behavior_type)
        return (observation.intensity - mean) / std


# ---------------------------------------------------------------------------
# AnomalyDetector
# ---------------------------------------------------------------------------

class AnomalyDetector:
    """Z-score anomaly detection against per-actor rolling baselines."""

    def __init__(self, baseline: Optional[BaselineModel] = None) -> None:
        self._baseline = baseline or BaselineModel()

    def detect(self, observation: BehavioralObservation) -> AnomalyFlag:
        """Compute anomaly flag for one observation. Updates baseline afterward."""
        mean, std = self._baseline.stats(observation.actor_id, observation.behavior_type)
        z = (observation.intensity - mean) / std
        flag = AnomalyFlag.from_z(observation, z, mean, std)
        self._baseline.update(observation)
        return flag

    @property
    def baseline(self) -> BaselineModel:
        return self._baseline


# ---------------------------------------------------------------------------
# ProfileTimeline
# ---------------------------------------------------------------------------

class ProfileTimeline:
    """
    Time-ordered behavioral event log per actor.
    Builds a chronological record of observations + anomaly flags + pattern matches.
    """

    def __init__(self) -> None:
        self._entries: List[TimelineEntry] = []

    def add(
        self,
        observation: BehavioralObservation,
        anomaly: Optional[AnomalyFlag],
        patterns: List[PatternMatch],
    ) -> None:
        self._entries.append(TimelineEntry(
            timestamp=observation.timestamp,
            behavior_type=observation.behavior_type,
            intensity=observation.intensity,
            anomaly=anomaly,
            patterns=patterns,
            context=observation.context,
        ))
        self._entries.sort(key=lambda e: e.timestamp)

    @property
    def entries(self) -> List[TimelineEntry]:
        return list(self._entries)

    def escalation_detected(self) -> bool:
        """True if intensity trend over last 5 entries is strictly increasing."""
        if len(self._entries) < 3:
            return False
        last = self._entries[-5:]
        intensities = [e.intensity for e in last]
        return all(intensities[i] < intensities[i+1] for i in range(len(intensities)-1))

    def critical_anomaly_count(self) -> int:
        return sum(
            1 for e in self._entries
            if e.anomaly and e.anomaly.level == AnomalyLevel.CRITICAL
        )


# ---------------------------------------------------------------------------
# BehavioralProfiler (orchestrator)
# ---------------------------------------------------------------------------

class BehavioralProfiler:
    """
    BPE v1.0 orchestrator.

    Usage::
        profiler = BehavioralProfiler()
        observations = [
            BehavioralObservation("actor_A", BehaviorType.DECEPTION, 1.0, 0.9, "leaked kompromat documents"),
            BehavioralObservation("actor_A", BehaviorType.SUPPRESSION, 1.1, 0.8, "arrest of journalist"),
            BehavioralObservation("actor_A", BehaviorType.ESCALATION, 1.2, 0.95, "military mobilization order"),
        ]
        profile = profiler.profile("actor_A", observations)
        print(profile.risk_band.value, profile.deception_detected)
    """

    def __init__(
        self,
        signatures: Optional[Dict[str, BehavioralSignature]] = None,
    ) -> None:
        self._matcher  = PatternMatcher(signatures)
        self._detector = AnomalyDetector()
        self._timeline = ProfileTimeline()

    def profile(
        self,
        actor_id: str,
        observations: List[BehavioralObservation],
        context_text: str = "",
    ) -> BehavioralProfile:
        """Run full behavioral forensic analysis for one actor."""
        if not observations:
            return self._empty_profile(actor_id)

        all_anomalies: List[AnomalyFlag] = []
        pattern_acc:   Dict[str, float]  = {}

        for obs in sorted(observations, key=lambda o: o.timestamp):
            patterns = self._matcher.match(obs, context_text)
            anomaly  = self._detector.detect(obs)

            self._timeline.add(obs, anomaly, patterns)

            if anomaly.level != AnomalyLevel.NORMAL:
                all_anomalies.append(anomaly)

            for pm in patterns:
                prev = pattern_acc.get(pm.signature_name, 0.0)
                pattern_acc[pm.signature_name] = min(prev + pm.confidence * pm.weight, 5.0)

        # Dominant behavior type by frequency
        type_counts: Dict[str, int] = {}
        for obs in observations:
            type_counts[obs.behavior_type.value] = type_counts.get(obs.behavior_type.value, 0) + 1
        dominant_val = max(type_counts, key=type_counts.get) if type_counts else None
        dominant = BehaviorType(dominant_val) if dominant_val else None

        # Risk score: anomaly weight + pattern weight
        n = len(observations)
        anomaly_weight = sum(
            {AnomalyLevel.ELEVATED: 0.1, AnomalyLevel.HIGH: 0.25, AnomalyLevel.CRITICAL: 0.5}.get(a.level, 0.0)
            for a in all_anomalies
        ) / max(n, 1)
        pattern_weight = min(sum(pattern_acc.values()) / (max(n, 1) * 2.0), 0.5)
        raw_risk = min(anomaly_weight + pattern_weight, 1.0)

        # Cross-system outputs
        critical_count = self._timeline.critical_anomaly_count()
        znie_boost = min(critical_count * 0.08 + raw_risk * 0.15, 0.50)

        deception_sig_score = sum(
            v for k, v in pattern_acc.items()
            if any(sig.category == "deception" for sid, sig in BEHAVIORAL_SIGNATURES.items() if sig.name == k)
        )
        esa_mod = min(deception_sig_score * 0.05, 0.30)
        politigon = round(raw_risk * 8.0 + min(len(all_anomalies) * 0.1, 2.0), 2)

        escalation = self._timeline.escalation_detected()
        deception_detected = any(
            obs.behavior_type in (BehaviorType.DECEPTION, BehaviorType.INFORMATION_OPS)
            for obs in observations
        ) or deception_sig_score > 0.5

        matched_sorted = sorted(pattern_acc.items(), key=lambda x: x[1], reverse=True)

        # Risk band
        if raw_risk < 0.30:
            band = RiskBand.LOW
        elif raw_risk < 0.50:
            band = RiskBand.MODERATE
        elif raw_risk < 0.75:
            band = RiskBand.HIGH
        else:
            band = RiskBand.CRITICAL

        return BehavioralProfile(
            actor_id=actor_id,
            observation_count=n,
            timeline=self._timeline.entries,
            anomalies=all_anomalies,
            matched_patterns=matched_sorted,
            risk_score=round(raw_risk, 4),
            risk_band=band,
            dominant_behavior=dominant,
            escalation_detected=escalation,
            deception_detected=deception_detected,
            znie_entropy_boost=round(znie_boost, 4),
            esa_deception_modifier=round(esa_mod, 4),
            politigon_composite=round(politigon, 3),
        )

    def _empty_profile(self, actor_id: str) -> BehavioralProfile:
        return BehavioralProfile(
            actor_id=actor_id,
            observation_count=0,
            timeline=[],
            anomalies=[],
            matched_patterns=[],
            risk_score=0.0,
            risk_band=RiskBand.LOW,
            dominant_behavior=None,
            escalation_detected=False,
            deception_detected=False,
        )


def create_behavioral_profiler(
    signatures: Optional[Dict[str, BehavioralSignature]] = None,
) -> BehavioralProfiler:
    """Factory: create a BehavioralProfiler with optional custom signature set."""
    return BehavioralProfiler(signatures=signatures)
