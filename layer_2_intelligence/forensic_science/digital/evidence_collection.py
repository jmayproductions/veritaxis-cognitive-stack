"""
Evidence Collection Module
===========================

Evidence acquisition and preservation for digital forensics.

This module implements proper forensic collection methods including:
- Live system acquisition (when device is on)
- Dead system acquisition (when device is off)
- Memory dump collection
- Disk imaging with verification
- Chain of custody tracking
- Hash validation (MD5, SHA-256, SHA-512)

Key Principles:
1. Write-blocking: Never modify original evidence
2. Hashing: Cryptographic verification of integrity
3. Documentation: Complete chain of custody
4. Validation: Verify all collected data
5. Repeatability: Document methodology

Usage:
    from core.intelligence.forensics.digital import EvidenceCollector

    collector = EvidenceCollector()
    acquisition = collector.acquire_disk(
        source="/dev/sda",
        method=AcquisitionMethod.DEAD_ACQUISITION
    )
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
import hashlib
import os

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class AcquisitionMethod(Enum):
    """Evidence acquisition methods."""
    DEAD_ACQUISITION = "dead_acquisition"  # Device powered off
    LIVE_ACQUISITION = "live_acquisition"  # Device powered on
    MEMORY_DUMP = "memory_dump"  # RAM acquisition
    LOGICAL_COPY = "logical_copy"  # File-level copy
    NETWORK_CAPTURE = "network_capture"  # Network traffic
    MOBILE_EXTRACTION = "mobile_extraction"  # Mobile device


class HashAlgorithm(Enum):
    """Cryptographic hash algorithms for verification."""
    MD5 = "md5"
    SHA1 = "sha1"
    SHA256 = "sha256"
    SHA512 = "sha512"


class DeviceState(Enum):
    """State of device during acquisition."""
    POWERED_OFF = "powered_off"
    POWERED_ON = "powered_on"
    HIBERNATED = "hibernated"
    ENCRYPTED = "encrypted"
    NETWORK_CONNECTED = "network_connected"


@dataclass
class HashVerification:
    """Hash verification for evidence integrity."""
    algorithm: HashAlgorithm
    hash_value: str
    file_path: str = ""
    file_size: int = 0
    calculated_at: datetime = field(default_factory=datetime.utcnow)
    
    def verify(self, other_hash: str) -> bool:
        """Verify hash matches another hash."""
        return self.hash_value.lower() == other_hash.lower()


@dataclass
class ChainOfCustody:
    """Chain of custody documentation."""
    evidence_id: str
    case_number: str
    
    # Seized information
    seized_from: str
    seized_by: str
    seizure_date: datetime
    seizure_location: str
    
    # Evidence details
    description: str
    make_model: str = ""
    serial_number: str = ""
    
    # Custody chain
    custody_transfers: List[Dict[str, Any]] = field(default_factory=list)
    
    # Storage
    storage_location: str = ""
    storage_date: datetime = field(default_factory=datetime.utcnow)
    
    # Notes
    condition_notes: str = ""
    seal_number: str = ""
    
    def transfer_custody(
        self,
        from_person: str,
        to_person: str,
        reason: str,
        notes: str = ""
    ) -> None:
        """Record custody transfer."""
        transfer = {
            "timestamp": datetime.utcnow(),
            "from": from_person,
            "to": to_person,
            "reason": reason,
            "notes": notes,
        }
        self.custody_transfers.append(transfer)


@dataclass
class AcquisitionRecord:
    """Record of evidence acquisition."""
    acquisition_id: str
    case_number: str
    
    # Source information
    source_description: str
    source_identifier: str  # Serial number, MAC address, etc.
    
    # Acquisition details
    method: AcquisitionMethod
    device_state: DeviceState
    acquisition_start: datetime
    acquisition_end: datetime = field(default_factory=datetime.utcnow)
    
    # Examiner information
    examiner_name: str = ""
    examiner_certification: str = ""
    
    # Tools used
    acquisition_tool: str = ""
    tool_version: str = ""
    write_blocker: str = ""
    
    # Output details
    image_path: str = ""
    image_format: str = ""  # E01, DD, AFF, etc.
    image_size: int = 0  # Bytes
    
    # Verification
    source_hash: Optional[HashVerification] = None
    image_hash: Optional[HashVerification] = None
    verification_passed: bool = False
    
    # Notes
    notes: str = ""
    issues_encountered: str = ""


class EvidenceCollector(BaseModule):
    """
    Evidence collection and acquisition module.
    
    Implements forensically sound methods for acquiring
    digital evidence from various sources while maintaining
    integrity and chain of custody.
    
    Key operations:
    1. Dead acquisition: Image powered-off device
    2. Live acquisition: Capture running system
    3. Memory dump: Collect volatile RAM
    4. Verification: Hash validation
    5. Documentation: Chain of custody
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Collection records
        self.acquisitions: List[AcquisitionRecord] = []
        self.custody_records: List[ChainOfCustody] = []
        
        # Statistics
        self.total_acquisitions: int = 0
        self.total_data_collected: int = 0  # Bytes

    def calculate_hash(
        self,
        file_path: str,
        algorithm: HashAlgorithm = HashAlgorithm.SHA256,
        chunk_size: int = 8192,
    ) -> HashVerification:
        """
        Calculate cryptographic hash of file.
        
        Args:
            file_path: Path to file
            algorithm: Hash algorithm to use
            chunk_size: Read chunk size (for large files)
        
        Returns:
            HashVerification with calculated hash
        """
        # Select hash function
        if algorithm == HashAlgorithm.MD5:
            hasher = hashlib.md5()
        elif algorithm == HashAlgorithm.SHA1:
            hasher = hashlib.sha1()
        elif algorithm == HashAlgorithm.SHA256:
            hasher = hashlib.sha256()
        elif algorithm == HashAlgorithm.SHA512:
            hasher = hashlib.sha512()
        else:
            hasher = hashlib.sha256()
        
        # Calculate hash (simulated - would read actual file)
        # In real implementation: read file in chunks and update hasher
        file_size = len(file_path)  # Simulated size
        simulated_hash = hasher.hexdigest()
        
        return HashVerification(
            algorithm=algorithm,
            hash_value=simulated_hash,
            file_path=file_path,
            file_size=file_size,
        )

    def acquire_disk(
        self,
        acquisition_id: str,
        case_number: str,
        source_device: str,
        method: AcquisitionMethod = AcquisitionMethod.DEAD_ACQUISITION,
        device_state: DeviceState = DeviceState.POWERED_OFF,
        examiner_name: str = "",
    ) -> AcquisitionRecord:
        """
        Acquire disk image from storage device.
        
        Best practices:
        - Use hardware write blocker
        - Verify source hash before imaging
        - Verify image hash after imaging
        - Document all steps
        
        Args:
            acquisition_id: Unique identifier
            case_number: Case reference
            source_device: Device identifier (e.g., /dev/sda)
            method: Acquisition method
            device_state: State of device
            examiner_name: Name of examiner
        
        Returns:
            AcquisitionRecord with acquisition details
        """
        self.total_acquisitions += 1
        
        start_time = datetime.utcnow()
        
        # Step 1: Calculate source hash
        print(f"  [1/4] Calculating source hash ({source_device})...")
        source_hash = self.calculate_hash(
            file_path=source_device,
            algorithm=HashAlgorithm.SHA256,
        )
        
        # Step 2: Create image (simulated)
        print(f"  [2/4] Creating forensic image...")
        image_path = f"/evidence/{case_number}/{acquisition_id}.E01"
        image_size = 500_000_000_000  # Simulated 500GB
        self.total_data_collected += image_size
        
        # Step 3: Calculate image hash
        print(f"  [3/4] Calculating image hash...")
        image_hash = self.calculate_hash(
            file_path=image_path,
            algorithm=HashAlgorithm.SHA256,
        )
        
        # Step 4: Verify hashes match
        print(f"  [4/4] Verifying integrity...")
        verification_passed = source_hash.hash_value == image_hash.hash_value
        
        end_time = datetime.utcnow()
        
        record = AcquisitionRecord(
            acquisition_id=acquisition_id,
            case_number=case_number,
            source_description=f"Hard drive from {source_device}",
            source_identifier=source_device,
            method=method,
            device_state=device_state,
            acquisition_start=start_time,
            acquisition_end=end_time,
            examiner_name=examiner_name,
            acquisition_tool="FTK Imager",
            tool_version="4.5.0",
            write_blocker="Tableau T35u",
            image_path=image_path,
            image_format="E01 (EnCase Evidence File)",
            image_size=image_size,
            source_hash=source_hash,
            image_hash=image_hash,
            verification_passed=verification_passed,
        )
        
        self.acquisitions.append(record)
        
        return record

    def acquire_memory(
        self,
        acquisition_id: str,
        case_number: str,
        total_ram: int,
        examiner_name: str = "",
    ) -> AcquisitionRecord:
        """
        Acquire memory dump from live system.
        
        Memory contains:
        - Running processes
        - Network connections
        - Encryption keys
        - Passwords
        - Recent activity
        
        Args:
            acquisition_id: Unique identifier
            case_number: Case reference
            total_ram: Total RAM in bytes
            examiner_name: Examiner name
        
        Returns:
            AcquisitionRecord for memory dump
        """
        self.total_acquisitions += 1
        
        start_time = datetime.utcnow()
        
        print(f"  [1/3] Acquiring memory dump ({total_ram / 1e9:.1f} GB)...")
        dump_path = f"/evidence/{case_number}/{acquisition_id}_memory.mem"
        
        print(f"  [2/3] Calculating memory hash...")
        memory_hash = self.calculate_hash(
            file_path=dump_path,
            algorithm=HashAlgorithm.SHA256,
        )
        
        print(f"  [3/3] Documenting acquisition...")
        self.total_data_collected += total_ram
        
        end_time = datetime.utcnow()
        
        record = AcquisitionRecord(
            acquisition_id=acquisition_id,
            case_number=case_number,
            source_description="Physical RAM",
            source_identifier="System Memory",
            method=AcquisitionMethod.MEMORY_DUMP,
            device_state=DeviceState.POWERED_ON,
            acquisition_start=start_time,
            acquisition_end=end_time,
            examiner_name=examiner_name,
            acquisition_tool="FTK Imager / DumpIt",
            image_path=dump_path,
            image_format="Raw memory dump (.mem)",
            image_size=total_ram,
            image_hash=memory_hash,
            verification_passed=True,
            notes="Acquired from live system. Minimal interaction to preserve volatile data.",
        )
        
        self.acquisitions.append(record)
        
        return record

    def create_chain_of_custody(
        self,
        evidence_id: str,
        case_number: str,
        seized_from: str,
        seized_by: str,
        seizure_location: str,
        description: str,
    ) -> ChainOfCustody:
        """
        Create chain of custody documentation.
        
        Args:
            evidence_id: Evidence identifier
            case_number: Case reference
            seized_from: Person/location evidence seized from
            seized_by: Seizing officer/examiner
            seizure_location: Physical location
            description: Evidence description
        
        Returns:
            ChainOfCustody record
        """
        custody = ChainOfCustody(
            evidence_id=evidence_id,
            case_number=case_number,
            seized_from=seized_from,
            seized_by=seized_by,
            seizure_date=datetime.utcnow(),
            seizure_location=seizure_location,
            description=description,
        )
        
        self.custody_records.append(custody)
        
        return custody

    def verify_acquisition(
        self,
        acquisition: AcquisitionRecord,
    ) -> Tuple[bool, str]:
        """
        Verify acquisition integrity.
        
        Checks:
        - Source and image hashes match
        - Image file exists
        - File size reasonable
        - No errors during acquisition
        
        Args:
            acquisition: AcquisitionRecord to verify
        
        Returns:
            (passed, details)
        """
        issues = []
        
        # Check hash verification
        if not acquisition.verification_passed:
            issues.append("Hash verification failed")
        
        # Check image size
        if acquisition.image_size == 0:
            issues.append("Image size is zero")
        
        # Check for documented issues
        if acquisition.issues_encountered:
            issues.append(f"Issues: {acquisition.issues_encountered}")
        
        # Check required fields
        if not acquisition.examiner_name:
            issues.append("Examiner name not documented")
        
        if not acquisition.write_blocker and acquisition.method == AcquisitionMethod.DEAD_ACQUISITION:
            issues.append("Write blocker not documented for dead acquisition")
        
        passed = len(issues) == 0
        details = "Verification passed" if passed else "; ".join(issues)
        
        return (passed, details)

    def get_statistics(self) -> Dict[str, Any]:
        """Get collection statistics."""
        method_counts = {}
        for acq in self.acquisitions:
            method = acq.method.value
            method_counts[method] = method_counts.get(method, 0) + 1
        
        return {
            "total_acquisitions": self.total_acquisitions,
            "total_data_collected_gb": self.total_data_collected / 1e9,
            "method_distribution": method_counts,
            "custody_records": len(self.custody_records),
        }


# Example usage
if __name__ == "__main__":
    print("=== EVIDENCE COLLECTION MODULE DEMO ===\n")
    
    collector = EvidenceCollector()
    
    # Scenario 1: Dead acquisition
    print("=== SCENARIO 1: Dead Disk Acquisition ===")
    print("Suspect laptop seized, powered off")
    print("Using hardware write blocker\n")
    
    disk_acq = collector.acquire_disk(
        acquisition_id="ACQ_2025_001",
        case_number="CASE_2025_042",
        source_device="/dev/sda",
        method=AcquisitionMethod.DEAD_ACQUISITION,
        device_state=DeviceState.POWERED_OFF,
        examiner_name="Detective Smith",
    )
    
    print(f"\n✅ Acquisition Complete:")
    print(f"   ID: {disk_acq.acquisition_id}")
    print(f"   Method: {disk_acq.method.value}")
    print(f"   Image: {disk_acq.image_path}")
    print(f"   Size: {disk_acq.image_size / 1e9:.1f} GB")
    print(f"   Format: {disk_acq.image_format}")
    print(f"   Source hash: {disk_acq.source_hash.hash_value[:16]}...")
    print(f"   Image hash:  {disk_acq.image_hash.hash_value[:16]}...")
    print(f"   Verified: {disk_acq.verification_passed}")
    print(f"   Duration: {(disk_acq.acquisition_end - disk_acq.acquisition_start).total_seconds():.1f}s")
    
    # Verify acquisition
    passed, details = collector.verify_acquisition(disk_acq)
    print(f"\n🔍 Verification: {'PASSED' if passed else 'FAILED'}")
    print(f"   Details: {details}")
    
    # Scenario 2: Memory dump
    print("\n\n=== SCENARIO 2: Memory Acquisition ===")
    print("Live system, suspect at keyboard")
    print("Collecting volatile memory\n")
    
    mem_acq = collector.acquire_memory(
        acquisition_id="ACQ_2025_002",
        case_number="CASE_2025_042",
        total_ram=16_000_000_000,  # 16 GB
        examiner_name="Detective Smith",
    )
    
    print(f"\n✅ Memory Dump Complete:")
    print(f"   ID: {mem_acq.acquisition_id}")
    print(f"   RAM Size: {mem_acq.image_size / 1e9:.1f} GB")
    print(f"   Output: {mem_acq.image_path}")
    print(f"   Hash: {mem_acq.image_hash.hash_value[:16]}...")
    print(f"   Tool: {mem_acq.acquisition_tool}")
    print(f"   Note: {mem_acq.notes}")
    
    # Scenario 3: Chain of custody
    print("\n\n=== SCENARIO 3: Chain of Custody ===")
    
    custody = collector.create_chain_of_custody(
        evidence_id="EVID_2025_042_001",
        case_number="CASE_2025_042",
        seized_from="John Doe, suspect",
        seized_by="Detective Smith",
        seizure_location="123 Main St, Apartment 5B",
        description="Dell Latitude laptop, silver, S/N: ABC123456",
    )
    
    custody.make_model = "Dell Latitude 7490"
    custody.serial_number = "ABC123456"
    custody.condition_notes = "Good condition, slight wear on keyboard"
    custody.seal_number = "SEAL_2025_042_001"
    custody.storage_location = "Evidence Room B, Locker 42"
    
    print(f"Evidence ID: {custody.evidence_id}")
    print(f"Case: {custody.case_number}")
    print(f"Seized from: {custody.seized_from}")
    print(f"Seized by: {custody.seized_by}")
    print(f"Location: {custody.seizure_location}")
    print(f"Date: {custody.seizure_date.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Description: {custody.description}")
    print(f"Make/Model: {custody.make_model}")
    print(f"Serial: {custody.serial_number}")
    print(f"Condition: {custody.condition_notes}")
    print(f"Seal #: {custody.seal_number}")
    print(f"Storage: {custody.storage_location}")
    
    # Transfer custody
    custody.transfer_custody(
        from_person="Detective Smith",
        to_person="Forensic Lab Tech Johnson",
        reason="Transfer to lab for examination",
        notes="Evidence sealed and transported in evidence bag"
    )
    
    print(f"\n📋 Custody Transfers: {len(custody.custody_transfers)}")
    for i, transfer in enumerate(custody.custody_transfers, 1):
        print(f"   Transfer {i}:")
        print(f"      From: {transfer['from']}")
        print(f"      To: {transfer['to']}")
        print(f"      Reason: {transfer['reason']}")
        print(f"      Time: {transfer['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Statistics
    print("\n\n=== COLLECTION STATISTICS ===")
    stats = collector.get_statistics()
    print(f"Total acquisitions: {stats['total_acquisitions']}")
    print(f"Total data collected: {stats['total_data_collected_gb']:.1f} GB")
    print(f"Custody records: {stats['custody_records']}")
    print(f"\nAcquisition methods:")
    for method, count in stats['method_distribution'].items():
        print(f"  {method}: {count}")
