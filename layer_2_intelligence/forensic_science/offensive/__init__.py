"""
Offensive Security & Penetration Testing Forensics
===================================================

Advanced penetration testing and offensive security analysis framework.

Based on: "Violent Python: A Cookbook for Hackers, Forensic Analysts, 
          Penetration Testers and Security Engineers" by TJ O'Connor (Syngress, 2013)

LEGAL WARNING:
⚠️  These tools are for AUTHORIZED SECURITY TESTING ONLY
⚠️  Unauthorized access to computer systems is illegal
⚠️  Use only with explicit written permission
⚠️  For educational and defensive security purposes

Key Capabilities:
- Network reconnaissance and port scanning
- Password cracking and hash analysis
- Exploit development and vulnerability testing
- Network traffic analysis and forensics
- Wireless security assessment
- Malware analysis and reverse engineering
- Post-exploitation forensics

Modules:
- reconnaissance: Network scanning, service enumeration
- password_cracking: Hash cracking, brute force attacks
- exploit_analysis: Vulnerability identification, exploit forensics
- network_forensics: Packet analysis, botnet detection
- wireless_analysis: WiFi/Bluetooth security testing
- malware_forensics: Malware behavior analysis  

Usage (AUTHORIZED TESTING ONLY):
    from core.intelligence.forensics.offensive import ReconnaissanceEngine
    
    # With explicit authorization:
    recon = ReconnaissanceEngine()
    results = recon.port_scan(target="authorized-test-system.local")
"""

from __future__ import annotations

# Module 1: Reconnaissance
try:
    from .reconnaissance import (
        PortScanner,
        ScanType,
        PortState,
        ServiceInfo,
        HostInfo,
        ScanResult
    )
    _RECONNAISSANCE_AVAILABLE = True
except ImportError:
    _RECONNAISSANCE_AVAILABLE = False

# Module 2: Password Cracking (pre-existing)
try:
    from .password_cracking import (
        PasswordCracker,
        HashType,
        CrackResult
    )
    _PASSWORD_CRACKING_AVAILABLE = True
except ImportError:
    _PASSWORD_CRACKING_AVAILABLE = False

# Module 3: Exploit Analysis
try:
    from .exploit_analysis import (
        ExploitAnalyzer,
        ExploitType,
        ShellcodeType,
        ExploitKit,
        Architecture,
        MITREAttackTechnique,
        ShellcodeSignature,
        ROPGadget,
        ExploitArtifact,
        VulnerabilityMatch,
        PostExploitActivity
    )
    _EXPLOIT_ANALYSIS_AVAILABLE = True
except ImportError:
    _EXPLOIT_ANALYSIS_AVAILABLE = False

# Module 4: Network Forensics
try:
    from .network_forensics import (
        NetworkForensics,
        Protocol,
        TrafficDirection,
        ThreatType,
        NetworkPacket,
        NetworkFlow,
        C2Indicator,
        DNSQuery,
        HTTPRequest,
        PortScanEvent
    )
    _NETWORK_FORENSICS_AVAILABLE = True
except ImportError:
    _NETWORK_FORENSICS_AVAILABLE = False

# Module 5: Wireless Analysis
try:
    from .wireless_analysis import (
        WirelessAnalyzer,
        FrameType,
        EncryptionType,
        WirelessThreat,
        BluetoothService,
        WiFiBeacon,
        WiFiClient,
        DeauthEvent,
        WPA2Handshake,
        RogueAP,
        BluetoothDevice
    )
    _WIRELESS_ANALYSIS_AVAILABLE = True
except ImportError:
    _WIRELESS_ANALYSIS_AVAILABLE = False

# Module 6: Malware Forensics
try:
    from .malware_forensics import (
        MalwareAnalyzer,
        MalwareType,
        ProcessAction,
        FileAction,
        RegistryAction,
        InjectionTechnique,
        EvasionTechnique,
        MalwareFile,
        ProcessEvent,
        FileEvent,
        RegistryEvent,
        NetworkConnection,
        APICall,
        YaraMatch,
        PersistenceMechanism,
        MalwareBehavior
    )
    _MALWARE_FORENSICS_AVAILABLE = True
except ImportError:
    _MALWARE_FORENSICS_AVAILABLE = False

# Module 7: Web Reconnaissance
try:
    from .web_reconnaissance import (
        WebRecon,
        ReconType,
        TechnologyType,
        VulnerabilityRisk,
        Domain,
        Subdomain,
        Technology,
        DNSRecord,
        SSLCertificate,
        Endpoint,
        SocialProfile,
        Vulnerability,
        EmailAddress
    )
    _WEB_RECON_AVAILABLE = True
except ImportError:
    _WEB_RECON_AVAILABLE = False


__all__ = [
    # Module 1: Reconnaissance
    "PortScanner",
    "ScanType",
    "PortState",
    "ServiceInfo",
    "HostInfo",
    "ScanResult",
    
    # Module 2: Password Cracking
    "PasswordCracker",
    "HashType",
    "CrackResult",
    
    # Module 3: Exploit Analysis
    "ExploitAnalyzer",
    "ExploitType",
    "ShellcodeType",
    "ExploitKit",
    "Architecture",
    "MITREAttackTechnique",
    "ShellcodeSignature",
    "ROPGadget",
    "ExploitArtifact",
    "VulnerabilityMatch",
    "PostExploitActivity",
    
    # Module 4: Network Forensics
    "NetworkForensics",
    "Protocol",
    "TrafficDirection",
    "ThreatType",
    "NetworkPacket",
    "NetworkFlow",
    "C2Indicator",
    "DNSQuery",
    "HTTPRequest",
    "PortScanEvent",
    
    # Module 5: Wireless Analysis
    "WirelessAnalyzer",
    "FrameType",
    "EncryptionType",
    "WirelessThreat",
    "BluetoothService",
    "WiFiBeacon",
    "WiFiClient",
    "DeauthEvent",
    "WPA2Handshake",
    "RogueAP",
    "BluetoothDevice",
    
    # Module 6: Malware Forensics
    "MalwareAnalyzer",
    "MalwareType",
    "ProcessAction",
    "FileAction",
    "RegistryAction",
    "InjectionTechnique",
    "EvasionTechnique",
    "MalwareFile",
    "ProcessEvent",
    "FileEvent",
    "RegistryEvent",
    "NetworkConnection",
    "APICall",
    "YaraMatch",
    "PersistenceMechanism",
    "MalwareBehavior",
    
    # Module 7: Web Reconnaissance
    "WebRecon",
    "ReconType",
    "TechnologyType",
    "VulnerabilityRisk",
    "Domain",
    "Subdomain",
    "Technology",
    "DNSRecord",
    "SSLCertificate",
    "Endpoint",
    "SocialProfile",
    "Vulnerability",
    "EmailAddress",
]

# Legal disclaimer
LEGAL_DISCLAIMER = """
===============================================================================
                        LEGAL DISCLAIMER & WARNING
===============================================================================

This software is designed for AUTHORIZED SECURITY TESTING and FORENSIC
ANALYSIS ONLY. Unauthorized access to computer systems is a crime.

By using this software, you agree that:

1. You have EXPLICIT WRITTEN PERMISSION to test the target systems
2. You will only use these tools for LEGAL and AUTHORIZED purposes
3. You understand that UNAUTHORIZED use may violate:
   - Computer Fraud and Abuse Act (CFAA) 18 U.S.C. § 1030
   - Electronic Communications Privacy Act (ECPA)
   - State and international computer crime laws

4. The authors and distributors are NOT LIABLE for misuse
5. This is for EDUCATIONAL and DEFENSIVE SECURITY purposes

ALWAYS obtain proper authorization before conducting security testing.

===============================================================================
"""

def print_legal_warning():
    """Print legal warning to ensure user awareness."""
    print(LEGAL_DISCLAIMER)


def get_module_status():
    """
    Get availability status of all offensive security modules.
    
    Returns:
        dict: Module name -> availability status
    """
    return {
        "reconnaissance": _RECONNAISSANCE_AVAILABLE,
        "password_cracking": _PASSWORD_CRACKING_AVAILABLE,
        "exploit_analysis": _EXPLOIT_ANALYSIS_AVAILABLE,
        "network_forensics": _NETWORK_FORENSICS_AVAILABLE,
        "wireless_analysis": _WIRELESS_ANALYSIS_AVAILABLE,
        "malware_forensics": _MALWARE_FORENSICS_AVAILABLE,
        "web_reconnaissance": _WEB_RECON_AVAILABLE,
    }


def print_module_status():
    """Print status of all offensive security modules."""
    print("=" * 80)
    print("OFFENSIVE SECURITY FRAMEWORK - MODULE STATUS")
    print("=" * 80)
    
    status = get_module_status()
    available_count = sum(1 for v in status.values() if v)
    total_count = len(status)
    
    print(f"\nModules Available: {available_count}/{total_count}")
    print()
    
    for module_name, available in status.items():
        status_str = "✓ AVAILABLE" if available else "✗ NOT AVAILABLE"
        print(f"  [{status_str}] {module_name.replace('_', ' ').title()}")
    
    print()
    print("=" * 80)
