"""
Model Switching & Cost Governor
================================

Drop-in logic for intelligent model selection and cost control:
- Use cheap models by default
- Escalate to expensive ones only when needed
- Cap monthly burn automatically
- Track usage and optimize spend

Key Features:
-------------
- Automatic model tier selection based on task complexity
- Real-time cost tracking with budget enforcement
- Monthly burn rate monitoring and caps
- Model performance analytics
- Cost optimization recommendations

Author: JMAY Framework
Version: 1.0.0
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Optional, List, Callable, Any
from datetime import datetime, timedelta
import logging
import json
from pathlib import Path


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelTier(Enum):
    """Model tiers based on cost and capability."""
    NANO = "nano"          # Cheapest, simplest tasks
    MICRO = "micro"        # Very cheap, simple tasks
    STANDARD = "standard"  # Default tier, balanced
    PREMIUM = "premium"    # Expensive, complex tasks
    ULTRA = "ultra"        # Most expensive, highest capability


class ComplexityLevel(Enum):
    """Task complexity levels."""
    TRIVIAL = "trivial"
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"
    EXPERT = "expert"


@dataclass
class ModelConfig:
    """
    Configuration for a specific model.
    
    Attributes:
        name: Model identifier (e.g., "gpt-3.5-turbo")
        tier: Cost/capability tier
        cost_per_1k_tokens: Input token cost
        cost_per_1k_output_tokens: Output token cost
        max_tokens: Maximum context length
        capabilities: List of model capabilities
        recommended_for: Task types this model excels at
    """
    name: str
    tier: ModelTier
    cost_per_1k_tokens: float
    cost_per_1k_output_tokens: float
    max_tokens: int = 4096
    capabilities: List[str] = field(default_factory=list)
    recommended_for: List[str] = field(default_factory=list)
    
    def calculate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Calculate total cost for token usage."""
        input_cost = (input_tokens / 1000) * self.cost_per_1k_tokens
        output_cost = (output_tokens / 1000) * self.cost_per_1k_output_tokens
        return input_cost + output_cost


@dataclass
class UsageRecord:
    """
    Record of model usage for tracking.
    
    Attributes:
        timestamp: When the usage occurred
        model_name: Which model was used
        input_tokens: Number of input tokens
        output_tokens: Number of output tokens
        cost_usd: Total cost in USD
        task_type: Type of task performed
        complexity: Task complexity level
        latency_ms: Response latency in milliseconds
        success: Whether the task succeeded
    """
    timestamp: datetime
    model_name: str
    input_tokens: int
    output_tokens: int
    cost_usd: float
    task_type: str = "general"
    complexity: ComplexityLevel = ComplexityLevel.MODERATE
    latency_ms: Optional[float] = None
    success: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "timestamp": self.timestamp.isoformat(),
            "model": self.model_name,
            "tokens": {
                "input": self.input_tokens,
                "output": self.output_tokens,
                "total": self.input_tokens + self.output_tokens
            },
            "cost_usd": self.cost_usd,
            "task_type": self.task_type,
            "complexity": self.complexity.value,
            "latency_ms": self.latency_ms,
            "success": self.success,
            "metadata": self.metadata
        }


class BudgetExceededError(Exception):
    """Raised when budget limits are exceeded."""
    
    def __init__(
        self,
        message: str,
        current_spend: float,
        budget_limit: float,
        period: str = "monthly"
    ):
        super().__init__(message)
        self.current_spend = current_spend
        self.budget_limit = budget_limit
        self.period = period
        self.timestamp = datetime.utcnow()


@dataclass
class ModelSwitchDecision:
    """
    Decision about which model to use.
    
    Attributes:
        selected_model: Name of selected model
        selected_tier: Tier of selected model
        reason: Why this model was selected
        estimated_cost: Estimated cost for this usage
        alternative_models: Other models that were considered
        confidence: Confidence in this decision (0-1)
    """
    selected_model: str
    selected_tier: ModelTier
    reason: str
    estimated_cost: float
    alternative_models: List[str] = field(default_factory=list)
    confidence: float = 1.0
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "model": self.selected_model,
            "tier": self.selected_tier.value,
            "reason": self.reason,
            "estimated_cost": self.estimated_cost,
            "alternatives": self.alternative_models,
            "confidence": self.confidence,
            "timestamp": self.timestamp.isoformat()
        }


class CostTracker:
    """
    Track and manage costs across all model usage.
    
    Provides real-time cost tracking, budget enforcement, and analytics.
    """
    
    def __init__(
        self,
        monthly_budget_usd: float,
        warning_threshold: float = 0.8,
        storage_path: Optional[str] = None
    ):
        """
        Initialize cost tracker.
        
        Args:
            monthly_budget_usd: Monthly budget limit
            warning_threshold: Warn when spending exceeds this fraction
            storage_path: Path to persist usage data
        """
        # Validate budget
        if not isinstance(monthly_budget_usd, (int, float)):
            raise TypeError(f"Budget must be number, got {type(monthly_budget_usd)}")
        if monthly_budget_usd <= 0:
            raise ValueError(f"Budget must be positive: {monthly_budget_usd}")
        if monthly_budget_usd > 1_000_000:
            raise ValueError(f"Budget too high (max $1M): ${monthly_budget_usd}")
        
        # Validate threshold
        if not isinstance(warning_threshold, (int, float)):
            raise TypeError(f"Warning threshold must be number, got {type(warning_threshold)}")
        if not (0 < warning_threshold <= 1):
            raise ValueError(f"Warning threshold must be 0-1: {warning_threshold}")
        
        self.monthly_budget = float(monthly_budget_usd)
        self.warning_threshold = float(warning_threshold)
        self.storage_path = Path(storage_path) if storage_path else None
        
        # Usage tracking
        self.usage_records: List[UsageRecord] = []
        self.daily_spend: Dict[str, float] = {}
        self.monthly_spend: Dict[str, float] = {}
        self.model_usage_count: Dict[str, int] = {}
        
        # Load existing data if available
        if self.storage_path and self.storage_path.exists():
            self._load_usage_data()
        
        logger.info(f"[OK] Cost tracker initialized with ${monthly_budget_usd}/month budget")
    
    def record_usage(self, record: UsageRecord):
        """
        Record a model usage event.
        
        Args:
            record: UsageRecord to track
        """
        # Validate record
        if not isinstance(record, UsageRecord):
            raise TypeError(f"Expected UsageRecord, got {type(record)}")
        
        # Validate cost is reasonable
        if record.cost_usd < 0:
            raise ValueError(f"Cost cannot be negative: ${record.cost_usd}")
        if record.cost_usd > 10_000:  # Sanity check for single request
            logger.warning(f"[WARN] Unusually high single request cost: ${record.cost_usd}")
        
        # Validate token counts
        if record.input_tokens < 0 or record.output_tokens < 0:
            raise ValueError(f"Token counts cannot be negative")
        if record.input_tokens > 1_000_000 or record.output_tokens > 1_000_000:
            raise ValueError(f"Token count exceeds limit (max 1M each)")
        
        self.usage_records.append(record)
        
        # Update daily spend
        date_key = record.timestamp.strftime("%Y-%m-%d")
        self.daily_spend[date_key] = \
            self.daily_spend.get(date_key, 0.0) + record.cost_usd
        
        # Update monthly spend
        month_key = record.timestamp.strftime("%Y-%m")
        self.monthly_spend[month_key] = \
            self.monthly_spend.get(month_key, 0.0) + record.cost_usd
        
        # Update model usage count
        self.model_usage_count[record.model_name] = \
            self.model_usage_count.get(record.model_name, 0) + 1
        
        # Check budget
        current_month = datetime.utcnow().strftime("%Y-%m")
        current_spend = self.monthly_spend.get(current_month, 0.0)
        
        if current_spend > self.monthly_budget:
            raise BudgetExceededError(
                f"Monthly budget of ${self.monthly_budget} exceeded",
                current_spend=current_spend,
                budget_limit=self.monthly_budget
            )
        
        # Warning threshold
        if current_spend >= self.monthly_budget * self.warning_threshold:
            logger.warning(
                f"[WARN] Budget warning: ${current_spend:.2f} / ${self.monthly_budget} "
                f"({(current_spend/self.monthly_budget)*100:.1f}%)"
            )
        
        # Persist data
        if self.storage_path:
            self._save_usage_data()
    
    def get_current_month_spend(self) -> float:
        """Get total spend for current month."""
        current_month = datetime.utcnow().strftime("%Y-%m")
        return self.monthly_spend.get(current_month, 0.0)
    
    def get_remaining_budget(self) -> float:
        """Get remaining budget for current month."""
        return max(0.0, self.monthly_budget - self.get_current_month_spend())
    
    def get_budget_utilization(self) -> float:
        """Get budget utilization as percentage (0-100)."""
        current_spend = self.get_current_month_spend()
        return (current_spend / self.monthly_budget) * 100
    
    def get_usage_stats(self, days: int = 30) -> Dict[str, Any]:
        """
        Get usage statistics for the last N days.
        
        Args:
            days: Number of days to analyze
        
        Returns:
            Dict with comprehensive usage statistics
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        recent_records = [
            r for r in self.usage_records 
            if r.timestamp >= cutoff_date
        ]
        
        if not recent_records:
            return {"message": "No usage data in specified period"}
        
        total_cost = sum(r.cost_usd for r in recent_records)
        total_tokens = sum(r.input_tokens + r.output_tokens for r in recent_records)
        
        # Model breakdown
        model_costs = {}
        model_tokens = {}
        for record in recent_records:
            model_costs[record.model_name] = \
                model_costs.get(record.model_name, 0.0) + record.cost_usd
            model_tokens[record.model_name] = \
                model_tokens.get(record.model_name, 0) + \
                record.input_tokens + record.output_tokens
        
        return {
            "period_days": days,
            "total_requests": len(recent_records),
            "total_cost_usd": total_cost,
            "total_tokens": total_tokens,
            "avg_cost_per_request": total_cost / len(recent_records),
            "success_rate": sum(1 for r in recent_records if r.success) / len(recent_records),
            "model_breakdown": {
                model: {
                    "cost_usd": model_costs[model],
                    "tokens": model_tokens[model],
                    "requests": sum(1 for r in recent_records if r.model_name == model)
                }
                for model in model_costs.keys()
            },
            "current_month_spend": self.get_current_month_spend(),
            "remaining_budget": self.get_remaining_budget(),
            "budget_utilization_pct": self.get_budget_utilization()
        }
    
    def _save_usage_data(self):
        """Persist usage data to storage."""
        if not self.storage_path:
            return
        
        data = {
            "records": [r.to_dict() for r in self.usage_records[-1000:]],  # Keep last 1000
            "monthly_spend": self.monthly_spend,
            "model_usage_count": self.model_usage_count
        }
        
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.storage_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
    
    def _load_usage_data(self):
        """Load usage data from storage."""
        if not self.storage_path or not self.storage_path.exists():
            return
        
        try:
            with open(self.storage_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.monthly_spend = data.get("monthly_spend", {})
            self.model_usage_count = data.get("model_usage_count", {})
            logger.info(f"[OK] Loaded usage data from {self.storage_path}")
        except Exception as e:
            logger.warning(f"[WARN] Failed to load usage data: {e}")


class ModelCostGovernor:
    """
    Intelligent model selection and cost governance system.
    
    Automatically selects the most cost-effective model for each task
    while respecting quality requirements and budget constraints.
    
    Example:
        governor = ModelCostGovernor(
            monthly_budget_usd=500.0,
            default_tier=ModelTier.STANDARD
        )
        
        # Register available models
        governor.register_model(ModelConfig(
            name="gpt-3.5-turbo",
            tier=ModelTier.STANDARD,
            cost_per_1k_tokens=0.0015,
            cost_per_1k_output_tokens=0.002
        ))
        
        # Get model for task
        decision = governor.select_model(
            task_type="summarization",
            complexity=ComplexityLevel.SIMPLE,
            estimated_input_tokens=500
        )
    """
    
    def __init__(
        self,
        monthly_budget_usd: float,
        default_tier: ModelTier = ModelTier.STANDARD,
        cost_tracker: Optional[CostTracker] = None,
        auto_escalate: bool = True,
        storage_path: Optional[str] = None
    ):
        """
        Initialize model cost governor.
        
        Args:
            monthly_budget_usd: Monthly budget limit
            default_tier: Default model tier to use
            cost_tracker: Optional existing cost tracker
            auto_escalate: Whether to auto-escalate to better models on failure
            storage_path: Path to persist usage data
        """
        # Validate monthly_budget_usd
        if not isinstance(monthly_budget_usd, (int, float)):
            raise TypeError(f"monthly_budget_usd must be numeric, got {type(monthly_budget_usd)}")
        if monthly_budget_usd <= 0:
            raise ValueError(f"monthly_budget_usd must be positive, got {monthly_budget_usd}")
        if monthly_budget_usd > 1_000_000:
            raise ValueError(f"monthly_budget_usd exceeds maximum ($1M): ${monthly_budget_usd}")
        
        # Validate default_tier
        if not isinstance(default_tier, ModelTier):
            raise TypeError(f"default_tier must be ModelTier, got {type(default_tier)}")
        
        # Validate cost_tracker
        if cost_tracker is not None and not isinstance(cost_tracker, CostTracker):
            raise TypeError(f"cost_tracker must be CostTracker or None, got {type(cost_tracker)}")
        
        # Validate auto_escalate
        if not isinstance(auto_escalate, bool):
            raise TypeError(f"auto_escalate must be bool, got {type(auto_escalate)}")
        
        # Validate storage_path (if provided)
        if storage_path is not None:
            if not isinstance(storage_path, str):
                raise TypeError(f"storage_path must be str, got {type(storage_path)}")
            if len(storage_path) > 260:  # Windows max path
                raise ValueError(f"storage_path too long (max 260): {len(storage_path)}")
            if len(storage_path.strip()) == 0:
                raise ValueError("storage_path cannot be empty string")
        
        self.monthly_budget = float(monthly_budget_usd)
        self.default_tier = default_tier
        self.auto_escalate = auto_escalate
        
        # Initialize or use provided cost tracker
        self.cost_tracker = cost_tracker or CostTracker(
            monthly_budget_usd=monthly_budget_usd,
            storage_path=storage_path
        )
        
        # Model registry
        self.models: Dict[str, ModelConfig] = {}
        self.tier_to_models: Dict[ModelTier, List[str]] = {
            tier: [] for tier in ModelTier
        }
        
        # Decision tracking
        self.decision_history: List[ModelSwitchDecision] = []
        self.escalation_count: int = 0
        
        # Performance tracking
        self.model_success_rates: Dict[str, List[bool]] = {}
        self.model_avg_latency: Dict[str, List[float]] = {}
        
        # Complexity -> Tier mapping
        self.complexity_tier_map = {
            ComplexityLevel.TRIVIAL: ModelTier.NANO,
            ComplexityLevel.SIMPLE: ModelTier.MICRO,
            ComplexityLevel.MODERATE: ModelTier.STANDARD,
            ComplexityLevel.COMPLEX: ModelTier.PREMIUM,
            ComplexityLevel.EXPERT: ModelTier.ULTRA
        }
        
        logger.info(f"[OK] Model cost governor initialized (budget: ${self.monthly_budget:.2f}, tier: {default_tier.value})")
        logger.info(f"[INFO] Budget: ${monthly_budget_usd}/month")
        logger.info(f"[INFO] Default tier: {default_tier.value}")
    
    def register_model(self, model_config: ModelConfig):
        """
        Register a model in the governor.
        
        Args:
            model_config: ModelConfig instance
        """
        # Validate model_config
        if not isinstance(model_config, ModelConfig):
            raise TypeError(f"model_config must be ModelConfig, got {type(model_config)}")
        
        # Validate model name
        if not model_config.name or len(model_config.name) > 100:
            raise ValueError(f"Invalid model name: {model_config.name}")
        
        # Validate costs are reasonable
        if model_config.cost_per_1k_tokens < 0 or model_config.cost_per_1k_output_tokens < 0:
            raise ValueError("Model costs cannot be negative")
        
        # Warn if cost is unusually high
        if model_config.cost_per_1k_tokens > 100 or model_config.cost_per_1k_output_tokens > 100:
            logger.warning(f"[WARN] Model {model_config.name} has unusually high costs")
        
        # Check if model already registered
        if model_config.name in self.models:
            logger.warning(f"[WARN] Model {model_config.name} already registered, updating")
        
        self.models[model_config.name] = model_config
        if model_config.name not in self.tier_to_models[model_config.tier]:
            self.tier_to_models[model_config.tier].append(model_config.name)
        
        logger.info(
            f"[OK] Registered model: {model_config.name} "
            f"({model_config.tier.value}, ${model_config.cost_per_1k_tokens:.6f}/1k)"
        )
    
    def select_model(
        self,
        task_type: str = "general",
        complexity: ComplexityLevel = ComplexityLevel.MODERATE,
        estimated_input_tokens: int = 1000,
        estimated_output_tokens: int = 500,
        required_capabilities: Optional[List[str]] = None,
        max_cost_usd: Optional[float] = None
    ) -> ModelSwitchDecision:
        """
        Select the best model for a given task.
        
        Args:
            task_type: Type of task to perform
            complexity: Task complexity level
            estimated_input_tokens: Estimated input size
            estimated_output_tokens: Estimated output size
            required_capabilities: Required model capabilities
            max_cost_usd: Maximum acceptable cost for this task
        
        Returns:
            ModelSwitchDecision with selected model and reasoning
        """
        # Determine target tier based on complexity
        target_tier = self.complexity_tier_map.get(complexity, self.default_tier)
        
        # Check budget constraints
        remaining_budget = self.cost_tracker.get_remaining_budget()
        budget_utilization = self.cost_tracker.get_budget_utilization()
        
        # If budget is tight, prefer cheaper models
        if budget_utilization > 80:
            logger.warning(
                f"[WARN] Budget utilization high ({budget_utilization:.1f}%), "
                f"preferring cheaper models"
            )
            # Downgrade tier
            tier_values = list(ModelTier)
            current_idx = tier_values.index(target_tier)
            if current_idx > 0:
                target_tier = tier_values[current_idx - 1]
        
        # Find suitable models
        candidates = []
        for model_name in self.tier_to_models.get(target_tier, []):
            model = self.models[model_name]
            
            # Check capabilities
            if required_capabilities:
                if not all(cap in model.capabilities for cap in required_capabilities):
                    continue
            
            # Estimate cost
            estimated_cost = model.calculate_cost(
                estimated_input_tokens,
                estimated_output_tokens
            )
            
            # Check max cost constraint
            if max_cost_usd and estimated_cost > max_cost_usd:
                continue
            
            # Check remaining budget
            if estimated_cost > remaining_budget:
                continue
            
            candidates.append((model_name, model, estimated_cost))
        
        # If no candidates, try adjacent tiers
        if not candidates:
            tier_values = list(ModelTier)
            current_idx = tier_values.index(target_tier)
            
            # Try cheaper tier first
            for offset in [-1, 1]:
                adjacent_idx = current_idx + offset
                if 0 <= adjacent_idx < len(tier_values):
                    adjacent_tier = tier_values[adjacent_idx]
                    for model_name in self.tier_to_models.get(adjacent_tier, []):
                        model = self.models[model_name]
                        estimated_cost = model.calculate_cost(
                            estimated_input_tokens,
                            estimated_output_tokens
                        )
                        if estimated_cost <= remaining_budget:
                            candidates.append((model_name, model, estimated_cost))
                            break
                if candidates:
                    break
        
        if not candidates:
            raise BudgetExceededError(
                "No suitable model within budget constraints",
                current_spend=self.cost_tracker.get_current_month_spend(),
                budget_limit=self.monthly_budget
            )
        
        # Select best candidate (cheapest with good success rate)
        candidates.sort(key=lambda x: (
            x[2],  # Cost
            -self._get_model_score(x[0])  # Success rate (higher is better)
        ))
        
        selected_name, selected_model, estimated_cost = candidates[0]
        
        decision = ModelSwitchDecision(
            selected_model=selected_name,
            selected_tier=selected_model.tier,
            reason=f"Optimal for {complexity.value} task, estimated cost: ${estimated_cost:.4f}",
            estimated_cost=estimated_cost,
            alternative_models=[c[0] for c in candidates[1:3]],
            confidence=self._get_model_score(selected_name)
        )
        
        self.decision_history.append(decision)
        
        logger.info(
            f"[OK] Selected model: {selected_name} "
            f"(${estimated_cost:.4f} estimated)"
        )
        
        return decision
    
    def record_usage(
        self,
        model_name: str,
        input_tokens: int,
        output_tokens: int,
        task_type: str = "general",
        complexity: ComplexityLevel = ComplexityLevel.MODERATE,
        success: bool = True,
        latency_ms: Optional[float] = None
    ):
        """
        Record actual model usage.
        
        Args:
            model_name: Name of model used
            input_tokens: Actual input tokens
            output_tokens: Actual output tokens
            task_type: Type of task performed
            complexity: Task complexity
            success: Whether task succeeded
            latency_ms: Response latency
        """
        if model_name not in self.models:
            logger.warning(f"[WARN] Unknown model: {model_name}")
            return
        
        model = self.models[model_name]
        cost = model.calculate_cost(input_tokens, output_tokens)
        
        record = UsageRecord(
            timestamp=datetime.utcnow(),
            model_name=model_name,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost_usd=cost,
            task_type=task_type,
            complexity=complexity,
            latency_ms=latency_ms,
            success=success
        )
        
        self.cost_tracker.record_usage(record)
        
        # Track performance
        if model_name not in self.model_success_rates:
            self.model_success_rates[model_name] = []
        self.model_success_rates[model_name].append(success)
        
        if latency_ms and model_name not in self.model_avg_latency:
            self.model_avg_latency[model_name] = []
        if latency_ms:
            self.model_avg_latency[model_name].append(latency_ms)
        
        logger.info(
            f"[OK] Recorded usage: {model_name} - "
            f"{input_tokens + output_tokens} tokens - ${cost:.4f}"
        )
    
    def _get_model_score(self, model_name: str) -> float:
        """Calculate model performance score (0-1)."""
        if model_name not in self.model_success_rates:
            return 0.5  # Neutral score for unknown models
        
        success_history = self.model_success_rates[model_name]
        if not success_history:
            return 0.5
        
        # Recent success rate (last 20 uses)
        recent = success_history[-20:]
        return sum(recent) / len(recent)
    
    def get_cost_summary(self, days: int = 30) -> Dict[str, Any]:
        """
        Get comprehensive cost summary.
        
        Args:
            days: Number of days to analyze
        
        Returns:
            Dict with cost summary and recommendations
        """
        stats = self.cost_tracker.get_usage_stats(days)
        
        # Add recommendations
        recommendations = []
        
        budget_util = self.cost_tracker.get_budget_utilization()
        if budget_util > 90:
            recommendations.append("CRITICAL: Budget nearly exhausted - consider increasing limit")
        elif budget_util > 75:
            recommendations.append("Consider using cheaper models for simple tasks")
        
        # Model efficiency analysis
        if "model_breakdown" in stats:
            for model, data in stats["model_breakdown"].items():
                avg_cost = data["cost_usd"] / data["requests"]
                if avg_cost > 0.05:
                    recommendations.append(
                        f"Model '{model}' has high average cost (${avg_cost:.4f}/request)"
                    )
        
        return {
            **stats,
            "recommendations": recommendations,
            "decision_count": len(self.decision_history),
            "escalation_count": self.escalation_count
        }
    
    def get_model_performance_report(self) -> Dict[str, Any]:
        """Get performance report for all models."""
        report = {}
        
        for model_name, model in self.models.items():
            success_rate = self._get_model_score(model_name)
            
            avg_latency = None
            if model_name in self.model_avg_latency:
                latencies = self.model_avg_latency[model_name]
                if latencies:
                    avg_latency = sum(latencies) / len(latencies)
            
            usage_count = self.cost_tracker.model_usage_count.get(model_name, 0)
            
            report[model_name] = {
                "tier": model.tier.value,
                "cost_per_1k_tokens": model.cost_per_1k_tokens,
                "usage_count": usage_count,
                "success_rate": success_rate,
                "avg_latency_ms": avg_latency,
                "recommended_for": model.recommended_for
            }
        
        return report


# Pre-configured model templates
def get_openai_models() -> List[ModelConfig]:
    """Get pre-configured OpenAI models."""
    return [
        ModelConfig(
            name="gpt-3.5-turbo",
            tier=ModelTier.STANDARD,
            cost_per_1k_tokens=0.0015,
            cost_per_1k_output_tokens=0.002,
            max_tokens=4096,
            capabilities=["chat", "completion", "function_calling"],
            recommended_for=["general", "chat", "simple_coding"]
        ),
        ModelConfig(
            name="gpt-4",
            tier=ModelTier.PREMIUM,
            cost_per_1k_tokens=0.03,
            cost_per_1k_output_tokens=0.06,
            max_tokens=8192,
            capabilities=["chat", "completion", "function_calling", "reasoning"],
            recommended_for=["complex_reasoning", "coding", "analysis"]
        ),
        ModelConfig(
            name="gpt-4-turbo",
            tier=ModelTier.PREMIUM,
            cost_per_1k_tokens=0.01,
            cost_per_1k_output_tokens=0.03,
            max_tokens=128000,
            capabilities=["chat", "completion", "function_calling", "vision"],
            recommended_for=["long_context", "complex_reasoning", "vision"]
        ),
    ]


def get_anthropic_models() -> List[ModelConfig]:
    """Get pre-configured Anthropic models."""
    return [
        ModelConfig(
            name="claude-instant-1.2",
            tier=ModelTier.STANDARD,
            cost_per_1k_tokens=0.0008,
            cost_per_1k_output_tokens=0.0024,
            max_tokens=100000,
            capabilities=["chat", "completion", "long_context"],
            recommended_for=["general", "summarization", "long_documents"]
        ),
        ModelConfig(
            name="claude-3-sonnet",
            tier=ModelTier.PREMIUM,
            cost_per_1k_tokens=0.003,
            cost_per_1k_output_tokens=0.015,
            max_tokens=200000,
            capabilities=["chat", "completion", "reasoning", "vision"],
            recommended_for=["complex_reasoning", "coding", "analysis", "vision"]
        ),
    ]
