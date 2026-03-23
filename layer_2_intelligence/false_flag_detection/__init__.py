"""
False Flag & PsyOps Detection System (FFPDS™) v2.0
Layer 2 Intelligence Module

Cross-integration:
  - geo_pol/intel_miner : GIM narrative cross-reference
  - culturaxis          : CX flag mapping (FLAG:ZIONIST_SHIELD, FLAG:CIA_NARRATIVE, etc.)
  - znie/score_engine   : narrative entropy boost from P5/P6 scores
  - politigon/vmm       : voter manipulation ↔ PsyOp overlap
  - actor_extractor     : beneficiary actor identification
"""
__version__ = "2.0.0"

from .ffpds import (
    FFPDS,
    FFPEvent,
    FFPClassification,
    PillarScore,
    PillarStatus,
)


def get_ffpds_agent() -> dict:
    return {
        "id":      "false_flag_psyop_detector",
        "name":    "False Flag & PsyOps Detection System",
        "version": __version__,
        "capabilities": [
            "false_flag_detection",
            "psyop_analysis",
            "beneficiary_mapping",
            "narrative_contradiction",
            "historical_pattern_matching",
            "media_coordination_detection",
            "geopolitical_positioning",
        ],
        "engine": FFPDS,
    }


__all__ = ["FFPDS", "FFPEvent", "FFPClassification", "PillarScore", "get_ffpds_agent"]
