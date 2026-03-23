"""
AEE Data Models — shared dataclasses for the Adaptive Evolution Engine.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class LearningMode(str, Enum):
    PASSIVE    = "passive"     # observe only, no changes
    ASSISTED   = "assisted"    # suggest mutations, require approval
    AUTONOMOUS = "autonomous"  # auto-apply, version-controlled


class MutationType(str, Enum):
    PROMPT_REFINEMENT    = "prompt_refinement"
    RULE_ADJUSTMENT      = "rule_adjustment"
    CAPABILITY_EXPANSION = "capability_expansion"


class FailureType(str, Enum):
    LOGIC_GAP            = "logic_gap"
    BAD_ROUTING          = "bad_routing"
    WRONG_AGENT          = "wrong_agent"
    INCOMPLETE_EXTRACTION = "incomplete_extraction"
    HALLUCINATION        = "hallucination"


@dataclass
class AgentScore:
    agent_name: str
    accuracy:   float       # vs ground_truth (or density proxy)
    coherence:  float       # internal output consistency
    usefulness: float       # feedback signal or heuristic
    efficiency: float       # output per ms
    composite:  float       # weighted final score
    latency_ms: float = 0.0


@dataclass
class SwarmScore:
    overall:      float
    agent_scores: List[AgentScore]
    bottlenecks:  List[str]   # agent_names with latency > 2× median
    weak_agents:  List[str]   # agent_names with composite < threshold


@dataclass
class FailureReport:
    failure_type:     FailureType
    affected_agents:  List[str]
    description:      str
    severity:         float     # 0.0 – 1.0
    evidence:         Dict[str, Any] = field(default_factory=dict)


@dataclass
class Mutation:
    agent_name:    str
    mutation_type: MutationType
    rationale:     str
    original:      Dict[str, Any]
    mutated:       Dict[str, Any]
    score_before:  float
    requires_approval: bool = False


@dataclass
class AgentVersion:
    agent_name:       str
    version:          str          # "1.0", "1.1", "2.0"
    agent_spec:       Any
    score:            float
    mutation_history: List[str] = field(default_factory=list)
    created_at:       float = field(default_factory=time.time)


@dataclass
class WeightUpdate:
    agent_name:      str
    weight_field:    str
    old_value:       float
    new_value:       float
    delta:           float


@dataclass
class EvolutionResult:
    run_id:             str
    learning_mode:      LearningMode
    swarm_score:        SwarmScore
    failure_reports:    List[FailureReport]
    mutations:          List[Mutation]
    updated_agents:     List[Any]           # mutated agent specs (or originals in passive)
    updated_weights:    Dict[str, float]
    evolution_log:      List[Dict[str, Any]]
    performance_deltas: Dict[str, float]   # agent_name → score_delta
    stats:              Dict[str, Any]
