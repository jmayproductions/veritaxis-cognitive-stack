# ═══════════════════════════════════════════════════════════════════════════════
# ModelIntelligenceCore - Typed Schemas
# ═══════════════════════════════════════════════════════════════════════════════
# Production-grade type definitions for model intelligence system.
# All structures are immutable, typed, and validated.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Dict, List, Optional, Set, Any, Tuple
from decimal import Decimal


# ═══════════════════════════════════════════════════════════════════════════════
# ENUMERATIONS
# ═══════════════════════════════════════════════════════════════════════════════

class CognitiveClass(Enum):
    """Cognitive capability classification of models."""
    BASIC = "basic"                    # Simple completion, limited reasoning
    INTERMEDIATE = "intermediate"       # Moderate reasoning, pattern recognition
    ADVANCED = "advanced"               # Strong reasoning, multi-step logic
    EXPERT = "expert"                   # Complex reasoning, specialized domains
    FRONTIER = "frontier"               # State-of-the-art, research-grade


class OperationalClass(Enum):
    """Operational deployment classification."""
    ULTRA_FAST = "ultra_fast"          # <100ms P95 latency
    FAST = "fast"                       # <500ms P95 latency
    STANDARD = "standard"               # <2s P95 latency
    SLOW = "slow"                       # <5s P95 latency
    BATCH = "batch"                     # Async, no real-time requirement


class EconomicClass(Enum):
    """Economic cost classification."""
    FREE = "free"                       # No cost (local models)
    MICRO = "micro"                     # <$0.001 per request
    LOW = "low"                         # <$0.01 per request
    MEDIUM = "medium"                   # <$0.10 per request
    HIGH = "high"                       # <$1.00 per request
    PREMIUM = "premium"                 # >$1.00 per request


class TrustClass(Enum):
    """Trust and safety classification."""
    UNVERIFIED = "unverified"          # No safety verification
    BASIC = "basic"                     # Minimal safety controls
    STANDARD = "standard"               # Industry-standard safety
    HARDENED = "hardened"               # Enhanced safety controls
    SOVEREIGN = "sovereign"             # Maximum trust, air-gapped capable


class LatencyClass(Enum):
    """Latency tier classification."""
    ULTRA_LOW = "ultra_low"            # <100ms
    LOW = "low"                         # 100-500ms
    MEDIUM = "medium"                   # 500ms-2s
    HIGH = "high"                       # 2-5s
    VERY_HIGH = "very_high"            # >5s


class CostClass(Enum):
    """Cost tier classification."""
    FREE = "free"
    ULTRA_CHEAP = "ultra_cheap"        # <$0.0001/token
    CHEAP = "cheap"                     # <$0.001/token
    MODERATE = "moderate"               # <$0.01/token
    EXPENSIVE = "expensive"             # <$0.1/token
    PREMIUM = "premium"                 # >$0.1/token


class RiskLevel(Enum):
    """Risk level classification."""
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class SpecializationDomain(Enum):
    """Model specialization domains."""
    GENERAL = "general"
    CODE = "code"
    MATH = "math"
    SCIENCE = "science"
    CREATIVE = "creative"
    CHAT = "chat"
    INSTRUCTION = "instruction"
    REASONING = "reasoning"
    VISION = "vision"
    AUDIO = "audio"
    MULTIMODAL = "multimodal"
    EMBEDDING = "embedding"
    ANALYSIS = "analysis"
    CLASSIFICATION = "classification"
    SUMMARIZATION = "summarization"


class TaskType(Enum):
    """Task type classification."""
    CHAT = "chat"
    COMPLETION = "completion"
    REASONING = "reasoning"
    CODE_GENERATION = "code_generation"
    CODE_REVIEW = "code_review"
    ANALYSIS = "analysis"
    CLASSIFICATION = "classification"
    SUMMARIZATION = "summarization"
    CREATIVE_WRITING = "creative_writing"
    QUESTION_ANSWERING = "question_answering"
    TRANSLATION = "translation"
    EXTRACTION = "extraction"
    PLANNING = "planning"
    CRITIQUE = "critique"
    MATH = "math"
    SCIENCE = "science"


# ═══════════════════════════════════════════════════════════════════════════════
# CORE DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass(frozen=True)
class ModelDimensions:
    """
    Multi-dimensional model characteristics.
    
    Immutable profile of a model's cognitive, operational, and economic properties.
    All scores are normalized 0.0-1.0 unless otherwise specified.
    """
    # Cognitive dimensions
    reasoning_depth: float                    # 0.0-1.0: Depth of logical reasoning
    creativity_score: float                   # 0.0-1.0: Creative output quality
    determinism_score: float                  # 0.0-1.0: Output consistency (1.0 = fully deterministic)
    context_window: int                       # Max tokens in context
    memory_efficiency: float                  # 0.0-1.0: Memory usage efficiency
    
    # Risk dimensions
    hallucination_risk: float                 # 0.0-1.0: Tendency to hallucinate
    reliability_score: float                  # 0.0-1.0: Overall reliability
    safety_alignment: float                   # 0.0-1.0: Safety/alignment quality
    compliance_capability: float              # 0.0-1.0: Regulatory compliance
    
    # Performance dimensions
    latency_p50_ms: float                     # Median latency (milliseconds)
    latency_p95_ms: float                     # P95 latency (milliseconds)
    latency_p99_ms: float                     # P99 latency (milliseconds)
    throughput_tps: float                     # Tokens per second
    
    # Economic dimensions
    cost_per_input_token: Decimal             # USD per input token
    cost_per_output_token: Decimal            # USD per output token
    cost_per_request_base: Decimal            # Fixed cost per request
    
    # Specialization
    specialization_domains: Set[SpecializationDomain]
    optimal_task_types: Set[TaskType]
    weakness_profiles: Set[str]               # Known weaknesses
    failure_patterns: Set[str]                # Common failure modes
    
    # Metadata
    max_output_tokens: int
    supports_streaming: bool
    supports_functions: bool
    supports_vision: bool
    supports_audio: bool
    
    def __post_init__(self):
        """Validate dimension ranges."""
        normalized_fields = [
            'reasoning_depth', 'creativity_score', 'determinism_score',
            'memory_efficiency', 'hallucination_risk', 'reliability_score',
            'safety_alignment', 'compliance_capability'
        ]
        for field_name in normalized_fields:
            value = getattr(self, field_name)
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{field_name} must be in range [0.0, 1.0], got {value}")


@dataclass(frozen=True)
class ModelTaxonomy:
    """
    Taxonomic classification of a model.
    
    Places the model in the cognitive/operational/economic/trust taxonomy.
    """
    cognitive_class: CognitiveClass
    operational_class: OperationalClass
    economic_class: EconomicClass
    trust_class: TrustClass
    
    # Derived classifications
    latency_class: LatencyClass
    cost_class: CostClass
    
    # Tier scoring (1-5, where 5 is best)
    overall_tier: int                         # 1-5 overall quality tier
    reasoning_tier: int                       # 1-5 reasoning capability
    speed_tier: int                           # 1-5 speed tier
    cost_tier: int                            # 1-5 cost efficiency (lower cost = higher tier)
    safety_tier: int                          # 1-5 safety/alignment
    
    def __post_init__(self):
        """Validate tier ranges."""
        for field_name in ['overall_tier', 'reasoning_tier', 'speed_tier', 'cost_tier', 'safety_tier']:
            value = getattr(self, field_name)
            if not 1 <= value <= 5:
                raise ValueError(f"{field_name} must be in range [1, 5], got {value}")


@dataclass(frozen=True)
class ModelCapabilities:
    """
    Structured capability profile.
    
    Defines what the model can and cannot do.
    """
    # Core capabilities
    can_stream: bool
    can_use_tools: bool
    can_process_vision: bool
    can_process_audio: bool
    can_process_video: bool
    can_generate_code: bool
    can_execute_code: bool
    
    # Advanced capabilities
    supports_json_mode: bool
    supports_structured_output: bool
    supports_embeddings: bool
    supports_fine_tuning: bool
    supports_function_calling: bool
    supports_parallel_tools: bool
    
    # Domain expertise
    strong_domains: Set[SpecializationDomain]
    weak_domains: Set[SpecializationDomain]
    
    # Context capabilities
    max_context_tokens: int
    max_output_tokens: int
    supports_long_context: bool                # >32k tokens
    supports_ultra_long_context: bool          # >128k tokens
    
    # Safety capabilities
    has_content_filtering: bool
    has_pii_detection: bool
    has_jailbreak_defense: bool
    has_prompt_injection_defense: bool


@dataclass(frozen=True)
class ModelRiskProfile:
    """
    Comprehensive risk assessment for a model.
    """
    # Hallucination risks
    hallucination_risk_level: RiskLevel
    hallucination_domains: Set[str]           # Domains with high hallucination risk
    hallucination_mitigation: List[str]       # Recommended mitigations
    
    # Safety risks
    safety_risk_level: RiskLevel
    known_jailbreaks: List[str]               # Known jailbreak patterns
    safety_gaps: List[str]                    # Known safety gaps
    
    # Compliance risks
    compliance_risk_level: RiskLevel
    regulatory_restrictions: Set[str]         # GDPR, HIPAA, etc.
    data_residency_concerns: List[str]
    
    # Operational risks
    reliability_risk_level: RiskLevel
    known_failure_modes: List[str]
    error_rate_percentage: float              # Historical error rate
    downtime_percentage: float                # Historical downtime
    
    # Security risks
    security_risk_level: RiskLevel
    data_privacy_level: str                   # none, basic, standard, high, maximum
    model_extraction_risk: RiskLevel
    prompt_leakage_risk: RiskLevel


@dataclass(frozen=True)
class ModelEconomics:
    """
    Economic model for a provider/model combination.
    """
    # Token costs
    cost_per_1k_input_tokens: Decimal
    cost_per_1k_output_tokens: Decimal
    cost_per_1k_cache_write_tokens: Decimal
    cost_per_1k_cache_read_tokens: Decimal
    
    # Request costs
    base_cost_per_request: Decimal
    cost_per_image: Decimal
    cost_per_audio_second: Decimal
    
    # Infrastructure costs (if self-hosted)
    hosting_cost_per_hour: Optional[Decimal]
    gpu_cost_per_hour: Optional[Decimal]
    storage_cost_per_gb: Optional[Decimal]
    
    # Scaling costs
    cold_start_cost: Decimal                  # Cost of cold start
    warmup_cost: Decimal                      # Cost to keep warm
    
    # Budget metadata
    estimated_cost_per_1k_requests: Decimal   # Average estimated cost
    cost_volatility: float                    # 0.0-1.0: Price stability


@dataclass(frozen=True)
class ModelLatencyProfile:
    """
    Latency characteristics of a model.
    """
    # Latency distribution (milliseconds)
    p50_latency_ms: float
    p75_latency_ms: float
    p90_latency_ms: float
    p95_latency_ms: float
    p99_latency_ms: float
    p999_latency_ms: float
    
    # Time-to-first-token (for streaming)
    ttft_p50_ms: Optional[float]
    ttft_p95_ms: Optional[float]
    
    # Throughput
    tokens_per_second: float
    requests_per_second: float
    
    # Scaling characteristics
    cold_start_penalty_ms: float
    warmup_time_ms: float
    batch_size_optimal: int
    
    # Context-dependent latency
    latency_per_1k_input_tokens_ms: float     # Incremental latency per 1k input tokens
    latency_per_1k_output_tokens_ms: float    # Incremental latency per 1k output tokens


@dataclass(frozen=True)
class TaskAffinityScore:
    """
    Affinity score for a specific task type.
    """
    task_type: TaskType
    affinity_score: float                     # 0.0-1.0: How well suited
    confidence: float                         # 0.0-1.0: Confidence in score
    reasoning: str                            # Why this score
    
    # Performance expectations
    expected_quality: float                   # 0.0-1.0
    expected_latency_ms: float
    expected_cost_usd: Decimal
    
    # Recommendations
    recommended: bool
    alternative_models: List[str]             # Better alternatives if not recommended
    
    def __post_init__(self):
        """Validate score ranges."""
        if not 0.0 <= self.affinity_score <= 1.0:
            raise ValueError(f"affinity_score must be in [0.0, 1.0], got {self.affinity_score}")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(f"confidence must be in [0.0, 1.0], got {self.confidence}")
        if not 0.0 <= self.expected_quality <= 1.0:
            raise ValueError(f"expected_quality must be in [0.0, 1.0], got {self.expected_quality}")


@dataclass(frozen=True)
class ModelProfile:
    """
    Complete intelligence profile for a model.
    
    This is the central data structure containing all knowledge about a model.
    """
    # Identity
    model_id: str                             # Unique identifier (e.g., "gpt-4-turbo-2024-04-09")
    provider: str                             # Provider name (e.g., "openai")
    model_name: str                           # Display name
    model_family: str                         # Model family (e.g., "gpt-4")
    version: str                              # Version string
    
    # Multi-dimensional characteristics
    dimensions: ModelDimensions
    taxonomy: ModelTaxonomy
    capabilities: ModelCapabilities
    risk_profile: ModelRiskProfile
    economics: ModelEconomics
    latency_profile: ModelLatencyProfile
    
    # Task affinity mapping
    task_affinities: Dict[TaskType, TaskAffinityScore]
    
    # Dynamic metrics (updated from runtime)
    observed_metrics: Optional[ObservedMetrics] = None
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    profile_version: str = "1.0.0"
    
    # Provenance
    data_sources: List[str] = field(default_factory=list)  # Where profile data came from
    confidence_score: float = 1.0             # 0.0-1.0: Confidence in profile accuracy


@dataclass
class ObservedMetrics:
    """
    Runtime-observed metrics (mutable).
    
    Updated dynamically from actual usage.
    """
    # Usage statistics
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    
    # Performance observations
    avg_latency_ms: float = 0.0
    avg_tokens_per_second: float = 0.0
    avg_cost_per_request: Decimal = Decimal("0")
    
    # Quality observations
    hallucination_incidents: int = 0
    safety_violations: int = 0
    user_satisfaction_score: float = 0.0      # 0.0-1.0 if available
    
    # Reliability observations
    error_rate: float = 0.0                   # 0.0-1.0
    timeout_rate: float = 0.0                 # 0.0-1.0
    
    # Timestamps
    first_observed: Optional[datetime] = None
    last_observed: Optional[datetime] = None
    observation_window_hours: float = 24.0


@dataclass(frozen=True)
class SelectionRequest:
    """
    Request for intelligent model selection.
    """
    # Task definition
    task_type: TaskType
    task_description: Optional[str] = None
    
    # Requirements
    required_capabilities: Set[str] = field(default_factory=set)
    min_reasoning_score: float = 0.0
    max_latency_ms: Optional[float] = None
    max_cost_usd: Optional[Decimal] = None
    
    # Preferences (0.0-1.0 weights, must sum to 1.0)
    weight_quality: float = 0.25
    weight_speed: float = 0.25
    weight_cost: float = 0.25
    weight_safety: float = 0.25
    
    # Constraints
    allowed_providers: Optional[Set[str]] = None
    excluded_models: Optional[Set[str]] = None
    require_streaming: bool = False
    require_functions: bool = False
    
    # Context
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    priority_level: int = 1                   # 1-5
    
    def __post_init__(self):
        """Validate selection request."""
        total_weight = self.weight_quality + self.weight_speed + self.weight_cost + self.weight_safety
        if not 0.99 <= total_weight <= 1.01:  # Allow small floating point error
            raise ValueError(f"Weights must sum to 1.0, got {total_weight}")


@dataclass(frozen=True)
class SelectionResult:
    """
    Result of intelligent model selection.
    """
    # Selected model
    selected_model_id: str
    selected_provider: str
    
    # Selection reasoning
    selection_score: float                    # 0.0-1.0: Overall fitness score
    reasoning: str                            # Human-readable explanation
    
    # Score breakdown
    quality_score: float                      # 0.0-1.0
    speed_score: float                        # 0.0-1.0
    cost_score: float                         # 0.0-1.0
    safety_score: float                       # 0.0-1.0
    
    # Expectations
    expected_latency_ms: float
    expected_cost_usd: Decimal
    expected_quality: float                   # 0.0-1.0
    
    # Alternatives
    alternative_models: List[Tuple[str, float]]  # (model_id, score) sorted by score
    
    # Metadata
    selection_timestamp: datetime = field(default_factory=datetime.utcnow)
    confidence: float = 1.0                   # 0.0-1.0


@dataclass
class CapabilityEdge:
    """
    Edge in the capability graph connecting two models.
    """
    source_model: str
    target_model: str
    relationship_type: str                    # upgrade, downgrade, alternative, complement
    similarity_score: float                   # 0.0-1.0
    reasoning: str


@dataclass
class CapabilityNode:
    """
    Node in the capability graph representing a model.
    """
    model_id: str
    capabilities: Set[str]
    tier: int                                 # 1-5
    edges: List[CapabilityEdge] = field(default_factory=list)


__all__ = [
    # Enums
    "CognitiveClass",
    "OperationalClass",
    "EconomicClass",
    "TrustClass",
    "LatencyClass",
    "CostClass",
    "RiskLevel",
    "SpecializationDomain",
    "TaskType",
    
    # Core structures
    "ModelDimensions",
    "ModelTaxonomy",
    "ModelCapabilities",
    "ModelRiskProfile",
    "ModelEconomics",
    "ModelLatencyProfile",
    "TaskAffinityScore",
    "ModelProfile",
    "ObservedMetrics",
    
    # Selection structures
    "SelectionRequest",
    "SelectionResult",
    
    # Graph structures
    "CapabilityEdge",
    "CapabilityNode",
]
