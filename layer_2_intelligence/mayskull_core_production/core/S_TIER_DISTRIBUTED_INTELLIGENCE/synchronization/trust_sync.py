# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Trust Sync
# ═══════════════════════════════════════════════════════════════════════════════

"""
Trust synchronization.

Synchronizes trust data across the network.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple


class TrustSyncMode(Enum):
    """Trust sync modes."""
    PUSH = "push"
    PULL = "pull"
    BIDIRECTIONAL = "bidirectional"


@dataclass
class TrustRecord:
    """Trust record for sync."""
    subject: str
    score: float
    confidence: float
    attesters: Set[str]
    version: int = 1
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class TrustSyncPacket:
    """Trust sync packet."""
    id: str
    source: str
    records: List[Dict[str, Any]]
    mode: TrustSyncMode
    timestamp: datetime = field(default_factory=datetime.now)


class TrustSync:
    """
    Trust synchronization engine.
    
    Synchronizes trust across network.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._records: Dict[str, TrustRecord] = {}
        self._packets: Dict[str, TrustSyncPacket] = {}
        
        # Sync peers
        self._peers: Set[str] = set()
        self._peer_versions: Dict[str, Dict[str, int]] = {}
        
        # Statistics
        self._stats = {
            "records_synced": 0,
            "records_received": 0,
            "conflicts": 0,
        }
    
    def update_trust(
        self,
        subject: str,
        score: float,
        confidence: float = 1.0,
        attesters: Optional[Set[str]] = None,
    ) -> TrustRecord:
        """Update local trust record."""
        if subject in self._records:
            record = self._records[subject]
            record.score = score
            record.confidence = confidence
            if attesters:
                record.attesters.update(attesters)
            record.version += 1
            record.updated_at = datetime.now()
        else:
            record = TrustRecord(
                subject=subject,
                score=score,
                confidence=confidence,
                attesters=attesters or {self._node_id},
            )
            self._records[subject] = record
        
        return record
    
    def get_trust(
        self,
        subject: str,
    ) -> Optional[TrustRecord]:
        """Get trust record."""
        return self._records.get(subject)
    
    def sync_to_peer(
        self,
        peer_id: str,
        mode: TrustSyncMode = TrustSyncMode.PUSH,
        subjects: Optional[List[str]] = None,
    ) -> TrustSyncPacket:
        """Sync trust records to peer."""
        # Get records to sync
        if subjects:
            records_to_sync = [self._records[s] for s in subjects if s in self._records]
        else:
            records_to_sync = list(self._records.values())
        
        # Build packet
        packet = TrustSyncPacket(
            id=f"tsync-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            source=self._node_id,
            records=[self._serialize_record(r) for r in records_to_sync],
            mode=mode,
        )
        
        self._packets[packet.id] = packet
        self._stats["records_synced"] += len(records_to_sync)
        
        return packet
    
    def _serialize_record(
        self,
        record: TrustRecord,
    ) -> Dict[str, Any]:
        """Serialize trust record."""
        return {
            "subject": record.subject,
            "score": record.score,
            "confidence": record.confidence,
            "attesters": list(record.attesters),
            "version": record.version,
        }
    
    def receive_packet(
        self,
        packet_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Receive trust sync packet."""
        source = packet_data.get("source", "")
        records = packet_data.get("records", [])
        
        accepted = 0
        conflicts = 0
        
        for record_data in records:
            result = self._merge_record(record_data, source)
            if result["accepted"]:
                accepted += 1
            elif result.get("conflict"):
                conflicts += 1
        
        self._stats["records_received"] += len(records)
        self._stats["conflicts"] += conflicts
        
        return {"accepted": accepted, "conflicts": conflicts}
    
    def _merge_record(
        self,
        record_data: Dict[str, Any],
        source: str,
    ) -> Dict[str, Any]:
        """Merge received trust record."""
        subject = record_data["subject"]
        version = record_data.get("version", 1)
        
        if subject in self._records:
            local = self._records[subject]
            
            if local.version > version:
                return {"accepted": False, "conflict": True}
            
            if local.version == version:
                # Same version - merge attesters
                local.attesters.update(record_data.get("attesters", []))
                return {"accepted": True, "merged": True}
            
            # Remote is newer - accept
            local.score = record_data["score"]
            local.confidence = record_data["confidence"]
            local.attesters = set(record_data.get("attesters", []))
            local.version = version
            local.updated_at = datetime.now()
            
            return {"accepted": True}
        
        # Create new record
        self._records[subject] = TrustRecord(
            subject=subject,
            score=record_data["score"],
            confidence=record_data["confidence"],
            attesters=set(record_data.get("attesters", [])),
            version=version,
        )
        
        return {"accepted": True, "created": True}
    
    def add_peer(
        self,
        peer_id: str,
    ) -> Dict[str, Any]:
        """Add sync peer."""
        self._peers.add(peer_id)
        self._peer_versions[peer_id] = {}
        return {"added": True, "peer_id": peer_id}
    
    def sync_all(self) -> Dict[str, Any]:
        """Sync to all peers."""
        synced = 0
        
        for peer_id in self._peers:
            packet = self.sync_to_peer(peer_id)
            synced += len(packet.records)
        
        return {"synced": synced, "peers": len(self._peers)}
    
    def get_delta(
        self,
        peer_id: str,
    ) -> List[TrustRecord]:
        """Get delta for peer."""
        if peer_id not in self._peer_versions:
            return list(self._records.values())
        
        peer_versions = self._peer_versions[peer_id]
        delta = []
        
        for subject, record in self._records.items():
            peer_ver = peer_versions.get(subject, 0)
            if record.version > peer_ver:
                delta.append(record)
        
        return delta
    
    def acknowledge_sync(
        self,
        peer_id: str,
        subjects: List[str],
    ) -> Dict[str, Any]:
        """Acknowledge sync from peer."""
        if peer_id not in self._peer_versions:
            self._peer_versions[peer_id] = {}
        
        for subject in subjects:
            if subject in self._records:
                self._peer_versions[peer_id][subject] = self._records[subject].version
        
        return {"acknowledged": len(subjects)}
    
    def get_stats(self) -> Dict[str, Any]:
        """Get sync statistics."""
        return {
            "node_id": self._node_id,
            "total_records": len(self._records),
            "peers": len(self._peers),
            **self._stats,
        }
