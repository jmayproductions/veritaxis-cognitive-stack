"""
Military Logistics & Supply Chain Module
=========================================

AI-driven logistics optimization with blockchain tracking.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 6-7)

Submodules:
-----------
- predictive_logistics: AI-driven demand forecasting and resource prediction
- blockchain_supply_chain: Tamper-proof supply chain tracking
- resource_optimization: Dynamic resource allocation and optimization

Key Features:
-------------
1. Predictive Analytics - Forecast supply needs with ML
2. Blockchain Tracking - Immutable supply chain records
3. Resource Optimization - Multi-objective allocation
4. Demand Forecasting - Time-series prediction
5. Inventory Management - Just-in-time logistics
6. Route Optimization - Efficient delivery planning

Usage:
------
    from core.intelligence.military.logistics import (
        PredictiveLogistics,
        BlockchainSupplyChain,
        ResourceOptimization,
        SupplyType,
        OptimizationGoal
    )
    
    # Predictive logistics
    predictor = PredictiveLogistics()
    forecast = predictor.forecast_demand(
        supply_type=SupplyType.AMMUNITION,
        horizon_days=30
    )
    
    # Blockchain supply chain
    supply_chain = BlockchainSupplyChain()
    supply_chain.create_shipment(
        shipment_id="SHIP_001",
        items=["rifles", "ammunition"],
        destination="Base Alpha"
    )
    
    # Resource optimization
    optimizer = ResourceOptimization()
    allocation = optimizer.optimize_allocation(
        resources=available_resources,
        demands=unit_demands
    )
"""

from .predictive_logistics import (
    PredictiveLogistics,
    SupplyType,
    DemandForecast,
    HistoricalData,
    PredictionModel,
)

from .blockchain_supply_chain import (
    BlockchainSupplyChain,
    Shipment,
    ShipmentStatus,
    SupplyItem,
    ChainOfCustody,
    VerificationResult,
)

from .resource_optimization import (
    ResourceOptimization,
    Resource,
    Demand,
    AllocationResult,
    OptimizationGoal,
    Constraint,
)

__all__ = [
    # Predictive Logistics
    "PredictiveLogistics",
    "SupplyType",
    "DemandForecast",
    "HistoricalData",
    "PredictionModel",
    
    # Blockchain Supply Chain
    "BlockchainSupplyChain",
    "Shipment",
    "ShipmentStatus",
    "SupplyItem",
    "ChainOfCustody",
    "VerificationResult",
    
    # Resource Optimization
    "ResourceOptimization",
    "Resource",
    "Demand",
    "AllocationResult",
    "OptimizationGoal",
    "Constraint",
]
