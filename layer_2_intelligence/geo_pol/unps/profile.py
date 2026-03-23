"""
UNPS NationProfile — Master Intelligence Object
================================================
``NationProfile`` is the top-level living data structure of UNPS v1.0.

It holds all 15 intelligence layers, all extended metric scores, all 6 Master
Metrics, and a NationGraph.  It can be constructed from:

  • A SCIPS ``DynamicIntelligenceObject`` (most common)
  • A nation name (builds the DIO internally via SCIPSEngine)
  • Scratch (all layers default-initialised)

After construction, ``recompute_all()`` runs all domain scoring functions and
assembles the Master Metrics.

Temporal tracking:
  ``apply_update(field_updates)`` accepts dotted-path {layer}.{field} dicts
  identical to DIO.apply_update(), but covering all 15 layers.
  ``snapshot()`` captures a lightweight ``ProfileSnapshot`` before each mutation.

Serialisation:
  ``to_dict()`` produces a full JSON-safe dict.
  ``summary()`` produces a formatted intelligence brief.

Usage::

    from layer_2_intelligence.geo_pol.unps.profile import NationProfile

    profile = NationProfile.from_registry("united states")
    profile.recompute_all()
    print(profile.summary())

    profile.apply_update({
        "instability_pressure.economic_stress_index": 0.75,
        "power_structure.corruption_index": 0.6,
    })
    profile.recompute_all()
    print(profile.master_metrics.to_dict())
"""

from __future__ import annotations

import copy
import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, TYPE_CHECKING

# SCIPS layers
from ..scips.layers import (
    OriginLayer,
    PoliticalLayer,
    EconomicLayer,
    IdeologicalLayer,
    MilitaryLayer,
    MediaLayer,
    PopulationLayer,
    ForeignRelationsLayer,
    CurrentStateLayer,
    TrajectoryLayer,
)
from ..scips.algorithms import compute_all_scores

# UNPS layers
from .layers import (
    IdentityLayer,
    HistoricalTimelineLayer,
    PowerStructureLayer,
    PerceptionFractureLayer,
    InstabilityPressureLayer,
)

# UNPS metrics
from .metrics import (
    MasterMetrics,
    UNPSMetrics,
    compute_historical_stability,
    compute_conflict_frequency,
    compute_shadow_power,
    compute_institutional_integrity,
    compute_dependency_risk,
    compute_strategic_resource,
    compute_social_stability,
    compute_inequality_index,
    compute_demographic_pressure,
    compute_narrative_control,
    compute_information_openness,
    compute_propaganda_intensity,
    compute_asymmetric_capability,
    compute_defense_readiness,
    compute_global_influence,
    compute_alliance_stability,
    compute_geopolitical_risk,
    compute_narrative_volatility,
    compute_crisis_probability,
    compute_internal_fracture_index,
    compute_belief_divergence,
    compute_information_isolation,
    compute_iai,
    compute_collapse_risk,
    compute_master_metrics,
)

# UNPS graph
from .graph import NationGraph, build_nation_graph


if TYPE_CHECKING:
    from ..scips.dio import DynamicIntelligenceObject, SCIPSScores


# ---------------------------------------------------------------------------
# ProfileSnapshot — lightweight temporal record
# ---------------------------------------------------------------------------

@dataclass
class ProfileSnapshot:
    """
    Point-in-time snapshot of a NationProfile's computed scores.

    Only stores the computed scores (not the full 15-layer state) to keep
    memory overhead low for large fleets of nation profiles.
    """

    timestamp: datetime
    layer_hash: str             # SHA-256 of all 15 layers' JSON repr
    master_metrics: Dict[str, float]
    unps_scores: Dict[str, float]
    scips_scores: Dict[str, float]
    update_count: int = 0
    notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp":      self.timestamp.isoformat(),
            "layer_hash":     self.layer_hash,
            "master_metrics": self.master_metrics,
            "unps_scores":    self.unps_scores,
            "scips_scores":   self.scips_scores,
            "update_count":   self.update_count,
            "notes":          self.notes,
        }


# ---------------------------------------------------------------------------
# NationProfile
# ---------------------------------------------------------------------------

class NationProfile:
    """
    Master intelligence object for UNPS v1.0 — a living nation model.

    Attributes
    ----------
    nation_name : str
    origin, political, economic, ideological, military, media,
    population, foreign_relations, current_state, trajectory :
        The 10 SCIPS intelligence layers.
    identity, historical_timeline, power_structure,
    perception_fracture, instability_pressure :
        The 5 new UNPS intelligence layers.
    scips_scores : Optional[SCIPSScores]
    unps_metrics : UNPSMetrics
    master_metrics : MasterMetrics
    graph : NationGraph
    confidence : float (0-1)
    created_at, last_updated : datetime
    update_count : int
    history : List[ProfileSnapshot]
    """

    MAX_HISTORY = 100

    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------

    def __init__(self, nation_name: str = "Unknown") -> None:
        self.nation_name = nation_name

        # --- SCIPS layers (10) -------------------------------------------
        self.origin            = OriginLayer()
        self.political         = PoliticalLayer()
        self.economic          = EconomicLayer()
        self.ideological       = IdeologicalLayer()
        self.military          = MilitaryLayer()
        self.media             = MediaLayer()
        self.population        = PopulationLayer()
        self.foreign_relations = ForeignRelationsLayer()
        self.current_state     = CurrentStateLayer()
        self.trajectory        = TrajectoryLayer()

        # --- UNPS layers (5) ---------------------------------------------
        self.identity             = IdentityLayer()
        self.historical_timeline  = HistoricalTimelineLayer()
        self.power_structure      = PowerStructureLayer()
        self.perception_fracture  = PerceptionFractureLayer()
        self.instability_pressure = InstabilityPressureLayer()

        # --- Scores ------------------------------------------------------
        self.scips_scores:  Optional["SCIPSScores"] = None
        self.unps_metrics   = UNPSMetrics()
        self.master_metrics = MasterMetrics()

        # --- Graph -------------------------------------------------------
        self.graph = NationGraph()

        # --- Metadata ----------------------------------------------------
        self.confidence    = 0.5
        self.created_at    = datetime.now()
        self.last_updated  = datetime.now()
        self.update_count  = 0
        self.history: List[ProfileSnapshot] = []

    # ------------------------------------------------------------------
    # Layer routing map for apply_update()
    # ------------------------------------------------------------------

    @property
    def _layer_map(self) -> Dict[str, Any]:
        return {
            "origin":             self.origin,
            "political":          self.political,
            "economic":           self.economic,
            "ideological":        self.ideological,
            "military":           self.military,
            "media":              self.media,
            "population":         self.population,
            "foreign_relations":  self.foreign_relations,
            "current_state":      self.current_state,
            "trajectory":         self.trajectory,
            "identity":           self.identity,
            "historical_timeline": self.historical_timeline,
            "power_structure":    self.power_structure,
            "perception_fracture": self.perception_fracture,
            "instability_pressure": self.instability_pressure,
        }

    # ------------------------------------------------------------------
    # Class-method constructors
    # ------------------------------------------------------------------

    @classmethod
    def from_dio(
        cls,
        dio: "DynamicIntelligenceObject",
        nation_name: str = "",
    ) -> "NationProfile":
        """
        Build a NationProfile from a SCIPS DynamicIntelligenceObject.

        Deep-copies all 10 SCIPS layers so the profile is independent
        of the source DIO — mutations to one don't affect the other.
        """
        profile = cls(nation_name=nation_name or dio.name)

        # Deep-copy the 10 SCIPS layers from the DIO
        profile.origin            = copy.deepcopy(dio.origin)
        profile.political         = copy.deepcopy(dio.political)
        profile.economic          = copy.deepcopy(dio.economic)
        profile.ideological       = copy.deepcopy(dio.ideological)
        profile.military          = copy.deepcopy(dio.military)
        profile.media             = copy.deepcopy(dio.media)
        profile.population        = copy.deepcopy(dio.population)
        profile.foreign_relations = copy.deepcopy(dio.foreign_relations)
        profile.current_state     = copy.deepcopy(dio.current_state)
        profile.trajectory        = copy.deepcopy(dio.trajectory)

        # Copy SCIPS scores
        profile.scips_scores = copy.deepcopy(dio.scores)

        # Seed UNPS layers from available data
        profile._seed_unps_layers_from_dio(dio)

        # Transfer metadata
        profile.confidence   = getattr(dio, "confidence", 0.5)
        profile.created_at   = getattr(dio, "created_at", datetime.now())
        profile.update_count = getattr(dio, "update_count", 0)

        return profile

    @classmethod
    def from_registry(cls, nation_name: str) -> "NationProfile":
        """
        Build a NationProfile directly from the nations registry.

        Internally constructs a SCIPSEngine, builds the DIO, and then
        calls from_dio().  Requires the geo_pol package to be properly
        installed and the registry to contain the nation.
        """
        from ..scips.engine import SCIPSEngine
        engine = SCIPSEngine()
        dio = engine.build_dio(nation_name)
        return cls.from_dio(dio, nation_name=nation_name)

    def _seed_unps_layers_from_dio(self, dio: "DynamicIntelligenceObject") -> None:
        """
        Seed the 5 UNPS layers with best-available data from the DIO entity.
        Uses getattr with defaults throughout to handle sparse registry data.
        """
        e   = dio.entity
        att = getattr(e, "attributes", {})
        pol = self.political

        # --- IdentityLayer ---
        ident = self.identity
        ident.country_name = dio.name

        gov_type = pol.government_type.lower()
        if "democracy" in gov_type:
            ident.governing_model = "liberal_democracy"
        elif "authoritar" in gov_type or "one-party" in gov_type or "single" in gov_type:
            ident.governing_model = "authoritarian"
        elif "monarchy" in gov_type:
            ident.governing_model = "constitutional_monarchy"
        elif "theocracy" in gov_type or "Islamic Republic" in pol.government_type:
            ident.governing_model = "theocracy"
        else:
            ident.governing_model = "hybrid"

        # ISO codes from entity if available
        iso = getattr(e, "iso_codes", {})
        ident.iso_alpha2  = iso.get("alpha2", "")
        ident.iso_alpha3  = iso.get("alpha3", "")
        ident.iso_numeric = iso.get("numeric", "")

        civil_legacy = self.origin.civilizational_legacy.lower()
        if "west" in civil_legacy or "liberal" in civil_legacy:
            ident.civilizational_cluster = "western"
        elif "confucian" in civil_legacy or "sinic" in civil_legacy or "chinese" in civil_legacy:
            ident.civilizational_cluster = "sinic"
        elif "orthodox" in civil_legacy or "slavic" in civil_legacy or "russian" in civil_legacy:
            ident.civilizational_cluster = "slavic-orthodox"
        elif "islamic" in civil_legacy or "muslim" in civil_legacy:
            ident.civilizational_cluster = "islamic"
        elif "indic" in civil_legacy or "hindu" in civil_legacy:
            ident.civilizational_cluster = "indic"
        else:
            ident.civilizational_cluster = "hybrid"

        # Soft power brand from entity soft_power_score (0-1 → 0-100)
        sp = getattr(self.ideological, "soft_power_score", 0.3)
        ident.soft_power_brand_score = sp * 100.0

        # --- HistoricalTimelineLayer ---
        ht = self.historical_timeline
        ht.formative_trauma_score = self.origin.historical_trauma_index
        ht.civilizational_continuity_score = self.origin.cultural_continuity_score

        # --- PowerStructureLayer ---
        ps = self.power_structure
        ps.head_of_state       = pol.head_of_state
        ps.head_of_government  = pol.head_of_government
        ps.judiciary_independence = pol.judicial_independence
        ps.military_in_politics   = pol.military_in_politics

        # Corruption: CPI is 0-100 (100=clean), we need 0-1 (1=corrupt)
        raw_cpi = getattr(pol, "corruption_perception_index", 50.0)
        ps.corruption_index = max(0.0, min(1.0, 1.0 - raw_cpi / 100.0))

        ps.elite_cohesion = getattr(pol, "succession_certainty", 0.5)
        ps.succession_crisis_risk = 1.0 - getattr(pol, "regime_stability_index", 0.5)

        # --- PerceptionFractureLayer ---
        pf = self.perception_fracture
        pf.ethnic_fracture_index    = self.population.ethnic_fragmentation_index
        pf.religious_fracture_index = getattr(self.population, "religious_diversity_index", 0.0)
        pf.political_polarization   = max(0.0, 1.0 - pol.legislative_effectiveness)
        pf.media_echo_chambers      = self.media.censorship_index
        pf.disinformation_saturation = self.media.disinformation_activity_score
        pf.official_vs_street_narrative_gap = max(
            0.0, 1.0 - self.ideological.internal_narrative_coherence
        )

        # --- InstabilityPressureLayer ---
        ilp = self.instability_pressure
        ec  = self.economic
        cs  = self.current_state

        # Economic stress proxy
        infl_stress = min(ec.inflation_rate / 50.0, 1.0)
        unemp_stress = min(ec.unemployment_rate / 30.0, 1.0)
        debt_stress  = min(ec.debt_to_gdp / 2.0, 1.0)
        ilp.economic_stress_index = (infl_stress + unemp_stress + debt_stress) / 3.0

        ilp.political_instability_index = max(
            0.0, 1.0 - pol.regime_stability_index
        )
        ilp.external_pressure_index = ec.sanction_exposure
        ilp.humanitarian_stress = cs.humanitarian_crisis_level / 5.0
        ilp.security_apparatus_loyalty = pol.regime_stability_index  # proxy
        ilp.legitimacy_deficit = max(0.0, 1.0 - pol.electoral_integrity)
        ilp.narrative_collapse_risk = max(
            0.0, 1.0 - self.ideological.internal_narrative_coherence
        )

    # ------------------------------------------------------------------
    # Recomputation
    # ------------------------------------------------------------------

    def recompute_all(self) -> None:
        """
        Run all scoring functions across all 15 layers and assemble Master Metrics.

        Mutates ``self.unps_metrics``, ``self.master_metrics``, and
        (optionally) ``self.scips_scores`` with fresh values.
        """
        # --- SCIPS scores (CSS, PCI, IRS, IFS, SIS) ----------------------
        scips_dict = compute_all_scores(
            political         = self.political,
            economic          = self.economic,
            ideological       = self.ideological,
            military          = self.military,
            media             = self.media,
            population        = self.population,
            foreign_relations = self.foreign_relations,
            current_state     = self.current_state,
        )
        if self.scips_scores is not None:
            for k, v in scips_dict.items():
                if hasattr(self.scips_scores, k):
                    setattr(self.scips_scores, k, v)
        css = scips_dict.get("css", 0.0)
        pci = scips_dict.get("pci", 0.0)
        irs = scips_dict.get("irs", 0.0)
        ifs = scips_dict.get("ifs", 0.0)
        sis = scips_dict.get("sis", 0.0)

        # --- UNPS extended domain scores ---------------------------------
        m = self.unps_metrics

        m.historical_stability_score = compute_historical_stability(self.historical_timeline)
        m.conflict_frequency_index   = compute_conflict_frequency(self.historical_timeline)

        m.shadow_power_score          = compute_shadow_power(self.power_structure)
        m.institutional_integrity_score = compute_institutional_integrity(
            self.power_structure, self.political
        )

        m.dependency_risk_index   = compute_dependency_risk(self.economic)
        m.strategic_resource_score = compute_strategic_resource(self.economic)

        m.social_stability_score    = compute_social_stability(self.population, self.economic)
        m.inequality_index          = compute_inequality_index(self.economic, self.population)
        m.demographic_pressure_score = compute_demographic_pressure(self.population)

        m.narrative_control_index    = compute_narrative_control(self.media)
        m.information_openness_score = compute_information_openness(self.media)
        m.propaganda_intensity_score = compute_propaganda_intensity(self.media, self.ideological)

        m.asymmetric_capability_index = compute_asymmetric_capability(self.military)
        m.defense_readiness_score     = compute_defense_readiness(self.military)

        m.global_influence_score  = compute_global_influence(self.foreign_relations, self.military)
        m.alliance_stability_index = compute_alliance_stability(self.foreign_relations)
        m.geopolitical_risk_score  = compute_geopolitical_risk(self.foreign_relations, self.current_state)

        m.narrative_volatility_score = compute_narrative_volatility(self.media, self.current_state)
        m.crisis_probability         = compute_crisis_probability(self.current_state, self.instability_pressure)

        m.internal_fracture_index     = compute_internal_fracture_index(self.perception_fracture)
        m.belief_divergence_score     = compute_belief_divergence(self.perception_fracture)
        m.information_isolation_score = compute_information_isolation(self.perception_fracture)

        m.iai_score          = compute_iai(self.instability_pressure)
        m.collapse_risk_score = compute_collapse_risk(
            self.instability_pressure, self.political, self.economic
        )
        m.computed_at = datetime.now()

        # --- Master Metrics ----------------------------------------------
        gls = getattr(self.scips_scores, "gls", None)
        self.master_metrics = compute_master_metrics(
            css=css, pci=pci, irs=irs, ifs=ifs, sis=sis,
            shadow_power          = m.shadow_power_score,
            institutional_integrity = m.institutional_integrity_score,
            global_influence      = m.global_influence_score,
            alliance_stability    = m.alliance_stability_index,
            geopolitical_risk     = m.geopolitical_risk_score,
            iai                   = m.iai_score,
            collapse_risk         = m.collapse_risk_score,
            internal_fracture     = m.internal_fracture_index,
            belief_divergence     = m.belief_divergence_score,
            information_isolation = m.information_isolation_score,
            defense_readiness     = m.defense_readiness_score,
            asymmetric_capability = m.asymmetric_capability_index,
            social_stability      = m.social_stability_score,
            narrative_control     = m.narrative_control_index,
            propaganda_intensity  = m.propaganda_intensity_score,
            trajectory_confidence   = self.trajectory.trajectory_confidence,
            collapse_probability_5yr = self.trajectory.collapse_probability_5yr,
            ascent_probability_5yr   = self.trajectory.ascent_probability_5yr,
            stability_trend = self.trajectory.stability_trend,
            economic_trend  = self.trajectory.economic_trend,
            power_trend     = self.trajectory.power_trend,
        )

        # --- Refresh graph from foreign relations -------------------------
        self.graph = build_nation_graph(
            self.nation_name,
            self.foreign_relations,
        )

        self.last_updated = datetime.now()

    # ------------------------------------------------------------------
    # Temporal mutation
    # ------------------------------------------------------------------

    def snapshot(self, notes: str = "") -> ProfileSnapshot:
        """Capture a timestamped snapshot of the current computed state."""
        raw_layers = {
            "origin": str(self.origin),
            "political": str(self.political),
            "economic": str(self.economic),
            "ideological": str(self.ideological),
            "military": str(self.military),
            "media": str(self.media),
            "population": str(self.population),
            "foreign_relations": str(self.foreign_relations),
            "current_state": str(self.current_state),
            "trajectory": str(self.trajectory),
            "identity": str(self.identity),
            "historical_timeline": str(self.historical_timeline),
            "power_structure": str(self.power_structure),
            "perception_fracture": str(self.perception_fracture),
            "instability_pressure": str(self.instability_pressure),
        }
        layer_hash = hashlib.sha256(
            json.dumps(raw_layers, sort_keys=True, default=str).encode()
        ).hexdigest()[:16]

        snap = ProfileSnapshot(
            timestamp      = datetime.now(),
            layer_hash     = layer_hash,
            master_metrics = self.master_metrics.to_dict(),
            unps_scores    = self.unps_metrics.to_dict(),
            scips_scores   = (self.scips_scores.to_dict()
                              if self.scips_scores else {}),
            update_count   = self.update_count,
            notes          = notes,
        )
        self.history.append(snap)
        if len(self.history) > self.MAX_HISTORY:
            self.history = self.history[-self.MAX_HISTORY:]
        return snap

    def apply_update(self, field_updates: Dict[str, Any]) -> int:
        """
        Apply a batch of field updates to one or more layers.

        Keys must be dotted paths:  ``"layer_name.field_name"``
        or bare field names (searched across all layers if no dot).

        Returns the count of fields successfully updated.
        """
        self.snapshot(notes="pre-update snapshot")
        applied = 0
        layer_map = self._layer_map

        for key, value in field_updates.items():
            if "." in key:
                layer_name, field_name = key.split(".", 1)
                layer = layer_map.get(layer_name)
                if layer is not None and hasattr(layer, field_name):
                    setattr(layer, field_name, value)
                    applied += 1
            else:
                # Search all layers
                for layer in layer_map.values():
                    if hasattr(layer, key):
                        setattr(layer, key, value)
                        applied += 1
                        break

        self.update_count += 1
        self.last_updated  = datetime.now()
        return applied

    def score_delta(self, other: "NationProfile") -> Dict[str, float]:
        """
        Compare Master Metrics between this profile and another.
        Returns {metric_name: self_value - other_value} for all 6 master metrics
        plus composite.
        """
        a = self.master_metrics.to_dict()
        b = other.master_metrics.to_dict()
        return {k: round(a.get(k, 0.0) - b.get(k, 0.0), 2) for k in a
                if isinstance(a.get(k), float)}

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> Dict[str, Any]:
        """Full JSON-safe serialisation of the NationProfile."""
        from dataclasses import asdict

        def _safe_asdict(obj: Any) -> Any:
            try:
                return asdict(obj)
            except Exception:
                return str(obj)

        return {
            "nation_name":    self.nation_name,
            "confidence":     self.confidence,
            "created_at":     self.created_at.isoformat(),
            "last_updated":   self.last_updated.isoformat(),
            "update_count":   self.update_count,

            "layers": {
                "origin":              _safe_asdict(self.origin),
                "political":           _safe_asdict(self.political),
                "economic":            _safe_asdict(self.economic),
                "ideological":         _safe_asdict(self.ideological),
                "military":            _safe_asdict(self.military),
                "media":               _safe_asdict(self.media),
                "population":          _safe_asdict(self.population),
                "foreign_relations":   _safe_asdict(self.foreign_relations),
                "current_state":       _safe_asdict(self.current_state),
                "trajectory":          _safe_asdict(self.trajectory),
                "identity":            self.identity.to_dict(),
                "historical_timeline": self.historical_timeline.to_dict(),
                "power_structure":     self.power_structure.to_dict(),
                "perception_fracture": self.perception_fracture.to_dict(),
                "instability_pressure": self.instability_pressure.to_dict(),
            },

            "scips_scores":   self.scips_scores.to_dict() if self.scips_scores else None,
            "unps_metrics":   self.unps_metrics.to_dict(),
            "master_metrics": self.master_metrics.to_dict(),

            "graph":          self.graph.to_dict(),
            "history_count":  len(self.history),
        }

    def summary(self) -> str:
        """
        Formatted intelligence brief for terminal / log output.
        Covers all 15 layers, SCIPS scores, UNPS extended scores, and Master Metrics.
        """
        mm  = self.master_metrics
        unm = self.unps_metrics
        sc  = self.scips_scores
        ins = self.instability_pressure

        lines = [
            f"╔══════ UNPS v1.0 ▸ {self.nation_name.upper()} {'═' * max(0, 42 - len(self.nation_name))}",
            f"║  Confidence  : {self.confidence * 100:.0f}%  │  "
            f"Updated: {self.last_updated.strftime('%Y-%m-%d %H:%M')}  │  "
            f"Cycle #{self.update_count}",
            "╠══ MASTER METRICS ═══════════════════════════════════",
            f"║  Stability    : {mm.stability_score:>6.1f} / 100",
            f"║  Power        : {mm.power_score:>6.1f} / 100",
            f"║  Influence    : {mm.influence_score:>6.1f} / 100",
            f"║  Risk         : {mm.risk_score:>6.1f} / 100",
            f"║  Trajectory   : {mm.trajectory_score:>6.1f} / 100",
            f"║  Fracture     : {mm.fracture_score:>6.1f} / 100",
            f"║  ─────────────────────────────────────────────",
            f"║  Composite    : {mm.composite:>6.1f} / 100",
        ]

        if sc is not None:
            lines += [
                "╠══ SCIPS SCORES ══════════════════════════════════════",
                f"║  CSS  Country Stability   : {sc.css:>6.1f}",
                f"║  PCI  Power Centralization: {sc.pci:>6.1f}",
                f"║  IRS  Influence Reach     : {sc.irs:>6.1f}",
                f"║  IFS  Internal Fracture   : {sc.ifs:>6.1f}",
                f"║  SIS  Strategic Importance: {sc.sis:>6.1f}",
            ]
            if sc.gls is not None:
                lines.append(f"║  GLS  Baseline            : {sc.gls:>6.1f}")

        lines += [
            "╠══ UNPS EXTENDED SCORES ══════════════════════════════",
            f"║  Historical Stability      : {unm.historical_stability_score:>5.1f}",
            f"║  Conflict Frequency        : {unm.conflict_frequency_index:>5.1f}",
            f"║  Shadow Power              : {unm.shadow_power_score:>5.1f}",
            f"║  Institutional Integrity   : {unm.institutional_integrity_score:>5.1f}",
            f"║  Social Stability          : {unm.social_stability_score:>5.1f}",
            f"║  Inequality Index          : {unm.inequality_index:>5.1f}",
            f"║  Demographic Pressure      : {unm.demographic_pressure_score:>5.1f}",
            f"║  Narrative Control         : {unm.narrative_control_index:>5.1f}",
            f"║  Information Openness      : {unm.information_openness_score:>5.1f}",
            f"║  Propaganda Intensity      : {unm.propaganda_intensity_score:>5.1f}",
            f"║  Asymmetric Capability     : {unm.asymmetric_capability_index:>5.1f}",
            f"║  Defense Readiness         : {unm.defense_readiness_score:>5.1f}",
            f"║  Global Influence          : {unm.global_influence_score:>5.1f}",
            f"║  Alliance Stability        : {unm.alliance_stability_index:>5.1f}",
            f"║  Geopolitical Risk         : {unm.geopolitical_risk_score:>5.1f}",
            f"║  Narrative Volatility      : {unm.narrative_volatility_score:>5.1f}",
            f"║  Crisis Probability        : {unm.crisis_probability:>5.1f}",
            f"║  Internal Fracture (RFPWS) : {unm.internal_fracture_index:>5.1f}",
            f"║  Belief Divergence (CIVWS) : {unm.belief_divergence_score:>5.1f}",
            f"║  Information Isolation     : {unm.information_isolation_score:>5.1f}",
            "╠══ INSTABILITY PRESSURE SYSTEM ══════════════════════",
            f"║  IAI  Instability Accumulated : {unm.iai_score:>5.1f} / 100",
            f"║  Collapse Risk (<12m)         : {unm.collapse_risk_score:>5.1f} / 100",
            f"║  Forecast                     : {ins.short_term_stability_forecast}",
            f"║  Triggers (E/P/N/X)           : "
            f"{'⚠' if ins.economic_trigger_breached  else '─'} "
            f"{'⚠' if ins.political_trigger_breached else '─'} "
            f"{'⚠' if ins.narrative_trigger_breached else '─'} "
            f"{'⚠' if ins.external_trigger_breached  else '─'}",
            "╠══ IDENTITY ══════════════════════════════════════════",
            f"║  Civ Cluster  : {self.identity.civilizational_cluster or 'unknown'}",
            f"║  Gov Model    : {self.identity.governing_model or 'unknown'}",
            f"║  Origin Type  : {self.identity.origin_type or 'unknown'}",
            "╠══ GRAPH ═════════════════════════════════════════════",
            f"║  Nodes: {self.graph.node_count}  │  Edges: {self.graph.edge_count}",
            "╚══════════════════════════════════════════════════════",
        ]
        return "\n".join(lines)
