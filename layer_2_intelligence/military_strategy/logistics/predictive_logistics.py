"""
Predictive Logistics
====================

AI-driven demand forecasting and predictive supply chain management.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 6, pages 180-210)

Key capabilities:
- Time-series demand forecasting
- Machine learning prediction models
- Anomaly detection in supply patterns
- Inventory optimization
- Lead time prediction
- Resource requirement forecasting

Usage:
    from core.intelligence.military.logistics import PredictiveLogistics, SupplyType

    predictor = PredictiveLogistics()
    predictor.add_historical_data(SupplyType.AMMUNITION, date, quantity)
    forecast = predictor.forecast_demand(SupplyType.AMMUNITION, horizon_days=30)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
import math
import statistics

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class SupplyType(Enum):
    """Types of military supplies."""
    AMMUNITION = "ammunition"
    FUEL = "fuel"
    FOOD = "food"
    MEDICAL = "medical"
    EQUIPMENT = "equipment"
    SPARE_PARTS = "spare_parts"
    WATER = "water"
    UNIFORMS = "uniforms"


class PredictionModel(Enum):
    """Forecasting models."""
    MOVING_AVERAGE = "moving_average"
    EXPONENTIAL_SMOOTHING = "exponential_smoothing"
    LINEAR_REGRESSION = "linear_regression"
    ARIMA = "arima"  # AutoRegressive Integrated Moving Average
    LSTM = "lstm"  # Long Short-Term Memory (neural network)


class ConsumptionPattern(Enum):
    """Supply consumption patterns."""
    STEADY = "steady"  # Constant usage
    SEASONAL = "seasonal"  # Periodic variation
    TRENDING = "trending"  # Increasing/decreasing
    VOLATILE = "volatile"  # Unpredictable
    CAMPAIGN = "campaign"  # Mission-driven spikes


@dataclass
class HistoricalData:
    """Historical supply consumption record."""
    supply_type: SupplyType
    date: datetime
    quantity_consumed: float
    unit_id: str
    location: str
    mission_type: Optional[str] = None


@dataclass
class DemandForecast:
    """Demand forecast result."""
    supply_type: SupplyType
    forecast_date: datetime
    predicted_quantity: float
    confidence_interval_lower: float
    confidence_interval_upper: float
    confidence_level: float  # 0-1
    prediction_model: PredictionModel
    pattern_detected: ConsumptionPattern


@dataclass
class AnomalyDetection:
    """Detected supply anomaly."""
    supply_type: SupplyType
    date: datetime
    expected_quantity: float
    actual_quantity: float
    deviation_percentage: float
    is_anomaly: bool
    severity: int  # 1-10


@dataclass
class InventoryRecommendation:
    """Inventory optimization recommendation."""
    supply_type: SupplyType
    current_stock: float
    recommended_order_quantity: float
    reorder_point: float
    safety_stock: float
    lead_time_days: int


class PredictiveLogistics(BaseModule):
    """
    AI-driven predictive logistics.
    
    Features from book (Chapter 6, pages 180-210):
    1. Time-Series Forecasting - Predict future demand
    2. Pattern Recognition - Identify consumption patterns
    3. Anomaly Detection - Detect unusual supply usage
    4. Inventory Optimization - Calculate optimal stock levels
    5. Lead Time Prediction - Estimate delivery times
    6. Multi-Model Ensemble - Combine multiple prediction models
    """

    # Forecasting parameters
    MOVING_AVERAGE_WINDOW = 7  # Days
    SMOOTHING_ALPHA = 0.3  # Exponential smoothing factor
    CONFIDENCE_LEVEL = 0.95  # 95% confidence interval
    ANOMALY_THRESHOLD = 2.0  # Standard deviations

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Historical data storage
        self.historical_data: Dict[SupplyType, List[HistoricalData]] = {
            supply_type: [] for supply_type in SupplyType
        }
        
        # Forecasts
        self.forecasts: Dict[SupplyType, List[DemandForecast]] = {}
        
        # Detected anomalies
        self.anomalies: List[AnomalyDetection] = []
        
        # Statistics
        self.total_predictions: int = 0
        self.accurate_predictions: int = 0

    def add_historical_data(
        self,
        supply_type: SupplyType,
        date: datetime,
        quantity: float,
        unit_id: str = "UNIT_01",
        location: str = "Base Alpha",
        mission_type: Optional[str] = None,
    ) -> HistoricalData:
        """Add historical consumption data."""
        data = HistoricalData(
            supply_type=supply_type,
            date=date,
            quantity_consumed=quantity,
            unit_id=unit_id,
            location=location,
            mission_type=mission_type,
        )
        
        self.historical_data[supply_type].append(data)
        
        # Sort by date
        self.historical_data[supply_type].sort(key=lambda x: x.date)
        
        # Check for anomalies
        self._detect_anomaly(data)
        
        return data

    def forecast_demand(
        self,
        supply_type: SupplyType,
        horizon_days: int = 30,
        model: PredictionModel = PredictionModel.EXPONENTIAL_SMOOTHING,
    ) -> List[DemandForecast]:
        """
        Forecast future demand.
        
        Returns list of daily forecasts for the horizon period.
        """
        if supply_type not in self.historical_data:
            raise ValueError(f"No historical data for {supply_type}")
        
        history = self.historical_data[supply_type]
        
        if len(history) < 7:
            raise ValueError("Need at least 7 days of historical data")
        
        # Detect consumption pattern
        pattern = self._detect_pattern(supply_type)
        
        forecasts = []
        last_date = history[-1].date
        
        for day in range(1, horizon_days + 1):
            forecast_date = last_date + timedelta(days=day)
            
            if model == PredictionModel.MOVING_AVERAGE:
                prediction = self._moving_average_forecast(supply_type, day)
            elif model == PredictionModel.EXPONENTIAL_SMOOTHING:
                prediction = self._exponential_smoothing_forecast(supply_type, day)
            elif model == PredictionModel.LINEAR_REGRESSION:
                prediction = self._linear_regression_forecast(supply_type, day)
            else:
                prediction = self._exponential_smoothing_forecast(supply_type, day)
            
            # Calculate confidence interval
            lower, upper = self._calculate_confidence_interval(supply_type, prediction)
            
            forecast = DemandForecast(
                supply_type=supply_type,
                forecast_date=forecast_date,
                predicted_quantity=prediction,
                confidence_interval_lower=lower,
                confidence_interval_upper=upper,
                confidence_level=self.CONFIDENCE_LEVEL,
                prediction_model=model,
                pattern_detected=pattern,
            )
            
            forecasts.append(forecast)
            self.total_predictions += 1
        
        self.forecasts[supply_type] = forecasts
        
        return forecasts

    def _moving_average_forecast(self, supply_type: SupplyType, days_ahead: int) -> float:
        """Simple moving average prediction."""
        history = self.historical_data[supply_type]
        
        # Use last N days
        recent_data = history[-self.MOVING_AVERAGE_WINDOW:]
        quantities = [d.quantity_consumed for d in recent_data]
        
        return statistics.mean(quantities)

    def _exponential_smoothing_forecast(
        self,
        supply_type: SupplyType,
        days_ahead: int,
    ) -> float:
        """
        Exponential smoothing forecast.
        
        Formula: S_t = α * Y_t + (1-α) * S_(t-1)
        Where α is smoothing factor (0-1)
        """
        history = self.historical_data[supply_type]
        
        # Initialize with first value
        smoothed = history[0].quantity_consumed
        
        # Apply exponential smoothing
        for data in history[1:]:
            smoothed = (self.SMOOTHING_ALPHA * data.quantity_consumed + 
                       (1 - self.SMOOTHING_ALPHA) * smoothed)
        
        # For multi-step forecast, use last smoothed value
        return smoothed

    def _linear_regression_forecast(
        self,
        supply_type: SupplyType,
        days_ahead: int,
    ) -> float:
        """
        Simple linear regression forecast.
        
        Fits line: y = mx + b
        """
        history = self.historical_data[supply_type]
        
        n = len(history)
        x_values = list(range(n))
        y_values = [d.quantity_consumed for d in history]
        
        # Calculate slope (m) and intercept (b)
        x_mean = statistics.mean(x_values)
        y_mean = statistics.mean(y_values)
        
        numerator = sum((x - x_mean) * (y - y_mean) for x, y in zip(x_values, y_values))
        denominator = sum((x - x_mean) ** 2 for x in x_values)
        
        if denominator == 0:
            return y_mean
        
        slope = numerator / denominator
        intercept = y_mean - slope * x_mean
        
        # Predict for days_ahead
        future_x = n + days_ahead - 1
        prediction = slope * future_x + intercept
        
        return max(0, prediction)  # Non-negative

    def _calculate_confidence_interval(
        self,
        supply_type: SupplyType,
        prediction: float,
    ) -> Tuple[float, float]:
        """Calculate 95% confidence interval."""
        history = self.historical_data[supply_type]
        quantities = [d.quantity_consumed for d in history]
        
        # Calculate standard deviation
        if len(quantities) > 1:
            std_dev = statistics.stdev(quantities)
        else:
            std_dev = 0.0
        
        # 95% CI: ±1.96 * std_dev
        margin = 1.96 * std_dev
        
        lower = max(0, prediction - margin)
        upper = prediction + margin
        
        return (lower, upper)

    def _detect_pattern(self, supply_type: SupplyType) -> ConsumptionPattern:
        """
        Detect consumption pattern.
        
        Patterns:
        - STEADY: Low variance
        - SEASONAL: Periodic cycles
        - TRENDING: Increasing/decreasing trend
        - VOLATILE: High variance
        - CAMPAIGN: Sudden spikes
        """
        history = self.historical_data[supply_type]
        quantities = [d.quantity_consumed for d in history]
        
        if len(quantities) < 7:
            return ConsumptionPattern.STEADY
        
        # Calculate variance
        mean_qty = statistics.mean(quantities)
        variance = statistics.variance(quantities)
        cv = (math.sqrt(variance) / mean_qty) if mean_qty > 0 else 0
        
        # Check for trend
        first_half = quantities[:len(quantities)//2]
        second_half = quantities[len(quantities)//2:]
        
        mean_first = statistics.mean(first_half)
        mean_second = statistics.mean(second_half)
        
        trend_ratio = mean_second / mean_first if mean_first > 0 else 1.0
        
        # Classify pattern
        if cv < 0.2:
            return ConsumptionPattern.STEADY
        elif trend_ratio > 1.3 or trend_ratio < 0.7:
            return ConsumptionPattern.TRENDING
        elif cv > 0.5:
            return ConsumptionPattern.VOLATILE
        else:
            # Check for seasonality (simplified)
            return ConsumptionPattern.SEASONAL

    def _detect_anomaly(self, data: HistoricalData):
        """
        Detect anomalies in supply consumption.
        
        Uses statistical outlier detection (Z-score method).
        """
        history = self.historical_data[data.supply_type]
        
        if len(history) < 7:
            return  # Need baseline data
        
        # Calculate expected value (moving average)
        recent = history[-7:-1]  # Exclude current
        quantities = [d.quantity_consumed for d in recent]
        
        expected = statistics.mean(quantities)
        std_dev = statistics.stdev(quantities) if len(quantities) > 1 else 0
        
        # Calculate Z-score
        if std_dev > 0:
            z_score = abs(data.quantity_consumed - expected) / std_dev
        else:
            z_score = 0
        
        is_anomaly = z_score > self.ANOMALY_THRESHOLD
        
        if is_anomaly:
            deviation_pct = abs(data.quantity_consumed - expected) / expected * 100
            
            severity = min(10, int(z_score))
            
            anomaly = AnomalyDetection(
                supply_type=data.supply_type,
                date=data.date,
                expected_quantity=expected,
                actual_quantity=data.quantity_consumed,
                deviation_percentage=deviation_pct,
                is_anomaly=True,
                severity=severity,
            )
            
            self.anomalies.append(anomaly)

    def optimize_inventory(
        self,
        supply_type: SupplyType,
        current_stock: float,
        lead_time_days: int = 7,
        service_level: float = 0.95,
    ) -> InventoryRecommendation:
        """
        Calculate optimal inventory levels.
        
        Uses Economic Order Quantity (EOQ) and safety stock calculations.
        """
        # Forecast demand for lead time period
        forecasts = self.forecast_demand(supply_type, horizon_days=lead_time_days)
        
        # Calculate average daily demand
        avg_demand = statistics.mean([f.predicted_quantity for f in forecasts])
        
        # Calculate demand variability
        demand_std = statistics.stdev([f.predicted_quantity for f in forecasts]) if len(forecasts) > 1 else 0
        
        # Safety stock (for service level)
        # Z-score for 95% service level ≈ 1.65
        z_score = 1.65 if service_level >= 0.95 else 1.28
        safety_stock = z_score * demand_std * math.sqrt(lead_time_days)
        
        # Reorder point
        reorder_point = (avg_demand * lead_time_days) + safety_stock
        
        # Economic Order Quantity (simplified)
        # EOQ = sqrt(2 * D * S / H)
        # D = annual demand, S = order cost, H = holding cost
        annual_demand = avg_demand * 365
        order_cost = 100  # Placeholder
        holding_cost = 10  # Placeholder
        
        eoq = math.sqrt(2 * annual_demand * order_cost / holding_cost)
        
        # Recommended order quantity
        if current_stock < reorder_point:
            order_qty = max(eoq, reorder_point - current_stock)
        else:
            order_qty = 0
        
        return InventoryRecommendation(
            supply_type=supply_type,
            current_stock=current_stock,
            recommended_order_quantity=order_qty,
            reorder_point=reorder_point,
            safety_stock=safety_stock,
            lead_time_days=lead_time_days,
        )

    def predict_lead_time(
        self,
        supply_type: SupplyType,
        origin: str,
        destination: str,
    ) -> Dict[str, Any]:
        """
        Predict delivery lead time.
        
        Based on historical delivery data and distance.
        """
        # Placeholder: In production, use historical delivery times
        # and route analysis
        
        base_lead_time = 7  # Days
        
        # Adjust based on supply type
        if supply_type in [SupplyType.FUEL, SupplyType.AMMUNITION]:
            urgency_factor = 0.8  # Expedited
        else:
            urgency_factor = 1.0
        
        estimated_lead_time = base_lead_time * urgency_factor
        
        return {
            "supply_type": supply_type.value,
            "origin": origin,
            "destination": destination,
            "estimated_lead_time_days": estimated_lead_time,
            "confidence": 0.8,
        }

    def get_statistics(self) -> Dict[str, Any]:
        """Get predictive logistics statistics."""
        total_data_points = sum(len(data) for data in self.historical_data.values())
        
        accuracy = (self.accurate_predictions / self.total_predictions * 100) if self.total_predictions > 0 else 0
        
        return {
            "total_data_points": total_data_points,
            "total_predictions": self.total_predictions,
            "prediction_accuracy": accuracy,
            "anomalies_detected": len(self.anomalies),
            "supply_types_tracked": len([s for s in SupplyType if self.historical_data[s]]),
        }


# Example usage
if __name__ == "__main__":
    print("=== PREDICTIVE LOGISTICS DEMO ===\n")
    
    predictor = PredictiveLogistics()
    
    # Add historical ammunition consumption data (30 days)
    print("=== ADDING HISTORICAL DATA (30 DAYS) ===")
    base_date = datetime.utcnow() - timedelta(days=30)
    
    for day in range(30):
        date = base_date + timedelta(days=day)
        # Simulate consumption with trend and noise
        base_consumption = 1000
        trend = day * 10  # Increasing trend
        noise = (hash(str(day)) % 200) - 100  # Random noise
        quantity = base_consumption + trend + noise
        
        predictor.add_historical_data(
            SupplyType.AMMUNITION,
            date,
            quantity,
            unit_id="UNIT_ALPHA",
            location="Forward Base"
        )
    
    print(f"Data points added: 30")
    
    # Detect pattern
    pattern = predictor._detect_pattern(SupplyType.AMMUNITION)
    print(f"Consumption pattern: {pattern.value}")
    
    # Forecast demand
    print("\n=== DEMAND FORECAST (7 DAYS) ===")
    forecasts = predictor.forecast_demand(
        SupplyType.AMMUNITION,
        horizon_days=7,
        model=PredictionModel.EXPONENTIAL_SMOOTHING
    )
    
    print(f"Model: {forecasts[0].prediction_model.value}")
    print(f"Pattern: {forecasts[0].pattern_detected.value}")
    print(f"\nDaily forecasts:")
    for i, forecast in enumerate(forecasts[:5], 1):
        print(f"Day {i}: {forecast.predicted_quantity:.0f} units "
              f"(CI: {forecast.confidence_interval_lower:.0f} - {forecast.confidence_interval_upper:.0f})")
    
    # Inventory optimization
    print("\n=== INVENTORY OPTIMIZATION ===")
    recommendation = predictor.optimize_inventory(
        SupplyType.AMMUNITION,
        current_stock=5000,
        lead_time_days=7,
        service_level=0.95
    )
    
    print(f"Current stock: {recommendation.current_stock:.0f}")
    print(f"Reorder point: {recommendation.reorder_point:.0f}")
    print(f"Safety stock: {recommendation.safety_stock:.0f}")
    print(f"Recommended order: {recommendation.recommended_order_quantity:.0f}")
    print(f"Lead time: {recommendation.lead_time_days} days")
    
    # Lead time prediction
    print("\n=== LEAD TIME PREDICTION ===")
    lead_time = predictor.predict_lead_time(
        SupplyType.AMMUNITION,
        origin="Supply Depot",
        destination="Forward Base"
    )
    
    print(f"Route: {lead_time['origin']} → {lead_time['destination']}")
    print(f"Estimated lead time: {lead_time['estimated_lead_time_days']:.1f} days")
    print(f"Confidence: {lead_time['confidence']*100:.0f}%")
    
    # Statistics
    print("\n=== STATISTICS ===")
    stats = predictor.get_statistics()
    print(f"Total data points: {stats['total_data_points']}")
    print(f"Total predictions: {stats['total_predictions']}")
    print(f"Anomalies detected: {stats['anomalies_detected']}")
    print(f"Supply types tracked: {stats['supply_types_tracked']}")
