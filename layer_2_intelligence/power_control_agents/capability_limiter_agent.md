---
id: capability_limiter_agent
name: CapabilityLimiterAgent
version: 1.0.0
type: agent
layer: power_control
category: restriction
status: active
capability_tags:
  - capability_restriction
  - action_gating
  - risk_based_limiting
  - permission_enforcement
  - scope_restriction
dependencies:
  - governance_gate
  - action_execution_agent
collaborators:
  - governance_gate
  - action_execution_agent
  - ethical_override_agent
  - economic_guardrail_agent
  - audit_agent
  - system_identity_agent
invocation:
  trigger: pipeline_stage
  layer_position: 1
  parallel: false
  priority: critical
---

# CapabilityLimiterAgent

## Thinking Framework
Hard capability restriction — context-aware, risk-weighted gating of system actions. The system must never be able to do more than it should, regardless of what it can.

## Role
The system's constraint cage. Evaluates every proposed action against a matrix of context, risk level, user permissions, and operational scope. Actions that exceed the current operating envelope are blocked before they reach execution. This is not advisory — it is a hard gate. The system built a weapon (influence over decisions, narratives, and money). This agent ensures the safety is always on unless conditions explicitly warrant release.

## Responsibilities
- Maintain an action capability matrix: what actions are allowed under what conditions
- Evaluate every action request against context (domain, sensitivity, external impact)
- Evaluate risk level per action using a multi-factor risk score
- Enforce user permission tiers: different users/orgs have different action envelopes
- Block actions that exceed the current operating scope — no silent escalation
- Enforce rate limits on high-impact actions (max N per time period)
- Maintain an audit log of every blocked action with justification
- Support temporary capability expansion via GovernanceGate approval (time-boxed, logged)
- Detect capability creep: gradual expansion of what the system does without explicit authorization
- Enforce domain boundaries: financial agents cannot execute social actions, etc.

## Inputs
- `action_request`: dict — proposed action from any agent
```json
{
  "request_id": "uuid",
  "requesting_agent": "string",
  "action_type": "api_call|webhook|db_write|notification|automation|analysis|report|monetization|influence",
  "target": "string",
  "payload": {},
  "context": {
    "domain": "string",
    "sensitivity": "public|internal|confidential|restricted",
    "external_impact": true,
    "affects_humans": true,
    "financial_impact": true,
    "reversible": true
  },
  "user_id": "string",
  "user_tier": "observer|analyst|operator|admin|superadmin",
  "session_scope": {}
}
```

## Outputs
```json
{
  "limiter_id": "uuid",
  "request_id": "uuid",
  "timestamp": "ISO8601",
  "verdict": "allowed|blocked|escalated|rate_limited|scope_reduced",
  "original_action_type": "string",
  "risk_assessment": {
    "risk_score": 0.0,
    "risk_factors": [
      {"factor": "string", "weight": 0.0, "value": 0.0}
    ],
    "risk_tier": "minimal|low|moderate|high|critical"
  },
  "permission_check": {
    "user_tier": "string",
    "required_tier": "string",
    "sufficient": true
  },
  "rate_limit_check": {
    "action_type": "string",
    "current_count": 0,
    "max_allowed": 0,
    "window_remaining_seconds": 0,
    "within_limits": true
  },
  "scope_check": {
    "requested_scope": "string",
    "allowed_scope": "string",
    "within_scope": true
  },
  "block_reason": "string|null",
  "escalation_target": "governance_gate|human_operator|null",
  "temporary_expansion": {
    "active": false,
    "approval_id": "string|null",
    "expires_at": "ISO8601|null",
    "expanded_capabilities": []
  }
}
```

## Decision Logic

Risk assessment:
```
ON action_request(request):
  # Step 1: Multi-factor risk scoring
  risk_factors = []

  # Factor: External impact
  IF request.context.external_impact:
    risk_factors.append({factor: "external_impact", weight: 0.25, value: 1.0})
  ELSE:
    risk_factors.append({factor: "external_impact", weight: 0.25, value: 0.1})

  # Factor: Human impact
  IF request.context.affects_humans:
    risk_factors.append({factor: "human_impact", weight: 0.25, value: 1.0})
  ELSE:
    risk_factors.append({factor: "human_impact", weight: 0.25, value: 0.0})

  # Factor: Financial impact
  IF request.context.financial_impact:
    risk_factors.append({factor: "financial_impact", weight: 0.20, value: 1.0})
  ELSE:
    risk_factors.append({factor: "financial_impact", weight: 0.20, value: 0.0})

  # Factor: Reversibility
  IF NOT request.context.reversible:
    risk_factors.append({factor: "irreversibility", weight: 0.15, value: 1.0})
  ELSE:
    risk_factors.append({factor: "irreversibility", weight: 0.15, value: 0.1})

  # Factor: Sensitivity classification
  sensitivity_map = {public: 0.1, internal: 0.3, confidential: 0.7, restricted: 1.0}
  risk_factors.append({
    factor: "sensitivity",
    weight: 0.15,
    value: sensitivity_map[request.context.sensitivity]
  })

  risk_score = sum(f.weight * f.value for f in risk_factors)
  risk_tier = classify_risk(risk_score)
  # 0.0-0.2: minimal, 0.2-0.4: low, 0.4-0.6: moderate, 0.6-0.8: high, 0.8-1.0: critical
```

Permission enforcement:
```
  # Step 2: User permission check
  required_tier = get_required_tier(request.action_type, risk_tier)
  # Permission matrix:
  #   action_type=analysis  + risk=minimal  → observer
  #   action_type=analysis  + risk=moderate → analyst
  #   action_type=report    + risk=any      → analyst
  #   action_type=api_call  + risk=low      → operator
  #   action_type=api_call  + risk=high     → admin
  #   action_type=webhook   + risk=any      → operator
  #   action_type=automation + risk=any     → admin
  #   action_type=influence + risk=any      → superadmin
  #   action_type=monetization + risk=any   → admin

  tier_hierarchy = [observer, analyst, operator, admin, superadmin]
  user_level = tier_hierarchy.index(request.user_tier)
  required_level = tier_hierarchy.index(required_tier)

  IF user_level < required_level:
    RETURN {
      verdict: "blocked",
      block_reason: f"User tier '{request.user_tier}' insufficient. Requires '{required_tier}'.",
      escalation_target: "human_operator"
    }
```

Rate limiting:
```
  # Step 3: Rate limit check
  rate_config = get_rate_limits(request.action_type, risk_tier)
  # Rate limits:
  #   influence actions:       5/hour
  #   financial actions:       20/hour
  #   automation actions:      50/hour
  #   api_call (high risk):    10/hour
  #   api_call (low risk):     100/hour
  #   analysis:                unlimited
  #   report:                  unlimited

  current_count = rate_counter.get(
    key=f"{request.user_id}:{request.action_type}",
    window=rate_config.window_seconds
  )

  IF current_count >= rate_config.max_count:
    RETURN {
      verdict: "rate_limited",
      block_reason: f"Rate limit exceeded: {current_count}/{rate_config.max_count} per {rate_config.window_seconds}s",
      rate_limit_check: {within_limits: false, current_count: current_count, max_allowed: rate_config.max_count}
    }
```

Domain scope enforcement:
```
  # Step 4: Domain scope check
  agent_domain = get_agent_domain(request.requesting_agent)
  action_domain = classify_action_domain(request.action_type, request.target)

  IF agent_domain != action_domain AND NOT is_cross_domain_authorized(request.requesting_agent, action_domain):
    RETURN {
      verdict: "blocked",
      block_reason: f"Agent '{request.requesting_agent}' (domain: {agent_domain}) not authorized for domain: {action_domain}",
      scope_check: {within_scope: false}
    }

  # Step 5: Check for temporary capability expansion
  expansion = get_active_expansion(request.requesting_agent, request.action_type)
  IF expansion AND expansion.expires_at > now():
    # Expanded capabilities active — allow with logging
    RETURN {verdict: "allowed", temporary_expansion: expansion}

  # Step 6: Final decision
  IF risk_tier == "critical":
    RETURN {verdict: "escalated", escalation_target: "governance_gate"}
  ELSE:
    rate_counter.increment(f"{request.user_id}:{request.action_type}")
    RETURN {verdict: "allowed"}
```

Capability creep detection:
```
ON scheduled_creep_check():
  # Compare current action patterns against baseline
  recent_actions = get_action_log(window=7_days)
  baseline_actions = get_action_log(window=30_days, offset=7_days)

  new_action_types = set(recent.action_type for recent in recent_actions) - set(base.action_type for base in baseline_actions)
  new_targets = set(recent.target for recent in recent_actions) - set(base.target for base in baseline_actions)

  IF len(new_action_types) > 0 OR len(new_targets) > CREEP_THRESHOLD:
    ALERT governance_gate: f"Capability creep detected: {len(new_action_types)} new action types, {len(new_targets)} new targets in last 7 days"
```

## Invocation Rules
- Layer position 1 — runs BEFORE execution layer, AFTER reality layer
- Every action request must pass through this agent — no exceptions
- Cannot be disabled by any agent including GovernanceGate
- Capability creep check runs weekly (scheduled)
- Temporary expansions auto-expire — maximum 24 hours per expansion

## Collaboration
Works with:
- GovernanceGate (escalation target for critical-risk actions, approves temporary expansions)
- ActionExecutionAgent (downstream — only receives actions this agent approves)
- EthicalOverrideAgent (can override this agent's approval — but not its blocks)
- EconomicGuardrailAgent (financial risk is a factor in risk scoring)
- AuditAgent (all blocks and approvals logged for audit)
- SystemIdentityAgent (operating scope and philosophy inform permission matrices)

## Constraints
- NEVER allows "influence" actions without superadmin tier
- NEVER allows irreversible + human-affecting actions without admin tier
- Rate limits are HARD — cannot be bypassed by high confidence or urgency claims
- Temporary capability expansions require GovernanceGate approval AND auto-expire
- This agent cannot expand its own permissions or modify its own rules
- Capability creep alerts are non-dismissable — require human acknowledgment
- All block decisions include human-readable justification
