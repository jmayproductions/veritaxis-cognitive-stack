# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Protocols Module
# ═══════════════════════════════════════════════════════════════════════════════

"""
Protocols for distributed intelligence.
"""

from .federation_protocol import FederationProtocol
from .cognition_protocol import CognitionProtocol
from .trust_protocol import TrustProtocol
from .governance_protocol import GovernanceProtocol
from .compliance_protocol import ComplianceProtocol

__all__ = [
    "FederationProtocol",
    "CognitionProtocol",
    "TrustProtocol",
    "GovernanceProtocol",
    "ComplianceProtocol",
]
