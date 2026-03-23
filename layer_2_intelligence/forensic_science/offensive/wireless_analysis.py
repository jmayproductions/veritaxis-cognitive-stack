"""
Wireless Network Analysis & Forensics
======================================

WiFi and Bluetooth forensic analysis for security assessments.

This module analyzes:
- 802.11 WiFi packet analysis
- Wireless attack detection (deauth, evil twin, rogue AP)
- WPA/WPA2 handshake capture and analysis
- Bluetooth device forensics
- Wireless device tracking and profiling
- Hidden SSID detection
- Client probing behavior

Based on:
- "Kali Linux Wireless Penetration Testing" (Packt, 2015)
- "Wireless Network Security: 802.11, Bluetooth and Handheld Devices" (CRC Press, 2007)
- IEEE 802.11 Standards
- NIST SP 800-153: Guidelines for Securing Wireless LANs

Key Techniques:
1. Frame Analysis: Beacon, probe, authentication, association frames
2. Attack Detection: Deauth floods, evil twin APs, rogue devices
3. Handshake Capture: 4-way WPA/WPA2 handshake for offline analysis
4. Device Fingerprinting: MAC OUI lookup, probe request analysis
5. Channel Monitoring: Spectrum analysis and interference detection

LEGAL: For authorized wireless security assessments and forensic analysis ONLY.
Unauthorized wireless network access is illegal under laws including the Computer Fraud and Abuse Act.

Usage:
    from core.intelligence.forensics.offensive import WirelessAnalyzer
    
    analyzer = WirelessAnalyzer()
    analyzer.add_beacon(ssid="CorporateWiFi", bssid="00:11:22:33:44:55", channel=6)
    threats = analyzer.detect_wireless_attacks()
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple
import re
import hashlib

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class FrameType(Enum):
    """802.11 frame types."""
    BEACON = "beacon"
    PROBE_REQUEST = "probe_request"
    PROBE_RESPONSE = "probe_response"
    AUTHENTICATION = "authentication"
    DEAUTHENTICATION = "deauthentication"
    ASSOCIATION_REQUEST = "association_request"
    ASSOCIATION_RESPONSE = "association_response"
    DISASSOCIATION = "disassociation"
    DATA = "data"
    QOS_DATA = "qos_data"


class EncryptionType(Enum):
    """WiFi encryption standards."""
    OPEN = "open"
    WEP = "wep"
    WPA = "wpa"
    WPA2 = "wpa2"
    WPA3 = "wpa3"
    WPA_ENTERPRISE = "wpa_enterprise"
    WPA2_ENTERPRISE = "wpa2_enterprise"


class WirelessThreat(Enum):
    """Wireless security threats."""
    DEAUTH_ATTACK = "deauth_attack"
    EVIL_TWIN = "evil_twin"
    ROGUE_AP = "rogue_ap"
    WPS_ATTACK = "wps_attack"
    WEAK_ENCRYPTION = "weak_encryption"
    HIDDEN_SSID = "hidden_ssid"
    BEACON_FLOOD = "beacon_flood"
    CLIENT_ISOLATION_BYPASS = "client_isolation_bypass"


class BluetoothService(Enum):
    """Common Bluetooth services."""
    SERIAL_PORT = "serial_port"
    OBEX = "obex"
    AUDIO = "audio"
    HID = "hid"  # Human Interface Device
    PAN = "pan"  # Personal Area Network
    UNKNOWN = "unknown"


@dataclass
class WiFiBeacon:
    """WiFi beacon frame."""
    timestamp: datetime
    ssid: str
    bssid: str  # MAC address of AP
    channel: int
    signal_strength: int  # dBm
    encryption: EncryptionType
    vendor: Optional[str] = None
    is_hidden: bool = False
    beacon_interval: int = 100  # milliseconds


@dataclass
class WiFiClient:
    """WiFi client device."""
    mac_address: str
    associated_bssid: Optional[str] = None
    signal_strength: int = 0
    vendor: Optional[str] = None
    probe_requests: List[str] = field(default_factory=list)  # SSIDs probed
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None
    data_transferred: int = 0  # bytes


@dataclass
class DeauthEvent:
    """Deauthentication attack event."""
    timestamp: datetime
    source_mac: str
    target_mac: str
    bssid: str
    reason_code: int
    is_broadcast: bool = False


@dataclass
class WPA2Handshake:
    """WPA2 4-way handshake capture."""
    timestamp: datetime
    bssid: str
    client_mac: str
    anonce: Optional[bytes] = None  # AP nonce
    snonce: Optional[bytes] = None  # Client nonce
    mic: Optional[bytes] = None  # Message Integrity Code
    eapol_frames: int = 0  # Should be 4 for complete handshake
    is_complete: bool = False


@dataclass
class RogueAP:
    """Rogue/Evil Twin access point."""
    detection_time: datetime
    ssid: str
    bssid: str
    channel: int
    signal_strength: int
    threat_type: WirelessThreat
    legitimate_bssid: Optional[str] = None  # Known good BSSID for comparison
    confidence: int = 100


@dataclass
class BluetoothDevice:
    """Bluetooth device information."""
    bd_addr: str  # Bluetooth device address
    device_name: Optional[str] = None
    device_class: Optional[str] = None
    manufacturer: Optional[str] = None
    services: List[BluetoothService] = field(default_factory=list)
    is_discoverable: bool = True
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None


class WirelessAnalyzer(BaseModule):
    """
    Wireless network forensic analyzer.
    
    Analyzes WiFi and Bluetooth traffic to detect attacks,
    rogue devices, and security weaknesses.
    
    Example:
        >>> analyzer = WirelessAnalyzer()
        >>> 
        >>> # Add WiFi beacon
        >>> analyzer.add_beacon(
        ...     ssid="CorporateWiFi",
        ...     bssid="00:11:22:33:44:55",
        ...     channel=6,
        ...     signal_strength=-50,
        ...     encryption=EncryptionType.WPA2
        ... )
        >>> 
        >>> # Detect threats
        >>> threats = analyzer.detect_wireless_attacks()
        >>> print(f"Threats found: {len(threats)}")
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize wireless analyzer."""
        super().__init__(config)
        self.beacons: Dict[str, WiFiBeacon] = {}  # BSSID -> Beacon
        self.clients: Dict[str, WiFiClient] = {}  # MAC -> Client
        self.deauth_events: List[DeauthEvent] = []
        self.handshakes: List[WPA2Handshake] = []
        self.rogue_aps: List[RogueAP] = []
        self.bluetooth_devices: Dict[str, BluetoothDevice] = {}
        self.known_aps: Dict[str, str] = {}  # BSSID -> SSID (whitelist)
        self.mac_oui_db = self._load_mac_oui_db()
        
    def _load_mac_oui_db(self) -> Dict[str, str]:
        """Load MAC OUI (Organizationally Unique Identifier) database."""
        # Simplified OUI database (first 3 octets -> vendor)
        return {
            "00:11:22": "Cisco Systems",
            "00:1A:2B": "Intel Corporation",
            "00:50:56": "VMware",
            "08:00:27": "Oracle VirtualBox",
            "00:0C:29": "VMware",
            "00:25:96": "Raspberry Pi Foundation",
            "A4:C3:F0": "Apple",
            "00:23:6C": "Apple",
            "B8:27:EB": "Raspberry Pi Foundation",
            "DC:A6:32": "Raspberry Pi Foundation",
            "E4:5F:01": "Raspberry Pi Foundation",
            "28:CD:C1": "Raspberry Pi Foundation",
            "00:0F:B5": "Netgear",
            "00:1B:2F": "Netgear",
            "00:26:F2": "Netgear",
            "E0:91:F5": "TP-Link",
            "50:C7:BF": "TP-Link",
            "A0:F3:C1": "TP-Link"
        }
    
    def _lookup_vendor(self, mac_address: str) -> Optional[str]:
        """Lookup vendor from MAC address OUI."""
        # Extract OUI (first 3 octets)
        parts = mac_address.upper().replace("-", ":").split(":")
        if len(parts) >= 3:
            oui = ":".join(parts[:3])
            return self.mac_oui_db.get(oui)
        return None
    
    def add_known_ap(self, bssid: str, ssid: str) -> None:
        """Add known legitimate AP to whitelist."""
        self.known_aps[bssid] = ssid
    
    def add_beacon(
        self,
        ssid: str,
        bssid: str,
        channel: int,
        signal_strength: int,
        encryption: EncryptionType,
        timestamp: Optional[datetime] = None,
        is_hidden: bool = False
    ) -> WiFiBeacon:
        """Add WiFi beacon frame."""
        vendor = self._lookup_vendor(bssid)
        
        beacon = WiFiBeacon(
            timestamp=timestamp or datetime.now(),
            ssid=ssid,
            bssid=bssid,
            channel=channel,
            signal_strength=signal_strength,
            encryption=encryption,
            vendor=vendor,
            is_hidden=is_hidden
        )
        
        self.beacons[bssid] = beacon
        return beacon
    
    def add_client(
        self,
        mac_address: str,
        associated_bssid: Optional[str] = None,
        signal_strength: int = 0,
        timestamp: Optional[datetime] = None
    ) -> WiFiClient:
        """Add or update WiFi client."""
        if mac_address not in self.clients:
            vendor = self._lookup_vendor(mac_address)
            self.clients[mac_address] = WiFiClient(
                mac_address=mac_address,
                associated_bssid=associated_bssid,
                signal_strength=signal_strength,
                vendor=vendor,
                first_seen=timestamp or datetime.now(),
                last_seen=timestamp or datetime.now()
            )
        else:
            client = self.clients[mac_address]
            client.last_seen = timestamp or datetime.now()
            if associated_bssid:
                client.associated_bssid = associated_bssid
            if signal_strength:
                client.signal_strength = signal_strength
        
        return self.clients[mac_address]
    
    def add_probe_request(
        self,
        client_mac: str,
        ssid: str,
        timestamp: Optional[datetime] = None
    ) -> None:
        """Add probe request from client."""
        client = self.add_client(client_mac, timestamp=timestamp)
        if ssid not in client.probe_requests:
            client.probe_requests.append(ssid)
    
    def add_deauth_event(
        self,
        source_mac: str,
        target_mac: str,
        bssid: str,
        reason_code: int,
        timestamp: Optional[datetime] = None,
        is_broadcast: bool = False
    ) -> DeauthEvent:
        """Add deauthentication frame."""
        event = DeauthEvent(
            timestamp=timestamp or datetime.now(),
            source_mac=source_mac,
            target_mac=target_mac,
            bssid=bssid,
            reason_code=reason_code,
            is_broadcast=is_broadcast
        )
        
        self.deauth_events.append(event)
        return event
    
    def add_handshake_frame(
        self,
        bssid: str,
        client_mac: str,
        timestamp: Optional[datetime] = None
    ) -> None:
        """Add WPA2 handshake frame (simplified)."""
        # Find existing handshake or create new
        existing = None
        for hs in self.handshakes:
            if hs.bssid == bssid and hs.client_mac == client_mac:
                if not hs.is_complete:
                    existing = hs
                    break
        
        if existing:
            existing.eapol_frames += 1
            if existing.eapol_frames >= 4:
                existing.is_complete = True
        else:
            self.handshakes.append(WPA2Handshake(
                timestamp=timestamp or datetime.now(),
                bssid=bssid,
                client_mac=client_mac,
                eapol_frames=1,
                is_complete=False
            ))
    
    def add_bluetooth_device(
        self,
        bd_addr: str,
        device_name: Optional[str] = None,
        device_class: Optional[str] = None,
        timestamp: Optional[datetime] = None
    ) -> BluetoothDevice:
        """Add Bluetooth device."""
        if bd_addr not in self.bluetooth_devices:
            manufacturer = self._lookup_vendor(bd_addr)
            self.bluetooth_devices[bd_addr] = BluetoothDevice(
                bd_addr=bd_addr,
                device_name=device_name,
                device_class=device_class,
                manufacturer=manufacturer,
                first_seen=timestamp or datetime.now(),
                last_seen=timestamp or datetime.now()
            )
        else:
            device = self.bluetooth_devices[bd_addr]
            device.last_seen = timestamp or datetime.now()
            if device_name:
                device.device_name = device_name
        
        return self.bluetooth_devices[bd_addr]
    
    def detect_wireless_attacks(self) -> List[Dict[str, Any]]:
        """
        Detect wireless attacks and security issues.
        
        Returns:
            List of detected threats
        """
        threats = []
        
        # 1. Deauth attack detection
        deauth_threats = self._detect_deauth_attack()
        threats.extend(deauth_threats)
        
        # 2. Evil twin / Rogue AP detection
        evil_twin_threats = self._detect_evil_twin()
        threats.extend(evil_twin_threats)
        
        # 3. Weak encryption
        weak_encryption = self._detect_weak_encryption()
        threats.extend(weak_encryption)
        
        # 4. Hidden SSID networks
        hidden_threats = self._detect_hidden_networks()
        threats.extend(hidden_threats)
        
        # 5. Beacon flood
        beacon_floods = self._detect_beacon_flood()
        threats.extend(beacon_floods)
        
        return threats
    
    def _detect_deauth_attack(self) -> List[Dict[str, Any]]:
        """Detect deauthentication attacks (DoS)."""
        threats = []
        
        # Group deauth events by BSSID and time window
        time_window = timedelta(seconds=10)
        bssid_events: Dict[str, List[DeauthEvent]] = {}
        
        for event in self.deauth_events:
            if event.bssid not in bssid_events:
                bssid_events[event.bssid] = []
            bssid_events[event.bssid].append(event)
        
        # Check for excessive deauth frames
        for bssid, events in bssid_events.items():
            if len(events) >= 10:  # 10+ deauth in capture
                # Count broadcast deauths
                broadcast_count = sum(1 for e in events if e.is_broadcast)
                
                threats.append({
                    "threat_type": WirelessThreat.DEAUTH_ATTACK.value,
                    "bssid": bssid,
                    "ssid": self.beacons[bssid].ssid if bssid in self.beacons else "Unknown",
                    "deauth_count": len(events),
                    "broadcast_deauths": broadcast_count,
                    "first_event": events[0].timestamp,
                    "last_event": events[-1].timestamp,
                    "severity": "CRITICAL" if broadcast_count > 5 else "HIGH",
                    "description": f"Deauthentication flood detected ({len(events)} frames)"
                })
        
        return threats
    
    def _detect_evil_twin(self) -> List[Dict[str, Any]]:
        """Detect evil twin / rogue APs."""
        threats = []
        
        # Group beacons by SSID
        ssid_beacons: Dict[str, List[WiFiBeacon]] = {}
        for beacon in self.beacons.values():
            if beacon.ssid not in ssid_beacons:
                ssid_beacons[beacon.ssid] = []
            ssid_beacons[beacon.ssid].append(beacon)
        
        # Check for multiple APs with same SSID
        for ssid, beacons in ssid_beacons.items():
            if len(beacons) > 1:
                # Check if one is in our whitelist
                known_bssids = [b.bssid for b in beacons if b.bssid in self.known_aps]
                unknown_bssids = [b for b in beacons if b.bssid not in self.known_aps]
                
                if known_bssids and unknown_bssids:
                    # Potential evil twin
                    for rogue in unknown_bssids:
                        threats.append({
                            "threat_type": WirelessThreat.EVIL_TWIN.value,
                            "ssid": ssid,
                            "rogue_bssid": rogue.bssid,
                            "legitimate_bssid": known_bssids[0],
                            "channel": rogue.channel,
                            "signal_strength": rogue.signal_strength,
                            "encryption": rogue.encryption.value,
                            "vendor": rogue.vendor,
                            "severity": "CRITICAL",
                            "description": f"Evil twin AP detected for '{ssid}'"
                        })
                elif len(unknown_bssids) > 1:
                    # Multiple unknown APs with same SSID (suspicious)
                    for rogue in unknown_bssids:
                        threats.append({
                            "threat_type": WirelessThreat.ROGUE_AP.value,
                            "ssid": ssid,
                            "bssid": rogue.bssid,
                            "channel": rogue.channel,
                            "signal_strength": rogue.signal_strength,
                            "encryption": rogue.encryption.value,
                            "vendor": rogue.vendor,
                            "severity": "HIGH",
                            "description": f"Multiple APs broadcasting '{ssid}' (possible rogue)"
                        })
        
        return threats
    
    def _detect_weak_encryption(self) -> List[Dict[str, Any]]:
        """Detect weak or no encryption."""
        threats = []
        
        for beacon in self.beacons.values():
            if beacon.encryption in [EncryptionType.OPEN, EncryptionType.WEP]:
                severity = "CRITICAL" if beacon.encryption == EncryptionType.OPEN else "HIGH"
                
                threats.append({
                    "threat_type": WirelessThreat.WEAK_ENCRYPTION.value,
                    "ssid": beacon.ssid,
                    "bssid": beacon.bssid,
                    "encryption": beacon.encryption.value,
                    "channel": beacon.channel,
                    "severity": severity,
                    "description": f"Weak/no encryption: {beacon.encryption.value.upper()}"
                })
        
        return threats
    
    def _detect_hidden_networks(self) -> List[Dict[str, Any]]:
        """Detect hidden SSID networks."""
        threats = []
        
        for beacon in self.beacons.values():
            if beacon.is_hidden:
                threats.append({
                    "threat_type": WirelessThreat.HIDDEN_SSID.value,
                    "ssid": beacon.ssid or "<Hidden>",
                    "bssid": beacon.bssid,
                    "channel": beacon.channel,
                    "encryption": beacon.encryption.value,
                    "severity": "MEDIUM",
                    "description": "Hidden SSID network (security through obscurity)"
                })
        
        return threats
    
    def _detect_beacon_flood(self) -> List[Dict[str, Any]]:
        """Detect beacon flooding attacks."""
        threats = []
        
        # Count beacons on each channel
        channel_beacons: Dict[int, int] = {}
        for beacon in self.beacons.values():
            channel_beacons[beacon.channel] = channel_beacons.get(beacon.channel, 0) + 1
        
        # Check for excessive beacons (potential flood)
        for channel, count in channel_beacons.items():
            if count > 20:  # 20+ APs on one channel
                threats.append({
                    "threat_type": WirelessThreat.BEACON_FLOOD.value,
                    "channel": channel,
                    "beacon_count": count,
                    "severity": "HIGH",
                    "description": f"Beacon flood on channel {channel} ({count} APs)"
                })
        
        return threats
    
    def analyze_client_behavior(self) -> List[Dict[str, Any]]:
        """Analyze client probe behavior for reconnaissance."""
        suspicious_clients = []
        
        for client in self.clients.values():
            # Clients probing many networks may be doing reconnaissance
            if len(client.probe_requests) >= 10:
                suspicious_clients.append({
                    "client_mac": client.mac_address,
                    "vendor": client.vendor,
                    "probe_count": len(client.probe_requests),
                    "networks_probed": client.probe_requests,
                    "first_seen": client.first_seen,
                    "last_seen": client.last_seen,
                    "description": f"Client probing {len(client.probe_requests)} networks (reconnaissance?)"
                })
        
        return suspicious_clients
    
    def get_captured_handshakes(self) -> List[WPA2Handshake]:
        """Get completed WPA2 handshakes."""
        return [hs for hs in self.handshakes if hs.is_complete]
    
    def generate_wireless_report(self) -> str:
        """Generate comprehensive wireless forensics report."""
        lines = []
        lines.append("=" * 80)
        lines.append("WIRELESS NETWORK FORENSICS REPORT")
        lines.append("=" * 80)
        lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")
        
        # Statistics
        lines.append("NETWORK STATISTICS")
        lines.append("-" * 80)
        lines.append(f"Access Points Discovered: {len(self.beacons)}")
        lines.append(f"Clients Detected: {len(self.clients)}")
        lines.append(f"Deauth Events: {len(self.deauth_events)}")
        lines.append(f"Handshakes Captured: {len(self.get_captured_handshakes())}/{len(self.handshakes)}")
        lines.append(f"Bluetooth Devices: {len(self.bluetooth_devices)}")
        lines.append("")
        
        # Access Points
        lines.append("ACCESS POINTS")
        lines.append("-" * 80)
        for beacon in sorted(self.beacons.values(), key=lambda b: b.signal_strength, reverse=True):
            lines.append(f"\nSSID: {beacon.ssid if beacon.ssid else '<Hidden>'}")
            lines.append(f"  BSSID: {beacon.bssid}")
            lines.append(f"  Channel: {beacon.channel}")
            lines.append(f"  Signal: {beacon.signal_strength} dBm")
            lines.append(f"  Encryption: {beacon.encryption.value.upper()}")
            if beacon.vendor:
                lines.append(f"  Vendor: {beacon.vendor}")
            if beacon.is_hidden:
                lines.append(f"  Status: HIDDEN SSID")
        
        lines.append("")
        
        # Threats
        threats = self.detect_wireless_attacks()
        lines.append("SECURITY THREATS")
        lines.append("-" * 80)
        lines.append(f"Total Threats Detected: {len(threats)}")
        
        # Group by severity
        critical = [t for t in threats if t.get('severity') == 'CRITICAL']
        high = [t for t in threats if t.get('severity') == 'HIGH']
        medium = [t for t in threats if t.get('severity') == 'MEDIUM']
        
        if critical:
            lines.append(f"\nCRITICAL ({len(critical)}):")
            for threat in critical:
                lines.append(f"  [{threat['threat_type'].upper()}] {threat['description']}")
                if 'ssid' in threat:
                    lines.append(f"    SSID: {threat['ssid']}")
                if 'bssid' in threat:
                    lines.append(f"    BSSID: {threat['bssid']}")
        
        if high:
            lines.append(f"\nHIGH ({len(high)}):")
            for threat in high:
                lines.append(f"  [{threat['threat_type'].upper()}] {threat['description']}")
        
        if medium:
            lines.append(f"\nMEDIUM ({len(medium)}):")
            for threat in medium:
                lines.append(f"  [{threat['threat_type'].upper()}] {threat['description']}")
        
        lines.append("")
        
        # Client Behavior
        suspicious = self.analyze_client_behavior()
        if suspicious:
            lines.append("SUSPICIOUS CLIENT BEHAVIOR")
            lines.append("-" * 80)
            for client in suspicious:
                lines.append(f"\nClient: {client['client_mac']} ({client['vendor'] or 'Unknown'})")
                lines.append(f"  Probing {client['probe_count']} networks")
                lines.append(f"  Networks: {', '.join(client['networks_probed'][:5])}")
                if len(client['networks_probed']) > 5:
                    lines.append(f"    ... and {len(client['networks_probed']) - 5} more")
            lines.append("")
        
        # Bluetooth Devices
        if self.bluetooth_devices:
            lines.append("BLUETOOTH DEVICES")
            lines.append("-" * 80)
            for device in self.bluetooth_devices.values():
                lines.append(f"\nDevice: {device.device_name or 'Unknown'}")
                lines.append(f"  Address: {device.bd_addr}")
                if device.manufacturer:
                    lines.append(f"  Manufacturer: {device.manufacturer}")
                if device.device_class:
                    lines.append(f"  Class: {device.device_class}")
                lines.append(f"  Discoverable: {device.is_discoverable}")
            lines.append("")
        
        lines.append("=" * 80)
        lines.append("END OF WIRELESS FORENSICS REPORT")
        lines.append("=" * 80)
        
        return "\n".join(lines)


def demo_wireless_analysis():
    """Demonstrate wireless analysis capabilities."""
    print("=" * 80)
    print("WIRELESS ANALYSIS MODULE - DEMONSTRATION")
    print("=" * 80)
    print()
    
    analyzer = WirelessAnalyzer()
    
    # Scenario: Corporate WiFi security assessment
    print("Simulating wireless network environment...")
    print()
    
    # 1. Legitimate corporate AP
    analyzer.add_known_ap("00:11:22:33:44:55", "CorporateWiFi")
    analyzer.add_beacon(
        ssid="CorporateWiFi",
        bssid="00:11:22:33:44:55",
        channel=6,
        signal_strength=-45,
        encryption=EncryptionType.WPA2
    )
    
    # 2. Evil twin AP (same SSID, different BSSID)
    analyzer.add_beacon(
        ssid="CorporateWiFi",
        bssid="AA:BB:CC:DD:EE:FF",
        channel=6,
        signal_strength=-50,
        encryption=EncryptionType.WPA2
    )
    
    # 3. Open guest network (weak encryption)
    analyzer.add_beacon(
        ssid="GuestNetwork",
        bssid="11:22:33:44:55:66",
        channel=11,
        signal_strength=-60,
        encryption=EncryptionType.OPEN
    )
    
    # 4. Hidden network
    analyzer.add_beacon(
        ssid="",
        bssid="22:33:44:55:66:77",
        channel=1,
        signal_strength=-70,
        encryption=EncryptionType.WPA2,
        is_hidden=True
    )
    
    # 5. Legitimate clients
    analyzer.add_client("A4:C3:F0:11:22:33", associated_bssid="00:11:22:33:44:55", signal_strength=-55)
    analyzer.add_probe_request("A4:C3:F0:11:22:33", "CorporateWiFi")
    
    # 6. Suspicious client (probing many networks)
    suspicious_mac = "08:00:27:AA:BB:CC"
    probe_ssids = [
        "CorporateWiFi", "GuestNetwork", "Linksys", "NETGEAR", "TP-Link",
        "ATT-WiFi", "Comcast", "Verizon", "Hotel_WiFi", "Airport_Free",
        "Starbucks", "McDonalds_WiFi", "CoffeeShop"
    ]
    for ssid in probe_ssids:
        analyzer.add_probe_request(suspicious_mac, ssid)
    
    # 7. Deauth attack (targeting corporate AP)
    base_time = datetime.now()
    for i in range(15):
        analyzer.add_deauth_event(
            source_mac="AA:BB:CC:DD:EE:FF",  # Evil twin sending deauths
            target_mac="FF:FF:FF:FF:FF:FF",  # Broadcast
            bssid="00:11:22:33:44:55",
            reason_code=7,
            timestamp=base_time + timedelta(seconds=i),
            is_broadcast=True
        )
    
    # 8. WPA2 handshake capture
    for i in range(4):
        analyzer.add_handshake_frame(
            bssid="00:11:22:33:44:55",
            client_mac="A4:C3:F0:11:22:33",
            timestamp=base_time + timedelta(seconds=i)
        )
    
    # 9. Bluetooth devices
    analyzer.add_bluetooth_device(
        bd_addr="00:1A:2B:33:44:55",
        device_name="iPhone 12",
        device_class="Phone"
    )
    analyzer.add_bluetooth_device(
        bd_addr="A4:C3:F0:66:77:88",
        device_name="MacBook Pro",
        device_class="Computer"
    )
    
    print(f"Created {len(analyzer.beacons)} access points")
    print(f"Tracked {len(analyzer.clients)} clients")
    print(f"Recorded {len(analyzer.deauth_events)} deauth events")
    print(f"Captured {len(analyzer.get_captured_handshakes())} complete handshakes")
    print()
    
    # Analysis
    print("=" * 80)
    print("THREAT DETECTION RESULTS")
    print("=" * 80)
    print()
    
    threats = analyzer.detect_wireless_attacks()
    print(f"Total Threats Detected: {len(threats)}")
    print()
    
    # Group by type
    for threat in threats:
        print(f"[{threat['severity']}] {threat['threat_type'].upper()}")
        print(f"  {threat['description']}")
        if 'ssid' in threat:
            print(f"  SSID: {threat['ssid']}")
        if 'bssid' in threat:
            print(f"  BSSID: {threat['bssid']}")
        if 'deauth_count' in threat:
            print(f"  Deauth Frames: {threat['deauth_count']}")
        if 'rogue_bssid' in threat:
            print(f"  Rogue BSSID: {threat['rogue_bssid']}")
            print(f"  Legitimate BSSID: {threat['legitimate_bssid']}")
        print()
    
    # Client behavior
    print("\nCLIENT BEHAVIOR ANALYSIS")
    print("-" * 80)
    suspicious = analyzer.analyze_client_behavior()
    print(f"Suspicious Clients: {len(suspicious)}")
    for client in suspicious:
        print(f"\n  Client: {client['client_mac']} ({client['vendor'] or 'Unknown'})")
        print(f"  Probing: {client['probe_count']} networks")
        print(f"  Networks: {', '.join(client['networks_probed'][:5])}...")
    
    # Handshakes
    print("\n\nHANDSHAKE CAPTURES")
    print("-" * 80)
    handshakes = analyzer.get_captured_handshakes()
    print(f"Complete Handshakes: {len(handshakes)}")
    for hs in handshakes:
        print(f"\n  BSSID: {hs.bssid}")
        print(f"  Client: {hs.client_mac}")
        print(f"  EAPOL Frames: {hs.eapol_frames}/4")
        print(f"  Status: COMPLETE - Ready for offline cracking")
    
    # Generate Report
    print("\n\n" + "=" * 80)
    print("COMPREHENSIVE WIRELESS REPORT")
    print("=" * 80)
    report = analyzer.generate_wireless_report()
    print(report)
    
    print("\n" + "=" * 80)
    print("DEMONSTRATION COMPLETE")
    print("=" * 80)
    print("\nKey Findings:")
    print("  - Evil twin AP detected (same SSID as legitimate corporate WiFi)")
    print("  - Deauthentication attack in progress (15 broadcast deauths)")
    print("  - Open network with no encryption (critical security risk)")
    print("  - Suspicious client probing 13 different networks (reconnaissance)")
    print("  - 1 complete WPA2 handshake captured (offline attack possible)")


if __name__ == "__main__":
    demo_wireless_analysis()
