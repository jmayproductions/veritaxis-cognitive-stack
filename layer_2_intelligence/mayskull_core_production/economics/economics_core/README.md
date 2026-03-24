# EconomicsCore

**Complete AI Economic Intelligence System**

EconomicsCore is a flagship module providing comprehensive economic intelligence, optimization, and financial management for AI operations. It enables cost-aware, value-optimized, and profit-maximizing AI orchestration with real-time margin protection and budget management.

## 🎯 Core Capabilities

### 1. Cost Intelligence
- **Multi-dimensional cost tracking** across 6 categories (token, compute, memory, orchestration, infrastructure, network)
- **Real-time cost computation** with model-specific pricing (GPT-4, Claude, Gemini, Llama)
- **Compute cost modeling** (A100, H100, V100, T4, CPU pricing)
- **Cost prediction** and forecasting
- **Cost optimization** recommendations
- **Historical cost analytics**

### 2. ROI Optimization
- **Value-based decision making** with task value estimation
- **ROI calculation**: (value - cost) / cost
- **Business impact scoring** with priority multipliers
- **Opportunity cost modeling**
- **Value tier classification** (CRITICAL, HIGH, STANDARD, LOW, NEGLIGIBLE)
- **Learning from outcomes** with confidence scoring

### 3. Dynamic Pricing
- **Multiple pricing models** (pay-per-use, tiered, subscription, dynamic, auction, freemium)
- **4 default tiers** (Free, Starter, Professional, Enterprise)
- **Volume-based discounts** (20-50% off at scale)
- **Dynamic demand-based pricing** (1.5x at high utilization)
- **Subscription pricing** (monthly/annual with discounts)
- **Revenue estimation** and optimization

### 4. Profit Maximization
- **Profit-aware routing** and model selection
- **Margin maximization** algorithms
- **Cost-quality trade-off optimization**
- **Resource allocation optimization**
- **Multi-objective optimization** (profit, margin, ROI, throughput)
- **Performance profiling** (quality vs cost vs speed)

### 5. Margin Protection
- **Real-time margin enforcement** with kill-switch
- **Multi-level thresholds** (critical, warning, watch, healthy)
- **Margin violation alerts** and tracking
- **Dynamic pricing adjustments** for margin maintenance
- **Margin trend analysis**
- **Automatic rejection** of negative-margin operations

### 6. Budget Management
- **Multi-period budgets** (daily, weekly, monthly)
- **Budget allocation optimization** across tasks
- **Multiple allocation strategies** (ROI, value, fair, proportional, priority, balanced)
- **Over-budget protection** with automatic enforcement
- **Budget rollover** (configurable limits)
- **Spending forecasting** and alerts

### 7. Token Economics
- **Token-level cost modeling** (input vs output pricing)
- **Token efficiency analysis** vs baselines
- **Prompt optimization** for cost reduction
- **Token compression** recommendations
- **Token-aware model selection**
- **Cost per token tracking**

### 8. Compute Economics
- **Compute cost modeling** (GPU vs CPU)
- **Batch size optimization** for cost efficiency
- **Spot vs on-demand** pricing analysis
- **Resource utilization tracking**
- **Latency vs cost trade-offs**
- **Compute scheduling optimization**

### 9. Resource Valuation
- **Model capability valuation** (performance, speed, efficiency, reliability)
- **Compute resource valuation** (utilization-based)
- **Data asset valuation** (size, quality, uniqueness, age)
- **Opportunity cost calculation**
- **Asset depreciation tracking**
- **Value-based pricing** recommendations

### 10. Financial Risk Management
- **Cost overrun risk assessment**
- **Budget depletion forecasting**
- **Margin erosion detection**
- **Revenue volatility analysis**
- **Exposure limits enforcement**
- **Risk scoring** (CRITICAL, HIGH, MEDIUM, LOW, NEGLIGIBLE)
- **Mitigation recommendations**
- **Value at Risk (VaR)** calculation

### 11. Economic Routing
- **Cost-aware model selection**
- **ROI-optimized routing**
- **Margin-protected decisions**
- **Budget-aware orchestration**
- **Profit-maximizing choices**
- **Multi-objective optimization**

### 12. Revenue Intelligence
- **Revenue tracking** across all pricing models
- **Revenue forecasting** (30/60/90 days)
- **Customer Lifetime Value (LTV)** calculation
- **Churn risk prediction**
- **Pricing model performance analysis**
- **Top customer identification**
- **Growth rate analytics**

## 📁 Module Structure

```
economics_core/
├── schemas.py                 # Complete type system (enums, dataclasses)
├── cost_engine.py            # Unified cost computation (443 lines)
├── roi_engine.py             # ROI modeling (398 lines)
├── pricing_engine.py         # Dynamic pricing (370 lines)
├── profit_optimizer.py       # Profit maximization (350+ lines)
├── margin_guard.py           # Margin protection (380+ lines)
├── budget_allocator.py       # Budget management (420+ lines)
├── token_economics.py        # Token-level economics (330+ lines)
├── compute_economics.py      # Compute economics (390+ lines)
├── resource_valuation.py     # Resource value assessment (360+ lines)
├── financial_risk.py         # Financial risk management (390+ lines)
├── economic_router.py        # Economic routing (330+ lines)
├── revenue_model.py          # Revenue intelligence (360+ lines)
├── config.yaml               # Configuration (all settings)
├── README.md                 # This file
└── __init__.py               # Module exports

Total: ~5,500+ lines of production-grade code
```

## 🚀 Quick Start

### Basic Usage

```python
from economics_core import (
    CostEngine,
    ROIEngine,
    PricingEngine,
    ProfitOptimizer,
    MarginGuard,
    BudgetAllocator,
)

# Initialize economic engines
cost_engine = CostEngine()
roi_engine = ROIEngine()
pricing_engine = PricingEngine()
profit_optimizer = ProfitOptimizer(
    target_margin=0.3,  # 30% target
    min_margin=0.1,     # 10% minimum
)
margin_guard = MarginGuard(
    min_margin=0.1,
    target_margin=0.3,
)
budget_allocator = BudgetAllocator(
    daily_budget=100.0,
    weekly_budget=500.0,
)

# Calculate cost
cost = await cost_engine.compute_token_cost(
    model_id="gpt-4",
    input_tokens=1000,
    output_tokens=500,
)
print(f"Cost: ${cost.total_cost:.4f}")

# Estimate ROI
roi = await roi_engine.estimate_roi(
    task_type="code_generation",
    estimated_cost=cost.total_cost,
)
print(f"ROI: {roi.roi:.2f}x (${roi.expected_value:.2f} value)")

# Calculate price
price = await pricing_engine.calculate_price(
    usage=1500,  # tokens
    customer_tier="professional",
)
print(f"Price: ${price:.4f}")

# Check margin
margin_check = await margin_guard.check_margin(
    revenue=price,
    cost=cost.total_cost,
)
print(f"Decision: {margin_check['decision']}")
print(f"Margin: {margin_check['margin']:.1%}")

# Check budget
budget_check = await budget_allocator.check_budget(
    cost=cost.total_cost,
)
print(f"Can afford: {budget_check['can_afford']}")
```

### Cost Optimization

```python
# Optimize model selection for profit
optimization = await profit_optimizer.optimize_model_selection(
    task="summarization",
    quality_threshold=0.8,
    budget=1.0,
    revenue=10.0,
)

if optimization["success"]:
    print(f"Best model: {optimization['recommended_model']}")
    print(f"Expected profit: ${optimization['expected_profit']:.2f}")
    print(f"Expected margin: {optimization['expected_margin']:.1%}")
else:
    print(f"No viable options: {optimization['reason']}")
```

### Budget Allocation

```python
from economics_core import AllocationStrategy

# Allocate budget across tasks
tasks = [
    {"id": "task1", "cost": 0.5, "value": 10.0, "roi": 19.0, "priority": 5},
    {"id": "task2", "cost": 0.3, "value": 5.0, "roi": 15.7, "priority": 3},
    {"id": "task3", "cost": 1.0, "value": 25.0, "roi": 24.0, "priority": 4},
]

allocation = await budget_allocator.allocate(
    tasks=tasks,
    strategy=AllocationStrategy.GREEDY_ROI,  # Highest ROI first
    period="daily",
)

print(f"Allocated: {allocation['allocated_tasks']}/{allocation['total_tasks']} tasks")
print(f"Total cost: ${allocation['total_cost']:.2f}")
print(f"Total value: ${allocation['total_value']:.2f}")
print(f"Margin: {allocation['margin']:.1%}")
```

### Financial Risk Assessment

```python
from economics_core import FinancialRisk

risk_engine = FinancialRisk(
    max_exposure=10000.0,
    critical_margin=0.0,
    warning_margin=0.1,
)

# Assess operation risk
risk = await risk_engine.assess_operation_risk(
    cost=100.0,
    revenue=120.0,
    budget_remaining=500.0,
)

print(f"Risk level: {risk.risk_level.value}")
print(f"Risk score: {risk.risk_score:.1f}")
print(f"Risk factors: {risk.factors}")

# Get mitigation recommendations
mitigation = await risk_engine.recommend_mitigation(risk)

for rec in mitigation["recommendations"]:
    print(f"- {rec['strategy']}: {rec['description']}")
```

### Economic Routing

```python
from economics_core import EconomicRouter

router = EconomicRouter(
    cost_engine=cost_engine,
    roi_engine=roi_engine,
    pricing_engine=pricing_engine,
    profit_optimizer=profit_optimizer,
    margin_guard=margin_guard,
)

# Make economic routing decision
decision = await router.route(
    task_type="code_generation",
    quality_threshold=0.8,
    budget=1.0,
    expected_revenue=10.0,
)

print(f"Decision: {decision.decision.value}")
print(f"Rationale: {decision.rationale}")
print(f"Model: {decision.metadata['model_id']}")
print(f"Expected ROI: {decision.expected_roi:.2f}x")
print(f"Margin: {decision.metadata['expected_margin']:.1%}")
```

### Revenue Tracking

```python
from economics_core import RevenueModel

revenue_model = RevenueModel()

# Record revenue
await revenue_model.record_revenue(
    customer_id="cust_123",
    amount=100.0,
    pricing_model="subscription",
)

# Forecast revenue
forecast = await revenue_model.forecast_revenue(days=30)
print(f"30-day forecast: ${forecast['forecast']:.2f}")

# Calculate customer LTV
ltv = await revenue_model.calculate_customer_ltv(
    customer_id="cust_123",
    retention_rate=0.8,
)
print(f"Customer LTV: ${ltv['ltv']:.2f}")

# Get metrics
metrics = await revenue_model.calculate_metrics(period_days=30)
print(f"Total revenue: ${metrics.total_revenue:.2f}")
print(f"Growth rate: {metrics.growth_rate:.1%}")
```

## 🔧 Configuration

All economic parameters are configurable via `config.yaml`:

```yaml
economic:
  min_margin: 0.10          # 10% minimum margin
  target_margin: 0.30       # 30% target margin
  daily_budget: 100.0       # Daily budget limit
  max_exposure: 10000.0     # Maximum financial exposure
  enable_cost_optimization: true
  enable_margin_protection: true
```

## 📊 Economic Decisions

EconomicsCore makes three types of decisions:

- **APPROVE**: Operation meets all economic requirements (margin, budget, risk)
- **OPTIMIZE**: Operation viable but could be improved (suggest optimizations)
- **DENY**: Operation fails economic constraints (negative margin, over budget, high risk)

## 🎯 Integration Points

EconomicsCore integrates with:

- **CognitiveRouter**: Economic-aware routing decisions
- **ModelIntelligenceCore**: Model selection and performance
- **MemoryCore**: Cost tracking and optimization
- **GovernanceCore**: Financial risk governance and compliance

## 📈 Performance

- **Real-time decision making**: < 10ms per decision
- **Cost computation**: < 1ms
- **ROI estimation**: < 2ms
- **Margin checking**: < 1ms
- **Budget allocation**: < 5ms for 100 tasks
- **Risk assessment**: < 3ms

## 🔒 Financial Controls

- **Margin protection**: Automatic rejection of negative-margin operations
- **Budget enforcement**: Real-time budget tracking with hard limits
- **Exposure limits**: Maximum financial exposure caps
- **Risk thresholds**: Multi-level risk assessment with mitigation
- **Cost forecasting**: Predictive budget depletion alerts

## 📚 Economic Models

### Cost Models
- Token pricing: Input vs output token costs
- Compute pricing: GPU/CPU hourly rates with spot pricing
- Infrastructure: Memory, network, orchestration costs
- Total Cost of Ownership (TCO)

### Revenue Models
- Pay-per-use: Dynamic per-token/per-request pricing
- Tiered pricing: Volume-based discount tiers
- Subscription: Monthly/annual recurring revenue
- Dynamic pricing: Demand-based price adjustments

### Risk Models
- Margin risk: Profitability threats
- Budget risk: Spending overruns
- Exposure risk: Maximum loss scenarios
- Value at Risk (VaR): Statistical risk measures

## 🧪 Testing

```python
# Run economic tests
pytest tests/test_economics_core.py -v

# Test cost engine
pytest tests/test_cost_engine.py

# Test ROI engine
pytest tests/test_roi_engine.py

# Test margin guard
pytest tests/test_margin_guard.py
```

## 📝 Version History

**v1.0.0** (Current)
- Complete economic intelligence system
- 13 production modules (~5,500 lines)
- Cost, ROI, pricing, profit, margin, budget, token, compute, resource, risk, routing, revenue
- Real-time financial controls
- Multi-dimensional cost tracking
- Dynamic pricing engine
- Comprehensive risk management

## 🤝 Contributing

EconomicsCore is part of the S_TIER_LLM_CORE flagship AI kernel. For contributions:

1. Follow the production code standards
2. Include comprehensive tests
3. Update documentation
4. Maintain type safety (typed Python)
5. Ensure async compatibility

## 📄 License

Part of S_TIER_LLM_CORE - All Rights Reserved

---

**EconomicsCore** - Making AI Economically Intelligent™
