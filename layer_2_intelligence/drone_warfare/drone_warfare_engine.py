"""
Drone Warfare Intelligence Engine (DWI) v1.0
Layer 2 Intelligence — M-175 / Stack AB

Open-source defensive analysis: pattern recognition from reported incidents,
swarm tactics classification, countermeasure effectiveness assessment, and
campaign trajectory modeling for strategic research and policy purposes.

DW-SAE  — Drone Warfare Systemic Analysis Engine (pattern + assessment)
DW-SAE-PSE — Predictive Simulation Engine add-on (escalation trajectories)
UnifiedLiveOpsIntelligenceSystem — liveops fusion interface

Cross-hooks: M-167 CPWI, M-011 geo_pol, M-182 GPE, M-006 conflict_resolution
"""

from __future__ import annotations

import hashlib
import math
import statistics
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class SwarmFormationType(str, Enum):
    DISPERSED     = "Dispersed"       # wide-area saturation
    COLUMN        = "Column"          # linear approach
    PINCER        = "Pincer"          # dual-axis convergence
    LAYERED       = "Layered"         # altitude-staggered echelon
    AUTONOMOUS    = "Autonomous"      # AI-coordinated, minimal radio
    DECOY_LEAD    = "Decoy-Lead"      # cheap decoys ahead of payload drones


class CountermeasureType(str, Enum):
    RF_JAMMING    = "RF Jamming"
    GPS_SPOOFING  = "GPS Spoofing"
    KINETIC       = "Kinetic Intercept"
    LASER_DEW     = "Laser DEW"
    NET_CAPTURE   = "Net Capture"
    CYBER_TAKEOVER = "Cyber Takeover"
    PHYSICAL_BARRIER = "Physical Barrier"


class ThreatCategory(str, Enum):
    RECONNAISSANCE  = "Reconnaissance"
    LOITERING_MUNITION = "Loitering Munition"
    SWARM_ATTACK    = "Swarm Attack"
    ELECTRONIC_WARFARE = "Electronic Warfare"
    LOGISTICS       = "Logistics Support"
    PROPAGANDA      = "Propaganda / PSYOP"


class EscalationTrajectory(str, Enum):
    STABLE      = "Stable"
    CREEPING    = "Creeping Escalation"
    RAPID       = "Rapid Escalation"
    DE_ESCALATING = "De-Escalating"
    PLATEAU     = "Plateau"


# ---------------------------------------------------------------------------
# Data types
# ---------------------------------------------------------------------------

@dataclass
class IncidentReport:
    """Single open-source drone incident."""
    incident_id: str
    theater: str                    # geographic theater
    date_ordinal: int               # days since epoch
    threat_category: ThreatCategory
    drone_count: int                # estimated fleet size
    altitude_m: float               # estimated operating altitude
    speed_kmh: float                # estimated speed
    payload_kg: float               # estimated payload
    countermeasure_used: Optional[CountermeasureType] = None
    intercept_success: bool = False
    source_credibility: float = 0.5  # 0-1


@dataclass
class SwarmTacticsProfile:
    formation: SwarmFormationType
    coordination_score: float       # 0-1 (autonomous=high, RF-directed=low)
    saturation_index: float         # drones per km² of attack front
    threat_level: float             # 0-10
    countermeasure_vulnerability: Dict[str, float]  # CountermeasureType → effectiveness


@dataclass
class TargetingPattern:
    theater: str
    pattern_hash: str               # SHA-256 of aggregated incident features
    mean_altitude_m: float
    mean_speed_kmh: float
    dominant_category: ThreatCategory
    attack_tempo_per_week: float
    confidence: float               # 0-1


@dataclass
class CountermeasureAssessment:
    countermeasure: CountermeasureType
    intercept_rate: float           # fraction of attempts successful
    cost_effectiveness: float       # 0-1 (low cost + high intercept = 1)
    altitude_range: Tuple[float, float]  # effective altitude band (m)
    speed_limit_kmh: float          # max drone speed it can handle
    notes: str


@dataclass
class CampaignTrajectory:
    theater: str
    periods: List[int]              # date ordinals
    strike_counts: List[int]        # incidents per period
    trend_slope: float              # positive = escalating
    forecast_3p: List[float]        # 3-period ahead forecast
    trajectory: EscalationTrajectory
    confidence: float


@dataclass
class BattleDamageAssessment:
    incident_id: str
    estimated_cep_m: float          # circular error probable
    area_effect_m2: float           # estimated effect radius²π
    infrastructure_risk: float      # 0-1
    casualty_risk: float            # 0-1 (normalized, open-source only)
    assessment_confidence: float    # 0-1 based on source quality


@dataclass
class DWIResult:
    """Master output of DW-SAE full analysis."""
    theater: str
    incidents_analyzed: int
    swarm_profile: Optional[SwarmTacticsProfile]
    targeting_pattern: Optional[TargetingPattern]
    countermeasure_rankings: List[CountermeasureAssessment]
    campaign_trajectory: Optional[CampaignTrajectory]
    threat_summary: str
    overall_threat_index: float     # 0-10

    # Cross-module outputs
    znie_entropy_boost: float = 0.0
    esa_deception_modifier: float = 1.0
    politigon_composite: float = 0.0


# ---------------------------------------------------------------------------
# 1. Swarm Tactics Analyzer
# ---------------------------------------------------------------------------

class SwarmTacticsAnalyzer:
    """
    Classifies swarm formation type and coordination from incident telemetry.
    Saturation index = drone_count / estimated attack front area.
    """

    # Coordination heuristics: (altitude_ratio, speed_ratio, count_threshold) → formation
    _FORMATION_RULES: List[Tuple[str, Any]] = [
        ("AUTONOMOUS",  lambda r: r["count"] >= 20 and r["speed"] < 80),
        ("SWARM_DENSE", lambda r: r["count"] >= 10 and r["altitude"] < 200),
        ("LAYERED",     lambda r: r["altitude_std"] > 150 and r["count"] >= 5),
        ("PINCER",      lambda r: r["count"] >= 6 and r["speed"] > 120),
        ("COLUMN",      lambda r: r["count"] < 6 and r["speed"] > 100),
        ("DECOY_LEAD",  lambda r: r["payload"] < 0.5 and r["count"] >= 3),
        ("DISPERSED",   lambda r: True),  # default
    ]

    _FORMATION_MAP = {
        "AUTONOMOUS":  SwarmFormationType.AUTONOMOUS,
        "SWARM_DENSE": SwarmFormationType.LAYERED,
        "LAYERED":     SwarmFormationType.LAYERED,
        "PINCER":      SwarmFormationType.PINCER,
        "COLUMN":      SwarmFormationType.COLUMN,
        "DECOY_LEAD":  SwarmFormationType.DECOY_LEAD,
        "DISPERSED":   SwarmFormationType.DISPERSED,
    }

    def analyze(self, incidents: List[IncidentReport]) -> SwarmTacticsProfile:
        if not incidents:
            return SwarmTacticsProfile(
                formation=SwarmFormationType.DISPERSED,
                coordination_score=0.0, saturation_index=0.0,
                threat_level=0.0, countermeasure_vulnerability={},
            )

        mean_count    = statistics.mean(r.drone_count for r in incidents)
        mean_altitude = statistics.mean(r.altitude_m for r in incidents)
        mean_speed    = statistics.mean(r.speed_kmh for r in incidents)
        mean_payload  = statistics.mean(r.payload_kg for r in incidents)
        alt_std       = statistics.stdev(r.altitude_m for r in incidents) if len(incidents) > 1 else 0.0

        row = {
            "count": mean_count, "altitude": mean_altitude,
            "speed": mean_speed, "payload": mean_payload,
            "altitude_std": alt_std,
        }

        formation_key = "DISPERSED"
        for key, rule in self._FORMATION_RULES:
            if rule(row):
                formation_key = key
                break

        formation = self._FORMATION_MAP[formation_key]

        # Coordination: autonomous swarms score high, RF-directed low
        coord = min(1.0, mean_count / 30.0 * 0.6 + (1 - mean_speed / 200.0) * 0.4)

        # Saturation: drone_count per ~10 km² assumed attack front
        saturation = min(10.0, mean_count / 10.0)

        # Threat: weighted composite
        threat = min(10.0, (
            (mean_count / 20.0) * 3.0 +
            (mean_payload / 5.0) * 3.0 +
            coord * 2.0 +
            (mean_speed / 200.0) * 2.0
        ))

        # Countermeasure vulnerability (0=immune, 1=fully vulnerable)
        vuln: Dict[str, float] = {
            CountermeasureType.RF_JAMMING.value:     max(0.0, 1.0 - coord * 0.8),
            CountermeasureType.GPS_SPOOFING.value:   max(0.0, 1.0 - coord * 0.6),
            CountermeasureType.KINETIC.value:        min(1.0, 1.0 / (saturation + 0.5)),
            CountermeasureType.LASER_DEW.value:      max(0.0, 1.0 - mean_speed / 300.0),
            CountermeasureType.NET_CAPTURE.value:    max(0.0, 1.0 - mean_speed / 250.0),
            CountermeasureType.CYBER_TAKEOVER.value: max(0.0, 1.0 - coord * 0.9),
        }

        return SwarmTacticsProfile(
            formation=formation,
            coordination_score=round(coord, 3),
            saturation_index=round(saturation, 3),
            threat_level=round(threat, 2),
            countermeasure_vulnerability=vuln,
        )


# ---------------------------------------------------------------------------
# 2. Drone Targeting Pattern Extractor
# ---------------------------------------------------------------------------

class DroneTargetingPatternExtractor:
    """
    Extracts targeting pattern signatures from a set of incident reports.
    Pattern hash = SHA-256 of (theater, dominant_category, mean_alt, mean_speed).
    """

    def extract(self, incidents: List[IncidentReport], theater: str) -> TargetingPattern:
        if not incidents:
            return TargetingPattern(
                theater=theater, pattern_hash="000000",
                mean_altitude_m=0.0, mean_speed_kmh=0.0,
                dominant_category=ThreatCategory.RECONNAISSANCE,
                attack_tempo_per_week=0.0, confidence=0.0,
            )

        mean_alt   = statistics.mean(r.altitude_m for r in incidents)
        mean_speed = statistics.mean(r.speed_kmh for r in incidents)

        # Dominant category by frequency
        cat_counts: Dict[str, int] = {}
        for r in incidents:
            cat_counts[r.threat_category.value] = cat_counts.get(r.threat_category.value, 0) + 1
        dominant_cat_str = max(cat_counts, key=lambda k: cat_counts[k])
        dominant_cat = ThreatCategory(dominant_cat_str)

        # Attack tempo: incidents per week from date span
        dates = sorted(r.date_ordinal for r in incidents)
        date_span_days = max(1, dates[-1] - dates[0])
        tempo = len(incidents) / (date_span_days / 7.0)

        # Pattern fingerprint
        fingerprint_str = f"{theater}:{dominant_cat_str}:{mean_alt:.0f}:{mean_speed:.0f}"
        pattern_hash = hashlib.sha256(fingerprint_str.encode()).hexdigest()[:16]

        # Confidence from source credibility
        mean_cred = statistics.mean(r.source_credibility for r in incidents)

        return TargetingPattern(
            theater=theater,
            pattern_hash=pattern_hash,
            mean_altitude_m=round(mean_alt, 1),
            mean_speed_kmh=round(mean_speed, 1),
            dominant_category=dominant_cat,
            attack_tempo_per_week=round(tempo, 2),
            confidence=round(mean_cred, 3),
        )


# ---------------------------------------------------------------------------
# 3. Countermeasure Classifier
# ---------------------------------------------------------------------------

class CountermeasureClassifier:
    """
    Assesses countermeasure effectiveness from intercept outcome data.
    Intercept rate = successful intercepts / total attempts.
    Cost-effectiveness penalizes expensive systems (kinetic >> laser).
    """

    _COST_INDEX: Dict[CountermeasureType, float] = {
        CountermeasureType.RF_JAMMING:      0.85,   # cheap, effective vs RF-guided
        CountermeasureType.GPS_SPOOFING:    0.75,
        CountermeasureType.KINETIC:         0.30,   # expensive per kill
        CountermeasureType.LASER_DEW:       0.60,   # high upfront, cheap per shot
        CountermeasureType.NET_CAPTURE:     0.50,
        CountermeasureType.CYBER_TAKEOVER:  0.70,
        CountermeasureType.PHYSICAL_BARRIER: 0.20,
    }

    _ALTITUDE_RANGES: Dict[CountermeasureType, Tuple[float, float]] = {
        CountermeasureType.RF_JAMMING:       (0, 3000),
        CountermeasureType.GPS_SPOOFING:     (0, 10000),
        CountermeasureType.KINETIC:          (0, 8000),
        CountermeasureType.LASER_DEW:        (0, 2000),
        CountermeasureType.NET_CAPTURE:      (0, 500),
        CountermeasureType.CYBER_TAKEOVER:   (0, 5000),
        CountermeasureType.PHYSICAL_BARRIER: (0, 100),
    }

    def assess(self, incidents: List[IncidentReport]) -> List[CountermeasureAssessment]:
        # Group by countermeasure used
        groups: Dict[CountermeasureType, List[IncidentReport]] = {}
        for r in incidents:
            if r.countermeasure_used:
                groups.setdefault(r.countermeasure_used, []).append(r)

        assessments: List[CountermeasureAssessment] = []
        for cm, group in groups.items():
            successes = sum(1 for r in group if r.intercept_success)
            intercept_rate = successes / len(group)
            cost_eff = self._COST_INDEX.get(cm, 0.5) * intercept_rate

            assessments.append(CountermeasureAssessment(
                countermeasure=cm,
                intercept_rate=round(intercept_rate, 3),
                cost_effectiveness=round(cost_eff, 3),
                altitude_range=self._ALTITUDE_RANGES.get(cm, (0, 1000)),
                speed_limit_kmh=300.0 if cm == CountermeasureType.LASER_DEW else 250.0,
                notes=f"{len(group)} engagements, {successes} successful",
            ))

        # Sort by cost-effectiveness descending
        assessments.sort(key=lambda a: a.cost_effectiveness, reverse=True)
        return assessments


# ---------------------------------------------------------------------------
# 4. Campaign Trajectory Modeler (Holt exponential smoothing)
# ---------------------------------------------------------------------------

class CampaignTrajectoryModeler:
    """
    Models campaign tempo over time using Holt double exponential smoothing.
    α=0.30 (level), β=0.10 (trend). Forecasts 3 periods ahead.
    """

    def __init__(self, alpha: float = 0.30, beta: float = 0.10) -> None:
        self.alpha = alpha
        self.beta = beta

    def model(self, theater: str, incidents: List[IncidentReport], period_days: int = 7) -> CampaignTrajectory:
        if not incidents:
            return CampaignTrajectory(
                theater=theater, periods=[], strike_counts=[],
                trend_slope=0.0, forecast_3p=[0.0, 0.0, 0.0],
                trajectory=EscalationTrajectory.STABLE, confidence=0.0,
            )

        # Bin incidents into periods
        dates = sorted(r.date_ordinal for r in incidents)
        t0 = dates[0]
        t_end = dates[-1]
        period_bins: Dict[int, int] = {}
        for r in incidents:
            p = (r.date_ordinal - t0) // period_days
            period_bins[p] = period_bins.get(p, 0) + 1

        max_period = (t_end - t0) // period_days
        periods = list(range(max_period + 1))
        counts  = [period_bins.get(p, 0) for p in periods]

        if len(counts) < 2:
            return CampaignTrajectory(
                theater=theater, periods=periods, strike_counts=counts,
                trend_slope=0.0, forecast_3p=[counts[0]] * 3,
                trajectory=EscalationTrajectory.STABLE, confidence=0.3,
            )

        # Holt smoothing
        level = float(counts[0])
        trend = float(counts[1] - counts[0])
        for c in counts[1:]:
            prev_level = level
            level = self.alpha * c + (1 - self.alpha) * (prev_level + trend)
            trend = self.beta * (level - prev_level) + (1 - self.beta) * trend

        forecast = [max(0.0, level + i * trend) for i in range(1, 4)]
        trend_slope = round(trend, 3)

        if abs(trend_slope) < 0.3:
            traj = EscalationTrajectory.STABLE
        elif trend_slope > 2.0:
            traj = EscalationTrajectory.RAPID
        elif trend_slope > 0.3:
            traj = EscalationTrajectory.CREEPING
        elif trend_slope < -0.3:
            traj = EscalationTrajectory.DE_ESCALATING
        else:
            traj = EscalationTrajectory.PLATEAU

        # Confidence from incident count and credibility
        mean_cred = statistics.mean(r.source_credibility for r in incidents)
        conf = min(0.9, len(incidents) / 20.0 * 0.6 + mean_cred * 0.4)

        return CampaignTrajectory(
            theater=theater,
            periods=[t0 + p * period_days for p in periods],
            strike_counts=counts,
            trend_slope=trend_slope,
            forecast_3p=[round(f, 2) for f in forecast],
            trajectory=traj,
            confidence=round(conf, 3),
        )


# ---------------------------------------------------------------------------
# 5. Battle Damage Assessment Engine
# ---------------------------------------------------------------------------

class BattleDamageAssessmentEngine:
    """
    Open-source BDA from reported strike parameters.
    CEP modeled as payload × speed factor.
    Area effect = π × (CEP_m)².
    """

    def assess(self, report: IncidentReport) -> BattleDamageAssessment:
        # CEP estimate: smaller/slower = more precise
        speed_factor = max(0.5, report.speed_kmh / 150.0)
        cep = max(5.0, report.payload_kg * 8.0 * speed_factor)

        # Area effect
        area = math.pi * (cep ** 2)

        # Infrastructure and casualty risk (normalized, open-source heuristics)
        infra_risk = min(1.0, report.payload_kg / 20.0 * 0.7 + (1 - report.altitude_m / 3000.0) * 0.3)
        cas_risk   = min(1.0, infra_risk * 0.6 + report.drone_count / 50.0 * 0.4)

        conf = report.source_credibility * (0.5 + len(report.incident_id) / 20.0 * 0.5)
        conf = min(0.9, conf)

        return BattleDamageAssessment(
            incident_id=report.incident_id,
            estimated_cep_m=round(cep, 1),
            area_effect_m2=round(area, 1),
            infrastructure_risk=round(infra_risk, 3),
            casualty_risk=round(cas_risk, 3),
            assessment_confidence=round(conf, 3),
        )


# ---------------------------------------------------------------------------
# 6. DW-SAE: Drone Warfare Systemic Analysis Engine
# ---------------------------------------------------------------------------

class DroneWarfareSystemicAnalysisEngine:
    """
    DW-SAE — Stack AB entry point for drone warfare intelligence.
    Runs the full analysis pipeline on a set of open-source incidents.
    """

    def __init__(self) -> None:
        self.swarm_analyzer    = SwarmTacticsAnalyzer()
        self.pattern_extractor = DroneTargetingPatternExtractor()
        self.cm_classifier     = CountermeasureClassifier()
        self.trajectory_modeler = CampaignTrajectoryModeler()
        self.bda_engine        = BattleDamageAssessmentEngine()

    def analyze(self, incidents: List[IncidentReport], theater: str = "unknown") -> DWIResult:
        swarm    = self.swarm_analyzer.analyze(incidents)
        pattern  = self.pattern_extractor.extract(incidents, theater)
        cms      = self.cm_classifier.assess(incidents)
        traj     = self.trajectory_modeler.model(theater, incidents)
        bdas     = [self.bda_engine.assess(r) for r in incidents]

        # Overall threat index
        threat_idx = min(10.0, (
            swarm.threat_level * 0.35 +
            pattern.attack_tempo_per_week * 0.3 +
            (traj.trend_slope * 2.0 if traj.trend_slope > 0 else 0.0) * 0.2 +
            (statistics.mean(b.casualty_risk for b in bdas) * 10.0 if bdas else 0.0) * 0.15
        ))

        # Cross-module outputs
        znie_entropy = min(1.0, threat_idx / 10.0 * 0.5)
        esa_mod = 0.85 if threat_idx > 7.0 else 1.0

        threat_summary = (
            f"Theater: {theater} | Threat Index: {threat_idx:.1f}/10 | "
            f"Formation: {swarm.formation.value} | "
            f"Trajectory: {traj.trajectory.value} | "
            f"Tempo: {pattern.attack_tempo_per_week:.1f}/wk"
        )

        return DWIResult(
            theater=theater,
            incidents_analyzed=len(incidents),
            swarm_profile=swarm,
            targeting_pattern=pattern,
            countermeasure_rankings=cms,
            campaign_trajectory=traj,
            threat_summary=threat_summary,
            overall_threat_index=round(threat_idx, 2),
            znie_entropy_boost=round(znie_entropy, 3),
            esa_deception_modifier=esa_mod,
            politigon_composite=round(threat_idx, 2),
        )


# ---------------------------------------------------------------------------
# 7. DW-SAE-PSE: Predictive Simulation Engine
# ---------------------------------------------------------------------------

@dataclass
class EscalationSimResult:
    theater: str
    steps: int
    party_a_force: List[float]      # relative force levels over time
    party_b_force: List[float]
    equilibrium_a: float
    equilibrium_b: float
    trajectory: EscalationTrajectory
    conflict_risk: float            # 0-1


class DW_SAE_PSE:
    """
    Predictive Simulation Engine — Richardson arms-race model for drone
    escalation dynamics between two parties.

    dx/dt = a*y - b*x + g  (Party A: reacts to B's drones, self-restraint, grievance)
    dy/dt = c*x - d*y + h  (Party B: reacts to A's drones, self-restraint, grievance)
    """

    def simulate(
        self,
        theater: str,
        x0: float = 10.0,       # Party A initial drone force level
        y0: float = 8.0,        # Party B initial drone force level
        a: float = 0.5,         # A's reaction to B
        b: float = 0.3,         # A's self-restraint
        g: float = 2.0,         # A's grievance/ambition
        c: float = 0.4,         # B's reaction to A
        d: float = 0.35,        # B's self-restraint
        h: float = 1.5,         # B's grievance/ambition
        steps: int = 20,
        dt: float = 0.5,
    ) -> EscalationSimResult:
        x, y = x0, y0
        xs = [x]
        ys = [y]

        for _ in range(steps - 1):
            dx = (a * y - b * x + g) * dt
            dy = (c * x - d * y + h) * dt
            x = max(0.0, x + dx)
            y = max(0.0, y + dy)
            xs.append(round(x, 2))
            ys.append(round(y, 2))

        # Richardson equilibrium: denom = b*d - a*c
        denom = b * d - a * c
        if abs(denom) < 1e-6:
            eq_a = eq_b = float("inf")
        else:
            eq_a = max(0.0, (d * g + a * h) / denom)
            eq_b = max(0.0, (b * h + c * g) / denom)

        # Trajectory from final slope
        slope_a = xs[-1] - xs[-2] if len(xs) > 1 else 0.0
        if slope_a > 2.0:
            traj = EscalationTrajectory.RAPID
        elif slope_a > 0.3:
            traj = EscalationTrajectory.CREEPING
        elif slope_a < -0.3:
            traj = EscalationTrajectory.DE_ESCALATING
        else:
            traj = EscalationTrajectory.STABLE

        conflict_risk = min(1.0, (xs[-1] + ys[-1]) / (x0 + y0 + 0.1) * 0.5)

        return EscalationSimResult(
            theater=theater,
            steps=steps,
            party_a_force=xs,
            party_b_force=ys,
            equilibrium_a=round(eq_a, 2) if eq_a != float("inf") else -1.0,
            equilibrium_b=round(eq_b, 2) if eq_b != float("inf") else -1.0,
            trajectory=traj,
            conflict_risk=round(conflict_risk, 3),
        )


# ---------------------------------------------------------------------------
# 8. Unified LiveOps Intelligence System
# ---------------------------------------------------------------------------

@dataclass
class LiveOpsIntelligence:
    """Fused liveops picture from multiple incident streams."""
    active_theaters: List[str]
    total_incidents_24h: int
    highest_threat_theater: str
    highest_threat_index: float
    dominant_formation_global: SwarmFormationType
    critical_countermeasure_gap: Optional[str]
    znie_entropy_composite: float


class UnifiedLiveOpsIntelligenceSystem:
    """
    Fuses DW-SAE results across multiple theaters into a unified
    operational picture.
    """

    def __init__(self) -> None:
        self._dw_sae = DroneWarfareSystemicAnalysisEngine()

    def fuse(
        self,
        theater_incidents: Dict[str, List[IncidentReport]],
    ) -> LiveOpsIntelligence:
        results: Dict[str, DWIResult] = {}
        for theater, incidents in theater_incidents.items():
            results[theater] = self._dw_sae.analyze(incidents, theater)

        if not results:
            return LiveOpsIntelligence(
                active_theaters=[], total_incidents_24h=0,
                highest_threat_theater="none", highest_threat_index=0.0,
                dominant_formation_global=SwarmFormationType.DISPERSED,
                critical_countermeasure_gap=None, znie_entropy_composite=0.0,
            )

        highest = max(results.items(), key=lambda kv: kv[1].overall_threat_index)
        total   = sum(r.incidents_analyzed for r in results.values())

        # Global dominant formation
        formations = [r.swarm_profile.formation for r in results.values() if r.swarm_profile]
        dom_form = max(set(formations), key=formations.count) if formations else SwarmFormationType.DISPERSED

        # Countermeasure gap: find CM with lowest cost-effectiveness globally
        all_cms: List[CountermeasureAssessment] = []
        for r in results.values():
            all_cms.extend(r.countermeasure_rankings)
        gap = None
        if all_cms:
            worst = min(all_cms, key=lambda cm: cm.cost_effectiveness)
            if worst.cost_effectiveness < 0.3:
                gap = worst.countermeasure.value

        entropy_composite = statistics.mean(r.znie_entropy_boost for r in results.values())

        return LiveOpsIntelligence(
            active_theaters=list(results.keys()),
            total_incidents_24h=total,
            highest_threat_theater=highest[0],
            highest_threat_index=round(highest[1].overall_threat_index, 2),
            dominant_formation_global=dom_form,
            critical_countermeasure_gap=gap,
            znie_entropy_composite=round(entropy_composite, 3),
        )


# ---------------------------------------------------------------------------
# Factory
# ---------------------------------------------------------------------------

def create_drone_warfare_engine() -> DroneWarfareSystemicAnalysisEngine:
    return DroneWarfareSystemicAnalysisEngine()


def create_pse() -> DW_SAE_PSE:
    return DW_SAE_PSE()


def create_liveops_system() -> UnifiedLiveOpsIntelligenceSystem:
    return UnifiedLiveOpsIntelligenceSystem()
