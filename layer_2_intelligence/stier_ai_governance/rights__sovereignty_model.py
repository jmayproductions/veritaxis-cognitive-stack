# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Sovereignty Model
# ═══════════════════════════════════════════════════════════════════════════════

"""
Data sovereignty model.

Manages data sovereignty and localization requirements.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class SovereigntyLevel(Enum):
    """Levels of data sovereignty."""
    GLOBAL = "global"
    REGIONAL = "regional"
    NATIONAL = "national"
    JURISDICTIONAL = "jurisdictional"
    ORGANIZATIONAL = "organizational"


class DataResidency(Enum):
    """Data residency requirements."""
    LOCAL_ONLY = "local_only"
    REGIONAL_ALLOWED = "regional_allowed"
    GLOBAL_ALLOWED = "global_allowed"
    TRANSFER_RESTRICTED = "transfer_restricted"


class TransferMechanism(Enum):
    """Data transfer mechanisms."""
    ADEQUACY_DECISION = "adequacy_decision"
    STANDARD_CLAUSES = "standard_clauses"
    BINDING_RULES = "binding_rules"
    CONSENT = "consent"
    LEGAL_CLAIMS = "legal_claims"
    PUBLIC_INTEREST = "public_interest"


@dataclass
class DataSovereignty:
    """Data sovereignty requirement."""
    id: str
    jurisdiction: str
    level: SovereigntyLevel
    residency: DataResidency
    data_types: List[str]
    transfer_mechanisms: List[TransferMechanism] = field(default_factory=list)
    restrictions: List[str] = field(default_factory=list)


@dataclass
class TransferRecord:
    """Record of data transfer."""
    id: str
    from_jurisdiction: str
    to_jurisdiction: str
    data_types: List[str]
    mechanism: TransferMechanism
    approved: bool
    timestamp: datetime = field(default_factory=datetime.now)


class SovereigntyModel:
    """
    Data sovereignty model.
    
    Enforces sovereignty and localization requirements.
    """
    
    def __init__(self):
        self._requirements: Dict[str, DataSovereignty] = {}
        self._transfers: List[TransferRecord] = []
        self._transfer_counter = 0
        
        # Jurisdiction mappings
        self._jurisdiction_map: Dict[str, List[str]] = {}
        
        # Initialize default requirements
        self._init_default_requirements()
        
        # Statistics
        self._stats = {
            "transfers_requested": 0,
            "transfers_approved": 0,
            "transfers_denied": 0,
            "checks": 0,
        }
    
    def _init_default_requirements(self) -> None:
        """Initialize default sovereignty requirements."""
        defaults = [
            DataSovereignty(
                id="eu_data",
                jurisdiction="EU",
                level=SovereigntyLevel.REGIONAL,
                residency=DataResidency.TRANSFER_RESTRICTED,
                data_types=["personal_data"],
                transfer_mechanisms=[
                    TransferMechanism.ADEQUACY_DECISION,
                    TransferMechanism.STANDARD_CLAUSES,
                    TransferMechanism.BINDING_RULES,
                ],
                restrictions=["third_country_requires_safeguards"],
            ),
            DataSovereignty(
                id="health_data",
                jurisdiction="GLOBAL",
                level=SovereigntyLevel.JURISDICTIONAL,
                residency=DataResidency.LOCAL_ONLY,
                data_types=["health_data", "medical_records"],
                restrictions=["local_storage_required", "local_processing_required"],
            ),
            DataSovereignty(
                id="financial_data",
                jurisdiction="GLOBAL",
                level=SovereigntyLevel.NATIONAL,
                residency=DataResidency.REGIONAL_ALLOWED,
                data_types=["financial_data", "payment_data"],
                transfer_mechanisms=[
                    TransferMechanism.STANDARD_CLAUSES,
                    TransferMechanism.BINDING_RULES,
                ],
            ),
        ]
        
        for req in defaults:
            self._requirements[req.id] = req
    
    def check_transfer(
        self,
        from_jurisdiction: str,
        to_jurisdiction: str,
        data_types: List[str],
        mechanism: Optional[TransferMechanism] = None,
    ) -> Dict[str, Any]:
        """Check if a data transfer is allowed."""
        self._stats["checks"] += 1
        
        # Find applicable requirements
        applicable = []
        for req in self._requirements.values():
            if any(dt in req.data_types for dt in data_types):
                if req.jurisdiction == from_jurisdiction or req.jurisdiction == "GLOBAL":
                    applicable.append(req)
        
        if not applicable:
            return {
                "allowed": True,
                "reason": "No applicable sovereignty requirements",
            }
        
        # Check each requirement
        for req in applicable:
            # Check residency
            if req.residency == DataResidency.LOCAL_ONLY:
                if from_jurisdiction != to_jurisdiction:
                    return {
                        "allowed": False,
                        "reason": f"Data must remain in {from_jurisdiction}",
                        "requirement": req.id,
                    }
            
            # Check if mechanism is acceptable
            if req.transfer_mechanisms and mechanism:
                if mechanism not in req.transfer_mechanisms:
                    return {
                        "allowed": False,
                        "reason": f"Transfer mechanism {mechanism.value} not acceptable",
                        "acceptable_mechanisms": [m.value for m in req.transfer_mechanisms],
                    }
            elif req.transfer_mechanisms and not mechanism:
                return {
                    "allowed": False,
                    "reason": "Transfer mechanism required",
                    "acceptable_mechanisms": [m.value for m in req.transfer_mechanisms],
                }
        
        return {
            "allowed": True,
            "requirements_checked": len(applicable),
        }
    
    def request_transfer(
        self,
        from_jurisdiction: str,
        to_jurisdiction: str,
        data_types: List[str],
        mechanism: TransferMechanism,
    ) -> TransferRecord:
        """Request a data transfer."""
        self._transfer_counter += 1
        self._stats["transfers_requested"] += 1
        
        check = self.check_transfer(
            from_jurisdiction,
            to_jurisdiction,
            data_types,
            mechanism,
        )
        
        approved = check["allowed"]
        
        if approved:
            self._stats["transfers_approved"] += 1
        else:
            self._stats["transfers_denied"] += 1
        
        record = TransferRecord(
            id=f"XFER-{self._transfer_counter:06d}",
            from_jurisdiction=from_jurisdiction,
            to_jurisdiction=to_jurisdiction,
            data_types=data_types,
            mechanism=mechanism,
            approved=approved,
        )
        
        self._transfers.append(record)
        return record
    
    def add_requirement(self, requirement: DataSovereignty) -> None:
        """Add a sovereignty requirement."""
        self._requirements[requirement.id] = requirement
    
    def get_requirement(self, requirement_id: str) -> Optional[DataSovereignty]:
        """Get a sovereignty requirement."""
        return self._requirements.get(requirement_id)
    
    def get_requirements_for_data(
        self,
        data_types: List[str],
    ) -> List[DataSovereignty]:
        """Get all requirements for specific data types."""
        return [
            req for req in self._requirements.values()
            if any(dt in req.data_types for dt in data_types)
        ]
    
    def get_residency_requirement(
        self,
        jurisdiction: str,
        data_type: str,
    ) -> Optional[DataResidency]:
        """Get residency requirement for data type in jurisdiction."""
        for req in self._requirements.values():
            if data_type in req.data_types:
                if req.jurisdiction == jurisdiction or req.jurisdiction == "GLOBAL":
                    return req.residency
        return None
    
    def get_transfers(
        self,
        approved_only: bool = False,
        limit: int = 100,
    ) -> List[TransferRecord]:
        """Get transfer records."""
        records = self._transfers
        
        if approved_only:
            records = [r for r in records if r.approved]
        
        return records[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get sovereignty model statistics."""
        return {
            **self._stats,
            "requirements": len(self._requirements),
            "approval_rate": (
                self._stats["transfers_approved"] / self._stats["transfers_requested"]
                if self._stats["transfers_requested"] > 0
                else 1.0
            ),
            "by_level": {
                l.value: len([r for r in self._requirements.values() if r.level == l])
                for l in SovereigntyLevel
            },
        }
