"""
CULTURAXIS v5.70 — Cultural Context & Narrative Fallacy Detection Engine
Layer 2 Intelligence Module

580 fallacies (CX001–CX580) + 24 FALLAXCORE classical fallacies (FX001–FX024).
Covers: geopolitical forensics, media manipulation, corporate power, climate denial,
surveillance capitalism, voting rights, labor rights, social justice, EA/longtermism,
rationalist cult logic, cancel culture, virtue signaling, and more.

Cross-integration:
  - FFPDS™       : CX flags map to false flag pillar boosts
  - GIM           : narrative decoding cultural fallacy layer
  - ZNIE          : severity-weighted entropy (CRITICAL=0.35, HIGH=0.25 per active CX)
  - FallaxCore    : classical fallacy ↔ cultural fallacy bridge (fallaxcore_adapter)
  - ESA           : culture_vulture / trauma_weaponization ethical modifiers
  - Politigon PVI : performative virtue mapping
"""
__version__ = "5.70.0"

from .fallacy_engine import (
    CulturaxisEngine,
    CulturAxisDetector,
    NarrativeFallacy,
    NarrativeFlag,
    SanityProbe,
    SeverityLevel,
    RegionTag,
    CULTURAXIS_FALLACIES,
    FallacyDetectionResult,
    CulturaxisAnalysisResult,
    AnalysisResult,
    get_culturaxis_engine,
    format_analysis_report,
)

# Backwards-compat alias (prior code used CulturAxisEngine)
CulturAxisEngine = CulturaxisEngine


def get_culturaxis_agent() -> dict:
    return {
        "id":      "culturaxis_narrative_analyst",
        "name":    "CULTURAXIS Narrative Fallacy Detector",
        "version": __version__,
        "fallacy_count": len(CULTURAXIS_FALLACIES),
        "capabilities": [
            "narrative_fallacy_detection",
            "cultural_context_analysis",
            "geopolitical_forensics",
            "media_manipulation_detection",
            "corporate_power_analysis",
            "climate_disinformation",
            "surveillance_capitalism",
            "voting_rights_forensics",
            "labor_rights_forensics",
            "zionist_shield_detection",
            "humanitarian_cover_detection",
            "regime_change_framing",
            "manufactured_consensus",
            "trauma_weaponization",
            "expert_capture",
            "false_flag_flag_mapping",
            "fallaxcore_classical_fallacies",
        ],
        "engine": CulturaxisEngine,
        "fallacies": list(CULTURAXIS_FALLACIES.keys()),
    }


__all__ = [
    "CulturaxisEngine",
    "CulturAxisEngine",       # alias
    "CulturAxisDetector",
    "NarrativeFallacy",
    "NarrativeFlag",
    "SanityProbe",
    "SeverityLevel",
    "RegionTag",
    "CULTURAXIS_FALLACIES",
    "FallacyDetectionResult",
    "CulturaxisAnalysisResult",
    "AnalysisResult",
    "get_culturaxis_engine",
    "format_analysis_report",
    "get_culturaxis_agent",
]
