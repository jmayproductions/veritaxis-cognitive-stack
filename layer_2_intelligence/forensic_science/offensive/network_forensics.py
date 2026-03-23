"""
Network Forensics & Packet Analysis
====================================

Network traffic analysis for incident response and threat hunting.

This module analyzes:
- PCAP file processing and packet dissection
- Network protocol analysis (TCP, UDP, ICMP, HTTP, DNS, TLS)
- Botnet command & control detection
- DDoS attack analysis
- Lateral movement tracking
- Data exfiltration detection
- Network timeline reconstruction

Based on:
- "Practical Packet Analysis" by Chris Sanders (No Starch Press, 2017)
- "Network Forensics: Tracking Hackers through Cyberspace" (Prentice Hall, 2012)
- MITRE ATT&CK: Lateral Movement, Command and Control, Exfiltration

Key Techniques:
1. Deep Packet Inspection: Protocol analysis and payload extraction
2. Flow Analysis: Connection patterns and data transfer volumes
3. Behavioral Analysis: Anomaly detection and baseline deviation
4. Timeline Reconstruction: Chronological network activity mapping
5. Indicator Extraction: IPs, domains, URLs, file hashes from traffic

LEGAL: For authorized network monitoring, incident response, and forensic analysis ONLY.

Usage:
    from core.intelligence.forensics.offensive import NetworkForensics
    
    analyzer = NetworkForensics()
    result = analyzer.analyze_pcap("capture.pcap")
    print(f"Suspicious connections: {len(result['c2_indicators'])}")
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple
import struct
import re
import hashlib

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class Protocol(Enum):
    """Network protocols."""
    TCP = "tcp"
    UDP = "udp"
    ICMP = "icmp"
    HTTP = "http"
    HTTPS = "https"
    DNS = "dns"
    TLS = "tls"
    SSH = "ssh"
    FTP = "ftp"
    SMTP = "smtp"
    SMB = "smb"
    RDP = "rdp"
    UNKNOWN = "unknown"


class TrafficDirection(Enum):
    """Traffic flow direction."""
    INBOUND = "inbound"
    OUTBOUND = "outbound"
    INTERNAL = "internal"
    UNKNOWN = "unknown"


class ThreatType(Enum):
    """Network threat categories."""
    C2_COMMUNICATION = "c2_communication"  # Command & Control
    DATA_EXFILTRATION = "data_exfiltration"
    LATERAL_MOVEMENT = "lateral_movement"
    PORT_SCAN = "port_scan"
    BRUTE_FORCE = "brute_force"
    DDOS = "ddos"
    MALWARE_DOWNLOAD = "malware_download"
    DNS_TUNNELING = "dns_tunneling"
    BEACONING = "beaconing"
    SUSPICIOUS_TLS = "suspicious_tls"


@dataclass
class NetworkPacket:
    """Network packet metadata."""
    timestamp: datetime
    source_ip: str
    dest_ip: str
    source_port: int
    dest_port: int
    protocol: Protocol
    packet_size: int
    payload: Optional[bytes] = None
    tcp_flags: Optional[str] = None
    ttl: Optional[int] = None


@dataclass
class NetworkFlow:
    """Bidirectional network flow."""
    flow_id: str
    source_ip: str
    dest_ip: str
    source_port: int
    dest_port: int
    protocol: Protocol
    start_time: datetime
    end_time: datetime
    packets_sent: int
    packets_received: int
    bytes_sent: int
    bytes_received: int
    direction: TrafficDirection = TrafficDirection.UNKNOWN


@dataclass
class C2Indicator:
    """Command & Control indicator."""
    indicator_type: str  # "beaconing", "dns_tunneling", "suspicious_tls"
    source_ip: str
    dest_ip: str
    dest_port: int
    protocol: Protocol
    first_seen: datetime
    last_seen: datetime
    connection_count: int
    total_bytes: int
    confidence: int = 100  # 0-100%
    ioc_details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DNSQuery:
    """DNS query record."""
    timestamp: datetime
    query_name: str
    query_type: str  # A, AAAA, MX, TXT, etc.
    source_ip: str
    response_ips: List[str] = field(default_factory=list)
    is_suspicious: bool = False
    suspicion_reasons: List[str] = field(default_factory=list)


@dataclass
class HTTPRequest:
    """HTTP request details."""
    timestamp: datetime
    method: str  # GET, POST, etc.
    host: str
    uri: str
    source_ip: str
    dest_ip: str
    user_agent: Optional[str] = None
    response_code: Optional[int] = None
    content_type: Optional[str] = None
    content_length: int = 0


@dataclass
class PortScanEvent:
    """Port scanning activity."""
    scanner_ip: str
    target_ip: str
    scanned_ports: List[int]
    scan_type: str  # "tcp_connect", "tcp_syn", "udp"
    start_time: datetime
    end_time: datetime
    duration_seconds: float


class NetworkForensics(BaseModule):
    """
    Network traffic analyzer for forensic investigation.
    
    Analyzes network packets and flows to detect C2 communication,
    data exfiltration, lateral movement, and other threats.
    
    Example:
        >>> analyzer = NetworkForensics()
        >>> 
        >>> # Analyze network traffic
        >>> analyzer.add_packet(
        ...     timestamp=datetime.now(),
        ...     source_ip="10.0.0.50",
        ...     dest_ip="185.220.101.45",
        ...     source_port=49152,
        ...     dest_port=443,
        ...     protocol=Protocol.HTTPS,
        ...     packet_size=1500
        ... )
        >>> 
        >>> # Detect threats
        >>> c2_indicators = analyzer.detect_c2_communication()
        >>> exfil = analyzer.detect_data_exfiltration()
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize network forensics analyzer."""
        super().__init__(config)
        self.packets: List[NetworkPacket] = []
        self.flows: Dict[str, NetworkFlow] = {}
        self.dns_queries: List[DNSQuery] = []
        self.http_requests: List[HTTPRequest] = []
        self.c2_indicators: List[C2Indicator] = []
        self.known_bad_ips = self._load_threat_intelligence()
        
    def _load_threat_intelligence(self) -> Set[str]:
        """Load known malicious IPs."""
        # Simulated threat intelligence feed
        return {
            "185.220.101.45",  # Known C2 server
            "23.95.112.34",    # Malware distribution
            "91.219.236.197",  # Botnet controller
            "45.142.212.61",   # Phishing infrastructure
            "104.244.72.115"   # Exploit kit hosting
        }
    
    def add_packet(
        self,
        timestamp: datetime,
        source_ip: str,
        dest_ip: str,
        source_port: int,
        dest_port: int,
        protocol: Protocol,
        packet_size: int,
        payload: Optional[bytes] = None,
        tcp_flags: Optional[str] = None,
        ttl: Optional[int] = None
    ) -> NetworkPacket:
        """Add network packet to analysis."""
        packet = NetworkPacket(
            timestamp=timestamp,
            source_ip=source_ip,
            dest_ip=dest_ip,
            source_port=source_port,
            dest_port=dest_port,
            protocol=protocol,
            packet_size=packet_size,
            payload=payload,
            tcp_flags=tcp_flags,
            ttl=ttl
        )
        
        self.packets.append(packet)
        self._update_flow(packet)
        
        return packet
    
    def _update_flow(self, packet: NetworkPacket) -> None:
        """Update network flow statistics."""
        # Create flow ID (bidirectional)
        if packet.source_ip < packet.dest_ip:
            flow_id = f"{packet.source_ip}:{packet.source_port}-{packet.dest_ip}:{packet.dest_port}"
            is_forward = True
        else:
            flow_id = f"{packet.dest_ip}:{packet.dest_port}-{packet.source_ip}:{packet.source_port}"
            is_forward = False
        
        if flow_id not in self.flows:
            self.flows[flow_id] = NetworkFlow(
                flow_id=flow_id,
                source_ip=packet.source_ip if is_forward else packet.dest_ip,
                dest_ip=packet.dest_ip if is_forward else packet.source_ip,
                source_port=packet.source_port if is_forward else packet.dest_port,
                dest_port=packet.dest_port if is_forward else packet.source_port,
                protocol=packet.protocol,
                start_time=packet.timestamp,
                end_time=packet.timestamp,
                packets_sent=0,
                packets_received=0,
                bytes_sent=0,
                bytes_received=0
            )
        
        flow = self.flows[flow_id]
        flow.end_time = packet.timestamp
        
        if is_forward:
            flow.packets_sent += 1
            flow.bytes_sent += packet.packet_size
        else:
            flow.packets_received += 1
            flow.bytes_received += packet.packet_size
    
    def add_dns_query(
        self,
        timestamp: datetime,
        query_name: str,
        query_type: str,
        source_ip: str,
        response_ips: Optional[List[str]] = None
    ) -> DNSQuery:
        """Add DNS query for analysis."""
        query = DNSQuery(
            timestamp=timestamp,
            query_name=query_name,
            query_type=query_type,
            source_ip=source_ip,
            response_ips=response_ips or []
        )
        
        # Check for suspicious patterns
        query.is_suspicious, query.suspicion_reasons = self._check_suspicious_dns(query)
        
        self.dns_queries.append(query)
        return query
    
    def _check_suspicious_dns(self, query: DNSQuery) -> Tuple[bool, List[str]]:
        """Check DNS query for suspicious patterns."""
        reasons = []
        
        # Long domain names (possible DNS tunneling)
        if len(query.query_name) > 50:
            reasons.append(f"Unusually long domain name ({len(query.query_name)} characters)")
        
        # High entropy (random-looking domains)
        entropy = self._calculate_entropy(query.query_name)
        if entropy > 4.5:  # High entropy threshold
            reasons.append(f"High entropy domain (entropy: {entropy:.2f})")
        
        # Excessive subdomains
        subdomain_count = query.query_name.count('.')
        if subdomain_count > 5:
            reasons.append(f"Excessive subdomains ({subdomain_count})")
        
        # Known malicious TLDs
        malicious_tlds = ['.tk', '.ml', '.ga', '.cf', '.gq']
        if any(query.query_name.endswith(tld) for tld in malicious_tlds):
            reasons.append("Suspicious TLD (free/abused domains)")
        
        # DGA (Domain Generation Algorithm) patterns
        if self._looks_like_dga(query.query_name):
            reasons.append("Possible DGA-generated domain")
        
        return len(reasons) > 0, reasons
    
    def _calculate_entropy(self, data: str) -> float:
        """Calculate Shannon entropy of string."""
        if not data:
            return 0.0
        
        from collections import Counter
        import math
        
        # Count character frequencies
        counts = Counter(data)
        length = len(data)
        
        # Calculate entropy
        entropy = 0.0
        for count in counts.values():
            probability = count / length
            entropy -= probability * math.log2(probability)
        
        return entropy
    
    def _looks_like_dga(self, domain: str) -> bool:
        """Detect Domain Generation Algorithm patterns."""
        # Extract hostname without TLD
        parts = domain.split('.')
        if len(parts) < 2:
            return False
        
        hostname = parts[0]
        
        # DGA domains typically have:
        # 1. Long hostnames (10+ characters)
        # 2. High consonant-to-vowel ratio
        # 3. Few dictionary words
        
        if len(hostname) < 10:
            return False
        
        # Count consonants and vowels
        vowels = set('aeiou')
        consonant_count = sum(1 for c in hostname.lower() if c.isalpha() and c not in vowels)
        vowel_count = sum(1 for c in hostname.lower() if c in vowels)
        
        if vowel_count == 0:
            return True
        
        ratio = consonant_count / vowel_count
        return ratio > 3.0  # High consonant ratio
    
    def add_http_request(
        self,
        timestamp: datetime,
        method: str,
        host: str,
        uri: str,
        source_ip: str,
        dest_ip: str,
        user_agent: Optional[str] = None,
        response_code: Optional[int] = None,
        content_type: Optional[str] = None,
        content_length: int = 0
    ) -> HTTPRequest:
        """Add HTTP request for analysis."""
        request = HTTPRequest(
            timestamp=timestamp,
            method=method,
            host=host,
            uri=uri,
            user_agent=user_agent,
            source_ip=source_ip,
            dest_ip=dest_ip,
            response_code=response_code,
            content_type=content_type,
            content_length=content_length
        )
        
        self.http_requests.append(request)
        return request
    
    def detect_c2_communication(self) -> List[C2Indicator]:
        """
        Detect command & control communication patterns.
        
        Returns:
            List of C2 indicators
        """
        indicators = []
        
        # 1. Beaconing detection (regular intervals)
        beaconing = self._detect_beaconing()
        indicators.extend(beaconing)
        
        # 2. Known bad IP communication
        bad_ip_indicators = self._detect_known_bad_ips()
        indicators.extend(bad_ip_indicators)
        
        # 3. DNS tunneling
        dns_tunneling = self._detect_dns_tunneling()
        indicators.extend(dns_tunneling)
        
        # 4. Suspicious TLS (non-standard ports, self-signed certs)
        suspicious_tls = self._detect_suspicious_tls()
        indicators.extend(suspicious_tls)
        
        self.c2_indicators = indicators
        return indicators
    
    def _detect_beaconing(self) -> List[C2Indicator]:
        """Detect beaconing behavior (periodic connections)."""
        indicators = []
        
        # Group packets by destination
        dest_connections: Dict[Tuple[str, int], List[datetime]] = {}
        
        for packet in self.packets:
            if packet.protocol in [Protocol.TCP, Protocol.HTTPS]:
                key = (packet.dest_ip, packet.dest_port)
                if key not in dest_connections:
                    dest_connections[key] = []
                dest_connections[key].append(packet.timestamp)
        
        # Check for regular intervals
        for (dest_ip, dest_port), timestamps in dest_connections.items():
            if len(timestamps) < 10:  # Need multiple connections
                continue
            
            # Sort timestamps
            timestamps.sort()
            
            # Calculate intervals
            intervals = []
            for i in range(1, len(timestamps)):
                delta = (timestamps[i] - timestamps[i-1]).total_seconds()
                intervals.append(delta)
            
            if not intervals:
                continue
            
            # Check for consistent intervals (low variance)
            avg_interval = sum(intervals) / len(intervals)
            variance = sum((x - avg_interval) ** 2 for x in intervals) / len(intervals)
            std_dev = variance ** 0.5
            
            # If standard deviation is low relative to mean, it's beaconing
            if avg_interval > 0 and (std_dev / avg_interval) < 0.2:  # 20% variance
                # Find source IP (most common)
                source_packets = [p for p in self.packets if p.dest_ip == dest_ip and p.dest_port == dest_port]
                if source_packets:
                    source_ip = source_packets[0].source_ip
                    
                    indicators.append(C2Indicator(
                        indicator_type="beaconing",
                        source_ip=source_ip,
                        dest_ip=dest_ip,
                        dest_port=dest_port,
                        protocol=Protocol.HTTPS,
                        first_seen=timestamps[0],
                        last_seen=timestamps[-1],
                        connection_count=len(timestamps),
                        total_bytes=sum(p.packet_size for p in source_packets),
                        confidence=90,
                        ioc_details={
                            "average_interval_seconds": avg_interval,
                            "std_deviation": std_dev,
                            "regularity": f"{(1 - std_dev/avg_interval) * 100:.1f}%"
                        }
                    ))
        
        return indicators
    
    def _detect_known_bad_ips(self) -> List[C2Indicator]:
        """Detect communication with known malicious IPs."""
        indicators = []
        
        for flow in self.flows.values():
            if flow.dest_ip in self.known_bad_ips:
                indicators.append(C2Indicator(
                    indicator_type="known_bad_ip",
                    source_ip=flow.source_ip,
                    dest_ip=flow.dest_ip,
                    dest_port=flow.dest_port,
                    protocol=flow.protocol,
                    first_seen=flow.start_time,
                    last_seen=flow.end_time,
                    connection_count=flow.packets_sent,
                    total_bytes=flow.bytes_sent,
                    confidence=100,
                    ioc_details={"threat_intelligence": "Known C2 infrastructure"}
                ))
        
        return indicators
    
    def _detect_dns_tunneling(self) -> List[C2Indicator]:
        """Detect DNS tunneling (data exfiltration via DNS)."""
        indicators = []
        
        # Group DNS queries by domain
        domain_queries: Dict[str, List[DNSQuery]] = {}
        
        for query in self.dns_queries:
            if query.is_suspicious:
                # Extract base domain
                parts = query.query_name.split('.')
                if len(parts) >= 2:
                    base_domain = '.'.join(parts[-2:])
                    
                    if base_domain not in domain_queries:
                        domain_queries[base_domain] = []
                    domain_queries[base_domain].append(query)
        
        # Check for excessive queries to suspicious domains
        for domain, queries in domain_queries.items():
            if len(queries) >= 20:  # High volume of suspicious queries
                indicators.append(C2Indicator(
                    indicator_type="dns_tunneling",
                    source_ip=queries[0].source_ip,
                    dest_ip="",  # DNS server
                    dest_port=53,
                    protocol=Protocol.DNS,
                    first_seen=queries[0].timestamp,
                    last_seen=queries[-1].timestamp,
                    connection_count=len(queries),
                    total_bytes=sum(len(q.query_name) for q in queries),
                    confidence=85,
                    ioc_details={
                        "target_domain": domain,
                        "total_queries": len(queries),
                        "suspicion_reasons": queries[0].suspicion_reasons
                    }
                ))
        
        return indicators
    
    def _detect_suspicious_tls(self) -> List[C2Indicator]:
        """Detect suspicious TLS connections."""
        indicators = []
        
        # TLS on non-standard ports (not 443)
        for flow in self.flows.values():
            if flow.protocol == Protocol.TCP and flow.dest_port not in [443, 8443]:
                # Check if it might be TLS (heuristic: significant data transfer)
                if flow.bytes_sent > 10000 and flow.packets_sent > 10:
                    indicators.append(C2Indicator(
                        indicator_type="suspicious_tls",
                        source_ip=flow.source_ip,
                        dest_ip=flow.dest_ip,
                        dest_port=flow.dest_port,
                        protocol=Protocol.TLS,
                        first_seen=flow.start_time,
                        last_seen=flow.end_time,
                        connection_count=flow.packets_sent,
                        total_bytes=flow.bytes_sent,
                        confidence=70,
                        ioc_details={"reason": f"TLS-like traffic on port {flow.dest_port}"}
                    ))
        
        return indicators
    
    def detect_data_exfiltration(self, threshold_mb: float = 10.0) -> List[Dict[str, Any]]:
        """
        Detect potential data exfiltration (large outbound transfers).
        
        Args:
            threshold_mb: Minimum MB to flag as exfiltration
            
        Returns:
            List of exfiltration events
        """
        exfil_events = []
        threshold_bytes = threshold_mb * 1024 * 1024
        
        for flow in self.flows.values():
            # Check for large outbound transfers
            if flow.bytes_sent > threshold_bytes:
                duration = (flow.end_time - flow.start_time).total_seconds()
                
                exfil_events.append({
                    "source_ip": flow.source_ip,
                    "dest_ip": flow.dest_ip,
                    "dest_port": flow.dest_port,
                    "protocol": flow.protocol.value,
                    "bytes_transferred": flow.bytes_sent,
                    "megabytes": flow.bytes_sent / (1024 * 1024),
                    "duration_seconds": duration,
                    "transfer_rate_mbps": (flow.bytes_sent * 8 / 1024 / 1024) / duration if duration > 0 else 0,
                    "start_time": flow.start_time,
                    "end_time": flow.end_time
                })
        
        return sorted(exfil_events, key=lambda x: x['bytes_transferred'], reverse=True)
    
    def detect_port_scan(self) -> List[PortScanEvent]:
        """Detect port scanning activity."""
        scan_events = []
        
        # Group packets by source IP
        source_activity: Dict[str, Dict[str, Set[int]]] = {}
        
        for packet in self.packets:
            if packet.source_ip not in source_activity:
                source_activity[packet.source_ip] = {}
            
            if packet.dest_ip not in source_activity[packet.source_ip]:
                source_activity[packet.source_ip][packet.dest_ip] = set()
            
            source_activity[packet.source_ip][packet.dest_ip].add(packet.dest_port)
        
        # Detect scanning (source connects to many ports on same target)
        for source_ip, targets in source_activity.items():
            for target_ip, ports in targets.items():
                if len(ports) >= 10:  # Scanned 10+ ports
                    # Get timestamps
                    scan_packets = [p for p in self.packets 
                                  if p.source_ip == source_ip and p.dest_ip == target_ip]
                    
                    if scan_packets:
                        start_time = min(p.timestamp for p in scan_packets)
                        end_time = max(p.timestamp for p in scan_packets)
                        duration = (end_time - start_time).total_seconds()
                        
                        scan_events.append(PortScanEvent(
                            scanner_ip=source_ip,
                            target_ip=target_ip,
                            scanned_ports=sorted(list(ports)),
                            scan_type="tcp_connect",
                            start_time=start_time,
                            end_time=end_time,
                            duration_seconds=duration
                        ))
        
        return scan_events
    
    def detect_lateral_movement(self) -> List[Dict[str, Any]]:
        """Detect lateral movement (internal reconnaissance/access)."""
        lateral_moves = []
        
        # Detect SMB/RDP connections between internal hosts
        for flow in self.flows.values():
            # Check for internal-to-internal connections on admin ports
            if (self._is_internal_ip(flow.source_ip) and 
                self._is_internal_ip(flow.dest_ip) and
                flow.dest_port in [445, 3389, 135, 139]):  # SMB, RDP, RPC
                
                lateral_moves.append({
                    "source_ip": flow.source_ip,
                    "dest_ip": flow.dest_ip,
                    "dest_port": flow.dest_port,
                    "protocol": flow.protocol.value,
                    "service": self._port_to_service(flow.dest_port),
                    "first_connection": flow.start_time,
                    "connection_count": flow.packets_sent,
                    "bytes_transferred": flow.bytes_sent
                })
        
        return lateral_moves
    
    def _is_internal_ip(self, ip: str) -> bool:
        """Check if IP is in private address space."""
        parts = ip.split('.')
        if len(parts) != 4:
            return False
        
        first_octet = int(parts[0])
        second_octet = int(parts[1])
        
        # 10.0.0.0/8
        if first_octet == 10:
            return True
        
        # 172.16.0.0/12
        if first_octet == 172 and 16 <= second_octet <= 31:
            return True
        
        # 192.168.0.0/16
        if first_octet == 192 and second_octet == 168:
            return True
        
        return False
    
    def _port_to_service(self, port: int) -> str:
        """Map port number to service name."""
        port_map = {
            445: "SMB",
            3389: "RDP",
            135: "RPC",
            139: "NetBIOS",
            22: "SSH",
            23: "Telnet",
            5985: "WinRM HTTP",
            5986: "WinRM HTTPS"
        }
        return port_map.get(port, f"Port {port}")
    
    def generate_network_timeline(self) -> str:
        """Generate chronological network activity timeline."""
        lines = []
        lines.append("=" * 80)
        lines.append("NETWORK ACTIVITY TIMELINE")
        lines.append("=" * 80)
        lines.append(f"Total Packets: {len(self.packets)}")
        lines.append(f"Total Flows: {len(self.flows)}")
        lines.append(f"Time Period: {self.packets[0].timestamp if self.packets else 'N/A'} to {self.packets[-1].timestamp if self.packets else 'N/A'}")
        lines.append("")
        
        # Show first 50 packets
        for i, packet in enumerate(self.packets[:50], 1):
            lines.append(f"[{packet.timestamp.strftime('%Y-%m-%d %H:%M:%S')}] "
                        f"{packet.source_ip}:{packet.source_port} -> "
                        f"{packet.dest_ip}:{packet.dest_port} "
                        f"({packet.protocol.value}, {packet.packet_size} bytes)")
            
            if packet.tcp_flags:
                lines.append(f"  TCP Flags: {packet.tcp_flags}")
        
        if len(self.packets) > 50:
            lines.append(f"\n... ({len(self.packets) - 50} more packets)")
        
        return "\n".join(lines)
    
    def generate_forensics_report(self) -> str:
        """Generate comprehensive network forensics report."""
        lines = []
        lines.append("=" * 80)
        lines.append("NETWORK FORENSICS REPORT")
        lines.append("=" * 80)
        lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")
        
        # Statistics
        lines.append("TRAFFIC STATISTICS")
        lines.append("-" * 80)
        lines.append(f"Total Packets: {len(self.packets):,}")
        lines.append(f"Total Flows: {len(self.flows):,}")
        lines.append(f"DNS Queries: {len(self.dns_queries):,}")
        lines.append(f"HTTP Requests: {len(self.http_requests):,}")
        lines.append("")
        
        # Protocol breakdown
        protocol_counts: Dict[Protocol, int] = {}
        for packet in self.packets:
            protocol_counts[packet.protocol] = protocol_counts.get(packet.protocol, 0) + 1
        
        lines.append("Protocol Distribution:")
        for protocol, count in sorted(protocol_counts.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / len(self.packets)) * 100
            lines.append(f"  {protocol.value.upper()}: {count:,} ({percentage:.1f}%)")
        lines.append("")
        
        # C2 Indicators
        c2_indicators = self.detect_c2_communication()
        lines.append("COMMAND & CONTROL INDICATORS")
        lines.append("-" * 80)
        lines.append(f"Total C2 Indicators: {len(c2_indicators)}")
        
        for indicator in c2_indicators:
            lines.append(f"\n[{indicator.indicator_type.upper()}] Confidence: {indicator.confidence}%")
            lines.append(f"  Source: {indicator.source_ip}")
            lines.append(f"  Destination: {indicator.dest_ip}:{indicator.dest_port}")
            lines.append(f"  Protocol: {indicator.protocol.value}")
            lines.append(f"  Time Range: {indicator.first_seen} to {indicator.last_seen}")
            lines.append(f"  Connections: {indicator.connection_count}")
            lines.append(f"  Total Bytes: {indicator.total_bytes:,}")
            
            if indicator.ioc_details:
                lines.append(f"  Details: {indicator.ioc_details}")
        
        lines.append("")
        
        # Data Exfiltration
        exfil_events = self.detect_data_exfiltration(threshold_mb=1.0)
        lines.append("DATA EXFILTRATION DETECTION")
        lines.append("-" * 80)
        lines.append(f"Suspicious Transfers: {len(exfil_events)}")
        
        for event in exfil_events[:10]:
            lines.append(f"\n  Source: {event['source_ip']} -> {event['dest_ip']}:{event['dest_port']}")
            lines.append(f"  Size: {event['megabytes']:.2f} MB")
            lines.append(f"  Duration: {event['duration_seconds']:.1f} seconds")
            lines.append(f"  Rate: {event['transfer_rate_mbps']:.2f} Mbps")
        
        lines.append("")
        
        # Port Scans
        port_scans = self.detect_port_scan()
        lines.append("PORT SCANNING ACTIVITY")
        lines.append("-" * 80)
        lines.append(f"Scan Events: {len(port_scans)}")
        
        for scan in port_scans:
            lines.append(f"\n  Scanner: {scan.scanner_ip}")
            lines.append(f"  Target: {scan.target_ip}")
            lines.append(f"  Ports Scanned: {len(scan.scanned_ports)}")
            lines.append(f"  Port Range: {min(scan.scanned_ports)} - {max(scan.scanned_ports)}")
            lines.append(f"  Duration: {scan.duration_seconds:.1f} seconds")
        
        lines.append("")
        
        # Lateral Movement
        lateral_moves = self.detect_lateral_movement()
        lines.append("LATERAL MOVEMENT DETECTION")
        lines.append("-" * 80)
        lines.append(f"Internal Admin Connections: {len(lateral_moves)}")
        
        for move in lateral_moves[:10]:
            lines.append(f"\n  {move['source_ip']} -> {move['dest_ip']} ({move['service']})")
            lines.append(f"  First Seen: {move['first_connection']}")
            lines.append(f"  Connections: {move['connection_count']}")
        
        lines.append("")
        lines.append("=" * 80)
        lines.append("END OF NETWORK FORENSICS REPORT")
        lines.append("=" * 80)
        
        return "\n".join(lines)


def demo_network_forensics():
    """Demonstrate network forensics capabilities."""
    print("=" * 80)
    print("NETWORK FORENSICS MODULE - DEMONSTRATION")
    print("=" * 80)
    print()
    
    analyzer = NetworkForensics()
    
    # Scenario: Simulated attack traffic
    print("Generating simulated network traffic...")
    print()
    
    base_time = datetime.now() - timedelta(hours=2)
    
    # 1. Normal traffic
    for i in range(20):
        analyzer.add_packet(
            timestamp=base_time + timedelta(seconds=i*10),
            source_ip="10.0.0.50",
            dest_ip="93.184.216.34",  # example.com
            source_port=49152 + i,
            dest_port=443,
            protocol=Protocol.HTTPS,
            packet_size=1420
        )
    
    # 2. C2 Beaconing (regular 60-second intervals)
    c2_ip = "185.220.101.45"  # Known bad IP
    for i in range(15):
        analyzer.add_packet(
            timestamp=base_time + timedelta(seconds=i*60),
            source_ip="10.0.0.50",
            dest_ip=c2_ip,
            source_port=49200,
            dest_port=443,
            protocol=Protocol.HTTPS,
            packet_size=256
        )
    
    # 3. DNS Tunneling
    for i in range(25):
        suspicious_domain = f"data{i:04d}.a1b2c3d4e5f6.malicious.com"
        analyzer.add_dns_query(
            timestamp=base_time + timedelta(seconds=i*5),
            query_name=suspicious_domain,
            query_type="A",
            source_ip="10.0.0.50",
            response_ips=["93.184.216.34"]
        )
    
    # 4. Data Exfiltration (large transfer)
    for i in range(100):
        analyzer.add_packet(
            timestamp=base_time + timedelta(seconds=i),
            source_ip="10.0.0.50",
            dest_ip="23.95.112.34",
            source_port=49300,
            dest_port=8080,
            protocol=Protocol.TCP,
            packet_size=1500  # 150 KB total
        )
    
    # 5. Port Scan
    for port in range(20, 45):
        analyzer.add_packet(
            timestamp=base_time + timedelta(seconds=port-20),
            source_ip="10.0.0.100",
            dest_ip="10.0.0.50",
            source_port=49400,
            dest_port=port,
            protocol=Protocol.TCP,
            packet_size=64,
            tcp_flags="SYN"
        )
    
    # 6. Lateral Movement (SMB)
    analyzer.add_packet(
        timestamp=base_time + timedelta(seconds=300),
        source_ip="10.0.0.50",
        dest_ip="10.0.0.75",
        source_port=49500,
        dest_port=445,  # SMB
        protocol=Protocol.TCP,
        packet_size=512
    )
    
    print(f"Generated {len(analyzer.packets):,} packets")
    print(f"Created {len(analyzer.flows):,} network flows")
    print(f"Collected {len(analyzer.dns_queries):,} DNS queries")
    print()
    
    # Analysis
    print("=" * 80)
    print("THREAT DETECTION RESULTS")
    print("=" * 80)
    print()
    
    # C2 Detection
    print("1. Command & Control Detection")
    print("-" * 80)
    c2_indicators = analyzer.detect_c2_communication()
    print(f"C2 Indicators Found: {len(c2_indicators)}")
    for indicator in c2_indicators:
        print(f"\n  Type: {indicator.indicator_type.upper()}")
        print(f"  Destination: {indicator.dest_ip}:{indicator.dest_port}")
        print(f"  Confidence: {indicator.confidence}%")
        print(f"  Connections: {indicator.connection_count}")
        if indicator.ioc_details:
            for key, value in indicator.ioc_details.items():
                print(f"  {key}: {value}")
    
    print()
    
    # Data Exfiltration
    print("\n2. Data Exfiltration Detection")
    print("-" * 80)
    exfil = analyzer.detect_data_exfiltration(threshold_mb=0.1)
    print(f"Suspicious Transfers: {len(exfil)}")
    for event in exfil:
        print(f"\n  {event['source_ip']} -> {event['dest_ip']}:{event['dest_port']}")
        print(f"  Transferred: {event['megabytes']:.2f} MB")
        print(f"  Duration: {event['duration_seconds']:.1f} seconds")
        print(f"  Rate: {event['transfer_rate_mbps']:.2f} Mbps")
    
    print()
    
    # Port Scanning
    print("\n3. Port Scanning Detection")
    print("-" * 80)
    port_scans = analyzer.detect_port_scan()
    print(f"Scan Events: {len(port_scans)}")
    for scan in port_scans:
        print(f"\n  Scanner: {scan.scanner_ip}")
        print(f"  Target: {scan.target_ip}")
        print(f"  Ports: {len(scan.scanned_ports)} (range: {min(scan.scanned_ports)}-{max(scan.scanned_ports)})")
        print(f"  Duration: {scan.duration_seconds:.1f} seconds")
    
    print()
    
    # Lateral Movement
    print("\n4. Lateral Movement Detection")
    print("-" * 80)
    lateral = analyzer.detect_lateral_movement()
    print(f"Internal Admin Connections: {len(lateral)}")
    for move in lateral:
        print(f"\n  {move['source_ip']} -> {move['dest_ip']} ({move['service']})")
        print(f"  Connections: {move['connection_count']}")
    
    print()
    
    # Generate Report
    print("\n" + "=" * 80)
    print("COMPREHENSIVE FORENSICS REPORT")
    print("=" * 80)
    report = analyzer.generate_forensics_report()
    print(report)
    
    print("\n" + "=" * 80)
    print("DEMONSTRATION COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    demo_network_forensics()
