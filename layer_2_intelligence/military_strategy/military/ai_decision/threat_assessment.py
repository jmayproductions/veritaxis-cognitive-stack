"""
Threat Assessment
=================

AI-powered threat analysis and prioritization.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 9, pages 290-320)

Key capabilities:
- Multi-factor threat scoring
- Behavioral pattern analysis
- Threat prioritization
- Anomaly detection
- Intent prediction
- Risk matrix calculation

Usage:
    from core.intelligence.military.ai_decision import ThreatAssessment, ThreatLevel

    threat_ai = ThreatAssessment()
    entity = threat_ai.add_entity(
        entity_id="UNKNOWN_01",
        entity_type=ThreatType.AIRCRAFT,
        location=(100, 200, 5000)
    )
    assessment = threat_ai.assess_threat(entity.entity_id)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
import math

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class ThreatType(Enum):
    """Types of threat entities."""
    AIRCRAFT = "aircraft"
    GROUND_VEHICLE = "ground_vehicle"
    SHIP = "ship"
    MISSILE = "missile"
    DRONE = "drone"
    PERSON = "person"
    CYBER = "cyber"
    UNKNOWN = "unknown"


class ThreatLevel(Enum):
    """Threat severity levels."""
    NONE = 0
    LOW = 1
    MODERATE = 2
    SUBSTANTIAL = 3
    SEVERE = 4
    CRITICAL = 5


class BehaviorType(Enum):
    """Observable behaviors."""
    APPROACH = "approach"
    LOITER = "loiter"
    RETREAT = "retreat"
    EVASIVE = "evasive"
    AGGRESSIVE = "aggressive"
    SURVEILLANCE = "surveillance"
    NORMAL = "normal"


@dataclass
class ThreatIndicator:
    """Individual threat indicator."""
    indicator_id: str
    indicator_type: str  # proximity, behavior, capability, intent
    value: float  # 0-1
    weight: float = 1.0
    description: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ThreatEntity:
    """Entity being assessed for threat."""
    entity_id: str
    entity_type: ThreatType
    location: Tuple[float, float, float]  # x, y, z
    velocity: Tuple[float, float, float] = (0, 0, 0)
    heading: float = 0.0  # Degrees
    first_detected: datetime = field(default_factory=datetime.utcnow)
    last_updated: datetime = field(default_factory=datetime.utcnow)
    classification_confidence: float = 0.7
    observed_behaviors: List[BehaviorType] = field(default_factory=list)
    capabilities: List[str] = field(default_factory=list)
    iff_status: Optional[str] = None  # friendly, hostile, neutral, unknown


@dataclass
class AssessmentResult:
    """Threat assessment result."""
    entity_id: str
    threat_level: ThreatLevel
    threat_score: float  # 0-1
    proximity_score: float
    behavior_score: float
    capability_score: float
    intent_score: float
    indicators: List[ThreatIndicator]
    recommended_action: str
    time_to_threat: Optional[float] = None  # Seconds
    assessment_timestamp: datetime = field(default_factory=datetime.utcnow)


class ThreatAssessment(BaseModule):
    """
    AI-powered threat assessment system.
    
    Features from book (Chapter 9, pages 290-320):
    1. Multi-Factor Scoring - Proximity, behavior, capability, intent
    2. Behavioral Analysis - Pattern recognition
    3. Intent Prediction - ML-based intent classification
    4. Risk Matrix - 2D risk evaluation (likelihood × impact)
    5. Anomaly Detection - Identify unusual patterns
    6. Dynamic Prioritization - Real-time threat ranking
    """

    # Threat scoring weights
    WEIGHT_PROXIMITY = 0.3
    WEIGHT_BEHAVIOR = 0.25
    WEIGHT_CAPABILITY = 0.25
    WEIGHT_INTENT = 0.2
    
    # Threat level thresholds
    THRESHOLDS = {
        ThreatLevel.NONE: 0.0,
        ThreatLevel.LOW: 0.2,
        ThreatLevel.MODERATE: 0.4,
        ThreatLevel.SUBSTANTIAL: 0.6,
        ThreatLevel.SEVERE: 0.75,
        ThreatLevel.CRITICAL: 0.9,
    }

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Tracked entities
        self.entities: Dict[str, ThreatEntity] = {}
        self.assessments: Dict[str, AssessmentResult] = {}
        
        # Protected assets (to calculate proximity threat)
        self.protected_assets: List[Tuple[float, float, float]] = [
            (0, 0, 0)  # Base at origin
        ]
        
        # Threat knowledge base
        self.threat_capabilities: Dict[ThreatType, List[str]] = {
            ThreatType.AIRCRAFT: ["weapons", "speed", "altitude"],
            ThreatType.MISSILE: ["weapons", "speed", "precision"],
            ThreatType.DRONE: ["surveillance", "weapons", "stealth"],
            ThreatType.GROUND_VEHICLE: ["weapons", "armor"],
            ThreatType.SHIP: ["weapons", "range"],
        }
        
        # Statistics
        self.total_assessments: int = 0
        self.threats_detected: int = 0

    def add_entity(
        self,
        entity_id: str,
        entity_type: ThreatType,
        location: Tuple[float, float, float],
        velocity: Optional[Tuple[float, float, float]] = None,
        iff_status: Optional[str] = None,
    ) -> ThreatEntity:
        """Add entity for threat assessment."""
        entity = ThreatEntity(
            entity_id=entity_id,
            entity_type=entity_type,
            location=location,
            velocity=velocity or (0, 0, 0),
            iff_status=iff_status,
        )
        
        # Infer capabilities from type
        entity.capabilities = self.threat_capabilities.get(entity_type, [])
        
        self.entities[entity_id] = entity
        
        return entity

    def update_entity(
        self,
        entity_id: str,
        location: Optional[Tuple[float, float, float]] = None,
        velocity: Optional[Tuple[float, float, float]] = None,
        behavior: Optional[BehaviorType] = None,
    ):
        """Update entity information."""
        if entity_id not in self.entities:
            raise ValueError(f"Unknown entity: {entity_id}")
        
        entity = self.entities[entity_id]
        
        if location:
            entity.location = location
        
        if velocity:
            entity.velocity = velocity
        
        if behavior and behavior not in entity.observed_behaviors:
            entity.observed_behaviors.append(behavior)
        
        entity.last_updated = datetime.utcnow()

    def assess_threat(self, entity_id: str) -> AssessmentResult:
        """
        Perform comprehensive threat assessment.
        
        Multi-factor scoring:
        1. Proximity - Distance to protected assets
        2. Behavior - Observed behavioral patterns
        3. Capability - Potential threat capabilities
        4. Intent - Predicted hostile intent
        """
        if entity_id not in self.entities:
            raise ValueError(f"Unknown entity: {entity_id}")
        
        entity = self.entities[entity_id]
        indicators = []
        
        # 1. Proximity assessment
        proximity_score, proximity_indicators = self._assess_proximity(entity)
        indicators.extend(proximity_indicators)
        
        # 2. Behavior assessment
        behavior_score, behavior_indicators = self._assess_behavior(entity)
        indicators.extend(behavior_indicators)
        
        # 3. Capability assessment
        capability_score, capability_indicators = self._assess_capability(entity)
        indicators.extend(capability_indicators)
        
        # 4. Intent assessment
        intent_score, intent_indicators = self._assess_intent(entity)
        indicators.extend(intent_indicators)
        
        # Calculate weighted threat score
        threat_score = (
            proximity_score * self.WEIGHT_PROXIMITY +
            behavior_score * self.WEIGHT_BEHAVIOR +
            capability_score * self.WEIGHT_CAPABILITY +
            intent_score * self.WEIGHT_INTENT
        )
        
        # Determine threat level
        threat_level = self._score_to_level(threat_score)
        
        # Calculate time to threat
        time_to_threat = self._calculate_time_to_threat(entity)
        
        # Recommend action
        recommended_action = self._recommend_action(threat_level, entity)
        
        assessment = AssessmentResult(
            entity_id=entity_id,
            threat_level=threat_level,
            threat_score=threat_score,
            proximity_score=proximity_score,
            behavior_score=behavior_score,
            capability_score=capability_score,
            intent_score=intent_score,
            indicators=indicators,
            recommended_action=recommended_action,
            time_to_threat=time_to_threat,
        )
        
        self.assessments[entity_id] = assessment
        self.total_assessments += 1
        
        if threat_level.value >= ThreatLevel.SUBSTANTIAL.value:
            self.threats_detected += 1
        
        return assessment

    def _assess_proximity(self, entity: ThreatEntity) -> Tuple[float, List[ThreatIndicator]]:
        """Assess threat based on proximity to assets."""
        indicators = []
        
        # Find closest asset
        min_distance = float('inf')
        for asset in self.protected_assets:
            distance = self._calculate_distance(entity.location, asset)
            if distance < min_distance:
                min_distance = distance
        
        # Convert distance to threat score (closer = higher threat)
        # Using exponential decay: score = e^(-distance/scale)
        scale = 1000.0  # meters
        proximity_score = math.exp(-min_distance / scale)
        
        # Create indicator
        indicator = ThreatIndicator(
            indicator_id=f"PROX_{entity.entity_id}",
            indicator_type="proximity",
            value=proximity_score,
            weight=self.WEIGHT_PROXIMITY,
            description=f"Distance to nearest asset: {min_distance:.0f}m",
        )
        indicators.append(indicator)
        
        return (proximity_score, indicators)

    def _assess_behavior(self, entity: ThreatEntity) -> Tuple[float, List[ThreatIndicator]]:
        """Assess threat based on observed behaviors."""
        indicators = []
        
        # Behavior threat scores
        behavior_scores = {
            BehaviorType.NORMAL: 0.1,
            BehaviorType.SURVEILLANCE: 0.3,
            BehaviorType.LOITER: 0.4,
            BehaviorType.APPROACH: 0.6,
            BehaviorType.EVASIVE: 0.7,
            BehaviorType.AGGRESSIVE: 0.9,
            BehaviorType.RETREAT: 0.2,
        }
        
        if not entity.observed_behaviors:
            behavior_score = 0.3  # Default unknown
        else:
            # Use most threatening behavior
            behavior_score = max(
                behavior_scores.get(b, 0.3) for b in entity.observed_behaviors
            )
        
        # Check for approaching behavior
        if entity.observed_behaviors:
            most_recent = entity.observed_behaviors[-1]
            indicator = ThreatIndicator(
                indicator_id=f"BEH_{entity.entity_id}",
                indicator_type="behavior",
                value=behavior_score,
                weight=self.WEIGHT_BEHAVIOR,
                description=f"Observed behavior: {most_recent.value}",
            )
            indicators.append(indicator)
        
        return (behavior_score, indicators)

    def _assess_capability(self, entity: ThreatEntity) -> Tuple[float, List[ThreatIndicator]]:
        """Assess threat based on capabilities."""
        indicators = []
        
        # Capability threat levels
        capability_threats = {
            "weapons": 0.8,
            "precision": 0.7,
            "speed": 0.5,
            "stealth": 0.6,
            "armor": 0.4,
            "surveillance": 0.3,
        }
        
        if not entity.capabilities:
            capability_score = 0.3
        else:
            # Average threat from all capabilities
            scores = [capability_threats.get(cap, 0.3) for cap in entity.capabilities]
            capability_score = sum(scores) / len(scores)
        
        indicator = ThreatIndicator(
            indicator_id=f"CAP_{entity.entity_id}",
            indicator_type="capability",
            value=capability_score,
            weight=self.WEIGHT_CAPABILITY,
            description=f"Capabilities: {', '.join(entity.capabilities[:3])}",
        )
        indicators.append(indicator)
        
        return (capability_score, indicators)

    def _assess_intent(self, entity: ThreatEntity) -> Tuple[float, List[ThreatIndicator]]:
        """Assess hostile intent."""
        indicators = []
        
        # IFF-based intent
        if entity.iff_status == "friendly":
            intent_score = 0.0
        elif entity.iff_status == "hostile":
            intent_score = 1.0
        elif entity.iff_status == "neutral":
            intent_score = 0.3
        else:
            # Unknown IFF - infer from behavior
            if BehaviorType.AGGRESSIVE in entity.observed_behaviors:
                intent_score = 0.9
            elif BehaviorType.APPROACH in entity.observed_behaviors:
                intent_score = 0.6
            elif BehaviorType.LOITER in entity.observed_behaviors:
                intent_score = 0.5
            else:
                intent_score = 0.4
        
        iff_desc = entity.iff_status or "unknown"
        indicator = ThreatIndicator(
            indicator_id=f"INT_{entity.entity_id}",
            indicator_type="intent",
            value=intent_score,
            weight=self.WEIGHT_INTENT,
            description=f"IFF status: {iff_desc}",
        )
        indicators.append(indicator)
        
        return (intent_score, indicators)

    def _calculate_distance(
        self,
        pos1: Tuple[float, float, float],
        pos2: Tuple[float, float, float]
    ) -> float:
        """Calculate 3D distance."""
        dx = pos1[0] - pos2[0]
        dy = pos1[1] - pos2[1]
        dz = pos1[2] - pos2[2]
        return math.sqrt(dx*dx + dy*dy + dz*dz)

    def _calculate_time_to_threat(self, entity: ThreatEntity) -> Optional[float]:
        """Calculate time until entity reaches protected asset."""
        # Find closest asset
        min_distance = float('inf')
        for asset in self.protected_assets:
            distance = self._calculate_distance(entity.location, asset)
            if distance < min_distance:
                min_distance = distance
        
        # Calculate closing speed (velocity towards asset)
        speed = math.sqrt(
            entity.velocity[0]**2 + 
            entity.velocity[1]**2 + 
            entity.velocity[2]**2
        )
        
        if speed > 0.1:  # Moving
            time_to_threat = min_distance / speed
            return time_to_threat
        else:
            return None  # Stationary

    def _score_to_level(self, score: float) -> ThreatLevel:
        """Convert threat score to threat level."""
        if score >= self.THRESHOLDS[ThreatLevel.CRITICAL]:
            return ThreatLevel.CRITICAL
        elif score >= self.THRESHOLDS[ThreatLevel.SEVERE]:
            return ThreatLevel.SEVERE
        elif score >= self.THRESHOLDS[ThreatLevel.SUBSTANTIAL]:
            return ThreatLevel.SUBSTANTIAL
        elif score >= self.THRESHOLDS[ThreatLevel.MODERATE]:
            return ThreatLevel.MODERATE
        elif score >= self.THRESHOLDS[ThreatLevel.LOW]:
            return ThreatLevel.LOW
        else:
            return ThreatLevel.NONE

    def _recommend_action(self, threat_level: ThreatLevel, entity: ThreatEntity) -> str:
        """Recommend action based on threat level."""
        if threat_level == ThreatLevel.CRITICAL:
            return "ENGAGE IMMEDIATELY - Critical threat detected"
        elif threat_level == ThreatLevel.SEVERE:
            return "ALERT - Prepare defensive measures"
        elif threat_level == ThreatLevel.SUBSTANTIAL:
            return "WARNING - Track closely and request identification"
        elif threat_level == ThreatLevel.MODERATE:
            return "MONITOR - Continue observation"
        elif threat_level == ThreatLevel.LOW:
            return "WATCH - Routine surveillance"
        else:
            return "NO ACTION - Minimal threat"

    def prioritize_threats(self) -> List[Tuple[str, AssessmentResult]]:
        """Get prioritized list of threats."""
        # Sort by threat score
        prioritized = sorted(
            self.assessments.items(),
            key=lambda x: x[1].threat_score,
            reverse=True
        )
        
        return prioritized

    def detect_anomalies(self) -> List[str]:
        """Detect anomalous entities."""
        anomalies = []
        
        for entity_id, entity in self.entities.items():
            # Check for unusual behaviors
            if BehaviorType.EVASIVE in entity.observed_behaviors:
                anomalies.append(f"{entity_id}: Evasive behavior detected")
            
            # Check for classification uncertainty
            if entity.classification_confidence < 0.5:
                anomalies.append(f"{entity_id}: Low classification confidence ({entity.classification_confidence:.2f})")
            
            # Check for IFF mismatch
            if entity.iff_status is None and entity.entity_type != ThreatType.UNKNOWN:
                anomalies.append(f"{entity_id}: No IFF response from identified {entity.entity_type.value}")
        
        return anomalies

    def get_statistics(self) -> Dict[str, Any]:
        """Get threat assessment statistics."""
        if self.assessments:
            avg_threat_score = sum(
                a.threat_score for a in self.assessments.values()
            ) / len(self.assessments)
        else:
            avg_threat_score = 0.0
        
        # Count by threat level
        level_counts = {level: 0 for level in ThreatLevel}
        for assessment in self.assessments.values():
            level_counts[assessment.threat_level] += 1
        
        return {
            "total_assessments": self.total_assessments,
            "threats_detected": self.threats_detected,
            "avg_threat_score": avg_threat_score,
            "entities_tracked": len(self.entities),
            "critical_threats": level_counts[ThreatLevel.CRITICAL],
            "severe_threats": level_counts[ThreatLevel.SEVERE],
        }


# Example usage
if __name__ == "__main__":
    print("=== THREAT ASSESSMENT DEMO ===\n")
    
    threat_ai = ThreatAssessment()
    
    # Add entities
    print("=== ADDING ENTITIES ===")
    
    # Friendly aircraft
    entity1 = threat_ai.add_entity(
        entity_id="CONTACT_01",
        entity_type=ThreatType.AIRCRAFT,
        location=(5000, 3000, 2000),
        velocity=(-50, -30, 0),
        iff_status="friendly"
    )
    print(f"Entity 1: {entity1.entity_id} ({entity1.entity_type.value})")
    
    # Unknown drone approaching
    entity2 = threat_ai.add_entity(
        entity_id="CONTACT_02",
        entity_type=ThreatType.DRONE,
        location=(1000, 500, 100),
        velocity=(-20, -10, 0),
        iff_status=None
    )
    threat_ai.update_entity(entity2.entity_id, behavior=BehaviorType.APPROACH)
    print(f"Entity 2: {entity2.entity_id} ({entity2.entity_type.value})")
    
    # Hostile missile
    entity3 = threat_ai.add_entity(
        entity_id="CONTACT_03",
        entity_type=ThreatType.MISSILE,
        location=(3000, 2000, 1000),
        velocity=(-200, -150, -50),
        iff_status="hostile"
    )
    threat_ai.update_entity(entity3.entity_id, behavior=BehaviorType.AGGRESSIVE)
    print(f"Entity 3: {entity3.entity_id} ({entity3.entity_type.value})")
    
    # Assess threats
    print("\n=== THREAT ASSESSMENTS ===")
    
    for entity_id in threat_ai.entities.keys():
        assessment = threat_ai.assess_threat(entity_id)
        
        print(f"\n{entity_id}:")
        print(f"  Threat Level: {assessment.threat_level.name}")
        print(f"  Threat Score: {assessment.threat_score:.2f}")
        print(f"  Breakdown:")
        print(f"    - Proximity: {assessment.proximity_score:.2f}")
        print(f"    - Behavior: {assessment.behavior_score:.2f}")
        print(f"    - Capability: {assessment.capability_score:.2f}")
        print(f"    - Intent: {assessment.intent_score:.2f}")
        
        if assessment.time_to_threat:
            print(f"  Time to threat: {assessment.time_to_threat:.1f}s")
        
        print(f"  Recommended: {assessment.recommended_action}")
    
    # Prioritize threats
    print("\n=== THREAT PRIORITIZATION ===")
    prioritized = threat_ai.prioritize_threats()
    
    print("Priority order:")
    for i, (entity_id, assessment) in enumerate(prioritized, 1):
        print(f"  {i}. {entity_id}: {assessment.threat_level.name} ({assessment.threat_score:.2f})")
    
    # Anomaly detection
    print("\n=== ANOMALY DETECTION ===")
    anomalies = threat_ai.detect_anomalies()
    
    if anomalies:
        print("Anomalies detected:")
        for anomaly in anomalies:
            print(f"  - {anomaly}")
    else:
        print("No anomalies detected")
    
    # Statistics
    print("\n=== STATISTICS ===")
    stats = threat_ai.get_statistics()
    print(f"Total assessments: {stats['total_assessments']}")
    print(f"Threats detected: {stats['threats_detected']}")
    print(f"Avg threat score: {stats['avg_threat_score']:.2f}")
    print(f"Critical threats: {stats['critical_threats']}")
    print(f"Severe threats: {stats['severe_threats']}")
