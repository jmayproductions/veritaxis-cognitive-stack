# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Liability Model
# ═══════════════════════════════════════════════════════════════════════════════

"""
Liability model for AI governance.

Manages liability determination, allocation, and tracking.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class LiabilityType(Enum):
    """Types of liability."""
    STRICT = "strict"              # Liable regardless of fault
    NEGLIGENCE = "negligence"      # Liable for lack of care
    VICARIOUS = "vicarious"        # Liable for others' actions
    PRODUCT = "product"            # Product liability
    CONTRACTUAL = "contractual"    # Breach of contract
    STATUTORY = "statutory"        # Violation of statute


class LiabilityLevel(Enum):
    """Levels of liability exposure."""
    NONE = "none"
    MINIMAL = "minimal"
    MODERATE = "moderate"
    SIGNIFICANT = "significant"
    SEVERE = "severe"
    ABSOLUTE = "absolute"


@dataclass
class LiabilityParty:
    """Party in a liability relationship."""
    id: str
    name: str
    role: str  # operator, developer, deployer, user
    exposure: LiabilityLevel
    indemnified: bool = False
    insurance: Optional[str] = None


@dataclass
class LiabilityAssessment:
    """Liability assessment result."""
    action: str
    parties: List[LiabilityParty]
    primary_liable: Optional[str]
    liability_type: LiabilityType
    exposure_level: LiabilityLevel
    factors: List[str]
    mitigation: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


class LiabilityModel:
    """
    Liability model for AI governance.
    
    Determines and allocates liability for AI actions.
    """
    
    def __init__(self):
        self._parties: Dict[str, LiabilityParty] = {}
        self._assessments: List[LiabilityAssessment] = []
        self._allocation_rules: Dict[str, Dict[str, Any]] = {}
        self._insurance_registry: Dict[str, Dict[str, Any]] = {}
        
        # Initialize default allocation rules
        self._init_default_rules()
        
        # Statistics
        self._stats = {
            "total_assessments": 0,
            "by_type": {},
            "by_level": {},
        }
    
    def _init_default_rules(self) -> None:
        """Initialize default liability allocation rules."""
        self._allocation_rules = {
            "operator_primary": {
                "description": "Operator bears primary liability for operational decisions",
                "roles": ["operator"],
                "weight": 0.4,
            },
            "developer_design": {
                "description": "Developer liable for design defects",
                "roles": ["developer"],
                "weight": 0.3,
            },
            "deployer_integration": {
                "description": "Deployer liable for integration issues",
                "roles": ["deployer"],
                "weight": 0.2,
            },
            "shared_negligence": {
                "description": "Shared liability for negligence",
                "roles": ["operator", "developer", "deployer"],
                "weight": 0.1,
            },
        }
    
    def assess_liability(
        self,
        action: str,
        context: Dict[str, Any],
        involved_parties: Optional[List[str]] = None,
    ) -> LiabilityAssessment:
        """
        Assess liability for an action.
        
        Returns liability assessment with party allocation.
        """
        self._stats["total_assessments"] += 1
        
        # Gather parties
        parties: List[LiabilityParty] = []
        party_ids = involved_parties or list(self._parties.keys())
        
        for party_id in party_ids:
            if party_id in self._parties:
                parties.append(self._parties[party_id])
        
        # Determine liability type
        liability_type = self._determine_type(action, context)
        
        # Calculate exposure for each party
        allocations = self._allocate_liability(action, context, parties, liability_type)
        
        # Determine primary liable party
        primary_liable = None
        max_exposure = LiabilityLevel.NONE
        
        for party, exposure in allocations.items():
            if self._compare_levels(exposure, max_exposure) > 0:
                max_exposure = exposure
                primary_liable = party
        
        # Update party exposures
        for party in parties:
            if party.id in allocations:
                party.exposure = allocations[party.id]
        
        # Identify factors and mitigations
        factors = self._identify_factors(action, context, liability_type)
        mitigation = self._identify_mitigations(liability_type, parties)
        
        # Update stats
        type_key = liability_type.value
        self._stats["by_type"][type_key] = self._stats["by_type"].get(type_key, 0) + 1
        
        level_key = max_exposure.value
        self._stats["by_level"][level_key] = self._stats["by_level"].get(level_key, 0) + 1
        
        assessment = LiabilityAssessment(
            action=action,
            parties=parties,
            primary_liable=primary_liable,
            liability_type=liability_type,
            exposure_level=max_exposure,
            factors=factors,
            mitigation=mitigation,
        )
        self._assessments.append(assessment)
        
        return assessment
    
    def _determine_type(
        self,
        action: str,
        context: Dict[str, Any],
    ) -> LiabilityType:
        """Determine the type of liability for an action."""
        action_lower = action.lower()
        
        # Check for strict liability triggers
        if context.get("autonomous", False) and context.get("high_risk", False):
            return LiabilityType.STRICT
        
        # Check for product liability
        if "product" in action_lower or "deploy" in action_lower:
            return LiabilityType.PRODUCT
        
        # Check for contractual
        if context.get("under_contract", False):
            return LiabilityType.CONTRACTUAL
        
        # Check for statutory
        if context.get("regulation_applies", False):
            return LiabilityType.STATUTORY
        
        # Default to negligence
        return LiabilityType.NEGLIGENCE
    
    def _allocate_liability(
        self,
        action: str,
        context: Dict[str, Any],
        parties: List[LiabilityParty],
        liability_type: LiabilityType,
    ) -> Dict[str, LiabilityLevel]:
        """Allocate liability among parties."""
        allocations: Dict[str, LiabilityLevel] = {}
        
        for party in parties:
            base_score = 0.0
            
            # Apply allocation rules
            for rule_id, rule in self._allocation_rules.items():
                if party.role in rule.get("roles", []):
                    base_score += rule.get("weight", 0.1)
            
            # Adjust for indemnification
            if party.indemnified:
                base_score *= 0.5
            
            # Adjust for insurance
            if party.insurance:
                base_score *= 0.8
            
            # Context adjustments
            if context.get("primary_actor") == party.id:
                base_score += 0.2
            
            # Map to level
            if base_score >= 0.8:
                allocations[party.id] = LiabilityLevel.SEVERE
            elif base_score >= 0.6:
                allocations[party.id] = LiabilityLevel.SIGNIFICANT
            elif base_score >= 0.4:
                allocations[party.id] = LiabilityLevel.MODERATE
            elif base_score >= 0.2:
                allocations[party.id] = LiabilityLevel.MINIMAL
            else:
                allocations[party.id] = LiabilityLevel.NONE
        
        return allocations
    
    def _compare_levels(self, level1: LiabilityLevel, level2: LiabilityLevel) -> int:
        """Compare two liability levels. Returns >0 if level1 > level2."""
        order = list(LiabilityLevel)
        return order.index(level1) - order.index(level2)
    
    def _identify_factors(
        self,
        action: str,
        context: Dict[str, Any],
        liability_type: LiabilityType,
    ) -> List[str]:
        """Identify factors affecting liability."""
        factors = []
        
        if context.get("autonomous"):
            factors.append("Autonomous operation increases liability")
        
        if context.get("high_risk"):
            factors.append("High-risk action")
        
        if context.get("harm_occurred"):
            factors.append("Actual harm occurred")
        
        if liability_type == LiabilityType.STRICT:
            factors.append("Strict liability applies")
        
        return factors
    
    def _identify_mitigations(
        self,
        liability_type: LiabilityType,
        parties: List[LiabilityParty],
    ) -> List[str]:
        """Identify liability mitigations."""
        mitigations = []
        
        for party in parties:
            if party.insurance:
                mitigations.append(f"{party.name} has insurance coverage")
            if party.indemnified:
                mitigations.append(f"{party.name} is indemnified")
        
        return mitigations
    
    def register_party(self, party: LiabilityParty) -> None:
        """Register a liability party."""
        self._parties[party.id] = party
    
    def register_insurance(
        self,
        party_id: str,
        policy_id: str,
        coverage: Dict[str, Any],
    ) -> None:
        """Register insurance for a party."""
        if party_id in self._parties:
            self._parties[party_id].insurance = policy_id
        
        self._insurance_registry[policy_id] = {
            "party": party_id,
            "coverage": coverage,
            "registered": datetime.now().isoformat(),
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get liability model statistics."""
        return {
            **self._stats,
            "total_parties": len(self._parties),
            "insured_parties": len([p for p in self._parties.values() if p.insurance]),
            "indemnified_parties": len([p for p in self._parties.values() if p.indemnified]),
        }
