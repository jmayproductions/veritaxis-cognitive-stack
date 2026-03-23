"""
Forensic Data Collection Framework 2.0
======================================

Industry-grade digital forensics data collection system.

Based on: "Forensic Data Collections 2.0: A Selection of Trusted Digital 
          Forensics Content" by Robert B. Fried (2024)

Key Topics:
- BYOD (Bring Your Own Device) forensics
- Cloud attachment preservation
- Cloud storage service collection
- Mobile device management (MDM)
- Co-mingled personal/business data
- Electronic evidence management
- Metadata preservation
- Chain of custody
- Forensic validation

Modules:
- byod_forensics: BYOD device collection and sensitivity handling
- cloud_collections: Cloud storage and attachment preservation
- mobile_collections: Mobile device forensic acquisition
- metadata_preservation: Comprehensive metadata handling
- evidence_management: Evidence tracking and validation

Real-World Focus:
- Corporate investigations
- Litigation support
- eDiscovery workflows
- Privacy-sensitive collections
- Multi-device environments
"""

from __future__ import annotations

__all__ = [
    # BYOD Forensics
    "BYODCollector",
    "DeviceType",
    "DataSensitivity",
    
    # Cloud Collections
    "CloudCollector",
    "CloudProvider",
    "CloudAttachment",
    
    # Mobile Collections
    "MobileCollector",
    "MDMHandler",
    
    # Metadata Preservation
    "MetadataPreserver",
    "MetadataType",
    
    # Evidence Management
    "EvidenceManager",
    "CollectionWorkflow",
]

# Framework metadata
__version__ = "2.0.0"
__author__ = "Based on Robert B. Fried's methodology"
__source__ = "Forensic Data Collections 2.0 (2024)"

FRAMEWORK_PRINCIPLES = """
===============================================================================
                    FORENSIC DATA COLLECTION PRINCIPLES
===============================================================================

1. PRESERVATION FIRST
   - Maintain data integrity at all times
   - Use write-blockers for physical media
   - Cryptographic hash validation (SHA-256 minimum)
   - Document all actions taken

2. SENSITIVITY AWARENESS
   - Personal vs. business data separation
   - Privacy considerations in BYOD environments
   - Co-mingled data handling protocols
   - Employee consent and communication

3. COMPREHENSIVE METADATA
   - Capture creation, modification, access times
   - Preserve file system metadata
   - Cloud service metadata (upload, download, sharing)
   - Email metadata (headers, attachments, cloud links)

4. CHAIN OF CUSTODY
   - Document who, what, when, where, why
   - Track all custody transfers
   - Secure storage (encrypted, access-controlled)
   - Audit trail maintenance

5. FORENSIC VALIDATION
   - Verify tool reliability and accuracy
   - Test methodologies before deployment
   - Compare results across tools when possible
   - Document limitations and uncertainties

6. COMMUNICATION & EDUCATION
   - Set proper expectations with clients
   - Explain technical concepts clearly
   - Provide timely status updates
   - Debrief after each engagement

===============================================================================
"""

def print_framework_info():
    """Display framework information and principles."""
    print(FRAMEWORK_PRINCIPLES)
