# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Compliance Protocol
# ═══════════════════════════════════════════════════════════════════════════════

"""
Compliance protocol.

Protocol for distributed compliance management.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class ComplianceMessageType(Enum):
    """Compliance message types."""
    REQUIREMENT_ANNOUNCE = "requirement_announce"
    ATTESTATION = "attestation"
    AUDIT_REQUEST = "audit_request"
    AUDIT_RESPONSE = "audit_response"
    VIOLATION_REPORT = "violation_report"
    REMEDIATION_CONFIRM = "remediation_confirm"


class ComplianceStatus(Enum):
    """Compliance statuses."""
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    PENDING_REVIEW = "pending_review"
    REMEDIATION = "remediation"


@dataclass
class ComplianceRequirement:
    """Compliance requirement."""
    id: str
    framework: str
    requirement: str
    description: str
    mandatory: bool = True


@dataclass
class ComplianceAttestation:
    """Compliance attestation."""
    id: str
    node_id: str
    requirement_id: str
    status: ComplianceStatus
    evidence: Dict[str, Any]
    attested_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None


@dataclass
class ComplianceMessage:
    """Compliance protocol message."""
    id: str
    type: ComplianceMessageType
    source: str
    target: str
    payload: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)


class ComplianceProtocol:
    """
    Compliance protocol.
    
    Handles distributed compliance.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._requirements: Dict[str, ComplianceRequirement] = {}
        self._attestations: Dict[str, ComplianceAttestation] = {}
        self._messages: List[ComplianceMessage] = []
        
        # Statistics
        self._stats = {
            "requirements_registered": 0,
            "attestations_created": 0,
            "audits_requested": 0,
            "violations_reported": 0,
        }
    
    def register_requirement(
        self,
        framework: str,
        requirement: str,
        description: str,
        mandatory: bool = True,
    ) -> ComplianceRequirement:
        """Register compliance requirement."""
        req = ComplianceRequirement(
            id=f"req-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            framework=framework,
            requirement=requirement,
            description=description,
            mandatory=mandatory,
        )
        
        self._requirements[req.id] = req
        self._stats["requirements_registered"] += 1
        
        return req
    
    def announce_requirement(
        self,
        requirement_id: str,
        targets: List[str],
    ) -> List[ComplianceMessage]:
        """Announce requirement to federation."""
        req = self._requirements.get(requirement_id)
        if not req:
            return []
        
        messages = []
        
        for target in targets:
            message = ComplianceMessage(
                id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                type=ComplianceMessageType.REQUIREMENT_ANNOUNCE,
                source=self._node_id,
                target=target,
                payload={
                    "requirement_id": req.id,
                    "framework": req.framework,
                    "requirement": req.requirement,
                    "mandatory": req.mandatory,
                },
            )
            
            self._messages.append(message)
            messages.append(message)
        
        return messages
    
    def create_attestation(
        self,
        requirement_id: str,
        status: ComplianceStatus,
        evidence: Dict[str, Any],
    ) -> ComplianceAttestation:
        """Create compliance attestation."""
        attestation = ComplianceAttestation(
            id=f"att-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            node_id=self._node_id,
            requirement_id=requirement_id,
            status=status,
            evidence=evidence,
        )
        
        self._attestations[attestation.id] = attestation
        self._stats["attestations_created"] += 1
        
        return attestation
    
    def broadcast_attestation(
        self,
        attestation_id: str,
        targets: List[str],
    ) -> List[ComplianceMessage]:
        """Broadcast attestation."""
        attestation = self._attestations.get(attestation_id)
        if not attestation:
            return []
        
        messages = []
        
        for target in targets:
            message = ComplianceMessage(
                id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                type=ComplianceMessageType.ATTESTATION,
                source=self._node_id,
                target=target,
                payload={
                    "attestation_id": attestation.id,
                    "requirement_id": attestation.requirement_id,
                    "status": attestation.status.value,
                },
            )
            
            self._messages.append(message)
            messages.append(message)
        
        return messages
    
    def request_audit(
        self,
        target: str,
        requirement_ids: List[str],
    ) -> ComplianceMessage:
        """Request compliance audit."""
        message = ComplianceMessage(
            id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            type=ComplianceMessageType.AUDIT_REQUEST,
            source=self._node_id,
            target=target,
            payload={"requirement_ids": requirement_ids},
        )
        
        self._messages.append(message)
        self._stats["audits_requested"] += 1
        
        return message
    
    def respond_to_audit(
        self,
        target: str,
        attestation_ids: List[str],
    ) -> ComplianceMessage:
        """Respond to audit request."""
        attestations_data = []
        
        for att_id in attestation_ids:
            att = self._attestations.get(att_id)
            if att:
                attestations_data.append({
                    "id": att.id,
                    "requirement_id": att.requirement_id,
                    "status": att.status.value,
                    "evidence": att.evidence,
                })
        
        message = ComplianceMessage(
            id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            type=ComplianceMessageType.AUDIT_RESPONSE,
            source=self._node_id,
            target=target,
            payload={"attestations": attestations_data},
        )
        
        self._messages.append(message)
        
        return message
    
    def report_violation(
        self,
        target: str,
        requirement_id: str,
        details: Dict[str, Any],
    ) -> ComplianceMessage:
        """Report compliance violation."""
        message = ComplianceMessage(
            id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            type=ComplianceMessageType.VIOLATION_REPORT,
            source=self._node_id,
            target=target,
            payload={
                "requirement_id": requirement_id,
                "details": details,
            },
        )
        
        self._messages.append(message)
        self._stats["violations_reported"] += 1
        
        return message
    
    def receive_message(
        self,
        message_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Receive and process message."""
        msg_type = ComplianceMessageType(message_data.get("type"))
        
        if msg_type == ComplianceMessageType.REQUIREMENT_ANNOUNCE:
            payload = message_data.get("payload", {})
            req = ComplianceRequirement(
                id=payload.get("requirement_id", ""),
                framework=payload.get("framework", ""),
                requirement=payload.get("requirement", ""),
                description="",
                mandatory=payload.get("mandatory", True),
            )
            self._requirements[req.id] = req
            return {"received": True, "type": "requirement"}
        
        return {"received": True}
    
    def get_compliance_status(self) -> Dict[str, ComplianceStatus]:
        """Get compliance status for all requirements."""
        status = {}
        
        for req_id in self._requirements:
            # Find latest attestation
            latest = None
            for att in self._attestations.values():
                if att.requirement_id == req_id:
                    if not latest or att.attested_at > latest.attested_at:
                        latest = att
            
            status[req_id] = latest.status if latest else ComplianceStatus.PENDING_REVIEW
        
        return status
    
    def get_requirement(
        self,
        requirement_id: str,
    ) -> Optional[ComplianceRequirement]:
        """Get requirement."""
        return self._requirements.get(requirement_id)
    
    def get_attestation(
        self,
        attestation_id: str,
    ) -> Optional[ComplianceAttestation]:
        """Get attestation."""
        return self._attestations.get(attestation_id)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get protocol statistics."""
        return {
            "node_id": self._node_id,
            "requirements": len(self._requirements),
            "attestations": len(self._attestations),
            **self._stats,
        }
