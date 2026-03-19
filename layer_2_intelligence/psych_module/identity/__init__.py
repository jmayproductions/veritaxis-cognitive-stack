"""
Identity Module for PSYCH_MODULE.

Provides narrative analysis, polarization modeling,
and mega-identity construction engines.
"""

from .narrative import (
    NarrativeType,
    NarrativeTheme,
    WorldviewType,
    PersonalNarrative,
    NarrativeConflict,
    NARRATIVE_ARCHETYPES,
    NarrativeAnalyzer,
)

from .polarization import (
    PolarizationType,
    EchoChamberStrength,
    EchoChamber,
    PolarizationProfile,
    BeliefSystem,
    POLARIZATION_MECHANISMS,
    PolarizationAnalyzer,
)

from .mega_identity import (
    IdentityFusionLevel,
    IdentityThreatType,
    IdentityComponent,
    MegaIdentity,
    SharedReality,
    MegaIdentityEngine,
)

__all__ = [
    # Narrative
    "NarrativeType",
    "NarrativeTheme",
    "WorldviewType",
    "PersonalNarrative",
    "NarrativeConflict",
    "NARRATIVE_ARCHETYPES",
    "NarrativeAnalyzer",
    # Polarization
    "PolarizationType",
    "EchoChamberStrength",
    "EchoChamber",
    "PolarizationProfile",
    "BeliefSystem",
    "POLARIZATION_MECHANISMS",
    "PolarizationAnalyzer",
    # Mega-Identity
    "IdentityFusionLevel",
    "IdentityThreatType",
    "IdentityComponent",
    "MegaIdentity",
    "SharedReality",
    "MegaIdentityEngine",
]
