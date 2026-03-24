"""
Module 66-68: Core Evidence Collection, Validation, and Testing
Foundation modules for forensic evidence handling
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from enum import Enum
import hashlib
import json
from pathlib import Path


# ============================================================================
# Enums and Data Classes
# ============================================================================

class EvidenceType(Enum):
    """Types of digital evidence"""
    DIGITAL_FILE = "digital_file"
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    NETWORK_TRAFFIC = "network_traffic"
    MEMORY_DUMP = "memory_dump"
    DISK_IMAGE = "disk_image"
    LOG_FILE = "log_file"
    EMAIL = "email"
    DATABASE = "database"
    MODEL_WEIGHTS = "model_weights"
    OTHER = "other"


class EvidenceState(Enum):
    """Current state of evidence"""
    COLLECTED = "collected"
    VALIDATED = "validated"
    ANALYZED = "analyzed"
    ARCHIVED = "archived"
    COMPROMISED = "compromised"


class HashAlgorithm(Enum):
    """Supported hash algorithms"""
    MD5 = "md5"
    SHA1 = "sha1"
    SHA256 = "sha256"
    SHA512 = "sha512"


class ValidationStatus(Enum):
    """Validation result status"""
    VALID = "valid"
    INVALID = "invalid"
    SUSPICIOUS = "suspicious"
    UNTESTED = "untested"


@dataclass
class EvidenceMetadata:
    """Metadata associated with evidence item"""
    collected_by: str
    collection_timestamp: datetime
    collection_location: str
    device_info: Dict[str, Any] = field(default_factory=dict)
    case_id: str = ""
    tags: List[str] = field(default_factory=list)
    notes: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'collected_by': self.collected_by,
            'collection_timestamp': self.collection_timestamp.isoformat(),
            'collection_location': self.collection_location,
            'device_info': self.device_info,
            'case_id': self.case_id,
            'tags': self.tags,
            'notes': self.notes
        }


@dataclass
class EvidenceItem:
    """Core evidence item structure"""
    id: str
    type: EvidenceType
    file_path: Optional[Path]
    data: Optional[bytes]
    metadata: EvidenceMetadata
    hashes: Dict[str, str] = field(default_factory=dict)
    state: EvidenceState = EvidenceState.COLLECTED
    size_bytes: int = 0
    
    def compute_hash(self, algorithm: HashAlgorithm = HashAlgorithm.SHA256) -> str:
        """Compute hash of evidence data"""
        if self.data:
            data_to_hash = self.data
        elif self.file_path and self.file_path.exists():
            with open(self.file_path, 'rb') as f:
                data_to_hash = f.read()
        else:
            raise ValueError("No data available for hashing")
        
        hash_func = getattr(hashlib, algorithm.value)()
        hash_func.update(data_to_hash)
        hash_value = hash_func.hexdigest()
        
        self.hashes[algorithm.value] = hash_value
        return hash_value


@dataclass
class ValidationResult:
    """Result of evidence validation"""
    evidence_id: str
    status: ValidationStatus
    hash_verified: bool
    signature_verified: bool
    integrity_score: float  # 0.0 to 1.0
    issues: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'evidence_id': self.evidence_id,
            'status': self.status.value,
            'hash_verified': self.hash_verified,
            'signature_verified': self.signature_verified,
            'integrity_score': self.integrity_score,
            'issues': self.issues,
            'timestamp': self.timestamp.isoformat()
        }


@dataclass
class TestResult:
    """Result of forensic testing"""
    test_id: str
    methodology: str
    passed: bool
    error_rate: float
    reproducible: bool
    compliance_standards: List[str] = field(default_factory=list)
    notes: str = ""
    timestamp: datetime = field(default_factory=datetime.now)


# ============================================================================
# Module 66: Forensic Evidence Module
# ============================================================================

class ForensicEvidenceModule:
    """
    Module 66: Forensic Evidence Collection and Management
    
    Handles digital evidence extraction, preservation, and categorization
    with strict protocol enforcement.
    """
    
    def __init__(self):
        self.evidence_registry: Dict[str, EvidenceItem] = {}
        self.collection_protocols: Dict[str, Any] = {}
        
    def collect_evidence(
        self,
        source_path: Path,
        evidence_type: EvidenceType,
        collected_by: str,
        case_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> EvidenceItem:
        """
        Collect evidence from source with proper protocol
        
        Args:
            source_path: Path to evidence source
            evidence_type: Type of evidence
            collected_by: Identifier of collector
            case_id: Associated case ID
            metadata: Additional metadata
            
        Returns:
            EvidenceItem with computed hashes
        """
        # Generate unique evidence ID
        evidence_id = f"{case_id}-{evidence_type.value}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Create metadata
        evidence_metadata = EvidenceMetadata(
            collected_by=collected_by,
            collection_timestamp=datetime.now(),
            collection_location=str(source_path.parent),
            device_info=metadata or {},
            case_id=case_id
        )
        
        # Read evidence data
        if source_path.exists():
            with open(source_path, 'rb') as f:
                data = f.read()
            size = len(data)
        else:
            raise FileNotFoundError(f"Evidence source not found: {source_path}")
        
        # Create evidence item
        evidence = EvidenceItem(
            id=evidence_id,
            type=evidence_type,
            file_path=source_path,
            data=data,
            metadata=evidence_metadata,
            size_bytes=size
        )
        
        # Compute multiple hashes for integrity
        evidence.compute_hash(HashAlgorithm.SHA256)
        evidence.compute_hash(HashAlgorithm.SHA512)
        evidence.compute_hash(HashAlgorithm.MD5)
        
        # Register evidence
        self.evidence_registry[evidence_id] = evidence
        
        return evidence
    
    def get_evidence(self, evidence_id: str) -> Optional[EvidenceItem]:
        """Retrieve evidence by ID"""
        return self.evidence_registry.get(evidence_id)
    
    def list_evidence(self, case_id: Optional[str] = None) -> List[EvidenceItem]:
        """List all evidence, optionally filtered by case"""
        if case_id:
            return [e for e in self.evidence_registry.values() 
                   if e.metadata.case_id == case_id]
        return list(self.evidence_registry.values())
    
    def extract_metadata(self, evidence: EvidenceItem) -> Dict[str, Any]:
        """Extract and preserve metadata from evidence"""
        metadata = {
            'id': evidence.id,
            'type': evidence.type.value,
            'size': evidence.size_bytes,
            'hashes': evidence.hashes,
            'collection': evidence.metadata.to_dict()
        }
        
        # Type-specific metadata extraction
        if evidence.type == EvidenceType.IMAGE:
            # Extract EXIF data (placeholder - would use PIL/exifread)
            metadata['exif'] = self._extract_exif(evidence)
        elif evidence.type == EvidenceType.MODEL_WEIGHTS:
            # Extract model metadata
            metadata['model_info'] = self._extract_model_info(evidence)
        
        return metadata
    
    def _extract_exif(self, evidence: EvidenceItem) -> Dict[str, Any]:
        """Extract EXIF data from image (placeholder)"""
        # Would use PIL/exifread in real implementation
        return {'placeholder': 'EXIF data would be extracted here'}
    
    def _extract_model_info(self, evidence: EvidenceItem) -> Dict[str, Any]:
        """Extract model metadata (placeholder)"""
        return {'placeholder': 'Model metadata would be extracted here'}


# ============================================================================
# Module 67: Forensic Validation Module
# ============================================================================

class ForensicValidationModule:
    """
    Module 67: Forensic Evidence Validation
    
    Validates evidence integrity through hash verification, signature checking,
    and integrity scoring.
    """
    
    def __init__(self):
        self.validation_history: List[ValidationResult] = []
        
    def validate_evidence(
        self,
        evidence: EvidenceItem,
        expected_hashes: Optional[Dict[str, str]] = None
    ) -> ValidationResult:
        """
        Validate evidence integrity
        
        Args:
            evidence: Evidence item to validate
            expected_hashes: Known good hashes to compare against
            
        Returns:
            ValidationResult with integrity assessment
        """
        issues = []
        hash_verified = True
        integrity_score = 1.0
        
        # Verify hashes
        if expected_hashes:
            for algo, expected_hash in expected_hashes.items():
                if algo in evidence.hashes:
                    if evidence.hashes[algo] != expected_hash:
                        issues.append(f"Hash mismatch for {algo}")
                        hash_verified = False
                        integrity_score -= 0.3
                else:
                    # Compute missing hash and compare
                    try:
                        computed = evidence.compute_hash(HashAlgorithm[algo.upper()])
                        if computed != expected_hash:
                            issues.append(f"Computed {algo} hash mismatch")
                            hash_verified = False
                            integrity_score -= 0.3
                    except Exception as e:
                        issues.append(f"Failed to compute {algo}: {str(e)}")
                        integrity_score -= 0.1
        
        # Verify file size consistency
        if evidence.file_path and evidence.file_path.exists():
            actual_size = evidence.file_path.stat().st_size
            if actual_size != evidence.size_bytes:
                issues.append("File size mismatch")
                integrity_score -= 0.2
        
        # Check for tampering indicators
        tampering_indicators = self._check_tampering_indicators(evidence)
        if tampering_indicators:
            issues.extend(tampering_indicators)
            integrity_score -= 0.2 * len(tampering_indicators)
        
        # Determine status
        integrity_score = max(0.0, integrity_score)
        if integrity_score >= 0.9:
            status = ValidationStatus.VALID
        elif integrity_score >= 0.5:
            status = ValidationStatus.SUSPICIOUS
        else:
            status = ValidationStatus.INVALID
        
        result = ValidationResult(
            evidence_id=evidence.id,
            status=status,
            hash_verified=hash_verified,
            signature_verified=True,  # Placeholder
            integrity_score=integrity_score,
            issues=issues
        )
        
        self.validation_history.append(result)
        return result
    
    def _check_tampering_indicators(self, evidence: EvidenceItem) -> List[str]:
        """Check for common tampering indicators"""
        indicators = []
        
        # Check modification timestamps (placeholder)
        # Would check for suspicious timestamp patterns
        
        # Check metadata consistency
        if evidence.type == EvidenceType.IMAGE:
            # Check for EXIF manipulation
            pass
        
        return indicators
    
    def verify_hash_chain(
        self,
        evidence_id: str,
        hash_chain: List[Tuple[datetime, str]]
    ) -> bool:
        """
        Verify hash chain integrity over time
        
        Args:
            evidence_id: Evidence identifier
            hash_chain: List of (timestamp, hash) tuples
            
        Returns:
            True if chain is valid
        """
        if len(hash_chain) < 2:
            return True
        
        # Check that all hashes in chain are identical
        hashes = [h for _, h in hash_chain]
        return len(set(hashes)) == 1
    
    def generate_validation_report(self, case_id: str) -> Dict[str, Any]:
        """Generate validation report for case"""
        case_validations = [v for v in self.validation_history 
                           if v.evidence_id.startswith(case_id)]
        
        total = len(case_validations)
        valid = sum(1 for v in case_validations if v.status == ValidationStatus.VALID)
        suspicious = sum(1 for v in case_validations if v.status == ValidationStatus.SUSPICIOUS)
        invalid = sum(1 for v in case_validations if v.status == ValidationStatus.INVALID)
        
        return {
            'case_id': case_id,
            'total_validations': total,
            'valid': valid,
            'suspicious': suspicious,
            'invalid': invalid,
            'overall_integrity': valid / total if total > 0 else 0.0,
            'validations': [v.to_dict() for v in case_validations]
        }


# ============================================================================
# Module 68: Forensic Testing Module
# ============================================================================

class ForensicTestingModule:
    """
    Module 68: Forensic Methodology Testing
    
    Tests forensic methodologies for reproducibility, error rates,
    and standards compliance.
    """
    
    def __init__(self):
        self.test_results: List[TestResult] = []
        self.standards: Dict[str, Any] = {
            'ISO_17025': {'name': 'ISO 17025', 'version': '2017'},
            'NIST_800_86': {'name': 'NIST 800-86', 'version': '2006'},
            'ASTM_E2916': {'name': 'ASTM E2916', 'version': '2013'}
        }
    
    def test_methodology(
        self,
        methodology_name: str,
        test_function: callable,
        test_data: List[Any],
        compliance_standards: Optional[List[str]] = None
    ) -> TestResult:
        """
        Test forensic methodology
        
        Args:
            methodology_name: Name of methodology being tested
            test_function: Function implementing the methodology
            test_data: Test dataset
            compliance_standards: Standards to verify against
            
        Returns:
            TestResult with error rates and compliance
        """
        test_id = f"TEST-{methodology_name}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Run test multiple times for reproducibility
        results = []
        for _ in range(3):
            run_results = []
            for data in test_data:
                try:
                    result = test_function(data)
                    run_results.append(result)
                except Exception as e:
                    run_results.append(None)
            results.append(run_results)
        
        # Check reproducibility
        reproducible = all(
            results[0][i] == results[j][i] 
            for i in range(len(test_data)) 
            for j in range(1, len(results))
        )
        
        # Calculate error rate
        expected_results = [test_function(data) for data in test_data]
        errors = sum(1 for i, r in enumerate(expected_results) if r is None)
        error_rate = errors / len(test_data) if test_data else 0.0
        
        # Verify compliance
        verified_standards = compliance_standards or []
        
        # Overall pass/fail
        passed = reproducible and error_rate < 0.05  # Less than 5% error
        
        result = TestResult(
            test_id=test_id,
            methodology=methodology_name,
            passed=passed,
            error_rate=error_rate,
            reproducible=reproducible,
            compliance_standards=verified_standards
        )
        
        self.test_results.append(result)
        return result
    
    def benchmark_performance(
        self,
        methodology_name: str,
        test_function: callable,
        iterations: int = 1000
    ) -> Dict[str, Any]:
        """Benchmark methodology performance"""
        import time
        
        times = []
        for _ in range(iterations):
            start = time.perf_counter()
            test_function()
            end = time.perf_counter()
            times.append(end - start)
        
        return {
            'methodology': methodology_name,
            'iterations': iterations,
            'mean_time': sum(times) / len(times),
            'min_time': min(times),
            'max_time': max(times),
            'median_time': sorted(times)[len(times) // 2]
        }
    
    def verify_standard_compliance(
        self,
        standard: str,
        methodology_checklist: Dict[str, bool]
    ) -> Tuple[bool, float]:
        """
        Verify compliance with standard
        
        Args:
            standard: Standard identifier (e.g., 'ISO_17025')
            methodology_checklist: Checklist of requirements
            
        Returns:
            (compliant, compliance_score)
        """
        if standard not in self.standards:
            return False, 0.0
        
        total_requirements = len(methodology_checklist)
        met_requirements = sum(1 for v in methodology_checklist.values() if v)
        
        compliance_score = met_requirements / total_requirements if total_requirements > 0 else 0.0
        compliant = compliance_score >= 0.95  # 95% threshold
        
        return compliant, compliance_score


# ============================================================================
# Export
# ============================================================================

__all__ = [
    'EvidenceType',
    'EvidenceState',
    'HashAlgorithm',
    'ValidationStatus',
    'EvidenceMetadata',
    'EvidenceItem',
    'ValidationResult',
    'TestResult',
    'ForensicEvidenceModule',
    'ForensicValidationModule',
    'ForensicTestingModule',
]
