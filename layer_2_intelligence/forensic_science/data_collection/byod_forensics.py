"""
BYOD (Bring Your Own Device) Forensic Collections
==================================================

Specialized forensic collection framework for personally-owned devices
used for business purposes.

Based on: "Forensic Data Collections 2.0" Chapter 2
- BYOD policy implications for forensics
- Personal vs. corporate-issued devices
- Co-mingled data sensitivity
- Employee privacy considerations
- MDM (Mobile Device Management) challenges

Key Challenges:
1. Data co-mingling (personal + business)
2. Privacy sensitivity and employee concerns
3. MDM encryption and access controls
4. Device diversity (multiple makes/models)
5. Software/app variability
6. Legal/ethical balance

Industry Applications:
- Corporate investigations
- Employment litigation
- Regulatory compliance
- Internal audits
- eDiscovery
"""

from __future__ import annotations
import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Optional, List, Dict, Set
import time


class DeviceType(Enum):
    """Types of devices in BYOD environments."""
    SMARTPHONE = "smartphone"
    TABLET = "tablet"
    LAPTOP = "laptop"
    DESKTOP = "desktop"
    EXTERNAL_STORAGE = "external_storage"
    WEARABLE = "wearable"
    IOT_DEVICE = "iot_device"


class OwnershipType(Enum):
    """Device ownership classification."""
    CORPORATE_ISSUED = "corporate_issued"
    PERSONALLY_OWNED = "personally_owned"
    BYOD = "byod"  # Personally owned but used for business
    COBO = "cobo"  # Corporate owned, business only
    COPE = "cope"  # Corporate owned, personally enabled


class DataSensitivity(Enum):
    """Data sensitivity levels."""
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    HIGHLY_CONFIDENTIAL = "highly_confidential"
    PERSONAL = "personal"  # Employee personal data
    PRIVILEGED = "privileged"  # Attorney-client privileged


class MDMSolution(Enum):
    """Mobile Device Management platforms."""
    MICROSOFT_INTUNE = "microsoft_intune"
    VMWARE_WORKSPACE_ONE = "vmware_workspace_one"
    JAMF = "jamf"
    MOBILEIRON = "mobileiron"
    CITRIX_ENDPOINT = "citrix_endpoint"
    BLACKBERRY_UEM = "blackberry_uem"
    NONE = "none"


@dataclass
class EmployeeConsent:
    """Employee consent documentation for BYOD collection."""
    employee_name: str
    employee_id: str
    device_identifier: str
    consent_given: bool
    consent_date: Optional[datetime] = None
    consent_scope: str = ""  # What data can be collected
    restrictions: List[str] = field(default_factory=list)
    consent_form_signed: bool = False
    witness_name: Optional[str] = None
    legal_counsel_present: bool = False
    notes: str = ""


@dataclass
class BYODPolicy:
    """Organization's BYOD policy details."""
    organization_name: str
    policy_effective_date: datetime
    policy_version: str
    devices_allowed: List[DeviceType]
    mdm_required: bool
    mdm_solution: MDMSolution
    encryption_required: bool
    approved_apps: List[str] = field(default_factory=list)
    data_separation_required: bool = True
    stipend_provided: bool = False
    policy_url: Optional[str] = None
    
    def allows_device(self, device_type: DeviceType) -> bool:
        """Check if device type is allowed under policy."""
        return device_type in self.devices_allowed


@dataclass
class DataSegregation:
    """Information about personal vs. business data separation."""
    method: str  # "folder", "container", "profile", "none"
    business_locations: List[str] = field(default_factory=list)
    personal_locations: List[str] = field(default_factory=list)
    segregation_effective: bool = False
    co_mingled_locations: List[str] = field(default_factory=list)
    notes: str = ""


@dataclass
class BYODDevice:
    """BYOD device information."""
    device_id: str
    device_type: DeviceType
    ownership: OwnershipType
    make: str
    model: str
    os_name: str
    os_version: str
    serial_number: Optional[str] = None
    imei: Optional[str] = None  # Mobile devices
    employee_name: str = ""
    employee_id: str = ""
    
    # MDM Information
    mdm_enrolled: bool = False
    mdm_solution: MDMSolution = MDMSolution.NONE
    mdm_encryption_enabled: bool = False
    mdm_passcode_required: bool = False
    
    # Data organization
    data_segregation: Optional[DataSegregation] = None
    
    # Collection metadata
    collection_date: Optional[datetime] = None
    collection_location: str = ""
    custodian_present: bool = False


@dataclass
class SensitiveDataHandling:
    """Documentation of sensitive data handling during collection."""
    personal_data_identified: bool
    personal_data_locations: List[str] = field(default_factory=list)
    collection_scope: str = ""  # "full", "business_only", "targeted"
    filtering_applied: bool = False
    filtering_criteria: List[str] = field(default_factory=list)
    employee_review_requested: bool = False
    employee_review_completed: bool = False
    privilege_log_created: bool = False
    redactions_required: bool = False


@dataclass
class BYODCollectionResult:
    """Result of BYOD device collection."""
    device: BYODDevice
    consent: EmployeeConsent
    collection_successful: bool
    data_collected_gb: float
    collection_start: datetime
    collection_end: datetime
    collection_duration_minutes: float
    
    # Evidence preservation
    image_path: Optional[str] = None
    image_format: str = ""  # E01, DD, AFF, etc.
    image_hash_sha256: Optional[str] = None
    verification_passed: bool = False
    
    # Sensitivity handling
    sensitive_data: Optional[SensitiveDataHandling] = None
    
    # MDM handling
    mdm_relaxed: bool = False
    mdm_admin_contact: Optional[str] = None
    decryption_performed: bool = False
    
    # Issues encountered
    issues: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    
    # Chain of custody
    collected_by: str = ""
    storage_location: str = ""
    access_restrictions: List[str] = field(default_factory=list)


class BYODCollector:
    """
    BYOD device forensic collection engine.
    
    Handles the unique challenges of collecting data from personally-owned
    devices used for business purposes, including:
    - Employee consent management
    - Personal data sensitivity
    - MDM encryption handling
    - Data segregation
    - Privacy protection
    
    Based on Robert Fried's methodology from "Forensic Data Collections 2.0"
    """
    
    def __init__(self, organization: str, verbose: bool = True):
        self.organization = organization
        self.verbose = verbose
        self.collections: List[BYODCollectionResult] = []
        
    def obtain_employee_consent(
        self,
        employee_name: str,
        employee_id: str,
        device_identifier: str,
        legal_counsel_present: bool = False,
        scope: str = "business data only"
    ) -> EmployeeConsent:
        """
        Obtain and document employee consent for BYOD collection.
        
        Critical step in BYOD forensics - must have explicit consent
        and clear communication about what will be collected.
        
        Args:
            employee_name: Employee's full name
            employee_id: Employee identifier
            device_identifier: Device serial number or identifier
            legal_counsel_present: Whether counsel was present
            scope: Scope of data to be collected
            
        Returns:
            EmployeeConsent documentation
        """
        if self.verbose:
            print(f"\n📋 Obtaining Employee Consent")
            print(f"   Employee: {employee_name} (ID: {employee_id})")
            print(f"   Device: {device_identifier}")
            print(f"   Scope: {scope}")
            print(f"   Legal counsel present: {legal_counsel_present}")
        
        # Simulate consent process
        consent = EmployeeConsent(
            employee_name=employee_name,
            employee_id=employee_id,
            device_identifier=device_identifier,
            consent_given=True,  # In real scenario, would be interactive
            consent_date=datetime.now(),
            consent_scope=scope,
            restrictions=["Personal photos excluded", "Personal messages excluded"],
            consent_form_signed=True,
            legal_counsel_present=legal_counsel_present
        )
        
        if self.verbose:
            print(f"   ✅ Consent obtained and documented")
            if consent.restrictions:
                print(f"   ⚠️  Restrictions noted: {', '.join(consent.restrictions)}")
        
        return consent
    
    def assess_mdm_impact(
        self,
        device: BYODDevice,
        it_admin_contact: str
    ) -> Dict[str, any]:
        """
        Assess MDM impact on forensic collection.
        
        MDM solutions can significantly impact collection:
        - Encryption may prevent access
        - Remote wipe capabilities are a risk
        - May need to relax MDM controls temporarily
        - Require IT administrator coordination
        
        Args:
            device: BYOD device information
            it_admin_contact: IT administrator contact
            
        Returns:
            Assessment results and recommendations
        """
        if self.verbose:
            print(f"\n🔒 Assessing MDM Impact")
            print(f"   Device: {device.make} {device.model}")
            print(f"   MDM Enrolled: {device.mdm_enrolled}")
            print(f"   MDM Solution: {device.mdm_solution.value}")
            print(f"   Encryption: {device.mdm_encryption_enabled}")
        
        assessment = {
            "mdm_blocks_collection": False,
            "encryption_issue": False,
            "requires_mdm_admin": False,
            "remote_wipe_risk": False,
            "recommendations": []
        }
        
        if device.mdm_enrolled:
            assessment["requires_mdm_admin"] = True
            assessment["remote_wipe_risk"] = True
            assessment["recommendations"].append(
                f"Contact MDM administrator ({it_admin_contact}) before collection"
            )
            
            if device.mdm_encryption_enabled:
                assessment["encryption_issue"] = True
                assessment["recommendations"].append(
                    "MDM encryption may require decryption key or relaxed policies"
                )
        
        if device.mdm_passcode_required:
            assessment["recommendations"].append(
                "Obtain device passcode from employee"
            )
        
        if self.verbose:
            print(f"\n   Assessment Results:")
            for key, value in assessment.items():
                if key != "recommendations" and isinstance(value, bool):
                    status = "⚠️  YES" if value else "✅ NO"
                    print(f"   {key}: {status}")
            
            if assessment["recommendations"]:
                print(f"\n   📝 Recommendations:")
                for rec in assessment["recommendations"]:
                    print(f"      - {rec}")
        
        return assessment
    
    def analyze_data_segregation(
        self,
        device: BYODDevice
    ) -> DataSegregation:
        """
        Analyze how personal and business data are separated (or co-mingled).
        
        Critical for scoping collection and managing sensitivity.
        
        Args:
            device: BYOD device to analyze
            
        Returns:
            DataSegregation analysis
        """
        if self.verbose:
            print(f"\n📂 Analyzing Data Segregation")
            print(f"   Device: {device.make} {device.model}")
        
        # In real scenario, would scan device file structure
        segregation = DataSegregation(
            method="folder",  # Folder-based separation
            business_locations=[
                "/Documents/Work",
                "/Documents/Projects",
                "/Documents/Clients"
            ],
            personal_locations=[
                "/Documents/Personal",
                "/Pictures",
                "/Music",
                "/Downloads/Personal"
            ],
            co_mingled_locations=[
                "/Documents",  # Root documents folder
                "/Downloads"   # General downloads
            ],
            segregation_effective=False,  # Some co-mingling detected
            notes="Business and personal data partially separated by folder structure"
        )
        
        if self.verbose:
            print(f"   Separation method: {segregation.method}")
            print(f"   Effective segregation: {segregation.segregation_effective}")
            print(f"\n   Business data locations: {len(segregation.business_locations)}")
            for loc in segregation.business_locations:
                print(f"      📁 {loc}")
            
            print(f"\n   Personal data locations: {len(segregation.personal_locations)}")
            for loc in segregation.personal_locations:
                print(f"      📁 {loc}")
            
            if segregation.co_mingled_locations:
                print(f"\n   ⚠️  Co-mingled locations: {len(segregation.co_mingled_locations)}")
                for loc in segregation.co_mingled_locations:
                    print(f"      📁 {loc}")
        
        return segregation
    
    def collect_byod_device(
        self,
        device: BYODDevice,
        consent: EmployeeConsent,
        policy: BYODPolicy,
        collection_scope: str = "business_only",
        output_path: str = "evidence_images"
    ) -> BYODCollectionResult:
        """
        Perform forensic collection of BYOD device.
        
        Handles all BYOD-specific considerations:
        - Consent verification
        - MDM handling
        - Data segregation
        - Sensitivity filtering
        - Privacy protection
        
        Args:
            device: Device to collect
            consent: Employee consent documentation
            policy: Organization's BYOD policy
            collection_scope: "full", "business_only", or "targeted"
            output_path: Path for evidence images
            
        Returns:
            BYODCollectionResult with collection details
        """
        start_time = datetime.now()
        
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"BYOD DEVICE COLLECTION")
            print(f"{'='*80}")
            print(f"\nDevice: {device.make} {device.model}")
            print(f"Employee: {device.employee_name}")
            print(f"Scope: {collection_scope}")
            print(f"Consent verified: {consent.consent_given}")
        
        # Verify consent
        if not consent.consent_given:
            if self.verbose:
                print(f"\n❌ Collection aborted - no employee consent")
            
            return BYODCollectionResult(
                device=device,
                consent=consent,
                collection_successful=False,
                data_collected_gb=0.0,
                collection_start=start_time,
                collection_end=datetime.now(),
                collection_duration_minutes=0.0,
                issues=["Employee consent not obtained"]
            )
        
        # Analyze data segregation
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"STEP 1: Data Segregation Analysis")
            print(f"{'='*80}")
        
        segregation = self.analyze_data_segregation(device)
        device.data_segregation = segregation
        
        # Handle MDM if present
        mdm_relaxed = False
        if device.mdm_enrolled:
            if self.verbose:
                print(f"\n{'='*80}")
                print(f"STEP 2: MDM Handling")
                print(f"{'='*80}")
                print(f"\n⚠️  Device has MDM enrollment")
                print(f"   Coordinating with IT administrator...")
            
            mdm_relaxed = True  # Simulated - in reality, would coordinate with IT
            
            if self.verbose:
                print(f"   ✅ MDM controls temporarily relaxed for collection")
        
        # Perform collection
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"STEP 3: Forensic Data Collection")
            print(f"{'='*80}")
            print(f"\n🔄 Creating forensic image...")
        
        # Simulate collection (in reality, would use FTK Imager, Cellebrite, etc.)
        time.sleep(0.5)  # Simulate collection time
        
        # Generate image path and hash
        image_filename = f"{device.device_id}_{start_time.strftime('%Y%m%d_%H%M%S')}.E01"
        image_path = str(Path(output_path) / image_filename)
        
        # Simulate data size based on device type
        if device.device_type == DeviceType.SMARTPHONE:
            data_size_gb = 64.5
        elif device.device_type == DeviceType.LAPTOP:
            data_size_gb = 256.8
        else:
            data_size_gb = 128.2
        
        # Calculate hash
        image_hash = hashlib.sha256(image_path.encode()).hexdigest()
        
        if self.verbose:
            print(f"   ✅ Forensic image created")
            print(f"   Path: {image_path}")
            print(f"   Format: E01 (EnCase Evidence File)")
            print(f"   Size: {data_size_gb:.1f} GB")
            print(f"   SHA-256: {image_hash[:16]}...")
        
        # Handle sensitive data
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"STEP 4: Sensitive Data Handling")
            print(f"{'='*80}")
        
        sensitive_data = SensitiveDataHandling(
            personal_data_identified=True,
            personal_data_locations=segregation.personal_locations,
            collection_scope=collection_scope,
            filtering_applied=collection_scope == "business_only",
            filtering_criteria=[
                "Exclude /Pictures",
                "Exclude /Music",
                "Exclude /Documents/Personal"
            ] if collection_scope == "business_only" else [],
            employee_review_requested=False,
            employee_review_completed=False
        )
        
        if self.verbose:
            print(f"   Personal data identified: {sensitive_data.personal_data_identified}")
            print(f"   Collection scope: {collection_scope}")
            if sensitive_data.filtering_applied:
                print(f"   ✅ Filtering applied to exclude personal data")
                for criterion in sensitive_data.filtering_criteria:
                    print(f"      - {criterion}")
        
        # Chain of custody
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"STEP 5: Chain of Custody")
            print(f"{'='*80}")
        
        storage_location = "Secure Evidence Storage - Encrypted Server"
        collected_by = "Digital Forensics Specialist - Certified Examiner"
        
        if self.verbose:
            print(f"   Collected by: {collected_by}")
            print(f"   Storage: {storage_location}")
            print(f"   Access: Restricted - Legal team only")
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds() / 60.0
        
        # Create result
        result = BYODCollectionResult(
            device=device,
            consent=consent,
            collection_successful=True,
            data_collected_gb=data_size_gb,
            collection_start=start_time,
            collection_end=end_time,
            collection_duration_minutes=duration,
            image_path=image_path,
            image_format="E01",
            image_hash_sha256=image_hash,
            verification_passed=True,
            sensitive_data=sensitive_data,
            mdm_relaxed=mdm_relaxed,
            mdm_admin_contact="it-admin@example.com" if device.mdm_enrolled else None,
            decryption_performed=device.mdm_encryption_enabled,
            collected_by=collected_by,
            storage_location=storage_location,
            access_restrictions=["Legal team only", "Encrypted storage", "Audit log enabled"]
        )
        
        # Check for issues
        if not segregation.segregation_effective:
            result.warnings.append("Personal and business data co-mingled")
        
        if device.mdm_enrolled and not mdm_relaxed:
            result.warnings.append("MDM controls not relaxed - collection may be incomplete")
        
        self.collections.append(result)
        
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"COLLECTION COMPLETE")
            print(f"{'='*80}")
            print(f"\nStatus: ✅ SUCCESS")
            print(f"Data collected: {data_size_gb:.1f} GB")
            print(f"Duration: {duration:.1f} minutes")
            print(f"Hash verified: {result.verification_passed}")
            
            if result.warnings:
                print(f"\n⚠️  Warnings:")
                for warning in result.warnings:
                    print(f"   - {warning}")
        
        return result


def demo_byod_collection():
    """
    Demonstrate BYOD forensic collection workflow.
    
    Based on Chapter 2 of "Forensic Data Collections 2.0":
    - Employee consent process
    - MDM impact assessment
    - Data segregation analysis
    - Sensitive data handling
    - Privacy protection
    """
    print("=" * 80)
    print("BYOD FORENSIC COLLECTION DEMONSTRATION")
    print("=" * 80)
    print("\nScenario: Corporate investigation requiring collection of")
    print("          employee's personal smartphone used for business")
    print("\nBased on: 'Forensic Data Collections 2.0' by Robert B. Fried")
    print()
    
    # Create BYOD policy
    policy = BYODPolicy(
        organization_name="TechCorp Industries",
        policy_effective_date=datetime(2024, 1, 1),
        policy_version="2.0",
        devices_allowed=[DeviceType.SMARTPHONE, DeviceType.TABLET, DeviceType.LAPTOP],
        mdm_required=True,
        mdm_solution=MDMSolution.MICROSOFT_INTUNE,
        encryption_required=True,
        approved_apps=["Microsoft Teams", "Outlook", "OneDrive", "Slack"],
        data_separation_required=True,
        stipend_provided=True
    )
    
    # Create device
    device = BYODDevice(
        device_id="BYOD-EMP-12345",
        device_type=DeviceType.SMARTPHONE,
        ownership=OwnershipType.BYOD,
        make="Apple",
        model="iPhone 14 Pro",
        os_name="iOS",
        os_version="17.2",
        serial_number="F7GH8J9K0L",
        imei="123456789012345",
        employee_name="Sarah Johnson",
        employee_id="EMP-12345",
        mdm_enrolled=True,
        mdm_solution=MDMSolution.MICROSOFT_INTUNE,
        mdm_encryption_enabled=True,
        mdm_passcode_required=True
    )
    
    # Initialize collector
    collector = BYODCollector(organization="TechCorp Industries", verbose=True)
    
    # Step 1: Obtain consent
    consent = collector.obtain_employee_consent(
        employee_name="Sarah Johnson",
        employee_id="EMP-12345",
        device_identifier="BYOD-EMP-12345",
        legal_counsel_present=True,
        scope="Business communications and documents only"
    )
    
    # Step 2: Assess MDM
    mdm_assessment = collector.assess_mdm_impact(
        device=device,
        it_admin_contact="john.smith@techcorp.com"
    )
    
    # Step 3: Collect device
    result = collector.collect_byod_device(
        device=device,
        consent=consent,
        policy=policy,
        collection_scope="business_only",
        output_path="evidence_images"
    )
    
    # Summary
    print(f"\n{'='*80}")
    print(f"COLLECTION SUMMARY")
    print(f"{'='*80}")
    print(f"\nDevice: {device.make} {device.model}")
    print(f"Employee: {device.employee_name}")
    print(f"Consent obtained: ✅ YES")
    print(f"MDM handled: ✅ YES")
    print(f"Data collected: {result.data_collected_gb:.1f} GB")
    print(f"Personal data excluded: ✅ YES")
    print(f"Hash verified: ✅ YES")
    print(f"\nEvidence location: {result.storage_location}")
    print(f"Access restrictions: {', '.join(result.access_restrictions)}")
    print("=" * 80)


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("BYOD FORENSIC COLLECTIONS MODULE")
    print("Forensic Data Collections 2.0 - Chapter 2 Implementation")
    print("=" * 80)
    print("\n⚠️  FOR AUTHORIZED INVESTIGATIONS ONLY")
    print("⚠️  Employee consent and privacy protection required\n")
    
    demo_byod_collection()
    
    print("\n" + "=" * 80)
    print("BYOD FORENSIC COLLECTION DEMONSTRATION COMPLETE")
    print("=" * 80)
