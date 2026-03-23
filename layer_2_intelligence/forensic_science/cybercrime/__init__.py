"""
Cybercrime Investigation Module System
=======================================

Comprehensive cybercrime investigation framework for internet crimes,
digital forensics, malware analysis, and online scam investigations.

Based on "Internet Crimes, Torts and Scams - Investigation and Remedies"
and digital forensics best practices.

Modules (2):
1. investigation_core - Case management, digital evidence, forensics
2. malware_analysis - Malware, phishing, ransomware analysis

Author: Veritaxis Framework
Date: November 2, 2025
"""

# Core investigation
from .investigation_core import (
    CybercrimeInvestigation,
    Victim,
    Suspect,
    DigitalEvidence,
    DigitalForensicsAnalyzer,
    NetworkForensicsAnalyzer,
    CybercrimeType,
    InvestigationStatus,
    AttackVector,
    create_cyber_investigation
)

# Malware and threat analysis
from .malware_analysis import (
    MalwareAnalyzer,
    PhishingAnalyzer,
    RansomwareAnalyzer,
    MalwareSample,
    PhishingIncident,
    RansomwareIncident,
    MalwareType,
    ThreatLevel
)

__all__ = [
    # Core
    "CybercrimeInvestigation",
    "Victim",
    "Suspect",
    "DigitalEvidence",
    "DigitalForensicsAnalyzer",
    "NetworkForensicsAnalyzer",
    "CybercrimeType",
    "InvestigationStatus",
    "AttackVector",
    "create_cyber_investigation",
    
    # Malware/Threats
    "MalwareAnalyzer",
    "PhishingAnalyzer",
    "RansomwareAnalyzer",
    "MalwareSample",
    "PhishingIncident",
    "RansomwareIncident",
    "MalwareType",
    "ThreatLevel",
]
