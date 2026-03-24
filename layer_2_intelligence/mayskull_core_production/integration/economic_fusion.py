"""
MaySkull Economic Fusion v1.0.0

Single economic model with unified cost tracking,
shared ROI modeling, and economic incentive alignment.
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from uuid import UUID, uuid4
from dataclasses import dataclass, field
import threading
from collections import defaultdict
import math

from .schemas import (
    EconomicModel, FusionState, FusionResult
)


@dataclass
class CostRecord:
    """Record of a cost incurred"""
    record_id: UUID
    timestamp: datetime
    category: str
    subcategory: str
    amount: float
    currency: str = "USD"
    actor_id: Optional[UUID] = None
    resource_id: Optional[UUID] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ValueRecord:
    """Record of value generated"""
    record_id: UUID
    timestamp: datetime
    category: str
    amount: float
    currency: str = "USD"
    attribution: Dict[UUID, float] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Budget:
    """Budget allocation"""
    budget_id: UUID
    name: str
    owner: UUID
    allocated: float
    spent: float = 0.0
    reserved: float = 0.0
    period_start: datetime = field(default_factory=datetime.utcnow)
    period_end: Optional[datetime] = None
    categories: Dict[str, float] = field(default_factory=dict)
    alerts: Dict[str, float] = field(default_factory=dict)  # threshold -> triggered
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def available(self) -> float:
        return self.allocated - self.spent - self.reserved
    
    @property
    def utilization(self) -> float:
        if self.allocated == 0:
            return 0.0
        return self.spent / self.allocated


@dataclass
class Incentive:
    """Economic incentive structure"""
    incentive_id: UUID
    name: str
    target_metric: str
    reward_function: str  # linear, exponential, threshold
    base_reward: float
    multiplier: float = 1.0
    cap: Optional[float] = None
    conditions: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


class EconomicFusionEngine:
    """
    MaySkull Economic Fusion Engine
    
    Provides:
    - Single economic model
    - Shared cost tracking
    - Shared ROI modeling
    - Economic incentive alignment
    - Budget management
    """
    
    def __init__(self, base_currency: str = "USD"):
        self._models: Dict[UUID, EconomicModel] = {}
        self._costs: List[CostRecord] = []
        self._values: List[ValueRecord] = []
        self._budgets: Dict[UUID, Budget] = {}
        self._incentives: Dict[UUID, Incentive] = {}
        
        self._base_currency = base_currency
        self._exchange_rates: Dict[str, float] = {"USD": 1.0}
        self._cost_index: Dict[str, List[CostRecord]] = defaultdict(list)
        self._lock = threading.RLock()
    
    # =========================================================================
    # ECONOMIC MODELS
    # =========================================================================
    
    def create_model(
        self,
        name: str,
        model_type: str,
        cost_drivers: List[Dict[str, Any]],
        value_drivers: List[Dict[str, Any]],
        constraints: Optional[Dict[str, float]] = None,
        optimization_target: str = "roi",
        metadata: Optional[Dict[str, Any]] = None
    ) -> EconomicModel:
        """Create an economic model"""
        with self._lock:
            model = EconomicModel(
                model_id=uuid4(),
                name=name,
                model_type=model_type,
                cost_drivers=cost_drivers,
                value_drivers=value_drivers,
                constraints=constraints or {},
                optimization_target=optimization_target,
                metadata=metadata or {}
            )
            
            self._models[model.model_id] = model
            return model
    
    def get_model(self, model_id: UUID) -> Optional[EconomicModel]:
        """Get model by ID"""
        return self._models.get(model_id)
    
    def list_models(self) -> List[EconomicModel]:
        """List all models"""
        return list(self._models.values())
    
    def update_model_parameters(
        self,
        model_id: UUID,
        parameters: Dict[str, Any]
    ) -> Optional[EconomicModel]:
        """Update model parameters"""
        with self._lock:
            model = self._models.get(model_id)
            if not model:
                return None
            
            model.parameters.update(parameters)
            return model
    
    # =========================================================================
    # COST TRACKING
    # =========================================================================
    
    def record_cost(
        self,
        category: str,
        subcategory: str,
        amount: float,
        currency: str = "USD",
        actor_id: Optional[UUID] = None,
        resource_id: Optional[UUID] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> CostRecord:
        """Record a cost"""
        with self._lock:
            # Convert to base currency if needed
            base_amount = self._convert_currency(amount, currency, self._base_currency)
            
            record = CostRecord(
                record_id=uuid4(),
                timestamp=datetime.utcnow(),
                category=category,
                subcategory=subcategory,
                amount=base_amount,
                currency=self._base_currency,
                actor_id=actor_id,
                resource_id=resource_id,
                metadata=metadata or {}
            )
            
            self._costs.append(record)
            self._cost_index[category].append(record)
            
            # Update budgets
            self._apply_cost_to_budgets(record)
            
            return record
    
    def get_costs(
        self,
        category: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        actor_id: Optional[UUID] = None
    ) -> List[CostRecord]:
        """Query costs"""
        if category:
            records = self._cost_index.get(category, [])
        else:
            records = self._costs
        
        if start_time:
            records = [r for r in records if r.timestamp >= start_time]
        if end_time:
            records = [r for r in records if r.timestamp <= end_time]
        if actor_id:
            records = [r for r in records if r.actor_id == actor_id]
        
        return records
    
    def get_cost_summary(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        group_by: str = "category"
    ) -> Dict[str, float]:
        """Get cost summary grouped by category or subcategory"""
        records = self.get_costs(start_time=start_time, end_time=end_time)
        
        summary = defaultdict(float)
        for record in records:
            key = record.category if group_by == "category" else record.subcategory
            summary[key] += record.amount
        
        return dict(summary)
    
    def _convert_currency(self, amount: float, from_currency: str, to_currency: str) -> float:
        """Convert between currencies"""
        if from_currency == to_currency:
            return amount
        
        from_rate = self._exchange_rates.get(from_currency, 1.0)
        to_rate = self._exchange_rates.get(to_currency, 1.0)
        
        return amount * (to_rate / from_rate)
    
    def set_exchange_rate(self, currency: str, rate: float) -> None:
        """Set exchange rate relative to USD"""
        self._exchange_rates[currency] = rate
    
    # =========================================================================
    # VALUE TRACKING
    # =========================================================================
    
    def record_value(
        self,
        category: str,
        amount: float,
        currency: str = "USD",
        attribution: Optional[Dict[UUID, float]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> ValueRecord:
        """Record value generated"""
        with self._lock:
            base_amount = self._convert_currency(amount, currency, self._base_currency)
            
            record = ValueRecord(
                record_id=uuid4(),
                timestamp=datetime.utcnow(),
                category=category,
                amount=base_amount,
                currency=self._base_currency,
                attribution=attribution or {},
                metadata=metadata or {}
            )
            
            self._values.append(record)
            return record
    
    def get_values(
        self,
        category: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> List[ValueRecord]:
        """Query values"""
        records = self._values
        
        if category:
            records = [r for r in records if r.category == category]
        if start_time:
            records = [r for r in records if r.timestamp >= start_time]
        if end_time:
            records = [r for r in records if r.timestamp <= end_time]
        
        return records
    
    def get_value_summary(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> Dict[str, float]:
        """Get value summary by category"""
        records = self.get_values(start_time=start_time, end_time=end_time)
        
        summary = defaultdict(float)
        for record in records:
            summary[record.category] += record.amount
        
        return dict(summary)
    
    # =========================================================================
    # ROI MODELING
    # =========================================================================
    
    def calculate_roi(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        categories: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Calculate ROI"""
        costs = self.get_costs(start_time=start_time, end_time=end_time)
        values = self.get_values(start_time=start_time, end_time=end_time)
        
        if categories:
            costs = [c for c in costs if c.category in categories]
            values = [v for v in values if v.category in categories]
        
        total_cost = sum(c.amount for c in costs)
        total_value = sum(v.amount for v in values)
        
        roi = ((total_value - total_cost) / total_cost * 100) if total_cost > 0 else 0.0
        
        return {
            "total_cost": total_cost,
            "total_value": total_value,
            "net_value": total_value - total_cost,
            "roi_percent": roi,
            "cost_count": len(costs),
            "value_count": len(values)
        }
    
    def calculate_roi_by_category(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> Dict[str, Dict[str, Any]]:
        """Calculate ROI by category"""
        cost_summary = self.get_cost_summary(start_time=start_time, end_time=end_time)
        value_summary = self.get_value_summary(start_time=start_time, end_time=end_time)
        
        categories = set(cost_summary.keys()) | set(value_summary.keys())
        
        result = {}
        for category in categories:
            cost = cost_summary.get(category, 0.0)
            value = value_summary.get(category, 0.0)
            roi = ((value - cost) / cost * 100) if cost > 0 else 0.0
            
            result[category] = {
                "cost": cost,
                "value": value,
                "net_value": value - cost,
                "roi_percent": roi
            }
        
        return result
    
    def project_roi(
        self,
        model_id: UUID,
        projection_days: int = 90,
        growth_rate: float = 0.0
    ) -> Dict[str, Any]:
        """Project future ROI based on model"""
        model = self._models.get(model_id)
        if not model:
            return {"error": "Model not found"}
        
        # Get historical data
        lookback = datetime.utcnow() - timedelta(days=30)
        roi_data = self.calculate_roi(start_time=lookback)
        
        daily_cost = roi_data["total_cost"] / 30
        daily_value = roi_data["total_value"] / 30
        
        projected_cost = daily_cost * projection_days
        projected_value = daily_value * projection_days * (1 + growth_rate)
        
        return {
            "projection_days": projection_days,
            "projected_cost": projected_cost,
            "projected_value": projected_value,
            "projected_roi_percent": ((projected_value - projected_cost) / projected_cost * 100) if projected_cost > 0 else 0.0,
            "growth_rate": growth_rate,
            "model_id": str(model_id)
        }
    
    # =========================================================================
    # BUDGETS
    # =========================================================================
    
    def create_budget(
        self,
        name: str,
        owner: UUID,
        allocated: float,
        period_days: Optional[int] = None,
        categories: Optional[Dict[str, float]] = None,
        alerts: Optional[Dict[str, float]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Budget:
        """Create a budget"""
        with self._lock:
            period_end = None
            if period_days:
                period_end = datetime.utcnow() + timedelta(days=period_days)
            
            budget = Budget(
                budget_id=uuid4(),
                name=name,
                owner=owner,
                allocated=allocated,
                period_end=period_end,
                categories=categories or {},
                alerts=alerts or {},
                metadata=metadata or {}
            )
            
            self._budgets[budget.budget_id] = budget
            return budget
    
    def get_budget(self, budget_id: UUID) -> Optional[Budget]:
        """Get budget by ID"""
        return self._budgets.get(budget_id)
    
    def list_budgets(self, owner: Optional[UUID] = None) -> List[Budget]:
        """List budgets"""
        budgets = list(self._budgets.values())
        if owner:
            budgets = [b for b in budgets if b.owner == owner]
        return budgets
    
    def reserve_budget(
        self,
        budget_id: UUID,
        amount: float,
        category: Optional[str] = None
    ) -> Tuple[bool, str]:
        """Reserve budget amount"""
        with self._lock:
            budget = self._budgets.get(budget_id)
            if not budget:
                return False, "Budget not found"
            
            if amount > budget.available:
                return False, f"Insufficient funds: available={budget.available}, requested={amount}"
            
            if category and category in budget.categories:
                category_limit = budget.categories[category]
                category_spent = sum(
                    c.amount for c in self._cost_index.get(category, [])
                    if c.timestamp >= budget.period_start
                )
                if category_spent + amount > category_limit:
                    return False, f"Category limit exceeded for {category}"
            
            budget.reserved += amount
            return True, "Reserved"
    
    def commit_reservation(
        self,
        budget_id: UUID,
        amount: float
    ) -> bool:
        """Commit reserved amount to spent"""
        with self._lock:
            budget = self._budgets.get(budget_id)
            if not budget:
                return False
            
            if amount > budget.reserved:
                return False
            
            budget.reserved -= amount
            budget.spent += amount
            
            # Check alerts
            self._check_budget_alerts(budget)
            
            return True
    
    def release_reservation(
        self,
        budget_id: UUID,
        amount: float
    ) -> bool:
        """Release reserved amount"""
        with self._lock:
            budget = self._budgets.get(budget_id)
            if not budget:
                return False
            
            release_amount = min(amount, budget.reserved)
            budget.reserved -= release_amount
            return True
    
    def _apply_cost_to_budgets(self, cost: CostRecord) -> None:
        """Apply cost to relevant budgets"""
        for budget in self._budgets.values():
            if budget.period_end and datetime.utcnow() > budget.period_end:
                continue
            
            if cost.actor_id == budget.owner:
                budget.spent += cost.amount
                self._check_budget_alerts(budget)
    
    def _check_budget_alerts(self, budget: Budget) -> None:
        """Check and trigger budget alerts"""
        utilization = budget.utilization
        
        for threshold_str, _ in budget.alerts.items():
            threshold = float(threshold_str)
            if utilization >= threshold:
                budget.alerts[threshold_str] = datetime.utcnow().timestamp()
    
    # =========================================================================
    # INCENTIVES
    # =========================================================================
    
    def create_incentive(
        self,
        name: str,
        target_metric: str,
        reward_function: str,
        base_reward: float,
        multiplier: float = 1.0,
        cap: Optional[float] = None,
        conditions: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Incentive:
        """Create an incentive structure"""
        with self._lock:
            incentive = Incentive(
                incentive_id=uuid4(),
                name=name,
                target_metric=target_metric,
                reward_function=reward_function,
                base_reward=base_reward,
                multiplier=multiplier,
                cap=cap,
                conditions=conditions or {},
                metadata=metadata or {}
            )
            
            self._incentives[incentive.incentive_id] = incentive
            return incentive
    
    def calculate_incentive_reward(
        self,
        incentive_id: UUID,
        metric_value: float
    ) -> float:
        """Calculate reward for an incentive"""
        incentive = self._incentives.get(incentive_id)
        if not incentive:
            return 0.0
        
        # Calculate based on reward function
        if incentive.reward_function == "linear":
            reward = metric_value * incentive.base_reward * incentive.multiplier
        elif incentive.reward_function == "exponential":
            reward = incentive.base_reward * (incentive.multiplier ** metric_value)
        elif incentive.reward_function == "threshold":
            threshold = incentive.conditions.get("threshold", 0)
            if metric_value >= threshold:
                reward = incentive.base_reward * incentive.multiplier
            else:
                reward = 0.0
        else:
            reward = incentive.base_reward
        
        # Apply cap
        if incentive.cap:
            reward = min(reward, incentive.cap)
        
        return reward
    
    # =========================================================================
    # ECONOMIC FUSION
    # =========================================================================
    
    def fuse_economics(
        self,
        economic_configs: List[Dict[str, Any]]
    ) -> FusionResult:
        """Fuse multiple economic systems"""
        fusion_id = uuid4()
        result = FusionResult(
            fusion_id=fusion_id,
            fusion_type="economic",
            state=FusionState.FUSING,
            source_systems=[c.get("system", "unknown") for c in economic_configs],
            target_system="mayskull.economics"
        )
        
        try:
            with self._lock:
                for config in economic_configs:
                    # Import models
                    for model_config in config.get("models", []):
                        self.create_model(
                            name=model_config.get("name"),
                            model_type=model_config.get("type", "standard"),
                            cost_drivers=model_config.get("cost_drivers", []),
                            value_drivers=model_config.get("value_drivers", []),
                            metadata={
                                "source": config.get("system"),
                                "fusion_id": str(fusion_id)
                            }
                        )
                        result.nodes_fused += 1
                    
                    # Import incentives
                    for incentive_config in config.get("incentives", []):
                        self.create_incentive(
                            name=incentive_config.get("name"),
                            target_metric=incentive_config.get("metric"),
                            reward_function=incentive_config.get("function", "linear"),
                            base_reward=incentive_config.get("base_reward", 0),
                            multiplier=incentive_config.get("multiplier", 1.0),
                            metadata={
                                "source": config.get("system"),
                                "fusion_id": str(fusion_id)
                            }
                        )
                        result.nodes_fused += 1
                    
                    result.mappings_created += 1
                
                result.state = FusionState.ACTIVE
                result.completed_at = datetime.utcnow()
                
        except Exception as e:
            result.state = FusionState.FAILED
            result.errors.append(str(e))
        
        return result
    
    # =========================================================================
    # STATISTICS
    # =========================================================================
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get economic statistics"""
        total_costs = sum(c.amount for c in self._costs)
        total_values = sum(v.amount for v in self._values)
        
        return {
            "total_models": len(self._models),
            "total_cost_records": len(self._costs),
            "total_value_records": len(self._values),
            "total_costs": total_costs,
            "total_values": total_values,
            "net_value": total_values - total_costs,
            "overall_roi_percent": ((total_values - total_costs) / total_costs * 100) if total_costs > 0 else 0.0,
            "total_budgets": len(self._budgets),
            "total_incentives": len(self._incentives),
            "base_currency": self._base_currency
        }
