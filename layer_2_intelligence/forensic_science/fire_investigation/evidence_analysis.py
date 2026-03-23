"""
Evidence Analysis Module
========================

Physical evidence management, laboratory analysis coordination,
and accelerant detection for fire investigations.

Author: Veritaxis Framework
Date: November 2, 2025
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any
from uuid import uuid4


class EvidenceType(Enum):
    """Types of fire evidence"""
    ACCELERANT_SAMPLE = "accelerant_sample"
    DEBRIS = "debris"
    ELECTRICAL_COMPONENT = "electrical_component"
    APPLIANCE = "appliance"
    INCENDIARY_DEVICE = "incendiary_device"
    BURN_PATTERN_PHOTO = "burn_pattern_photo"
    WITNESS_STATEMENT = "witness_statement"
    VIDEO_AUDIO = "video_audio"
    DOCUMENT = "document"
    OTHER_PHYSICAL = "other_physical"


class AnalysisType(Enum):
    """Laboratory analysis types"""
    GC_MS = "gas_chromatography_mass_spectrometry"  # Accelerant detection
    FTIR = "fourier_transform_infrared"  # Material identification
    XRF = "x_ray_fluorescence"  # Elemental analysis
    SEM_EDX = "scanning_electron_microscopy"  # Microanalysis
    VISUAL_EXAMINATION = "visual_examination"
    ELECTRICAL_TESTING = "electrical_testing"
    FIRE_DEBRIS = "fire_debris_analysis"


class EvidenceStatus(Enum):
    """Evidence processing status"""
    COLLECTED = "collected"
    IN_TRANSIT = "in_transit"
    IN_STORAGE = "in_storage"
    AT_LABORATORY = "at_laboratory"
    ANALYSIS_COMPLETE = "analysis_complete"
    RETURNED = "returned"
    DISPOSED = "disposed"


@dataclass
class ChainOfCustody:
    """Chain of custody record"""
    evidence_id: str
    transfers: List[Dict[str, Any]] = field(default_factory=list)
    
    def add_transfer(
        self,
        from_person: str,
        to_person: str,
        purpose: str,
        notes: str = ""
    ) -> None:
        """Record custody transfer"""
        transfer = {
            "timestamp": datetime.now(),
            "from": from_person,
            "to": to_person,
            "purpose": purpose,
            "notes": notes
        }
        self.transfers.append(transfer)
    
    def get_current_custodian(self) -> Optional[str]:
        """Get current evidence custodian"""
        if not self.transfers:
            return None
        return self.transfers[-1]["to"]
    
    def verify_chain(self) -> bool:
        """Verify chain integrity"""
        # Check for gaps in chain
        for i in range(1, len(self.transfers)):
            if self.transfers[i]["from"] != self.transfers[i-1]["to"]:
                return False
        return True


@dataclass
class PhysicalEvidence:
    """Physical evidence item"""
    evidence_id: str = field(default_factory=lambda: str(uuid4()))
    case_number: str = ""
    evidence_type: EvidenceType = EvidenceType.OTHER_PHYSICAL
    description: str = ""
    location_found: str = ""
    
    # Collection details
    collected_by: str = ""
    collection_date: Optional[datetime] = None
    collection_method: str = ""
    
    # Physical characteristics
    quantity: float = 1.0
    unit: str = "item"
    weight: Optional[float] = None  # grams
    dimensions: Dict[str, float] = field(default_factory=dict)
    
    # Storage
    container_type: str = ""
    storage_location: str = ""
    status: EvidenceStatus = EvidenceStatus.COLLECTED
    
    # Chain of custody
    chain_of_custody: Optional[ChainOfCustody] = None
    
    # Photos
    photo_ids: List[str] = field(default_factory=list)
    
    # Analysis
    analysis_requested: List[AnalysisType] = field(default_factory=list)
    analysis_results: Dict[str, Any] = field(default_factory=dict)
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AccelerantSample:
    """Fire debris sample for accelerant analysis"""
    sample_id: str = field(default_factory=lambda: str(uuid4()))
    parent_evidence_id: str = ""
    location: str = ""
    substrate: str = ""  # Carpet, wood, concrete, etc.
    
    # Collection
    collection_method: str = "clean metal can"
    container_sealed: bool = True
    control_sample: bool = False
    
    # Analysis
    analysis_method: AnalysisType = AnalysisType.GC_MS
    accelerant_detected: bool = False
    accelerant_type: str = ""
    concentration: str = ""  # Light, medium, heavy
    
    # Lab results
    lab_report_id: str = ""
    analysis_date: Optional[datetime] = None
    analyst: str = ""
    
    findings: List[str] = field(default_factory=list)


@dataclass
class LabAnalysisRequest:
    """Laboratory analysis request"""
    request_id: str = field(default_factory=lambda: str(uuid4()))
    case_number: str = ""
    evidence_ids: List[str] = field(default_factory=list)
    analysis_types: List[AnalysisType] = field(default_factory=list)
    
    requesting_investigator: str = ""
    request_date: datetime = field(default_factory=datetime.now)
    priority: str = "NORMAL"  # ROUTINE, NORMAL, URGENT
    
    specific_questions: List[str] = field(default_factory=list)
    background_info: str = ""
    
    # Laboratory
    lab_name: str = ""
    lab_case_number: str = ""
    assigned_analyst: str = ""
    
    # Status
    submitted_date: Optional[datetime] = None
    completed_date: Optional[datetime] = None
    results: Dict[str, Any] = field(default_factory=dict)


class FireEvidenceManager:
    """Manage fire investigation evidence"""
    
    def __init__(self, case_number: str):
        self.case_number = case_number
        self.evidence_items: Dict[str, PhysicalEvidence] = {}
        self.accelerant_samples: Dict[str, AccelerantSample] = {}
        self.lab_requests: Dict[str, LabAnalysisRequest] = {}
        self.evidence_log: List[Dict[str, Any]] = []
        
    def collect_evidence(
        self,
        evidence_type: EvidenceType,
        description: str,
        location: str,
        collected_by: str,
        container_type: str = "paper bag"
    ) -> PhysicalEvidence:
        """Collect physical evidence"""
        evidence = PhysicalEvidence(
            case_number=self.case_number,
            evidence_type=evidence_type,
            description=description,
            location_found=location,
            collected_by=collected_by,
            collection_date=datetime.now(),
            container_type=container_type
        )
        
        # Initialize chain of custody
        evidence.chain_of_custody = ChainOfCustody(evidence_id=evidence.evidence_id)
        evidence.chain_of_custody.add_transfer(
            from_person="SCENE",
            to_person=collected_by,
            purpose="Collection"
        )
        
        self.evidence_items[evidence.evidence_id] = evidence
        self._log_action(evidence.evidence_id, "collected", f"Collected by {collected_by}")
        
        return evidence
    
    def collect_accelerant_sample(
        self,
        location: str,
        substrate: str,
        collected_by: str,
        control_sample: bool = False
    ) -> AccelerantSample:
        """Collect fire debris sample for accelerant analysis"""
        # Create parent evidence item
        evidence = self.collect_evidence(
            evidence_type=EvidenceType.ACCELERANT_SAMPLE,
            description=f"Fire debris sample - {substrate}",
            location=location,
            collected_by=collected_by,
            container_type="clean metal can"
        )
        
        # Create accelerant sample
        sample = AccelerantSample(
            parent_evidence_id=evidence.evidence_id,
            location=location,
            substrate=substrate,
            control_sample=control_sample
        )
        
        self.accelerant_samples[sample.sample_id] = sample
        
        return sample
    
    def transfer_evidence(
        self,
        evidence_id: str,
        from_person: str,
        to_person: str,
        purpose: str
    ) -> bool:
        """Transfer evidence custody"""
        if evidence_id not in self.evidence_items:
            return False
        
        evidence = self.evidence_items[evidence_id]
        
        if evidence.chain_of_custody:
            evidence.chain_of_custody.add_transfer(
                from_person=from_person,
                to_person=to_person,
                purpose=purpose
            )
        
        self._log_action(evidence_id, "transferred", f"{from_person} → {to_person}")
        return True
    
    def update_evidence_status(
        self,
        evidence_id: str,
        new_status: EvidenceStatus
    ) -> bool:
        """Update evidence status"""
        if evidence_id not in self.evidence_items:
            return False
        
        evidence = self.evidence_items[evidence_id]
        evidence.status = new_status
        
        self._log_action(evidence_id, "status_updated", new_status.value)
        return True
    
    def submit_lab_request(
        self,
        evidence_ids: List[str],
        analysis_types: List[AnalysisType],
        investigator: str,
        lab_name: str,
        priority: str = "NORMAL"
    ) -> LabAnalysisRequest:
        """Submit laboratory analysis request"""
        request = LabAnalysisRequest(
            case_number=self.case_number,
            evidence_ids=evidence_ids,
            analysis_types=analysis_types,
            requesting_investigator=investigator,
            lab_name=lab_name,
            priority=priority,
            submitted_date=datetime.now()
        )
        
        # Update evidence status
        for evidence_id in evidence_ids:
            if evidence_id in self.evidence_items:
                self.evidence_items[evidence_id].status = EvidenceStatus.AT_LABORATORY
        
        self.lab_requests[request.request_id] = request
        
        return request
    
    def record_lab_results(
        self,
        request_id: str,
        results: Dict[str, Any]
    ) -> bool:
        """Record laboratory analysis results"""
        if request_id not in self.lab_requests:
            return False
        
        request = self.lab_requests[request_id]
        request.results = results
        request.completed_date = datetime.now()
        
        # Update evidence status
        for evidence_id in request.evidence_ids:
            if evidence_id in self.evidence_items:
                self.evidence_items[evidence_id].status = EvidenceStatus.ANALYSIS_COMPLETE
                self.evidence_items[evidence_id].analysis_results = results
        
        return True
    
    def _log_action(self, evidence_id: str, action: str, details: str) -> None:
        """Log evidence action"""
        self.evidence_log.append({
            "timestamp": datetime.now(),
            "evidence_id": evidence_id,
            "action": action,
            "details": details
        })
    
    def get_evidence_by_type(self, evidence_type: EvidenceType) -> List[PhysicalEvidence]:
        """Get all evidence of specific type"""
        return [
            evidence for evidence in self.evidence_items.values()
            if evidence.evidence_type == evidence_type
        ]
    
    def generate_evidence_summary(self) -> Dict[str, Any]:
        """Generate evidence summary"""
        return {
            "total_items": len(self.evidence_items),
            "accelerant_samples": len(self.accelerant_samples),
            "lab_requests": len(self.lab_requests),
            "by_type": {
                etype.value: len(self.get_evidence_by_type(etype))
                for etype in EvidenceType
            },
            "by_status": {
                status.value: sum(
                    1 for e in self.evidence_items.values()
                    if e.status == status
                )
                for status in EvidenceStatus
            }
        }


class AccelerantAnalysis:
    """Accelerant detection and analysis"""
    
    @staticmethod
    def analyze_gc_ms_results(
        chromatogram_data: Dict[str, float],
        threshold: float = 0.01
    ) -> Dict[str, Any]:
        """Analyze GC-MS chromatogram for accelerants"""
        # Simplified accelerant detection
        detected_compounds = {
            compound: concentration
            for compound, concentration in chromatogram_data.items()
            if concentration >= threshold
        }
        
        # Identify accelerant class
        accelerant_class = "UNKNOWN"
        if any("toluene" in c.lower() for c in detected_compounds):
            accelerant_class = "GASOLINE"
        elif any("naphthalene" in c.lower() for c in detected_compounds):
            accelerant_class = "KEROSENE"
        
        return {
            "accelerant_detected": len(detected_compounds) > 0,
            "accelerant_class": accelerant_class,
            "detected_compounds": detected_compounds,
            "compound_count": len(detected_compounds)
        }
    
    @staticmethod
    def compare_to_reference(
        sample_data: Dict[str, float],
        reference_data: Dict[str, float],
        tolerance: float = 0.1
    ) -> Dict[str, Any]:
        """Compare sample to reference accelerant"""
        matches = 0
        total = 0
        
        for compound in reference_data:
            if compound in sample_data:
                total += 1
                ref_val = reference_data[compound]
                sample_val = sample_data[compound]
                
                if abs(ref_val - sample_val) / ref_val <= tolerance:
                    matches += 1
        
        match_percentage = (matches / total * 100) if total > 0 else 0
        
        return {
            "match_percentage": match_percentage,
            "compounds_matched": matches,
            "compounds_compared": total,
            "likely_match": match_percentage >= 70
        }
    
    @staticmethod
    def assess_evaporation(
        sample_date: datetime,
        analysis_date: datetime,
        accelerant_type: str
    ) -> str:
        """Assess accelerant evaporation effects"""
        days_elapsed = (analysis_date - sample_date).days
        
        # Evaporation rates vary by accelerant
        if accelerant_type.upper() == "GASOLINE":
            if days_elapsed > 7:
                return "SIGNIFICANT_EVAPORATION"
            elif days_elapsed > 3:
                return "MODERATE_EVAPORATION"
        elif accelerant_type.upper() == "KEROSENE":
            if days_elapsed > 14:
                return "MODERATE_EVAPORATION"
        
        return "MINIMAL_EVAPORATION"
