"""
SCIPS Agent Stack
=================
Eleven specialised agents, each responsible for populating or updating a
specific intelligence layer in a DIO.  All agents follow the same protocol:

  run(dio)     → AgentResult   # analyse + return structured layer updates
  validate(data) → float        # score input reliability (0-1)
  fuse(dio, result)             # apply result to the DIO

The concrete implementations here are *functional stubs* — they produce
heuristic outputs from the *existing* layer and entity data without requiring
an LLM call.  They are designed to be:

  1. Usable out-of-the-box (for testing and smoke-running)
  2. Replaceable — subclass any agent and override ``run()`` with an LLM-backed
     or data-API implementation

Agent → Layer mapping
---------------------
  HistoryAgent     → OriginLayer
  PoliticalAgent   → PoliticalLayer          (bridges PoliticalAnalyzer)
  EconomicAgent    → EconomicLayer           (bridges EconomicAnalyzer)
  CultureAgent     → IdeologicalLayer        (bridges CulturalAnalyzer)
  MilitaryAgent    → MilitaryLayer           (bridges SecurityAnalyzer)
  MediaAgent       → MediaLayer              (bridges SocialMediaAnalyzer)
  CrowdAgent       → PopulationLayer
  RelationsAgent   → ForeignRelationsLayer
  StateAgent       → CurrentStateLayer
  ForecastAgent    → TrajectoryLayer         (bridges GLSEngine scenarios)
  LearningAgent    → TrajectoryLayer (SEIS)  (cross-layer pattern extraction)

SEIS hook
---------
The ``LearningAgent`` is the SEIS (Self-Evolving Intelligence Signal) hook.
It reviews the DIO's snapshot history, detects trend inflections, and updates
the TrajectoryLayer with revised probability estimates.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from .dio import DynamicIntelligenceObject


# ---------------------------------------------------------------------------
# AgentResult — structured output of every agent run
# ---------------------------------------------------------------------------

@dataclass
class AgentResult:
    """
    Structured output from a single agent cycle.

    ``layer_updates`` is a flat dict of dotted field paths → new values,
    e.g. ``{"political.regime_stability_index": 0.72}``.
    These are applied by ``SCIPSAgent.fuse()`` via ``dio.apply_update()``.
    """

    agent_name:    str
    success:       bool
    layer_updates: Dict[str, Any]    = field(default_factory=dict)
    confidence:    float             = 0.5    # reliability of this update (0-1)
    evidence:      List[str]         = field(default_factory=list)   # source notes
    warnings:      List[str]         = field(default_factory=list)
    timestamp:     datetime          = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent":       self.agent_name,
            "success":     self.success,
            "updates":     self.layer_updates,
            "confidence":  self.confidence,
            "evidence":    self.evidence,
            "warnings":    self.warnings,
            "timestamp":   self.timestamp.isoformat(),
        }


# ---------------------------------------------------------------------------
# Abstract base
# ---------------------------------------------------------------------------

class SCIPSAgent(ABC):
    """
    Abstract base class for all SCIPS agents.

    Subclass and override ``run()`` to implement domain logic.
    """

    name:         str = ""
    target_layer: str = ""   # name of the layer this agent primarily writes to

    @abstractmethod
    def run(self, dio: "DynamicIntelligenceObject") -> AgentResult:
        """
        Execute one analysis cycle against the given DIO.

        Returns an ``AgentResult`` with ``layer_updates`` ready for fusion.
        The agent must NOT write directly to the DIO — return updates only.
        """

    def validate(self, data: Dict[str, Any]) -> float:
        """
        Score the reliability of input data.

        Override to implement source-specific validation logic.
        Returns a confidence float in [0, 1].
        """
        if not data:
            return 0.0
        non_null = sum(1 for v in data.values() if v not in (None, "", [], {}))
        return min(non_null / max(len(data), 1), 1.0)

    def fuse(self, dio: "DynamicIntelligenceObject", result: AgentResult) -> None:
        """
        Apply the agent result to the DIO.

        Adjusts the DIO's overall confidence toward this result's confidence.
        """
        if result.success and result.layer_updates:
            dio.apply_update(result.layer_updates)
            # Blend confidence: DIO confidence moves toward agent confidence
            dio.confidence = round(
                dio.confidence * 0.7 + result.confidence * 0.3, 3
            )

    def run_and_fuse(self, dio: "DynamicIntelligenceObject") -> AgentResult:
        """Convenience: run then immediately fuse into the DIO."""
        result = self.run(dio)
        self.fuse(dio, result)
        return result

    def _ok(self, updates: Dict[str, Any], confidence: float,
            evidence: Optional[List[str]] = None) -> AgentResult:
        """Helper: construct a successful AgentResult."""
        return AgentResult(
            agent_name    = self.name,
            success       = True,
            layer_updates = updates,
            confidence    = confidence,
            evidence      = evidence or [],
        )

    def _fail(self, reason: str) -> AgentResult:
        """Helper: construct a failed AgentResult."""
        return AgentResult(
            agent_name = self.name,
            success    = False,
            warnings   = [reason],
            confidence = 0.0,
        )

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} layer={self.target_layer!r}>"


# ---------------------------------------------------------------------------
# Agent 1 — HistoryAgent
# ---------------------------------------------------------------------------

class HistoryAgent(SCIPSAgent):
    """
    Populates OriginLayer from entity attributes and any provided historical data.

    In its stub form it infers approximate values from the entity's existing
    attributes dict (e.g. 'founding_year', 'colonial_history') and falls back
    to sensible defaults.
    """

    name         = "HistoryAgent"
    target_layer = "origin"

    def run(self, dio: "DynamicIntelligenceObject") -> AgentResult:
        e      = dio.entity
        attrs  = getattr(e, "attributes", {}) or {}
        updates: Dict[str, Any] = {}

        # Founding year
        fy = attrs.get("independence_year") or attrs.get("founding_year")
        if fy:
            updates["origin.founding_year"] = int(fy)
            updates["origin.state_age_years"] = datetime.now().year - int(fy)

        # Colonial history
        col = attrs.get("colonial_history")
        if col and isinstance(col, (list, tuple)):
            updates["origin.colonial_history"] = list(col)
        elif col and isinstance(col, str):
            updates["origin.colonial_history"] = [col]

        # Historical trauma — proxy from cyber/conflict attributes
        trauma = attrs.get("historical_trauma_index")
        if trauma is not None:
            updates["origin.historical_trauma_index"] = float(trauma)

        civ = attrs.get("civilizational_legacy")
        if civ:
            updates["origin.civilizational_legacy"] = str(civ)

        return self._ok(
            updates,
            confidence=0.5 + len(updates) * 0.03,
            evidence=["entity.attributes seed"],
        )


# ---------------------------------------------------------------------------
# Agent 2 — PoliticalAgent
# ---------------------------------------------------------------------------

class PoliticalAgent(SCIPSAgent):
    """
    Analyses the political layer. Bridges existing ``PoliticalAnalyzer`` where
    available; otherwise applies heuristics from existing layer data.
    """

    name         = "PoliticalAgent"
    target_layer = "political"

    def run(self, dio: "DynamicIntelligenceObject") -> AgentResult:
        pol = dio.political
        e   = dio.entity
        attrs = getattr(e, "attributes", {}) or {}
        updates: Dict[str, Any] = {}

        # Try to import and use existing PoliticalAnalyzer
        try:
            from ..analyzers.political_analyzer import PoliticalAnalyzer
            analyzer = PoliticalAnalyzer({})
            result_map = analyzer.analyze(e)
            confidence = 0.7
            updates["political._analyzer_run"] = True  # marker
            # Map analyzer dimension scores back to layer fields
            from ..models.analysis_result import AnalysisDimension
            for dim, score_obj in result_map.items():
                sc = getattr(score_obj, "score", None) or getattr(score_obj, "value", None)
                if sc is None:
                    continue
                sc_f = float(sc) / 100.0 if float(sc) > 1.0 else float(sc)
                if hasattr(dim, "value"):
                    dv = dim.value
                    if "stability" in dv:
                        updates["political.regime_stability_index"] = sc_f
                    elif "system" in dv:
                        updates["political.electoral_integrity"] = sc_f
                    elif "judicial" in dv or "legal" in dv:
                        updates["political.judicial_independence"] = sc_f
                    elif "bureaucratic" in dv or "efficiency" in dv:
                        updates["political.legislative_effectiveness"] = sc_f
        except Exception:
            confidence = 0.45

        # Supplement from attributes
        for attr_key, layer_key in [
            ("corruption_index",          "political.corruption_perception_index"),
            ("electoral_integrity",       "political.electoral_integrity"),
            ("judicial_independence",     "political.judicial_independence"),
            ("political_stability_index", "political.regime_stability_index"),
        ]:
            val = attrs.get(attr_key)
            if val is not None and layer_key not in updates:
                updates[layer_key] = float(val)

        return self._ok(updates, confidence=confidence, evidence=["PoliticalAnalyzer + attributes"])


# ---------------------------------------------------------------------------
# Agent 3 — EconomicAgent
# ---------------------------------------------------------------------------

class EconomicAgent(SCIPSAgent):
    """Analyses economic layer, bridging EconomicAnalyzer where available."""

    name         = "EconomicAgent"
    target_layer = "economic"

    def run(self, dio: "DynamicIntelligenceObject") -> AgentResult:
        eco    = dio.economic
        e      = dio.entity
        attrs  = getattr(e, "attributes", {}) or {}
        updates: Dict[str, Any] = {}
        confidence = 0.5

        try:
            from ..analyzers.economic_analyzer import EconomicAnalyzer
            analyzer = EconomicAnalyzer({})
            result_map = analyzer.analyze(e)
            confidence = 0.7
        except Exception:
            pass

        # Debt-to-GDP inference
        debt = attrs.get("debt_to_gdp")
        if debt is not None:
            updates["economic.debt_to_gdp"] = float(debt)

        # Sanction exposure
        if attrs.get("under_sanctions"):
            updates["economic.sanction_exposure"] = 0.8
        elif attrs.get("limited_sanctions"):
            updates["economic.sanction_exposure"] = 0.3

        # Reserve currency exposure
        fx = attrs.get("foreign_reserves_bn")
        if fx is not None:
            updates["economic.foreign_reserves_bn"] = float(fx)

        return self._ok(updates, confidence=confidence, evidence=["EconomicAnalyzer seed"])


# ---------------------------------------------------------------------------
# Agent 4 — CultureAgent
# ---------------------------------------------------------------------------

class CultureAgent(SCIPSAgent):
    """Analyses ideological/cultural layer, bridging CulturalAnalyzer."""

    name         = "CultureAgent"
    target_layer = "ideological"

    def run(self, dio: "DynamicIntelligenceObject") -> AgentResult:
        e      = dio.entity
        attrs  = getattr(e, "attributes", {}) or {}
        updates: Dict[str, Any] = {}
        confidence = 0.5

        try:
            from ..analyzers.cultural_analyzer import CulturalAnalyzer
            analyzer = CulturalAnalyzer({})
            result_map = analyzer.analyze(e)
            confidence = 0.65
        except Exception:
            pass

        for attr_key, layer_key in [
            ("soft_power_score",               "ideological.soft_power_score"),
            ("nationalism_index",               "ideological.nationalism_index"),
            ("religious_influence",             "ideological.religious_influence_score"),
            ("anti_westernism",                 "ideological.anti_westernism_index"),
            ("diaspora_influence",              "ideological.diaspora_influence"),
            ("internal_narrative_coherence",    "ideological.internal_narrative_coherence"),
        ]:
            val = attrs.get(attr_key)
            if val is not None:
                updates[layer_key] = float(val)

        # Dominant ideology from government type
        if not dio.ideological.dominant_ideology and dio.political.government_type:
            gov = dio.political.government_type.lower()
            if "communist" in gov or "single-party" in gov:
                updates["ideological.dominant_ideology"] = "State Socialism"
                updates["ideological.anti_westernism_index"] = max(dio.ideological.anti_westernism_index, 0.5)
            elif "islamic" in gov or "theocracy" in gov:
                updates["ideological.dominant_ideology"] = "Political Islam"
                updates["ideological.religious_influence_score"] = max(dio.ideological.religious_influence_score, 0.7)
            elif "democracy" in gov or "republic" in gov:
                updates["ideological.dominant_ideology"] = "Liberal Democracy"

        return self._ok(updates, confidence=confidence, evidence=["CulturalAnalyzer + attributes"])


# ---------------------------------------------------------------------------
# Agent 5 — MilitaryAgent
# ---------------------------------------------------------------------------

class MilitaryAgent(SCIPSAgent):
    """Analyses military layer, bridging SecurityAnalyzer. Feeds MSIS + CSIADS."""

    name         = "MilitaryAgent"
    target_layer = "military"

    def run(self, dio: "DynamicIntelligenceObject") -> AgentResult:
        e      = dio.entity
        attrs  = getattr(e, "attributes", {}) or {}
        updates: Dict[str, Any] = {}
        confidence = 0.55

        try:
            from ..analyzers.security_analyzer import SecurityAnalyzer
            analyzer = SecurityAnalyzer({})
            result_map = analyzer.analyze(e)
            confidence = 0.7
        except Exception:
            pass

        # Power projection inference
        alliances = dio.foreign_relations.alliances
        proj = 0.1
        if any("nato" in a.lower() for a in alliances):
            proj += 0.4
        if dio.military.nuclear_capability:
            proj += 0.25
        if dio.military.military_budget_usd > 100_000_000_000:
            proj += 0.15
        if dio.military.military_budget_usd > 500_000_000_000:
            proj += 0.1
        updates["military.power_projection_capability"] = min(proj, 1.0)

        # Alliance military strength
        na = len(alliances)
        updates["military.alliance_military_strength"] = min(na * 0.08, 0.9)

        # Drone capability from attributes
        drone = attrs.get("drone_capability")
        if drone:
            updates["military.drone_capability"] = str(drone)

        # Space capability
        space = attrs.get("space_capability")
        if space is not None:
            updates["military.space_capability"] = float(space)

        return self._ok(updates, confidence=confidence, evidence=["SecurityAnalyzer + heuristics"])


# ---------------------------------------------------------------------------
# Agent 6 — MediaAgent
# ---------------------------------------------------------------------------

class MediaAgent(SCIPSAgent):
    """Analyses media/narrative layer, bridging SocialMediaAnalyzer. Feeds SMCMS."""

    name         = "MediaAgent"
    target_layer = "media"

    def run(self, dio: "DynamicIntelligenceObject") -> AgentResult:
        e      = dio.entity
        attrs  = getattr(e, "attributes", {}) or {}
        updates: Dict[str, Any] = {}
        confidence = 0.5

        try:
            from ..analyzers.social_media_analyzer import SocialMediaAnalyzer
            analyzer = SocialMediaAnalyzer({})
            result_map = analyzer.analyze(e)
            confidence = 0.65
        except Exception:
            pass

        for attr_key, layer_key in [
            ("press_freedom_index",           "media.press_freedom_index"),
            ("state_media_control",           "media.state_media_control_score"),
            ("disinformation_activity",       "media.disinformation_activity_score"),
            ("censorship_index",              "media.censorship_index"),
            ("information_warfare_score",     "media.information_warfare_capability"),
            ("bot_network_size",              "media.bot_network_estimated_size"),
            ("narrative_export_score",        "media.narrative_export_score"),
        ]:
            val = attrs.get(attr_key)
            if val is not None:
                updates[layer_key] = val  # preserve int for bot_network

        # Infer press freedom from government type (crude heuristic)
        gov = dio.political.government_type.lower()
        if "single-party" in gov or "authoritarian" in gov or "theocracy" in gov:
            updates.setdefault("media.press_freedom_index", 0.15)
            updates.setdefault("media.censorship_index", 0.75)
        elif "democracy" in gov:
            updates.setdefault("media.press_freedom_index", 0.7)
            updates.setdefault("media.censorship_index", 0.1)

        return self._ok(updates, confidence=confidence, evidence=["SocialMediaAnalyzer + attributes"])


# ---------------------------------------------------------------------------
# Agent 7 — CrowdAgent
# ---------------------------------------------------------------------------

class CrowdAgent(SCIPSAgent):
    """
    Analyses population/social dynamics. Feeds DCDS.

    In production this agent would consume census data APIs and ACLED event data.
    """

    name         = "CrowdAgent"
    target_layer = "population"

    def run(self, dio: "DynamicIntelligenceObject") -> AgentResult:
        e      = dio.entity
        attrs  = getattr(e, "attributes", {}) or {}
        updates: Dict[str, Any] = {}

        for attr_key, layer_key in [
            ("youth_bulge_ratio",            "population.youth_bulge_ratio"),
            ("protest_propensity",           "population.protest_propensity"),
            ("social_cohesion_score",        "population.social_cohesion_score"),
            ("ethnic_fragmentation_index",   "population.ethnic_fragmentation_index"),
            ("religious_diversity_index",    "population.religious_diversity_index"),
            ("brain_drain_risk",             "population.brain_drain_risk"),
            ("median_age",                   "population.median_age"),
        ]:
            val = attrs.get(attr_key)
            if val is not None:
                updates[layer_key] = float(val)

        # Youth bulge inference from median age if not set
        if "population.youth_bulge_ratio" not in updates:
            median_age = dio.population.median_age
            if median_age > 0:
                # Simple model: median age 18 → 45% youth bulge; 40 → 15%
                yb = max(0.0, min(0.5, (40 - median_age) / 50.0))
                updates["population.youth_bulge_ratio"] = round(yb, 3)

        return self._ok(updates, confidence=0.5, evidence=["entity.attributes seed"])


# ---------------------------------------------------------------------------
# Agent 8 — RelationsAgent
# ---------------------------------------------------------------------------

class RelationsAgent(SCIPSAgent):
    """
    Analyses foreign relations layer. Feeds FMGS + CNDFIS + IAI.
    """

    name         = "RelationsAgent"
    target_layer = "foreign_relations"

    def run(self, dio: "DynamicIntelligenceObject") -> AgentResult:
        e      = dio.entity
        attrs  = getattr(e, "attributes", {}) or {}
        updates: Dict[str, Any] = {}

        # Diplomatic reach inferred from alliance count
        n_alliances = len(dio.foreign_relations.alliances)
        n_contested = len(dio.foreign_relations.contested_relationships)
        reach = min(0.1 + n_alliances * 0.06 + n_contested * 0.02, 1.0)
        updates["foreign_relations.diplomatic_reach_score"] = round(reach, 3)

        # Sanctions
        sanctions_on    = attrs.get("sanctions_imposing_on", [])
        sanctions_under = attrs.get("sanctions_under", [])
        if sanctions_on:
            updates["foreign_relations.sanctions_imposing_on"] = list(sanctions_on)
        if sanctions_under:
            updates["foreign_relations.sanctions_under"] = list(sanctions_under)
            updates["economic.sanction_exposure"] = min(len(sanctions_under) * 0.2, 0.9)

        # Proxy network
        proxy = attrs.get("proxy_network_strength")
        if proxy is not None:
            updates["foreign_relations.proxy_network_strength"] = float(proxy)

        # P5 UNSC
        p5 = attrs.get("unsc_p5", False)
        if p5:
            updates["foreign_relations.un_security_council_permanent"] = True

        # Treaty obligation inferred from bloc memberships
        blocs = dio.foreign_relations.regional_bloc_memberships
        if not blocs:
            blocs_attr = attrs.get("regional_blocs", [])
            if blocs_attr:
                updates["foreign_relations.regional_bloc_memberships"] = list(blocs_attr)
                blocs = blocs_attr
        updates["foreign_relations.treaty_obligation_score"] = min(0.1 + len(blocs) * 0.1, 1.0)

        return self._ok(updates, confidence=0.55, evidence=["alliances/attributes heuristic"])


# ---------------------------------------------------------------------------
# Agent 9 — StateAgent
# ---------------------------------------------------------------------------

class StateAgent(SCIPSAgent):
    """
    Populates CurrentStateLayer with present-moment crisis flags and risk scores.
    Feeds CIBFS + RFPWS.

    In production this agent consumes real-time event streams (ACLED, GDELT, etc.).
    Stub version applies heuristics from existing scores.
    """

    name         = "StateAgent"
    target_layer = "current_state"

    # CSS thresholds that trigger flags
    CSS_CRISIS_THRESHOLD         = 35.0
    IFS_HIGH_FRACTURE_THRESHOLD  = 65.0
    PCI_COUP_RISK_THRESHOLD      = 70.0

    def run(self, dio: "DynamicIntelligenceObject") -> AgentResult:
        e      = dio.entity
        attrs  = getattr(e, "attributes", {}) or {}
        updates: Dict[str, Any] = {}

        # If scores have been computed, use them as heuristic inputs
        css = dio.scores.css
        ifs = dio.scores.ifs
        pci = dio.scores.pci

        if css > 0 and css < self.CSS_CRISIS_THRESHOLD:
            updates["current_state.political_crisis_flag"] = True
        if ifs > self.IFS_HIGH_FRACTURE_THRESHOLD:
            updates["current_state.mass_mobilization_risk_12m"] = min(ifs / 100.0, 0.9)
        if pci > self.PCI_COUP_RISK_THRESHOLD:
            updates["current_state.elite_defection_risk"] = min((pci - 60) / 100.0, 0.7)
            updates["current_state.coup_risk_12m"] = min((pci - 70) / 100.0, 0.5)

        # Direct attribute overrides
        for attr_key, layer_key in [
            ("active_conflict_zones",          "current_state.active_conflict_zones"),
            ("coup_risk_12m",                  "current_state.coup_risk_12m"),
            ("elite_defection_risk",           "current_state.elite_defection_risk"),
            ("humanitarian_crisis_level",      "current_state.humanitarian_crisis_level"),
            ("internal_fracture_hotspots",     "current_state.internal_fracture_hotspots"),
            ("international_isolation_score",  "current_state.international_isolation_score"),
        ]:
            val = attrs.get(attr_key)
            if val is not None:
                updates[layer_key] = val

        # Active conflict flag
        if attrs.get("active_conflict") or (
            "current_state.active_conflict_zones" in updates
            and updates["current_state.active_conflict_zones"]
        ):
            updates["current_state.military_conflict_active"] = True

        return self._ok(updates, confidence=0.5, evidence=["score-derived heuristics + attributes"])


# ---------------------------------------------------------------------------
# Agent 10 — ForecastAgent
# ---------------------------------------------------------------------------

class ForecastAgent(SCIPSAgent):
    """
    Populates TrajectoryLayer using GLSEngine scenario predictions and scored trends.
    """

    name         = "ForecastAgent"
    target_layer = "trajectory"

    _TREND_THRESHOLDS = {
        # (low, high) — values outside range → declining/rising
        "css": (40.0, 70.0),
        "irs": (30.0, 65.0),
        "ifs": (30.0, 65.0),   # inverted — high IFS = bad
    }

    def run(self, dio: "DynamicIntelligenceObject") -> AgentResult:
        updates: Dict[str, Any] = {}
        s = dio.scores

        # Stability trend from CSS
        if s.css > 70:
            updates["trajectory.stability_trend"] = "rising"
        elif s.css > 45:
            updates["trajectory.stability_trend"] = "stable"
        elif s.css > 25:
            updates["trajectory.stability_trend"] = "declining"
        else:
            updates["trajectory.stability_trend"] = "collapsing"

        # Economic trend from growth rate
        gr = dio.economic.gdp_growth_rate
        if gr > 4.0:
            updates["trajectory.economic_trend"] = "rising"
        elif gr > 0.5:
            updates["trajectory.economic_trend"] = "stable"
        elif gr > -2.0:
            updates["trajectory.economic_trend"] = "declining"
        else:
            updates["trajectory.economic_trend"] = "crisis"

        # Power trend from IRS
        if s.irs > 65:
            updates["trajectory.power_trend"] = "ascending"
        elif s.irs > 40:
            updates["trajectory.power_trend"] = "stable"
        elif s.irs > 20:
            updates["trajectory.power_trend"] = "declining"
        else:
            updates["trajectory.power_trend"] = "fragmenting"

        # Influence trend from IRS + soft power
        if s.irs > 60 and dio.ideological.soft_power_score > 0.5:
            updates["trajectory.influence_trend"] = "expanding"
        elif s.irs < 25 or dio.current_state.international_isolation_score > 0.6:
            updates["trajectory.influence_trend"] = "isolated"
        else:
            updates["trajectory.influence_trend"] = "stable"

        # Collapse probability from IFS + CSS
        collapse_p = max(0.0, (s.ifs - 50) / 100.0) * max(0.0, (50 - s.css) / 100.0) * 2.0
        updates["trajectory.collapse_probability_5yr"] = round(min(collapse_p, 0.95), 3)

        # Regime change probability from PCI + IFS
        regime_change_p = min((s.pci / 100.0) * (s.ifs / 100.0) * 0.5, 0.7)
        updates["trajectory.regime_change_probability_5yr"] = round(regime_change_p, 3)

        # Ascent probability from IRS + CSS
        ascent_p = max(0.0, (s.irs - 50) / 100.0) * max(0.0, (s.css - 50) / 100.0)
        updates["trajectory.ascent_probability_5yr"] = round(min(ascent_p, 0.6), 3)

        # Confidence is moderate — purely model-derived
        confidence = 0.5 if s.css == 0 else 0.6

        return self._ok(
            updates,
            confidence=confidence,
            evidence=["score-derived trajectory heuristics"],
        )


# ---------------------------------------------------------------------------
# Agent 11 — LearningAgent (SEIS hook)
# ---------------------------------------------------------------------------

class LearningAgent(SCIPSAgent):
    """
    Self-Evolving Intelligence Signal (SEIS) hook.

    Analyses the DIO's snapshot history to detect trend inflections and
    refine trajectory confidence.  This is the agent that makes SCIPS
    "self-learning" — it updates the TrajectoryLayer based on observed
    historical drift patterns.

    In production this agent would apply a lightweight time-series model
    (e.g. exponential smoothing or a tiny LSTM) to the snapshot history.
    The stub uses linear trend detection.
    """

    name         = "LearningAgent"
    target_layer = "trajectory"
    MIN_HISTORY  = 3   # minimum snapshots needed to compute trends

    def run(self, dio: "DynamicIntelligenceObject") -> AgentResult:
        if len(dio.history) < self.MIN_HISTORY:
            return self._ok(
                {},
                confidence=0.0,
                evidence=["Insufficient history — need ≥3 snapshots"],
            )

        recent = dio.history[-self.MIN_HISTORY:]
        updates: Dict[str, Any] = {}

        # Score series from snapshots
        css_series = [s.scores.css for s in recent]
        ifs_series = [s.scores.ifs for s in recent]
        irs_series = [s.scores.irs for s in recent]

        def _trend(series: list) -> str:
            if len(series) < 2:
                return "stable"
            slope = (series[-1] - series[0]) / max(len(series) - 1, 1)
            if slope > 3:   return "rising"
            if slope < -3:  return "declining"
            return "stable"

        css_trend = _trend(css_series)
        ifs_trend = _trend(ifs_series)

        # Update trajectory trends from observed history
        if css_trend == "declining" and ifs_trend == "rising":
            updates["trajectory.stability_trend"] = "declining"
            updates["trajectory.collapse_probability_5yr"] = min(
                (dio.scores.ifs - 45) / 80.0, 0.8
            )
            # SEIS: raise leading indicator
            existing_li = dio.trajectory.key_leading_indicators
            if "Deteriorating CSS + rising IFS" not in existing_li:
                updates["trajectory.key_leading_indicators"] = existing_li + [
                    "Deteriorating CSS + rising IFS — collapse risk elevated"
                ]

        if _trend(irs_series) == "rising":
            updates["trajectory.influence_trend"] = "expanding"
            updates["trajectory.ascent_probability_5yr"] = min(
                max(dio.scores.irs - 50, 0) / 80.0, 0.5
            )

        # Improve trajectory confidence as history grows
        history_depth_bonus = min(len(dio.history) / 50.0, 0.25)
        current_conf = dio.trajectory.trajectory_confidence
        updates["trajectory.trajectory_confidence"] = min(current_conf + history_depth_bonus, 0.95)

        return self._ok(
            updates,
            confidence=0.65,
            evidence=[f"SEIS linear trend over {self.MIN_HISTORY} snapshots"],
        )


# ---------------------------------------------------------------------------
# Full agent stack (ordered run sequence)
# ---------------------------------------------------------------------------

DEFAULT_AGENT_STACK: List[type] = [
    HistoryAgent,
    PoliticalAgent,
    EconomicAgent,
    CultureAgent,
    MilitaryAgent,
    MediaAgent,
    CrowdAgent,
    RelationsAgent,
    StateAgent,
    ForecastAgent,
    LearningAgent,
]


def build_default_stack() -> List[SCIPSAgent]:
    """Instantiate the default ordered agent stack."""
    return [cls() for cls in DEFAULT_AGENT_STACK]
