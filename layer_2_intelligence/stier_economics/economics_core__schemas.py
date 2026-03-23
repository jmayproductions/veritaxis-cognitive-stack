"""
EconomicsCore Schemas

Complete type system for AI economic intelligence.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any


class CostCategory(str, Enum):
    """Cost categorization."""
    TOKEN = "token"  # Token-based costs
    COMPUTE = "compute"  # Compute/GPU costs
    MEMORY = "memory"  # Memory storage costs
    ORCHESTRATION = "orchestration"  # Orchestration overhead
    INFRASTRUCTURE = "infrastructure"  # Infrastructure costs
    NETWORK = "network"  # Network/transfer costs


class PricingModel(str, Enum):
    """Pricing models."""
    PAY_PER_USE = "pay_per_use"  # Usage-based
    TIERED = "tiered"  # Volume tiers
    SUBSCRIPTION = "subscription"  # Fixed subscription
    DYNAMIC = "dynamic"  # Dynamic pricing
    AUCTION = "auction"  # Auction-based
    FREEMIUM = "freemium"  # Free + premium


class RiskLevel(str, Enum):
    """Financial risk levels."""
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"
    CATASTROPHIC = "catastrophic"


class ValueTier(str, Enum):
    """Value tiers for tasks."""
    CRITICAL = "critical"  # Mission-critical
    HIGH = "high"  # High value
    STANDARD = "standard"  # Standard value
    LOW = "low"  # Low value
    NEGLIGIBLE = "negligible"  # Minimal value


class BudgetStatus(str, Enum):
    """Budget status."""
    AVAILABLE = "available"
    WARNING = "warning"  # Approaching limit
    DEPLETED = "depleted"
    EXCEEDED = "exceeded"
    SUSPENDED = "suspended"


class EconomicDecision(str, Enum):
    """Economic routing decisions."""
    APPROVE = "approve"  # Approve operation
    OPTIMIZE = "optimize"  # Optimize cost
    THROTTLE = "throttle"  # Throttle usage
    DEFER = "defer"  # Defer to cheaper time
    DENY = "deny"  # Deny due to cost
    ESCALATE = "escalate"  # Escalate for approval


@dataclass
class TokenCost:
    """Token-level cost structure."""
    model_id: str
    input_tokens: int
    output_tokens: int
    input_cost_per_token: float
    output_cost_per_token: float
    total_cost: float
    currency: str = "USD"
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ComputeCost:
    """Compute-level cost structure."""
    compute_type: str  # GPU, CPU, TPU
    instance_type: str
    duration_seconds: float
    cost_per_second: float
    total_cost: float
    utilization: float
    currency: str = "USD"
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CostBreakdown:
    """Complete cost breakdown."""
    task_id: str
    timestamp: datetime
    token_cost: float
    compute_cost: float
    memory_cost: float
    orchestration_cost: float
    infrastructure_cost: float
    network_cost: float
    total_cost: float
    currency: str = "USD"
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ROIEstimate:
    """ROI estimation."""
    task_id: str
    estimated_cost: float
    estimated_value: float
    estimated_roi: float  # (value - cost) / cost
    confidence: float  # 0.0-1.0
    value_tier: ValueTier
    business_impact: float
    opportunity_cost: float
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PricingTier:
    """Pricing tier definition."""
    tier_id: str
    tier_name: str
    min_usage: int
    max_usage: Optional[int]
    price_per_unit: float
    discount_percentage: float
    features: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Budget:
    """Budget allocation."""
    budget_id: str
    owner: str
    category: Optional[CostCategory]
    total_allocated: float
    spent: float
    remaining: float
    period_start: datetime
    period_end: datetime
    status: BudgetStatus
    alert_threshold: float = 0.8  # Alert at 80%
    currency: str = "USD"
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MarginRequirement:
    """Margin protection requirement."""
    task_type: str
    minimum_margin: float  # Minimum profit margin (%)
    target_margin: float  # Target profit margin (%)
    cost_ceiling: float  # Maximum cost allowed
    value_floor: float  # Minimum value required
    enforcement: str = "soft"  # soft, hard
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EconomicContext:
    """Economic context for decision-making."""
    request_id: str
    task_type: str
    estimated_cost: float
    estimated_value: float
    budget_available: float
    margin_requirement: Optional[MarginRequirement]
    risk_tolerance: RiskLevel
    optimization_priority: str  # cost, value, balanced
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ProfitMetrics:
    """Profit calculation metrics."""
    revenue: float
    total_cost: float
    gross_profit: float
    margin_percentage: float
    roi: float
    timestamp: datetime = field(default_factory=datetime.utcnow)
    breakdown: Dict[str, float] = field(default_factory=dict)


@dataclass
class ResourceValuation:
    """Resource value assessment."""
    resource_type: str
    resource_id: str
    acquisition_cost: float
    usage_value: float
    depreciation: float
    current_value: float
    utilization_rate: float
    value_score: float  # 0.0-1.0
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class FinancialRisk:
    """Financial risk assessment."""
    risk_id: str
    category: str
    risk_level: RiskLevel
    risk_score: float  # 0.0-1.0
    potential_loss: float
    probability: float
    mitigation: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EconomicDecisionResult:
    """Economic routing decision."""
    decision_id: str
    request_id: str
    decision: EconomicDecision
    rationale: str
    cost_estimate: float
    value_estimate: float
    roi_estimate: float
    margin_estimate: float
    alternatives: List[Dict[str, Any]] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class RevenueMetrics:
    """Revenue tracking metrics."""
    period: str
    total_revenue: float
    revenue_by_tier: Dict[str, float]
    revenue_by_customer: Dict[str, float]
    revenue_by_model: Dict[str, float]
    average_revenue_per_user: float
    customer_lifetime_value: float
    churn_rate: float
    growth_rate: float
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class EconomicStatistics:
    """Economic system statistics."""
    total_requests: int
    total_cost: float
    total_revenue: float
    total_profit: float
    average_margin: float
    average_roi: float
    budget_utilization: float
    cost_per_request: float
    by_category: Dict[str, Dict[str, float]]
    timestamp: datetime = field(default_factory=datetime.utcnow)
