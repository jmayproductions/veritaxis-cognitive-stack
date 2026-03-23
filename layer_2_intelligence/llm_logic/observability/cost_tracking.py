"""
Cost Tracking & Budget Management

Provides comprehensive cost tracking for LLM operations including:
- Token-level cost calculation
- Model pricing management
- Budget enforcement and alerts
- Cost attribution by user/project/operation
- Cost optimization recommendations
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import json
import logging


class ModelProvider(Enum):
    """LLM model providers"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    COHERE = "cohere"
    HUGGINGFACE = "huggingface"
    OLLAMA = "ollama"  # Local/free
    CUSTOM = "custom"


@dataclass
class ModelPricing:
    """Pricing information for a model"""
    model_name: str
    provider: ModelProvider
    cost_per_input_token: float  # USD per token
    cost_per_output_token: float  # USD per token
    cost_per_request: float = 0.0  # Base cost per request
    cost_per_image: float = 0.0  # For multimodal
    
    # Context window
    max_input_tokens: int = 8192
    max_output_tokens: int = 4096
    
    # Updated
    last_updated: datetime = field(default_factory=datetime.now)
    
    def calculate_cost(self, input_tokens: int, output_tokens: int, num_images: int = 0) -> float:
        """Calculate total cost"""
        cost = (
            self.cost_per_request +
            (input_tokens * self.cost_per_input_token) +
            (output_tokens * self.cost_per_output_token) +
            (num_images * self.cost_per_image)
        )
        return round(cost, 6)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'model_name': self.model_name,
            'provider': self.provider.value,
            'cost_per_input_token': self.cost_per_input_token,
            'cost_per_output_token': self.cost_per_output_token,
            'cost_per_request': self.cost_per_request,
            'cost_per_image': self.cost_per_image,
            'max_input_tokens': self.max_input_tokens,
            'max_output_tokens': self.max_output_tokens,
            'last_updated': self.last_updated.isoformat(),
        }


@dataclass
class TokenUsage:
    """Token usage for a single operation"""
    operation_id: str
    timestamp: datetime
    model_name: str
    provider: ModelProvider
    
    # Tokens
    input_tokens: int
    output_tokens: int
    total_tokens: int
    
    # Images (for multimodal)
    num_images: int = 0
    
    # Cost
    cost_usd: float = 0.0
    
    # Attribution
    user_id: Optional[str] = None
    project_id: Optional[str] = None
    operation_type: Optional[str] = None
    
    # Metadata
    metadata: Dict = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'operation_id': self.operation_id,
            'timestamp': self.timestamp.isoformat(),
            'model_name': self.model_name,
            'provider': self.provider.value,
            'input_tokens': self.input_tokens,
            'output_tokens': self.output_tokens,
            'total_tokens': self.total_tokens,
            'num_images': self.num_images,
            'cost_usd': self.cost_usd,
            'user_id': self.user_id,
            'project_id': self.project_id,
            'operation_type': self.operation_type,
            'metadata': self.metadata,
        }


@dataclass
class CostEstimate:
    """Cost estimate for a planned operation"""
    model_name: str
    estimated_input_tokens: int
    estimated_output_tokens: int
    estimated_cost_usd: float
    estimated_duration_ms: float = 0.0
    cost_breakdown: Dict[str, float] = field(default_factory=dict)


@dataclass
class BudgetAlert:
    """Budget alert when thresholds are exceeded"""
    alert_id: str
    timestamp: datetime
    alert_type: str  # "threshold", "limit", "anomaly"
    severity: str  # "info", "warning", "critical"
    message: str
    current_spend: float
    budget_limit: float
    percentage_used: float
    metadata: Dict = field(default_factory=dict)


class CostTracker:
    """
    Tracks and manages costs for LLM operations.
    
    Features:
    - Real-time cost calculation based on token usage
    - Budget enforcement with alerts
    - Cost attribution (user, project, operation type)
    - Historical cost analysis
    - Cost optimization recommendations
    """
    
    # Default pricing (as of 2025-11-01)
    DEFAULT_PRICING = {
        # OpenAI
        'gpt-4': ModelPricing('gpt-4', ModelProvider.OPENAI, 0.00003, 0.00006),
        'gpt-4-turbo': ModelPricing('gpt-4-turbo', ModelProvider.OPENAI, 0.00001, 0.00003),
        'gpt-3.5-turbo': ModelPricing('gpt-3.5-turbo', ModelProvider.OPENAI, 0.0000005, 0.0000015),
        
        # Anthropic
        'claude-3-opus': ModelPricing('claude-3-opus', ModelProvider.ANTHROPIC, 0.000015, 0.000075),
        'claude-3-sonnet': ModelPricing('claude-3-sonnet', ModelProvider.ANTHROPIC, 0.000003, 0.000015),
        'claude-3-haiku': ModelPricing('claude-3-haiku', ModelProvider.ANTHROPIC, 0.00000025, 0.00000125),
        
        # Google
        'gemini-pro': ModelPricing('gemini-pro', ModelProvider.GOOGLE, 0.00000025, 0.00000075),
        'gemini-ultra': ModelPricing('gemini-ultra', ModelProvider.GOOGLE, 0.00001, 0.00003),
        
        # Ollama (local, free)
        'ollama': ModelPricing('ollama', ModelProvider.OLLAMA, 0.0, 0.0),
    }
    
    def __init__(
        self,
        storage_path: str = "./cost_tracking",
        budget_limit_usd: Optional[float] = None,
        budget_period_days: int = 30,
        alert_thresholds: Optional[List[float]] = None,  # e.g., [0.5, 0.8, 0.95]
        enable_cost_optimization: bool = True,
    ):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        # Budget configuration
        self.budget_limit_usd = budget_limit_usd
        self.budget_period_days = budget_period_days
        self.alert_thresholds = alert_thresholds or [0.5, 0.8, 0.95]
        self.enable_cost_optimization = enable_cost_optimization
        
        # Model pricing
        self._pricing: Dict[str, ModelPricing] = self.DEFAULT_PRICING.copy()
        
        # Usage tracking
        self._usage_log: List[TokenUsage] = []
        self._current_period_start = datetime.now()
        
        # Budget alerts
        self._alerts: List[BudgetAlert] = []
        self._triggered_thresholds: set = set()
        
        # Statistics
        self.total_operations = 0
        self.total_tokens = 0
        self.total_cost = 0.0
        
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"Cost tracker initialized: budget=${budget_limit_usd or 'unlimited'}")
    
    def register_pricing(self, pricing: ModelPricing):
        """
        Register custom pricing for a model.
        
        Args:
            pricing: ModelPricing configuration
        """
        self._pricing[pricing.model_name] = pricing
        self.logger.info(f"Registered pricing for {pricing.model_name}")
    
    def get_pricing(self, model_name: str) -> Optional[ModelPricing]:
        """
        Get pricing for a model.
        
        Args:
            model_name: Model identifier
            
        Returns:
            pricing: ModelPricing or None if not found
        """
        # Try exact match
        if model_name in self._pricing:
            return self._pricing[model_name]
        
        # Try prefix match (e.g., "gpt-4-0125-preview" -> "gpt-4")
        for key, pricing in self._pricing.items():
            if model_name.startswith(key):
                return pricing
        
        self.logger.warning(f"No pricing found for model: {model_name}")
        return None
    
    def record_usage(
        self,
        operation_id: str,
        model_name: str,
        input_tokens: int,
        output_tokens: int,
        num_images: int = 0,
        user_id: Optional[str] = None,
        project_id: Optional[str] = None,
        operation_type: Optional[str] = None,
        metadata: Optional[Dict] = None,
    ) -> TokenUsage:
        """
        Record token usage and calculate cost.
        
        Args:
            operation_id: Unique operation identifier
            model_name: Model used
            input_tokens: Input tokens consumed
            output_tokens: Output tokens generated
            num_images: Number of images (for multimodal)
            user_id: User attribution
            project_id: Project attribution
            operation_type: Operation type (e.g., "chat", "embedding", "summarization")
            metadata: Additional metadata
            
        Returns:
            usage: TokenUsage record with calculated cost
        """
        # Get pricing
        pricing = self.get_pricing(model_name)
        if not pricing:
            # Use default pricing if not found
            pricing = ModelPricing(
                model_name=model_name,
                provider=ModelProvider.CUSTOM,
                cost_per_input_token=0.00001,  # Default fallback
                cost_per_output_token=0.00003,
            )
        
        # Calculate cost
        cost = pricing.calculate_cost(input_tokens, output_tokens, num_images)
        
        # Create usage record
        usage = TokenUsage(
            operation_id=operation_id,
            timestamp=datetime.now(),
            model_name=model_name,
            provider=pricing.provider,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=input_tokens + output_tokens,
            num_images=num_images,
            cost_usd=cost,
            user_id=user_id,
            project_id=project_id,
            operation_type=operation_type,
            metadata=metadata or {},
        )
        
        # Record usage
        self._usage_log.append(usage)
        
        # Update statistics
        self.total_operations += 1
        self.total_tokens += usage.total_tokens
        self.total_cost += cost
        
        # Check budget
        if self.budget_limit_usd:
            self._check_budget_alerts(cost)
        
        # Save to disk (append to daily log)
        self._save_usage(usage)
        
        self.logger.debug(
            f"Recorded usage: {operation_id} ({model_name}) - "
            f"tokens={usage.total_tokens}, cost=${cost:.6f}"
        )
        
        return usage
    
    def estimate_cost(
        self,
        model_name: str,
        estimated_input_tokens: int,
        estimated_output_tokens: int,
        num_images: int = 0,
    ) -> CostEstimate:
        """
        Estimate cost for a planned operation.
        
        Args:
            model_name: Model to use
            estimated_input_tokens: Estimated input tokens
            estimated_output_tokens: Estimated output tokens
            num_images: Number of images
            
        Returns:
            estimate: Cost estimate
        """
        pricing = self.get_pricing(model_name)
        if not pricing:
            pricing = ModelPricing(
                model_name=model_name,
                provider=ModelProvider.CUSTOM,
                cost_per_input_token=0.00001,
                cost_per_output_token=0.00003,
            )
        
        cost = pricing.calculate_cost(estimated_input_tokens, estimated_output_tokens, num_images)
        
        # Cost breakdown
        breakdown = {
            'input_tokens_cost': estimated_input_tokens * pricing.cost_per_input_token,
            'output_tokens_cost': estimated_output_tokens * pricing.cost_per_output_token,
            'base_cost': pricing.cost_per_request,
        }
        if num_images > 0:
            breakdown['images_cost'] = num_images * pricing.cost_per_image
        
        # Estimate duration (rough approximation: ~50 tokens/second)
        tokens_per_second = 50
        estimated_duration_ms = (
            (estimated_input_tokens + estimated_output_tokens) / tokens_per_second * 1000
        )
        
        return CostEstimate(
            model_name=model_name,
            estimated_input_tokens=estimated_input_tokens,
            estimated_output_tokens=estimated_output_tokens,
            estimated_cost_usd=cost,
            estimated_duration_ms=estimated_duration_ms,
            cost_breakdown=breakdown,
        )
    
    def get_current_period_cost(self) -> float:
        """Get total cost for current budget period"""
        cutoff = datetime.now() - timedelta(days=self.budget_period_days)
        period_cost = sum(
            u.cost_usd
            for u in self._usage_log
            if u.timestamp >= cutoff
        )
        return round(period_cost, 2)
    
    def get_budget_status(self) -> Dict:
        """
        Get current budget status.
        
        Returns:
            status: Budget status with alerts
        """
        if not self.budget_limit_usd:
            return {
                'budget_enabled': False,
                'current_spend': self.get_current_period_cost(),
            }
        
        current_spend = self.get_current_period_cost()
        percentage_used = (current_spend / self.budget_limit_usd) * 100
        remaining = self.budget_limit_usd - current_spend
        
        return {
            'budget_enabled': True,
            'budget_limit': self.budget_limit_usd,
            'current_spend': current_spend,
            'remaining': remaining,
            'percentage_used': round(percentage_used, 2),
            'period_days': self.budget_period_days,
            'period_start': self._current_period_start.isoformat(),
            'alerts': len(self._alerts),
            'status': 'ok' if remaining > 0 else 'exceeded',
        }
    
    def _check_budget_alerts(self, new_cost: float):
        """Check if budget thresholds are exceeded"""
        if not self.budget_limit_usd:
            return
        
        current_spend = self.get_current_period_cost()
        percentage_used = (current_spend / self.budget_limit_usd)
        
        # Check thresholds
        for threshold in self.alert_thresholds:
            if percentage_used >= threshold and threshold not in self._triggered_thresholds:
                # Trigger alert
                severity = "critical" if threshold >= 0.95 else "warning" if threshold >= 0.8 else "info"
                
                alert = BudgetAlert(
                    alert_id=f"budget_{int(threshold*100)}_{datetime.now().timestamp()}",
                    timestamp=datetime.now(),
                    alert_type="threshold",
                    severity=severity,
                    message=f"Budget threshold {int(threshold*100)}% exceeded",
                    current_spend=current_spend,
                    budget_limit=self.budget_limit_usd,
                    percentage_used=round(percentage_used * 100, 2),
                    metadata={'threshold': threshold},
                )
                
                self._alerts.append(alert)
                self._triggered_thresholds.add(threshold)
                
                self.logger.warning(
                    f"Budget alert: {alert.message} "
                    f"(${current_spend:.2f} / ${self.budget_limit_usd:.2f})"
                )
    
    def get_cost_by_user(self, time_range_days: int = 30) -> Dict[str, float]:
        """Get cost breakdown by user"""
        cutoff = datetime.now() - timedelta(days=time_range_days)
        user_costs = {}
        
        for usage in self._usage_log:
            if usage.timestamp >= cutoff and usage.user_id:
                user_costs[usage.user_id] = user_costs.get(usage.user_id, 0) + usage.cost_usd
        
        return {k: round(v, 2) for k, v in sorted(user_costs.items(), key=lambda x: x[1], reverse=True)}
    
    def get_cost_by_project(self, time_range_days: int = 30) -> Dict[str, float]:
        """Get cost breakdown by project"""
        cutoff = datetime.now() - timedelta(days=time_range_days)
        project_costs = {}
        
        for usage in self._usage_log:
            if usage.timestamp >= cutoff and usage.project_id:
                project_costs[usage.project_id] = project_costs.get(usage.project_id, 0) + usage.cost_usd
        
        return {k: round(v, 2) for k, v in sorted(project_costs.items(), key=lambda x: x[1], reverse=True)}
    
    def get_cost_by_model(self, time_range_days: int = 30) -> Dict[str, float]:
        """Get cost breakdown by model"""
        cutoff = datetime.now() - timedelta(days=time_range_days)
        model_costs = {}
        
        for usage in self._usage_log:
            if usage.timestamp >= cutoff:
                model_costs[usage.model_name] = model_costs.get(usage.model_name, 0) + usage.cost_usd
        
        return {k: round(v, 2) for k, v in sorted(model_costs.items(), key=lambda x: x[1], reverse=True)}
    
    def get_optimization_recommendations(self) -> List[Dict]:
        """
        Generate cost optimization recommendations.
        
        Returns:
            recommendations: List of optimization suggestions
        """
        if not self.enable_cost_optimization:
            return []
        
        recommendations = []
        
        # Analyze model usage
        model_costs = self.get_cost_by_model(time_range_days=7)
        
        # Check for expensive model usage
        for model, cost in model_costs.items():
            pricing = self.get_pricing(model)
            if not pricing:
                continue
            
            # Recommend cheaper alternatives
            if pricing.provider == ModelProvider.OPENAI and model.startswith('gpt-4'):
                cheaper_alternative = 'gpt-3.5-turbo'
                alt_pricing = self.get_pricing(cheaper_alternative)
                if alt_pricing:
                    potential_savings = cost * 0.7  # Estimate 70% savings
                    recommendations.append({
                        'type': 'model_alternative',
                        'severity': 'medium',
                        'current_model': model,
                        'recommended_model': cheaper_alternative,
                        'current_cost': round(cost, 2),
                        'potential_savings': round(potential_savings, 2),
                        'message': f"Consider using {cheaper_alternative} for simpler tasks (potential 70% savings)",
                    })
        
        # Check for high-cost operations
        operation_costs = {}
        for usage in self._usage_log[-1000:]:  # Last 1000 operations
            if usage.operation_type:
                operation_costs[usage.operation_type] = operation_costs.get(usage.operation_type, 0) + usage.cost_usd
        
        for op_type, cost in sorted(operation_costs.items(), key=lambda x: x[1], reverse=True)[:3]:
            if cost > 1.0:  # High-cost operation
                recommendations.append({
                    'type': 'operation_optimization',
                    'severity': 'low',
                    'operation_type': op_type,
                    'cost': round(cost, 2),
                    'message': f"High cost for '{op_type}' operations - consider caching or batching",
                })
        
        return recommendations
    
    def _save_usage(self, usage: TokenUsage):
        """Save usage record to disk"""
        # Daily log file
        date_str = usage.timestamp.strftime("%Y-%m-%d")
        log_file = self.storage_path / f"usage_{date_str}.jsonl"
        
        with open(log_file, 'a') as f:
            f.write(json.dumps(usage.to_dict()) + '\n')
    
    def get_statistics(self) -> Dict:
        """Get cost tracking statistics"""
        return {
            'total_operations': self.total_operations,
            'total_tokens': self.total_tokens,
            'total_cost': round(self.total_cost, 2),
            'budget_status': self.get_budget_status(),
            'alerts': len(self._alerts),
        }
