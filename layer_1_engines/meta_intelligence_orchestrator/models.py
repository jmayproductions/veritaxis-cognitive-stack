"""
MIO Data Models — shared dataclasses for the Meta Intelligence Orchestrator.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, List, Optional


class TaskType(str, Enum):
    EXTRACTION = "extraction"
    GENERATION = "generation"
    ANALYSIS   = "analysis"
    SIMULATION = "simulation"
    MULTI_STEP = "multi_step"


class DomainType(str, Enum):
    CULINARY    = "culinary"
    GEOPOLITICS = "geopolitics"
    ML          = "ml"
    DEV         = "dev"
    FINANCE     = "finance"
    LEGAL       = "legal"
    SECURITY    = "security"
    GENERAL     = "general"


class Complexity(str, Enum):
    LOW    = "low"
    MEDIUM = "medium"
    HIGH   = "high"


class Urgency(str, Enum):
    REALTIME = "realtime"
    BATCH    = "batch"


class ExecutionMode(str, Enum):
    FAST_PATH   = "fast_path"
    DEEP_PATH   = "deep_path"
    HYBRID_PATH = "hybrid_path"


class OrchestratorMode(str, Enum):
    BUILDER    = "builder"
    PRODUCTION = "production"
    RESEARCH   = "research"


class FailSafeAction(str, Enum):
    REROUTE  = "reroute"
    DOWNGRADE = "downgrade"
    RERUN    = "rerun"
    SIMPLIFY = "simplify"


@dataclass
class SystemSpec:
    system_id: str
    role:      str
    domains:   List[str]       = field(default_factory=list)
    executor:  Optional[Any]   = None   # callable(system_id, query, ctx, budget) → dict
    priority:  float           = 1.0
    enabled:   bool            = True


@dataclass
class QueryClassification:
    task_types: List[TaskType]
    domain:     DomainType
    complexity: Complexity
    urgency:    Urgency
    keywords:   List[str] = field(default_factory=list)


@dataclass
class SystemSelection:
    primary_systems: List[str]
    pipeline_chain:  List[str]   # ordered chain, e.g. ["AME", "ASC", "AEE"]
    rationale:       str


@dataclass
class ResourceAllocation:
    token_budget_per_system: Dict[str, int]
    execution_order:         List[List[str]]   # topological batches
    model_tier_per_system:   Dict[str, str]    # "fast" / "standard" / "premium"
    total_budget:            int
    parallel:                bool = False


@dataclass
class ExecutionPlan:
    query:            str
    classification:   QueryClassification
    selection:        SystemSelection
    strategy:         ExecutionMode
    allocation:       ResourceAllocation
    injected_context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SystemResult:
    system_name: str
    output:      Dict[str, Any]
    confidence:  float
    latency_ms:  float
    status:      str        # "done" / "failed" / "degraded"
    tokens_used: int = 0


@dataclass
class FailSafeEvent:
    trigger:     str
    action:      FailSafeAction
    affected:    List[str]
    description: str
    timestamp:   float = field(default_factory=time.time)


@dataclass
class OrchestratorResult:
    run_id:          str
    query:           str
    mode:            OrchestratorMode
    plan:            ExecutionPlan
    system_results:  List[SystemResult]
    failsafe_events: List[FailSafeEvent]
    final_output:    Dict[str, Any]
    stats:           Dict[str, Any]
