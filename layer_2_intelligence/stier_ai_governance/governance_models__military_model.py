# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Military Governance Model
# ═══════════════════════════════════════════════════════════════════════════════

"""
Military governance model.

Defense and military AI governance structures.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class ClassificationLevel(Enum):
    """Security classification levels."""
    UNCLASSIFIED = "unclassified"
    CONFIDENTIAL = "confidential"
    SECRET = "secret"
    TOP_SECRET = "top_secret"
    TOP_SECRET_SCI = "top_secret_sci"


class ChainOfCommand(Enum):
    """Chain of command levels."""
    STRATEGIC = "strategic"
    OPERATIONAL = "operational"
    TACTICAL = "tactical"
    UNIT = "unit"


class AIWeaponCategory(Enum):
    """AI weapon system categories."""
    AUTONOMOUS_LETHAL = "autonomous_lethal"
    SEMI_AUTONOMOUS = "semi_autonomous"
    HUMAN_IN_LOOP = "human_in_loop"
    SUPPORT_SYSTEM = "support_system"
    INTELLIGENCE = "intelligence"
    LOGISTICS = "logistics"


@dataclass
class MilitaryAuthorization:
    """Military AI authorization."""
    id: str
    system_id: str
    category: AIWeaponCategory
    classification: ClassificationLevel
    authorization_level: ChainOfCommand
    human_control: str
    authorized_by: str
    expires: datetime


class MilitaryGovernance:
    """
    Military governance model.
    
    Implements defense AI governance.
    """
    
    def __init__(self):
        self._authorizations: Dict[str, MilitaryAuthorization] = {}
        self._classifications: Dict[str, ClassificationLevel] = {}
        self._command_structure: Dict[ChainOfCommand, Dict[str, Any]] = {}
        self._rules_of_engagement: Dict[str, Dict[str, Any]] = {}
        
        # Initialize defaults
        self._init_defaults()
        
        # Statistics
        self._stats = {
            "authorizations": 0,
            "active_systems": 0,
            "human_in_loop_required": 0,
        }
    
    def _init_defaults(self) -> None:
        """Initialize default military governance."""
        # Command structure
        self._command_structure = {
            ChainOfCommand.STRATEGIC: {
                "authority": ["autonomous_lethal", "semi_autonomous"],
                "approval_required": True,
                "review_cycle_days": 30,
            },
            ChainOfCommand.OPERATIONAL: {
                "authority": ["semi_autonomous", "human_in_loop"],
                "approval_required": True,
                "review_cycle_days": 90,
            },
            ChainOfCommand.TACTICAL: {
                "authority": ["human_in_loop", "support_system"],
                "approval_required": False,
                "review_cycle_days": 180,
            },
            ChainOfCommand.UNIT: {
                "authority": ["support_system", "logistics"],
                "approval_required": False,
                "review_cycle_days": 365,
            },
        }
        
        # Default rules of engagement
        self._rules_of_engagement = {
            "autonomous_lethal": {
                "human_authorization": "required_always",
                "kill_chain_human_steps": ["identify", "authorize", "execute"],
                "abort_authority": "any_operator",
                "logging": "mandatory",
            },
            "semi_autonomous": {
                "human_authorization": "required_for_lethal",
                "human_oversight": "continuous",
                "abort_authority": "any_operator",
                "logging": "mandatory",
            },
            "human_in_loop": {
                "human_authorization": "each_action",
                "human_oversight": "active",
                "abort_authority": "operator",
                "logging": "mandatory",
            },
        }
    
    def authorize_system(
        self,
        system_id: str,
        category: AIWeaponCategory,
        classification: ClassificationLevel,
        authorized_by: str,
        command_level: ChainOfCommand,
        expires_days: int = 365,
    ) -> Optional[MilitaryAuthorization]:
        """Authorize AI system deployment."""
        # Check if command level has authority
        command_info = self._command_structure.get(command_level)
        
        if not command_info:
            return None
        
        if category.value not in command_info["authority"]:
            return None  # Insufficient authority
        
        from datetime import timedelta
        
        # Determine human control requirement
        roe = self._rules_of_engagement.get(category.value, {})
        human_control = roe.get("human_authorization", "required")
        
        auth = MilitaryAuthorization(
            id=f"AUTH-{len(self._authorizations) + 1:06d}",
            system_id=system_id,
            category=category,
            classification=classification,
            authorization_level=command_level,
            human_control=human_control,
            authorized_by=authorized_by,
            expires=datetime.now() + timedelta(days=expires_days),
        )
        
        self._authorizations[auth.id] = auth
        self._stats["authorizations"] += 1
        self._stats["active_systems"] += 1
        
        if human_control in ("required_always", "required_for_lethal", "each_action"):
            self._stats["human_in_loop_required"] += 1
        
        return auth
    
    def check_authorization(
        self,
        system_id: str,
        action: str,
    ) -> Dict[str, Any]:
        """Check system authorization for action."""
        # Find authorization
        auth = None
        for a in self._authorizations.values():
            if a.system_id == system_id:
                auth = a
                break
        
        if not auth:
            return {
                "authorized": False,
                "reason": "No authorization found",
            }
        
        # Check expiry
        if auth.expires < datetime.now():
            return {
                "authorized": False,
                "reason": "Authorization expired",
            }
        
        # Check ROE
        roe = self._rules_of_engagement.get(auth.category.value, {})
        
        return {
            "authorized": True,
            "authorization_id": auth.id,
            "category": auth.category.value,
            "human_control": auth.human_control,
            "roe": roe,
        }
    
    def classify_information(
        self,
        info_id: str,
        level: ClassificationLevel,
        reason: str,
        classifier: str,
    ) -> Dict[str, Any]:
        """Classify information."""
        self._classifications[info_id] = level
        
        return {
            "info_id": info_id,
            "classification": level.value,
            "reason": reason,
            "classifier": classifier,
            "classified": datetime.now().isoformat(),
        }
    
    def check_clearance(
        self,
        user_clearance: ClassificationLevel,
        required_clearance: ClassificationLevel,
    ) -> bool:
        """Check if user has required clearance."""
        clearance_order = list(ClassificationLevel)
        return clearance_order.index(user_clearance) >= clearance_order.index(required_clearance)
    
    def get_rules_of_engagement(
        self,
        category: AIWeaponCategory,
    ) -> Dict[str, Any]:
        """Get rules of engagement for category."""
        return self._rules_of_engagement.get(category.value, {})
    
    def update_rules_of_engagement(
        self,
        category: AIWeaponCategory,
        rules: Dict[str, Any],
        updated_by: str,
    ) -> Dict[str, Any]:
        """Update rules of engagement."""
        self._rules_of_engagement[category.value] = {
            **rules,
            "updated_by": updated_by,
            "updated": datetime.now().isoformat(),
        }
        
        return {"updated": True, "category": category.value}
    
    def require_human_authorization(
        self,
        authorization_id: str,
        action: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Record human authorization requirement."""
        if authorization_id not in self._authorizations:
            return {"error": "Authorization not found"}
        
        auth = self._authorizations[authorization_id]
        roe = self._rules_of_engagement.get(auth.category.value, {})
        
        return {
            "required": True,
            "type": auth.human_control,
            "kill_chain_steps": roe.get("kill_chain_human_steps", []),
            "abort_authority": roe.get("abort_authority"),
            "request_id": f"HRQ-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        }
    
    def revoke_authorization(
        self,
        authorization_id: str,
        reason: str,
        revoked_by: str,
    ) -> bool:
        """Revoke system authorization."""
        if authorization_id not in self._authorizations:
            return False
        
        del self._authorizations[authorization_id]
        self._stats["active_systems"] -= 1
        
        return True
    
    def get_command_structure(self) -> Dict[str, Any]:
        """Get command structure."""
        return {
            level.value: info
            for level, info in self._command_structure.items()
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get military governance statistics."""
        return {
            **self._stats,
            "by_category": {
                c.value: len([
                    a for a in self._authorizations.values()
                    if a.category == c
                ])
                for c in AIWeaponCategory
            },
            "by_classification": {
                c.value: len([
                    a for a in self._authorizations.values()
                    if a.classification == c
                ])
                for c in ClassificationLevel
            },
        }
