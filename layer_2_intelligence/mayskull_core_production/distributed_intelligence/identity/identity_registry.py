# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Identity Registry
# ═══════════════════════════════════════════════════════════════════════════════

"""
Identity registry.

Distributed registry for identity resolution.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Set


@dataclass
class RegistryEntry:
    """Identity registry entry."""
    identity_id: str
    public_key: str
    endpoints: List[str]
    capabilities: Set[str]
    federation_id: Optional[str] = None
    registered_at: datetime = field(default_factory=datetime.now)
    last_seen: datetime = field(default_factory=datetime.now)


class IdentityRegistry:
    """
    Identity registry.
    
    Distributed identity resolution.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._entries: Dict[str, RegistryEntry] = {}
        
        # Indexes
        self._by_key: Dict[str, str] = {}
        self._by_federation: Dict[str, Set[str]] = {}
        self._by_capability: Dict[str, Set[str]] = {}
        
        # Statistics
        self._stats = {
            "registrations": 0,
            "lookups": 0,
            "updates": 0,
        }
    
    def register(
        self,
        identity_id: str,
        public_key: str,
        endpoints: List[str],
        capabilities: Optional[Set[str]] = None,
        federation_id: Optional[str] = None,
    ) -> RegistryEntry:
        """Register identity."""
        entry = RegistryEntry(
            identity_id=identity_id,
            public_key=public_key,
            endpoints=endpoints,
            capabilities=capabilities or set(),
            federation_id=federation_id,
        )
        
        self._entries[identity_id] = entry
        
        # Update indexes
        self._by_key[public_key] = identity_id
        
        if federation_id:
            if federation_id not in self._by_federation:
                self._by_federation[federation_id] = set()
            self._by_federation[federation_id].add(identity_id)
        
        for cap in entry.capabilities:
            if cap not in self._by_capability:
                self._by_capability[cap] = set()
            self._by_capability[cap].add(identity_id)
        
        self._stats["registrations"] += 1
        
        return entry
    
    def lookup(
        self,
        identity_id: str,
    ) -> Optional[RegistryEntry]:
        """Lookup identity by ID."""
        self._stats["lookups"] += 1
        return self._entries.get(identity_id)
    
    def lookup_by_key(
        self,
        public_key: str,
    ) -> Optional[RegistryEntry]:
        """Lookup identity by public key."""
        self._stats["lookups"] += 1
        
        identity_id = self._by_key.get(public_key)
        if identity_id:
            return self._entries.get(identity_id)
        return None
    
    def lookup_by_federation(
        self,
        federation_id: str,
    ) -> List[RegistryEntry]:
        """Lookup identities in federation."""
        self._stats["lookups"] += 1
        
        identity_ids = self._by_federation.get(federation_id, set())
        return [self._entries[id] for id in identity_ids if id in self._entries]
    
    def lookup_by_capability(
        self,
        capability: str,
    ) -> List[RegistryEntry]:
        """Lookup identities with capability."""
        self._stats["lookups"] += 1
        
        identity_ids = self._by_capability.get(capability, set())
        return [self._entries[id] for id in identity_ids if id in self._entries]
    
    def update_endpoints(
        self,
        identity_id: str,
        endpoints: List[str],
    ) -> Dict[str, Any]:
        """Update identity endpoints."""
        if identity_id not in self._entries:
            return {"updated": False, "reason": "not_found"}
        
        entry = self._entries[identity_id]
        entry.endpoints = endpoints
        entry.last_seen = datetime.now()
        
        self._stats["updates"] += 1
        
        return {"updated": True, "identity_id": identity_id}
    
    def add_capability(
        self,
        identity_id: str,
        capability: str,
    ) -> Dict[str, Any]:
        """Add capability to identity."""
        if identity_id not in self._entries:
            return {"added": False, "reason": "not_found"}
        
        entry = self._entries[identity_id]
        entry.capabilities.add(capability)
        
        if capability not in self._by_capability:
            self._by_capability[capability] = set()
        self._by_capability[capability].add(identity_id)
        
        self._stats["updates"] += 1
        
        return {"added": True, "capability": capability}
    
    def remove_capability(
        self,
        identity_id: str,
        capability: str,
    ) -> Dict[str, Any]:
        """Remove capability from identity."""
        if identity_id not in self._entries:
            return {"removed": False, "reason": "not_found"}
        
        entry = self._entries[identity_id]
        entry.capabilities.discard(capability)
        
        if capability in self._by_capability:
            self._by_capability[capability].discard(identity_id)
        
        self._stats["updates"] += 1
        
        return {"removed": True, "capability": capability}
    
    def unregister(
        self,
        identity_id: str,
    ) -> Dict[str, Any]:
        """Unregister identity."""
        if identity_id not in self._entries:
            return {"unregistered": False, "reason": "not_found"}
        
        entry = self._entries[identity_id]
        
        # Clean up indexes
        if entry.public_key in self._by_key:
            del self._by_key[entry.public_key]
        
        if entry.federation_id and entry.federation_id in self._by_federation:
            self._by_federation[entry.federation_id].discard(identity_id)
        
        for cap in entry.capabilities:
            if cap in self._by_capability:
                self._by_capability[cap].discard(identity_id)
        
        del self._entries[identity_id]
        
        return {"unregistered": True, "identity_id": identity_id}
    
    def heartbeat(
        self,
        identity_id: str,
    ) -> Dict[str, Any]:
        """Update last seen time."""
        if identity_id not in self._entries:
            return {"updated": False, "reason": "not_found"}
        
        self._entries[identity_id].last_seen = datetime.now()
        return {"updated": True}
    
    def get_all_entries(self) -> List[RegistryEntry]:
        """Get all registry entries."""
        return list(self._entries.values())
    
    def get_stats(self) -> Dict[str, Any]:
        """Get registry statistics."""
        return {
            "node_id": self._node_id,
            "registered_identities": len(self._entries),
            "federations": len(self._by_federation),
            "capabilities": len(self._by_capability),
            **self._stats,
        }
