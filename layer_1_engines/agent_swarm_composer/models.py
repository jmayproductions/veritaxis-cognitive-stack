"""
ASC Data Models — shared dataclasses for the Agent Swarm Composer.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class ExecutionMode(str, Enum):
    FAST = "fast"
    BALANCED = "balanced"
    DEEP = "deep"


class NodeType(str, Enum):
    EXTRACTOR = "extractor"
    ANALYZER = "analyzer"
    TRANSFORMER = "transformer"
    VALIDATOR = "validator"
    SYNTHESIZER = "synthesizer"
    GENERALIST = "generalist"


class ExecutionStrategy(str, Enum):
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    HYBRID = "hybrid"


@dataclass
class SubTask:
    task_id: str
    description: str
    action_verb: str       # extract, analyze, build, etc.
    action_type: str       # extraction, analysis, construction, synthesis, …
    domain: str            # inferred domain keyword
    complexity: float      # 0.0 – 1.0
    keywords: List[str] = field(default_factory=list)


@dataclass
class AgentCandidate:
    agent: Any             # AgentSpec from AME or compatible dict
    task_id: str
    score: float
    score_breakdown: Dict[str, float] = field(default_factory=dict)


@dataclass
class SwarmNode:
    node_id: str           # A1, A2, …
    agent_name: str
    agent: Any             # AgentSpec or dict
    node_type: NodeType
    task_id: str
    role: str              # primary | fallback | ensemble
    injected_context: Dict[str, Any] = field(default_factory=dict)
    execution_output: Optional[Dict[str, Any]] = None
    execution_status: str = "pending"  # pending | running | done | failed
    latency_ms: float = 0.0


@dataclass
class SwarmEdge:
    from_node: str
    to_node: str
    data_type: str = "structured_output"


@dataclass
class SwarmPlan:
    nodes: List[SwarmNode]
    edges: List[SwarmEdge]
    execution_order: List[List[str]]   # topological batches (each batch = parallel)
    strategy: ExecutionStrategy
    node_index: Dict[str, SwarmNode] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.node_index = {n.node_id: n for n in self.nodes}


@dataclass
class SwarmResult:
    query: str
    swarm_plan: SwarmPlan
    selected_agents: List[str]
    routing_map: Dict[str, List[str]]
    final_output: Dict[str, Any]
    execution_trace: List[Dict[str, Any]]
    stats: Dict[str, Any]
