# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Governance Models Module
# ═══════════════════════════════════════════════════════════════════════════════

"""
Governance models for different organizational contexts.

Tailored governance structures for various domains.
"""

from .corporate_model import CorporateGovernance, BoardStructure, CommitteeType
from .public_sector_model import PublicSectorGovernance, PublicAccountability, TransparencyLevel
from .research_model import ResearchGovernance, EthicsReview, IRBStatus
from .military_model import MilitaryGovernance, ClassificationLevel, ChainOfCommand
from .open_system_model import OpenSystemGovernance, CommunityGovernance, ConsensusMechanism
from .hybrid_model import HybridGovernance, GovernanceBlend, DomainMapping

__all__ = [
    "CorporateGovernance",
    "BoardStructure",
    "CommitteeType",
    "PublicSectorGovernance",
    "PublicAccountability",
    "TransparencyLevel",
    "ResearchGovernance",
    "EthicsReview",
    "IRBStatus",
    "MilitaryGovernance",
    "ClassificationLevel",
    "ChainOfCommand",
    "OpenSystemGovernance",
    "CommunityGovernance",
    "ConsensusMechanism",
    "HybridGovernance",
    "GovernanceBlend",
    "DomainMapping",
]
