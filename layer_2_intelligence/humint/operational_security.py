"""
Operational Security (OPSEC)
=============================

Operational security measures including surveillance detection,
counter-surveillance, threat assessment, and security protocols.

Based on CIA/FBI/MI6 OPSEC tradecraft.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any, Set
from uuid import uuid4


class ThreatType(Enum):
    """Types of operational threats"""
    SURVEILLANCE = "surveillance"
    TECHNICAL_MONITORING = "technical_monitoring"
    INFILTRATION = "infiltration"
    COMPROMISE = "compromise"
    COUNTER_INTELLIGENCE = "counter_intelligence"
    PHYSICAL_ATTACK = "physical_attack"


class SurveillanceType(Enum):
    """Types of surveillance"""
    FOOT = "foot_surveillance"
    VEHICLE = "vehicle_surveillance"
    STATIC = "static_surveillance"
    TECHNICAL = "technical_surveillance"
    AERIAL = "aerial_surveillance"


class CountermeasureType(Enum):
    """Operational security countermeasures"""
    SURVEILLANCE_DETECTION = "surveillance_detection"
    ROUTE_VARIATION = "route_variation"
    COMMUNICATION_SECURITY = "communication_security"
    PHYSICAL_SECURITY = "physical_security"
    COMPARTMENTALIZATION = "compartmentalization"
    COVER_MAINTENANCE = "cover_maintenance"


@dataclass
class ThreatVector:
    """Potential operational threat"""
    threat_id: str = field(default_factory=lambda: str(uuid4()))
    threat_type: ThreatType = ThreatType.SURVEILLANCE
    
    # Source
    threat_actor: str = ""
    capability_level: str = "moderate"  # low, moderate, high, advanced
    
    # Assessment
    likelihood: float = 0.5  # 0.0-1.0
    impact: float = 0.5  # 0.0-1.0
    risk_score: float = 0.25  # likelihood * impact
    
    # Indicators
    indicators: List[str] = field(default_factory=list)
    observed_activity: List[str] = field(default_factory=list)
    
    # Mitigation
    countermeasures: List[CountermeasureType] = field(default_factory=list)
    mitigation_status: str = "planning"  # planning, implementing, active


@dataclass
class SurveillanceDetectionRoute:
    """Route designed to detect surveillance"""
    route_id: str = field(default_factory=lambda: str(uuid4()))
    route_name: str = ""
    
    # Route design
    start_location: str = ""
    end_location: str = ""
    waypoints: List[str] = field(default_factory=list)
    
    # Detection features
    chokepoints: List[str] = field(default_factory=list)  # Narrow passages to expose tails
    surveillance_traps: List[str] = field(default_factory=list)  # Dead ends, loops
    vantage_points: List[str] = field(default_factory=list)  # Observation posts
    
    # Timing
    expected_duration_minutes: int = 30
    critical_time_windows: List[Dict[str, Any]] = field(default_factory=list)
    
    # Effectiveness
    detection_probability: float = 0.7


@dataclass
class SurveillanceIncident:
    """Detected surveillance incident"""
    incident_id: str = field(default_factory=lambda: str(uuid4()))
    
    # Detection
    detected_date: Optional[datetime] = None
    location: str = ""
    surveillance_type: SurveillanceType = SurveillanceType.FOOT
    
    # Details
    surveillant_description: List[str] = field(default_factory=list)
    vehicle_descriptions: List[str] = field(default_factory=list)
    observed_techniques: List[str] = field(default_factory=list)
    
    # Assessment
    confidence_level: str = "possible"  # possible, probable, confirmed
    sophistication: str = "moderate"  # low, moderate, high, professional
    
    # Response
    countermeasures_employed: List[str] = field(default_factory=list)
    surveillance_evaded: bool = False


@dataclass
class SecureLocation:
    """Secure location for operational use"""
    location_id: str = field(default_factory=lambda: str(uuid4()))
    location_type: str = "safe_house"  # safe_house, meeting_point, observation_post
    
    # Location
    address: str = ""
    coordinates: Optional[str] = None
    jurisdiction: str = ""
    
    # Security features
    access_control: List[str] = field(default_factory=list)
    surveillance_coverage: List[str] = field(default_factory=list)
    counter_surveillance: List[str] = field(default_factory=list)
    escape_routes: List[str] = field(default_factory=list)
    
    # Technical security
    swept_for_bugs: bool = False
    last_sweep_date: Optional[datetime] = None
    communication_security: List[str] = field(default_factory=list)
    
    # Status
    security_status: str = "secure"  # secure, compromised, burned
    last_used: Optional[datetime] = None


class OperationalSecurityManager:
    """Operational security and counter-surveillance"""
    
    def __init__(self, organization: str):
        self.organization = organization
        self.threat_vectors: Dict[str, ThreatVector] = {}
        self.sdr_routes: Dict[str, SurveillanceDetectionRoute] = {}
        self.surveillance_incidents: List[SurveillanceIncident] = []
        self.secure_locations: Dict[str, SecureLocation] = {}
    
    def assess_threat(
        self,
        threat_actor: str,
        threat_type: ThreatType,
        likelihood: float,
        impact: float
    ) -> ThreatVector:
        """Assess operational threat"""
        threat = ThreatVector(
            threat_type=threat_type,
            threat_actor=threat_actor,
            likelihood=likelihood,
            impact=impact,
            risk_score=likelihood * impact
        )
        
        # Recommend countermeasures based on threat type
        countermeasure_mapping = {
            ThreatType.SURVEILLANCE: [
                CountermeasureType.SURVEILLANCE_DETECTION,
                CountermeasureType.ROUTE_VARIATION
            ],
            ThreatType.TECHNICAL_MONITORING: [
                CountermeasureType.COMMUNICATION_SECURITY,
                CountermeasureType.PHYSICAL_SECURITY
            ],
            ThreatType.INFILTRATION: [
                CountermeasureType.COMPARTMENTALIZATION,
                CountermeasureType.PHYSICAL_SECURITY
            ],
            ThreatType.COMPROMISE: [
                CountermeasureType.COVER_MAINTENANCE,
                CountermeasureType.COMPARTMENTALIZATION
            ]
        }
        
        threat.countermeasures = countermeasure_mapping.get(threat_type, [])
        
        self.threat_vectors[threat.threat_id] = threat
        return threat
    
    def design_sdr(
        self,
        route_name: str,
        start_location: str,
        end_location: str,
        waypoints: List[str]
    ) -> SurveillanceDetectionRoute:
        """Design surveillance detection route"""
        route = SurveillanceDetectionRoute(
            route_name=route_name,
            start_location=start_location,
            end_location=end_location,
            waypoints=waypoints
        )
        
        # Calculate expected duration (5 min per waypoint + 10 min base)
        route.expected_duration_minutes = 10 + (len(waypoints) * 5)
        
        # Calculate detection probability (more waypoints = better)
        route.detection_probability = min(0.95, 0.5 + (len(waypoints) * 0.1))
        
        self.sdr_routes[route.route_id] = route
        return route
    
    def add_sdr_features(
        self,
        route_id: str,
        chokepoints: List[str] = None,
        surveillance_traps: List[str] = None,
        vantage_points: List[str] = None
    ) -> Dict[str, Any]:
        """Add surveillance detection features to route"""
        if route_id not in self.sdr_routes:
            return {"error": "Route not found"}
        
        route = self.sdr_routes[route_id]
        
        if chokepoints:
            route.chokepoints.extend(chokepoints)
        if surveillance_traps:
            route.surveillance_traps.extend(surveillance_traps)
        if vantage_points:
            route.vantage_points.extend(vantage_points)
        
        # Recalculate detection probability
        feature_bonus = (
            len(route.chokepoints) * 0.05 +
            len(route.surveillance_traps) * 0.08 +
            len(route.vantage_points) * 0.06
        )
        route.detection_probability = min(0.95, route.detection_probability + feature_bonus)
        
        return {
            "route_id": route_id,
            "route_name": route.route_name,
            "chokepoints": len(route.chokepoints),
            "surveillance_traps": len(route.surveillance_traps),
            "vantage_points": len(route.vantage_points),
            "detection_probability": route.detection_probability
        }
    
    def report_surveillance(
        self,
        location: str,
        surveillance_type: SurveillanceType,
        confidence_level: str = "possible"
    ) -> SurveillanceIncident:
        """Report detected surveillance"""
        incident = SurveillanceIncident(
            detected_date=datetime.now(),
            location=location,
            surveillance_type=surveillance_type,
            confidence_level=confidence_level
        )
        
        self.surveillance_incidents.append(incident)
        return incident
    
    def analyze_surveillance_pattern(self) -> Dict[str, Any]:
        """Analyze surveillance incidents for patterns"""
        if not self.surveillance_incidents:
            return {
                "total_incidents": 0,
                "pattern_detected": False,
                "threat_level": "LOW"
            }
        
        # Group by location
        by_location: Dict[str, int] = {}
        for incident in self.surveillance_incidents:
            by_location[incident.location] = by_location.get(incident.location, 0) + 1
        
        # Group by type
        by_type: Dict[str, int] = {}
        for incident in self.surveillance_incidents:
            type_name = incident.surveillance_type.value
            by_type[type_name] = by_type.get(type_name, 0) + 1
        
        # Confirmed incidents
        confirmed = [i for i in self.surveillance_incidents if i.confidence_level == "confirmed"]
        
        # Pattern detection
        pattern_detected = any(count > 2 for count in by_location.values())
        
        # Threat level
        if len(confirmed) > 3:
            threat_level = "CRITICAL"
        elif len(confirmed) > 1 or pattern_detected:
            threat_level = "HIGH"
        elif len(self.surveillance_incidents) > 5:
            threat_level = "MODERATE"
        else:
            threat_level = "LOW"
        
        return {
            "total_incidents": len(self.surveillance_incidents),
            "confirmed_incidents": len(confirmed),
            "by_location": by_location,
            "by_type": by_type,
            "pattern_detected": pattern_detected,
            "threat_level": threat_level,
            "recommendations": self._surveillance_recommendations(threat_level, pattern_detected)
        }
    
    def _surveillance_recommendations(self, threat_level: str, pattern: bool) -> List[str]:
        """Generate surveillance countermeasure recommendations"""
        recommendations = []
        
        if threat_level == "CRITICAL":
            recommendations.append("IMMEDIATE ACTION: Suspend operations, investigate compromise")
            recommendations.append("Implement emergency counter-surveillance protocols")
        elif threat_level == "HIGH":
            recommendations.append("Increase surveillance detection operations")
            recommendations.append("Vary routes and schedules significantly")
        elif pattern:
            recommendations.append("Identified pattern - avoid repeated locations")
        else:
            recommendations.append("Maintain routine surveillance awareness")
        
        return recommendations
    
    def establish_secure_location(
        self,
        location_type: str,
        address: str
    ) -> SecureLocation:
        """Establish secure operational location"""
        location = SecureLocation(
            location_type=location_type,
            address=address
        )
        
        self.secure_locations[location.location_id] = location
        return location
    
    def conduct_technical_sweep(
        self,
        location_id: str
    ) -> Dict[str, Any]:
        """Conduct technical surveillance countermeasures (TSCM) sweep"""
        if location_id not in self.secure_locations:
            return {"error": "Location not found"}
        
        location = self.secure_locations[location_id]
        location.swept_for_bugs = True
        location.last_sweep_date = datetime.now()
        
        # In real operations, would include actual TSCM results
        return {
            "location_id": location_id,
            "location_type": location.location_type,
            "sweep_date": location.last_sweep_date,
            "sweep_status": "CLEAN",
            "next_sweep_recommended": "30 days"
        }
    
    def assess_location_security(
        self,
        location_id: str
    ) -> Dict[str, Any]:
        """Assess security of operational location"""
        if location_id not in self.secure_locations:
            return {"error": "Location not found"}
        
        location = self.secure_locations[location_id]
        
        # Security score calculation
        access_score = min(1.0, len(location.access_control) / 3)
        surveillance_score = min(1.0, len(location.surveillance_coverage) / 3)
        counter_surveillance_score = min(1.0, len(location.counter_surveillance) / 3)
        escape_score = min(1.0, len(location.escape_routes) / 2)
        
        # Technical security
        technical_score = 0.5
        if location.swept_for_bugs:
            if location.last_sweep_date:
                days_since_sweep = (datetime.now() - location.last_sweep_date).days
                if days_since_sweep < 30:
                    technical_score = 1.0
                elif days_since_sweep < 60:
                    technical_score = 0.7
        
        # Overall security
        overall_security = (
            access_score * 0.25 +
            surveillance_score * 0.15 +
            counter_surveillance_score * 0.20 +
            escape_score * 0.15 +
            technical_score * 0.25
        )
        
        # Assessment
        if overall_security > 0.8:
            assessment = "SECURE - Location suitable for sensitive operations"
        elif overall_security > 0.6:
            assessment = "ADEQUATE - Suitable for routine operations"
        elif overall_security > 0.4:
            assessment = "MARGINAL - Enhance security before use"
        else:
            assessment = "INSECURE - Do not use for operations"
        
        return {
            "location_id": location_id,
            "location_type": location.location_type,
            "security_breakdown": {
                "access_control": access_score,
                "surveillance": surveillance_score,
                "counter_surveillance": counter_surveillance_score,
                "escape_routes": escape_score,
                "technical_security": technical_score
            },
            "overall_security_score": overall_security,
            "assessment": assessment,
            "recommendations": self._location_recommendations(location, overall_security)
        }
    
    def _location_recommendations(
        self,
        location: SecureLocation,
        security_score: float
    ) -> List[str]:
        """Generate location security recommendations"""
        recommendations = []
        
        if len(location.access_control) < 2:
            recommendations.append("Enhance access control measures")
        
        if len(location.escape_routes) < 2:
            recommendations.append("Establish multiple escape routes")
        
        if not location.swept_for_bugs or (
            location.last_sweep_date and 
            (datetime.now() - location.last_sweep_date).days > 30
        ):
            recommendations.append("Conduct technical surveillance sweep")
        
        if security_score < 0.6:
            recommendations.append("Overall security inadequate - comprehensive upgrade needed")
        
        return recommendations or ["Location security adequate"]
    
    def generate_opsec_report(self) -> Dict[str, Any]:
        """Generate comprehensive operational security report"""
        # Threat assessment
        high_risk_threats = [
            t for t in self.threat_vectors.values()
            if t.risk_score > 0.5
        ]
        
        # Surveillance analysis
        surveillance_analysis = self.analyze_surveillance_pattern()
        
        # Location security
        secure_locations_count = len([
            loc for loc in self.secure_locations.values()
            if loc.security_status == "secure"
        ])
        
        return {
            "organization": self.organization,
            "threat_assessment": {
                "total_threats": len(self.threat_vectors),
                "high_risk_threats": len(high_risk_threats),
                "threat_details": [
                    {
                        "actor": t.threat_actor,
                        "type": t.threat_type.value,
                        "risk_score": t.risk_score,
                        "mitigation_status": t.mitigation_status
                    }
                    for t in high_risk_threats
                ]
            },
            "surveillance_detection": {
                "sdr_routes": len(self.sdr_routes),
                "surveillance_incidents": surveillance_analysis
            },
            "secure_infrastructure": {
                "total_locations": len(self.secure_locations),
                "secure_locations": secure_locations_count,
                "compromised_locations": len([
                    loc for loc in self.secure_locations.values()
                    if loc.security_status == "compromised"
                ])
            },
            "overall_posture": self._assess_overall_posture(
                surveillance_analysis["threat_level"],
                len(high_risk_threats),
                secure_locations_count
            )
        }
    
    def _assess_overall_posture(
        self,
        surveillance_threat: str,
        high_risk_threats: int,
        secure_locations: int
    ) -> str:
        """Assess overall OPSEC posture"""
        if surveillance_threat == "CRITICAL" or high_risk_threats > 3:
            return "DEFENSIVE - Active threats detected, implement emergency protocols"
        elif surveillance_threat == "HIGH" or high_risk_threats > 1:
            return "ALERT - Heightened security measures required"
        elif secure_locations < 2:
            return "VULNERABLE - Insufficient secure infrastructure"
        else:
            return "NORMAL - Routine operational security posture"
