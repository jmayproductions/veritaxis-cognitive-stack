"""
Fire Investigation Core Module
===============================

Core framework for fire scene management, origin and cause determination,
and investigation workflow based on NFPA 921 standards.

Author: Veritaxis Framework
Date: November 2, 2025
"""

import asyncio
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Set, Any, Tuple
from uuid import uuid4


class InvestigationStatus(Enum):
    """Fire investigation status"""
    NOTIFICATION = "notification"
    SCENE_SECURED = "scene_secured"
    PRELIMINARY_EXAM = "preliminary_examination"
    DETAILED_EXAM = "detailed_examination"
    EVIDENCE_COLLECTION = "evidence_collection"
    LABORATORY_ANALYSIS = "laboratory_analysis"
    ANALYSIS_COMPLETE = "analysis_complete"
    REPORT_WRITING = "report_writing"
    COMPLETED = "completed"
    UNDETERMINED = "undetermined"


class FireClassification(Enum):
    """Fire classification (NFPA 921)"""
    ACCIDENTAL = "accidental"
    NATURAL = "natural"
    INCENDIARY = "incendiary"
    UNDETERMINED = "undetermined"


class OccupancyType(Enum):
    """Type of occupancy"""
    RESIDENTIAL_SINGLE = "residential_single_family"
    RESIDENTIAL_MULTI = "residential_multifamily"
    COMMERCIAL = "commercial"
    INDUSTRIAL = "industrial"
    VEHICLE = "vehicle"
    WILDLAND = "wildland"
    STORAGE = "storage"
    INSTITUTIONAL = "institutional"


class CauseCategory(Enum):
    """Fire cause categories"""
    ELECTRICAL = "electrical"
    HEATING_EQUIPMENT = "heating_equipment"
    COOKING_EQUIPMENT = "cooking_equipment"
    SMOKING_MATERIALS = "smoking_materials"
    OPEN_FLAME = "open_flame"
    APPLIANCE = "appliance"
    CHEMICAL = "chemical"
    LIGHTNING = "lightning"
    SPONTANEOUS_COMBUSTION = "spontaneous_combustion"
    ARSON = "arson"
    EXPLOSIVE = "explosive"
    OTHER = "other"
    UNDETERMINED = "undetermined"


@dataclass
class AreaOfOrigin:
    """Area where fire originated"""
    area_id: str = field(default_factory=lambda: str(uuid4()))
    description: str = ""
    room_name: str = ""
    floor_level: str = ""
    dimensions: Dict[str, float] = field(default_factory=dict)  # length, width, height
    burn_severity: int = 0  # 1-5 scale
    observations: List[str] = field(default_factory=list)
    evidence_ids: List[str] = field(default_factory=list)
    photos: List[str] = field(default_factory=list)
    confidence: float = 0.0  # 0.0-1.0


@dataclass
class PointOfOrigin:
    """Specific point where fire started"""
    point_id: str = field(default_factory=lambda: str(uuid4()))
    area_id: str = ""
    x_coordinate: float = 0.0
    y_coordinate: float = 0.0
    z_coordinate: float = 0.0  # Height
    description: str = ""
    fuel_source: str = ""
    ignition_source: str = ""
    supporting_evidence: List[str] = field(default_factory=list)
    confidence: float = 0.0


@dataclass
class OriginCause:
    """Fire origin and cause determination"""
    area_of_origin: Optional[AreaOfOrigin] = None
    point_of_origin: Optional[PointOfOrigin] = None
    cause_category: CauseCategory = CauseCategory.UNDETERMINED
    specific_cause: str = ""
    fire_classification: FireClassification = FireClassification.UNDETERMINED
    supporting_facts: List[str] = field(default_factory=list)
    confidence_level: str = "LOW"  # LOW, MEDIUM, HIGH
    determination_date: Optional[datetime] = None


@dataclass
class FireScene:
    """Fire scene information"""
    scene_id: str = field(default_factory=lambda: str(uuid4()))
    address: str = ""
    occupancy_type: OccupancyType = OccupancyType.RESIDENTIAL_SINGLE
    structure_type: str = ""
    construction_type: str = ""  # Wood frame, concrete, steel, etc.
    year_built: Optional[int] = None
    square_footage: float = 0.0
    
    # Fire details
    alarm_time: Optional[datetime] = None
    discovery_time: Optional[datetime] = None
    arrival_time: Optional[datetime] = None
    controlled_time: Optional[datetime] = None
    
    # Weather conditions
    weather_temp: Optional[float] = None
    weather_wind_speed: Optional[float] = None
    weather_wind_direction: Optional[str] = None
    weather_precipitation: Optional[str] = None
    
    # Scene condition
    security_status: str = ""
    utilities_status: Dict[str, str] = field(default_factory=dict)  # electric, gas, water
    sprinkler_system: bool = False
    smoke_alarms: bool = False
    
    # Damage assessment
    damage_extent: str = ""  # Minimal, Moderate, Severe, Total
    estimated_loss: float = 0.0
    
    metadata: Dict[str, Any] = field(default_factory=dict)


class SceneManager:
    """Manage fire scene investigation"""
    
    def __init__(self):
        self.scenes: Dict[str, FireScene] = {}
        self.scene_log: List[Dict[str, Any]] = []
        
    def create_scene(
        self,
        address: str,
        occupancy_type: OccupancyType,
        alarm_time: datetime
    ) -> FireScene:
        """Create new fire scene"""
        scene = FireScene(
            address=address,
            occupancy_type=occupancy_type,
            alarm_time=alarm_time
        )
        
        self.scenes[scene.scene_id] = scene
        self._log_action(scene.scene_id, "scene_created", f"Scene created at {address}")
        
        return scene
    
    def secure_scene(self, scene_id: str, secured_by: str) -> bool:
        """Mark scene as secured"""
        if scene_id not in self.scenes:
            return False
        
        scene = self.scenes[scene_id]
        scene.security_status = "SECURED"
        
        self._log_action(scene_id, "scene_secured", f"Secured by {secured_by}")
        return True
    
    def assess_damage(
        self,
        scene_id: str,
        damage_extent: str,
        estimated_loss: float
    ) -> bool:
        """Assess fire damage"""
        if scene_id not in self.scenes:
            return False
        
        scene = self.scenes[scene_id]
        scene.damage_extent = damage_extent
        scene.estimated_loss = estimated_loss
        
        self._log_action(
            scene_id,
            "damage_assessed",
            f"Damage: {damage_extent}, Loss: ${estimated_loss:,.2f}"
        )
        return True
    
    def _log_action(self, scene_id: str, action: str, details: str) -> None:
        """Log scene action"""
        self.scene_log.append({
            "timestamp": datetime.now(),
            "scene_id": scene_id,
            "action": action,
            "details": details
        })
    
    def get_scene_timeline(self, scene_id: str) -> List[Dict[str, Any]]:
        """Get chronological scene events"""
        return [log for log in self.scene_log if log["scene_id"] == scene_id]


class FireInvestigation:
    """Main fire investigation entity"""
    
    def __init__(
        self,
        case_number: str,
        scene: FireScene,
        lead_investigator: str
    ):
        self.id: str = str(uuid4())
        self.case_number = case_number
        self.scene = scene
        self.lead_investigator = lead_investigator
        self.status = InvestigationStatus.NOTIFICATION
        
        # Investigation team
        self.investigators: List[str] = []
        self.specialists: List[str] = []  # Electrical, chemical, etc.
        
        # Origin and cause
        self.origin_cause: Optional[OriginCause] = None
        self.alternative_hypotheses: List[OriginCause] = []
        
        # Evidence
        self.evidence_collected: List[str] = []
        self.witness_statements: List[str] = []
        
        # Analysis
        self.fire_spread_pattern: str = ""
        self.ventilation_factors: List[str] = []
        self.suppression_effects: str = ""
        
        # Timeline
        self.opened_date = datetime.now()
        self.completed_date: Optional[datetime] = None
        
        # Findings
        self.findings: List[Dict[str, Any]] = []
        self.recommendations: List[str] = []
        
        self.metadata: Dict[str, Any] = {}
    
    def add_investigator(self, investigator: str, role: str = "investigator") -> None:
        """Add team member"""
        if role == "specialist":
            self.specialists.append(investigator)
        else:
            self.investigators.append(investigator)
    
    def update_status(self, new_status: InvestigationStatus) -> None:
        """Update investigation status"""
        self.status = new_status
        
        if new_status == InvestigationStatus.COMPLETED:
            self.completed_date = datetime.now()
    
    def set_origin_cause(
        self,
        area: AreaOfOrigin,
        point: PointOfOrigin,
        cause_category: CauseCategory,
        classification: FireClassification,
        specific_cause: str = ""
    ) -> None:
        """Determine origin and cause"""
        self.origin_cause = OriginCause(
            area_of_origin=area,
            point_of_origin=point,
            cause_category=cause_category,
            specific_cause=specific_cause,
            fire_classification=classification,
            determination_date=datetime.now()
        )
    
    def add_alternative_hypothesis(self, hypothesis: OriginCause) -> None:
        """Add alternative origin/cause hypothesis"""
        self.alternative_hypotheses.append(hypothesis)
    
    def add_finding(
        self,
        title: str,
        description: str,
        category: str,
        evidence: List[str] = None
    ) -> None:
        """Add investigation finding"""
        finding = {
            "title": title,
            "description": description,
            "category": category,
            "evidence": evidence or [],
            "timestamp": datetime.now()
        }
        self.findings.append(finding)
    
    def add_recommendation(self, recommendation: str) -> None:
        """Add safety/prevention recommendation"""
        self.recommendations.append(recommendation)
    
    def calculate_investigation_duration(self) -> int:
        """Calculate investigation duration in days"""
        end_date = self.completed_date or datetime.now()
        return (end_date - self.opened_date).days
    
    def generate_summary(self) -> Dict[str, Any]:
        """Generate investigation summary"""
        summary = {
            "case_number": self.case_number,
            "status": self.status.value,
            "duration_days": self.calculate_investigation_duration(),
            "scene": {
                "address": self.scene.address,
                "occupancy": self.scene.occupancy_type.value,
                "damage": self.scene.damage_extent,
                "estimated_loss": self.scene.estimated_loss
            },
            "team": {
                "lead": self.lead_investigator,
                "investigators": len(self.investigators),
                "specialists": len(self.specialists)
            },
            "evidence_count": len(self.evidence_collected),
            "witness_count": len(self.witness_statements),
            "findings_count": len(self.findings)
        }
        
        if self.origin_cause:
            summary["determination"] = {
                "classification": self.origin_cause.fire_classification.value,
                "cause_category": self.origin_cause.cause_category.value,
                "specific_cause": self.origin_cause.specific_cause,
                "confidence": self.origin_cause.confidence_level
            }
        else:
            summary["determination"] = "NOT YET DETERMINED"
        
        return summary
    
    def is_arson(self) -> bool:
        """Check if fire determined to be arson"""
        return (
            self.origin_cause is not None and
            self.origin_cause.fire_classification == FireClassification.INCENDIARY
        )
    
    def is_accidental(self) -> bool:
        """Check if fire determined to be accidental"""
        return (
            self.origin_cause is not None and
            self.origin_cause.fire_classification == FireClassification.ACCIDENTAL
        )


def create_structure_fire_investigation(
    case_number: str,
    address: str,
    lead_investigator: str,
    alarm_time: datetime,
    occupancy_type: OccupancyType = OccupancyType.RESIDENTIAL_SINGLE
) -> FireInvestigation:
    """Create structure fire investigation"""
    scene_mgr = SceneManager()
    scene = scene_mgr.create_scene(address, occupancy_type, alarm_time)
    
    investigation = FireInvestigation(
        case_number=case_number,
        scene=scene,
        lead_investigator=lead_investigator
    )
    
    # Add standard recommendations for structure fires
    investigation.add_recommendation("Inspect electrical systems for code compliance")
    investigation.add_recommendation("Verify smoke alarm functionality")
    investigation.add_recommendation("Check sprinkler system if applicable")
    
    return investigation


def create_vehicle_fire_investigation(
    case_number: str,
    vehicle_info: str,
    location: str,
    lead_investigator: str,
    alarm_time: datetime
) -> FireInvestigation:
    """Create vehicle fire investigation"""
    scene_mgr = SceneManager()
    scene = scene_mgr.create_scene(location, OccupancyType.VEHICLE, alarm_time)
    scene.metadata["vehicle_info"] = vehicle_info
    
    investigation = FireInvestigation(
        case_number=case_number,
        scene=scene,
        lead_investigator=lead_investigator
    )
    
    # Add vehicle-specific recommendations
    investigation.add_recommendation("Inspect fuel system for leaks or damage")
    investigation.add_recommendation("Examine electrical wiring and battery")
    investigation.add_recommendation("Check for mechanical failures")
    
    return investigation
