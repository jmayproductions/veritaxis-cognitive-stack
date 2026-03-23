# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Identity Module
# ═══════════════════════════════════════════════════════════════════════════════

"""
Identity management for distributed intelligence.
"""

from .identity_engine import IdentityEngine
from .identity_registry import IdentityRegistry
from .credential_model import CredentialModel
from .identity_verification import IdentityVerification
from .identity_sovereignty import IdentitySovereignty

__all__ = [
    "IdentityEngine",
    "IdentityRegistry",
    "CredentialModel",
    "IdentityVerification",
    "IdentitySovereignty",
]
