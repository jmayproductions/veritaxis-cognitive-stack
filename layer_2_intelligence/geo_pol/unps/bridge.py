"""
UNPS Bridge — SCIPS DIO ↔ NationProfile Adapter
================================================
Utilities for converting between SCIPS DynamicIntelligenceObjects and UNPS
NationProfiles, and for synchronising scores between the two systems.

Functions
---------
dio_to_profile(dio)
    Full conversion: DIO → NationProfile (deep-copies all SCIPS layers,
    seeds 5 UNPS layers, runs recompute_all).

sync_scips_scores(dio, profile)
    One-way sync: pull fresh SCIPS scores from a DIO into an existing
    NationProfile (non-destructive — UNPS layers are unchanged).

extract_dio_updates(profile)
    Produce a flat ``{field_path: value}`` dict compatible with
    ``DIO.apply_update()`` from the current UNPS profile layer state.
    Useful for pushing UNPS intelligence back into a DIO.

SCIPSToUNPSBridge
    Stateful bridge class that holds a reference to both objects and
    keeps them in sync across learning cycles.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Dict, Any

from .profile import NationProfile

if TYPE_CHECKING:
    from ..scips.dio import DynamicIntelligenceObject


# ---------------------------------------------------------------------------
# Standalone conversion helpers
# ---------------------------------------------------------------------------

def dio_to_profile(
    dio: "DynamicIntelligenceObject",
    run_recompute: bool = True,
) -> NationProfile:
    """
    Full conversion from a SCIPS DIO to a UNPS NationProfile.

    Steps:
      1. Build NationProfile via ``NationProfile.from_dio(dio)``
         (deep-copies all 10 SCIPS layers and seeds the 5 UNPS layers).
      2. Optionally runs ``recompute_all()`` to populate all metric scores.

    Parameters
    ----------
    dio
        Source DynamicIntelligenceObject.
    run_recompute
        If True (default), runs ``recompute_all()`` immediately so all
        UNPSMetrics and MasterMetrics are populated.

    Returns
    -------
    NationProfile
    """
    profile = NationProfile.from_dio(dio)
    if run_recompute:
        profile.recompute_all()
    return profile


def sync_scips_scores(
    dio: "DynamicIntelligenceObject",
    profile: NationProfile,
) -> None:
    """
    Pull the latest SCIPS scores from a DIO into an existing NationProfile.

    Does NOT modify any UNPS layers — only overwrites ``profile.scips_scores``
    with a deep copy of ``dio.scores``.
    """
    import copy
    profile.scips_scores = copy.deepcopy(dio.scores)


def extract_dio_updates(profile: NationProfile) -> Dict[str, Any]:
    """
    Produce a flat dict of ``{layer.field: value}`` updates compatible with
    ``DIO.apply_update()``.

    Only includes the 10 SCIPS layer fields — not the 5 UNPS-only layers.
    Useful for pushing UNPS-derived intelligence updates back into a live DIO.

    This is intentionally conservative: only unambiguously mappable scalar
    fields are exported.
    """
    updates: Dict[str, Any] = {}

    # Political
    pol = profile.political
    updates.update({
        "political.regime_stability_index":     pol.regime_stability_index,
        "political.power_concentration_score":  pol.power_concentration_score,
        "political.electoral_integrity":        pol.electoral_integrity,
        "political.corruption_perception_index": pol.corruption_perception_index,
        "political.judicial_independence":      pol.judicial_independence,
        "political.succession_certainty":       pol.succession_certainty,
        "political.military_in_politics":       pol.military_in_politics,
    })

    # Economic
    ec = profile.economic
    updates.update({
        "economic.gdp_usd":         ec.gdp_usd,
        "economic.gini_coefficient": ec.gini_coefficient,
        "economic.inflation_rate":  ec.inflation_rate,
        "economic.unemployment_rate": ec.unemployment_rate,
        "economic.debt_to_gdp":     ec.debt_to_gdp,
        "economic.sanction_exposure": ec.sanction_exposure,
    })

    # Military
    mil = profile.military
    updates.update({
        "military.nuclear_capability":       mil.nuclear_capability,
        "military.cyber_offense_score":      mil.cyber_offense_score,
        "military.cyber_defense_score":      mil.cyber_defense_score,
        "military.power_projection_capability": mil.power_projection_capability,
        "military.domestic_insurgency_risk": mil.domestic_insurgency_risk,
    })

    # Media
    med = profile.media
    updates.update({
        "media.state_media_control_score":  med.state_media_control_score,
        "media.censorship_index":           med.censorship_index,
        "media.press_freedom_index":        med.press_freedom_index,
        "media.disinformation_activity_score": med.disinformation_activity_score,
    })

    # Current state
    cs = profile.current_state
    updates.update({
        "current_state.political_crisis_flag":       cs.political_crisis_flag,
        "current_state.economic_crisis_flag":        cs.economic_crisis_flag,
        "current_state.military_conflict_active":    cs.military_conflict_active,
        "current_state.humanitarian_crisis_level":   cs.humanitarian_crisis_level,
        "current_state.coup_risk_12m":               cs.coup_risk_12m,
        "current_state.mass_mobilization_risk_12m":  cs.mass_mobilization_risk_12m,
        "current_state.elite_defection_risk":        cs.elite_defection_risk,
    })

    # Trajectory
    tr = profile.trajectory
    updates.update({
        "trajectory.stability_trend":          tr.stability_trend,
        "trajectory.economic_trend":           tr.economic_trend,
        "trajectory.collapse_probability_5yr": tr.collapse_probability_5yr,
        "trajectory.ascent_probability_5yr":   tr.ascent_probability_5yr,
    })

    return updates


# ---------------------------------------------------------------------------
# Stateful Bridge Class
# ---------------------------------------------------------------------------

class SCIPSToUNPSBridge:
    """
    Stateful bidirectional bridge between a SCIPS DIO and a UNPS NationProfile.

    Keeps both objects in sync across learning cycles:
      • ``ingest_dio_update(dio)`` → refresh profile from latest DIO state.
      • ``push_to_dio(dio)``       → write UNPS-derived updates back into DIO.
      • ``recompute()``            → rerun all profile scoring.

    Typical usage::

        bridge = SCIPSToUNPSBridge.from_dio(dio)
        bridge.recompute()
        print(bridge.profile.summary())

        # After a SCIPS learning cycle updates the DIO:
        bridge.ingest_dio_update(dio)
        bridge.recompute()
        print(bridge.profile.master_metrics.to_dict())
    """

    def __init__(self, profile: NationProfile) -> None:
        self.profile = profile
        self._sync_count = 0

    @classmethod
    def from_dio(
        cls,
        dio: "DynamicIntelligenceObject",
        recompute: bool = True,
    ) -> "SCIPSToUNPSBridge":
        """Build the bridge from a DIO (cold start)."""
        profile = dio_to_profile(dio, run_recompute=recompute)
        return cls(profile)

    def ingest_dio_update(self, dio: "DynamicIntelligenceObject") -> None:
        """
        Refresh SCIPS-layer data from a (possibly updated) DIO.

        Deep-copies the 10 SCIPS layers from the DIO into the profile.
        UNPS-only layers (identity, historical_timeline, etc.) are preserved.
        """
        import copy
        p = self.profile
        p.origin            = copy.deepcopy(dio.origin)
        p.political         = copy.deepcopy(dio.political)
        p.economic          = copy.deepcopy(dio.economic)
        p.ideological       = copy.deepcopy(dio.ideological)
        p.military          = copy.deepcopy(dio.military)
        p.media             = copy.deepcopy(dio.media)
        p.population        = copy.deepcopy(dio.population)
        p.foreign_relations = copy.deepcopy(dio.foreign_relations)
        p.current_state     = copy.deepcopy(dio.current_state)
        p.trajectory        = copy.deepcopy(dio.trajectory)
        p.scips_scores      = copy.deepcopy(dio.scores)
        p.confidence        = getattr(dio, "confidence", p.confidence)
        p.update_count      += 1
        self._sync_count    += 1

    def push_to_dio(self, dio: "DynamicIntelligenceObject") -> int:
        """
        Write UNPS-derived field updates back into a DIO via ``apply_update()``.
        Returns the count of fields applied.
        """
        updates = extract_dio_updates(self.profile)
        return dio.apply_update(updates)

    def recompute(self) -> None:
        """Rerun all scoring on the profile."""
        self.profile.recompute_all()

    @property
    def sync_count(self) -> int:
        return self._sync_count
