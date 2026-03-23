"""
EconomicsCore - Complete AI Economic Intelligence System

A flagship module providing comprehensive economic intelligence, optimization,
and financial management for AI operations.

Features:
- Cost Intelligence: Multi-dimensional cost tracking and optimization
- ROI Optimization: Value-based decision making
- Dynamic Pricing: Multiple pricing models with volume discounts
- Profit Maximization: Profit-aware routing and optimization
- Margin Protection: Real-time margin enforcement with kill-switch
- Budget Management: Multi-period budgets with allocation optimization
- Token Economics: Token-level cost modeling and optimization
- Compute Economics: GPU/CPU cost modeling and scheduling
- Resource Valuation: AI resource value assessment
- Financial Risk: Risk assessment and mitigation
- Economic Routing: Cost/value/margin-aware orchestration
- Revenue Intelligence: Revenue tracking, forecasting, and optimization

Integration:
- CognitiveRouter: Economic-aware routing
- ModelIntelligenceCore: Model selection and performance
- MemoryCore: Cost tracking and optimization
- GovernanceCore: Financial risk governance

Version: 1.0.0
"""

__version__ = "1.0.0"

# Type System
from .schemas import (
    # Enums
    CostCategory,
    PricingModel,
    RiskLevel,
    ValueTier,
    BudgetStatus,
    EconomicDecision,
    
    # Cost Types
    TokenCost,
    ComputeCost,
    CostBreakdown,
    
    # ROI Types
    ROIEstimate,
    
    # Pricing Types
    PricingTier,
    
    # Budget Types
    Budget,
    
    # Margin Types
    MarginRequirement,
    
    # Context Types
    EconomicContext,
    
    # Profit Types
    ProfitMetrics,
    
    # Resource Types
    ResourceValuation,
    
    # Risk Types
    FinancialRisk,
    
    # Decision Types
    EconomicDecisionResult,
    
    # Revenue Types
    RevenueMetrics,
    
    # Statistics Types
    EconomicStatistics,
)

# Core Engines
from .cost_engine import CostEngine
from .roi_engine import ROIEngine
from .pricing_engine import PricingEngine
from .profit_optimizer import ProfitOptimizer
from .margin_guard import MarginGuard
from .budget_allocator import BudgetAllocator, AllocationStrategy

# Specialized Economics
from .token_economics import TokenEconomics
from .compute_economics import ComputeEconomics
from .resource_valuation import ResourceValuation
from .financial_risk import FinancialRisk

# Integration
from .economic_router import EconomicRouter
from .revenue_model import RevenueModel

__all__ = [
    # Version
    "__version__",
    
    # Enums
    "CostCategory",
    "PricingModel",
    "RiskLevel",
    "ValueTier",
    "BudgetStatus",
    "EconomicDecision",
    "AllocationStrategy",
    
    # Cost Types
    "TokenCost",
    "ComputeCost",
    "CostBreakdown",
    
    # ROI Types
    "ROIEstimate",
    
    # Pricing Types
    "PricingTier",
    
    # Budget Types
    "Budget",
    
    # Margin Types
    "MarginRequirement",
    
    # Context Types
    "EconomicContext",
    
    # Profit Types
    "ProfitMetrics",
    
    # Resource Types
    "ResourceValuation",
    
    # Risk Types
    "FinancialRisk",
    
    # Decision Types
    "EconomicDecisionResult",
    
    # Revenue Types
    "RevenueMetrics",
    
    # Statistics Types
    "EconomicStatistics",
    
    # Core Engines
    "CostEngine",
    "ROIEngine",
    "PricingEngine",
    "ProfitOptimizer",
    "MarginGuard",
    "BudgetAllocator",
    
    # Specialized Economics
    "TokenEconomics",
    "ComputeEconomics",
    "ResourceValuation",
    "FinancialRisk",
    
    # Integration
    "EconomicRouter",
    "RevenueModel",
]
