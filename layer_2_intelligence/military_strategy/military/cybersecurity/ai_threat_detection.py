"""
AI Threat Detection
===================

ML-based intrusion detection and network anomaly detection.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 10, pages 320-340)

Key capabilities:
- Anomaly-based intrusion detection
- Signature-based threat matching
- Behavioral analysis
- Network traffic analysis
- Zero-day attack detection
- Multi-layer threat correlation

Usage:
    from core.intelligence.military.cybersecurity import AIThreatDetection, ThreatSeverity

    detector = AIThreatDetection()
    event = detector.create_event(
        source_ip="192.168.1.100",
        dest_ip="10.0.0.5",
        protocol="TCP",
        payload_size=1500
    )
    detection = detector.analyze_event(event)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple
import math
import hashlib

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class ThreatType(Enum):
    """Types of cybersecurity threats."""
    PORT_SCAN = "port_scan"
    BRUTE_FORCE = "brute_force"
    DOS = "denial_of_service"
    DDOS = "distributed_dos"
    MALWARE = "malware"
    RANSOMWARE = "ransomware"
    PHISHING = "phishing"
    SQL_INJECTION = "sql_injection"
    XSS = "cross_site_scripting"
    MITM = "man_in_the_middle"
    ZERO_DAY = "zero_day"
    APT = "advanced_persistent_threat"
    DATA_EXFILTRATION = "data_exfiltration"
    CREDENTIAL_THEFT = "credential_theft"
    UNKNOWN = "unknown"


class ThreatSeverity(Enum):
    """Threat severity levels."""
    INFO = 1
    LOW = 2
    MEDIUM = 3
    HIGH = 4
    CRITICAL = 5


@dataclass
class NetworkEvent:
    """Network event for analysis."""
    event_id: str
    timestamp: datetime
    source_ip: str
    dest_ip: str
    source_port: int = 0
    dest_port: int = 0
    protocol: str = "TCP"
    payload_size: int = 0
    flags: List[str] = field(default_factory=list)
    packet_count: int = 1
    duration: float = 0.0  # seconds
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AnomalyScore:
    """Anomaly detection score breakdown."""
    total_score: float  # 0-1
    frequency_score: float
    size_score: float
    pattern_score: float
    behavioral_score: float
    threshold: float = 0.7
    is_anomalous: bool = False


@dataclass
class ThreatDetection:
    """Threat detection result."""
    event_id: str
    threat_type: ThreatType
    severity: ThreatSeverity
    confidence: float  # 0-1
    anomaly_score: AnomalyScore
    description: str
    indicators: List[str]
    recommended_action: str
    detection_timestamp: datetime = field(default_factory=datetime.utcnow)


class AIThreatDetection(BaseModule):
    """
    AI-powered threat detection system.
    
    Features from book (Chapter 10, pages 320-340):
    1. Anomaly Detection - Statistical analysis of network behavior
    2. Signature Matching - Known threat pattern recognition
    3. Behavioral Analysis - User and system behavior modeling
    4. ML Classification - Multi-class threat categorization
    5. Zero-Day Detection - Identify unknown attack patterns
    6. Threat Correlation - Multi-source threat intelligence
    """

    # Anomaly detection thresholds
    ANOMALY_THRESHOLD = 0.7
    
    # Traffic baselines (packets per second)
    NORMAL_TRAFFIC_BASELINE = {
        "TCP": 100,
        "UDP": 50,
        "ICMP": 10,
        "HTTP": 200,
        "HTTPS": 150,
    }
    
    # Known attack signatures
    THREAT_SIGNATURES = {
        # Port scanning patterns
        "port_scan": {
            "pattern": "multiple_ports",
            "threshold": 10,
            "severity": ThreatSeverity.MEDIUM,
        },
        # Brute force patterns
        "brute_force": {
            "pattern": "repeated_auth_failure",
            "threshold": 5,
            "severity": ThreatSeverity.HIGH,
        },
        # DoS patterns
        "dos": {
            "pattern": "high_frequency",
            "threshold": 1000,
            "severity": ThreatSeverity.CRITICAL,
        },
    }

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Event tracking
        self.events: Dict[str, NetworkEvent] = {}
        self.detections: List[ThreatDetection] = []
        
        # Behavioral baselines
        self.ip_behavior: Dict[str, Dict[str, Any]] = {}
        self.port_access: Dict[str, Set[int]] = {}
        self.protocol_stats: Dict[str, List[float]] = {
            proto: [] for proto in self.NORMAL_TRAFFIC_BASELINE.keys()
        }
        
        # Threat intelligence
        self.known_malicious_ips: Set[str] = set()
        self.known_malicious_domains: Set[str] = set()
        self.attack_patterns: Dict[str, int] = {}
        
        # Statistics
        self.total_events: int = 0
        self.threats_detected: int = 0
        self.false_positives: int = 0

    def create_event(
        self,
        source_ip: str,
        dest_ip: str,
        protocol: str = "TCP",
        source_port: int = 0,
        dest_port: int = 0,
        payload_size: int = 0,
        flags: Optional[List[str]] = None,
    ) -> NetworkEvent:
        """Create network event for analysis."""
        event_id = self._generate_event_id(source_ip, dest_ip, protocol)
        
        event = NetworkEvent(
            event_id=event_id,
            timestamp=datetime.utcnow(),
            source_ip=source_ip,
            dest_ip=dest_ip,
            source_port=source_port,
            dest_port=dest_port,
            protocol=protocol,
            payload_size=payload_size,
            flags=flags or [],
        )
        
        self.events[event_id] = event
        self.total_events += 1
        
        return event

    def analyze_event(self, event: NetworkEvent) -> Optional[ThreatDetection]:
        """
        Analyze network event for threats.
        
        Multi-layer detection:
        1. Signature matching - Known attack patterns
        2. Anomaly detection - Statistical deviation
        3. Behavioral analysis - Unusual activity
        4. Threat intelligence - Known malicious sources
        """
        # Update behavioral baselines
        self._update_baselines(event)
        
        # 1. Check threat intelligence
        if self._check_threat_intelligence(event):
            return self._create_detection(
                event,
                ThreatType.APT,
                ThreatSeverity.CRITICAL,
                0.95,
                "Known malicious IP address",
            )
        
        # 2. Signature-based detection
        signature_match = self._signature_detection(event)
        if signature_match:
            return signature_match
        
        # 3. Anomaly detection
        anomaly_score = self._anomaly_detection(event)
        if anomaly_score.is_anomalous:
            threat_type = self._classify_anomaly(event, anomaly_score)
            return self._create_detection_from_anomaly(
                event,
                threat_type,
                anomaly_score,
            )
        
        # 4. Behavioral analysis
        behavioral_threat = self._behavioral_analysis(event)
        if behavioral_threat:
            return behavioral_threat
        
        return None  # No threat detected

    def _signature_detection(self, event: NetworkEvent) -> Optional[ThreatDetection]:
        """Detect known attack signatures."""
        # Port scanning detection
        if event.source_ip in self.port_access:
            ports_accessed = len(self.port_access[event.source_ip])
            if ports_accessed >= self.THREAT_SIGNATURES["port_scan"]["threshold"]:
                return self._create_detection(
                    event,
                    ThreatType.PORT_SCAN,
                    ThreatSeverity.MEDIUM,
                    0.9,
                    f"Port scanning detected: {ports_accessed} ports accessed",
                )
        
        # DoS detection (high packet rate)
        baseline = self.NORMAL_TRAFFIC_BASELINE.get(event.protocol, 100)
        if event.packet_count > baseline * 10:
            return self._create_detection(
                event,
                ThreatType.DOS,
                ThreatSeverity.CRITICAL,
                0.95,
                f"Abnormally high packet rate: {event.packet_count} packets",
            )
        
        # SQL injection detection (payload analysis)
        if "sql" in str(event.metadata).lower() or "union" in str(event.metadata).lower():
            return self._create_detection(
                event,
                ThreatType.SQL_INJECTION,
                ThreatSeverity.HIGH,
                0.85,
                "SQL injection attempt detected in payload",
            )
        
        return None

    def _anomaly_detection(self, event: NetworkEvent) -> AnomalyScore:
        """
        Detect anomalies using statistical analysis.
        
        Scoring factors:
        1. Frequency - Event occurrence rate
        2. Size - Payload size deviation
        3. Pattern - Traffic pattern matching
        4. Behavioral - User/system behavior deviation
        """
        # 1. Frequency analysis
        frequency_score = self._calculate_frequency_score(event)
        
        # 2. Size analysis
        size_score = self._calculate_size_score(event)
        
        # 3. Pattern analysis
        pattern_score = self._calculate_pattern_score(event)
        
        # 4. Behavioral analysis
        behavioral_score = self._calculate_behavioral_score(event)
        
        # Weighted total (equal weights)
        total_score = (
            frequency_score * 0.3 +
            size_score * 0.25 +
            pattern_score * 0.25 +
            behavioral_score * 0.2
        )
        
        anomaly_score = AnomalyScore(
            total_score=total_score,
            frequency_score=frequency_score,
            size_score=size_score,
            pattern_score=pattern_score,
            behavioral_score=behavioral_score,
            threshold=self.ANOMALY_THRESHOLD,
            is_anomalous=(total_score >= self.ANOMALY_THRESHOLD),
        )
        
        return anomaly_score

    def _calculate_frequency_score(self, event: NetworkEvent) -> float:
        """Calculate frequency anomaly score."""
        # Count recent events from same source
        recent_events = sum(
            1 for e in self.events.values()
            if e.source_ip == event.source_ip
            and (event.timestamp - e.timestamp).total_seconds() < 60
        )
        
        baseline = self.NORMAL_TRAFFIC_BASELINE.get(event.protocol, 100)
        
        # Score based on deviation from baseline
        if recent_events > baseline * 2:
            return 0.9
        elif recent_events > baseline:
            return 0.6
        else:
            return 0.2

    def _calculate_size_score(self, event: NetworkEvent) -> float:
        """Calculate payload size anomaly score."""
        # Typical payload sizes
        normal_sizes = {
            "TCP": 1500,
            "UDP": 512,
            "ICMP": 64,
            "HTTP": 2000,
            "HTTPS": 2000,
        }
        
        normal_size = normal_sizes.get(event.protocol, 1500)
        
        # Z-score style deviation
        if event.payload_size > normal_size * 5:
            return 0.9
        elif event.payload_size > normal_size * 2:
            return 0.6
        elif event.payload_size < normal_size * 0.1:
            return 0.5  # Suspiciously small
        else:
            return 0.2

    def _calculate_pattern_score(self, event: NetworkEvent) -> float:
        """Calculate traffic pattern anomaly score."""
        # Check for unusual flag combinations
        unusual_flags = {"SYN+FIN", "SYN+RST", "FIN+RST"}
        flag_combo = "+".join(sorted(event.flags))
        
        if flag_combo in unusual_flags:
            return 0.9
        
        # Check for unusual port combinations
        if event.dest_port in [22, 23, 3389]:  # Management ports
            if event.source_ip not in self.ip_behavior:
                return 0.7  # New IP accessing management
        
        return 0.3

    def _calculate_behavioral_score(self, event: NetworkEvent) -> float:
        """Calculate behavioral deviation score."""
        if event.source_ip not in self.ip_behavior:
            return 0.5  # New IP, moderate suspicion
        
        behavior = self.ip_behavior[event.source_ip]
        
        # Check protocol consistency
        usual_protocols = behavior.get("protocols", set())
        if event.protocol not in usual_protocols and len(usual_protocols) > 0:
            return 0.7  # Unusual protocol for this IP
        
        # Check time-of-day consistency
        usual_hours = behavior.get("active_hours", set())
        current_hour = event.timestamp.hour
        if usual_hours and current_hour not in usual_hours:
            return 0.6  # Unusual time
        
        return 0.2  # Normal behavior

    def _classify_anomaly(self, event: NetworkEvent, score: AnomalyScore) -> ThreatType:
        """Classify anomaly type based on characteristics."""
        # High frequency → DoS
        if score.frequency_score > 0.8:
            return ThreatType.DOS
        
        # Unusual patterns → Port scan
        if score.pattern_score > 0.8:
            return ThreatType.PORT_SCAN
        
        # Behavioral deviation → APT
        if score.behavioral_score > 0.8:
            return ThreatType.APT
        
        # Large payload → Data exfiltration
        if score.size_score > 0.8 and event.payload_size > 10000:
            return ThreatType.DATA_EXFILTRATION
        
        # Default to zero-day
        return ThreatType.ZERO_DAY

    def _behavioral_analysis(self, event: NetworkEvent) -> Optional[ThreatDetection]:
        """Analyze behavior patterns for threats."""
        # Track port access patterns
        if event.source_ip not in self.port_access:
            self.port_access[event.source_ip] = set()
        self.port_access[event.source_ip].add(event.dest_port)
        
        # Detect lateral movement (accessing many internal IPs)
        if event.dest_ip.startswith("10.") or event.dest_ip.startswith("192.168."):
            if event.source_ip in self.ip_behavior:
                accessed_ips = self.ip_behavior[event.source_ip].get("accessed_ips", set())
                if len(accessed_ips) > 20:
                    return self._create_detection(
                        event,
                        ThreatType.APT,
                        ThreatSeverity.HIGH,
                        0.85,
                        f"Lateral movement detected: {len(accessed_ips)} internal IPs accessed",
                    )
        
        return None

    def _check_threat_intelligence(self, event: NetworkEvent) -> bool:
        """Check against threat intelligence feeds."""
        if event.source_ip in self.known_malicious_ips:
            return True
        
        # Check for known attack patterns
        pattern_key = f"{event.protocol}_{event.dest_port}"
        if pattern_key in self.attack_patterns:
            self.attack_patterns[pattern_key] += 1
        else:
            self.attack_patterns[pattern_key] = 1
        
        return False

    def _update_baselines(self, event: NetworkEvent):
        """Update behavioral baselines."""
        # Update IP behavior profile
        if event.source_ip not in self.ip_behavior:
            self.ip_behavior[event.source_ip] = {
                "protocols": set(),
                "active_hours": set(),
                "accessed_ips": set(),
                "first_seen": event.timestamp,
            }
        
        behavior = self.ip_behavior[event.source_ip]
        behavior["protocols"].add(event.protocol)
        behavior["active_hours"].add(event.timestamp.hour)
        behavior["accessed_ips"].add(event.dest_ip)
        
        # Update protocol statistics
        if event.protocol in self.protocol_stats:
            self.protocol_stats[event.protocol].append(event.packet_count)
            # Keep only recent history (last 100 events)
            if len(self.protocol_stats[event.protocol]) > 100:
                self.protocol_stats[event.protocol] = self.protocol_stats[event.protocol][-100:]

    def _create_detection(
        self,
        event: NetworkEvent,
        threat_type: ThreatType,
        severity: ThreatSeverity,
        confidence: float,
        description: str,
    ) -> ThreatDetection:
        """Create threat detection result."""
        # Create default anomaly score
        anomaly_score = AnomalyScore(
            total_score=confidence,
            frequency_score=0.0,
            size_score=0.0,
            pattern_score=0.0,
            behavioral_score=0.0,
            is_anomalous=True,
        )
        
        indicators = [
            f"Source: {event.source_ip}:{event.source_port}",
            f"Destination: {event.dest_ip}:{event.dest_port}",
            f"Protocol: {event.protocol}",
        ]
        
        recommended_action = self._recommend_action(severity, threat_type)
        
        detection = ThreatDetection(
            event_id=event.event_id,
            threat_type=threat_type,
            severity=severity,
            confidence=confidence,
            anomaly_score=anomaly_score,
            description=description,
            indicators=indicators,
            recommended_action=recommended_action,
        )
        
        self.detections.append(detection)
        self.threats_detected += 1
        
        return detection

    def _create_detection_from_anomaly(
        self,
        event: NetworkEvent,
        threat_type: ThreatType,
        anomaly_score: AnomalyScore,
    ) -> ThreatDetection:
        """Create detection from anomaly score."""
        # Determine severity from score
        if anomaly_score.total_score >= 0.9:
            severity = ThreatSeverity.CRITICAL
        elif anomaly_score.total_score >= 0.8:
            severity = ThreatSeverity.HIGH
        elif anomaly_score.total_score >= 0.7:
            severity = ThreatSeverity.MEDIUM
        else:
            severity = ThreatSeverity.LOW
        
        description = f"Anomaly detected: {threat_type.value} (score: {anomaly_score.total_score:.2f})"
        
        indicators = [
            f"Source: {event.source_ip}",
            f"Anomaly Score: {anomaly_score.total_score:.2f}",
            f"Frequency: {anomaly_score.frequency_score:.2f}",
            f"Size: {anomaly_score.size_score:.2f}",
            f"Pattern: {anomaly_score.pattern_score:.2f}",
        ]
        
        recommended_action = self._recommend_action(severity, threat_type)
        
        detection = ThreatDetection(
            event_id=event.event_id,
            threat_type=threat_type,
            severity=severity,
            confidence=anomaly_score.total_score,
            anomaly_score=anomaly_score,
            description=description,
            indicators=indicators,
            recommended_action=recommended_action,
        )
        
        self.detections.append(detection)
        self.threats_detected += 1
        
        return detection

    def _recommend_action(self, severity: ThreatSeverity, threat_type: ThreatType) -> str:
        """Recommend response action."""
        if severity == ThreatSeverity.CRITICAL:
            return "BLOCK IMMEDIATELY - Isolate affected systems"
        elif severity == ThreatSeverity.HIGH:
            return "ALERT - Implement containment measures"
        elif severity == ThreatSeverity.MEDIUM:
            return "MONITOR - Increase logging and surveillance"
        elif severity == ThreatSeverity.LOW:
            return "LOG - Record for analysis"
        else:
            return "INFO - Informational only"

    def _generate_event_id(self, source: str, dest: str, protocol: str) -> str:
        """Generate unique event ID."""
        data = f"{source}_{dest}_{protocol}_{datetime.utcnow().isoformat()}"
        return hashlib.md5(data.encode()).hexdigest()[:16]

    def add_malicious_ip(self, ip_address: str):
        """Add IP to threat intelligence."""
        self.known_malicious_ips.add(ip_address)

    def get_detections_by_severity(self, severity: ThreatSeverity) -> List[ThreatDetection]:
        """Get detections by severity level."""
        return [d for d in self.detections if d.severity == severity]

    def get_statistics(self) -> Dict[str, Any]:
        """Get detection statistics."""
        if self.detections:
            avg_confidence = sum(d.confidence for d in self.detections) / len(self.detections)
        else:
            avg_confidence = 0.0
        
        # Count by severity
        severity_counts = {sev: 0 for sev in ThreatSeverity}
        for detection in self.detections:
            severity_counts[detection.severity] += 1
        
        # Count by type
        type_counts: Dict[ThreatType, int] = {}
        for detection in self.detections:
            type_counts[detection.threat_type] = type_counts.get(detection.threat_type, 0) + 1
        
        return {
            "total_events": self.total_events,
            "threats_detected": self.threats_detected,
            "avg_confidence": avg_confidence,
            "critical_threats": severity_counts[ThreatSeverity.CRITICAL],
            "high_threats": severity_counts[ThreatSeverity.HIGH],
            "tracked_ips": len(self.ip_behavior),
            "malicious_ips": len(self.known_malicious_ips),
            "top_threats": sorted(type_counts.items(), key=lambda x: x[1], reverse=True)[:5],
        }


# Example usage
if __name__ == "__main__":
    print("=== AI THREAT DETECTION DEMO ===\n")
    
    detector = AIThreatDetection()
    
    # Add known malicious IP
    detector.add_malicious_ip("203.0.113.50")
    
    print("=== SCENARIO 1: Normal Traffic ===")
    event1 = detector.create_event(
        source_ip="192.168.1.100",
        dest_ip="10.0.0.5",
        protocol="HTTPS",
        source_port=54321,
        dest_port=443,
        payload_size=1500,
    )
    
    detection1 = detector.analyze_event(event1)
    if detection1:
        print(f"Threat detected: {detection1.threat_type.value}")
    else:
        print("No threat detected - Normal traffic")
    
    print("\n=== SCENARIO 2: Port Scanning ===")
    # Simulate port scanning
    for port in range(20, 35):
        event = detector.create_event(
            source_ip="192.168.1.200",
            dest_ip="10.0.0.10",
            protocol="TCP",
            source_port=50000,
            dest_port=port,
            payload_size=64,
            flags=["SYN"],
        )
        detection = detector.analyze_event(event)
        if detection:
            print(f"Port {port}: Threat detected!")
            print(f"  Type: {detection.threat_type.value}")
            print(f"  Severity: {detection.severity.name}")
            print(f"  Confidence: {detection.confidence:.2f}")
            print(f"  Action: {detection.recommended_action}")
            break
    
    print("\n=== SCENARIO 3: Known Malicious IP ===")
    event3 = detector.create_event(
        source_ip="203.0.113.50",
        dest_ip="10.0.0.20",
        protocol="TCP",
        source_port=12345,
        dest_port=22,
        payload_size=512,
    )
    
    detection3 = detector.analyze_event(event3)
    if detection3:
        print(f"Threat Type: {detection3.threat_type.value}")
        print(f"Severity: {detection3.severity.name}")
        print(f"Description: {detection3.description}")
        print(f"Action: {detection3.recommended_action}")
    
    print("\n=== SCENARIO 4: DoS Attack ===")
    event4 = detector.create_event(
        source_ip="198.51.100.75",
        dest_ip="10.0.0.1",
        protocol="TCP",
        source_port=9999,
        dest_port=80,
        payload_size=64,
    )
    event4.packet_count = 5000  # Abnormally high
    
    detection4 = detector.analyze_event(event4)
    if detection4:
        print(f"Threat Type: {detection4.threat_type.value}")
        print(f"Severity: {detection4.severity.name}")
        print(f"Anomaly Score: {detection4.anomaly_score.total_score:.2f}")
        print(f"  - Frequency: {detection4.anomaly_score.frequency_score:.2f}")
        print(f"  - Size: {detection4.anomaly_score.size_score:.2f}")
        print(f"  - Pattern: {detection4.anomaly_score.pattern_score:.2f}")
        print(f"Action: {detection4.recommended_action}")
    
    # Statistics
    print("\n=== STATISTICS ===")
    stats = detector.get_statistics()
    print(f"Total events analyzed: {stats['total_events']}")
    print(f"Threats detected: {stats['threats_detected']}")
    print(f"Average confidence: {stats['avg_confidence']:.2f}")
    print(f"Critical threats: {stats['critical_threats']}")
    print(f"High threats: {stats['high_threats']}")
    print(f"Tracked IPs: {stats['tracked_ips']}")
    
    if stats['top_threats']:
        print("\nTop threat types:")
        for threat_type, count in stats['top_threats']:
            print(f"  - {threat_type.value}: {count}")
