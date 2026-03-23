"""
Revenue Model

Revenue tracking, forecasting, and optimization.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import defaultdict, deque
import logging

from .schemas import RevenueMetrics, PricingModel


class RevenueModel:
    """
    Revenue tracking, forecasting, and optimization engine.
    
    Features:
    - Revenue tracking
    - Revenue forecasting
    - Customer lifetime value (CLV)
    - Revenue per user (RPU)
    - Revenue growth analysis
    - Pricing model optimization
    - Churn prediction
    - Revenue attribution
    
    Revenue Streams:
    - Pay-per-use revenue
    - Subscription revenue
    - Tiered pricing revenue
    - Enterprise contracts
    
    Integration:
    - PricingEngine: Pricing strategy
    - CostEngine: Profit calculation
    - ProfitOptimizer: Revenue optimization
    
    Usage:
        revenue_model = RevenueModel()
        
        # Track revenue
        await revenue_model.record_revenue(
            customer_id="cust_123",
            amount=100.0,
            pricing_model="subscription",
        )
        
        # Forecast revenue
        forecast = await revenue_model.forecast_revenue(
            days=30,
        )
    """
    
    def __init__(self):
        """Initialize revenue model engine."""
        # Revenue history
        self._revenue_history: deque = deque(maxlen=100000)
        
        # Customer data
        self._customers: Dict[str, Dict[str, Any]] = {}
        
        # Statistics
        self._stats = {
            "total_revenue": 0.0,
            "recurring_revenue": 0.0,
            "usage_revenue": 0.0,
            "total_customers": 0,
            "active_subscriptions": 0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def record_revenue(
        self,
        customer_id: str,
        amount: float,
        pricing_model: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Record revenue transaction.
        
        Args:
            customer_id: Customer identifier
            amount: Revenue amount
            pricing_model: Pricing model used
            metadata: Additional metadata
        """
        record = {
            "timestamp": datetime.utcnow().isoformat(),
            "customer_id": customer_id,
            "amount": amount,
            "pricing_model": pricing_model,
            "metadata": metadata or {},
        }
        
        async with self._lock:
            self._revenue_history.append(record)
            
            # Update totals
            self._stats["total_revenue"] += amount
            
            if pricing_model == "subscription":
                self._stats["recurring_revenue"] += amount
            else:
                self._stats["usage_revenue"] += amount
            
            # Update customer data
            if customer_id not in self._customers:
                self._customers[customer_id] = {
                    "first_revenue": datetime.utcnow().isoformat(),
                    "total_revenue": 0.0,
                    "transaction_count": 0,
                }
                self._stats["total_customers"] += 1
            
            self._customers[customer_id]["total_revenue"] += amount
            self._customers[customer_id]["transaction_count"] += 1
            self._customers[customer_id]["last_revenue"] = datetime.utcnow().isoformat()
    
    async def forecast_revenue(
        self,
        days: int = 30,
        confidence_level: float = 0.95,
    ) -> Dict[str, Any]:
        """
        Forecast future revenue.
        
        Args:
            days: Days to forecast
            confidence_level: Confidence level
            
        Returns:
            Revenue forecast
        """
        async with self._lock:
            # Calculate historical average (last 30 days)
            cutoff = datetime.utcnow() - timedelta(days=30)
            
            recent = [
                r for r in self._revenue_history
                if datetime.fromisoformat(r["timestamp"]) >= cutoff
            ]
            
            if not recent:
                return {
                    "days": days,
                    "forecast": 0.0,
                    "confidence_level": confidence_level,
                    "method": "no_data",
                }
            
            # Calculate daily average
            total_revenue = sum(r["amount"] for r in recent)
            daily_average = total_revenue / 30.0
            
            # Simple forecast (constant growth assumption)
            forecast = daily_average * days
            
            # Calculate confidence interval (simplified)
            std_dev = (daily_average * 0.2)  # Assume 20% std dev
            margin_of_error = std_dev * 1.96  # 95% confidence
            
            return {
                "days": days,
                "forecast": forecast,
                "lower_bound": forecast - (margin_of_error * days),
                "upper_bound": forecast + (margin_of_error * days),
                "confidence_level": confidence_level,
                "method": "historical_average",
                "daily_average": daily_average,
            }
    
    async def calculate_customer_ltv(
        self,
        customer_id: str,
        retention_rate: float = 0.8,
        discount_rate: float = 0.1,
    ) -> Dict[str, Any]:
        """
        Calculate customer lifetime value (LTV).
        
        Args:
            customer_id: Customer identifier
            retention_rate: Customer retention rate
            discount_rate: Discount rate for NPV
            
        Returns:
            LTV calculation
        """
        async with self._lock:
            customer = self._customers.get(customer_id)
            
            if not customer:
                return {
                    "customer_id": customer_id,
                    "ltv": 0.0,
                    "reason": "Customer not found",
                }
            
            # Calculate average revenue per period
            first_revenue = datetime.fromisoformat(customer["first_revenue"])
            periods = max((datetime.utcnow() - first_revenue).days / 30.0, 1)  # months
            
            avg_revenue_per_period = customer["total_revenue"] / periods
            
            # LTV formula: (avg_revenue * retention_rate) / (1 + discount_rate - retention_rate)
            ltv = (avg_revenue_per_period * retention_rate) / (1 + discount_rate - retention_rate)
            
            return {
                "customer_id": customer_id,
                "ltv": ltv,
                "avg_revenue_per_period": avg_revenue_per_period,
                "total_revenue": customer["total_revenue"],
                "transaction_count": customer["transaction_count"],
                "customer_age_months": periods,
            }
    
    async def calculate_metrics(
        self,
        period_days: int = 30,
    ) -> RevenueMetrics:
        """
        Calculate revenue metrics.
        
        Args:
            period_days: Period for metrics (days)
            
        Returns:
            Revenue metrics
        """
        async with self._lock:
            cutoff = datetime.utcnow() - timedelta(days=period_days)
            
            recent = [
                r for r in self._revenue_history
                if datetime.fromisoformat(r["timestamp"]) >= cutoff
            ]
            
            if not recent:
                return RevenueMetrics(
                    total_revenue=0.0,
                    recurring_revenue=0.0,
                    usage_revenue=0.0,
                    average_transaction=0.0,
                    total_transactions=0,
                    growth_rate=0.0,
                    customer_count=0,
                )
            
            total_revenue = sum(r["amount"] for r in recent)
            recurring = sum(r["amount"] for r in recent if r["pricing_model"] == "subscription")
            usage = total_revenue - recurring
            
            avg_transaction = total_revenue / len(recent) if recent else 0
            
            # Calculate growth rate (compare first half vs second half of period)
            midpoint = cutoff + timedelta(days=period_days / 2)
            first_half = sum(
                r["amount"] for r in recent
                if datetime.fromisoformat(r["timestamp"]) < midpoint
            )
            second_half = sum(
                r["amount"] for r in recent
                if datetime.fromisoformat(r["timestamp"]) >= midpoint
            )
            
            growth_rate = (
                (second_half - first_half) / first_half
                if first_half > 0
                else 0.0
            )
            
            # Count unique customers
            customer_count = len(set(r["customer_id"] for r in recent))
            
            return RevenueMetrics(
                total_revenue=total_revenue,
                recurring_revenue=recurring,
                usage_revenue=usage,
                average_transaction=avg_transaction,
                total_transactions=len(recent),
                growth_rate=growth_rate,
                customer_count=customer_count,
            )
    
    async def analyze_pricing_model_performance(
        self,
        period_days: int = 30,
    ) -> Dict[str, Any]:
        """
        Analyze pricing model performance.
        
        Args:
            period_days: Analysis period (days)
            
        Returns:
            Pricing model analysis
        """
        async with self._lock:
            cutoff = datetime.utcnow() - timedelta(days=period_days)
            
            recent = [
                r for r in self._revenue_history
                if datetime.fromisoformat(r["timestamp"]) >= cutoff
            ]
            
            # Group by pricing model
            by_model = defaultdict(lambda: {"revenue": 0.0, "transactions": 0})
            
            for record in recent:
                model = record["pricing_model"]
                by_model[model]["revenue"] += record["amount"]
                by_model[model]["transactions"] += 1
            
            # Calculate metrics for each model
            results = {}
            for model, data in by_model.items():
                results[model] = {
                    "revenue": data["revenue"],
                    "transactions": data["transactions"],
                    "avg_transaction": data["revenue"] / data["transactions"],
                    "revenue_share": data["revenue"] / sum(m["revenue"] for m in by_model.values()),
                }
            
            return {
                "period_days": period_days,
                "models": results,
                "total_revenue": sum(m["revenue"] for m in by_model.values()),
            }
    
    async def identify_top_customers(
        self,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Identify top customers by revenue.
        
        Args:
            limit: Number of customers to return
            
        Returns:
            Top customers
        """
        async with self._lock:
            # Sort customers by total revenue
            sorted_customers = sorted(
                [
                    {
                        "customer_id": cid,
                        **data,
                    }
                    for cid, data in self._customers.items()
                ],
                key=lambda x: x["total_revenue"],
                reverse=True,
            )
            
            return sorted_customers[:limit]
    
    async def calculate_churn_risk(
        self,
        customer_id: str,
        inactivity_days: int = 30,
    ) -> Dict[str, Any]:
        """
        Calculate customer churn risk.
        
        Args:
            customer_id: Customer identifier
            inactivity_days: Days of inactivity indicating risk
            
        Returns:
            Churn risk assessment
        """
        async with self._lock:
            customer = self._customers.get(customer_id)
            
            if not customer:
                return {
                    "customer_id": customer_id,
                    "churn_risk": 0.0,
                    "reason": "Customer not found",
                }
            
            # Check last activity
            last_revenue = datetime.fromisoformat(customer["last_revenue"])
            days_since_activity = (datetime.utcnow() - last_revenue).days
            
            # Calculate churn risk (higher with more inactivity)
            churn_risk = min(days_since_activity / inactivity_days, 1.0)
            
            return {
                "customer_id": customer_id,
                "churn_risk": churn_risk,
                "days_since_activity": days_since_activity,
                "total_revenue": customer["total_revenue"],
                "at_risk": churn_risk > 0.5,
            }
    
    async def get_revenue_statistics(self) -> Dict[str, Any]:
        """Get revenue statistics."""
        async with self._lock:
            return dict(self._stats)
