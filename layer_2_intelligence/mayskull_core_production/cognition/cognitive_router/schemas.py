#!/usr/bin/env python3
"""
CognitiveRouter - Schemas
=========================

Comprehensive type system for cognitive task classification and routing.

This module defines all data structures for cognitive intelligence routing:
- Cognitive classifications (reflex, reasoning, creative, etc.)
- Risk profiles (low, medium, high, critical)
- Reasoning depth (shallow, medium, deep, extreme)
- Economic weight (trivial, moderate, expensive, critical)
- Safety sensitivity (none, low, regulated, critical)
- Memory dependency (stateless, short_term, long_term, etc.)
- Time sensitivity (realtime, near_realtime, batch, async)
- Cognitive load estimation
- Routing decisions
"""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Dict, List, Optional, Set, Any


# ============================================================================
# COGNITIVE TAXONOMY ENUMS
# ============================================================================


class CognitiveClass(str, Enum):
    """
    Fundamental cognitive modes of task execution.
    
    Maps to different information processing patterns.
    """
    REFLEX = "reflex"                    # Immediate pattern matching
    REASONING = "reasoning"              # Multi-step logical inference
    CREATIVE = "creative"                # Novel synthesis and generation
    ANALYTICAL = "analytical"            # Deep analysis and decomposition
    MEMORY = "memory"                    # Recall and retrieval
    PLANNING = "planning"                # Sequential goal decomposition
    SIMULATION = "simulation"            # Scenario modeling
    GOVERNANCE = "governance"            # Policy and constraint enforcement
    COORDINATION = "coordination"        # Multi-agent orchestration
    EXECUTION = "execution"              # Action and tool use


class RiskClass(str, Enum):
    """Risk profile of task execution."""
    LOW = "low"                          # Minimal risk, safe to retry
    MEDIUM = "medium"                    # Moderate risk, validate output
    HIGH = "high"                        # High risk, require oversight
    CRITICAL = "critical"                # Mission-critical, maximum safeguards


class ReasoningDepth(str, Enum):
    """Depth of reasoning required for task completion."""
    SHALLOW = "shallow"                  # 1-2 inference steps
    MEDIUM = "medium"                    # 3-5 inference steps
    DEEP = "deep"                        # 6-10 inference steps
    EXTREME = "extreme"                  # 10+ inference steps, chain-of-thought


class EconomicWeight(str, Enum):
    """Economic impact and cost sensitivity."""
    TRIVIAL = "trivial"                  # <$0.01 per request
    MODERATE = "moderate"                # $0.01-$0.10 per request
    EXPENSIVE = "expensive"              # $0.10-$1.00 per request
    CRITICAL = "critical"                # >$1.00 per request, budget-sensitive


class SafetySensitivity(str, Enum):
    """Safety and compliance requirements."""
    NONE = "none"                        # No safety constraints
    LOW = "low"                          # Basic content filtering
    REGULATED = "regulated"              # Industry compliance (HIPAA, SOC2, etc.)
    CRITICAL = "critical"                # High-stakes safety (medical, legal, financial)


class MemoryDependency(str, Enum):
    """Memory and context requirements."""
    STATELESS = "stateless"              # No context needed
    SHORT_TERM = "short_term"            # Single conversation context
    LONG_TERM = "long_term"              # Multi-conversation context
    EPISODIC = "episodic"                # Specific event recall
    SEMANTIC = "semantic"                # Knowledge graph dependencies


class TimeSensitivity(str, Enum):
    """Latency and time constraints."""
    REALTIME = "realtime"                # <100ms (interactive UI)
    NEAR_REALTIME = "near_realtime"      # <1s (conversational)
    BATCH = "batch"                      # <10s (background processing)
    ASYNC = "async"                      # No time constraint


# ============================================================================
# COGNITIVE LOAD STRUCTURES
# ============================================================================


@dataclass(frozen=True)
class CognitiveLoad:
    """
    Estimated cognitive load for a task.
    
    Quantifies the computational and reasoning intensity required.
    """
    
    # Load dimensions (0.0 - 1.0)
    reasoning_load: float                # Logical inference intensity
    creativity_load: float               # Generative synthesis intensity
    memory_load: float                   # Context/recall intensity
    planning_load: float                 # Sequential decomposition intensity
    execution_load: float                # Tool use and action intensity
    
    # Composite scores
    total_load: float                    # Weighted composite (0.0 - 1.0)
    complexity_score: float              # Task complexity (0.0 - 1.0)
    
    # Metadata
    estimated_tokens: int                # Expected token consumption
    estimated_latency_ms: float          # Expected latency
    confidence: float                    # Load estimation confidence (0.0 - 1.0)


@dataclass(frozen=True)
class RiskProfile:
    """
    Multi-dimensional risk assessment for task execution.
    
    Captures safety, compliance, reliability, and operational risks.
    """
    
    # Risk dimensions (0.0 - 1.0, higher = more risky)
    hallucination_risk: float            # Risk of factual errors
    safety_risk: float                   # Risk of harmful content
    compliance_risk: float               # Regulatory/legal risk
    reliability_risk: float              # Risk of execution failure
    security_risk: float                 # Data leakage/breach risk
    
    # Classification
    risk_class: RiskClass                # Overall risk level
    composite_risk: float                # Weighted composite (0.0 - 1.0)
    
    # Mitigations required
    requires_validation: bool            # Output validation needed
    requires_human_review: bool          # Human oversight needed
    requires_audit_trail: bool           # Audit logging needed
    
    # Metadata
    risk_factors: List[str]              # Identified risk factors
    confidence: float                    # Risk assessment confidence


@dataclass(frozen=True)
class ReasoningRequirements:
    """
    Reasoning depth and pattern requirements.
    
    Specifies the cognitive reasoning patterns needed.
    """
    
    # Reasoning depth
    depth: ReasoningDepth                # Required reasoning depth
    
    # Reasoning patterns required
    requires_chain_of_thought: bool      # Explicit step-by-step reasoning
    requires_multi_step: bool            # Multiple inference steps
    requires_abstraction: bool           # Abstract concept manipulation
    requires_analogy: bool               # Analogical reasoning
    requires_counterfactual: bool        # What-if scenario analysis
    
    # Constraints
    max_steps: Optional[int]             # Maximum reasoning steps
    min_confidence: float                # Minimum answer confidence
    
    # Metadata
    estimated_steps: int                 # Expected reasoning steps
    confidence: float                    # Requirement estimation confidence


@dataclass(frozen=True)
class MemoryRequirements:
    """
    Memory and context requirements.
    
    Specifies what context and memory is needed for execution.
    """
    
    # Memory type
    dependency: MemoryDependency         # Type of memory needed
    
    # Context requirements
    context_window_tokens: int           # Required context window size
    requires_conversation_history: bool  # Need conversation context
    requires_knowledge_base: bool        # Need knowledge graph access
    requires_episodic_memory: bool       # Need specific event recall
    
    # Retrieval requirements
    retrieval_queries: List[str]         # Specific retrieval needs
    min_context_relevance: float         # Minimum context relevance (0.0 - 1.0)
    
    # Metadata
    confidence: float                    # Requirement estimation confidence


@dataclass(frozen=True)
class TimeConstraints:
    """
    Latency and time sensitivity requirements.
    
    Captures time-based constraints for task execution.
    """
    
    # Time sensitivity
    sensitivity: TimeSensitivity         # Time sensitivity class
    
    # Hard constraints
    max_latency_ms: Optional[float]      # Hard latency deadline
    deadline: Optional[datetime]         # Absolute deadline
    
    # Soft preferences
    target_latency_ms: float             # Desired latency
    is_interactive: bool                 # User waiting for response
    is_streaming: bool                   # Supports streaming response
    
    # Metadata
    confidence: float                    # Constraint estimation confidence


@dataclass(frozen=True)
class EconomicConstraints:
    """
    Cost and economic requirements.
    
    Captures budget and cost sensitivity.
    """
    
    # Economic classification
    weight: EconomicWeight               # Economic weight class
    
    # Cost constraints
    max_cost_usd: Optional[Decimal]      # Hard cost ceiling
    target_cost_usd: Decimal             # Desired cost
    
    # Cost sensitivity
    cost_sensitivity: float              # Cost optimization priority (0.0 - 1.0)
    requires_cost_tracking: bool         # Enable detailed cost tracking
    
    # Metadata
    estimated_cost_usd: Decimal          # Estimated cost
    confidence: float                    # Cost estimation confidence


@dataclass(frozen=True)
class SafetyRequirements:
    """
    Safety and compliance requirements.
    
    Captures safety constraints and compliance needs.
    """
    
    # Safety classification
    sensitivity: SafetySensitivity       # Safety sensitivity level
    
    # Compliance requirements
    compliance_frameworks: Set[str]      # Required compliance (HIPAA, SOC2, etc.)
    requires_content_filtering: bool     # Content safety filtering needed
    requires_pii_redaction: bool         # PII redaction needed
    requires_bias_detection: bool        # Bias detection needed
    
    # Safety constraints
    safety_threshold: float              # Minimum safety score (0.0 - 1.0)
    max_toxicity: float                  # Maximum toxicity allowed (0.0 - 1.0)
    
    # Metadata
    safety_risks: List[str]              # Identified safety concerns
    confidence: float                    # Safety assessment confidence


# ============================================================================
# COGNITIVE CLASSIFICATION RESULT
# ============================================================================


@dataclass(frozen=True)
class CognitiveClassification:
    """
    Complete cognitive classification of a task.
    
    Master structure combining all classification dimensions.
    """
    
    # Core classification
    cognitive_class: CognitiveClass      # Primary cognitive mode
    secondary_classes: List[CognitiveClass]  # Additional cognitive modes
    
    # Multi-dimensional profiles
    cognitive_load: CognitiveLoad        # Load estimation
    risk_profile: RiskProfile            # Risk assessment
    reasoning_requirements: ReasoningRequirements  # Reasoning needs
    memory_requirements: MemoryRequirements        # Memory needs
    time_constraints: TimeConstraints    # Time requirements
    economic_constraints: EconomicConstraints      # Cost constraints
    safety_requirements: SafetyRequirements        # Safety needs
    
    # Classification metadata
    classification_confidence: float     # Overall confidence (0.0 - 1.0)
    classification_method: str           # Method used (heuristic, ml, hybrid)
    timestamp: datetime                  # When classified
    
    # Request context
    request_hash: str                    # Request fingerprint
    request_tokens: int                  # Input token count


# ============================================================================
# ROUTING STRUCTURES
# ============================================================================


@dataclass(frozen=True)
class RoutingDecision:
    """
    Intelligent routing decision for a classified task.
    
    Output of the routing engine.
    """
    
    # Primary routing
    selected_model_id: str               # Selected model
    selection_score: float               # Selection confidence (0.0 - 1.0)
    selection_reasoning: str             # Human-readable reasoning
    
    # Alternative options
    alternative_models: List[str]        # Ranked alternatives
    fallback_chain: List[str]            # Intelligent fallback sequence
    
    # Orchestration strategy
    requires_orchestration: bool         # Multi-model orchestration needed
    orchestration_pattern: Optional[str] # Pattern (ensemble, cascade, etc.)
    participating_models: List[str]      # Models in orchestration
    
    # Execution parameters
    temperature: float                   # Recommended temperature
    max_tokens: Optional[int]            # Token limit
    streaming_enabled: bool              # Enable streaming
    
    # Score breakdown
    quality_score: float                 # Quality/capability match
    speed_score: float                   # Latency match
    cost_score: float                    # Cost efficiency
    safety_score: float                  # Safety alignment
    composite_score: float               # Weighted composite
    
    # Metadata
    routing_confidence: float            # Routing decision confidence
    routing_method: str                  # Method used
    timestamp: datetime                  # When routed


@dataclass
class RoutingRequest:
    """
    Request for cognitive routing.
    
    Input to the routing engine.
    """
    
    # Request content
    messages: List[Dict[str, Any]]       # Message history
    task_description: Optional[str] = None  # Optional task hint
    
    # Classification (optional, will be inferred if not provided)
    classification: Optional[CognitiveClassification] = None
    
    # Routing preferences
    weight_quality: float = 0.30         # Quality importance
    weight_speed: float = 0.25           # Speed importance
    weight_cost: float = 0.25            # Cost importance
    weight_safety: float = 0.20          # Safety importance
    
    # Hard constraints
    max_latency_ms: Optional[float] = None
    max_cost_usd: Optional[Decimal] = None
    required_capabilities: Set[str] = field(default_factory=set)
    excluded_models: Set[str] = field(default_factory=set)
    preferred_providers: Set[str] = field(default_factory=set)
    
    # Context
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate routing weights sum to 1.0."""
        total = self.weight_quality + self.weight_speed + self.weight_cost + self.weight_safety
        if not (0.99 <= total <= 1.01):  # Allow small floating point errors
            raise ValueError(f"Routing weights must sum to 1.0, got {total}")


# ============================================================================
# ORCHESTRATION STRUCTURES
# ============================================================================


class OrchestrationPattern(str, Enum):
    """Multi-model orchestration patterns."""
    SINGLE = "single"                    # Single model execution
    ENSEMBLE = "ensemble"                # Parallel ensemble voting
    CASCADE = "cascade"                  # Sequential refinement
    SPECIALIST = "specialist"            # Task-specific routing
    DEBATE = "debate"                    # Multi-model debate
    VERIFICATION = "verification"        # Primary + verifier


@dataclass(frozen=True)
class OrchestrationPlan:
    """
    Multi-model orchestration execution plan.
    
    Defines how multiple models collaborate on a task.
    """
    
    # Orchestration strategy
    pattern: OrchestrationPattern        # Orchestration pattern
    participating_models: List[str]      # Models involved
    
    # Execution flow
    execution_steps: List[Dict[str, Any]]  # Step-by-step execution plan
    aggregation_method: Optional[str]    # How to combine outputs
    
    # Resource allocation
    estimated_total_cost: Decimal        # Total estimated cost
    estimated_total_latency_ms: float    # Total estimated latency
    
    # Quality expectations
    expected_quality_improvement: float  # vs single model (0.0 - 1.0)
    confidence: float                    # Plan confidence (0.0 - 1.0)
    
    # Metadata
    reasoning: str                       # Why this orchestration
    timestamp: datetime                  # When planned


# ============================================================================
# STATISTICS AND MONITORING
# ============================================================================


@dataclass
class RoutingStatistics:
    """Routing system performance statistics."""
    
    total_requests: int = 0
    successful_routes: int = 0
    failed_routes: int = 0
    
    # Classification stats
    classification_accuracy: float = 0.0
    avg_classification_time_ms: float = 0.0
    
    # Routing stats
    avg_routing_time_ms: float = 0.0
    avg_selection_confidence: float = 0.0
    
    # Model usage
    model_usage_counts: Dict[str, int] = field(default_factory=dict)
    cognitive_class_counts: Dict[str, int] = field(default_factory=dict)
    
    # Performance
    avg_cost_per_request: Decimal = Decimal("0.0")
    avg_latency_ms: float = 0.0
    
    # Quality metrics
    user_satisfaction: float = 0.0       # If feedback available
    fallback_rate: float = 0.0


__all__ = [
    # Enums
    "CognitiveClass",
    "RiskClass",
    "ReasoningDepth",
    "EconomicWeight",
    "SafetySensitivity",
    "MemoryDependency",
    "TimeSensitivity",
    "OrchestrationPattern",
    
    # Load and profiles
    "CognitiveLoad",
    "RiskProfile",
    "ReasoningRequirements",
    "MemoryRequirements",
    "TimeConstraints",
    "EconomicConstraints",
    "SafetyRequirements",
    
    # Classification
    "CognitiveClassification",
    
    # Routing
    "RoutingRequest",
    "RoutingDecision",
    "OrchestrationPlan",
    
    # Statistics
    "RoutingStatistics",
]
