# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Compliance Federation
# ═══════════════════════════════════════════════════════════════════════════════

"""
Compliance federation management.

Cross-federation compliance coordination.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class ComplianceFramework(Enum):
    """Compliance frameworks."""
    GDPR = "gdpr"
    CCPA = "ccpa"
    SOC2 = "soc2"
    ISO_27001 = "iso_27001"
    AI_ACT = "ai_act"
    CUSTOM = "custom"


class ComplianceStatus(Enum):
    """Compliance status."""
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    PENDING = "pending"
    EXEMPT = "exempt"
    UNKNOWN = "unknown"


@dataclass
class ComplianceRequirement:
    """Federated compliance requirement."""
    id: str
    framework: ComplianceFramework
    requirement: str
    mandatory: bool = True
    federations: Set[str] = field(default_factory=set)


@dataclass
class ComplianceAttestation:
    """Compliance attestation."""
    node_id: str
    framework: ComplianceFramework
    status: ComplianceStatus
    attested_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    evidence: Dict[str, Any] = field(default_factory=dict)


class ComplianceFederation:
    """
    Compliance federation manager.
    
    Coordinates compliance across federations.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._requirements: Dict[str, ComplianceRequirement] = {}
        self._attestations: Dict[str, Dict[str, ComplianceAttestation]] = {}
        self._federation_frameworks: Dict[str, Set[ComplianceFramework]] = {}
        
        # Statistics
        self._stats = {
            "requirements_checked": 0,
            "attestations_received": 0,
            "compliance_verified": 0,
        }
    
    def add_requirement(
        self,
        framework: ComplianceFramework,
        requirement: str,
        mandatory: bool = True,
    ) -> ComplianceRequirement:
        """Add compliance requirement."""
        req = ComplianceRequirement(
            id=f"REQ-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            framework=framework,
            requirement=requirement,
            mandatory=mandatory,
        )
        
        self._requirements[req.id] = req
        
        return req
    
    def federate_requirement(
        self,
        req_id: str,
        federation_id: str,
    ) -> Dict[str, Any]:
        """Add requirement to federation."""
        if req_id not in self._requirements:
            return {"federated": False, "reason": "requirement_not_found"}
        
        self._requirements[req_id].federations.add(federation_id)
        
        return {
            "federated": True,
            "req_id": req_id,
            "federation_id": federation_id,
        }
    
    def set_federation_frameworks(
        self,
        federation_id: str,
        frameworks: Set[ComplianceFramework],
    ) -> None:
        """Set required frameworks for federation."""
        self._federation_frameworks[federation_id] = frameworks
    
    def attest_compliance(
        self,
        framework: ComplianceFramework,
        status: ComplianceStatus,
        evidence: Optional[Dict[str, Any]] = None,
    ) -> ComplianceAttestation:
        """Create compliance attestation."""
        attestation = ComplianceAttestation(
            node_id=self._node_id,
            framework=framework,
            status=status,
            evidence=evidence or {},
        )
        
        if self._node_id not in self._attestations:
            self._attestations[self._node_id] = {}
        
        self._attestations[self._node_id][framework.value] = attestation
        
        return attestation
    
    def receive_attestation(
        self,
        attestation: ComplianceAttestation,
    ) -> Dict[str, Any]:
        """Receive attestation from another node."""
        node_id = attestation.node_id
        
        if node_id not in self._attestations:
            self._attestations[node_id] = {}
        
        self._attestations[node_id][attestation.framework.value] = attestation
        self._stats["attestations_received"] += 1
        
        return {
            "received": True,
            "node_id": node_id,
            "framework": attestation.framework.value,
        }
    
    def verify_compliance(
        self,
        node_id: str,
        framework: ComplianceFramework,
    ) -> Dict[str, Any]:
        """Verify node's compliance."""
        self._stats["requirements_checked"] += 1
        
        if node_id not in self._attestations:
            return {
                "compliant": False,
                "reason": "no_attestation",
                "status": ComplianceStatus.UNKNOWN.value,
            }
        
        attestation = self._attestations[node_id].get(framework.value)
        
        if not attestation:
            return {
                "compliant": False,
                "reason": "framework_not_attested",
                "status": ComplianceStatus.UNKNOWN.value,
            }
        
        # Check expiration
        if attestation.expires_at and attestation.expires_at < datetime.now():
            return {
                "compliant": False,
                "reason": "attestation_expired",
                "status": ComplianceStatus.UNKNOWN.value,
            }
        
        compliant = attestation.status == ComplianceStatus.COMPLIANT
        
        if compliant:
            self._stats["compliance_verified"] += 1
        
        return {
            "compliant": compliant,
            "status": attestation.status.value,
            "attested_at": attestation.attested_at.isoformat(),
        }
    
    def verify_federation_compliance(
        self,
        node_id: str,
        federation_id: str,
    ) -> Dict[str, Any]:
        """Verify node compliance with federation requirements."""
        frameworks = self._federation_frameworks.get(federation_id, set())
        
        if not frameworks:
            return {"compliant": True, "checked": 0}
        
        results = {}
        all_compliant = True
        
        for framework in frameworks:
            result = self.verify_compliance(node_id, framework)
            results[framework.value] = result["compliant"]
            if not result["compliant"]:
                all_compliant = False
        
        return {
            "compliant": all_compliant,
            "checked": len(frameworks),
            "results": results,
        }
    
    def get_attestations(
        self,
        node_id: Optional[str] = None,
    ) -> Dict[str, ComplianceAttestation]:
        """Get attestations."""
        node_id = node_id or self._node_id
        return self._attestations.get(node_id, {})
    
    def get_requirements(
        self,
        framework: Optional[ComplianceFramework] = None,
        federation_id: Optional[str] = None,
    ) -> List[ComplianceRequirement]:
        """Get requirements."""
        reqs = list(self._requirements.values())
        
        if framework:
            reqs = [r for r in reqs if r.framework == framework]
        
        if federation_id:
            reqs = [r for r in reqs if federation_id in r.federations]
        
        return reqs
    
    def get_stats(self) -> Dict[str, Any]:
        """Get compliance federation statistics."""
        return {
            "node_id": self._node_id,
            "requirements": len(self._requirements),
            "nodes_tracked": len(self._attestations),
            **self._stats,
        }
