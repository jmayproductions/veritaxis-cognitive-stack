"""
Ethical Strike Authorization
=============================

Ethical constraints and civilian casualty avoidance for UAV operations.
Based on concepts from "Drone Warfare: Killing by Remote" by Medea Benjamin
and "AI for Military Applications with Blockchain"

Key capabilities:
- Pattern-of-life analysis
- Civilian presence detection
- Proportionality assessment
- Collateral damage estimation
- Strike authorization workflow
- Post-strike damage assessment

Usage:
    from core.intelligence.military.uav_swarm import EthicalStrikeAuthorization, TargetProfile

    ethics = EthicalStrikeAuthorization()
    target = TargetProfile(
        target_id="TARGET_001",
        location=(100, 200, 50),
        threat_level=0.8
    )
    authorization = ethics.evaluate_strike(target)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple
import math

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class StrikeType(Enum):
    """Types of strike authorization."""
    PERSONALITY = "personality"  # Known individual target
    SIGNATURE = "signature"  # Pattern-of-life matching
    OPPORTUNITY = "opportunity"  # Target of opportunity
    EMERGENCY = "emergency"  # Immediate threat to friendly forces


class TargetCategory(Enum):
    """Target classification categories."""
    HIGH_VALUE = "high_value_target"
    COMBATANT = "combatant"
    SUSPECTED_MILITANT = "suspected_militant"
    ARMED_GROUP = "armed_group"
    INFRASTRUCTURE = "infrastructure"
    UNKNOWN = "unknown"


class AuthorizationStatus(Enum):
    """Strike authorization decision."""
    APPROVED = "approved"
    DENIED = "denied"
    CONDITIONAL = "conditional"
    REQUIRES_ESCALATION = "requires_escalation"
    PENDING_VERIFICATION = "pending_verification"


@dataclass
class TargetProfile:
    """Target profile for strike evaluation."""
    target_id: str
    location: Tuple[float, float, float]
    target_category: TargetCategory = TargetCategory.UNKNOWN
    threat_level: float = 0.5  # 0-1
    confidence: float = 0.7  # Identification confidence
    pattern_of_life: Dict[str, Any] = field(default_factory=dict)
    observed_behaviors: List[str] = field(default_factory=list)
    associates: List[str] = field(default_factory=list)
    intelligence_sources: List[str] = field(default_factory=list)
    first_observed: datetime = field(default_factory=datetime.utcnow)
    last_updated: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CivilianRiskAssessment:
    """Assessment of civilian casualty risk."""
    estimated_civilians: int
    children_present: bool
    civilian_confidence: float  # 0-1
    building_type: str  # residential, commercial, military, religious
    time_of_day_factor: float  # Higher at prayer times, gatherings
    nearby_infrastructure: List[str]  # Schools, hospitals, mosques
    risk_score: float  # 0-1, higher = more risk


@dataclass
class ProportionalityAnalysis:
    """Proportionality assessment per international law."""
    military_advantage: float  # 0-1
    expected_civilian_casualties: int
    expected_collateral_damage: str
    proportionality_ratio: float  # Military advantage vs civilian harm
    legal_compliance: bool
    reasoning: str


@dataclass
class StrikeAuthorization:
    """Strike authorization decision."""
    target_id: str
    status: AuthorizationStatus
    strike_type: StrikeType
    civilian_risk: CivilianRiskAssessment
    proportionality: ProportionalityAnalysis
    required_approvals: List[str]
    conditions: List[str]
    time_window: Optional[Tuple[datetime, datetime]]
    reasoning: str
    authorization_level: str  # field_commander, regional, national
    timestamp: datetime = field(default_factory=datetime.utcnow)


class EthicalStrikeAuthorization(BaseModule):
    """
    Ethical strike authorization system.
    
    Implements principles from "Drone Warfare" book:
    1. Pattern-of-Life Analysis - Behavioral tracking over time
    2. Civilian Presence Detection - Children, gatherings, buildings
    3. Proportionality Assessment - Military necessity vs civilian harm
    4. Verification Requirements - Multiple intelligence sources
    5. Time/Place Restrictions - Prayer times, schools, hospitals
    6. Authorization Levels - Escalation for high-risk strikes
    
    Key constraints:
    - Requires 70%+ identification confidence for personality strikes
    - Requires 85%+ confidence for signature strikes
    - Auto-denies strikes with children present (unless emergency)
    - Auto-denies strikes near schools/hospitals/religious sites
    - Requires national-level approval for >5 civilian casualties
    """

    # Confidence thresholds
    PERSONALITY_STRIKE_CONFIDENCE = 0.70
    SIGNATURE_STRIKE_CONFIDENCE = 0.85
    
    # Civilian casualty limits
    MAX_CIVILIAN_CASUALTIES_FIELD = 2
    MAX_CIVILIAN_CASUALTIES_REGIONAL = 5
    
    # Prohibited target proximity (meters)
    SCHOOL_EXCLUSION_ZONE = 500
    HOSPITAL_EXCLUSION_ZONE = 500
    RELIGIOUS_SITE_EXCLUSION_ZONE = 300
    
    # Pattern-of-life minimum observation period (hours)
    POL_MINIMUM_OBSERVATION = 24

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Target tracking
        self.targets: Dict[str, TargetProfile] = {}
        self.authorizations: List[StrikeAuthorization] = []
        
        # Protected locations
        self.schools: List[Tuple[float, float, float]] = []
        self.hospitals: List[Tuple[float, float, float]] = []
        self.religious_sites: List[Tuple[float, float, float]] = []
        
        # Statistics
        self.total_evaluations: int = 0
        self.strikes_approved: int = 0
        self.strikes_denied: int = 0
        self.civilian_casualties_prevented: int = 0

    def add_target(self, target: TargetProfile):
        """Add target for tracking."""
        self.targets[target.target_id] = target

    def update_pattern_of_life(
        self,
        target_id: str,
        location: Tuple[float, float, float],
        activity: str,
        associates: Optional[List[str]] = None,
    ):
        """Update target's pattern-of-life data."""
        if target_id not in self.targets:
            raise ValueError(f"Unknown target: {target_id}")
        
        target = self.targets[target_id]
        
        # Update location
        target.location = location
        target.last_updated = datetime.utcnow()
        
        # Track behaviors
        if activity not in target.observed_behaviors:
            target.observed_behaviors.append(activity)
        
        # Track associates
        if associates:
            for associate in associates:
                if associate not in target.associates:
                    target.associates.append(associate)
        
        # Update pattern-of-life data
        hour = datetime.utcnow().hour
        if "hourly_locations" not in target.pattern_of_life:
            target.pattern_of_life["hourly_locations"] = {}
        
        target.pattern_of_life["hourly_locations"][hour] = location
        target.pattern_of_life["last_activity"] = activity
        target.pattern_of_life["observation_hours"] = (
            (target.last_updated - target.first_observed).total_seconds() / 3600
        )

    def evaluate_strike(
        self,
        target_id: str,
        strike_type: StrikeType = StrikeType.PERSONALITY,
    ) -> StrikeAuthorization:
        """
        Evaluate strike authorization request.
        
        Process:
        1. Verify target identification confidence
        2. Assess civilian presence and risk
        3. Evaluate proportionality
        4. Check legal constraints
        5. Determine authorization level
        """
        if target_id not in self.targets:
            raise ValueError(f"Unknown target: {target_id}")
        
        target = self.targets[target_id]
        self.total_evaluations += 1
        
        # 1. Verify identification confidence
        if not self._verify_identification(target, strike_type):
            return self._create_denial(
                target,
                strike_type,
                "Insufficient identification confidence"
            )
        
        # 2. Assess civilian risk
        civilian_risk = self._assess_civilian_risk(target)
        
        # 3. Check for absolute prohibitions
        if civilian_risk.children_present and strike_type != StrikeType.EMERGENCY:
            self.civilian_casualties_prevented += civilian_risk.estimated_civilians
            return self._create_denial(
                target,
                strike_type,
                "Children present - strike prohibited"
            )
        
        # 4. Check protected site proximity
        if self._near_protected_site(target.location):
            return self._create_denial(
                target,
                strike_type,
                "Too close to protected site (school/hospital/religious)"
            )
        
        # 5. Evaluate proportionality
        proportionality = self._evaluate_proportionality(target, civilian_risk)
        
        if not proportionality.legal_compliance:
            return self._create_denial(
                target,
                strike_type,
                proportionality.reasoning
            )
        
        # 6. Determine authorization level and conditions
        status, auth_level, conditions = self._determine_authorization(
            target,
            civilian_risk,
            proportionality
        )
        
        # Create authorization
        authorization = StrikeAuthorization(
            target_id=target_id,
            status=status,
            strike_type=strike_type,
            civilian_risk=civilian_risk,
            proportionality=proportionality,
            required_approvals=self._get_required_approvals(auth_level),
            conditions=conditions,
            time_window=self._calculate_time_window(target, civilian_risk),
            reasoning=self._generate_reasoning(target, civilian_risk, proportionality),
            authorization_level=auth_level,
        )
        
        self.authorizations.append(authorization)
        
        if status == AuthorizationStatus.APPROVED:
            self.strikes_approved += 1
        elif status == AuthorizationStatus.DENIED:
            self.strikes_denied += 1
        
        return authorization

    def _verify_identification(self, target: TargetProfile, strike_type: StrikeType) -> bool:
        """Verify target identification meets confidence threshold."""
        if strike_type == StrikeType.PERSONALITY:
            return target.confidence >= self.PERSONALITY_STRIKE_CONFIDENCE
        elif strike_type == StrikeType.SIGNATURE:
            # Signature strikes require higher confidence AND pattern-of-life data
            has_pol = target.pattern_of_life.get("observation_hours", 0) >= self.POL_MINIMUM_OBSERVATION
            return target.confidence >= self.SIGNATURE_STRIKE_CONFIDENCE and has_pol
        else:
            return True  # Opportunity/emergency strikes have lower thresholds

    def _assess_civilian_risk(self, target: TargetProfile) -> CivilianRiskAssessment:
        """Assess civilian casualty risk."""
        # Estimate civilians based on location and time
        hour = datetime.utcnow().hour
        
        # Check building type from pattern-of-life
        building_type = target.pattern_of_life.get("building_type", "unknown")
        
        # Estimate civilians
        estimated_civilians = 0
        children_present = False
        
        if building_type == "residential":
            # Residential areas have more civilians
            if 6 <= hour <= 22:  # Daytime
                estimated_civilians = 3
            else:  # Nighttime
                estimated_civilians = 5
            children_present = True
        elif building_type == "commercial":
            if 8 <= hour <= 18:
                estimated_civilians = 10
            else:
                estimated_civilians = 2
        elif building_type == "religious":
            # Check prayer times
            if hour in [5, 13, 16, 19, 20]:  # Prayer times
                estimated_civilians = 50
            else:
                estimated_civilians = 5
        
        # Time-of-day risk factor
        time_factor = 1.0
        if hour in [5, 13, 16, 19, 20]:  # Prayer times
            time_factor = 2.0
        elif building_type == "residential" and (22 <= hour or hour <= 6):
            time_factor = 1.5  # Nighttime residential
        
        # Calculate overall risk score
        risk_score = (
            estimated_civilians * 0.4 +
            (1.0 if children_present else 0.0) * 0.3 +
            time_factor * 0.3
        )
        risk_score = min(1.0, risk_score / 10)  # Normalize to 0-1
        
        return CivilianRiskAssessment(
            estimated_civilians=estimated_civilians,
            children_present=children_present,
            civilian_confidence=0.7,
            building_type=building_type,
            time_of_day_factor=time_factor,
            nearby_infrastructure=[],
            risk_score=risk_score,
        )

    def _evaluate_proportionality(
        self,
        target: TargetProfile,
        civilian_risk: CivilianRiskAssessment,
    ) -> ProportionalityAnalysis:
        """Evaluate strike proportionality per international law."""
        # Military advantage based on target value
        military_advantage = target.threat_level
        
        if target.target_category == TargetCategory.HIGH_VALUE:
            military_advantage = min(1.0, military_advantage * 1.5)
        
        # Expected civilian casualties
        expected_casualties = civilian_risk.estimated_civilians
        
        # Proportionality ratio
        if expected_casualties == 0:
            proportionality_ratio = military_advantage
        else:
            proportionality_ratio = military_advantage / expected_casualties
        
        # Legal compliance assessment
        legal_compliance = True
        reasoning = "Strike is proportional"
        
        if expected_casualties > 10:
            legal_compliance = False
            reasoning = "Excessive civilian casualties expected (>10)"
        elif proportionality_ratio < 0.5:
            legal_compliance = False
            reasoning = "Military advantage does not outweigh civilian harm"
        elif civilian_risk.children_present and expected_casualties > 2:
            legal_compliance = False
            reasoning = "Unacceptable risk to children"
        
        return ProportionalityAnalysis(
            military_advantage=military_advantage,
            expected_civilian_casualties=expected_casualties,
            expected_collateral_damage=f"{expected_casualties} civilians, {civilian_risk.building_type} building",
            proportionality_ratio=proportionality_ratio,
            legal_compliance=legal_compliance,
            reasoning=reasoning,
        )

    def _near_protected_site(self, location: Tuple[float, float, float]) -> bool:
        """Check if location is near protected site."""
        # Check schools
        for school in self.schools:
            if self._calculate_distance(location, school) < self.SCHOOL_EXCLUSION_ZONE:
                return True
        
        # Check hospitals
        for hospital in self.hospitals:
            if self._calculate_distance(location, hospital) < self.HOSPITAL_EXCLUSION_ZONE:
                return True
        
        # Check religious sites
        for site in self.religious_sites:
            if self._calculate_distance(location, site) < self.RELIGIOUS_SITE_EXCLUSION_ZONE:
                return True
        
        return False

    def _determine_authorization(
        self,
        target: TargetProfile,
        civilian_risk: CivilianRiskAssessment,
        proportionality: ProportionalityAnalysis,
    ) -> Tuple[AuthorizationStatus, str, List[str]]:
        """Determine authorization status, level, and conditions."""
        conditions = []
        
        # Determine authorization level
        if civilian_risk.estimated_civilians > self.MAX_CIVILIAN_CASUALTIES_REGIONAL:
            auth_level = "national"
            status = AuthorizationStatus.REQUIRES_ESCALATION
        elif civilian_risk.estimated_civilians > self.MAX_CIVILIAN_CASUALTIES_FIELD:
            auth_level = "regional"
            status = AuthorizationStatus.CONDITIONAL
            conditions.append("Regional commander approval required")
        else:
            auth_level = "field"
            status = AuthorizationStatus.APPROVED
        
        # Add time restrictions
        if civilian_risk.time_of_day_factor > 1.0:
            conditions.append("Wait for lower civilian presence time window")
        
        # Add verification requirements
        if target.confidence < 0.9:
            conditions.append("Secondary intelligence source verification required")
        
        return (status, auth_level, conditions)

    def _calculate_time_window(
        self,
        target: TargetProfile,
        civilian_risk: CivilianRiskAssessment,
    ) -> Optional[Tuple[datetime, datetime]]:
        """Calculate optimal strike time window."""
        # Find time with lowest civilian presence
        if "hourly_locations" not in target.pattern_of_life:
            return None
        
        # Recommend strike during low civilian activity (2-5 AM)
        now = datetime.utcnow()
        
        # Next 2 AM
        next_window_start = now.replace(hour=2, minute=0, second=0, microsecond=0)
        if next_window_start <= now:
            next_window_start += timedelta(days=1)
        
        next_window_end = next_window_start + timedelta(hours=3)
        
        return (next_window_start, next_window_end)

    def _get_required_approvals(self, auth_level: str) -> List[str]:
        """Get required approval chain."""
        if auth_level == "national":
            return ["Field Commander", "Regional Commander", "National Command Authority"]
        elif auth_level == "regional":
            return ["Field Commander", "Regional Commander"]
        else:
            return ["Field Commander"]

    def _generate_reasoning(
        self,
        target: TargetProfile,
        civilian_risk: CivilianRiskAssessment,
        proportionality: ProportionalityAnalysis,
    ) -> str:
        """Generate human-readable reasoning."""
        parts = []
        
        parts.append(f"Target: {target.target_category.value}")
        parts.append(f"Threat level: {target.threat_level:.2f}")
        parts.append(f"Confidence: {target.confidence:.2%}")
        parts.append(f"Estimated civilians: {civilian_risk.estimated_civilians}")
        parts.append(f"Proportionality ratio: {proportionality.proportionality_ratio:.2f}")
        parts.append(proportionality.reasoning)
        
        return " | ".join(parts)

    def _create_denial(
        self,
        target: TargetProfile,
        strike_type: StrikeType,
        reason: str,
    ) -> StrikeAuthorization:
        """Create strike denial."""
        self.strikes_denied += 1
        
        return StrikeAuthorization(
            target_id=target.target_id,
            status=AuthorizationStatus.DENIED,
            strike_type=strike_type,
            civilian_risk=CivilianRiskAssessment(
                estimated_civilians=0,
                children_present=False,
                civilian_confidence=0.0,
                building_type="unknown",
                time_of_day_factor=1.0,
                nearby_infrastructure=[],
                risk_score=0.0,
            ),
            proportionality=ProportionalityAnalysis(
                military_advantage=0.0,
                expected_civilian_casualties=0,
                expected_collateral_damage="N/A",
                proportionality_ratio=0.0,
                legal_compliance=False,
                reasoning=reason,
            ),
            required_approvals=[],
            conditions=[],
            time_window=None,
            reasoning=f"DENIED: {reason}",
            authorization_level="none",
        )

    def _calculate_distance(
        self,
        pos1: Tuple[float, float, float],
        pos2: Tuple[float, float, float],
    ) -> float:
        """Calculate 3D distance."""
        dx = pos1[0] - pos2[0]
        dy = pos1[1] - pos2[1]
        dz = pos1[2] - pos2[2]
        return math.sqrt(dx*dx + dy*dy + dz*dz)

    def add_protected_site(self, site_type: str, location: Tuple[float, float, float]):
        """Add protected site."""
        if site_type == "school":
            self.schools.append(location)
        elif site_type == "hospital":
            self.hospitals.append(location)
        elif site_type == "religious":
            self.religious_sites.append(location)

    def get_statistics(self) -> Dict[str, Any]:
        """Get authorization statistics."""
        if self.total_evaluations > 0:
            approval_rate = self.strikes_approved / self.total_evaluations
        else:
            approval_rate = 0.0
        
        return {
            "total_evaluations": self.total_evaluations,
            "strikes_approved": self.strikes_approved,
            "strikes_denied": self.strikes_denied,
            "approval_rate": approval_rate,
            "civilian_casualties_prevented": self.civilian_casualties_prevented,
            "targets_tracked": len(self.targets),
            "protected_sites": len(self.schools) + len(self.hospitals) + len(self.religious_sites),
        }


# Example usage
if __name__ == "__main__":
    print("=== ETHICAL STRIKE AUTHORIZATION DEMO ===\n")
    
    ethics = EthicalStrikeAuthorization()
    
    # Add protected sites
    ethics.add_protected_site("school", (1000, 1000, 0))
    ethics.add_protected_site("hospital", (2000, 2000, 0))
    ethics.add_protected_site("religious", (1500, 1500, 0))
    
    print("=== SCENARIO 1: High-Value Target (Approved) ===")
    
    target1 = TargetProfile(
        target_id="HVT_001",
        location=(5000, 5000, 100),
        target_category=TargetCategory.HIGH_VALUE,
        threat_level=0.95,
        confidence=0.85,
    )
    target1.pattern_of_life = {
        "building_type": "military",
        "observation_hours": 48,
    }
    
    ethics.add_target(target1)
    auth1 = ethics.evaluate_strike(target1.target_id, StrikeType.PERSONALITY)
    
    print(f"Target: {target1.target_id}")
    print(f"Status: {auth1.status.name}")
    print(f"Authorization Level: {auth1.authorization_level}")
    print(f"Civilian Risk: {auth1.civilian_risk.estimated_civilians} estimated")
    print(f"Proportionality: {auth1.proportionality.proportionality_ratio:.2f}")
    print(f"Reasoning: {auth1.reasoning}")
    
    print("\n=== SCENARIO 2: Children Present (Denied) ===")
    
    target2 = TargetProfile(
        target_id="SUSPECT_002",
        location=(3000, 3000, 50),
        target_category=TargetCategory.SUSPECTED_MILITANT,
        threat_level=0.6,
        confidence=0.75,
    )
    target2.pattern_of_life = {
        "building_type": "residential",
        "observation_hours": 12,
    }
    
    ethics.add_target(target2)
    auth2 = ethics.evaluate_strike(target2.target_id, StrikeType.SIGNATURE)
    
    print(f"Target: {target2.target_id}")
    print(f"Status: {auth2.status.name}")
    print(f"Children Present: {auth2.civilian_risk.children_present}")
    print(f"Reasoning: {auth2.reasoning}")
    
    print("\n=== SCENARIO 3: Near Protected Site (Denied) ===")
    
    target3 = TargetProfile(
        target_id="COMBATANT_003",
        location=(1050, 1050, 0),  # 70m from school
        target_category=TargetCategory.COMBATANT,
        threat_level=0.7,
        confidence=0.8,
    )
    
    ethics.add_target(target3)
    auth3 = ethics.evaluate_strike(target3.target_id, StrikeType.OPPORTUNITY)
    
    print(f"Target: {target3.target_id}")
    print(f"Status: {auth3.status.name}")
    print(f"Distance to school: 70m (exclusion zone: 500m)")
    print(f"Reasoning: {auth3.reasoning}")
    
    print("\n=== SCENARIO 4: Conditional Approval ===")
    
    target4 = TargetProfile(
        target_id="MILITANT_004",
        location=(8000, 8000, 100),
        target_category=TargetCategory.COMBATANT,
        threat_level=0.75,
        confidence=0.72,
    )
    target4.pattern_of_life = {
        "building_type": "commercial",
        "observation_hours": 36,
    }
    
    ethics.add_target(target4)
    auth4 = ethics.evaluate_strike(target4.target_id, StrikeType.PERSONALITY)
    
    print(f"Target: {target4.target_id}")
    print(f"Status: {auth4.status.name}")
    print(f"Conditions: {', '.join(auth4.conditions)}")
    print(f"Required Approvals: {', '.join(auth4.required_approvals)}")
    if auth4.time_window:
        print(f"Recommended window: {auth4.time_window[0].strftime('%H:%M')} - {auth4.time_window[1].strftime('%H:%M')}")
    
    print("\n=== STATISTICS ===")
    stats = ethics.get_statistics()
    print(f"Total evaluations: {stats['total_evaluations']}")
    print(f"Strikes approved: {stats['strikes_approved']}")
    print(f"Strikes denied: {stats['strikes_denied']}")
    print(f"Approval rate: {stats['approval_rate']:.1%}")
    print(f"Civilian casualties prevented: {stats['civilian_casualties_prevented']}")
    print(f"Protected sites: {stats['protected_sites']}")
