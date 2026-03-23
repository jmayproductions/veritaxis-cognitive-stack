"""
Nation Fingerprint Template (NFT) v2.0
Layer 2 Intelligence — M-189
55-component nation profiling + POMDP belief states.
Spec: MODULE_REGISTRY.md M-189, nations.md, Nation Module.md
Wave 27: +Energy, +Environment, +Health, +FinancialIntel, +InfoWarfare, +Diaspora
"""

__version__ = "2.0.0"
__module__  = "nation_fingerprint"
__layer__   = 2

from .nation_fingerprint_engine import (
    # Core profiler
    NationProfiler,
    create_nation_profiler,
    get_nation_fingerprint,

    # Models
    NationFingerprint,
    POMDPState,
    FingerprintComparator,

    # Pre-built profiles + POMDP factories
    NATION_PROFILES,
    build_nation_pomdp,

    # Component catalogs (original 37)
    ALL_COMPONENTS,
    GOVERNANCE_COMPONENTS,
    ECONOMY_COMPONENTS,
    MILITARY_COMPONENTS,
    CULTURE_COMPONENTS,
    MEDIA_COMPONENTS,
    DEMOGRAPHICS_COMPONENTS,
    ALLIANCE_COMPONENTS,
    # Wave 27 additions (+18)
    ENERGY_COMPONENTS,
    ENVIRONMENT_COMPONENTS,
    HEALTH_COMPONENTS,
    FINANCIAL_INTEL_COMPONENTS,
    INFORMATION_WARFARE_COMPONENTS,
    DIASPORA_COMPONENTS,
)

__all__ = [
    "NationProfiler", "create_nation_profiler", "get_nation_fingerprint",
    "NationFingerprint", "POMDPState", "FingerprintComparator",
    "NATION_PROFILES", "build_nation_pomdp",
    # Component catalogs
    "ALL_COMPONENTS", "GOVERNANCE_COMPONENTS", "ECONOMY_COMPONENTS",
    "MILITARY_COMPONENTS", "CULTURE_COMPONENTS", "MEDIA_COMPONENTS",
    "DEMOGRAPHICS_COMPONENTS", "ALLIANCE_COMPONENTS",
    "ENERGY_COMPONENTS", "ENVIRONMENT_COMPONENTS", "HEALTH_COMPONENTS",
    "FINANCIAL_INTEL_COMPONENTS", "INFORMATION_WARFARE_COMPONENTS", "DIASPORA_COMPONENTS",
]
