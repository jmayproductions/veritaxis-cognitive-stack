"""
Homicide Evidence Analysis Module
===================================

Physical evidence collection, forensic analysis, and evidence linking
for homicide investigations.

Author: Veritaxis Framework
Date: November 2, 2025
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any
from uuid import uuid4


class EvidenceType(Enum):
    """Types of physical evidence"""
    WEAPON = "weapon"
    BIOLOGICAL = "biological"  # Blood, tissue, hair
    FINGERPRINT = "fingerprint"
    DNA = "dna"
    TRACE = "trace"  # Fibers, glass, paint
    BALLISTIC = "ballistic"  # Bullets, casings, firearms
    DIGITAL = "digital"  # Phones, computers
    DOCUMENTARY = "documentary"  # Letters, notes
    IMPRESSION = "impression"  # Footprints, tire tracks
    TOXICOLOGY = "toxicology"
    TOOL_MARK = "tool_mark"
    CLOTHING = "clothing"
    PERSONAL_EFFECT = "personal_effect"


class AnalysisStatus(Enum):
    """Status of forensic analysis"""
    COLLECTED = "collected"
    SUBMITTED = "submitted_to_lab"
    IN_ANALYSIS = "in_analysis"
    ANALYSIS_COMPLETE = "analysis_complete"
    RESULTS_PENDING = "results_pending"
    INCONCLUSIVE = "inconclusive"
    MATCH_FOUND = "match_found"
    NO_MATCH = "no_match"


class DNAAnalysisType(Enum):
    """Types of DNA analysis"""
    STR = "str"  # Short Tandem Repeat
    MITOCHONDRIAL = "mitochondrial"
    YSTR = "y_str"  # Y-chromosome
    FAMILIAL = "familial"
    PHENOTYPING = "phenotyping"  # Physical characteristics


class BloodPatternType(Enum):
    """Blood spatter pattern types"""
    IMPACT_SPATTER = "impact_spatter"  # Low, medium, high velocity
    CAST_OFF = "cast_off"  # From swinging weapon
    ARTERIAL_SPURTING = "arterial_spurting"
    DRIP_PATTERN = "drip_pattern"
    POOL = "pool"
    TRANSFER = "transfer"  # Contact/wipe
    PROJECTED = "projected"
    VOID_PATTERN = "void_pattern"  # Absence of blood


@dataclass
class PhysicalEvidence:
    """Physical evidence item"""
    evidence_id: str = field(default_factory=lambda: str(uuid4()))
    item_number: str = ""  # Case evidence number
    evidence_type: EvidenceType = EvidenceType.TRACE
    
    # Description
    description: str = ""
    quantity: int = 1
    condition: str = ""  # Good, damaged, deteriorated
    
    # Collection
    collected_by: str = ""
    collection_location: str = ""
    collection_date: Optional[datetime] = None
    collection_method: str = ""
    
    # Chain of custody
    chain_of_custody: List[Dict[str, Any]] = field(default_factory=list)
    current_location: str = ""
    
    # Analysis
    analysis_status: AnalysisStatus = AnalysisStatus.COLLECTED
    submitted_to_lab: bool = False
    lab_case_number: str = ""
    analysis_results: str = ""
    
    # Linking
    linked_to_victim: bool = False
    linked_to_suspect: bool = False
    suspect_id: str = ""
    
    # Photos and documentation
    photographed: bool = False
    photo_numbers: List[str] = field(default_factory=list)
    sketched: bool = False
    notes: str = ""


@dataclass
class DNAEvidence:
    """DNA evidence and analysis"""
    dna_id: str = field(default_factory=lambda: str(uuid4()))
    source_evidence_id: str = ""
    
    # Sample details
    sample_type: str = ""  # Blood, saliva, semen, hair, tissue
    sample_location: str = ""
    collection_method: str = ""
    
    # Analysis
    analysis_type: DNAAnalysisType = DNAAnalysisType.STR
    dna_profile: str = ""  # DNA profile string
    codis_uploaded: bool = False  # Combined DNA Index System
    codis_hit: bool = False
    
    # Matching
    match_found: bool = False
    matched_to: str = ""  # Individual ID
    probability_match: float = 0.0
    
    # Quality
    sample_quality: str = ""  # Good, degraded, contaminated
    quantity_available: str = ""  # Sufficient, limited, trace
    
    # Results
    lab_report_id: str = ""
    analyst: str = ""
    analysis_date: Optional[datetime] = None


@dataclass
class BallisticEvidence:
    """Ballistic evidence - firearms and ammunition"""
    ballistic_id: str = field(default_factory=lambda: str(uuid4()))
    
    # Type
    evidence_type: str = ""  # Firearm, bullet, casing, shotgun wad
    
    # Firearm details (if applicable)
    firearm_type: str = ""  # Handgun, rifle, shotgun
    manufacturer: str = ""
    model: str = ""
    caliber: str = ""
    serial_number: str = ""
    
    # Ammunition
    bullet_caliber: str = ""
    bullet_type: str = ""  # FMJ, hollow point, wadcutter
    casing_brand: str = ""
    
    # Analysis
    test_fired: bool = False
    nibin_entered: bool = False  # National Integrated Ballistic Information Network
    nibin_hit: bool = False
    
    # Comparison results
    matched_to_firearm: bool = False
    matched_firearm_id: str = ""
    matched_to_other_crime: bool = False
    
    # Trajectory
    trajectory_analyzed: bool = False
    entry_angle: str = ""
    exit_angle: str = ""
    shooting_distance: str = ""  # Contact, close, intermediate, distant
    
    # GSR (Gunshot Residue)
    gsr_present: bool = False
    gsr_pattern: str = ""


@dataclass
class BloodSpatterEvidence:
    """Blood spatter pattern analysis"""
    spatter_id: str = field(default_factory=lambda: str(uuid4()))
    location: str = ""
    pattern_type: BloodPatternType = BloodPatternType.DRIP_PATTERN
    
    # Pattern characteristics
    droplet_size: str = ""  # Small, medium, large
    directionality: str = ""
    distribution: str = ""  # Concentrated, dispersed
    
    # Analysis
    velocity_category: str = ""  # Low (<5 ft/s), medium (5-25), high (>100)
    impact_angle: str = ""
    point_of_origin: str = ""
    
    # Interpretation
    sequence_of_events: List[str] = field(default_factory=list)
    position_of_victim: str = ""
    position_of_attacker: str = ""
    number_of_blows: int = 0
    
    # Documentation
    photographed: bool = False
    measured: bool = False
    reconstruction_performed: bool = False


class EvidenceManager:
    """Manage all physical evidence for homicide case"""
    
    def __init__(self, case_number: str):
        self.case_number = case_number
        self.evidence_items: List[PhysicalEvidence] = []
        self.dna_evidence: List[DNAEvidence] = []
        self.ballistic_evidence: List[BallisticEvidence] = []
        self.blood_spatter: List[BloodSpatterEvidence] = []
        
        self.evidence_counter = 1
    
    def collect_evidence(
        self,
        evidence_type: EvidenceType,
        description: str,
        location: str,
        collected_by: str
    ) -> PhysicalEvidence:
        """Collect physical evidence item"""
        item = PhysicalEvidence(
            item_number=f"{self.case_number}-{self.evidence_counter:04d}",
            evidence_type=evidence_type,
            description=description,
            collection_location=location,
            collected_by=collected_by,
            collection_date=datetime.now(),
            current_location="evidence_room"
        )
        
        # Initialize chain of custody
        item.chain_of_custody.append({
            "timestamp": datetime.now(),
            "transferred_to": collected_by,
            "action": "collected",
            "location": location
        })
        
        self.evidence_items.append(item)
        self.evidence_counter += 1
        
        return item
    
    def transfer_evidence(
        self,
        evidence_id: str,
        transferred_to: str,
        new_location: str,
        purpose: str = ""
    ) -> bool:
        """Transfer evidence in chain of custody"""
        for item in self.evidence_items:
            if item.evidence_id == evidence_id:
                item.chain_of_custody.append({
                    "timestamp": datetime.now(),
                    "transferred_to": transferred_to,
                    "action": "transferred",
                    "purpose": purpose,
                    "location": new_location
                })
                item.current_location = new_location
                return True
        return False
    
    def submit_to_lab(
        self,
        evidence_id: str,
        lab_name: str,
        analysis_requested: str
    ) -> bool:
        """Submit evidence to forensic laboratory"""
        for item in self.evidence_items:
            if item.evidence_id == evidence_id:
                item.submitted_to_lab = True
                item.analysis_status = AnalysisStatus.SUBMITTED
                item.current_location = lab_name
                
                item.chain_of_custody.append({
                    "timestamp": datetime.now(),
                    "transferred_to": lab_name,
                    "action": "submitted_for_analysis",
                    "purpose": analysis_requested,
                    "location": lab_name
                })
                return True
        return False
    
    def add_dna_sample(
        self,
        sample_type: str,
        sample_location: str,
        source_evidence_id: str = ""
    ) -> DNAEvidence:
        """Add DNA sample"""
        dna = DNAEvidence(
            source_evidence_id=source_evidence_id,
            sample_type=sample_type,
            sample_location=sample_location,
            collection_method="standard_collection"
        )
        
        self.dna_evidence.append(dna)
        return dna
    
    def add_ballistic_evidence(
        self,
        evidence_type: str,
        caliber: str = "",
        location: str = ""
    ) -> BallisticEvidence:
        """Add ballistic evidence"""
        ballistic = BallisticEvidence(
            evidence_type=evidence_type,
            bullet_caliber=caliber
        )
        
        self.ballistic_evidence.append(ballistic)
        return ballistic
    
    def analyze_blood_spatter(
        self,
        location: str,
        pattern_type: BloodPatternType
    ) -> BloodSpatterEvidence:
        """Document blood spatter pattern"""
        spatter = BloodSpatterEvidence(
            location=location,
            pattern_type=pattern_type,
            photographed=True,
            measured=True
        )
        
        self.blood_spatter.append(spatter)
        return spatter
    
    def link_evidence_to_suspect(
        self,
        evidence_id: str,
        suspect_id: str,
        match_type: str = ""
    ) -> bool:
        """Link physical evidence to suspect"""
        for item in self.evidence_items:
            if item.evidence_id == evidence_id:
                item.linked_to_suspect = True
                item.suspect_id = suspect_id
                item.notes += f"\nLinked to suspect {suspect_id}: {match_type}"
                return True
        return False
    
    def get_evidence_summary(self) -> Dict[str, Any]:
        """Generate evidence summary"""
        return {
            "total_items": len(self.evidence_items),
            "submitted_to_lab": sum(1 for e in self.evidence_items if e.submitted_to_lab),
            "analysis_complete": sum(
                1 for e in self.evidence_items 
                if e.analysis_status == AnalysisStatus.ANALYSIS_COMPLETE
            ),
            "linked_to_suspect": sum(1 for e in self.evidence_items if e.linked_to_suspect),
            "dna_samples": len(self.dna_evidence),
            "dna_matches": sum(1 for d in self.dna_evidence if d.match_found),
            "ballistic_items": len(self.ballistic_evidence),
            "blood_spatter_patterns": len(self.blood_spatter),
            "evidence_types": self._count_evidence_types()
        }
    
    def _count_evidence_types(self) -> Dict[str, int]:
        """Count evidence by type"""
        counts: Dict[str, int] = {}
        for item in self.evidence_items:
            type_name = item.evidence_type.value
            counts[type_name] = counts.get(type_name, 0) + 1
        return counts


class FingerprintAnalyzer:
    """Fingerprint evidence analysis"""
    
    def __init__(self):
        self.fingerprints: List[Dict[str, Any]] = []
    
    def lift_fingerprint(
        self,
        location: str,
        quality: str = "good"
    ) -> Dict[str, Any]:
        """Document lifted fingerprint"""
        fingerprint = {
            "id": str(uuid4()),
            "location": location,
            "quality": quality,
            "lifted_date": datetime.now(),
            "afis_searched": False,  # Automated Fingerprint Identification System
            "match_found": False,
            "matched_to": "",
            "classification": ""  # Whorl, loop, arch
        }
        
        self.fingerprints.append(fingerprint)
        return fingerprint
    
    def search_afis(
        self,
        fingerprint_id: str,
        match_found: bool = False,
        matched_to: str = ""
    ) -> bool:
        """Record AFIS search results"""
        for fp in self.fingerprints:
            if fp["id"] == fingerprint_id:
                fp["afis_searched"] = True
                fp["match_found"] = match_found
                fp["matched_to"] = matched_to
                return True
        return False
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get fingerprint statistics"""
        return {
            "total_prints": len(self.fingerprints),
            "afis_searched": sum(1 for fp in self.fingerprints if fp["afis_searched"]),
            "matches_found": sum(1 for fp in self.fingerprints if fp["match_found"]),
            "good_quality": sum(1 for fp in self.fingerprints if fp["quality"] == "good")
        }
