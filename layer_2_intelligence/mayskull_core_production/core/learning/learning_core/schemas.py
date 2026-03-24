"""
LearningCore Schemas

Complete type system for platform learning and adaptation.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum


# Enums

class FeedbackType(Enum):
    """Feedback type classification."""
    USER = "user"
    SYSTEM = "system"
    PERFORMANCE = "performance"
    ERROR = "error"
    GOVERNANCE = "governance"
    ECONOMIC = "economic"
    AGENT = "agent"
    SECURITY = "security"


class FeedbackSentiment(Enum):
    """Feedback sentiment."""
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    CRITICAL = "critical"


class LearningMode(Enum):
    """Learning operation mode."""
    CONTINUOUS = "continuous"
    BATCH = "batch"
    EPISODIC = "episodic"
    HYBRID = "hybrid"


class OptimizationTarget(Enum):
    """Optimization target."""
    ROUTING_QUALITY = "routing_quality"
    COST_EFFICIENCY = "cost_efficiency"
    SAFETY = "safety"
    RELIABILITY = "reliability"
    TRUST = "trust"
    PROFIT = "profit"
    RESPONSE_QUALITY = "response_quality"
    AGENT_PERFORMANCE = "agent_performance"


class LearningAlgorithm(Enum):
    """Learning algorithm type."""
    REINFORCEMENT = "reinforcement"
    STATISTICAL = "statistical"
    HEURISTIC = "heuristic"
    RULE_EVOLUTION = "rule_evolution"
    POLICY_GRADIENT = "policy_gradient"
    Q_LEARNING = "q_learning"
    BANDIT = "bandit"
    EVOLUTIONARY = "evolutionary"


class EvolutionStrategy(Enum):
    """Strategy evolution approach."""
    MUTATION = "mutation"
    CROSSOVER = "crossover"
    GRADIENT = "gradient"
    GENETIC = "genetic"
    SIMULATED_ANNEALING = "simulated_annealing"


class LearningState(Enum):
    """Learning operation state."""
    IDLE = "idle"
    COLLECTING = "collecting"
    LEARNING = "learning"
    EVALUATING = "evaluating"
    DEPLOYING = "deploying"
    ROLLING_BACK = "rolling_back"


# DataClasses

@dataclass
class FeedbackSignal:
    """Unified feedback signal."""
    signal_id: str
    feedback_type: FeedbackType
    sentiment: FeedbackSentiment
    source: str  # user_id, system_component, agent_id
    target: str  # what component/aspect feedback is about
    score: float  # -1.0 to 1.0
    content: Dict[str, Any]
    context: Dict[str, Any]
    timestamp: datetime
    processed: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PerformanceMetric:
    """Performance measurement."""
    metric_id: str
    component: str
    metric_name: str
    value: float
    baseline: Optional[float]
    improvement: Optional[float]
    timestamp: datetime
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class LearningEpisode:
    """Learning episode record."""
    episode_id: str
    learning_domain: str  # routing, economic, governance, etc.
    algorithm: LearningAlgorithm
    state_before: Dict[str, Any]
    actions_taken: List[Dict[str, Any]]
    rewards: List[float]
    state_after: Dict[str, Any]
    total_reward: float
    success: bool
    timestamp: datetime
    duration_ms: float


@dataclass
class StrategyCandidate:
    """Strategy evolution candidate."""
    candidate_id: str
    strategy_type: str
    parameters: Dict[str, Any]
    parent_id: Optional[str]
    generation: int
    fitness_score: float
    evaluation_count: int
    created_at: datetime
    mutations: List[str] = field(default_factory=list)


@dataclass
class RoutingPattern:
    """Learned routing pattern."""
    pattern_id: str
    input_features: Dict[str, Any]
    model_selection: str
    success_rate: float
    avg_cost: float
    avg_latency_ms: float
    confidence: float
    usage_count: int
    last_used: datetime


@dataclass
class FailurePattern:
    """Learned failure pattern."""
    pattern_id: str
    failure_type: str
    conditions: Dict[str, Any]
    frequency: int
    severity: float
    mitigation: Optional[str]
    first_seen: datetime
    last_seen: datetime
    resolved: bool = False


@dataclass
class PolicyUpdate:
    """Policy learning update."""
    update_id: str
    policy_name: str
    old_parameters: Dict[str, Any]
    new_parameters: Dict[str, Any]
    improvement_score: float
    validation_passed: bool
    applied: bool
    timestamp: datetime
    rollback_available: bool


@dataclass
class ModelScore:
    """Model scoring evolution."""
    model_id: str
    base_score: float
    learned_adjustment: float
    final_score: float
    success_count: int
    failure_count: int
    avg_latency_ms: float
    avg_cost: float
    confidence: float
    last_updated: datetime


@dataclass
class MemoryReinforcement:
    """Memory reinforcement record."""
    memory_id: str
    reinforcement_type: str  # positive, negative, decay
    strength_delta: float
    access_count: int
    success_rate: float
    timestamp: datetime
    reason: str


@dataclass
class EconomicOptimization:
    """Economic learning result."""
    optimization_id: str
    target_metric: str  # cost, profit, roi, margin
    baseline_value: float
    optimized_value: float
    improvement_pct: float
    strategy_changes: Dict[str, Any]
    timestamp: datetime
    validated: bool


@dataclass
class AgentPerformance:
    """Agent performance learning."""
    agent_id: str
    task_success_rate: float
    avg_response_time_ms: float
    quality_score: float
    trust_score: float
    reputation_score: float
    specializations: List[str]
    improvement_trend: float
    timestamp: datetime


@dataclass
class LearningSchedule:
    """Learning task schedule."""
    schedule_id: str
    learning_domain: str
    algorithm: LearningAlgorithm
    frequency: str  # cron expression
    priority: int
    enabled: bool
    last_run: Optional[datetime]
    next_run: datetime
    config: Dict[str, Any] = field(default_factory=dict)


@dataclass
class LearningCheckpoint:
    """Learning state checkpoint."""
    checkpoint_id: str
    timestamp: datetime
    learning_state: Dict[str, Any]
    model_states: Dict[str, Any]
    performance_baseline: Dict[str, Any]
    version: str
    description: str


@dataclass
class RollbackRecord:
    """Learning rollback record."""
    rollback_id: str
    checkpoint_id: str
    reason: str
    rolled_back_changes: List[str]
    timestamp: datetime
    success: bool
    recovery_time_ms: float


@dataclass
class LearningInsight:
    """Learned insight."""
    insight_id: str
    insight_type: str
    description: str
    confidence: float
    supporting_data: Dict[str, Any]
    actionable: bool
    actions_taken: List[str]
    timestamp: datetime
    impact_score: float


@dataclass
class AdaptationRule:
    """Learned adaptation rule."""
    rule_id: str
    condition: str
    action: str
    priority: int
    success_count: int
    failure_count: int
    confidence: float
    created_at: datetime
    last_applied: Optional[datetime]
    enabled: bool


@dataclass
class LearningStatistics:
    """Learning system statistics."""
    total_feedback_signals: int
    processed_signals: int
    learning_episodes: int
    successful_adaptations: int
    failed_adaptations: int
    rollbacks: int
    avg_improvement_pct: float
    learning_domains_active: List[str]
    last_updated: datetime
