"""
Socioeconomic Mobility & Impact Module (SMIM) v2.1
Layer 2 Intelligence Module

Cross-integration:
  - ESA             : WEA feeds wealth_ethics_axis; esa_modifiers auto-generated
  - financial_systems: WFI/obfuscation → harmful_wealth_use + transparency penalties
  - Politigon CCHI  : donor capture → mobility_impact penalty
  - ZNIE            : community exploitation weight
"""
__version__ = "2.1.0"

from .smim import SMIM, SMIMProfile, SMIMAxes

__all__ = ["SMIM", "SMIMProfile", "SMIMAxes"]
