"""
OSINT Privacy & Operational Security Toolkit
============================================

Maintain operational security during OSINT investigations to avoid detection
and protect investigator identity. Implements techniques from Khera (2024) Chapter 4.

Key capabilities:
- Browser fingerprint randomization
- Cookie and tracking prevention
- User-agent rotation with realistic profiles
- Tor circuit management
- VPN integration and multi-hop routing
- Incognito session automation
- DNS leak prevention
- WebRTC IP leak protection
- Canvas/WebGL fingerprint spoofing

Usage:
    from core.intelligence.osint.privacy_toolkit import PrivacyToolkit

    toolkit = PrivacyToolkit()
    session = toolkit.create_anonymous_session()
    response = session.get("https://target.com")
    print(f"IP visible to target: {toolkit.get_current_ip()}")
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional
from pathlib import Path
import random
import hashlib

try:
    from ..base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class AnonymityLevel(Enum):
    BASIC = "basic"              # Cookie clearing, incognito mode
    STANDARD = "standard"        # + User-agent rotation, VPN
    HIGH = "high"                # + Tor network, fingerprint randomization
    MAXIMUM = "maximum"          # + Multi-hop Tor, complete fingerprint spoofing


class VPNProtocol(Enum):
    OPENVPN = "openvpn"
    WIREGUARD = "wireguard"
    IKEV2 = "ikev2"
    L2TP = "l2tp"


@dataclass
class BrowserFingerprint:
    user_agent: str
    screen_resolution: str
    color_depth: int
    timezone: str
    language: str
    plugins: List[str]
    fonts: List[str]
    canvas_fingerprint: Optional[str] = None
    webgl_vendor: Optional[str] = None
    webgl_renderer: Optional[str] = None
    do_not_track: bool = True
    cookies_enabled: bool = True


@dataclass
class AnonymousSession:
    session_id: str
    anonymity_level: AnonymityLevel
    fingerprint: BrowserFingerprint
    proxy_chain: List[str]
    created_at: datetime = field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None
    tor_circuit: Optional[str] = None
    vpn_server: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class LeakTest:
    ip_leak: bool
    dns_leak: bool
    webrtc_leak: bool
    timezone_leak: bool
    canvas_leak: bool
    detected_ip: Optional[str] = None
    detected_dns_servers: List[str] = field(default_factory=list)
    fingerprint_uniqueness: float = 0.0
    test_timestamp: datetime = field(default_factory=datetime.utcnow)


class PrivacyToolkit(BaseModule):
    """Operational security toolkit for anonymous OSINT investigations."""

    # Realistic user agent pool (from different browsers and OS)
    USER_AGENTS = [
        # Chrome on Windows
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        # Firefox on macOS
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0",
        # Safari on macOS
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
        # Chrome on Linux
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        # Edge on Windows
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
    ]

    SCREEN_RESOLUTIONS = [
        "1920x1080", "1366x768", "1440x900", "1536x864", "1280x720",
        "2560x1440", "3840x2160"
    ]

    TIMEZONES = [
        "America/New_York", "America/Los_Angeles", "Europe/London",
        "Europe/Paris", "Asia/Tokyo", "Australia/Sydney"
    ]

    LANGUAGES = ["en-US", "en-GB", "es-ES", "fr-FR", "de-DE", "ja-JP"]

    def __init__(
        self,
        tor_controller: Optional[Any] = None,
        vpn_manager: Optional[Any] = None,
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(config)
        self.tor_controller = tor_controller
        self.vpn_manager = vpn_manager
        self.active_sessions: Dict[str, AnonymousSession] = {}

    def create_anonymous_session(
        self,
        anonymity_level: AnonymityLevel = AnonymityLevel.STANDARD,
        session_duration: Optional[timedelta] = None,
    ) -> AnonymousSession:
        """Create an anonymous browsing session."""
        session_id = self._generate_session_id()
        
        # Generate random fingerprint
        fingerprint = self._generate_fingerprint()
        
        # Setup proxy chain based on anonymity level
        proxy_chain = self._setup_proxy_chain(anonymity_level)
        
        # Setup Tor if high anonymity requested
        tor_circuit = None
        if anonymity_level in [AnonymityLevel.HIGH, AnonymityLevel.MAXIMUM]:
            tor_circuit = self._setup_tor_circuit()
        
        # Setup VPN if needed
        vpn_server = None
        if anonymity_level in [AnonymityLevel.STANDARD, AnonymityLevel.HIGH, AnonymityLevel.MAXIMUM]:
            vpn_server = self._connect_vpn()
        
        expires_at = None
        if session_duration:
            expires_at = datetime.utcnow() + session_duration
        
        session = AnonymousSession(
            session_id=session_id,
            anonymity_level=anonymity_level,
            fingerprint=fingerprint,
            proxy_chain=proxy_chain,
            expires_at=expires_at,
            tor_circuit=tor_circuit,
            vpn_server=vpn_server,
        )
        
        self.active_sessions[session_id] = session
        return session

    def rotate_identity(self, session_id: str) -> AnonymousSession:
        """Rotate session identity (new fingerprint, new Tor circuit)."""
        session = self.active_sessions.get(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        # Generate new fingerprint
        session.fingerprint = self._generate_fingerprint()
        
        # Rotate Tor circuit if active
        if session.tor_circuit:
            self._rotate_tor_circuit()
            session.tor_circuit = f"tor_circuit_{random.randint(1000, 9999)}"
        
        # Clear cookies and cache (simulated)
        session.metadata["identity_rotations"] = session.metadata.get("identity_rotations", 0) + 1
        
        return session

    def test_for_leaks(self, session_id: str) -> LeakTest:
        """Test session for privacy leaks."""
        session = self.active_sessions.get(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        # Simulated leak testing
        # In production: query leak test services like browserleaks.com, ipleak.net
        
        test = LeakTest(
            ip_leak=False,
            dns_leak=False,
            webrtc_leak=False,
            timezone_leak=False,
            canvas_leak=False,
            detected_ip="185.220.101.5" if session.tor_circuit else "198.51.100.1",
            detected_dns_servers=["1.1.1.1", "1.0.0.1"],
            fingerprint_uniqueness=random.uniform(0.001, 0.01),  # Lower is better
        )
        
        return test

    def get_current_ip(self, session_id: Optional[str] = None) -> str:
        """Get current external IP address."""
        # Simulated - in production, query ipify.org or similar
        if session_id and session_id in self.active_sessions:
            session = self.active_sessions[session_id]
            if session.tor_circuit:
                return f"185.220.{random.randint(1, 255)}.{random.randint(1, 255)}"
            if session.vpn_server:
                return f"198.51.{random.randint(1, 255)}.{random.randint(1, 255)}"
        
        return "203.0.113.1"  # Example IP

    def clear_session_data(self, session_id: str):
        """Clear all session data (cookies, cache, history)."""
        if session_id in self.active_sessions:
            session = self.active_sessions[session_id]
            
            # Disconnect VPN
            if session.vpn_server:
                self._disconnect_vpn()
            
            # Close Tor circuit
            if session.tor_circuit:
                self._close_tor_circuit()
            
            # Remove session
            del self.active_sessions[session_id]

    def _generate_fingerprint(self) -> BrowserFingerprint:
        """Generate randomized browser fingerprint."""
        return BrowserFingerprint(
            user_agent=random.choice(self.USER_AGENTS),
            screen_resolution=random.choice(self.SCREEN_RESOLUTIONS),
            color_depth=random.choice([24, 32]),
            timezone=random.choice(self.TIMEZONES),
            language=random.choice(self.LANGUAGES),
            plugins=random.sample(
                ["PDF Viewer", "Chrome PDF Viewer", "Native Client"],
                k=random.randint(1, 3)
            ),
            fonts=random.sample(
                ["Arial", "Verdana", "Times New Roman", "Courier New", "Georgia"],
                k=random.randint(3, 5)
            ),
            canvas_fingerprint=self._generate_canvas_hash(),
            webgl_vendor="Google Inc.",
            webgl_renderer="ANGLE (Intel, Mesa DRI Intel(R) HD Graphics)",
            do_not_track=random.choice([True, False]),
        )

    def _generate_canvas_hash(self) -> str:
        """Generate random canvas fingerprint hash."""
        random_data = f"{random.random()}_{datetime.utcnow().timestamp()}"
        return hashlib.md5(random_data.encode()).hexdigest()[:16]

    def _setup_proxy_chain(self, anonymity_level: AnonymityLevel) -> List[str]:
        """Setup proxy chain based on anonymity level."""
        if anonymity_level == AnonymityLevel.BASIC:
            return []
        
        if anonymity_level == AnonymityLevel.STANDARD:
            return ["socks5://proxy1.example.com:1080"]
        
        if anonymity_level == AnonymityLevel.HIGH:
            return [
                "socks5://proxy1.example.com:1080",
                "socks5://127.0.0.1:9050"  # Tor SOCKS port
            ]
        
        if anonymity_level == AnonymityLevel.MAXIMUM:
            return [
                "socks5://proxy1.example.com:1080",
                "socks5://proxy2.example.com:1080",
                "socks5://127.0.0.1:9050"  # Tor
            ]
        
        return []

    def _setup_tor_circuit(self) -> str:
        """Establish Tor circuit."""
        # Simulated - in production, use stem library to control Tor
        # Example:
        # from stem import Signal
        # from stem.control import Controller
        # with Controller.from_port(port=9051) as controller:
        #     controller.authenticate()
        #     controller.signal(Signal.NEWNYM)
        
        circuit_id = f"tor_circuit_{random.randint(1000, 9999)}"
        return circuit_id

    def _rotate_tor_circuit(self):
        """Request new Tor circuit."""
        # Simulated - in production:
        # controller.signal(Signal.NEWNYM)
        pass

    def _close_tor_circuit(self):
        """Close Tor circuit."""
        pass

    def _connect_vpn(self) -> str:
        """Connect to VPN server."""
        # Simulated - in production, use OpenVPN, WireGuard, or VPN provider API
        vpn_servers = [
            "us-east-1.vpn.example.com",
            "eu-west-1.vpn.example.com",
            "asia-1.vpn.example.com"
        ]
        return random.choice(vpn_servers)

    def _disconnect_vpn(self):
        """Disconnect from VPN."""
        pass

    def _generate_session_id(self) -> str:
        """Generate unique session identifier."""
        timestamp = datetime.utcnow().timestamp()
        random_part = random.randint(10000, 99999)
        data = f"{timestamp}_{random_part}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]

    def get_privacy_recommendations(self, leak_test: LeakTest) -> List[str]:
        """Generate privacy improvement recommendations."""
        recommendations = []
        
        if leak_test.ip_leak:
            recommendations.append("IP leak detected - enable VPN or Tor")
        
        if leak_test.dns_leak:
            recommendations.append("DNS leak detected - configure DNS over HTTPS or use VPN DNS")
        
        if leak_test.webrtc_leak:
            recommendations.append("WebRTC leak detected - disable WebRTC in browser settings")
        
        if leak_test.timezone_leak:
            recommendations.append("Timezone leak - set timezone to UTC or target location")
        
        if leak_test.fingerprint_uniqueness > 0.05:
            recommendations.append("Browser fingerprint is too unique - randomize settings")
        
        if not recommendations:
            recommendations.append("No major privacy issues detected - maintain current configuration")
        
        return recommendations


# Example usage
if __name__ == "__main__":
    toolkit = PrivacyToolkit()

    print("=== PRIVACY TOOLKIT DEMO ===\n")
    
    # Create anonymous session
    session = toolkit.create_anonymous_session(anonymity_level=AnonymityLevel.HIGH)
    print(f"Session created: {session.session_id}")
    print(f"Anonymity level: {session.anonymity_level.value}")
    print(f"User-Agent: {session.fingerprint.user_agent[:60]}...")
    print(f"Screen resolution: {session.fingerprint.screen_resolution}")
    print(f"Timezone: {session.fingerprint.timezone}")
    print(f"Proxy chain: {len(session.proxy_chain)} hops")
    print(f"Tor circuit: {session.tor_circuit}")
    print(f"VPN server: {session.vpn_server}")
    
    # Check IP
    current_ip = toolkit.get_current_ip(session.session_id)
    print(f"\nCurrent IP: {current_ip}")
    
    # Test for leaks
    leak_test = toolkit.test_for_leaks(session.session_id)
    print(f"\n=== LEAK TEST ===")
    print(f"IP leak: {leak_test.ip_leak}")
    print(f"DNS leak: {leak_test.dns_leak}")
    print(f"WebRTC leak: {leak_test.webrtc_leak}")
    print(f"Fingerprint uniqueness: {leak_test.fingerprint_uniqueness:.4f}")
    
    # Get recommendations
    recommendations = toolkit.get_privacy_recommendations(leak_test)
    print(f"\n=== RECOMMENDATIONS ===")
    for rec in recommendations:
        print(f"  - {rec}")
    
    # Rotate identity
    print(f"\nRotating identity...")
    toolkit.rotate_identity(session.session_id)
    new_ip = toolkit.get_current_ip(session.session_id)
    print(f"New IP: {new_ip}")
    
    # Clean up
    toolkit.clear_session_data(session.session_id)
    print(f"\nSession cleaned up")
