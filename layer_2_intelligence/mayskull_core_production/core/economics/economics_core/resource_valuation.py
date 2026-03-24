"""
Resource Valuation

AI resource value assessment and modeling.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import defaultdict
import logging

from .schemas import ResourceValuation as ResourceValuationSchema, ValueTier


class ResourceValuation:
    """
    AI resource value assessment and modeling.
    
    Features:
    - Model capability valuation
    - Compute resource valuation
    - Data asset valuation
    - Intellectual property valuation
    - Opportunity cost modeling
    - Asset depreciation tracking
    - Value-based pricing
    
    Value Dimensions:
    - Performance value (quality, speed)
    - Cost efficiency value
    - Strategic value (competitive advantage)
    - Network effects value
    - Learning value (model improvement)
    
    Integration:
    - ProfitOptimizer: Value optimization
    - ROIEngine: Value-based decisions
    - PricingEngine: Value-based pricing
    
    Usage:
        valuation = ResourceValuation()
        
        # Value a model
        value = await valuation.value_model(
            model_id="gpt-4",
            performance=0.95,
            cost_per_use=0.03,
        )
        
        # Value compute resources
        compute_value = await valuation.value_compute(
            resource_type="A100",
            utilization=0.8,
        )
    """
    
    def __init__(self):
        """Initialize resource valuation engine."""
        # Base valuation multipliers
        self._value_multipliers = {
            "performance": 10.0,  # $10 per 0.1 performance point
            "speed": 5.0,  # $5 per 0.1 speed improvement
            "efficiency": 15.0,  # $15 per 0.1 efficiency gain
            "reliability": 8.0,  # $8 per 0.1 reliability increase
        }
        
        # Model value cache
        self._model_values: Dict[str, Dict[str, Any]] = {}
        
        # Statistics
        self._stats = {
            "total_valuations": 0,
            "total_value_assessed": 0.0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def value_model(
        self,
        model_id: str,
        performance: float,  # 0.0-1.0
        cost_per_use: float,
        speed: float = 0.8,  # 0.0-1.0
        reliability: float = 0.95,  # 0.0-1.0
    ) -> ResourceValuationSchema:
        """
        Value an AI model.
        
        Args:
            model_id: Model identifier
            performance: Model performance (0.0-1.0)
            cost_per_use: Cost per use
            speed: Model speed (0.0-1.0)
            reliability: Model reliability (0.0-1.0)
            
        Returns:
            Model valuation
        """
        # Calculate performance value
        performance_value = performance * self._value_multipliers["performance"]
        
        # Calculate speed value
        speed_value = speed * self._value_multipliers["speed"]
        
        # Calculate efficiency value (output/cost)
        efficiency = performance / cost_per_use if cost_per_use > 0 else 0
        efficiency_normalized = min(efficiency / 100.0, 1.0)  # Normalize to 0-1
        efficiency_value = efficiency_normalized * self._value_multipliers["efficiency"]
        
        # Calculate reliability value
        reliability_value = reliability * self._value_multipliers["reliability"]
        
        # Total value
        total_value = (
            performance_value +
            speed_value +
            efficiency_value +
            reliability_value
        )
        
        # Determine value tier
        if total_value >= 40:
            tier = ValueTier.CRITICAL
        elif total_value >= 30:
            tier = ValueTier.HIGH
        elif total_value >= 20:
            tier = ValueTier.STANDARD
        elif total_value >= 10:
            tier = ValueTier.LOW
        else:
            tier = ValueTier.NEGLIGIBLE
        
        valuation = ResourceValuationSchema(
            resource_id=model_id,
            resource_type="model",
            estimated_value=total_value,
            value_tier=tier,
            confidence=0.8,  # Base confidence
            factors={
                "performance": performance_value,
                "speed": speed_value,
                "efficiency": efficiency_value,
                "reliability": reliability_value,
            },
        )
        
        # Cache valuation
        async with self._lock:
            self._model_values[model_id] = {
                "valuation": valuation,
                "timestamp": datetime.utcnow().isoformat(),
            }
            
            self._stats["total_valuations"] += 1
            self._stats["total_value_assessed"] += total_value
        
        return valuation
    
    async def value_compute(
        self,
        resource_type: str,
        hourly_cost: float,
        utilization: float,  # 0.0-1.0
        performance: float = 0.8,  # 0.0-1.0
    ) -> ResourceValuationSchema:
        """
        Value compute resources.
        
        Args:
            resource_type: Type of compute resource
            hourly_cost: Hourly cost
            utilization: Current utilization (0.0-1.0)
            performance: Resource performance (0.0-1.0)
            
        Returns:
            Compute resource valuation
        """
        # Value based on utilization and performance
        utilization_value = utilization * 100  # High utilization = high value
        performance_value = performance * self._value_multipliers["performance"]
        
        # Efficiency (performance per dollar)
        efficiency = performance / hourly_cost if hourly_cost > 0 else 0
        efficiency_normalized = min(efficiency, 1.0)
        efficiency_value = efficiency_normalized * self._value_multipliers["efficiency"]
        
        total_value = utilization_value + performance_value + efficiency_value
        
        # Determine tier
        if total_value >= 80:
            tier = ValueTier.CRITICAL
        elif total_value >= 60:
            tier = ValueTier.HIGH
        elif total_value >= 40:
            tier = ValueTier.STANDARD
        elif total_value >= 20:
            tier = ValueTier.LOW
        else:
            tier = ValueTier.NEGLIGIBLE
        
        valuation = ResourceValuationSchema(
            resource_id=resource_type,
            resource_type="compute",
            estimated_value=total_value,
            value_tier=tier,
            confidence=0.85,
            factors={
                "utilization": utilization_value,
                "performance": performance_value,
                "efficiency": efficiency_value,
            },
        )
        
        async with self._lock:
            self._stats["total_valuations"] += 1
            self._stats["total_value_assessed"] += total_value
        
        return valuation
    
    async def calculate_opportunity_cost(
        self,
        chosen_option: Dict[str, Any],
        alternative_options: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Calculate opportunity cost of a decision.
        
        Args:
            chosen_option: Option that was chosen
            alternative_options: Options that were not chosen
            
        Returns:
            Opportunity cost analysis
        """
        chosen_value = chosen_option.get("value", 0)
        chosen_cost = chosen_option.get("cost", 0)
        chosen_roi = (chosen_value - chosen_cost) / chosen_cost if chosen_cost > 0 else 0
        
        # Find best alternative
        best_alternative = None
        best_roi = chosen_roi
        
        for option in alternative_options:
            value = option.get("value", 0)
            cost = option.get("cost", 0)
            roi = (value - cost) / cost if cost > 0 else 0
            
            if roi > best_roi:
                best_roi = roi
                best_alternative = option
        
        if best_alternative:
            # Opportunity cost = value foregone by not choosing best alternative
            opportunity_cost = (
                best_alternative["value"] - chosen_value
            )
        else:
            opportunity_cost = 0
        
        return {
            "chosen_option": chosen_option.get("id", "unknown"),
            "chosen_value": chosen_value,
            "chosen_cost": chosen_cost,
            "chosen_roi": chosen_roi,
            "best_alternative": best_alternative.get("id") if best_alternative else None,
            "best_alternative_roi": best_roi,
            "opportunity_cost": opportunity_cost,
            "made_optimal_choice": opportunity_cost <= 0,
        }
    
    async def estimate_depreciation(
        self,
        asset_type: str,
        initial_value: float,
        age_days: int,
        depreciation_rate: float = 0.001,  # 0.1% per day
    ) -> Dict[str, Any]:
        """
        Estimate asset depreciation.
        
        Args:
            asset_type: Type of asset
            initial_value: Initial value
            age_days: Age in days
            depreciation_rate: Daily depreciation rate
            
        Returns:
            Depreciation estimate
        """
        # Exponential depreciation
        current_value = initial_value * ((1 - depreciation_rate) ** age_days)
        depreciation_amount = initial_value - current_value
        depreciation_percentage = (depreciation_amount / initial_value * 100) if initial_value > 0 else 0
        
        return {
            "asset_type": asset_type,
            "initial_value": initial_value,
            "current_value": current_value,
            "age_days": age_days,
            "depreciation_amount": depreciation_amount,
            "depreciation_percentage": depreciation_percentage,
            "remaining_value_percentage": 100 - depreciation_percentage,
        }
    
    async def value_data_asset(
        self,
        dataset_id: str,
        size_records: int,
        quality: float,  # 0.0-1.0
        uniqueness: float,  # 0.0-1.0
        age_days: int,
    ) -> ResourceValuationSchema:
        """
        Value a data asset.
        
        Args:
            dataset_id: Dataset identifier
            size_records: Number of records
            quality: Data quality (0.0-1.0)
            uniqueness: Data uniqueness (0.0-1.0)
            age_days: Data age in days
            
        Returns:
            Data asset valuation
        """
        # Base value from size (logarithmic scaling)
        import math
        size_value = math.log10(max(size_records, 1)) * 10
        
        # Quality multiplier
        quality_value = quality * 50
        
        # Uniqueness multiplier (unique data is very valuable)
        uniqueness_value = uniqueness * 100
        
        # Age depreciation (data loses value over time)
        age_factor = max(0.1, 1.0 - (age_days / 365.0) * 0.5)  # 50% depreciation per year
        
        total_value = (size_value + quality_value + uniqueness_value) * age_factor
        
        # Determine tier
        if total_value >= 150:
            tier = ValueTier.CRITICAL
        elif total_value >= 100:
            tier = ValueTier.HIGH
        elif total_value >= 50:
            tier = ValueTier.STANDARD
        elif total_value >= 20:
            tier = ValueTier.LOW
        else:
            tier = ValueTier.NEGLIGIBLE
        
        valuation = ResourceValuationSchema(
            resource_id=dataset_id,
            resource_type="data",
            estimated_value=total_value,
            value_tier=tier,
            confidence=0.7,
            factors={
                "size": size_value,
                "quality": quality_value,
                "uniqueness": uniqueness_value,
                "age_factor": age_factor,
            },
        )
        
        async with self._lock:
            self._stats["total_valuations"] += 1
            self._stats["total_value_assessed"] += total_value
        
        return valuation
    
    async def get_valuation_statistics(self) -> Dict[str, Any]:
        """Get valuation statistics."""
        async with self._lock:
            avg_value = (
                self._stats["total_value_assessed"] / self._stats["total_valuations"]
                if self._stats["total_valuations"] > 0
                else 0.0
            )
            
            return {
                **self._stats,
                "average_value": avg_value,
            }
    
    def update_value_multipliers(
        self,
        performance: Optional[float] = None,
        speed: Optional[float] = None,
        efficiency: Optional[float] = None,
        reliability: Optional[float] = None,
    ) -> None:
        """Update value multipliers."""
        if performance is not None:
            self._value_multipliers["performance"] = performance
        if speed is not None:
            self._value_multipliers["speed"] = speed
        if efficiency is not None:
            self._value_multipliers["efficiency"] = efficiency
        if reliability is not None:
            self._value_multipliers["reliability"] = reliability
        
        self._logger.info("Updated value multipliers")
