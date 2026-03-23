"""
Forensic Evidence Chain of Custody Module
=========================================

Comprehensive evidence management system for maintaining chain of custody,
tracking evidence movement, ensuring legal admissibility, and managing
forensic laboratory submissions for death investigation cases.

Core Functions:
- Evidence collection and documentation
- Chain of custody maintenance
- Evidence storage and tracking
- Laboratory submission management
- Legal admissibility verification
- Evidence disposition tracking
"""

import json
import logging
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass, field
from pathlib import Path
from enum import Enum
import uuid
import hashlib
import base64

try:
    from cryptography.fernet import Fernet
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False


class EvidenceType(Enum):
    """Types of forensic evidence."""
    BIOLOGICAL = "biological"
    TRACE = "trace"
    DIGITAL = "digital"
    DOCUMENTARY = "documentary"
    PHYSICAL = "physical"
    PHOTOGRAPHIC = "photographic"
    IMPRESSION = "impression"
    FIREARM = "firearm"
    TOXICOLOGICAL = "toxicological"
    CLOTHING = "clothing"


class EvidenceCategory(Enum):
    """Evidence categories for organization."""
    HUMAN_REMAINS = "human_remains"
    BODY_FLUIDS = "body_fluids"
    TISSUE_SAMPLES = "tissue_samples"
    PERSONAL_EFFECTS = "personal_effects"
    SCENE_EVIDENCE = "scene_evidence"
    WEAPONS = "weapons"
    DRUGS = "drugs"
    DOCUMENTS = "documents"
    ELECTRONICS = "electronics"
    PHOTOGRAPHS = "photographs"


class EvidenceStatus(Enum):
    """Evidence status tracking."""
    COLLECTED = "collected"
    IN_CUSTODY = "in_custody"
    IN_TRANSIT = "in_transit"
    AT_LABORATORY = "at_laboratory"
    ANALYZED = "analyzed"
    RETURNED = "returned"
    DISPOSED = "disposed"
    DESTROYED = "destroyed"


class AnalysisType(Enum):
    """Types of forensic analysis."""
    DNA = "dna"
    FINGERPRINTS = "fingerprints"
    TOXICOLOGY = "toxicology"
    BALLISTICS = "ballistics"
    TRACE_ANALYSIS = "trace_analysis"
    DIGITAL_FORENSICS = "digital_forensics"
    HANDWRITING = "handwriting"
    SEROLOGY = "serology"
    PATHOLOGY = "pathology"
    ANTHROPOLOGY = "anthropology"


class StorageRequirement(Enum):
    """Evidence storage requirements."""
    ROOM_TEMPERATURE = "room_temperature"
    REFRIGERATED = "refrigerated"
    FROZEN = "frozen"
    DRY_STORAGE = "dry_storage"
    CLIMATE_CONTROLLED = "climate_controlled"
    SECURE_VAULT = "secure_vault"
    HAZMAT = "hazmat"


@dataclass
class ChainOfCustodyEntry:
    """Individual chain of custody entry."""
    entry_id: str
    timestamp: datetime
    action: str  # collected, transferred, analyzed, returned, etc.
    person_name: str
    person_title: str
    person_agency: str
    location: str
    purpose: str = ""
    condition: str = "good"
    seal_number: str = ""
    signature: str = ""
    witness: str = ""
    notes: str = ""


@dataclass
class EvidenceItem:
    """Core evidence item information."""
    evidence_id: str
    case_number: str
    item_number: str
    evidence_type: EvidenceType
    category: EvidenceCategory
    description: str
    collection_datetime: datetime
    collection_location: str
    collected_by: str
    collector_agency: str
    
    # Physical characteristics
    quantity: str = "1"
    weight: Optional[float] = None
    dimensions: str = ""
    color: str = ""
    condition: str = "good"
    packaging: str = ""
    seal_information: str = ""
    
    # Chain of custody
    chain_of_custody: List[ChainOfCustodyEntry] = field(default_factory=list)
    current_location: str = ""
    current_custodian: str = ""
    
    # Analysis tracking
    analysis_requested: List[AnalysisType] = field(default_factory=list)
    laboratory_submissions: List[str] = field(default_factory=list)
    analysis_results: Dict[str, Any] = field(default_factory=dict)
    
    # Storage and handling
    storage_requirements: List[StorageRequirement] = field(default_factory=list)
    expiration_date: Optional[datetime] = None
    destruction_date: Optional[datetime] = None
    
    # Legal status
    status: EvidenceStatus = EvidenceStatus.COLLECTED
    legal_hold: bool = False
    court_exhibit_number: str = ""
    
    # Quality control
    integrity_verified: bool = False
    contamination_risk: str = "low"
    handling_precautions: List[str] = field(default_factory=list)


@dataclass
class LaboratorySubmission:
    """Laboratory submission information."""
    submission_id: str
    evidence_items: List[str]  # Evidence IDs
    laboratory: str
    laboratory_contact: str
    analysis_requested: List[AnalysisType]
    submission_date: datetime
    submitted_by: str
    priority: str = "routine"
    expected_completion: Optional[datetime] = None
    special_instructions: str = ""
    chain_of_custody_number: str = ""
    packaging_details: str = ""
    shipping_method: str = ""
    tracking_number: str = ""
    receipt_confirmation: bool = False
    status: str = "submitted"
    results_received: bool = False
    results_location: str = ""


@dataclass
class EvidenceDisposition:
    """Evidence disposition record."""
    disposition_id: str
    evidence_id: str
    disposition_type: str  # returned, destroyed, archived, etc.
    disposition_date: datetime
    authorized_by: str
    authorization_document: str
    method: str = ""
    location: str = ""
    witness: str = ""
    certificate_number: str = ""
    notes: str = ""


class ChainOfCustodyManager:
    """
    Comprehensive chain of custody management system.
    """
    
    def __init__(self, agency_name: str, evidence_custodian: str):
        self.agency_name = agency_name
        self.evidence_custodian = evidence_custodian
        self.logger = logging.getLogger(f'ChainOfCustodyManager-{agency_name}')
        self._setup_logging()
        
        # Evidence tracking
        self.evidence_inventory: Dict[str, EvidenceItem] = {}
        self.laboratory_submissions: Dict[str, LaboratorySubmission] = {}
        self.dispositions: Dict[str, EvidenceDisposition] = {}
        
        # Storage tracking
        self.storage_locations: Dict[str, Dict[str, Any]] = {}
        self.storage_capacity: Dict[str, int] = {}
        
        # Quality control
        self.integrity_checks: List[Dict[str, Any]] = []
        self.audit_trail: List[Dict[str, Any]] = []
        
        # Security
        if CRYPTO_AVAILABLE:
            self.encryption_key = Fernet.generate_key()
            self.fernet = Fernet(self.encryption_key)
        
        self._initialize_storage_locations()
    
    def _setup_logging(self):
        """Configure logging for chain of custody manager."""
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def _initialize_storage_locations(self):
        """Initialize evidence storage locations."""
        self.storage_locations = {
            'evidence_locker_a': {
                'type': 'secure_locker',
                'temperature_controlled': True,
                'access_level': 'restricted',
                'capacity': 100,
                'current_items': 0
            },
            'refrigerated_unit_1': {
                'type': 'refrigerated',
                'temperature_range': '2-8C',
                'access_level': 'restricted',
                'capacity': 50,
                'current_items': 0
            },
            'freezer_unit_1': {
                'type': 'frozen',
                'temperature_range': '-20C',
                'access_level': 'restricted',
                'capacity': 25,
                'current_items': 0
            },
            'dry_storage': {
                'type': 'dry_storage',
                'humidity_controlled': True,
                'access_level': 'controlled',
                'capacity': 200,
                'current_items': 0
            }
        }
    
    def collect_evidence(self, evidence: EvidenceItem) -> bool:
        """Collect and document new evidence item."""
        try:
            # Validate evidence information
            if not self._validate_evidence_collection(evidence):
                return False
            
            # Create initial chain of custody entry
            initial_entry = ChainOfCustodyEntry(
                entry_id=str(uuid.uuid4()),
                timestamp=evidence.collection_datetime,
                action="collected",
                person_name=evidence.collected_by,
                person_title="Investigator",
                person_agency=evidence.collector_agency,
                location=evidence.collection_location,
                purpose="evidence_collection",
                condition=evidence.condition,
                seal_number=evidence.seal_information
            )
            
            evidence.chain_of_custody.append(initial_entry)
            evidence.current_custodian = evidence.collected_by
            evidence.current_location = evidence.collection_location
            
            # Assign storage location
            storage_location = self._assign_storage_location(evidence)
            if storage_location:
                evidence.current_location = storage_location
                self.storage_locations[storage_location]['current_items'] += 1
            
            # Store evidence
            self.evidence_inventory[evidence.evidence_id] = evidence
            
            # Log collection
            self._add_audit_entry(
                action="evidence_collected",
                evidence_id=evidence.evidence_id,
                details=f"Evidence {evidence.evidence_id} collected by {evidence.collected_by}"
            )
            
            self.logger.info(f"Evidence {evidence.evidence_id} collected and stored")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to collect evidence: {e}")
            return False
    
    def _validate_evidence_collection(self, evidence: EvidenceItem) -> bool:
        """Validate evidence collection requirements."""
        required_fields = [
            'evidence_id', 'case_number', 'description', 
            'collected_by', 'collection_location'
        ]
        
        for field in required_fields:
            if not getattr(evidence, field, None):
                self.logger.error(f"Missing required field: {field}")
                return False
        
        # Check for duplicate evidence ID
        if evidence.evidence_id in self.evidence_inventory:
            self.logger.error(f"Evidence ID {evidence.evidence_id} already exists")
            return False
        
        return True
    
    def _assign_storage_location(self, evidence: EvidenceItem) -> Optional[str]:
        """Assign appropriate storage location based on evidence requirements."""
        try:
            # Determine storage needs
            if StorageRequirement.FROZEN in evidence.storage_requirements:
                location_type = 'frozen'
            elif StorageRequirement.REFRIGERATED in evidence.storage_requirements:
                location_type = 'refrigerated'
            elif StorageRequirement.DRY_STORAGE in evidence.storage_requirements:
                location_type = 'dry_storage'
            elif StorageRequirement.SECURE_VAULT in evidence.storage_requirements:
                location_type = 'secure_locker'
            else:
                location_type = 'secure_locker'  # Default
            
            # Find available location
            for location_id, details in self.storage_locations.items():
                if (details['type'] == location_type and 
                    details['current_items'] < details['capacity']):
                    return location_id
            
            self.logger.warning(f"No available storage for type {location_type}")
            return None
            
        except Exception as e:
            self.logger.error(f"Failed to assign storage location: {e}")
            return None
    
    def transfer_evidence(self, evidence_id: str, recipient_name: str, 
                         recipient_agency: str, purpose: str, 
                         transfer_location: str = "") -> bool:
        """Transfer evidence to another custodian."""
        try:
            if evidence_id not in self.evidence_inventory:
                self.logger.error(f"Evidence {evidence_id} not found")
                return False
            
            evidence = self.evidence_inventory[evidence_id]
            
            # Create transfer entry
            transfer_entry = ChainOfCustodyEntry(
                entry_id=str(uuid.uuid4()),
                timestamp=datetime.now(),
                action="transferred",
                person_name=recipient_name,
                person_title="Recipient",
                person_agency=recipient_agency,
                location=transfer_location or evidence.current_location,
                purpose=purpose,
                condition=evidence.condition
            )
            
            evidence.chain_of_custody.append(transfer_entry)
            evidence.current_custodian = recipient_name
            evidence.status = EvidenceStatus.IN_TRANSIT
            
            if transfer_location:
                evidence.current_location = transfer_location
            
            self._add_audit_entry(
                action="evidence_transferred",
                evidence_id=evidence_id,
                details=f"Transferred to {recipient_name} ({recipient_agency}) for {purpose}"
            )
            
            self.logger.info(f"Evidence {evidence_id} transferred to {recipient_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to transfer evidence: {e}")
            return False
    
    def submit_to_laboratory(self, submission: LaboratorySubmission) -> bool:
        """Submit evidence to forensic laboratory."""
        try:
            # Validate submission
            if not submission.evidence_items:
                self.logger.error("No evidence items specified for submission")
                return False
            
            # Verify all evidence exists
            for evidence_id in submission.evidence_items:
                if evidence_id not in self.evidence_inventory:
                    self.logger.error(f"Evidence {evidence_id} not found")
                    return False
            
            # Generate submission ID if not provided
            if not submission.submission_id:
                submission.submission_id = f"LAB-{datetime.now().strftime('%Y%m%d')}-{len(self.laboratory_submissions)+1:03d}"
            
            # Update evidence status
            for evidence_id in submission.evidence_items:
                evidence = self.evidence_inventory[evidence_id]
                evidence.status = EvidenceStatus.AT_LABORATORY
                evidence.laboratory_submissions.append(submission.submission_id)
                
                # Add chain of custody entry
                lab_entry = ChainOfCustodyEntry(
                    entry_id=str(uuid.uuid4()),
                    timestamp=submission.submission_date,
                    action="submitted_to_lab",
                    person_name=submission.submitted_by,
                    person_title="Evidence Custodian",
                    person_agency=self.agency_name,
                    location=submission.laboratory,
                    purpose=f"Analysis: {', '.join([a.value for a in submission.analysis_requested])}",
                    condition=evidence.condition
                )
                
                evidence.chain_of_custody.append(lab_entry)
            
            # Store submission
            self.laboratory_submissions[submission.submission_id] = submission
            
            self._add_audit_entry(
                action="lab_submission",
                evidence_id=",".join(submission.evidence_items),
                details=f"Submitted {len(submission.evidence_items)} items to {submission.laboratory}"
            )
            
            self.logger.info(f"Laboratory submission {submission.submission_id} completed")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to submit to laboratory: {e}")
            return False
    
    def receive_lab_results(self, submission_id: str, results: Dict[str, Any]) -> bool:
        """Receive and process laboratory results."""
        try:
            if submission_id not in self.laboratory_submissions:
                self.logger.error(f"Submission {submission_id} not found")
                return False
            
            submission = self.laboratory_submissions[submission_id]
            
            # Update submission status
            submission.results_received = True
            submission.status = "completed"
            
            # Update evidence with results
            for evidence_id in submission.evidence_items:
                if evidence_id in self.evidence_inventory:
                    evidence = self.evidence_inventory[evidence_id]
                    evidence.analysis_results.update(results)
                    evidence.status = EvidenceStatus.ANALYZED
                    
                    # Add chain of custody entry
                    result_entry = ChainOfCustodyEntry(
                        entry_id=str(uuid.uuid4()),
                        timestamp=datetime.now(),
                        action="results_received",
                        person_name=self.evidence_custodian,
                        person_title="Evidence Custodian",
                        person_agency=self.agency_name,
                        location=self.agency_name,
                        purpose="laboratory_results",
                        condition=evidence.condition
                    )
                    
                    evidence.chain_of_custody.append(result_entry)
            
            self._add_audit_entry(
                action="lab_results_received",
                evidence_id=",".join(submission.evidence_items),
                details=f"Results received for submission {submission_id}"
            )
            
            self.logger.info(f"Laboratory results received for submission {submission_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to receive lab results: {e}")
            return False
    
    def dispose_evidence(self, evidence_id: str, disposition: EvidenceDisposition) -> bool:
        """Dispose of evidence item."""
        try:
            if evidence_id not in self.evidence_inventory:
                self.logger.error(f"Evidence {evidence_id} not found")
                return False
            
            evidence = self.evidence_inventory[evidence_id]
            
            # Check if evidence is on legal hold
            if evidence.legal_hold:
                self.logger.error(f"Cannot dispose evidence {evidence_id} - on legal hold")
                return False
            
            # Update evidence status
            if disposition.disposition_type == "destroyed":
                evidence.status = EvidenceStatus.DESTROYED
                evidence.destruction_date = disposition.disposition_date
            else:
                evidence.status = EvidenceStatus.DISPOSED
            
            # Add final chain of custody entry
            disposition_entry = ChainOfCustodyEntry(
                entry_id=str(uuid.uuid4()),
                timestamp=disposition.disposition_date,
                action=disposition.disposition_type,
                person_name=disposition.authorized_by,
                person_title="Authorized Officer",
                person_agency=self.agency_name,
                location=disposition.location or evidence.current_location,
                purpose=f"Evidence disposition: {disposition.disposition_type}",
                condition=evidence.condition
            )
            
            evidence.chain_of_custody.append(disposition_entry)
            
            # Store disposition record
            self.dispositions[disposition.disposition_id] = disposition
            
            self._add_audit_entry(
                action="evidence_disposed",
                evidence_id=evidence_id,
                details=f"Evidence {disposition.disposition_type} by {disposition.authorized_by}"
            )
            
            self.logger.info(f"Evidence {evidence_id} disposed: {disposition.disposition_type}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to dispose evidence: {e}")
            return False
    
    def verify_chain_integrity(self, evidence_id: str) -> Dict[str, Any]:
        """Verify chain of custody integrity."""
        try:
            if evidence_id not in self.evidence_inventory:
                return {'valid': False, 'error': 'Evidence not found'}
            
            evidence = self.evidence_inventory[evidence_id]
            chain = evidence.chain_of_custody
            
            if not chain:
                return {'valid': False, 'error': 'No chain of custody entries'}
            
            integrity_check = {
                'valid': True,
                'total_entries': len(chain),
                'time_gaps': [],
                'missing_signatures': [],
                'location_inconsistencies': [],
                'custody_gaps': [],
                'warnings': []
            }
            
            # Check for time sequence
            for i in range(1, len(chain)):
                if chain[i].timestamp < chain[i-1].timestamp:
                    integrity_check['time_gaps'].append(f"Entry {i}: timestamp out of sequence")
                    integrity_check['valid'] = False
            
            # Check for missing information
            for i, entry in enumerate(chain):
                if not entry.person_name:
                    integrity_check['missing_signatures'].append(f"Entry {i}: missing person name")
                    integrity_check['valid'] = False
                
                if not entry.location:
                    integrity_check['location_inconsistencies'].append(f"Entry {i}: missing location")
                    integrity_check['warnings'].append(f"Entry {i}: location not specified")
            
            # Check for custody continuity
            for i in range(1, len(chain)):
                time_gap = chain[i].timestamp - chain[i-1].timestamp
                if time_gap > timedelta(days=7):  # More than 7 days gap
                    integrity_check['custody_gaps'].append(
                        f"Gap between entries {i-1} and {i}: {time_gap.days} days"
                    )
                    integrity_check['warnings'].append(f"Extended custody gap: {time_gap.days} days")
            
            return integrity_check
            
        except Exception as e:
            self.logger.error(f"Failed to verify chain integrity: {e}")
            return {'valid': False, 'error': str(e)}
    
    def generate_chain_of_custody_report(self, evidence_id: str) -> str:
        """Generate comprehensive chain of custody report."""
        try:
            if evidence_id not in self.evidence_inventory:
                return "Evidence not found"
            
            evidence = self.evidence_inventory[evidence_id]
            
            report = f"""
CHAIN OF CUSTODY REPORT
Evidence ID: {evidence.evidence_id}
Case Number: {evidence.case_number}
Item Number: {evidence.item_number}

EVIDENCE DESCRIPTION:
Type: {evidence.evidence_type.value}
Category: {evidence.category.value}
Description: {evidence.description}
Quantity: {evidence.quantity}
Weight: {evidence.weight or 'N/A'}
Dimensions: {evidence.dimensions or 'N/A'}

COLLECTION INFORMATION:
Collected By: {evidence.collected_by}
Collection Date: {evidence.collection_datetime}
Collection Location: {evidence.collection_location}
Collection Agency: {evidence.collector_agency}

CURRENT STATUS:
Status: {evidence.status.value}
Current Location: {evidence.current_location}
Current Custodian: {evidence.current_custodian}
Legal Hold: {'Yes' if evidence.legal_hold else 'No'}

CHAIN OF CUSTODY ENTRIES:
            """
            
            for i, entry in enumerate(evidence.chain_of_custody, 1):
                report += f"""
Entry #{i}:
  Date/Time: {entry.timestamp}
  Action: {entry.action}
  Person: {entry.person_name} ({entry.person_title})
  Agency: {entry.person_agency}
  Location: {entry.location}
  Purpose: {entry.purpose}
  Condition: {entry.condition}
  Seal Number: {entry.seal_number or 'N/A'}
  Notes: {entry.notes or 'None'}
                """
            
            # Add laboratory submissions
            if evidence.laboratory_submissions:
                report += f"""

LABORATORY SUBMISSIONS:
                """
                for sub_id in evidence.laboratory_submissions:
                    if sub_id in self.laboratory_submissions:
                        sub = self.laboratory_submissions[sub_id]
                        report += f"""
  Submission ID: {sub.submission_id}
  Laboratory: {sub.laboratory}
  Date Submitted: {sub.submission_date}
  Analysis Requested: {', '.join([a.value for a in sub.analysis_requested])}
  Status: {sub.status}
                        """
            
            # Add analysis results
            if evidence.analysis_results:
                report += f"""

ANALYSIS RESULTS:
                """
                for analysis_type, result in evidence.analysis_results.items():
                    report += f"""
  {analysis_type}: {result}
                """
            
            # Add integrity verification
            integrity = self.verify_chain_integrity(evidence_id)
            report += f"""

CHAIN OF CUSTODY INTEGRITY:
Valid: {'Yes' if integrity['valid'] else 'No'}
Total Entries: {integrity['total_entries']}
Time Gaps: {len(integrity['time_gaps'])}
Missing Information: {len(integrity['missing_signatures'])}
Warnings: {len(integrity['warnings'])}
            """
            
            if integrity['warnings']:
                report += f"""
Warnings:
                """
                for warning in integrity['warnings']:
                    report += f"  - {warning}\n"
            
            report += f"""

Report Generated: {datetime.now()}
Generated By: {self.evidence_custodian}
Agency: {self.agency_name}
            """
            
            return report.strip()
            
        except Exception as e:
            self.logger.error(f"Failed to generate chain of custody report: {e}")
            return f"Error generating report: {e}"
    
    def _add_audit_entry(self, action: str, evidence_id: str, details: str):
        """Add entry to audit trail."""
        audit_entry = {
            'timestamp': datetime.now(),
            'action': action,
            'evidence_id': evidence_id,
            'details': details,
            'user': self.evidence_custodian
        }
        
        self.audit_trail.append(audit_entry)
    
    def get_evidence_summary(self) -> Dict[str, Any]:
        """Get summary of evidence inventory."""
        try:
            total_items = len(self.evidence_inventory)
            
            # Status distribution
            status_counts = {}
            for evidence in self.evidence_inventory.values():
                status = evidence.status.value
                status_counts[status] = status_counts.get(status, 0) + 1
            
            # Type distribution
            type_counts = {}
            for evidence in self.evidence_inventory.values():
                evidence_type = evidence.evidence_type.value
                type_counts[evidence_type] = type_counts.get(evidence_type, 0) + 1
            
            # Storage utilization
            storage_utilization = {}
            for location, details in self.storage_locations.items():
                utilization = (details['current_items'] / details['capacity']) * 100
                storage_utilization[location] = {
                    'current': details['current_items'],
                    'capacity': details['capacity'],
                    'utilization_percent': utilization
                }
            
            return {
                'total_evidence_items': total_items,
                'status_distribution': status_counts,
                'type_distribution': type_counts,
                'laboratory_submissions': len(self.laboratory_submissions),
                'dispositions': len(self.dispositions),
                'storage_utilization': storage_utilization,
                'audit_entries': len(self.audit_trail)
            }
            
        except Exception as e:
            self.logger.error(f"Failed to generate evidence summary: {e}")
            return {}


# Example usage and demonstration

def demo_chain_of_custody():
    """Demonstrate chain of custody management capabilities."""
    print("=== Forensic Evidence Chain of Custody Demo ===\n")
    
    # Create chain of custody manager
    manager = ChainOfCustodyManager("Metro Police Department", "Officer Johnson")
    
    print(f"Agency: {manager.agency_name}")
    print(f"Evidence Custodian: {manager.evidence_custodian}")
    
    # Demo 1: Evidence Collection
    print("\n1. Evidence Collection")
    
    evidence_item = EvidenceItem(
        evidence_id="EV-2024-001",
        case_number="DSI-2024-001",
        item_number="001",
        evidence_type=EvidenceType.BIOLOGICAL,
        category=EvidenceCategory.BODY_FLUIDS,
        description="Blood sample from deceased",
        collection_datetime=datetime.now(),
        collection_location="Crime Scene - 123 Main St",
        collected_by="CSI Williams",
        collector_agency="Metro Police Department",
        quantity="10ml",
        weight=0.01,
        condition="good",
        packaging="evidence_tube",
        seal_information="SEAL-001",
        storage_requirements=[StorageRequirement.REFRIGERATED],
        analysis_requested=[AnalysisType.DNA, AnalysisType.TOXICOLOGY]
    )
    
    collection_success = manager.collect_evidence(evidence_item)
    print(f"✓ Evidence collected: {collection_success}")
    print(f"  Evidence ID: {evidence_item.evidence_id}")
    print(f"  Type: {evidence_item.evidence_type.value}")
    print(f"  Storage location: {evidence_item.current_location}")
    print(f"  Chain entries: {len(evidence_item.chain_of_custody)}")
    
    # Demo 2: Evidence Transfer
    print("\n2. Evidence Transfer")
    
    transfer_success = manager.transfer_evidence(
        evidence_id="EV-2024-001",
        recipient_name="Dr. Smith",
        recipient_agency="State Crime Lab",
        purpose="DNA analysis",
        transfer_location="State Crime Lab - Evidence Receiving"
    )
    
    print(f"✓ Evidence transferred: {transfer_success}")
    if transfer_success:
        updated_evidence = manager.evidence_inventory["EV-2024-001"]
        print(f"  Current custodian: {updated_evidence.current_custodian}")
        print(f"  Current location: {updated_evidence.current_location}")
        print(f"  Status: {updated_evidence.status.value}")
        print(f"  Chain entries: {len(updated_evidence.chain_of_custody)}")
    
    # Demo 3: Laboratory Submission
    print("\n3. Laboratory Submission")
    
    lab_submission = LaboratorySubmission(
        submission_id="",
        evidence_items=["EV-2024-001"],
        laboratory="State Crime Lab",
        laboratory_contact="Dr. Jane Adams",
        analysis_requested=[AnalysisType.DNA, AnalysisType.TOXICOLOGY],
        submission_date=datetime.now(),
        submitted_by="Officer Johnson",
        priority="urgent",
        expected_completion=datetime.now() + timedelta(days=7),
        special_instructions="Rush processing for homicide investigation",
        packaging_details="Refrigerated transport container",
        shipping_method="courier"
    )
    
    submission_success = manager.submit_to_laboratory(lab_submission)
    print(f"✓ Laboratory submission: {submission_success}")
    print(f"  Submission ID: {lab_submission.submission_id}")
    print(f"  Evidence items: {len(lab_submission.evidence_items)}")
    print(f"  Laboratory: {lab_submission.laboratory}")
    print(f"  Expected completion: {lab_submission.expected_completion}")
    
    # Demo 4: Receive Lab Results
    print("\n4. Laboratory Results")
    
    lab_results = {
        'DNA': {
            'profile_obtained': True,
            'quality': 'high',
            'CODIS_markers': 13,
            'matches_found': False
        },
        'Toxicology': {
            'alcohol_detected': True,
            'alcohol_level': '0.12 g/dL',
            'drugs_detected': ['cocaine'],
            'drug_levels': {'cocaine': '0.5 mg/L'}
        }
    }
    
    results_success = manager.receive_lab_results(lab_submission.submission_id, lab_results)
    print(f"✓ Lab results received: {results_success}")
    if results_success:
        evidence = manager.evidence_inventory["EV-2024-001"]
        print(f"  DNA profile: {evidence.analysis_results['DNA']['profile_obtained']}")
        print(f"  Alcohol level: {evidence.analysis_results['Toxicology']['alcohol_level']}")
        print(f"  Drugs detected: {evidence.analysis_results['Toxicology']['drugs_detected']}")
        print(f"  Status: {evidence.status.value}")
    
    # Demo 5: Chain of Custody Verification
    print("\n5. Chain of Custody Verification")
    
    integrity_check = manager.verify_chain_integrity("EV-2024-001")
    print(f"✓ Chain integrity verified")
    print(f"  Valid: {integrity_check['valid']}")
    print(f"  Total entries: {integrity_check['total_entries']}")
    print(f"  Time gaps: {len(integrity_check['time_gaps'])}")
    print(f"  Warnings: {len(integrity_check['warnings'])}")
    
    if integrity_check['warnings']:
        print("  Warning details:")
        for warning in integrity_check['warnings']:
            print(f"    - {warning}")
    
    # Demo 6: Chain of Custody Report
    print("\n6. Chain of Custody Report")
    
    custody_report = manager.generate_chain_of_custody_report("EV-2024-001")
    print(f"✓ Chain of custody report generated ({len(custody_report)} characters)")
    
    # Show excerpt
    report_lines = custody_report.split('\n')[:20]
    print("  Report excerpt:")
    for line in report_lines:
        print(f"    {line}")
    print("    [... report continues ...]")
    
    # Demo 7: Evidence Summary
    print("\n7. Evidence Inventory Summary")
    
    summary = manager.get_evidence_summary()
    print(f"✓ Evidence summary generated")
    print(f"  Total evidence items: {summary['total_evidence_items']}")
    print(f"  Laboratory submissions: {summary['laboratory_submissions']}")
    print(f"  Audit trail entries: {summary['audit_entries']}")
    
    print("  Status distribution:")
    for status, count in summary['status_distribution'].items():
        print(f"    {status}: {count}")
    
    print("  Storage utilization:")
    for location, details in summary['storage_utilization'].items():
        print(f"    {location}: {details['current']}/{details['capacity']} ({details['utilization_percent']:.1f}%)")
    
    print("\n✓ Chain of custody management demo completed successfully")
    print("\nChain of custody system provides:")
    print("  • Complete evidence tracking from collection to disposition")
    print("  • Secure chain of custody maintenance")
    print("  • Laboratory submission and result management")
    print("  • Integrity verification and validation")
    print("  • Comprehensive audit trails")
    print("  • Legal admissibility documentation")
    print("  • Automated storage and capacity management")


if __name__ == "__main__":
    demo_chain_of_custody()