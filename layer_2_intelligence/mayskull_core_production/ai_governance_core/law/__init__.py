# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Law Module
# ═══════════════════════════════════════════════════════════════════════════════

"""
Legal models and reasoning for AI governance.

Provides jurisdiction-aware legal framework for AI actions.
"""

from .legal_model import LegalModel, LegalStatus, LegalEntity
from .jurisdiction_model import JurisdictionModel, Jurisdiction, JurisdictionLevel
from .liability_model import LiabilityModel, LiabilityType, LiabilityParty
from .accountability_model import AccountabilityModel, AccountabilityChain, Responsible
from .rights_model import RightsModel, Right, RightType
from .legal_reasoning import LegalReasoning, LegalArgument, LegalConclusion

__all__ = [
    "LegalModel",
    "LegalStatus",
    "LegalEntity",
    "JurisdictionModel",
    "Jurisdiction",
    "JurisdictionLevel",
    "LiabilityModel",
    "LiabilityType",
    "LiabilityParty",
    "AccountabilityModel",
    "AccountabilityChain",
    "Responsible",
    "RightsModel",
    "Right",
    "RightType",
    "LegalReasoning",
    "LegalArgument",
    "LegalConclusion",
]
