# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Trust Protocol
# ═══════════════════════════════════════════════════════════════════════════════

"""
Trust protocol.

Protocol for distributed trust management.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class TrustMessageType(Enum):
    """Trust message types."""
    ATTESTATION = "attestation"
    ATTESTATION_REQUEST = "attestation_request"
    TRUST_UPDATE = "trust_update"
    REPUTATION_QUERY = "reputation_query"
    REPUTATION_RESPONSE = "reputation_response"
    REVOCATION = "revocation"


@dataclass
class TrustAttestation:
    """Trust attestation."""
    id: str
    attester: str
    subject: str
    claims: Dict[str, Any]
    signature: str
    timestamp: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None


@dataclass
class TrustMessage:
    """Trust protocol message."""
    id: str
    type: TrustMessageType
    source: str
    target: str
    payload: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)


class TrustProtocol:
    """
    Trust protocol.
    
    Handles distributed trust.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._attestations: Dict[str, TrustAttestation] = {}
        self._messages: List[TrustMessage] = []
        
        # Trust state
        self._trust_scores: Dict[str, float] = {}
        
        # Statistics
        self._stats = {
            "attestations_created": 0,
            "attestations_received": 0,
            "revocations": 0,
        }
    
    def create_attestation(
        self,
        subject: str,
        claims: Dict[str, Any],
        signature: str,
        expires_at: Optional[datetime] = None,
    ) -> TrustAttestation:
        """Create trust attestation."""
        attestation = TrustAttestation(
            id=f"att-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            attester=self._node_id,
            subject=subject,
            claims=claims,
            signature=signature,
            expires_at=expires_at,
        )
        
        self._attestations[attestation.id] = attestation
        self._stats["attestations_created"] += 1
        
        return attestation
    
    def broadcast_attestation(
        self,
        attestation_id: str,
        targets: List[str],
    ) -> List[TrustMessage]:
        """Broadcast attestation to peers."""
        attestation = self._attestations.get(attestation_id)
        if not attestation:
            return []
        
        messages = []
        
        for target in targets:
            message = TrustMessage(
                id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                type=TrustMessageType.ATTESTATION,
                source=self._node_id,
                target=target,
                payload={
                    "attestation_id": attestation.id,
                    "attester": attestation.attester,
                    "subject": attestation.subject,
                    "claims": attestation.claims,
                    "signature": attestation.signature,
                },
            )
            
            self._messages.append(message)
            messages.append(message)
        
        return messages
    
    def request_attestation(
        self,
        target: str,
        subject: str,
        claim_types: List[str],
    ) -> TrustMessage:
        """Request attestation from peer."""
        message = TrustMessage(
            id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            type=TrustMessageType.ATTESTATION_REQUEST,
            source=self._node_id,
            target=target,
            payload={
                "subject": subject,
                "claim_types": claim_types,
            },
        )
        
        self._messages.append(message)
        
        return message
    
    def send_trust_update(
        self,
        target: str,
        subject: str,
        trust_score: float,
        evidence: Optional[Dict[str, Any]] = None,
    ) -> TrustMessage:
        """Send trust score update."""
        message = TrustMessage(
            id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            type=TrustMessageType.TRUST_UPDATE,
            source=self._node_id,
            target=target,
            payload={
                "subject": subject,
                "trust_score": trust_score,
                "evidence": evidence or {},
            },
        )
        
        self._messages.append(message)
        
        return message
    
    def query_reputation(
        self,
        target: str,
        subject: str,
    ) -> TrustMessage:
        """Query reputation from peer."""
        message = TrustMessage(
            id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            type=TrustMessageType.REPUTATION_QUERY,
            source=self._node_id,
            target=target,
            payload={"subject": subject},
        )
        
        self._messages.append(message)
        
        return message
    
    def revoke_attestation(
        self,
        attestation_id: str,
        reason: str,
        targets: List[str],
    ) -> List[TrustMessage]:
        """Revoke attestation."""
        messages = []
        
        for target in targets:
            message = TrustMessage(
                id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                type=TrustMessageType.REVOCATION,
                source=self._node_id,
                target=target,
                payload={
                    "attestation_id": attestation_id,
                    "reason": reason,
                },
            )
            
            self._messages.append(message)
            messages.append(message)
        
        self._stats["revocations"] += 1
        
        return messages
    
    def receive_message(
        self,
        message_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Receive and process message."""
        msg_type = TrustMessageType(message_data.get("type"))
        payload = message_data.get("payload", {})
        
        if msg_type == TrustMessageType.ATTESTATION:
            self._stats["attestations_received"] += 1
            return {"received": True, "type": "attestation"}
        
        elif msg_type == TrustMessageType.TRUST_UPDATE:
            subject = payload.get("subject")
            score = payload.get("trust_score", 0.5)
            self._trust_scores[subject] = score
            return {"received": True, "type": "trust_update"}
        
        elif msg_type == TrustMessageType.REVOCATION:
            att_id = payload.get("attestation_id")
            if att_id in self._attestations:
                del self._attestations[att_id]
            return {"received": True, "type": "revocation"}
        
        return {"received": True}
    
    def get_attestation(
        self,
        attestation_id: str,
    ) -> Optional[TrustAttestation]:
        """Get attestation."""
        return self._attestations.get(attestation_id)
    
    def get_attestations_for(
        self,
        subject: str,
    ) -> List[TrustAttestation]:
        """Get attestations for subject."""
        return [
            a for a in self._attestations.values()
            if a.subject == subject
        ]
    
    def get_trust_score(
        self,
        subject: str,
    ) -> float:
        """Get local trust score for subject."""
        return self._trust_scores.get(subject, 0.5)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get protocol statistics."""
        return {
            "node_id": self._node_id,
            "attestations": len(self._attestations),
            "trust_scores": len(self._trust_scores),
            **self._stats,
        }
