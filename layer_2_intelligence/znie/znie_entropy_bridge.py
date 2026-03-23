"""
ZNIE Entropy Bridge
====================
Receives external entropy signals from GDF, FFPDS, CULTURAXIS, and
ContradictionLogger and adjusts the ZNIE ScoreVector accordingly.

This bridges the stack-level modules (GDF, FFPDS, CULTURAXIS, Contradiction
Logger) into ZNIE's composite risk scoring without requiring ZNIE to depend
on those modules at import time (all inputs are float scalars or None).

Cross-integration:
  GDF.znie_entropy_contribution  (0–0.25) → NPRS boost (×25 pts max)
  FFPDS.znie_entropy_boost       (0–0.30) → NPRS boost (×20 pts max)
  CULTURAXIS.znie_weight         (0–1.0)  → NPRS boost (×15 pts max)
  ContradictionLogger.density_score()     → STD boost (×20 pts max)
  ESA.final_score                (-50–50) → ESA axis adjustment

Usage::
    from layer_2_intelligence.znie.znie_entropy_bridge import apply_entropy

    # After running ZNIEScoreEngine.compute(text):
    score_vector = engine.compute(text, sources=["reuters"])
    score_vector = apply_entropy(
        score_vector,
        gdf_entropy=0.18,           # from GDFReport.znie_entropy_contribution
        ffpds_entropy=0.22,         # from FFPEvent.znie_entropy_boost
        cx_weight=0.45,             # from CulturAxisReport.znie_weight
        contradiction_density=0.31, # from ContradictionLogger.density_score()
        esa_score=-28.0,            # from ESAProfile.final_score
    )
    print(score_vector.composite_risk, score_vector.risk_label)
"""
from __future__ import annotations

from typing import Optional

from .znie_score_engine import ScoreVector


def apply_entropy(
    vector: ScoreVector,
    gdf_entropy:            Optional[float] = None,   # 0–0.25 from GDFReport
    ffpds_entropy:          Optional[float] = None,   # 0–0.30 from FFPEvent
    cx_weight:              Optional[float] = None,   # 0–1.0 from CulturAxisReport
    contradiction_density:  Optional[float] = None,   # 0–1.0 from ContradictionLogger
    esa_score:              Optional[float] = None,   # -50 to +50 from ESAProfile
) -> ScoreVector:
    """
    Adjust a ScoreVector with external entropy signals from stack modules.

    All inputs are optional floats — pass only what's available.
    The original vector is modified in-place and returned.

    Boost formula per signal:
      NPRS += gdf_entropy   × 25   (max +6.25 pts)
      NPRS += ffpds_entropy × 20   (max +6.00 pts)
      NPRS += cx_weight     × 15   (max +15.00 pts)
      STD  += contradiction_density × 20  (max +20 pts)
      ESA  = max(0, 100 - (esa_score + 50) * 1.0)  (invert -50..+50 → 100..0)
    """

    if gdf_entropy is not None:
        boost = float(gdf_entropy) * 25.0
        vector.nprs = min(100.0, vector.nprs + boost)
        vector.nprs_components["gdf_entropy_boost"] = round(boost, 2)

    if ffpds_entropy is not None:
        boost = float(ffpds_entropy) * 20.0
        vector.nprs = min(100.0, vector.nprs + boost)
        vector.nprs_components["ffpds_entropy_boost"] = round(boost, 2)

    if cx_weight is not None:
        boost = float(cx_weight) * 15.0
        vector.nprs = min(100.0, vector.nprs + boost)
        vector.nprs_components["cx_weight_boost"] = round(boost, 2)

    if contradiction_density is not None:
        boost = float(contradiction_density) * 20.0
        vector.std = min(100.0, vector.std + boost)
        vector.std_components["contradiction_density_boost"] = round(boost, 2)

    if esa_score is not None:
        # ESA -50..+50 → ZNIE ESA 100..0 (invert and scale)
        esa_risk = (50.0 - float(esa_score))   # -50 → 100, +50 → 0
        vector.esa = min(100.0, max(0.0, esa_risk))

    return vector


def bridge_from_veritaxis_result(vector: ScoreVector, veritaxis_result) -> ScoreVector:
    """
    Convenience helper — accepts a VeritaxisBridgeResult and applies
    all available entropy signals in one call.

    Usage::
        from integration_bridge import VeritaxisBridge
        from layer_2_intelligence.znie.znie_entropy_bridge import bridge_from_veritaxis_result
        from layer_2_intelligence.znie.znie_score_engine import ZNIEScoreEngine

        vr = VeritaxisBridge().analyze(text=text, actor_name="...")
        score_vector = ZNIEScoreEngine().compute(text)
        score_vector = bridge_from_veritaxis_result(score_vector, vr)
    """
    gdf_entropy           = getattr(
        veritaxis_result.gdf_report, 'znie_entropy_contribution', None)
    ffpds_entropy         = getattr(
        veritaxis_result.ffp_event,  'znie_entropy_boost', None)
    cx_weight             = getattr(
        veritaxis_result.cx_report,  'znie_weight', None)
    esa_score             = getattr(
        getattr(veritaxis_result, 'esa_profile', None), 'final_score', None)

    # Contradiction density — only if clog was returned
    contradiction_density = None
    if veritaxis_result.contradiction_uids:
        try:
            from layer_2_intelligence.shared import ContradictionLogger
            clog = ContradictionLogger()
            # Approximate density from uid count (no persistence path available here)
            count = len(veritaxis_result.contradiction_uids)
            intent = sum(1 for uid in veritaxis_result.contradiction_uids if uid)
            contradiction_density = min(count * 0.02 + (intent / max(count, 1)) * 0.1, 1.0)
        except Exception:
            pass

    return apply_entropy(
        vector,
        gdf_entropy           = gdf_entropy,
        ffpds_entropy         = ffpds_entropy,
        cx_weight             = cx_weight,
        contradiction_density = contradiction_density,
        esa_score             = esa_score,
    )
