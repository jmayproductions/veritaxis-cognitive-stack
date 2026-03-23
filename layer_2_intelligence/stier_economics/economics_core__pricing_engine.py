"""
Pricing Engine

Dynamic pricing logic and monetization intelligence.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import defaultdict
import logging

from .schemas import PricingModel, PricingTier


class PricingEngine:
    """
    Dynamic pricing and monetization engine.
    
    Features:
    - Multiple pricing models (pay-per-use, tiered, subscription, dynamic)
    - Volume-based discounts
    - Usage-based pricing
    - Dynamic pricing based on demand
    - Customer tier management
    - Promotional pricing
    - Price optimization
    
    Pricing Models:
    - PAY_PER_USE: Usage-based pricing
    - TIERED: Volume tiers with discounts
    - SUBSCRIPTION: Fixed monthly/annual
    - DYNAMIC: Real-time demand-based
    - AUCTION: Auction-based pricing
    - FREEMIUM: Free tier + premium
    
    Integration:
    - CostEngine: Cost-based pricing floors
    - ROIEngine: Value-based pricing
    - RevenueModel: Revenue optimization
    - BudgetAllocator: Customer budgets
    
    Usage:
        pricing = PricingEngine()
        
        # Calculate price
        price = await pricing.calculate_price(
            customer_id="cust_123",
            usage_units=1000,
            service_type="inference",
        )
        
        # Get tier
        tier = await pricing.get_customer_tier("cust_123")
    """
    
    def __init__(
        self,
        default_model: PricingModel = PricingModel.TIERED,
        enable_dynamic: bool = True,
    ):
        """
        Initialize pricing engine.
        
        Args:
            default_model: Default pricing model
            enable_dynamic: Enable dynamic pricing
        """
        self._default_model = default_model
        self._enable_dynamic = enable_dynamic
        
        # Pricing tiers
        self._tiers: Dict[str, PricingTier] = {}
        self._initialize_default_tiers()
        
        # Customer tiers
        self._customer_tiers: Dict[str, str] = {}  # customer_id -> tier_id
        
        # Base prices (per unit)
        self._base_prices = {
            "inference": 0.01,
            "training": 0.10,
            "storage": 0.001,
            "api_call": 0.005,
        }
        
        # Dynamic pricing multipliers
        self._demand_multipliers: Dict[str, float] = defaultdict(lambda: 1.0)
        
        # Statistics
        self._stats = {
            "total_pricing_calculations": 0,
            "total_revenue": 0.0,
            "by_tier": defaultdict(float),
            "by_model": defaultdict(int),
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    def _initialize_default_tiers(self) -> None:
        """Initialize default pricing tiers."""
        self._tiers = {
            "free": PricingTier(
                tier_id="free",
                tier_name="Free",
                min_usage=0,
                max_usage=1000,
                price_per_unit=0.0,
                discount_percentage=0.0,
                features=["basic_models", "community_support"],
            ),
            "starter": PricingTier(
                tier_id="starter",
                tier_name="Starter",
                min_usage=0,
                max_usage=10000,
                price_per_unit=0.01,
                discount_percentage=0.0,
                features=["all_models", "email_support", "analytics"],
            ),
            "professional": PricingTier(
                tier_id="professional",
                tier_name="Professional",
                min_usage=10000,
                max_usage=100000,
                price_per_unit=0.008,
                discount_percentage=20.0,
                features=["all_models", "priority_support", "analytics", "custom_models"],
            ),
            "enterprise": PricingTier(
                tier_id="enterprise",
                tier_name="Enterprise",
                min_usage=100000,
                max_usage=None,
                price_per_unit=0.005,
                discount_percentage=50.0,
                features=["all_models", "dedicated_support", "analytics", "custom_models", "sla"],
            ),
        }
    
    async def calculate_price(
        self,
        customer_id: str,
        usage_units: int,
        service_type: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Calculate price for usage.
        
        Args:
            customer_id: Customer identifier
            usage_units: Number of units used
            service_type: Type of service
            context: Additional context
            
        Returns:
            Pricing details
        """
        context = context or {}
        
        # Get customer tier
        tier_id = self._customer_tiers.get(customer_id, "starter")
        tier = self._tiers.get(tier_id)
        
        # Base price
        base_price = self._base_prices.get(service_type, 0.01)
        
        # Apply tier pricing
        if tier:
            # Tier discount
            discount_multiplier = 1.0 - (tier.discount_percentage / 100.0)
            unit_price = base_price * discount_multiplier
        else:
            unit_price = base_price
        
        # Calculate subtotal
        subtotal = usage_units * unit_price
        
        # Apply dynamic pricing
        if self._enable_dynamic:
            demand_multiplier = self._demand_multipliers.get(service_type, 1.0)
            subtotal *= demand_multiplier
        
        # Apply promotional discounts
        promo_discount = context.get("promo_discount", 0.0)
        if promo_discount > 0:
            subtotal *= (1.0 - promo_discount)
        
        # Calculate tax (simplified)
        tax_rate = context.get("tax_rate", 0.0)
        tax = subtotal * tax_rate
        
        total = subtotal + tax
        
        result = {
            "customer_id": customer_id,
            "tier": tier_id,
            "usage_units": usage_units,
            "unit_price": unit_price,
            "base_price": base_price,
            "subtotal": subtotal,
            "tax": tax,
            "total": total,
            "discount_applied": tier.discount_percentage if tier else 0.0,
            "timestamp": datetime.utcnow().isoformat(),
        }
        
        # Track
        async with self._lock:
            self._stats["total_pricing_calculations"] += 1
            self._stats["total_revenue"] += total
            self._stats["by_tier"][tier_id] += total
        
        return result
    
    async def get_tier_for_usage(
        self,
        usage_units: int,
    ) -> PricingTier:
        """
        Get appropriate tier for usage level.
        
        Args:
            usage_units: Usage units
            
        Returns:
            Matching pricing tier
        """
        # Find tier that covers this usage
        for tier in sorted(
            self._tiers.values(),
            key=lambda t: t.min_usage,
        ):
            if usage_units >= tier.min_usage:
                if tier.max_usage is None or usage_units <= tier.max_usage:
                    return tier
        
        # Default to highest tier
        return max(
            self._tiers.values(),
            key=lambda t: t.min_usage,
        )
    
    async def assign_customer_tier(
        self,
        customer_id: str,
        tier_id: str,
    ) -> bool:
        """
        Assign customer to tier.
        
        Args:
            customer_id: Customer identifier
            tier_id: Tier to assign
            
        Returns:
            True if assigned
        """
        if tier_id not in self._tiers:
            self._logger.warning(f"Invalid tier: {tier_id}")
            return False
        
        async with self._lock:
            self._customer_tiers[customer_id] = tier_id
        
        self._logger.info(f"Assigned customer {customer_id} to tier {tier_id}")
        return True
    
    async def update_demand_pricing(
        self,
        service_type: str,
        current_demand: float,
        capacity: float,
    ) -> float:
        """
        Update dynamic pricing based on demand.
        
        Args:
            service_type: Service type
            current_demand: Current demand level
            capacity: Total capacity
            
        Returns:
            New pricing multiplier
        """
        if not self._enable_dynamic:
            return 1.0
        
        # Calculate utilization
        utilization = current_demand / capacity if capacity > 0 else 0.0
        
        # Dynamic multiplier based on utilization
        if utilization >= 0.9:
            multiplier = 1.5  # 50% premium at >90% utilization
        elif utilization >= 0.75:
            multiplier = 1.25  # 25% premium at >75% utilization
        elif utilization >= 0.5:
            multiplier = 1.0  # Normal pricing
        else:
            multiplier = 0.9  # 10% discount at low utilization
        
        async with self._lock:
            self._demand_multipliers[service_type] = multiplier
        
        self._logger.debug(
            f"Updated demand pricing for {service_type}: "
            f"utilization={utilization:.2f}, multiplier={multiplier:.2f}"
        )
        
        return multiplier
    
    async def calculate_subscription_price(
        self,
        tier_id: str,
        billing_period: str = "monthly",
    ) -> float:
        """
        Calculate subscription price.
        
        Args:
            tier_id: Tier identifier
            billing_period: monthly or annual
            
        Returns:
            Subscription price
        """
        tier = self._tiers.get(tier_id)
        if not tier:
            return 0.0
        
        # Base subscription prices
        monthly_prices = {
            "free": 0.0,
            "starter": 29.0,
            "professional": 99.0,
            "enterprise": 499.0,
        }
        
        monthly_price = monthly_prices.get(tier_id, 0.0)
        
        if billing_period == "annual":
            # 20% discount for annual
            return monthly_price * 12 * 0.8
        
        return monthly_price
    
    async def estimate_revenue(
        self,
        customer_id: str,
        projected_usage: int,
        service_type: str,
    ) -> Dict[str, Any]:
        """
        Estimate revenue for projected usage.
        
        Args:
            customer_id: Customer identifier
            projected_usage: Projected usage units
            service_type: Service type
            
        Returns:
            Revenue estimate
        """
        pricing = await self.calculate_price(
            customer_id,
            projected_usage,
            service_type,
        )
        
        return {
            "projected_usage": projected_usage,
            "estimated_revenue": pricing["total"],
            "unit_price": pricing["unit_price"],
            "tier": pricing["tier"],
        }
    
    async def get_customer_tier(
        self,
        customer_id: str,
    ) -> Optional[PricingTier]:
        """Get pricing tier for customer."""
        tier_id = self._customer_tiers.get(customer_id)
        if tier_id:
            return self._tiers.get(tier_id)
        return None
    
    async def get_all_tiers(self) -> List[PricingTier]:
        """Get all pricing tiers."""
        return list(self._tiers.values())
    
    async def create_custom_tier(
        self,
        tier: PricingTier,
    ) -> bool:
        """
        Create custom pricing tier.
        
        Args:
            tier: Pricing tier definition
            
        Returns:
            True if created
        """
        async with self._lock:
            self._tiers[tier.tier_id] = tier
        
        self._logger.info(f"Created custom tier: {tier.tier_id}")
        return True
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get pricing engine statistics."""
        async with self._lock:
            return {
                **dict(self._stats),
                "total_tiers": len(self._tiers),
                "total_customers": len(self._customer_tiers),
            }
    
    def update_base_price(
        self,
        service_type: str,
        price: float,
    ) -> None:
        """Update base price for service."""
        self._base_prices[service_type] = price
        self._logger.info(f"Updated base price for {service_type}: ${price}")
