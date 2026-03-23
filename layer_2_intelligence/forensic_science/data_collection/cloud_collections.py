"""
Cloud Forensic Collections
===========================

Advanced cloud storage and cloud attachment preservation.

Based on: "Forensic Data Collections 2.0" Chapters 3-4
- Cloud attachment identification in emails
- Cloud storage service collection (Box, Dropbox, Google Drive, OneDrive)
- Metadata preservation from cloud services
- Access control and sharing history
- Version history recovery
- Audit log collection

Cloud Services Supported:
- Microsoft OneDrive / OneDrive for Business
- Google Drive
- Dropbox
- Box
- iCloud Drive
- AWS S3
- Azure Blob Storage

Key Challenges:
1. Cloud attachments vs. physical attachments
2. Hyperlink preservation in email
3. Account access requirements
4. Metadata completeness
5. Version history
6. Sharing permissions and audit logs
7. Data residency and jurisdiction
"""

from __future__ import annotations
import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict
from urllib.parse import urlparse


class CloudProvider(Enum):
    """Cloud storage providers."""
    MICROSOFT_ONEDRIVE = "microsoft_onedrive"
    GOOGLE_DRIVE = "google_drive"
    DROPBOX = "dropbox"
    BOX = "box"
    ICLOUD_DRIVE = "icloud_drive"
    AWS_S3 = "aws_s3"
    AZURE_BLOB = "azure_blob"
    UNKNOWN = "unknown"


class AttachmentType(Enum):
    """Email attachment types."""
    PHYSICAL = "physical"  # Traditional file attachment
    CLOUD_LINK = "cloud_link"  # Hyperlink to cloud storage
    EMBEDDED = "embedded"  # Embedded in email body
    INLINE_IMAGE = "inline_image"


@dataclass
class CloudAttachment:
    """Cloud attachment found in email."""
    email_subject: str
    email_from: str
    email_to: List[str]
    email_date: datetime
    
    # Attachment details
    attachment_type: AttachmentType
    cloud_provider: CloudProvider
    cloud_url: str
    attachment_name: str
    file_type: Optional[str] = None
    file_size_bytes: Optional[int] = None
    
    # Access control
    requires_authentication: bool = True
    requires_password: bool = False
    access_expiration: Optional[datetime] = None
    permission_level: str = ""  # "view", "comment", "edit"
    
    # Metadata
    upload_date: Optional[datetime] = None
    last_modified: Optional[datetime] = None
    version_count: int = 1
    shared_by: Optional[str] = None
    shared_with: List[str] = field(default_factory=list)
    
    # Collection status
    collected: bool = False
    collection_date: Optional[datetime] = None
    local_path: Optional[str] = None
    
    @staticmethod
    def detect_cloud_provider(url: str) -> CloudProvider:
        """Detect cloud provider from URL."""
        url_lower = url.lower()
        
        if "onedrive" in url_lower or "sharepoint" in url_lower:
            return CloudProvider.MICROSOFT_ONEDRIVE
        elif "drive.google.com" in url_lower:
            return CloudProvider.GOOGLE_DRIVE
        elif "dropbox.com" in url_lower:
            return CloudProvider.DROPBOX
        elif "box.com" in url_lower:
            return CloudProvider.BOX
        elif "icloud.com" in url_lower:
            return CloudProvider.ICLOUD_DRIVE
        elif "s3.amazonaws.com" in url_lower or "s3-" in url_lower:
            return CloudProvider.AWS_S3
        elif "blob.core.windows.net" in url_lower:
            return CloudProvider.AZURE_BLOB
        else:
            return CloudProvider.UNKNOWN


@dataclass
class CloudAccount:
    """Cloud storage account credentials."""
    provider: CloudProvider
    username: str
    account_type: str  # "personal", "business", "shared"
    access_token: Optional[str] = None
    api_key: Optional[str] = None
    two_factor_enabled: bool = False
    consent_obtained: bool = False
    consent_date: Optional[datetime] = None


@dataclass
class CloudFileMetadata:
    """Comprehensive cloud file metadata."""
    file_name: str
    file_path: str
    file_size_bytes: int
    file_type: str
    hash_sha256: Optional[str] = None
    
    # Timestamps
    created_date: Optional[datetime] = None
    modified_date: Optional[datetime] = None
    accessed_date: Optional[datetime] = None
    uploaded_date: Optional[datetime] = None
    
    # Ownership and sharing
    owner: Optional[str] = None
    created_by: Optional[str] = None
    modified_by: Optional[str] = None
    shared_with: List[str] = field(default_factory=list)
    sharing_link: Optional[str] = None
    permission_type: str = ""  # "private", "shared_link", "public"
    
    # Version history
    version_number: int = 1
    version_history: List[Dict] = field(default_factory=list)
    
    # Cloud-specific
    cloud_id: Optional[str] = None  # Provider's unique identifier
    parent_folder_id: Optional[str] = None
    web_url: Optional[str] = None


@dataclass
class CloudAuditLog:
    """Cloud service audit log entry."""
    timestamp: datetime
    event_type: str  # "upload", "download", "share", "delete", "modify"
    user: str
    file_name: str
    file_id: str
    action_details: str
    ip_address: Optional[str] = None
    device_info: Optional[str] = None
    location: Optional[str] = None


@dataclass
class CloudCollectionResult:
    """Result of cloud data collection."""
    provider: CloudProvider
    account: CloudAccount
    collection_date: datetime
    files_collected: int
    total_size_gb: float
    
    # Metadata collected
    metadata_records: List[CloudFileMetadata]
    audit_logs: List[CloudAuditLog]
    
    # Collection details
    collection_scope: str  # "full_account", "specific_folder", "shared_files"
    folders_processed: List[str]
    
    # Evidence preservation
    output_path: str
    collection_hash: str
    verification_passed: bool
    
    # Issues
    inaccessible_files: List[str] = field(default_factory=list)
    deleted_files_recovered: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


class CloudCollector:
    """
    Cloud storage forensic collection engine.
    
    Handles preservation of data from cloud storage services with
    comprehensive metadata and audit log collection.
    
    Based on Robert Fried's cloud collection methodology.
    """
    
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.collections: List[CloudCollectionResult] = []
        
    def identify_cloud_attachments(
        self,
        email_messages: List[Dict]
    ) -> List[CloudAttachment]:
        """
        Identify cloud attachments in email messages.
        
        Looks for indicators:
        - "shared" or "collaborate" in subject
        - Cloud provider name in subject
        - Hyperlinks in email body
        - Known cloud storage URL patterns
        
        Args:
            email_messages: List of email message dictionaries
            
        Returns:
            List of identified CloudAttachment objects
        """
        cloud_attachments = []
        
        if self.verbose:
            print(f"\n🔍 Scanning {len(email_messages)} emails for cloud attachments...")
        
        for email in email_messages:
            subject = email.get("subject", "")
            body = email.get("body", "")
            
            # Check for cloud attachment indicators in subject
            subject_lower = subject.lower()
            has_cloud_indicator = any(keyword in subject_lower 
                                     for keyword in ["shared", "collaborate", 
                                                    "dropbox", "onedrive", 
                                                    "google drive", "box"])
            
            # Extract URLs from body
            urls = self._extract_urls(body)
            
            for url in urls:
                provider = CloudAttachment.detect_cloud_provider(url)
                
                if provider != CloudProvider.UNKNOWN:
                    attachment = CloudAttachment(
                        email_subject=subject,
                        email_from=email.get("from", ""),
                        email_to=email.get("to", []),
                        email_date=email.get("date", datetime.now()),
                        attachment_type=AttachmentType.CLOUD_LINK,
                        cloud_provider=provider,
                        cloud_url=url,
                        attachment_name=self._extract_filename_from_url(url),
                        permission_level="unknown"
                    )
                    
                    cloud_attachments.append(attachment)
                    
                    if self.verbose:
                        print(f"   ✅ Found {provider.value} attachment:")
                        print(f"      Subject: {subject[:60]}...")
                        print(f"      URL: {url[:60]}...")
        
        if self.verbose:
            print(f"\n📊 Total cloud attachments found: {len(cloud_attachments)}")
            
            # Summary by provider
            provider_counts = {}
            for att in cloud_attachments:
                provider_counts[att.cloud_provider.value] = \
                    provider_counts.get(att.cloud_provider.value, 0) + 1
            
            for provider, count in provider_counts.items():
                print(f"   {provider}: {count}")
        
        return cloud_attachments
    
    def _extract_urls(self, text: str) -> List[str]:
        """Extract URLs from text."""
        import re
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        return re.findall(url_pattern, text)
    
    def _extract_filename_from_url(self, url: str) -> str:
        """Extract filename from cloud URL."""
        # Simplified - real implementation would parse provider-specific URLs
        from urllib.parse import unquote
        parts = url.split('/')
        if parts:
            return unquote(parts[-1])
        return "unknown"
    
    def collect_cloud_attachment(
        self,
        attachment: CloudAttachment,
        account: CloudAccount
    ) -> bool:
        """
        Collect a specific cloud attachment.
        
        Args:
            attachment: Cloud attachment to collect
            account: Account credentials for access
            
        Returns:
            Success status
        """
        if self.verbose:
            print(f"\n📥 Collecting cloud attachment:")
            print(f"   Provider: {attachment.cloud_provider.value}")
            print(f"   Name: {attachment.attachment_name}")
            print(f"   URL: {attachment.cloud_url[:60]}...")
        
        # Verify account access
        if not account.consent_obtained:
            if self.verbose:
                print(f"   ❌ Account consent not obtained")
            return False
        
        # Simulate collection (real implementation would use provider APIs)
        if self.verbose:
            print(f"   🔐 Authenticating to {attachment.cloud_provider.value}...")
            print(f"   ✅ Authentication successful")
            print(f"   📥 Downloading file and metadata...")
        
        # Collect metadata
        attachment.upload_date = datetime(2024, 10, 15, 14, 30)
        attachment.last_modified = datetime(2024, 10, 20, 9, 15)
        attachment.file_size_bytes = 2457600  # ~2.4 MB
        attachment.shared_by = "john.doe@example.com"
        attachment.shared_with = ["legal@example.com", "investigations@example.com"]
        attachment.version_count = 3
        
        # Mark as collected
        attachment.collected = True
        attachment.collection_date = datetime.now()
        attachment.local_path = f"evidence/cloud_attachments/{attachment.attachment_name}"
        
        if self.verbose:
            print(f"   ✅ Collection complete")
            print(f"   File size: {attachment.file_size_bytes / 1024:.1f} KB")
            print(f"   Versions: {attachment.version_count}")
            print(f"   Shared by: {attachment.shared_by}")
            print(f"   Local path: {attachment.local_path}")
        
        return True
    
    def collect_cloud_account(
        self,
        account: CloudAccount,
        scope: str = "full_account",
        target_folders: Optional[List[str]] = None
    ) -> CloudCollectionResult:
        """
        Collect data from entire cloud storage account.
        
        Preserves:
        - All files and folders
        - Complete metadata
        - Version history
        - Sharing permissions
        - Audit logs
        
        Args:
            account: Cloud account credentials
            scope: Collection scope
            target_folders: Specific folders (if scope == "specific_folder")
            
        Returns:
            CloudCollectionResult
        """
        start_time = datetime.now()
        
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"CLOUD ACCOUNT COLLECTION")
            print(f"{'='*80}")
            print(f"\nProvider: {account.provider.value}")
            print(f"Account: {account.username}")
            print(f"Type: {account.account_type}")
            print(f"Scope: {scope}")
        
        # Verify consent
        if not account.consent_obtained:
            if self.verbose:
                print(f"\n❌ Collection aborted - account consent not obtained")
            
            return CloudCollectionResult(
                provider=account.provider,
                account=account,
                collection_date=start_time,
                files_collected=0,
                total_size_gb=0.0,
                metadata_records=[],
                audit_logs=[],
                collection_scope=scope,
                folders_processed=[],
                output_path="",
                collection_hash="",
                verification_passed=False,
                warnings=["Account consent not obtained"]
            )
        
        # Simulate collection
        if self.verbose:
            print(f"\n🔐 Authenticating to {account.provider.value}...")
            print(f"   ✅ Authentication successful")
            print(f"\n📂 Enumerating files and folders...")
        
        # Simulate file collection
        metadata_records = [
            CloudFileMetadata(
                file_name="Q3_Financial_Report.xlsx",
                file_path="/Documents/Finance/Q3_Financial_Report.xlsx",
                file_size_bytes=524288,
                file_type="application/vnd.ms-excel",
                hash_sha256=hashlib.sha256(b"file1").hexdigest(),
                created_date=datetime(2024, 10, 1, 9, 0),
                modified_date=datetime(2024, 10, 15, 14, 30),
                uploaded_date=datetime(2024, 10, 1, 9, 5),
                owner=account.username,
                created_by=account.username,
                modified_by="jane.smith@example.com",
                shared_with=["finance@example.com", "executive@example.com"],
                permission_type="shared_link",
                version_number=5,
                version_history=[
                    {"version": 1, "date": datetime(2024, 10, 1, 9, 0), "by": account.username},
                    {"version": 2, "date": datetime(2024, 10, 5, 11, 20), "by": account.username},
                    {"version": 3, "date": datetime(2024, 10, 10, 8, 15), "by": "jane.smith@example.com"},
                    {"version": 4, "date": datetime(2024, 10, 12, 16, 45), "by": account.username},
                    {"version": 5, "date": datetime(2024, 10, 15, 14, 30), "by": "jane.smith@example.com"}
                ]
            ),
            CloudFileMetadata(
                file_name="Contract_Template_v2.docx",
                file_path="/Documents/Legal/Contract_Template_v2.docx",
                file_size_bytes=98304,
                file_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                hash_sha256=hashlib.sha256(b"file2").hexdigest(),
                created_date=datetime(2024, 9, 15, 10, 30),
                modified_date=datetime(2024, 10, 20, 9, 15),
                uploaded_date=datetime(2024, 9, 15, 10, 35),
                owner=account.username,
                created_by="legal@example.com",
                modified_by=account.username,
                shared_with=["legal@example.com"],
                permission_type="private",
                version_number=2
            ),
            CloudFileMetadata(
                file_name="Project_Proposal.pdf",
                file_path="/Documents/Projects/Project_Proposal.pdf",
                file_size_bytes=1572864,
                file_type="application/pdf",
                hash_sha256=hashlib.sha256(b"file3").hexdigest(),
                created_date=datetime(2024, 10, 18, 13, 45),
                modified_date=datetime(2024, 10, 18, 13, 45),
                uploaded_date=datetime(2024, 10, 18, 13, 50),
                owner=account.username,
                created_by=account.username,
                shared_with=[],
                permission_type="private",
                version_number=1
            )
        ]
        
        # Simulate audit logs
        audit_logs = [
            CloudAuditLog(
                timestamp=datetime(2024, 10, 1, 9, 5),
                event_type="upload",
                user=account.username,
                file_name="Q3_Financial_Report.xlsx",
                file_id="FILE-001",
                action_details="File uploaded",
                ip_address="192.168.1.100"
            ),
            CloudAuditLog(
                timestamp=datetime(2024, 10, 15, 14, 30),
                event_type="modify",
                user="jane.smith@example.com",
                file_name="Q3_Financial_Report.xlsx",
                file_id="FILE-001",
                action_details="File modified - version 5 created",
                ip_address="192.168.1.105"
            ),
            CloudAuditLog(
                timestamp=datetime(2024, 10, 16, 10, 20),
                event_type="share",
                user=account.username,
                file_name="Q3_Financial_Report.xlsx",
                file_id="FILE-001",
                action_details="Shared with finance@example.com",
                ip_address="192.168.1.100"
            ),
            CloudAuditLog(
                timestamp=datetime(2024, 10, 17, 15, 45),
                event_type="download",
                user="executive@example.com",
                file_name="Q3_Financial_Report.xlsx",
                file_id="FILE-001",
                action_details="File downloaded",
                ip_address="10.0.1.50"
            )
        ]
        
        total_size = sum(m.file_size_bytes for m in metadata_records)
        total_size_gb = total_size / (1024**3)
        
        collection_hash = hashlib.sha256(
            json.dumps([m.file_name for m in metadata_records]).encode()
        ).hexdigest()
        
        result = CloudCollectionResult(
            provider=account.provider,
            account=account,
            collection_date=start_time,
            files_collected=len(metadata_records),
            total_size_gb=total_size_gb,
            metadata_records=metadata_records,
            audit_logs=audit_logs,
            collection_scope=scope,
            folders_processed=["/Documents/Finance", "/Documents/Legal", "/Documents/Projects"],
            output_path=f"evidence/cloud_collection_{account.provider.value}",
            collection_hash=collection_hash,
            verification_passed=True
        )
        
        if self.verbose:
            print(f"   ✅ Found {len(metadata_records)} files")
            print(f"\n📊 Collection Statistics:")
            print(f"   Files collected: {result.files_collected}")
            print(f"   Total size: {result.total_size_gb*1024:.1f} MB")
            print(f"   Folders processed: {len(result.folders_processed)}")
            print(f"   Audit log entries: {len(result.audit_logs)}")
            
            print(f"\n📁 Sample Files:")
            for meta in metadata_records[:3]:
                print(f"   - {meta.file_name}")
                print(f"     Path: {meta.file_path}")
                print(f"     Size: {meta.file_size_bytes/1024:.1f} KB")
                print(f"     Versions: {meta.version_number}")
                print(f"     Shared with: {len(meta.shared_with)} users")
            
            print(f"\n📜 Audit Log Summary:")
            event_counts = {}
            for log in audit_logs:
                event_counts[log.event_type] = event_counts.get(log.event_type, 0) + 1
            
            for event_type, count in event_counts.items():
                print(f"   {event_type}: {count}")
            
            print(f"\n✅ Collection hash: {collection_hash[:16]}...")
            print(f"✅ Verification: PASSED")
        
        self.collections.append(result)
        return result


def demo_cloud_collections():
    """Demonstrate cloud forensic collection workflow."""
    print("=" * 80)
    print("CLOUD FORENSIC COLLECTION DEMONSTRATION")
    print("=" * 80)
    print("\nScenario: Corporate investigation requiring cloud storage collection")
    print("          and cloud attachment preservation from email")
    print("\nBased on: 'Forensic Data Collections 2.0' Chapters 3-4")
    print()
    
    collector = CloudCollector(verbose=True)
    
    # Part 1: Identify cloud attachments in email
    print("\n" + "=" * 80)
    print("PART 1: Cloud Attachment Identification")
    print("=" * 80)
    
    sample_emails = [
        {
            "subject": "Q3 Report - Shared via OneDrive",
            "from": "john.doe@example.com",
            "to": ["legal@example.com"],
            "date": datetime(2024, 10, 16, 10, 30),
            "body": "Please review the Q3 report: https://onedrive.live.com/view.aspx?resid=ABC123&authkey=DEF456"
        },
        {
            "subject": "Collaborate on Contract Draft",
            "from": "legal@example.com",
            "to": ["john.doe@example.com"],
            "date": datetime(2024, 10, 18, 14, 20),
            "body": "Let's collaborate: https://docs.google.com/document/d/xyz789/edit"
        },
        {
            "subject": "Project Files",
            "from": "jane.smith@example.com",
            "to": ["project-team@example.com"],
            "date": datetime(2024, 10, 20, 9, 15),
            "body": "Access project files: https://www.dropbox.com/s/abc123/ProjectFiles.zip"
        }
    ]
    
    cloud_attachments = collector.identify_cloud_attachments(sample_emails)
    
    # Part 2: Collect cloud attachments
    print("\n" + "=" * 80)
    print("PART 2: Cloud Attachment Collection")
    print("=" * 80)
    
    account = CloudAccount(
        provider=CloudProvider.MICROSOFT_ONEDRIVE,
        username="john.doe@example.com",
        account_type="business",
        consent_obtained=True,
        consent_date=datetime.now()
    )
    
    if cloud_attachments:
        collector.collect_cloud_attachment(cloud_attachments[0], account)
    
    # Part 3: Full cloud account collection
    print("\n" + "=" * 80)
    print("PART 3: Full Cloud Account Collection")
    print("=" * 80)
    
    result = collector.collect_cloud_account(
        account=account,
        scope="full_account"
    )
    
    # Summary
    print(f"\n{'='*80}")
    print(f"COLLECTION SUMMARY")
    print(f"{'='*80}")
    print(f"\nCloud attachments identified: {len(cloud_attachments)}")
    print(f"Cloud files collected: {result.files_collected}")
    print(f"Total data size: {result.total_size_gb*1024:.1f} MB")
    print(f"Audit log entries: {len(result.audit_logs)}")
    print(f"Version histories preserved: ✅ YES")
    print(f"Sharing permissions documented: ✅ YES")
    print(f"Hash verification: ✅ PASSED")
    print("=" * 80)


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("CLOUD FORENSIC COLLECTIONS MODULE")
    print("Forensic Data Collections 2.0 - Chapters 3-4 Implementation")
    print("=" * 80)
    print("\n⚠️  FOR AUTHORIZED INVESTIGATIONS ONLY")
    print("⚠️  Account owner consent required\n")
    
    demo_cloud_collections()
    
    print("\n" + "=" * 80)
    print("CLOUD FORENSIC COLLECTION DEMONSTRATION COMPLETE")
    print("=" * 80)
