"""
WARTRAD-X v1.0.0 — Warfare Tradition + Strategic Geography Profiling System
============================================================================

Comprehensive nation warfare profiling system that answers:
- WHO THEY ARE (Identity Layer — civilization, religion, culture)
- WHY THEY FIGHT (Generational Trauma Stack — foundational + modern trauma)
- HOW THEY FIGHT (Warfare Doctrine DNA — historical + modern styles)
- PSYCHOLOGICAL MAKEUP (Risk tolerance, time horizon, escalation)
- GEOGRAPHIC POWER (GPI — importance, defense, offense, terrain)
- WHERE THEY BREAK (Pressure Points — vulnerabilities)
- FRIENDS AND ENEMIES (Alliance Matrix)
- MODERN WAR OUTLOOK (War likelihood, escalation, resilience)

USAGE:
    from layer_2_intelligence.wartrad import WARTRADOrchestrator
    
    orchestrator = WARTRADOrchestrator()
    profile = orchestrator.run_full_analysis("United States")
    
    print(profile.summary())
    print(f"GPI Composite: {profile.geography.composite_power_score():.1f}/100")
    print(f"War Likelihood: {profile.war_outlook.war_likelihood_index:.1f}/100")
    print(f"Threat Level: {profile.war_outlook.overall_threat_level()}")

INTEGRATION:
- Consumes SCIPS (power scores)
- Consumes UNPS (nation profiles)
- Consumes TPINS (relationship graph)

SCORING:
- All metrics 0-100 for consistency
- GPI: importance + defense + offense + terrain
- Trauma: event severity × recency × mythologization
- Psychology: risk, time horizon, escalation, narrative control
- War Outlook: likelihood, escalation, resilience, expansion
"""

__version__ = "1.0.0"
__author__ = "Veritaxis Intelligence Systems"


# ============================================================================
# ENUMERATIONS
# ============================================================================

from .models import (
    CivilizationalRoot,
    EmpireLineage,
    ReligionType,
    CulturalAxis,
    TraumaType,
    HistoricalWarfareStyle,
    ModernDoctrine,
    TacticalBias,
    TerrainType,
)


# ============================================================================
# DATA MODELS (8 COMPONENTS)
# ============================================================================

from .models import (
    # Component 1: Identity
    IdentityLayer,
    
    # Component 2: Trauma
    TraumaEvent,
    GenerationalTrauma,
    
    # Component 3: Doctrine
    WarfareDoctrine,
    
    # Component 4: Psychology
    PsychologicalProfile,
    
    # Component 5: Geography
    GeographicPowerIndex,
    
    # Component 6: Pressure Points
    PressurePoint,
    StrategicPressurePoints,
    
    # Component 7: Alliances
    AllianceMatrix,
    
    # Component 8: War Outlook
    WarOutlook,
    
    # Complete Profile
    WARTRADProfile,
)


# ============================================================================
# ENGINE
# ============================================================================

from .engine import WARTRADEngine


# ============================================================================
# AGENTS (5-AGENT SWARM)
# ============================================================================

from .agents import (
    HistoryAgent,
    CultureAgent,
    GeoAgent,
    DoctrineAgent,
    SynthesisAgent,
    WARTRADOrchestrator,
)


# ============================================================================
# PUBLIC API
# ============================================================================

__all__ = [
    # Version
    "__version__",
    
    # Enums (9)
    "CivilizationalRoot",
    "EmpireLineage",
    "ReligionType",
    "CulturalAxis",
    "TraumaType",
    "HistoricalWarfareStyle",
    "ModernDoctrine",
    "TacticalBias",
    "TerrainType",
    
    # Models (11)
    "IdentityLayer",
    "TraumaEvent",
    "GenerationalTrauma",
    "WarfareDoctrine",
    "PsychologicalProfile",
    "GeographicPowerIndex",
    "PressurePoint",
    "StrategicPressurePoints",
    "AllianceMatrix",
    "WarOutlook",
    "WARTRADProfile",
    
    # Engine (1)
    "WARTRADEngine",
    
    # Agents (6)
    "HistoryAgent",
    "CultureAgent",
    "GeoAgent",
    "DoctrineAgent",
    "SynthesisAgent",
    "WARTRADOrchestrator",
]


# ============================================================================
# QUICK START HELPERS
# ============================================================================

def quick_profile(country_name: str, data_dir: str = None) -> WARTRADProfile:
    """
    Quick profile generation for a nation.
    
    Args:
        country_name: Nation to profile (e.g., "United States")
        data_dir: Optional path to data directory
    
    Returns:
        Complete WARTRADProfile
    
    Example:
        >>> from layer_2_intelligence.wartrad import quick_profile
        >>> usa = quick_profile("United States")
        >>> print(usa.summary())
        >>> print(f"Threat Level: {usa.war_outlook.overall_threat_level()}")
    """
    orchestrator = WARTRADOrchestrator(data_dir)
    return orchestrator.run_full_analysis(country_name)


def quick_summary(country_name: str, data_dir: str = None) -> str:
    """
    Generate one-line summary of nation's warfare profile.
    
    Args:
        country_name: Nation to profile
        data_dir: Optional path to data directory
    
    Returns:
        One-paragraph summary string
    
    Example:
        >>> from layer_2_intelligence.wartrad import quick_summary
        >>> print(quick_summary("Russia"))
    """
    profile = quick_profile(country_name, data_dir)
    return profile.summary()


def quick_gpi(country_name: str, data_dir: str = None) -> dict:
    """
    Get Geographic Power Index scores only.
    
    Args:
        country_name: Nation to analyze
        data_dir: Optional path to data directory
    
    Returns:
        Dict with importance, defense, offense, composite scores
    
    Example:
        >>> from layer_2_intelligence.wartrad import quick_gpi
        >>> usa_gpi = quick_gpi("United States")
        >>> print(f"Composite: {usa_gpi['composite']:.1f}/100")
    """
    from pathlib import Path
    engine = WARTRADEngine(Path(data_dir) if data_dir else None)
    engine.load_unps_data()
    
    country_key = country_name.lower()
    if country_key not in engine.unps_data:
        return {}
    
    country_data = engine.unps_data[country_key]
    gpi = engine.calculate_gpi(country_data)
    
    return {
        "composite": gpi.composite_power_score(),
        "importance": gpi.importance_score,
        "defense": gpi.defensive_strength,
        "offense": gpi.offensive_projection,
        "terrain": [t.value for t in gpi.terrain_types],
        "choke_points": gpi.choke_points_controlled,
    }


# Add helpers to __all__
__all__.extend([
    "quick_profile",
    "quick_summary",
    "quick_gpi",
])


# ============================================================================
# MODULE INFO
# ============================================================================

def version_info() -> dict:
    """Get WARTRAD-X version and component info."""
    return {
        "version": __version__,
        "components": 8,
        "agents": 5,
        "enums": 9,
        "models": 11,
        "scoring_range": "0-100",
        "integration": ["SCIPS", "UNPS", "TPINS"],
    }


def print_info():
    """Print WARTRAD-X system information."""
    info = version_info()
    
    print("=" * 60)
    print(f"WARTRAD-X v{info['version']}")
    print("Warfare Tradition + Strategic Geography Profiling System")
    print("=" * 60)
    print(f"Components: {info['components']}")
    print(f"Agents: {info['agents']}")
    print(f"Data Models: {info['models']}")
    print(f"Enumerations: {info['enums']}")
    print(f"Scoring Range: {info['scoring_range']}")
    print(f"Integration: {', '.join(info['integration'])}")
    print("=" * 60)


__all__.extend(["version_info", "print_info"])
