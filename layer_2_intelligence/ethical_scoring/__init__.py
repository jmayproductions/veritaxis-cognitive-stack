"""
Ethical Systems Audit (ESA) v3.4 — Layer 2 Intelligence Module

Score range: -50 to +50 (decay, SRI-weighted, uncertainty-indexed)
20+ axes across: Truth/Transparency, Harm Reduction, Financial Ethics,
Power Accountability, Cultural Respect, Systemic Justice.

Cross-integration:
  - SMIM           : WEA (Wealth Ethics Axis) feeds ESA financial_ethics category
  - Politigon CCHI : donor_vote_alignment, dark_money_funding modifiers
  - FININT/WFI     : financial_opacity, tax_evasion modifiers
  - FFPDS          : fabricated_evidence, suppression_of_evidence on FFP score > 0.5
  - CULTURAXIS     : trauma_weaponization, culture_vulture/vampire from CX flags
  - ZNIE           : narrative suppression weight as sri adjustment
"""
__version__ = "3.4.0"

from .esa import (
    EthicalSystemsAudit, ESAProfile, ESAModifier, ESACategory, ESA_MODIFIERS,
    ReligiousEthicsModifier, ReligiousEthicsSignal, ReligiousEthicsModifierResult,
)

__all__ = [
    "EthicalSystemsAudit",
    "ESAProfile",
    "ESAModifier",
    "ESACategory",
    "ESA_MODIFIERS",
    "ReligiousEthicsModifier",
    "ReligiousEthicsSignal",
    "ReligiousEthicsModifierResult",
]
