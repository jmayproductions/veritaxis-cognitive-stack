"""
Cybercrime Investigation Core Module
======================================

Core cybercrime investigation framework for internet crimes, digital forensics,
and online scam investigations.

Based on "Internet Crimes, Torts and Scams - Investigation and Remedies"
and digital forensics best practices.

Author: Veritaxis Framework
Date: November 2, 2025
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Set
from uuid import uuid4


class CybercrimeType(Enum):
    """Types of cybercrimes"""
    HACKING = "hacking"
    PHISHING = "phishing"
    RANSOMWARE = "ransomware"
    IDENTITY_THEFT = "identity_theft"
    FRAUD = "online_fraud"
    DATA_BREACH = "data_breach"
    CYBERSTALKING = "cyberstalking"
    CYBERHARASSMENT = "cyber_harassment"
    DDoS = "ddos_attack"
    MALWARE = "malware"
    SOCIAL_ENGINEERING = "social_engineering"
    COPYRIGHT_INFRINGEMENT = "copyright_infringement"
    DEFAMATION = "defamation"
    CHILD_EXPLOITATION = "child_exploitation"
    FINANCIAL_CRIME = "financial_cybercrime"


class InvestigationStatus(Enum):
    """Status of cyber investigation"""
    INITIAL_REPORT = "initial_report"
    EVIDENCE_COLLECTION = "evidence_collection"
    FORENSIC_ANALYSIS = "forensic_analysis"
    SUSPECT_IDENTIFICATION = "suspect_identification"
    ACTIVE_INVESTIGATION = "active_investigation"
    WARRANT_OBTAINED = "warrant_obtained"
    ARREST_MADE = "arrest_made"
    PROSECUTION = "prosecution"
    CLOSED = "closed"


class AttackVector(Enum):
    """Attack entry points"""
    EMAIL = "email"
    WEB_APPLICATION = "web_application"
    NETWORK = "network"
    SOCIAL_MEDIA = "social_media"
    MALICIOUS_DOWNLOAD = "malicious_download"
    USB_DEVICE = "usb_device"
    INSIDER_THREAT = "insider_threat"
    SUPPLY_CHAIN = "supply_chain"
    API = "api"
    MOBILE_APP = "mobile_app"


@dataclass
class Victim:
    """Cybercrime victim"""
    victim_id: str = field(default_factory=lambda: str(uuid4()))
    name: str = ""
    victim_type: str = ""  # Individual, business, government
    
    # Contact
    email: str = ""
    phone: str = ""
    address: str = ""
    
    # Impact
    financial_loss: float = 0.0
    data_compromised: bool = False
    data_type: str = ""  # PII, financial, health, etc.
    records_affected: int = 0
    
    # Systems affected
    systems_compromised: List[str] = field(default_factory=list)
    accounts_compromised: List[str] = field(default_factory=list)
    
    # Timeline
    incident_discovered: Optional[datetime] = None
    incident_occurred: Optional[datetime] = None
    reported_to_authorities: bool = False
    
    notes: str = ""


@dataclass
class Suspect:
    """Cybercrime suspect"""
    suspect_id: str = field(default_factory=lambda: str(uuid4()))
    name: str = ""
    aliases: List[str] = field(default_factory=list)
    
    # Online identities
    username: str = ""
    email_addresses: List[str] = field(default_factory=list)
    ip_addresses: List[str] = field(default_factory=list)
    bitcoin_addresses: List[str] = field(default_factory=list)
    
    # Technical indicators
    user_agent: str = ""
    operating_system: str = ""
    browser_fingerprint: str = ""
    
    # Attribution
    location: str = ""
    country: str = ""
    isp: str = ""
    
    # Status
    identified: bool = False
    arrested: bool = False
    charges: List[str] = field(default_factory=list)
    
    # Evidence
    evidence_linking: List[str] = field(default_factory=list)
    
    notes: str = ""


@dataclass
class DigitalEvidence:
    """Digital evidence item"""
    evidence_id: str = field(default_factory=lambda: str(uuid4()))
    item_number: str = ""
    
    # Type
    evidence_type: str = ""  # Log file, email, hard drive, memory dump, network capture
    source: str = ""
    
    # Acquisition
    collected_by: str = ""
    collection_date: Optional[datetime] = None
    collection_method: str = ""
    
    # Integrity
    hash_md5: str = ""
    hash_sha256: str = ""
    verified: bool = False
    
    # Chain of custody
    chain_of_custody: List[Dict[str, str]] = field(default_factory=list)
    
    # Analysis
    analyzed: bool = False
    analysis_results: str = ""
    artifacts_found: List[str] = field(default_factory=list)
    
    # Storage
    storage_location: str = ""
    file_path: str = ""
    file_size: int = 0
    
    notes: str = ""


class CybercrimeInvestigation:
    """Main cybercrime investigation manager"""
    
    def __init__(self, case_number: str, lead_investigator: str):
        self.case_number = case_number
        self.lead_investigator = lead_investigator
        self.status = InvestigationStatus.INITIAL_REPORT
        
        # Case details
        self.crime_type: CybercrimeType = CybercrimeType.HACKING
        self.attack_vector: Optional[AttackVector] = None
        self.incident_date: Optional[datetime] = None
        
        # Parties
        self.victims: List[Victim] = []
        self.suspects: List[Suspect] = []
        
        # Evidence
        self.digital_evidence: List[DigitalEvidence] = []
        self.evidence_counter = 1
        
        # Investigation team
        self.investigators: List[str] = [lead_investigator]
        self.forensic_analysts: List[str] = []
        
        # Technical details
        self.iocs: List[str] = []  # Indicators of Compromise
        self.malware_samples: List[str] = []
        self.network_logs: List[str] = []
        
        # Legal
        self.warrants_obtained: List[str] = []
        self.subpoenas_issued: List[str] = []
        
        # Timeline
        self.timeline_events: List[Dict] = []
        
        # Notes
        self.notes: List[str] = []
        self.case_summary: str = ""
    
    def add_victim(
        self,
        name: str,
        victim_type: str = "individual",
        financial_loss: float = 0.0
    ) -> Victim:
        """Add victim to investigation"""
        victim = Victim(
            name=name,
            victim_type=victim_type,
            financial_loss=financial_loss
        )
        self.victims.append(victim)
        return victim
    
    def add_suspect(
        self,
        username: str = "",
        ip_address: str = "",
        email: str = ""
    ) -> Suspect:
        """Add suspect to investigation"""
        suspect = Suspect(
            username=username
        )
        if ip_address:
            suspect.ip_addresses.append(ip_address)
        if email:
            suspect.email_addresses.append(email)
        
        self.suspects.append(suspect)
        return suspect
    
    def collect_evidence(
        self,
        evidence_type: str,
        source: str,
        collected_by: str
    ) -> DigitalEvidence:
        """Collect digital evidence"""
        evidence = DigitalEvidence(
            item_number=f"{self.case_number}-E{self.evidence_counter:04d}",
            evidence_type=evidence_type,
            source=source,
            collected_by=collected_by,
            collection_date=datetime.now()
        )
        
        # Initialize chain of custody
        evidence.chain_of_custody.append({
            "timestamp": str(datetime.now()),
            "person": collected_by,
            "action": "collected",
            "location": source
        })
        
        self.digital_evidence.append(evidence)
        self.evidence_counter += 1
        
        return evidence
    
    def add_ioc(self, indicator: str, indicator_type: str = "") -> None:
        """Add Indicator of Compromise"""
        ioc_entry = f"{indicator_type}: {indicator}" if indicator_type else indicator
        self.iocs.append(ioc_entry)
    
    def update_status(self, new_status: InvestigationStatus) -> None:
        """Update investigation status"""
        self.status = new_status
        self.notes.append(f"Status: {new_status.value} at {datetime.now()}")
    
    def get_summary(self) -> Dict:
        """Generate investigation summary"""
        return {
            "case_number": self.case_number,
            "status": self.status.value,
            "crime_type": self.crime_type.value,
            "victims": len(self.victims),
            "suspects": len(self.suspects),
            "suspects_identified": sum(1 for s in self.suspects if s.identified),
            "evidence_items": len(self.digital_evidence),
            "total_financial_loss": sum(v.financial_loss for v in self.victims),
            "iocs_identified": len(self.iocs),
            "team_size": len(self.investigators) + len(self.forensic_analysts)
        }


class DigitalForensicsAnalyzer:
    """Digital forensics analysis tools"""
    
    @staticmethod
    def calculate_file_hash(file_path: str, algorithm: str = "sha256") -> str:
        """Calculate file hash for integrity verification"""
        import hashlib
        
        hash_obj = hashlib.sha256() if algorithm == "sha256" else hashlib.md5()
        
        try:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_obj.update(chunk)
            return hash_obj.hexdigest()
        except Exception as e:
            return f"Error: {e}"
    
    @staticmethod
    def verify_evidence_integrity(
        evidence: DigitalEvidence,
        current_hash: str
    ) -> bool:
        """Verify evidence hasn't been tampered with"""
        if evidence.hash_sha256:
            return current_hash == evidence.hash_sha256
        return False
    
    @staticmethod
    def extract_metadata(file_type: str) -> Dict[str, str]:
        """Extract metadata from digital evidence"""
        # Simplified - in practice would use exiftool, etc.
        return {
            "file_type": file_type,
            "extraction_date": str(datetime.now()),
            "method": "automated_extraction"
        }


class NetworkForensicsAnalyzer:
    """Network forensics and traffic analysis"""
    
    def __init__(self):
        self.connections: List[Dict] = []
        self.suspicious_ips: Set[str] = set()
    
    def analyze_connection(
        self,
        source_ip: str,
        dest_ip: str,
        port: int,
        protocol: str,
        timestamp: datetime
    ) -> Dict:
        """Analyze network connection"""
        connection = {
            "source_ip": source_ip,
            "dest_ip": dest_ip,
            "port": port,
            "protocol": protocol,
            "timestamp": timestamp,
            "suspicious": self._is_suspicious_port(port)
        }
        
        self.connections.append(connection)
        
        if connection["suspicious"]:
            self.suspicious_ips.add(source_ip)
        
        return connection
    
    @staticmethod
    def _is_suspicious_port(port: int) -> bool:
        """Check if port is commonly associated with malicious activity"""
        suspicious_ports = {
            4444,  # Metasploit default
            5555,  # ADB, malware
            6667,  # IRC (botnet C&C)
            31337,  # Back Orifice
            12345,  # NetBus
        }
        return port in suspicious_ports
    
    def get_top_talkers(self, limit: int = 10) -> List[Dict]:
        """Identify most active IP addresses"""
        from collections import Counter
        
        all_ips = [c["source_ip"] for c in self.connections]
        top = Counter(all_ips).most_common(limit)
        
        return [{"ip": ip, "connections": count} for ip, count in top]


def create_cyber_investigation(
    case_number: str,
    lead_investigator: str,
    crime_type: CybercrimeType,
    victim_name: str
) -> CybercrimeInvestigation:
    """Quick creation helper"""
    investigation = CybercrimeInvestigation(case_number, lead_investigator)
    investigation.crime_type = crime_type
    investigation.add_victim(victim_name)
    investigation.incident_date = datetime.now()
    return investigation
