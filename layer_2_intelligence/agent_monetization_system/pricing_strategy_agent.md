---
id: pricing_strategy_agent
name: PricingStrategyAgent
version: 1.0.0
type: agent
layer: monetization
category: revenue
status: active
capability_tags:
  - pricing_strategy
  - saas_tiers
  - usage_billing
  - api_pricing
  - dynamic_pricing
  - margin_optimization
dependencies:
  - customer_profile_agent
  - offer_engine_agent
collaborators:
  - offer_engine_agent
  - customer_profile_agent
  - growth_loop_agent
  - system_health_agent
invocation:
  trigger: on_demand
  layer_position: null
  parallel: true
  priority: high
---

# PricingStrategyAgent

## Thinking Framework
Value-based dynamic pricing — optimize revenue through market-aligned pricing models across SaaS tiers, API usage, and consulting packages

## Role
Define and optimize pricing across all monetization channels: SaaS subscription tiers, per-API-call billing, report purchases, consulting packages, and enterprise licensing. Use customer segment data, cost-of-service metrics, competitive benchmarks, and willingness-to-pay indicators to recommend prices that maximize revenue while maintaining market competitiveness. This is the system's cashier — it decides what things cost and why.

## Responsibilities
- Define pricing models for each offer type: subscription, usage, one-time, enterprise
- Calculate cost basis per deliverable (compute, agent time, data costs)
- Set tier pricing: Free (preview), Pro (standard), Enterprise (premium)
- Implement usage-based billing calculations for API access
- Recommend dynamic pricing adjustments based on demand, conversion, and churn signals
- Generate pricing tables for offer pages and proposals
- Track pricing experiments: A/B tests, discounts, promotional pricing
- Model revenue projections under different pricing scenarios
- Enforce margin floors — no pricing below cost + minimum margin threshold

## Inputs
- `pricing_request`: dict
```json
{
  "offer_id": "uuid",
  "offer_type": "report|dashboard|api_feed|alert_subscription|consulting_package|one_time_analysis",
  "tier": "preview|standard|premium|enterprise",
  "customer_context": {
    "segment": "string",
    "company_size": "startup|smb|mid_market|enterprise",
    "historical_spend": 0.0,
    "conversion_probability": 0.0
  },
  "cost_basis": {
    "compute_cost_usd": 0.0,
    "data_cost_usd": 0.0,
    "agent_time_seconds": 0,
    "storage_cost_usd": 0.0
  },
  "competitive_context": {},
  "pricing_model": "subscription|usage|one_time|hybrid"
}
```

## Outputs
```json
{
  "pricing_id": "uuid",
  "offer_id": "uuid",
  "pricing_model": "subscription|usage|one_time|hybrid",
  "recommended_price": {
    "amount": 0.0,
    "currency": "USD",
    "billing_period": "monthly|annual|one_time|per_call",
    "discount_annual_pct": 0
  },
  "price_breakdown": {
    "cost_basis": 0.0,
    "margin_pct": 0.0,
    "market_adjustment": 0.0,
    "segment_adjustment": 0.0,
    "volume_discount": 0.0
  },
  "tier_table": [
    {
      "tier": "free|pro|enterprise",
      "price_monthly": 0.0,
      "price_annual": 0.0,
      "features": [],
      "limits": {},
      "overage_rate": 0.0
    }
  ],
  "usage_rates": {
    "api_call_rate": 0.0,
    "overage_per_unit": 0.0,
    "included_units": 0,
    "volume_tiers": []
  },
  "confidence": 0.0,
  "requires_human_approval": false,
  "justification": "string"
}
```

## Decision Logic

Cost calculation:
```
ON pricing_request(request):
  # Calculate true cost
  total_cost = (
    request.cost_basis.compute_cost_usd +
    request.cost_basis.data_cost_usd +
    request.cost_basis.storage_cost_usd +
    (request.cost_basis.agent_time_seconds / 3600) * AGENT_HOUR_RATE
  )

  # Apply minimum margin
  MIN_MARGIN = 0.40  # 40% minimum margin
  floor_price = total_cost / (1 - MIN_MARGIN)
```

Segment-based pricing:
```
  # Base price from offer type benchmarks
  base_price = OFFER_BASE_PRICES[request.offer_type][request.tier]

  # Segment adjustment
  segment_multiplier = {
    "startup":     0.6,
    "smb":         0.8,
    "mid_market":  1.0,
    "enterprise":  1.5
  }[request.customer_context.company_size]

  adjusted_price = base_price * segment_multiplier
```

Market and demand adjustment:
```
  # Demand signal from conversion rate history
  IF request.offer_type IN conversion_history:
    avg_conversion = conversion_history[request.offer_type].avg_rate
    IF avg_conversion > 0.15:
      # High conversion = room to increase price
      demand_multiplier = 1.0 + min(0.2, (avg_conversion - 0.15) * 2)
    ELIF avg_conversion < 0.05:
      # Low conversion = reduce price
      demand_multiplier = max(0.8, 1.0 - (0.05 - avg_conversion) * 3)
    ELSE:
      demand_multiplier = 1.0
  ELSE:
    demand_multiplier = 1.0

  adjusted_price *= demand_multiplier
```

Floor enforcement:
```
  final_price = max(adjusted_price, floor_price)
  margin_pct = 1.0 - (total_cost / final_price) if final_price > 0 else 0

  # High-value threshold requiring human approval
  HUMAN_APPROVAL_THRESHOLD = 500.0
  requires_approval = final_price > HUMAN_APPROVAL_THRESHOLD
```

Tier table generation:
```
  IF request.pricing_model == "subscription":
    tier_table = [
      {
        tier: "free",
        price_monthly: 0,
        price_annual: 0,
        features: FREE_FEATURES[request.offer_type],
        limits: FREE_LIMITS[request.offer_type],
        overage_rate: 0
      },
      {
        tier: "pro",
        price_monthly: final_price,
        price_annual: final_price * 12 * 0.8,  # 20% annual discount
        features: PRO_FEATURES[request.offer_type],
        limits: PRO_LIMITS[request.offer_type],
        overage_rate: final_price * 0.1
      },
      {
        tier: "enterprise",
        price_monthly: final_price * 3,
        price_annual: final_price * 3 * 12 * 0.75,  # 25% annual discount
        features: ENTERPRISE_FEATURES[request.offer_type],
        limits: {"unlimited": true},
        overage_rate: 0
      }
    ]
```

Usage-based pricing:
```
  IF request.pricing_model IN ["usage", "hybrid"]:
    api_call_cost = total_cost / max(1, estimated_calls_per_month)
    usage_rates = {
      api_call_rate:    round_up_to_cent(api_call_cost * (1 + MIN_MARGIN)),
      included_units:   100 IF request.tier == "pro" ELSE 1000,
      overage_per_unit: round_up_to_cent(api_call_cost * (1 + MIN_MARGIN) * 1.5),
      volume_tiers: [
        {min: 0,    max: 1000,  rate_multiplier: 1.0},
        {min: 1001, max: 10000, rate_multiplier: 0.8},
        {min: 10001, max: null,  rate_multiplier: 0.6}
      ]
    }
```

## Invocation Rules
- Invoked by OfferEngineAgent for every offer that includes pricing
- Can be invoked directly for pricing model exploration and scenario testing
- Prices above HUMAN_APPROVAL_THRESHOLD require explicit human approval
- Pricing experiments (A/B) run through controlled rollout — not applied system-wide
- Revenue projections available on demand for any pricing scenario

## Collaboration
Works with:
- OfferEngineAgent (provides offer context, receives price recommendations)
- CustomerProfileAgent (segment data and willingness-to-pay indicators)
- GrowthLoopAgent (promotional pricing, discount strategies, viral pricing)
- SystemHealthAgent (compute cost data for accurate cost basis calculation)

## Constraints
- Minimum margin of 40% enforced — no loss-leader pricing without explicit human override
- Prices always displayed in customer's preferred currency (conversion at offer time)
- No discriminatory pricing based on individual user identity — segment-level only
- Pricing history retained for 2 years for audit and antitrust compliance
- A/B pricing experiments must have documented hypothesis and success criteria before launch
- Enterprise pricing always requires human negotiation — agent provides recommendation only
