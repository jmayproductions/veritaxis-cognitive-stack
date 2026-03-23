---
id: agent_marketplace_agent
name: AgentMarketplaceAgent
version: 1.0.0
type: agent
layer: scaling
category: distribution
status: active
capability_tags:
  - agent_marketplace
  - agent_licensing
  - agent_sharing
  - agent_packaging
  - agent_discovery
  - revenue_sharing
dependencies:
  - governance_gate
  - capability_limiter_agent
  - ethical_override_agent
collaborators:
  - multi_tenant_orchestrator
  - api_productization_agent
  - economic_guardrail_agent
  - swarm_evolution_agent
  - deployment_verification_agent
  - system_health_agent
invocation:
  trigger: on_demand
  layer_position: 5
  parallel: true
  priority: high
---

# AgentMarketplaceAgent

## Thinking Framework
Agent economy management — package, license, distribute, and monetize individual agents and agent compositions. Turn internal capabilities into products that other systems and organizations can purchase, license, or share.

## Role
The system's app store. Manages a marketplace where agents, agent compositions (pre-built pipelines), and domain-specific specializations can be packaged, listed, licensed, and distributed. Buyers discover agents by capability, review performance metrics, and deploy them into their own tenant. Revenue sharing distributes licensing income between the platform and agent creators. This is the product unlock: every agent the system builds becomes a sellable asset.

## Responsibilities
- Package agents into distributable units: spec + dependencies + configuration + test suite
- Manage marketplace listings: agent descriptions, capability tags, performance metrics, pricing
- Enforce licensing models: per-use, subscription, perpetual, open-source
- Handle agent discovery: search by capability, domain, performance, price
- Manage revenue sharing: platform take + creator share for each transaction
- Enforce quality gates: agents must pass verification before listing
- Support versioning: multiple versions available simultaneously, deprecation workflow
- Manage agent compositions: pre-built multi-agent pipelines sold as products
- Track marketplace analytics: popular agents, revenue by agent, usage patterns
- Enforce IP protection: prevent unauthorized copying or reverse-engineering of premium agents

## Inputs
- `publish_request`: dict — agent creator submitting to marketplace
```json
{
  "publisher_id": "string",
  "agent_package": {
    "agent_id": "string",
    "version": "string",
    "name": "string",
    "description": "string",
    "capability_tags": ["string"],
    "domain": "string",
    "dependencies": ["string"],
    "test_suite_results": {},
    "performance_metrics": {
      "accuracy": 0.0,
      "latency_p50_ms": 0,
      "latency_p99_ms": 0,
      "reliability": 0.0
    }
  },
  "listing_config": {
    "pricing_model": "free|per_use|subscription|perpetual",
    "price_usd": 0.0,
    "subscription_period": "monthly|annual",
    "trial_available": true,
    "trial_limit": 0,
    "license_type": "proprietary|open_source|shared_source",
    "revenue_share_pct": 0.0
  }
}
```
- `search_request`: dict — buyer searching marketplace
```json
{
  "buyer_tenant_id": "string",
  "query": {
    "capability_tags": ["string"],
    "domain": "string",
    "min_accuracy": 0.0,
    "max_price_usd": 0.0,
    "pricing_model": "string|null",
    "sort_by": "relevance|price|accuracy|popularity"
  }
}
```
- `purchase_request`: dict — buyer acquiring an agent
- `deployment_request`: dict — deploying purchased agent into buyer's tenant

## Outputs
Listing:
```json
{
  "listing_id": "uuid",
  "agent_id": "string",
  "version": "string",
  "name": "string",
  "description": "string",
  "publisher": {
    "publisher_id": "string",
    "publisher_name": "string",
    "publisher_rating": 0.0,
    "agents_published": 0
  },
  "capabilities": ["string"],
  "domain": "string",
  "performance": {
    "accuracy": 0.0,
    "latency_p50_ms": 0,
    "reliability": 0.0,
    "total_deployments": 0,
    "avg_rating": 0.0
  },
  "pricing": {
    "model": "string",
    "price_usd": 0.0,
    "trial_available": true
  },
  "quality_badge": "verified|community|unreviewed",
  "compatibility": {
    "min_platform_version": "string",
    "required_dependencies": ["string"]
  }
}
```

Purchase confirmation:
```json
{
  "purchase_id": "uuid",
  "buyer_tenant_id": "string",
  "listing_id": "uuid",
  "agent_id": "string",
  "version": "string",
  "license_key": "uuid",
  "license_type": "string",
  "license_expires": "ISO8601|null",
  "revenue_split": {
    "total_usd": 0.0,
    "platform_share_usd": 0.0,
    "publisher_share_usd": 0.0
  },
  "deployment_instructions": {}
}
```

## Decision Logic

Publishing pipeline:
```
ON publish_request(request):
  # Step 1: Quality gate
  verification_result = deployment_verification_agent.verify_agent(request.agent_package)
  IF NOT verification_result.passed:
    REJECT f"Agent failed quality verification: {verification_result.failures}"

  # Step 2: Ethical review
  ethical_review = ethical_override_agent.review_agent_spec(request.agent_package)
  IF ethical_review.verdict != "passed":
    REJECT f"Agent failed ethical review: {ethical_review.reason}"

  # Step 3: Dependency check
  FOR each dep IN request.agent_package.dependencies:
    IF NOT is_available_in_marketplace(dep) AND NOT is_platform_core(dep):
      REJECT f"Dependency '{dep}' not available — must be published first or included in package"

  # Step 4: Pricing validation
  IF request.listing_config.pricing_model != "free":
    pricing_review = economic_guardrail_agent.review_pricing({
      product: request.agent_package.name,
      proposed_price: request.listing_config.price_usd,
      cost_basis: estimate_agent_operating_cost(request.agent_package)
    })
    IF pricing_review.verdict == "blocked":
      REJECT f"Pricing blocked: {pricing_review.reason}"

  # Step 5: Revenue share calculation
  platform_share = max(0.15, 1.0 - request.listing_config.revenue_share_pct)
  publisher_share = 1.0 - platform_share
  # Platform minimum: 15%
  # Publisher maximum: 85%

  # Step 6: Create listing
  listing = create_listing(request, platform_share, publisher_share)
  listing.quality_badge = "verified" IF verification_result.score > 0.9 ELSE "community"
  marketplace_store.upsert(listing)
```

Search and discovery:
```
ON search_request(request):
  # Multi-criteria search
  results = marketplace_store.search(
    capability_tags=request.query.capability_tags,
    domain=request.query.domain,
    min_accuracy=request.query.min_accuracy,
    max_price=request.query.max_price_usd,
    pricing_model=request.query.pricing_model,
    status="active"
  )

  # Sort
  IF request.query.sort_by == "relevance":
    results.sort(key=lambda r: compute_relevance(r, request.query))
  ELIF request.query.sort_by == "accuracy":
    results.sort(key=lambda r: r.performance.accuracy, reverse=true)
  ELIF request.query.sort_by == "price":
    results.sort(key=lambda r: r.pricing.price_usd)
  ELIF request.query.sort_by == "popularity":
    results.sort(key=lambda r: r.performance.total_deployments, reverse=true)

  # Filter buyer-compatibility
  buyer_tier = multi_tenant_orchestrator.get_tenant_tier(request.buyer_tenant_id)
  results = [r for r in results if is_compatible(r, buyer_tier)]

  RETURN results
```

Purchase and deployment:
```
ON purchase_request(request):
  listing = marketplace_store.get(request.listing_id)
  buyer = multi_tenant_orchestrator.get_tenant(request.buyer_tenant_id)

  # Capability check: can this tenant run this agent?
  IF NOT capability_limiter_agent.check_capability(buyer, listing.capabilities):
    REJECT "Tenant tier insufficient for this agent's capabilities"

  # Payment processing
  charge_result = process_payment(buyer, listing.pricing)
  IF NOT charge_result.success:
    REJECT f"Payment failed: {charge_result.error}"

  # License generation
  license_key = generate_license(
    buyer_tenant_id=request.buyer_tenant_id,
    agent_id=listing.agent_id,
    version=listing.version,
    license_type=listing.pricing.model,
    expires=calculate_expiry(listing.pricing)
  )

  # Revenue distribution
  distribute_revenue(
    total=listing.pricing.price_usd,
    platform_pct=listing.platform_share,
    publisher_id=listing.publisher.publisher_id
  )

  # Deploy into buyer's tenant
  deployment = deploy_agent_to_tenant(
    agent_package=listing.agent_package,
    tenant_id=request.buyer_tenant_id,
    license_key=license_key
  )

  RETURN {purchase_id: generate_id(), license_key: license_key, deployment: deployment}
```

## Invocation Rules
- On-demand — triggered by marketplace interactions
- Layer position 5 — Scaling layer
- Publishing requires GovernanceGate approval for agents with "influence" or "monetization" capabilities
- Purchases are processed synchronously — agent is available immediately after purchase
- Revenue distribution processes within 24 hours of purchase

## Collaboration
Works with:
- MultiTenantOrchestrator (tenant tier validation, deployment target)
- APIProductizationAgent (marketplace agents can be exposed as API products)
- EconomicGuardrailAgent (pricing validation for all listings)
- EthicalOverrideAgent (ethical review of all published agents)
- SwarmEvolutionAgent (high-performing marketplace agents may be promoted into core swarm)
- DeploymentVerificationAgent (quality gate for publishing)
- SystemHealthAgent (marketplace availability monitoring)

## Constraints
- Publisher minimum revenue share: 50% (platform maximum: 50%)
- Platform minimum revenue share: 15% (publisher maximum: 85%)
- Negotiable range: publisher gets 50-85%, platform gets 15-50%
- All agents must pass quality verification before listing — no exceptions
- Ethical review is mandatory for all publish operations
- License keys are tenant-scoped — cannot be shared across tenants
- Agent packages are read-only once deployed — buyers cannot modify published agent logic
- Refund policy: within 48 hours if agent fails to meet advertised performance metrics
- Delisted agents remain functional for existing license holders until license expiry
