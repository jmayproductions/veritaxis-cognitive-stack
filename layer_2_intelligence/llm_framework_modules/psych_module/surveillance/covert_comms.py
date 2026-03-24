"""
Covert Communications - Dead drops, burner management, and secure channels.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum
from datetime import datetime, timedelta
import hashlib
import random
import string

from ..core.base import PsychModel


class DropType(Enum):
    DIGITAL = "digital"
    PHYSICAL = "physical"
    HYBRID = "hybrid"


class ChannelSecurity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    MAXIMUM = "maximum"


@dataclass
class DeadDropConfig:
    """Configuration for a dead drop."""
    drop_id: str
    drop_type: DropType
    location: str  # Physical or digital location
    access_protocol: str
    time_lock_hours: Optional[int] = None
    self_destruct: bool = False
    max_retrievals: int = 1
    current_retrievals: int = 0
    created: datetime = field(default_factory=datetime.now)
    expires: Optional[datetime] = None


class DigitalDeadDrop(PsychModel):
    """
    Digital Dead Drop System
    Manages time-locked PDFs, vanishing links, and secure digital exchanges.
    """
    
    def __init__(self):
        super().__init__()
        self.drops: Dict[str, DeadDropConfig] = {}
        self.access_log: List[Dict] = []
        
        self.drop_protocols = {
            "time_locked_pdf": {
                "security": ChannelSecurity.HIGH,
                "features": ["encryption", "time_lock", "watermark"],
                "lifespan_hours": 72
            },
            "vanishing_link": {
                "security": ChannelSecurity.MEDIUM,
                "features": ["single_access", "auto_delete"],
                "lifespan_hours": 24
            },
            "steganographic": {
                "security": ChannelSecurity.MAXIMUM,
                "features": ["hidden_payload", "cover_image", "plausible_deniability"],
                "lifespan_hours": 168
            },
            "encrypted_paste": {
                "security": ChannelSecurity.MEDIUM,
                "features": ["encryption", "expiry"],
                "lifespan_hours": 48
            }
        }
    
    def create_drop(
        self,
        protocol: str,
        payload: str,
        time_lock_hours: int = 0,
        max_retrievals: int = 1,
        self_destruct: bool = True
    ) -> Dict:
        """Create a new digital dead drop."""
        if protocol not in self.drop_protocols:
            protocol = "encrypted_paste"
        
        config = self.drop_protocols[protocol]
        
        # Generate drop ID
        drop_id = self._generate_drop_id()
        
        # Calculate expiry
        expires = datetime.now() + timedelta(hours=config["lifespan_hours"])
        
        drop = DeadDropConfig(
            drop_id=drop_id,
            drop_type=DropType.DIGITAL,
            location=f"secure://{drop_id}",
            access_protocol=protocol,
            time_lock_hours=time_lock_hours,
            self_destruct=self_destruct,
            max_retrievals=max_retrievals,
            expires=expires
        )
        
        self.drops[drop_id] = drop
        
        return {
            "drop_id": drop_id,
            "protocol": protocol,
            "security_level": config["security"].value,
            "features": config["features"],
            "expires": expires.isoformat(),
            "access_url": drop.location,
            "time_lock_until": (datetime.now() + timedelta(hours=time_lock_hours)).isoformat() if time_lock_hours > 0 else None
        }
    
    def _generate_drop_id(self) -> str:
        """Generate unique drop ID."""
        chars = string.ascii_lowercase + string.digits
        return ''.join(random.choices(chars, k=16))
    
    def retrieve(self, drop_id: str, auth_token: str = "") -> Dict:
        """Attempt to retrieve drop contents."""
        if drop_id not in self.drops:
            return {"error": "Drop not found", "status": "failed"}
        
        drop = self.drops[drop_id]
        
        # Check if expired
        if drop.expires and datetime.now() > drop.expires:
            del self.drops[drop_id]
            return {"error": "Drop expired", "status": "expired"}
        
        # Check time lock
        if drop.time_lock_hours:
            unlock_time = drop.created + timedelta(hours=drop.time_lock_hours)
            if datetime.now() < unlock_time:
                return {
                    "error": "Drop time-locked",
                    "status": "locked",
                    "unlocks_at": unlock_time.isoformat()
                }
        
        # Check retrieval limit
        if drop.current_retrievals >= drop.max_retrievals:
            if drop.self_destruct:
                del self.drops[drop_id]
            return {"error": "Retrieval limit exceeded", "status": "exhausted"}
        
        # Log access
        drop.current_retrievals += 1
        self.access_log.append({
            "drop_id": drop_id,
            "timestamp": datetime.now().isoformat(),
            "retrieval_number": drop.current_retrievals
        })
        
        # Self-destruct if at limit
        should_destroy = drop.self_destruct and drop.current_retrievals >= drop.max_retrievals
        
        result = {
            "status": "success",
            "drop_id": drop_id,
            "retrieval_number": drop.current_retrievals,
            "remaining_retrievals": drop.max_retrievals - drop.current_retrievals,
            "self_destructed": should_destroy
        }
        
        if should_destroy:
            del self.drops[drop_id]
        
        return result
    
    def check_status(self, drop_id: str) -> Dict:
        """Check drop status without retrieving."""
        if drop_id not in self.drops:
            return {"status": "not_found"}
        
        drop = self.drops[drop_id]
        
        # Time lock status
        time_locked = False
        if drop.time_lock_hours:
            unlock_time = drop.created + timedelta(hours=drop.time_lock_hours)
            time_locked = datetime.now() < unlock_time
        
        return {
            "drop_id": drop_id,
            "status": "active",
            "protocol": drop.access_protocol,
            "time_locked": time_locked,
            "retrievals_remaining": drop.max_retrievals - drop.current_retrievals,
            "expires": drop.expires.isoformat() if drop.expires else None
        }
    
    def analyze(self, data: Dict) -> Dict:
        if data.get("create"):
            return self.create_drop(
                data.get("protocol", "encrypted_paste"),
                data.get("payload", ""),
                data.get("time_lock", 0),
                data.get("max_retrievals", 1)
            )
        elif data.get("retrieve"):
            return self.retrieve(data["drop_id"])
        return {
            "active_drops": len(self.drops),
            "total_retrievals": len(self.access_log)
        }


class BurnerManager(PsychModel):
    """
    Burner Device/SIM Management System
    Tracks burner phones, SIMs, rotation schedules, and disposal protocols.
    """
    
    def __init__(self):
        super().__init__()
        self.burners: Dict[str, Dict] = {}
        self.rotation_schedule: List[Dict] = []
        
        self.disposal_methods = {
            "physical_destruction": {"security": 0.95, "complexity": "high"},
            "factory_reset_donate": {"security": 0.6, "complexity": "low"},
            "secure_wipe_resell": {"security": 0.75, "complexity": "medium"},
            "deep_water": {"security": 0.98, "complexity": "medium"}
        }
    
    def register_burner(
        self,
        burner_id: str,
        device_type: str,
        acquisition_method: str,
        max_usage_days: int = 30
    ) -> Dict:
        """Register a new burner device."""
        self.burners[burner_id] = {
            "device_type": device_type,
            "acquisition_method": acquisition_method,
            "activated": datetime.now().isoformat(),
            "max_usage_days": max_usage_days,
            "usage_count": 0,
            "contacts_made": [],
            "status": "active",
            "rotation_due": (datetime.now() + timedelta(days=max_usage_days)).isoformat()
        }
        
        return {
            "burner_id": burner_id,
            "registered": True,
            "rotation_due": self.burners[burner_id]["rotation_due"]
        }
    
    def log_usage(
        self,
        burner_id: str,
        contact_id: str,
        usage_type: str
    ) -> Dict:
        """Log burner usage."""
        if burner_id not in self.burners:
            return {"error": "Burner not found"}
        
        burner = self.burners[burner_id]
        burner["usage_count"] += 1
        
        if contact_id not in burner["contacts_made"]:
            burner["contacts_made"].append(contact_id)
        
        # Check if pattern risk is increasing
        pattern_risk = min(1.0, burner["usage_count"] / 50 + len(burner["contacts_made"]) / 10)
        
        return {
            "burner_id": burner_id,
            "usage_logged": True,
            "total_uses": burner["usage_count"],
            "unique_contacts": len(burner["contacts_made"]),
            "pattern_risk": pattern_risk,
            "rotation_warning": pattern_risk > 0.6
        }
    
    def check_rotation_due(self) -> List[Dict]:
        """Check which burners are due for rotation."""
        due = []
        now = datetime.now()
        
        for burner_id, burner in self.burners.items():
            if burner["status"] != "active":
                continue
            
            rotation_date = datetime.fromisoformat(burner["rotation_due"])
            days_until = (rotation_date - now).days
            
            if days_until <= 3:
                due.append({
                    "burner_id": burner_id,
                    "days_until_rotation": days_until,
                    "urgency": "immediate" if days_until <= 0 else "soon"
                })
        
        return due
    
    def rotate_burner(
        self,
        old_burner_id: str,
        disposal_method: str,
        new_burner_id: Optional[str] = None
    ) -> Dict:
        """Rotate out a burner device."""
        if old_burner_id not in self.burners:
            return {"error": "Burner not found"}
        
        if disposal_method not in self.disposal_methods:
            disposal_method = "physical_destruction"
        
        old_burner = self.burners[old_burner_id]
        old_burner["status"] = "disposed"
        old_burner["disposal_method"] = disposal_method
        old_burner["disposed_at"] = datetime.now().isoformat()
        
        result = {
            "old_burner_id": old_burner_id,
            "disposal_method": disposal_method,
            "disposal_security": self.disposal_methods[disposal_method]["security"],
            "contacts_to_notify": old_burner["contacts_made"]
        }
        
        if new_burner_id:
            self.register_burner(
                new_burner_id,
                old_burner["device_type"],
                old_burner["acquisition_method"],
                old_burner["max_usage_days"]
            )
            result["new_burner_id"] = new_burner_id
        
        return result
    
    def analyze(self, data: Dict) -> Dict:
        if data.get("check_rotation"):
            return {"due_for_rotation": self.check_rotation_due()}
        return {
            "total_burners": len(self.burners),
            "active": len([b for b in self.burners.values() if b["status"] == "active"]),
            "disposed": len([b for b in self.burners.values() if b["status"] == "disposed"])
        }


class CovertChannelSelector(PsychModel):
    """
    Selects optimal covert communication channel based on threat model.
    """
    
    def __init__(self):
        super().__init__()
        self.channels = {
            "encrypted_messenger": {
                "security": 0.85,
                "convenience": 0.9,
                "deniability": 0.3,
                "latency": "instant",
                "metadata_exposure": 0.6
            },
            "steganography": {
                "security": 0.9,
                "convenience": 0.3,
                "deniability": 0.95,
                "latency": "hours",
                "metadata_exposure": 0.1
            },
            "dead_drop_digital": {
                "security": 0.8,
                "convenience": 0.5,
                "deniability": 0.7,
                "latency": "variable",
                "metadata_exposure": 0.3
            },
            "physical_dead_drop": {
                "security": 0.95,
                "convenience": 0.2,
                "deniability": 0.9,
                "latency": "days",
                "metadata_exposure": 0.05
            },
            "burner_voice": {
                "security": 0.6,
                "convenience": 0.85,
                "deniability": 0.4,
                "latency": "instant",
                "metadata_exposure": 0.7
            },
            "one_time_pad": {
                "security": 1.0,
                "convenience": 0.1,
                "deniability": 0.5,
                "latency": "variable",
                "metadata_exposure": 0.2
            }
        }
    
    def select_channel(
        self,
        security_requirement: float,
        urgency: str,
        deniability_requirement: float,
        metadata_concern: float
    ) -> Dict:
        """Select optimal channel based on requirements."""
        urgency_map = {"immediate": 0.0, "hours": 0.3, "day": 0.6, "days": 1.0}
        max_latency = urgency_map.get(urgency, 0.5)
        
        latency_scores = {"instant": 0.0, "hours": 0.3, "variable": 0.5, "days": 1.0}
        
        candidates = []
        
        for name, config in self.channels.items():
            # Filter by latency
            channel_latency = latency_scores.get(config["latency"], 0.5)
            if channel_latency > max_latency + 0.1:
                continue
            
            # Score remaining
            score = (
                (1.0 if config["security"] >= security_requirement else config["security"] / security_requirement) * 0.3 +
                config["convenience"] * 0.2 +
                (1.0 if config["deniability"] >= deniability_requirement else config["deniability"] / max(0.1, deniability_requirement)) * 0.25 +
                (1.0 - config["metadata_exposure"]) * metadata_concern * 0.25
            )
            
            candidates.append({
                "channel": name,
                "score": score,
                "security": config["security"],
                "deniability": config["deniability"],
                "latency": config["latency"]
            })
        
        if not candidates:
            return {"error": "No channel meets requirements"}
        
        candidates.sort(key=lambda x: x["score"], reverse=True)
        
        return {
            "recommended": candidates[0]["channel"],
            "score": candidates[0]["score"],
            "alternatives": [c["channel"] for c in candidates[1:3]],
            "analysis": candidates[0]
        }
    
    def analyze(self, data: Dict) -> Dict:
        return self.select_channel(
            data.get("security", 0.7),
            data.get("urgency", "hours"),
            data.get("deniability", 0.5),
            data.get("metadata_concern", 0.5)
        )


class SignalProtocol(PsychModel):
    """
    Pre-arranged signal protocols for covert communication.
    """
    
    def __init__(self):
        super().__init__()
        self.protocols: Dict[str, Dict] = {}
        
        self.signal_types = {
            "all_clear": "Confirms safety, proceed as planned",
            "abort": "Cancel operation immediately",
            "emergency": "Immediate extraction needed",
            "delay": "Postpone by agreed interval",
            "compromised": "Assume surveillance, go dark",
            "acknowledge": "Message received, understood",
            "request_contact": "Need to establish contact"
        }
    
    def register_protocol(
        self,
        protocol_id: str,
        signals: Dict[str, str],
        channel: str,
        backup_channel: str
    ) -> Dict:
        """Register signal protocol."""
        self.protocols[protocol_id] = {
            "signals": signals,
            "channel": channel,
            "backup_channel": backup_channel,
            "created": datetime.now().isoformat(),
            "last_used": None
        }
        
        return {
            "protocol_id": protocol_id,
            "registered": True,
            "signal_count": len(signals)
        }
    
    def send_signal(
        self,
        protocol_id: str,
        signal_type: str
    ) -> Dict:
        """Generate signal according to protocol."""
        if protocol_id not in self.protocols:
            return {"error": "Protocol not found"}
        
        protocol = self.protocols[protocol_id]
        
        if signal_type not in protocol["signals"]:
            return {"error": f"Signal type '{signal_type}' not in protocol"}
        
        protocol["last_used"] = datetime.now().isoformat()
        
        return {
            "protocol_id": protocol_id,
            "signal_type": signal_type,
            "signal_content": protocol["signals"][signal_type],
            "channel": protocol["channel"],
            "meaning": self.signal_types.get(signal_type, "Custom signal")
        }
    
    def decode_signal(
        self,
        protocol_id: str,
        received_signal: str
    ) -> Dict:
        """Decode received signal according to protocol."""
        if protocol_id not in self.protocols:
            return {"error": "Protocol not found"}
        
        protocol = self.protocols[protocol_id]
        
        # Find matching signal
        for signal_type, signal_content in protocol["signals"].items():
            if signal_content == received_signal:
                return {
                    "decoded": True,
                    "signal_type": signal_type,
                    "meaning": self.signal_types.get(signal_type, "Custom signal"),
                    "action_required": self._required_action(signal_type)
                }
        
        return {"decoded": False, "warning": "Signal not recognized in protocol"}
    
    def _required_action(self, signal_type: str) -> str:
        """Get required action for signal type."""
        actions = {
            "all_clear": "Continue operation",
            "abort": "Cease all activity, secure materials",
            "emergency": "Execute extraction plan",
            "delay": "Hold position, await next window",
            "compromised": "Go dark, use backup protocols",
            "acknowledge": "None - informational",
            "request_contact": "Initiate secure contact procedure"
        }
        return actions.get(signal_type, "Follow protocol instructions")
    
    def analyze(self, data: Dict) -> Dict:
        if data.get("send"):
            return self.send_signal(data["protocol_id"], data["signal_type"])
        elif data.get("decode"):
            return self.decode_signal(data["protocol_id"], data["received"])
        return {"registered_protocols": list(self.protocols.keys())}
