"""
Homicide Investigation Core Module
====================================

Core homicide investigation framework including case management,
scene processing, victim identification, and cause of death determination.

Based on "Homicide Investigation: A Practical Handbook" by Burt Rapp
and law enforcement best practices.

Author: Veritaxis Framework
Date: November 2, 2025
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Set, Any
from uuid import uuid4


class HomicideClassification(Enum):
    """Classification of homicide type"""
    FIRST_DEGREE_MURDER = "first_degree_murder"  # Premeditated
    SECOND_DEGREE_MURDER = "second_degree_murder"  # Intent without premeditation
    VOLUNTARY_MANSLAUGHTER = "voluntary_manslaughter"  # Heat of passion
    INVOLUNTARY_MANSLAUGHTER = "involuntary_manslaughter"  # Negligent
    JUSTIFIABLE_HOMICIDE = "justifiable_homicide"  # Self-defense, law enforcement
    ACCIDENTAL_DEATH = "accidental_death"
    SUICIDE = "suicide"
    UNDETERMINED = "undetermined"


class MannerOfDeath(Enum):
    """Medical examiner's manner of death"""
    HOMICIDE = "homicide"
    SUICIDE = "suicide"
    ACCIDENT = "accident"
    NATURAL = "natural"
    UNDETERMINED = "undetermined"


class CauseOfDeath(Enum):
    """Primary cause of death"""
    GUNSHOT_WOUND = "gunshot_wound"
    STABBING = "stabbing"
    BLUNT_FORCE_TRAUMA = "blunt_force_trauma"
    STRANGULATION = "strangulation"
    ASPHYXIATION = "asphyxiation"
    POISONING = "poisoning"
    DROWNING = "drowning"
    BURNS = "burns"
    EXPOSURE = "exposure"
    COMBINATION = "combination"
    UNDETERMINED = "undetermined"


class InvestigationStatus(Enum):
    """Status of homicide investigation"""
    INITIAL_RESPONSE = "initial_response"
    SCENE_PROCESSING = "scene_processing"
    AUTOPSY_PENDING = "autopsy_pending"
    ACTIVE_INVESTIGATION = "active_investigation"
    SUSPECT_IDENTIFIED = "suspect_identified"
    ARREST_MADE = "arrest_made"
    PROSECUTION = "prosecution"
    COLD_CASE = "cold_case"
    CLEARED = "cleared"
    EXCEPTIONALLY_CLEARED = "exceptionally_cleared"


class MurderType(Enum):
    """Specific types of murder"""
    DOMESTIC_VIOLENCE = "domestic_violence"
    ROBBERY_HOMICIDE = "robbery_homicide"
    GANG_RELATED = "gang_related"
    SEXUAL_HOMICIDE = "sexual_homicide"
    SERIAL_MURDER = "serial_murder"
    MASS_MURDER = "mass_murder"
    CONTRACT_KILLING = "contract_killing"
    DRUG_RELATED = "drug_related"
    INFANTICIDE = "infanticide"
    PASSION_CRIME = "passion_crime"
    STRANGER_HOMICIDE = "stranger_homicide"
    ACQUAINTANCE_HOMICIDE = "acquaintance_homicide"


@dataclass
class Victim:
    """Homicide victim information"""
    victim_id: str = field(default_factory=lambda: str(uuid4()))
    name: str = ""
    age: Optional[int] = None
    gender: str = ""
    race: str = ""
    
    # Identification
    identified: bool = False
    identification_method: str = ""  # Visual, fingerprints, DNA, dental
    next_of_kin: str = ""
    
    # Physical description
    height: float = 0.0  # cm
    weight: float = 0.0  # kg
    hair_color: str = ""
    eye_color: str = ""
    distinguishing_marks: List[str] = field(default_factory=list)
    
    # Death information
    time_of_death: Optional[datetime] = None
    time_of_death_estimate_range: str = ""  # e.g., "6-12 hours before discovery"
    location_of_death: str = ""
    body_discovered_location: str = ""
    body_discovered_time: Optional[datetime] = None
    discovered_by: str = ""
    
    # Medical findings
    cause_of_death: CauseOfDeath = CauseOfDeath.UNDETERMINED
    manner_of_death: MannerOfDeath = MannerOfDeath.UNDETERMINED
    autopsy_performed: bool = False
    autopsy_report_id: str = ""
    toxicology_results: Dict[str, Any] = field(default_factory=dict)
    
    # Evidence
    clothing_description: List[str] = field(default_factory=list)
    personal_effects: List[str] = field(default_factory=list)
    injuries: List[str] = field(default_factory=list)
    defensive_wounds: bool = False


@dataclass
class Suspect:
    """Homicide suspect information"""
    suspect_id: str = field(default_factory=lambda: str(uuid4()))
    name: str = ""
    aliases: List[str] = field(default_factory=list)
    age: Optional[int] = None
    gender: str = ""
    race: str = ""
    
    # Physical description
    height: float = 0.0
    weight: float = 0.0
    hair_color: str = ""
    eye_color: str = ""
    tattoos: List[str] = field(default_factory=list)
    scars: List[str] = field(default_factory=list)
    
    # Status
    person_of_interest: bool = False
    arrested: bool = False
    arrest_date: Optional[datetime] = None
    charged: bool = False
    charges: List[str] = field(default_factory=list)
    
    # Relationship to victim
    relationship_to_victim: str = ""  # Stranger, acquaintance, family, etc.
    motive: str = ""
    
    # Alibis and statements
    alibi: str = ""
    alibi_verified: bool = False
    statement_given: bool = False
    statement_summary: str = ""
    
    # Evidence
    evidence_linking_to_crime: List[str] = field(default_factory=list)
    criminal_history: List[str] = field(default_factory=list)


@dataclass
class CrimeScene:
    """Homicide crime scene"""
    scene_id: str = field(default_factory=lambda: str(uuid4()))
    location: str = ""
    address: str = ""
    scene_type: str = ""  # Indoor, outdoor, vehicle, multiple locations
    
    # Scene characteristics
    primary_scene: bool = True  # vs secondary/body dump site
    secured: bool = False
    contaminated: bool = False
    contamination_notes: str = ""
    
    # Environmental
    weather_conditions: str = ""
    temperature: float = 0.0
    lighting_conditions: str = ""
    
    # Scene details
    point_of_entry: str = ""
    point_of_exit: str = ""
    signs_of_struggle: bool = False
    weapon_recovered: bool = False
    weapon_description: str = ""
    
    # Blood evidence
    blood_present: bool = False
    blood_spatter_pattern: str = ""
    blood_trail: bool = False
    
    # Evidence collected
    evidence_items: List[str] = field(default_factory=list)
    fingerprints_lifted: int = 0
    dna_samples_collected: int = 0
    photographs_taken: int = 0
    video_recorded: bool = False
    
    # Personnel
    first_responding_officer: str = ""
    lead_detective: str = ""
    crime_scene_technicians: List[str] = field(default_factory=list)
    medical_examiner: str = ""


class HomicideInvestigation:
    """Main homicide investigation case manager"""
    
    def __init__(self, case_number: str, lead_detective: str):
        self.case_number = case_number
        self.lead_detective = lead_detective
        self.status = InvestigationStatus.INITIAL_RESPONSE
        
        # Case details
        self.incident_date: Optional[datetime] = None
        self.classification: HomicideClassification = HomicideClassification.UNDETERMINED
        self.murder_type: Optional[MurderType] = None
        
        # Parties
        self.victims: List[Victim] = []
        self.suspects: List[Suspect] = []
        
        # Scenes
        self.crime_scenes: List[CrimeScene] = []
        
        # Investigation team
        self.detectives: List[str] = [lead_detective]
        self.crime_scene_techs: List[str] = []
        self.medical_examiner: str = ""
        
        # Evidence and leads
        self.evidence_log: List[Dict[str, Any]] = []
        self.witness_statements: List[str] = []
        self.leads: List[Dict[str, Any]] = []
        
        # Timeline
        self.timeline_events: List[Dict[str, Any]] = []
        
        # Case notes
        self.notes: List[str] = []
        self.case_summary: str = ""
    
    def add_victim(
        self,
        name: str,
        age: int = None,
        gender: str = "",
        identified: bool = True
    ) -> Victim:
        """Add victim to investigation"""
        victim = Victim(
            name=name,
            age=age,
            gender=gender,
            identified=identified
        )
        self.victims.append(victim)
        return victim
    
    def add_suspect(
        self,
        name: str,
        relationship_to_victim: str = "",
        person_of_interest: bool = True
    ) -> Suspect:
        """Add suspect or person of interest"""
        suspect = Suspect(
            name=name,
            relationship_to_victim=relationship_to_victim,
            person_of_interest=person_of_interest
        )
        self.suspects.append(suspect)
        return suspect
    
    def add_crime_scene(
        self,
        location: str,
        primary_scene: bool = True
    ) -> CrimeScene:
        """Add crime scene to investigation"""
        scene = CrimeScene(
            location=location,
            primary_scene=primary_scene,
            lead_detective=self.lead_detective
        )
        self.crime_scenes.append(scene)
        return scene
    
    def log_evidence(
        self,
        item_description: str,
        collected_by: str,
        location: str,
        evidence_type: str = ""
    ) -> None:
        """Log evidence item"""
        evidence = {
            "id": str(uuid4()),
            "description": item_description,
            "collected_by": collected_by,
            "location": location,
            "type": evidence_type,
            "collection_time": datetime.now(),
            "chain_of_custody": [collected_by]
        }
        self.evidence_log.append(evidence)
    
    def add_timeline_event(
        self,
        timestamp: datetime,
        event_description: str,
        source: str = ""
    ) -> None:
        """Add event to investigation timeline"""
        event = {
            "timestamp": timestamp,
            "description": event_description,
            "source": source
        }
        self.timeline_events.append(event)
        
        # Keep timeline sorted
        self.timeline_events.sort(key=lambda x: x["timestamp"])
    
    def update_status(self, new_status: InvestigationStatus) -> None:
        """Update investigation status"""
        self.status = new_status
        self.notes.append(
            f"Status updated to {new_status.value} at {datetime.now()}"
        )
    
    def classify_homicide(
        self,
        classification: HomicideClassification,
        murder_type: Optional[MurderType] = None
    ) -> None:
        """Classify the homicide"""
        self.classification = classification
        if murder_type:
            self.murder_type = murder_type
    
    def get_case_summary(self) -> Dict[str, Any]:
        """Generate comprehensive case summary"""
        return {
            "case_number": self.case_number,
            "status": self.status.value,
            "classification": self.classification.value,
            "murder_type": self.murder_type.value if self.murder_type else None,
            "incident_date": self.incident_date,
            "lead_detective": self.lead_detective,
            "victims": len(self.victims),
            "suspects": len(self.suspects),
            "suspects_arrested": sum(1 for s in self.suspects if s.arrested),
            "crime_scenes": len(self.crime_scenes),
            "evidence_items": len(self.evidence_log),
            "witness_statements": len(self.witness_statements),
            "timeline_events": len(self.timeline_events),
            "team_size": len(self.detectives) + len(self.crime_scene_techs)
        }


class TimeOfDeathEstimator:
    """Estimate time of death using various methods"""
    
    @staticmethod
    def estimate_from_body_temperature(
        body_temp_celsius: float,
        ambient_temp_celsius: float,
        body_location: str = "indoor"
    ) -> Dict[str, Any]:
        """
        Estimate time of death from body temperature (Algor mortis)
        Uses Glaister equation: Body loses ~0.78°C per hour (indoor)
        """
        normal_body_temp = 37.0  # Celsius
        temp_loss = normal_body_temp - body_temp_celsius
        
        # Cooling rate varies by environment
        cooling_rate = 0.78 if body_location == "indoor" else 1.0
        
        # Account for ambient temperature
        if ambient_temp_celsius < 20:
            cooling_rate *= 1.2  # Faster cooling in cold
        elif ambient_temp_celsius > 25:
            cooling_rate *= 0.8  # Slower cooling in warm
        
        hours_since_death = temp_loss / cooling_rate
        
        return {
            "estimated_hours": round(hours_since_death, 1),
            "estimated_range": f"{max(0, hours_since_death - 2):.1f} - {hours_since_death + 2:.1f} hours",
            "method": "algor_mortis",
            "reliability": "moderate" if hours_since_death < 24 else "low"
        }
    
    @staticmethod
    def estimate_from_rigor_mortis(
        rigor_state: str
    ) -> Dict[str, Any]:
        """
        Estimate based on rigor mortis progression
        - Begins: 2-6 hours
        - Full: 12 hours
        - Dissipates: 24-36 hours
        """
        estimates = {
            "absent": {"hours": "0-2", "description": "Recently deceased"},
            "beginning": {"hours": "2-6", "description": "Early rigor, starting in jaw"},
            "partial": {"hours": "6-12", "description": "Rigor spreading to extremities"},
            "full": {"hours": "12-24", "description": "Complete rigor throughout body"},
            "dissipating": {"hours": "24-36", "description": "Rigor weakening"},
            "absent_late": {"hours": "36+", "description": "Rigor fully dissipated"}
        }
        
        result = estimates.get(rigor_state, {"hours": "unknown", "description": "Cannot determine"})
        
        return {
            "estimated_range": result["hours"],
            "description": result["description"],
            "method": "rigor_mortis",
            "reliability": "low"  # Highly variable
        }
    
    @staticmethod
    def estimate_from_decomposition(
        decomp_stage: str,
        temperature_avg: float = 20.0
    ) -> Dict[str, Any]:
        """
        Estimate based on decomposition stage
        Highly dependent on environmental conditions
        """
        # Baseline estimates (at 20°C)
        stages = {
            "fresh": {"days": "0-1", "hours": "0-24"},
            "bloat": {"days": "1-3", "hours": "24-72"},
            "active_decay": {"days": "3-10", "hours": "72-240"},
            "advanced_decay": {"days": "10-25", "hours": "240-600"},
            "skeletal": {"days": "25+", "hours": "600+"}
        }
        
        result = stages.get(decomp_stage, {"days": "unknown", "hours": "unknown"})
        
        # Temperature adjustment
        temp_factor = "normal"
        if temperature_avg > 25:
            temp_factor = "faster (hot)"
        elif temperature_avg < 15:
            temp_factor = "slower (cold)"
        
        return {
            "estimated_days": result["days"],
            "estimated_hours": result["hours"],
            "decomposition_stage": decomp_stage,
            "temperature_factor": temp_factor,
            "method": "decomposition",
            "reliability": "very_low"  # Extremely variable
        }


def create_homicide_investigation(
    case_number: str,
    lead_detective: str,
    victim_name: str,
    location: str
) -> HomicideInvestigation:
    """Quick creation helper for new homicide investigation"""
    investigation = HomicideInvestigation(case_number, lead_detective)
    investigation.add_victim(victim_name, identified=True)
    investigation.add_crime_scene(location, primary_scene=True)
    investigation.incident_date = datetime.now()
    return investigation
