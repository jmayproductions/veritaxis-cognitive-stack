# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Consent Model
# ═══════════════════════════════════════════════════════════════════════════════

"""
Consent management model.

Manages user consent for AI processing.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class ConsentType(Enum):
    """Types of consent."""
    EXPLICIT = "explicit"
    IMPLICIT = "implicit"
    OPT_IN = "opt_in"
    OPT_OUT = "opt_out"
    INFORMED = "informed"
    DELEGATED = "delegated"


class ConsentStatus(Enum):
    """Status of consent."""
    ACTIVE = "active"
    WITHDRAWN = "withdrawn"
    EXPIRED = "expired"
    PENDING = "pending"


class ConsentPurpose(Enum):
    """Purposes for consent."""
    DATA_PROCESSING = "data_processing"
    AI_DECISION = "ai_decision"
    PROFILING = "profiling"
    MARKETING = "marketing"
    RESEARCH = "research"
    THIRD_PARTY = "third_party"
    AUTOMATED_DECISION = "automated_decision"


@dataclass
class Consent:
    """Consent record."""
    id: str
    user_id: str
    consent_type: ConsentType
    purpose: ConsentPurpose
    status: ConsentStatus
    given: datetime
    scope: List[str]
    expires: Optional[datetime] = None
    withdrawn: Optional[datetime] = None
    version: str = "1.0"
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ConsentRequirement:
    """Consent requirement definition."""
    id: str
    purpose: ConsentPurpose
    required_type: ConsentType
    description: str
    scope: List[str]
    mandatory: bool = True


class ConsentModel:
    """
    Consent management model.
    
    Tracks and validates user consent.
    """
    
    def __init__(self):
        self._consents: Dict[str, List[Consent]] = {}  # user_id -> consents
        self._requirements: Dict[str, ConsentRequirement] = {}
        self._consent_counter = 0
        
        # Initialize default requirements
        self._init_requirements()
        
        # Statistics
        self._stats = {
            "total_consents": 0,
            "active_consents": 0,
            "withdrawals": 0,
            "checks": 0,
        }
    
    def _init_requirements(self) -> None:
        """Initialize consent requirements."""
        defaults = [
            ConsentRequirement(
                id="data_processing",
                purpose=ConsentPurpose.DATA_PROCESSING,
                required_type=ConsentType.EXPLICIT,
                description="Consent for personal data processing",
                scope=["personal_data"],
                mandatory=True,
            ),
            ConsentRequirement(
                id="ai_decision",
                purpose=ConsentPurpose.AI_DECISION,
                required_type=ConsentType.INFORMED,
                description="Consent for AI-based decision making",
                scope=["ai_processing"],
                mandatory=True,
            ),
            ConsentRequirement(
                id="profiling",
                purpose=ConsentPurpose.PROFILING,
                required_type=ConsentType.OPT_IN,
                description="Consent for profiling activities",
                scope=["profiling", "behavioral_analysis"],
                mandatory=True,
            ),
            ConsentRequirement(
                id="automated_decision",
                purpose=ConsentPurpose.AUTOMATED_DECISION,
                required_type=ConsentType.EXPLICIT,
                description="Consent for automated decision-making with legal effects",
                scope=["automated_decision", "legal_effects"],
                mandatory=True,
            ),
        ]
        
        for req in defaults:
            self._requirements[req.id] = req
    
    def record_consent(
        self,
        user_id: str,
        consent_type: ConsentType,
        purpose: ConsentPurpose,
        scope: List[str],
        expires: Optional[datetime] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Consent:
        """Record user consent."""
        self._consent_counter += 1
        self._stats["total_consents"] += 1
        self._stats["active_consents"] += 1
        
        consent = Consent(
            id=f"CONSENT-{self._consent_counter:06d}",
            user_id=user_id,
            consent_type=consent_type,
            purpose=purpose,
            status=ConsentStatus.ACTIVE,
            given=datetime.now(),
            scope=scope,
            expires=expires,
            metadata=metadata or {},
        )
        
        if user_id not in self._consents:
            self._consents[user_id] = []
        
        self._consents[user_id].append(consent)
        return consent
    
    def withdraw_consent(
        self,
        user_id: str,
        consent_id: Optional[str] = None,
        purpose: Optional[ConsentPurpose] = None,
    ) -> int:
        """Withdraw consent. Returns number of consents withdrawn."""
        if user_id not in self._consents:
            return 0
        
        withdrawn = 0
        
        for consent in self._consents[user_id]:
            if consent.status != ConsentStatus.ACTIVE:
                continue
            
            if consent_id and consent.id != consent_id:
                continue
            
            if purpose and consent.purpose != purpose:
                continue
            
            consent.status = ConsentStatus.WITHDRAWN
            consent.withdrawn = datetime.now()
            withdrawn += 1
            self._stats["withdrawals"] += 1
            self._stats["active_consents"] -= 1
        
        return withdrawn
    
    def verify_consent(
        self,
        user_id: str,
        purpose: ConsentPurpose,
        scope: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Verify if valid consent exists."""
        self._stats["checks"] += 1
        
        if user_id not in self._consents:
            return {
                "valid": False,
                "reason": "No consent records for user",
            }
        
        now = datetime.now()
        
        for consent in self._consents[user_id]:
            if consent.purpose != purpose:
                continue
            
            if consent.status != ConsentStatus.ACTIVE:
                continue
            
            # Check expiry
            if consent.expires and consent.expires < now:
                consent.status = ConsentStatus.EXPIRED
                self._stats["active_consents"] -= 1
                continue
            
            # Check scope
            if scope:
                if not all(s in consent.scope for s in scope):
                    continue
            
            # Check requirements
            req = self._get_requirement_for_purpose(purpose)
            if req:
                if req.required_type not in (consent.consent_type, ConsentType.EXPLICIT):
                    continue
            
            return {
                "valid": True,
                "consent_id": consent.id,
                "type": consent.consent_type.value,
                "given": consent.given.isoformat(),
            }
        
        return {
            "valid": False,
            "reason": "No valid consent for purpose",
        }
    
    def _get_requirement_for_purpose(
        self,
        purpose: ConsentPurpose,
    ) -> Optional[ConsentRequirement]:
        """Get consent requirement for purpose."""
        for req in self._requirements.values():
            if req.purpose == purpose:
                return req
        return None
    
    def get_user_consents(
        self,
        user_id: str,
        active_only: bool = True,
    ) -> List[Consent]:
        """Get all consents for a user."""
        consents = self._consents.get(user_id, [])
        
        if active_only:
            consents = [c for c in consents if c.status == ConsentStatus.ACTIVE]
        
        return consents
    
    def check_requirements(
        self,
        user_id: str,
    ) -> Dict[str, Any]:
        """Check which required consents are missing."""
        missing = []
        satisfied = []
        
        for req in self._requirements.values():
            if not req.mandatory:
                continue
            
            result = self.verify_consent(user_id, req.purpose, req.scope)
            
            if result["valid"]:
                satisfied.append(req.id)
            else:
                missing.append({
                    "requirement_id": req.id,
                    "purpose": req.purpose.value,
                    "description": req.description,
                })
        
        return {
            "all_satisfied": len(missing) == 0,
            "satisfied": satisfied,
            "missing": missing,
        }
    
    def add_requirement(self, requirement: ConsentRequirement) -> None:
        """Add a consent requirement."""
        self._requirements[requirement.id] = requirement
    
    def get_stats(self) -> Dict[str, Any]:
        """Get consent model statistics."""
        return {
            **self._stats,
            "users": len(self._consents),
            "requirements": len(self._requirements),
            "by_purpose": {
                p.value: len([
                    c for consents in self._consents.values()
                    for c in consents if c.purpose == p
                ])
                for p in ConsentPurpose
            },
        }
