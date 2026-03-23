"""
Autopsy and Forensic Pathology Module
======================================

Autopsy procedures, forensic pathology findings, and medical
examiner reports for homicide investigations.

Author: Veritaxis Framework
Date: November 2, 2025
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional
from uuid import uuid4


class InjuryType(Enum):
    """Types of injuries"""
    GUNSHOT = "gunshot"
    STAB_WOUND = "stab_wound"
    BLUNT_FORCE = "blunt_force"
    LIGATURE_MARK = "ligature_mark"
    DEFENSIVE_WOUND = "defensive_wound"
    ABRASION = "abrasion"
    CONTUSION = "contusion"
    LACERATION = "laceration"
    FRACTURE = "fracture"
    BURN = "burn"


@dataclass
class Injury:
    """Individual injury documentation"""
    injury_id: str = field(default_factory=lambda: str(uuid4()))
    injury_type: InjuryType = InjuryType.CONTUSION
    location: str = ""  # Body location
    description: str = ""
    size: str = ""  # Dimensions
    fatal: bool = False
    ante_mortem: bool = True  # Before death
    peri_mortem: bool = False  # At time of death
    post_mortem: bool = False  # After death


@dataclass
class AutopsyReport:
    """Complete autopsy report"""
    report_id: str = field(default_factory=lambda: str(uuid4()))
    case_number: str = ""
    victim_id: str = ""
    
    # Pathologist
    medical_examiner: str = ""
    autopsy_date: Optional[datetime] = None
    location: str = ""  # Morgue/facility
    
    # External examination
    body_length: float = 0.0  # cm
    body_weight: float = 0.0  # kg
    external_injuries: List[Injury] = field(default_factory=list)
    clothing_description: str = ""
    rigor_mortis_state: str = ""
    livor_mortis_pattern: str = ""
    decomposition_state: str = ""
    
    # Internal examination
    internal_injuries: List[Injury] = field(default_factory=list)
    organ_weights: Dict[str, float] = field(default_factory=dict)
    internal_findings: List[str] = field(default_factory=list)
    
    # Toxicology
    toxicology_ordered: bool = False
    toxicology_findings: Dict[str, str] = field(default_factory=dict)
    blood_alcohol_level: float = 0.0
    drugs_present: List[str] = field(default_factory=list)
    
    # Conclusions
    cause_of_death: str = ""
    manner_of_death: str = ""
    contributing_factors: List[str] = field(default_factory=list)
    time_of_death_estimate: str = ""
    
    # Special findings
    sexual_assault_evidence: bool = False
    pregnancy: bool = False
    disease_present: List[str] = field(default_factory=list)
    
    notes: str = ""


class AutopsyAnalyzer:
    """Analyze autopsy findings"""
    
    def __init__(self):
        self.reports: List[AutopsyReport] = []
    
    def create_report(
        self,
        case_number: str,
        victim_id: str,
        medical_examiner: str
    ) -> AutopsyReport:
        """Create new autopsy report"""
        report = AutopsyReport(
            case_number=case_number,
            victim_id=victim_id,
            medical_examiner=medical_examiner,
            autopsy_date=datetime.now()
        )
        self.reports.append(report)
        return report
    
    def add_injury(
        self,
        report_id: str,
        injury_type: InjuryType,
        location: str,
        description: str,
        fatal: bool = False
    ) -> bool:
        """Add injury to autopsy report"""
        for report in self.reports:
            if report.report_id == report_id:
                injury = Injury(
                    injury_type=injury_type,
                    location=location,
                    description=description,
                    fatal=fatal
                )
                report.external_injuries.append(injury)
                return True
        return False
    
    def determine_sequence_of_injuries(
        self,
        report_id: str
    ) -> List[str]:
        """Analyze sequence based on injury characteristics"""
        for report in self.reports:
            if report.report_id == report_id:
                sequence = []
                
                # Fatal injuries likely last
                non_fatal = [i for i in report.external_injuries if not i.fatal]
                fatal = [i for i in report.external_injuries if i.fatal]
                
                for i in non_fatal:
                    sequence.append(f"{i.injury_type.value} to {i.location}")
                for i in fatal:
                    sequence.append(f"FATAL: {i.injury_type.value} to {i.location}")
                
                return sequence
        return []
