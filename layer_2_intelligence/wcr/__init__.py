"""
WCR-100 v1.0 — Warfare Confidence Rating System
================================================

Quantifies perceived + structural likelihood of "winning" conflict.

Formula:
    WCR = (NI × 0.20) + (AS × 0.20) + (PR × 0.15) + (RC × 0.15) +
          (ML × 0.10) + (EI × 0.10) + (GI × 0.10)
    
    Then apply failsafe modifiers:
    - Overconfidence: If NI > ML by 30+, subtract 10-20
    - Isolation: If AS < 30, cap WCR at 65
    - Multi-front: If surrounded, subtract 5-15

Components:
    NI (20%) — Narrative Invincibility (myth, media, victory framing)
    AS (20%) — Ally Shield (alliances, treaties, nuclear umbrella)
    PR (15%) — Proxy Network (militia, influence ops, intelligence)
    RC (15%) — Resource Control (energy, food, materials)
    ML (10%) — Military Logistics (supply, deployment, tech)
    EI (10%) — Economic Insulation (sanctions, currency, trade)
    GI (10%) — Geographic Insulation (terrain, depth, exposure)

Output Tiers:
    FRAGILE           0-30   — Collapse risk
    DEFENSIVE_ONLY    30-50  — Can defend, can't project
    REGIONAL_CONTENDER 50-70  — Moderate confidence
    MAJOR_POWER        70-85  — High confidence
    GLOBAL_DOMINANCE   85-100 — Superpower confidence

Example Ratings:
    USA    ≈ 92 (Global Dominance)
    Russia ≈ 74 (Major Power, strained)
    Israel ≈ 80 (Elite tactics, limited depth)
    Ukraine ≈ 66 (Resilient but dependent)

Integrations:
    - WARTRAD-X: Warfare doctrine, psychology, GPI
    - UNPS: Nation profiles, capabilities
    - GECSP: Strategic pressure points

Usage:
    from layer_2_intelligence.wcr import quick_wcr
    
    rating = quick_wcr("united states")
    print(f"{rating.country_name}: {rating.adjusted_score}/100")
    print(f"Tier: {rating.tier.value}")
    print(rating.summary())
"""

from pathlib import Path
from typing import Dict, Optional

# Import models
from .models import (
    ConfidenceTier,
    ComponentCategory,
    WCRComponents,
    NarrativeProfile,
    AllyShield,
    ProxyNetwork,
    WCRModifiers,
    WCRRating,
)

# Import engine
from .engine import WCREngine

# Import agents
from .agents import (
    NarrativeAgent,
    AllyAgent,
    ProxyAgent,
    ResourceAgent,
    LogisticsAgent,
    EconomicAgent,
    GeoInsulationAgent,
    SynthesisAgent,
    WCROrchestrator,
)

__version__ = "1.0.0"

__all__ = [
    # Enums
    "ConfidenceTier",
    "ComponentCategory",
    # Models
    "WCRComponents",
    "NarrativeProfile",
    "AllyShield",
    "ProxyNetwork",
    "WCRModifiers",
    "WCRRating",
    # Engine
    "WCREngine",
    # Agents
    "NarrativeAgent",
    "AllyAgent",
    "ProxyAgent",
    "ResourceAgent",
    "LogisticsAgent",
    "EconomicAgent",
    "GeoInsulationAgent",
    "SynthesisAgent",
    "WCROrchestrator",
    # Helpers
    "quick_wcr",
    "quick_tier",
    "quick_components",
    "version_info",
    "print_info",
]


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def quick_wcr(country_name: str, data_dir: Optional[str] = None) -> Optional[WCRRating]:
    """
    Quick WCR rating generation.
    
    Args:
        country_name: Nation to analyze
        data_dir: Optional data directory (defaults to geo_pol/)
    
    Returns:
        WCRRating object with complete analysis
    
    Example:
        >>> rating = quick_wcr("united states")
        >>> print(f"{rating.country_name}: {rating.adjusted_score}/100")
        United States: 92.0/100
    """
    orchestrator = WCROrchestrator(data_dir)
    return orchestrator.run_full_analysis(country_name)


def quick_tier(country_name: str, data_dir: Optional[str] = None) -> str:
    """
    Get confidence tier only.
    
    Args:
        country_name: Nation to analyze
        data_dir: Optional data directory
    
    Returns:
        Tier name (FRAGILE, DEFENSIVE_ONLY, etc.)
    
    Example:
        >>> quick_tier("russia")
        'MAJOR_POWER'
    """
    rating = quick_wcr(country_name, data_dir)
    if not rating:
        return "UNKNOWN"
    return rating.tier.value.upper()


def quick_components(country_name: str, data_dir: Optional[str] = None) -> Dict[str, float]:
    """
    Get all component scores as dict.
    
    Args:
        country_name: Nation to analyze
        data_dir: Optional data directory
    
    Returns:
        Dict with NI, AS, PR, RC, ML, EI, GI scores
    
    Example:
        >>> components = quick_components("israel")
        >>> print(f"NI: {components['NI']}, AS: {components['AS']}")
        NI: 90.0, AS: 95.0
    """
    rating = quick_wcr(country_name, data_dir)
    if not rating:
        return {}
    
    return {
        "NI": rating.components.ni,
        "AS": rating.components.as_score,
        "PR": rating.components.pr,
        "RC": rating.components.rc,
        "ML": rating.components.ml,
        "EI": rating.components.ei,
        "GI": rating.components.gi,
        "RAW_WCR": rating.raw_score,
        "ADJUSTED_WCR": rating.adjusted_score,
        "TIER": rating.tier.value,
    }


def version_info() -> Dict[str, any]:
    """
    Get WCR system version and capabilities.
    
    Returns:
        Dict with version, components, agents, tiers
    
    Example:
        >>> info = version_info()
        >>> print(f"WCR v{info['version']}")
        WCR v1.0.0
    """
    return {
        "version": __version__,
        "system": "Warfare Confidence Rating (WCR-100)",
        "components": [
            "NI (Narrative Invincibility)",
            "AS (Ally Shield)",
            "PR (Proxy Network)",
            "RC (Resource Control)",
            "ML (Military Logistics)",
            "EI (Economic Insulation)",
            "GI (Geographic Insulation)",
        ],
        "agents": 8,  # 7 component + 1 synthesis
        "tiers": list(ConfidenceTier),
        "scoring_range": "0-100",
        "integration": ["WARTRAD-X", "UNPS", "GECSP"],
        "modifiers": ["Overconfidence", "Isolation", "Multi-front"],
    }


def print_info():
    """Print WCR system information."""
    info = version_info()
    
    print("=" * 60)
    print(f"{info['system']} v{info['version']}")
    print("=" * 60)
    print()
    
    print("COMPONENTS (7):")
    for comp in info["components"]:
        print(f"  - {comp}")
    print()
    
    print("TIERS (5):")
    for tier in info["tiers"]:
        print(f"  - {tier.value.upper()}")
    print()
    
    print("INTEGRATIONS:")
    for system in info["integration"]:
        print(f"  - {system}")
    print()
    
    print("FAILSAFE MODIFIERS:")
    for mod in info["modifiers"]:
        print(f"  - {mod}")
    print()
    
    print("USAGE:")
    print("  from layer_2_intelligence.wcr import quick_wcr")
    print("  rating = quick_wcr('united states')")
    print("  print(f'{rating.country_name}: {rating.adjusted_score}/100')")
    print()
