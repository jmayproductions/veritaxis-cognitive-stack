# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Research Governance Model
# ═══════════════════════════════════════════════════════════════════════════════

"""
Research governance model.

Academic and research institution governance.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class IRBStatus(Enum):
    """IRB review status."""
    NOT_REQUIRED = "not_required"
    EXEMPT = "exempt"
    EXPEDITED = "expedited"
    FULL_BOARD = "full_board"
    APPROVED = "approved"
    DENIED = "denied"
    MODIFICATION_REQUIRED = "modification_required"


class ResearchRiskLevel(Enum):
    """Research risk levels."""
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    SIGNIFICANT = "significant"


@dataclass
class EthicsReview:
    """Ethics review record."""
    id: str
    study_id: str
    status: IRBStatus
    risk_level: ResearchRiskLevel
    reviewers: List[str]
    submitted: datetime
    decided: Optional[datetime] = None
    conditions: List[str] = field(default_factory=list)
    expires: Optional[datetime] = None


@dataclass
class ResearchProtocol:
    """Research protocol definition."""
    id: str
    title: str
    principal_investigator: str
    ai_components: List[str]
    risk_level: ResearchRiskLevel
    requires_irb: bool
    funding_source: Optional[str] = None


class ResearchGovernance:
    """
    Research governance model.
    
    Implements academic research governance.
    """
    
    def __init__(self):
        self._protocols: Dict[str, ResearchProtocol] = {}
        self._reviews: Dict[str, EthicsReview] = {}
        self._irb_members: List[Dict[str, Any]] = []
        self._compliance_requirements: Dict[str, List[str]] = {}
        
        # Initialize defaults
        self._init_defaults()
        
        # Statistics
        self._stats = {
            "protocols": 0,
            "reviews": 0,
            "approved": 0,
            "denied": 0,
        }
    
    def _init_defaults(self) -> None:
        """Initialize default research requirements."""
        # Compliance requirements by risk level
        self._compliance_requirements = {
            "minimal": [
                "informed_consent",
                "data_protection",
            ],
            "low": [
                "informed_consent",
                "data_protection",
                "risk_disclosure",
            ],
            "moderate": [
                "informed_consent",
                "data_protection",
                "risk_disclosure",
                "monitoring_plan",
                "safety_protocol",
            ],
            "high": [
                "informed_consent",
                "data_protection",
                "risk_disclosure",
                "monitoring_plan",
                "safety_protocol",
                "dsmb_oversight",
                "stopping_rules",
            ],
            "significant": [
                "informed_consent",
                "data_protection",
                "risk_disclosure",
                "monitoring_plan",
                "safety_protocol",
                "dsmb_oversight",
                "stopping_rules",
                "external_audit",
                "regulatory_approval",
            ],
        }
    
    def register_protocol(
        self,
        protocol: ResearchProtocol,
    ) -> Dict[str, Any]:
        """Register research protocol."""
        self._protocols[protocol.id] = protocol
        self._stats["protocols"] += 1
        
        # Determine IRB path
        irb_path = self._determine_irb_path(protocol)
        
        return {
            "protocol_id": protocol.id,
            "irb_required": protocol.requires_irb,
            "irb_path": irb_path,
            "requirements": self._compliance_requirements.get(
                protocol.risk_level.value, []
            ),
        }
    
    def _determine_irb_path(
        self,
        protocol: ResearchProtocol,
    ) -> IRBStatus:
        """Determine IRB review path."""
        if not protocol.requires_irb:
            return IRBStatus.NOT_REQUIRED
        
        risk = protocol.risk_level
        
        if risk == ResearchRiskLevel.MINIMAL:
            return IRBStatus.EXEMPT
        elif risk == ResearchRiskLevel.LOW:
            return IRBStatus.EXPEDITED
        else:
            return IRBStatus.FULL_BOARD
    
    def submit_for_review(
        self,
        protocol_id: str,
        submitted_by: str,
    ) -> Optional[EthicsReview]:
        """Submit protocol for ethics review."""
        if protocol_id not in self._protocols:
            return None
        
        protocol = self._protocols[protocol_id]
        irb_path = self._determine_irb_path(protocol)
        
        review = EthicsReview(
            id=f"IRB-{len(self._reviews) + 1:06d}",
            study_id=protocol_id,
            status=irb_path,
            risk_level=protocol.risk_level,
            reviewers=[],
            submitted=datetime.now(),
        )
        
        self._reviews[review.id] = review
        self._stats["reviews"] += 1
        
        return review
    
    def assign_reviewers(
        self,
        review_id: str,
        reviewers: List[str],
    ) -> bool:
        """Assign reviewers to review."""
        if review_id not in self._reviews:
            return False
        
        self._reviews[review_id].reviewers = reviewers
        return True
    
    def submit_decision(
        self,
        review_id: str,
        decision: IRBStatus,
        conditions: Optional[List[str]] = None,
        expires_months: int = 12,
    ) -> Optional[EthicsReview]:
        """Submit IRB decision."""
        if review_id not in self._reviews:
            return None
        
        review = self._reviews[review_id]
        review.status = decision
        review.decided = datetime.now()
        review.conditions = conditions or []
        
        if decision == IRBStatus.APPROVED:
            from datetime import timedelta
            review.expires = datetime.now() + timedelta(days=expires_months * 30)
            self._stats["approved"] += 1
        elif decision == IRBStatus.DENIED:
            self._stats["denied"] += 1
        
        return review
    
    def check_continuing_compliance(
        self,
        protocol_id: str,
    ) -> Dict[str, Any]:
        """Check continuing review compliance."""
        if protocol_id not in self._protocols:
            return {"error": "Protocol not found"}
        
        protocol = self._protocols[protocol_id]
        
        # Find latest approved review
        approved_reviews = [
            r for r in self._reviews.values()
            if r.study_id == protocol_id and r.status == IRBStatus.APPROVED
        ]
        
        if not approved_reviews:
            return {
                "compliant": False,
                "reason": "No approved IRB review",
            }
        
        latest = max(approved_reviews, key=lambda r: r.decided or datetime.min)
        
        if latest.expires and latest.expires < datetime.now():
            return {
                "compliant": False,
                "reason": "IRB approval expired",
                "expired": latest.expires.isoformat(),
            }
        
        return {
            "compliant": True,
            "review_id": latest.id,
            "expires": latest.expires.isoformat() if latest.expires else None,
            "conditions": latest.conditions,
        }
    
    def register_irb_member(
        self,
        member_id: str,
        name: str,
        expertise: List[str],
        is_external: bool = False,
    ) -> None:
        """Register IRB member."""
        self._irb_members.append({
            "id": member_id,
            "name": name,
            "expertise": expertise,
            "is_external": is_external,
            "active": True,
        })
    
    def report_adverse_event(
        self,
        protocol_id: str,
        event_description: str,
        severity: str,
        reported_by: str,
    ) -> Dict[str, Any]:
        """Report adverse event."""
        return {
            "event_id": f"AE-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "protocol_id": protocol_id,
            "description": event_description,
            "severity": severity,
            "reported_by": reported_by,
            "reported": datetime.now().isoformat(),
            "requires_review": severity in ("serious", "severe", "critical"),
        }
    
    def get_protocol_status(
        self,
        protocol_id: str,
    ) -> Dict[str, Any]:
        """Get comprehensive protocol status."""
        if protocol_id not in self._protocols:
            return {"error": "Protocol not found"}
        
        protocol = self._protocols[protocol_id]
        compliance = self.check_continuing_compliance(protocol_id)
        
        return {
            "protocol": {
                "id": protocol.id,
                "title": protocol.title,
                "pi": protocol.principal_investigator,
                "risk_level": protocol.risk_level.value,
            },
            "compliance": compliance,
            "requirements": self._compliance_requirements.get(
                protocol.risk_level.value, []
            ),
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get research governance statistics."""
        return {
            **self._stats,
            "irb_members": len([m for m in self._irb_members if m["active"]]),
            "approval_rate": (
                self._stats["approved"] / (self._stats["approved"] + self._stats["denied"])
                if self._stats["approved"] + self._stats["denied"] > 0
                else 0
            ),
        }
