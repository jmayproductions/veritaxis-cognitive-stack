"""
SLPPS v1.0 — Data Models
=========================
Core primitives for the Strategic Leverage & Pressure Point System.

  LeverageTarget   — a candidate node/edge/cluster with scored attributes
  LeverageScenario — a single perturbation experiment definition + results
  LeverageResult   — final scored output for a target across all scenarios

Supporting enum:
  PerturbationType — the five neutral test perturbation classes
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


# ---------------------------------------------------------------------------
# Enum
# ---------------------------------------------------------------------------

class PerturbationType(str, Enum):
    PRICE_SHOCK     = "price_shock"
    OUTAGE          = "outage"
    NARRATIVE_SHIFT = "narrative_shift"
    POLICY_CHANGE   = "policy_change"
    SUPPLY_DELAY    = "supply_delay"


# ---------------------------------------------------------------------------
# LeverageTarget
# ---------------------------------------------------------------------------

@dataclass
class LeverageTarget:
    """
    A candidate node, edge, or cluster evaluated for leverage potential.

    centrality        — graph importance score (0–100) from TPINS GIS
    dependency_load   — how many other nodes rely on this (0–100) from DRI
    fragility         — how easily it absorbs / transmits shocks (0–100) from SFS
    cross_domain_reach— breadth across different node type domains (0–100)
    base_state        — raw TPINS entity dict at time of snapshot
    """
    id:                 str
    type:               str               # "node" | "edge" | "cluster"
    domain:             str               # tpins NodeType value

    centrality:         float = 50.0
    dependency_load:    float = 30.0
    fragility:          float = 30.0
    cross_domain_reach: float = 20.0

    base_state:         Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "id":                 self.id,
            "type":               self.type,
            "domain":             self.domain,
            "centrality":         round(self.centrality, 3),
            "dependency_load":    round(self.dependency_load, 3),
            "fragility":          round(self.fragility, 3),
            "cross_domain_reach": round(self.cross_domain_reach, 3),
        }


# ---------------------------------------------------------------------------
# LeverageScenario
# ---------------------------------------------------------------------------

@dataclass
class LeverageScenario:
    """
    A single perturbation experiment on a LeverageTarget.

    perturbation_type — one of PerturbationType values (neutral simulation class)
    magnitude         — intensity of the test perturbation (0–100)
    duration          — time horizon in propagation steps
    simulated_outcomes — raw CascadeResult data after running GECSP
    cascade_metrics   — extracted aggregate metrics (SIS, CD, PV, SFS)
    """
    scenario_id:        str
    target_id:          str
    perturbation_type:  str               # PerturbationType.value
    magnitude:          float             # 0–100
    duration:           float             # propagation steps

    simulated_outcomes: Dict[str, Any] = field(default_factory=dict)
    cascade_metrics:    Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "scenario_id":       self.scenario_id,
            "target_id":         self.target_id,
            "perturbation_type": self.perturbation_type,
            "magnitude":         self.magnitude,
            "duration":          self.duration,
            "cascade_metrics":   self.cascade_metrics,
        }


# ---------------------------------------------------------------------------
# LeverageResult
# ---------------------------------------------------------------------------

@dataclass
class LeverageResult:
    """
    Final scored output for a target across all its LeverageScenarios.

    leverage_score        (LS)  — raw attribute composite
    efficiency_score      (ES)  — impact per unit of input
    cascade_amplification (CAF) — how much shocks multiply through the system
    cross_domain_influence(CDIS)— breadth of damage across domains
    leverage_stability    (LSI) — consistency across different scenarios
    composite_leverage_index (CLI) — final rank metric (LS+ES+CAF+CDIS+LSI)/5
    """
    target_id:              str
    target_name:            str
    domain:                 str

    leverage_score:         float   = 0.0   # LS  0-100
    efficiency_score:       float   = 0.0   # ES  0-100
    cascade_amplification:  float   = 0.0   # CAF 0-100
    cross_domain_influence: float   = 0.0   # CDIS 0-100
    leverage_stability:     float   = 50.0  # LSI 0-100

    composite_leverage_index: float = 0.0   # CLI 0-100

    affected_entities:  int   = 0
    affected_countries: int   = 0
    confidence:         float = 1.0   # 0-1
    scenarios_run:      int   = 0

    def to_dict(self) -> dict:
        return {
            "target_id":               self.target_id,
            "target_name":             self.target_name,
            "domain":                  self.domain,
            "leverage_score":          round(self.leverage_score, 3),
            "efficiency_score":        round(self.efficiency_score, 3),
            "cascade_amplification":   round(self.cascade_amplification, 3),
            "cross_domain_influence":  round(self.cross_domain_influence, 3),
            "leverage_stability":      round(self.leverage_stability, 3),
            "composite_leverage_index":round(self.composite_leverage_index, 3),
            "affected_entities":       self.affected_entities,
            "affected_countries":      self.affected_countries,
            "confidence":              round(self.confidence, 3),
            "scenarios_run":           self.scenarios_run,
        }

    def summary(self) -> str:
        return (
            f"{self.target_name:<32} CLI:{self.composite_leverage_index:5.1f}  "
            f"LS:{self.leverage_score:5.1f}  ES:{self.efficiency_score:5.1f}  "
            f"CAF:{self.cascade_amplification:5.1f}  CDIS:{self.cross_domain_influence:5.1f}  "
            f"LSI:{self.leverage_stability:5.1f}  "
            f"hit:{self.affected_entities}  conf:{self.confidence:.2f}"
        )
