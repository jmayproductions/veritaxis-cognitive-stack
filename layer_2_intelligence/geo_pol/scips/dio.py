"""
SCIPS Dynamic Intelligence Object (DIO)
========================================
The DIO is the core living data structure of SCIPS.  It wraps a static
``GeopoliticalEntity`` profile from the nations registry and adds:

  • Ten structured intelligence layers (see layers.py)
  • Five computed SCIPS scores (CSS, PCI, IRS, IFS, SIS)
  • An optional GLS baseline from the existing GLSEngine
  • A rolling snapshot history for temporal delta computation
  • Metadata: confidence, update count, creation time

Philosophy
----------
The DIO never modifies the underlying ``GeopoliticalEntity`` — it is read-only
at construction and used only to *seed* the initial layer values.  All live
updates flow through ``apply_update()`` which writes to specific layer fields.

The snapshot history implements the "past → present → trajectory → probable
futures" temporal model described in the SCIPS spec.

Usage
-----
::

    from layer_2_intelligence.geo_pol.nations_registry import get
    from layer_2_intelligence.geo_pol.scips.dio import DynamicIntelligenceObject

    entity = get("united_states")
    dio = DynamicIntelligenceObject.from_entity(entity)
    print(dio.summary())
    dio.recompute_scores()
    print(dio.scores)
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from ..models.entity import GeopoliticalEntity
from .layers import (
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
    LAYER_NAMES,
)
from .algorithms import compute_all_scores


# ---------------------------------------------------------------------------
# Supporting dataclasses
# ---------------------------------------------------------------------------

@dataclass
class SCIPSScores:
    """Five SCIPS algorithm scores plus an optional GLS anchor."""

    css: float = 0.0   # Country Stability Score        (0-100)
    pci: float = 0.0   # Power Centralization Index     (0-100)
    irs: float = 0.0   # Influence Reach Score          (0-100)
    ifs: float = 0.0   # Internal Fracture Score        (0-100)
    sis: float = 0.0   # Strategic Importance Score     (0-100)
    gls: Optional[float] = None  # GLSEngine baseline (injected by SCIPSEngine)
    computed_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "css": self.css,
            "pci": self.pci,
            "irs": self.irs,
            "ifs": self.ifs,
            "sis": self.sis,
            "gls": self.gls,
            "computed_at": self.computed_at.isoformat(),
        }

    @property
    def composite(self) -> float:
        """
        Simple composite SCIPS score (0–100).

        Favours stability (CSS) and strategic importance (SIS) — the two scores
        most useful for high-level ranking.  Penalises fracture (IFS).

        composite = 0.30*CSS + 0.25*SIS + 0.20*IRS - 0.15*IFS + 0.10*(100-PCI)
        """
        return round(
            0.30 * self.css
            + 0.25 * self.sis
            + 0.20 * self.irs
            - 0.15 * self.ifs
            + 0.10 * (100.0 - self.pci),
            2,
        )


@dataclass
class DIOSnapshot:
    """
    A timestamped point-in-time snapshot of a DIO's computed scores.

    Snapshots are lightweight — they store scores and a hash of layer state,
    not a full copy of all layer fields (which would be memory-expensive for
    large fleets of nation DIOs).
    """

    timestamp: datetime
    layer_hash: str         # SHA-256 of the JSON representation of all layers
    scores: SCIPSScores
    update_count: int = 0   # which update cycle this snapshot was taken after
    notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp.isoformat(),
            "layer_hash": self.layer_hash,
            "scores": self.scores.to_dict(),
            "update_count": self.update_count,
            "notes": self.notes,
        }


# ---------------------------------------------------------------------------
# DIO — Dynamic Intelligence Object
# ---------------------------------------------------------------------------

class DynamicIntelligenceObject:
    """
    Living country intelligence profile.

    Constructed from a static ``GeopoliticalEntity`` via ``from_entity()``.
    After construction it is independent — the underlying entity is only
    referenced for read operations during seeding.
    """

    # Maximum snapshot history to retain per DIO (FIFO)
    MAX_HISTORY = 100

    def __init__(self, entity: GeopoliticalEntity) -> None:
        self.entity: GeopoliticalEntity = entity
        self.name: str = entity.name

        # --- Ten intelligence layers -----------------------------------------
        self.origin           = OriginLayer()
        self.political        = PoliticalLayer()
        self.economic         = EconomicLayer()
        self.ideological      = IdeologicalLayer()
        self.military         = MilitaryLayer()
        self.media            = MediaLayer()
        self.population       = PopulationLayer()
        self.foreign_relations = ForeignRelationsLayer()
        self.current_state    = CurrentStateLayer()
        self.trajectory       = TrajectoryLayer()

        # --- Computed scores -------------------------------------------------
        self.scores = SCIPSScores()

        # --- Temporal history -----------------------------------------------
        self.history: List[DIOSnapshot] = []

        # --- Metadata --------------------------------------------------------
        self.created_at  = datetime.now()
        self.last_updated = datetime.now()
        self.update_count = 0
        self.confidence   = 0.5   # starts at 50% — agents push this up as data arrives

    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------

    @classmethod
    def from_entity(cls, entity: GeopoliticalEntity) -> "DynamicIntelligenceObject":
        """
        Seed a DIO from an existing ``GeopoliticalEntity`` profile.

        Fields are mapped from the entity's registry data to the appropriate
        layer.  Where a registry field has no direct layer equivalent it is
        stored in layer.attributes or silently skipped — the design assumption
        is that agents will later fill in the gaps with higher-fidelity data.
        """
        dio = cls(entity)
        dio._seed_from_entity(entity)
        return dio

    def _seed_from_entity(self, e: GeopoliticalEntity) -> None:
        """Apply entity fields to layer defaults. Called once at construction."""

        # --- PoliticalLayer --------------------------------------------------
        self.political.government_type    = getattr(e, "government_type", "") or ""
        self.political.head_of_state      = getattr(e, "head_of_state", "") or ""
        self.political.head_of_government = getattr(e, "head_of_government", "") or ""
        psi = getattr(e, "political_stability_index", None)
        if psi is not None:
            self.political.regime_stability_index = float(psi)

        # --- EconomicLayer ---------------------------------------------------
        gdp = getattr(e, "gdp", None) or getattr(e, "gdp_usd", None)
        if gdp is not None:
            self.economic.gdp_usd = float(gdp)
        gdppc = getattr(e, "gdp_per_capita", None)
        if gdppc is not None:
            self.economic.gdp_per_capita = float(gdppc)
        for field_name in ("gdp_growth_rate", "unemployment_rate", "inflation_rate"):
            val = getattr(e, field_name, None)
            if val is not None:
                setattr(self.economic, field_name, float(val))
        gini = getattr(e, "gini_coefficient", None)
        if gini is not None:
            self.economic.gini_coefficient = float(gini)
        major_industries = getattr(e, "major_industries", None)
        if major_industries:
            self.economic.major_sectors = list(major_industries)
        cbdc = getattr(e, "cbdc_status", None)
        if cbdc:
            self.economic.cbdc_status = str(cbdc)
        crypto = getattr(e, "crypto_adoption_index", None)
        if crypto is not None:
            self.economic.crypto_adoption_index = float(crypto)

        # --- MilitaryLayer ---------------------------------------------------
        milexp = getattr(e, "military_expenditure", None)
        if milexp is not None:
            self.military.military_budget_usd = float(milexp)
        milpct = getattr(e, "military_expenditure_pct_gdp", None)
        if milpct is not None:
            self.military.military_budget_pct_gdp = float(milpct)
        amil = getattr(e, "active_military_personnel", None)
        if amil is not None:
            self.military.active_personnel = int(amil)
        nuclear = getattr(e, "nuclear_capability", None)
        if nuclear is not None:
            self.military.nuclear_capability = bool(nuclear)
        cyber_rank = getattr(e, "cyber_defense_ranking", None)
        if cyber_rank is not None:
            # Invert rank to 0-1 (rank 1 = 1.0, rank 100 = 0.0)
            self.military.cyber_defense_score = max(0.0, 1.0 - (cyber_rank - 1) / 99.0)
        cyber_atk = getattr(e, "cyber_attack_frequency", None)
        if cyber_atk is not None:
            # Higher frequency → higher offense score (0-1, capped)
            self.military.cyber_offense_score = min(float(cyber_atk) / 100.0, 1.0)

        # --- IdeologicalLayer ------------------------------------------------
        languages = getattr(e, "official_languages", None)
        if languages:
            self.ideological.primary_languages = list(languages)
        religions = getattr(e, "major_religions", None)
        if religions:
            self.ideological.major_religions = list(religions)

        # --- PopulationLayer -------------------------------------------------
        pop = getattr(e, "population", None)
        if pop is not None:
            self.population.total_population = int(pop)
        litrate = getattr(e, "literacy_rate", None)
        if litrate is not None:
            self.population.literacy_rate = float(litrate) if litrate <= 1.0 else float(litrate) / 100.0
        hdi = getattr(e, "human_development_index", None)
        if hdi is not None:
            self.population.human_development_index = float(hdi)
        lifexp = getattr(e, "life_expectancy", None)
        if lifexp is not None:
            self.population.life_expectancy = float(lifexp)
        gini2 = getattr(e, "gini_coefficient", None)
        if gini2 is not None:
            self.economic.gini_coefficient = float(gini2)
        ethnic = getattr(e, "ethnic_groups", None)
        if ethnic:
            self.population.key_ethnic_groups = list(ethnic)

        # --- ForeignRelationsLayer -------------------------------------------
        alliances = getattr(e, "major_alliances", None)
        if alliances:
            self.foreign_relations.alliances = list(alliances)
        diprel = getattr(e, "diplomatic_relations", None)
        if diprel:
            self.foreign_relations.contested_relationships = list(diprel)
        un_mem = getattr(e, "un_membership", None)
        if un_mem is not None:
            # If entity is flagged as UNSC P5 it would be in attributes
            self.foreign_relations.un_security_council_permanent = bool(
                (getattr(e, "attributes", {}) or {}).get("unsc_p5", False)
            )

        # --- Energy / resources → EconomicLayer -----------------------------
        energy_sources = getattr(e, "energy_sources", None)
        if energy_sources:
            if not self.economic.key_exports:
                self.economic.key_exports = list(energy_sources)
        nat_res = getattr(e, "natural_resources", None)
        if nat_res:
            # High natural resource richness → some resource dependency
            self.economic.resource_dependency = min(len(list(nat_res)) * 0.05, 0.8)
        water = getattr(e, "water_stress_level", None)
        if water and isinstance(water, str):
            water_map = {
                "Low": 0.1, "Low-Medium": 0.2, "Medium": 0.4,
                "Medium-High": 0.6, "High": 0.8, "Extremely High": 0.95,
            }
            # High water stress → current state risk
            stress = water_map.get(water, 0.3)
            if stress >= 0.6:
                self.current_state.notes = f"Water stress: {water}"

        # --- Trade partners → ForeignRelationsLayer --------------------------
        trade_partners = getattr(e, "trade_partners", None)
        if trade_partners:
            for tp in list(trade_partners)[:5]:
                if isinstance(tp, str):
                    self.foreign_relations.bilateral_trade_dependencies[tp] = 0.10

        # --- Internet penetration → PopulationLayer --------------------------
        inet = getattr(e, "internet_penetration", None)
        if inet is not None:
            val = float(inet) if float(inet) <= 1.0 else float(inet) / 100.0
            self.media.social_media_penetration = val

        # GI seed confidence based on data richness
        field_count = sum(1 for attr in dir(e) if not attr.startswith("_") and getattr(e, attr) not in (None, [], {}, ""))
        self.confidence = min(0.5 + field_count * 0.005, 0.85)

    # ------------------------------------------------------------------
    # Score recomputation
    # ------------------------------------------------------------------

    def recompute_scores(self, gls_score: Optional[float] = None) -> SCIPSScores:
        """
        Recompute all five SCIPS scores from the current layer state.

        Pass *gls_score* to anchor the SIS calculation and update the
        ``scores.gls`` field.  Otherwise the previously stored GLS value
        (if any) is preserved.
        """
        raw = compute_all_scores(
            political         = self.political,
            economic          = self.economic,
            ideological       = self.ideological,
            military          = self.military,
            media             = self.media,
            population        = self.population,
            foreign_relations = self.foreign_relations,
            current_state     = self.current_state,
            gls_score         = gls_score or self.scores.gls,
        )
        if gls_score is not None:
            raw["gls"] = gls_score
        else:
            raw["gls"] = self.scores.gls

        self.scores = SCIPSScores(**{k: v for k, v in raw.items()})
        return self.scores

    # ------------------------------------------------------------------
    # Update & snapshot
    # ------------------------------------------------------------------

    def apply_update(self, field_updates: Dict[str, Any]) -> None:
        """
        Apply a structured update dictionary to the DIO's layers.

        Keys can be either:
          • "layer.field"  — e.g. ``"political.coup_risk_12m"``
          • "field"        — resolves to CurrentStateLayer then searches all layers

        The DIO is *snapshotted before* applying the update so the delta is
        recoverable via ``history[-1]``.

        Parameters
        ----------
        field_updates:
            Mapping of dotted-field paths to new values.
            e.g. ``{"political.regime_stability_index": 0.7, "current_state.coup_risk_12m": 0.15}``
        """
        # Snapshot before mutation
        self._push_snapshot(notes=f"pre-update({self.update_count + 1})")

        layer_attr_map = {
            "origin":            self.origin,
            "political":         self.political,
            "economic":          self.economic,
            "ideological":       self.ideological,
            "military":          self.military,
            "media":             self.media,
            "population":        self.population,
            "foreign_relations": self.foreign_relations,
            "current_state":     self.current_state,
            "trajectory":        self.trajectory,
        }

        for key, value in field_updates.items():
            parts = key.split(".", 1)
            if len(parts) == 2:
                layer_name, field_name = parts
                layer_obj = layer_attr_map.get(layer_name)
                if layer_obj is not None and hasattr(layer_obj, field_name):
                    setattr(layer_obj, field_name, value)
                else:
                    # Best-effort: search all layers
                    self._set_field_in_any_layer(field_name, value, layer_attr_map)
            else:
                self._set_field_in_any_layer(key, value, layer_attr_map)

        self.update_count += 1
        self.last_updated = datetime.now()

    def _set_field_in_any_layer(
        self,
        field_name: str,
        value: Any,
        layer_map: Dict[str, Any],
    ) -> bool:
        """Try to set *field_name* on whichever layer owns it first."""
        for layer_obj in layer_map.values():
            if hasattr(layer_obj, field_name):
                setattr(layer_obj, field_name, value)
                return True
        return False

    def snapshot(self, notes: str = "") -> DIOSnapshot:
        """Take a named snapshot of the current state and return it."""
        return self._push_snapshot(notes=notes)

    def _push_snapshot(self, notes: str = "") -> DIOSnapshot:
        snap = DIOSnapshot(
            timestamp    = datetime.now(),
            layer_hash   = self._layer_hash(),
            scores       = SCIPSScores(**self.scores.to_dict() | {"computed_at": datetime.now()}),
            update_count = self.update_count,
            notes        = notes,
        )
        self.history.append(snap)
        # Trim to MAX_HISTORY
        if len(self.history) > self.MAX_HISTORY:
            self.history = self.history[-self.MAX_HISTORY:]
        return snap

    def _layer_hash(self) -> str:
        """SHA-256 of a compact JSON representation of all ten layers."""
        layer_data = {}
        for name in LAYER_NAMES:
            layer_obj = getattr(self, name)
            # Use asdict for dataclasses (handles nested)
            try:
                layer_data[name] = asdict(layer_obj)
            except Exception:
                layer_data[name] = str(layer_obj)
        payload = json.dumps(layer_data, default=str, sort_keys=True)
        return hashlib.sha256(payload.encode()).hexdigest()[:16]

    # ------------------------------------------------------------------
    # Comparison
    # ------------------------------------------------------------------

    def score_delta(self, other: "DynamicIntelligenceObject") -> Dict[str, float]:
        """
        Compute score delta between this DIO and *other*.

        Returns a dict mapping score name → (self_score - other_score).
        Positive values mean self is higher on that dimension.
        """
        mine   = self.scores.to_dict()
        theirs = other.scores.to_dict()
        return {
            k: round(float(mine.get(k, 0) or 0) - float(theirs.get(k, 0) or 0), 2)
            for k in ("css", "pci", "irs", "ifs", "sis")
        }

    def snapshot_delta(self, snapshot: DIOSnapshot) -> Dict[str, float]:
        """
        Compute score delta between current state and a historical snapshot.

        Returns dict of score name → (current - historical).
        """
        current = self.scores.to_dict()
        hist    = snapshot.scores.to_dict()
        return {
            k: round(float(current.get(k, 0) or 0) - float(hist.get(k, 0) or 0), 2)
            for k in ("css", "pci", "irs", "ifs", "sis")
        }

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> Dict[str, Any]:
        """Serialise the DIO to a plain dictionary (suitable for JSON storage)."""
        layer_data = {}
        for name in LAYER_NAMES:
            try:
                layer_data[name] = asdict(getattr(self, name))
            except Exception:
                layer_data[name] = {}

        return {
            "name":           self.name,
            "entity_type":    str(getattr(self.entity, "entity_type", "country")),
            "created_at":     self.created_at.isoformat(),
            "last_updated":   self.last_updated.isoformat(),
            "update_count":   self.update_count,
            "confidence":     self.confidence,
            "scores":         self.scores.to_dict(),
            "layers":         layer_data,
            "history_length": len(self.history),
        }

    # ------------------------------------------------------------------
    # Human-readable summary
    # ------------------------------------------------------------------

    def summary(self) -> str:
        """
        Compact human-readable intelligence brief for this DIO.
        """
        scores = self.scores
        lines = [
            f"╔═══ SCIPS DIO: {self.name.upper()} ═══",
            f"║  Confidence   : {self.confidence:.0%}",
            f"║  Last Updated : {self.last_updated.strftime('%Y-%m-%d %H:%M')}",
            f"║  Update Cycle : #{self.update_count}",
            f"╠═══ SCIPS SCORES ═══════════════════",
            f"║  CSS  Country Stability      : {scores.css:>6.1f} / 100",
            f"║  PCI  Power Centralization   : {scores.pci:>6.1f} / 100",
            f"║  IRS  Influence Reach        : {scores.irs:>6.1f} / 100",
            f"║  IFS  Internal Fracture      : {scores.ifs:>6.1f} / 100",
            f"║  SIS  Strategic Importance   : {scores.sis:>6.1f} / 100",
            f"║  ─────────────────────────────────",
            f"║  Composite SCIPS             : {scores.composite:>6.1f} / 100",
        ]
        if scores.gls is not None:
            lines.append(f"║  GLS Baseline                : {scores.gls:>6.1f} / 100")
        lines += [
            f"╠═══ TRAJECTORY ═════════════════════",
            f"║  Stability   : {self.trajectory.stability_trend}",
            f"║  Economic    : {self.trajectory.economic_trend}",
            f"║  Power       : {self.trajectory.power_trend}",
            f"║  Influence   : {self.trajectory.influence_trend}",
            f"╠═══ CURRENT STATE ══════════════════",
        ]
        flags = []
        if self.current_state.political_crisis_flag:    flags.append("POLITICAL CRISIS")
        if self.current_state.economic_crisis_flag:     flags.append("ECONOMIC CRISIS")
        if self.current_state.military_conflict_active: flags.append("ACTIVE CONFLICT")
        if flags:
            lines.append(f"║  ⚠ FLAGS: {', '.join(flags)}")
        else:
            lines.append(f"║  No active crisis flags")
        if self.current_state.internal_fracture_hotspots:
            lines.append(f"║  Fracture zones: {', '.join(self.current_state.internal_fracture_hotspots)}")
        lines.append("╚═══════════════════════════════════")
        return "\n".join(lines)

    def __repr__(self) -> str:
        return (
            f"<DIO name={self.name!r} "
            f"css={self.scores.css} pci={self.scores.pci} "
            f"irs={self.scores.irs} ifs={self.scores.ifs} "
            f"sis={self.scores.sis} "
            f"updates={self.update_count}>"
        )
