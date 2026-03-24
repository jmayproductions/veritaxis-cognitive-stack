# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Mesh Security
# ═══════════════════════════════════════════════════════════════════════════════

"""
Mesh network security.

Handles security for mesh communications.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import hashlib
import secrets


class SecurityLevel(Enum):
    """Security levels."""
    NONE = "none"
    SIGNED = "signed"
    ENCRYPTED = "encrypted"
    FULL = "full"


class ThreatType(Enum):
    """Threat types."""
    REPLAY = "replay"
    SPOOFING = "spoofing"
    MITM = "mitm"
    DOS = "dos"
    SYBIL = "sybil"


@dataclass
class SecurityContext:
    """Security context for communication."""
    level: SecurityLevel
    session_key: Optional[str] = None
    nonce: Optional[str] = None
    expires_at: Optional[datetime] = None


@dataclass
class ThreatEvent:
    """Detected threat event."""
    id: str
    threat_type: ThreatType
    source: str
    details: Dict[str, Any]
    detected_at: datetime = field(default_factory=datetime.now)


class MeshSecurity:
    """
    Mesh security manager.
    
    Handles security for mesh network.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._security_level = SecurityLevel.SIGNED
        self._session_keys: Dict[str, str] = {}
        self._nonce_cache: Set[str] = set()
        self._threats: List[ThreatEvent] = []
        self._blacklist: Set[str] = set()
        
        # Security settings
        self._nonce_expiry_seconds = 300
        self._max_threats_per_node = 5
        
        # Rate limiting
        self._rate_limits: Dict[str, List[datetime]] = {}
        self._rate_limit_window = 60
        self._rate_limit_max = 100
        
        # Statistics
        self._stats = {
            "messages_signed": 0,
            "messages_verified": 0,
            "threats_detected": 0,
            "messages_blocked": 0,
        }
    
    def set_security_level(self, level: SecurityLevel) -> None:
        """Set security level."""
        self._security_level = level
    
    def create_session(
        self,
        peer: str,
    ) -> SecurityContext:
        """Create security session with peer."""
        session_key = secrets.token_hex(32)
        nonce = secrets.token_hex(16)
        
        self._session_keys[peer] = session_key
        
        return SecurityContext(
            level=self._security_level,
            session_key=session_key,
            nonce=nonce,
            expires_at=datetime.now() + timedelta(hours=1),
        )
    
    def sign_message(
        self,
        message: Dict[str, Any],
        private_key: Optional[str] = None,
    ) -> str:
        """Sign message."""
        import json
        
        data = json.dumps(message, sort_keys=True)
        signature = hashlib.sha256(
            (data + (private_key or self._node_id)).encode()
        ).hexdigest()
        
        self._stats["messages_signed"] += 1
        
        return signature
    
    def verify_signature(
        self,
        message: Dict[str, Any],
        signature: str,
        sender: str,
    ) -> bool:
        """Verify message signature."""
        import json
        
        data = json.dumps(message, sort_keys=True)
        expected = hashlib.sha256((data + sender).encode()).hexdigest()
        
        self._stats["messages_verified"] += 1
        
        return signature == expected
    
    def check_nonce(
        self,
        nonce: str,
    ) -> bool:
        """Check if nonce is valid (not replayed)."""
        if nonce in self._nonce_cache:
            self._record_threat(
                ThreatType.REPLAY,
                "unknown",
                {"nonce": nonce},
            )
            return False
        
        self._nonce_cache.add(nonce)
        return True
    
    def generate_nonce(self) -> str:
        """Generate new nonce."""
        nonce = secrets.token_hex(16)
        self._nonce_cache.add(nonce)
        return nonce
    
    def is_blacklisted(self, node_id: str) -> bool:
        """Check if node is blacklisted."""
        return node_id in self._blacklist
    
    def blacklist(
        self,
        node_id: str,
        reason: str,
    ) -> Dict[str, Any]:
        """Blacklist a node."""
        self._blacklist.add(node_id)
        
        return {
            "blacklisted": True,
            "node_id": node_id,
            "reason": reason,
        }
    
    def unblacklist(self, node_id: str) -> Dict[str, Any]:
        """Remove node from blacklist."""
        if node_id in self._blacklist:
            self._blacklist.remove(node_id)
            return {"unblacklisted": True}
        return {"unblacklisted": False}
    
    def check_rate_limit(
        self,
        node_id: str,
    ) -> bool:
        """Check rate limit for node."""
        now = datetime.now()
        cutoff = now - timedelta(seconds=self._rate_limit_window)
        
        if node_id not in self._rate_limits:
            self._rate_limits[node_id] = []
        
        # Clean old entries
        self._rate_limits[node_id] = [
            t for t in self._rate_limits[node_id]
            if t > cutoff
        ]
        
        if len(self._rate_limits[node_id]) >= self._rate_limit_max:
            self._record_threat(
                ThreatType.DOS,
                node_id,
                {"rate": len(self._rate_limits[node_id])},
            )
            return False
        
        self._rate_limits[node_id].append(now)
        return True
    
    def _record_threat(
        self,
        threat_type: ThreatType,
        source: str,
        details: Dict[str, Any],
    ) -> ThreatEvent:
        """Record detected threat."""
        event = ThreatEvent(
            id=f"THREAT-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            threat_type=threat_type,
            source=source,
            details=details,
        )
        
        self._threats.append(event)
        self._stats["threats_detected"] += 1
        
        # Auto-blacklist on too many threats
        source_threats = [t for t in self._threats if t.source == source]
        if len(source_threats) >= self._max_threats_per_node:
            self.blacklist(source, f"excessive_{threat_type.value}")
        
        return event
    
    def validate_message(
        self,
        message: Dict[str, Any],
        sender: str,
    ) -> Dict[str, Any]:
        """Validate incoming message."""
        # Check blacklist
        if self.is_blacklisted(sender):
            self._stats["messages_blocked"] += 1
            return {"valid": False, "reason": "blacklisted"}
        
        # Check rate limit
        if not self.check_rate_limit(sender):
            self._stats["messages_blocked"] += 1
            return {"valid": False, "reason": "rate_limited"}
        
        return {"valid": True}
    
    def get_threats(
        self,
        threat_type: Optional[ThreatType] = None,
        limit: int = 100,
    ) -> List[ThreatEvent]:
        """Get threat events."""
        threats = self._threats
        
        if threat_type:
            threats = [t for t in threats if t.threat_type == threat_type]
        
        return threats[-limit:]
    
    def cleanup(self) -> Dict[str, Any]:
        """Clean up old data."""
        # Clean nonce cache (simplified)
        old_size = len(self._nonce_cache)
        self._nonce_cache.clear()
        
        return {
            "nonces_cleared": old_size,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get security statistics."""
        return {
            "node_id": self._node_id,
            "security_level": self._security_level.value,
            "blacklisted_nodes": len(self._blacklist),
            "active_sessions": len(self._session_keys),
            **self._stats,
        }
