# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Rights Module
# ═══════════════════════════════════════════════════════════════════════════════

"""
Rights management for AI governance.

Data rights, privacy rights, consent, and sovereignty.
"""

from .data_rights import DataRights, DataRight, DataRightType
from .privacy_rights import PrivacyRights, PrivacyRight, PrivacyLevel
from .user_rights import UserRights, UserRight, RightScope
from .consent_model import ConsentModel, Consent, ConsentType
from .sovereignty_model import SovereigntyModel, DataSovereignty, SovereigntyLevel

__all__ = [
    "DataRights",
    "DataRight",
    "DataRightType",
    "PrivacyRights",
    "PrivacyRight",
    "PrivacyLevel",
    "UserRights",
    "UserRight",
    "RightScope",
    "ConsentModel",
    "Consent",
    "ConsentType",
    "SovereigntyModel",
    "DataSovereignty",
    "SovereigntyLevel",
]
