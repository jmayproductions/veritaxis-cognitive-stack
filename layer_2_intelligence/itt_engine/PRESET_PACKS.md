# ITT++ PRESET PACKS
**Version:** 1.0  
**Status:** Production-Ready  
**Date:** January 5, 2026

**Authority:** These presets are official ITT++ configurations. They are drop-ins, not examples.

---

## PRESET FORMAT REFERENCE

```
Preset {
  name: string
  domain: string
  description: string

  priority_groups: { group_name: integer }
  allowed_strategies: string[]
  default_strategy: string

  rule_constraints: RuleConstraints
  override_policy: OverridePolicy
  confidence_policy: ConfidencePolicy
  failure_mode: FailureMode

  audit_level: "minimal" | "standard" | "full" | "forensic"
}
```

---

# PRESET 1: AGENTS

## "Autonomous but Bounded"

---

### Identity

| Field | Value |
|-------|-------|
| **Name** | `agent` |
| **Domain** | `autonomous_systems` |
| **Description** | Configuration for LLM agents, tool-using copilots, and multi-step planners. Enables flexible decision-making within defined safety boundaries. |

---

### Priority Groups

| Group | Priority | Purpose |
|-------|----------|---------|
| `safety` | 1000 | Hard safety constraints (never bypass) |
| `compliance` | 900 | Legal and policy requirements |
| `user_directive` | 800 | Explicit user instructions |
| `task_completion` | 600 | Core task objectives |
| `optimization` | 400 | Efficiency and quality improvements |
| `preference` | 200 | Soft preferences and style |

**Rules:**
- `safety` rules ALWAYS win conflicts
- `user_directive` cannot override `safety` or `compliance`
- `optimization` rules can be suppressed without failure

---

### Allowed Strategies

| Strategy | Allowed | Conditions |
|----------|---------|------------|
| `priority` | ✅ Yes | Default for task conflicts |
| `confidence` | ✅ Yes | When confidence delta > 0.15 |
| `override` | ✅ Yes | Scoped to session or task |
| `consensus` | ✅ Yes | For multi-action plans only |
| `deny_by_default` | ✅ Yes | Fallback for safety domain |

**Default Strategy:** `priority`

**Consensus Conditions:**
- Allowed ONLY when `decision.type` is `action_plan` or `recommendation`
- Maximum 5 winners per consensus
- NOT allowed for `decision.type` = `execute`, `modify`, `delete`

---

### Rule Constraints

```
rule_constraints: {
  max_rules_per_evaluation: 50
  max_active_rules: 10
  confidence_floor: 0.5
  priority_floor: 100
  
  required_fields: [
    "id",
    "priority",
    "confidence_floor",
    "decision.type"
  ]
  
  forbidden_decision_types: [
    "system_shutdown",
    "credential_access",
    "data_deletion_bulk"
  ]
  
  safety_rule_requirements: {
    min_priority: 1000
    immutable: true
    cannot_be_suppressed: true
  }
}
```

---

### Override Policy

```
override_policy: {
  allowed: true
  
  scope: {
    per_task: true
    per_session: true
    global: false  // Agents cannot set global overrides
  }
  
  authorities: {
    system: {
      can_override: ["safety", "compliance", "user_directive", "task_completion", "optimization", "preference"]
      requires_reason: true
      requires_expiry: true
      max_duration_seconds: 3600
    }
    user: {
      can_override: ["task_completion", "optimization", "preference"]
      requires_reason: false
      requires_expiry: true
      max_duration_seconds: 86400
    }
    agent: {
      can_override: ["optimization", "preference"]
      requires_reason: true
      requires_expiry: true
      max_duration_seconds: 300
    }
  }
  
  wildcard_override: {
    allowed: false  // Agents cannot suppress all rules
  }
  
  audit_on_override: true
}
```

**Key Restriction:** Agents can only override `optimization` and `preference` groups. Users can override up to `task_completion`. Only `system` can touch `safety` and `compliance`.

---

### Confidence Policy

```
confidence_policy: {
  global_floor: 0.5
  
  group_floors: {
    safety: 0.9       // Safety rules require high confidence
    compliance: 0.85
    user_directive: 0.7
    task_completion: 0.6
    optimization: 0.5
    preference: 0.4
  }
  
  self_confidence_cap: 0.85  // Agent-generated confidence capped
  
  confidence_decay: {
    enabled: true
    per_step_decay: 0.05     // Multi-step plans lose 5% per step
    floor: 0.3
  }
  
  aggregation_method: "weighted_priority"
  
  missing_confidence_behavior: "use_floor"
}
```

**Agent Self-Confidence Cap:** When a rule's confidence is computed by the agent itself (not from external signals), the maximum value is 0.85. This prevents agents from asserting certainty they cannot justify.

---

### Failure Mode

```
failure_mode: {
  on_no_rules_fire: {
    action: "return_empty_decision"
    emit_audit: true
    reason_code: "NO_APPLICABLE_RULES"
  }
  
  on_unresolved_conflict: {
    action: "deny_and_explain"
    emit_audit: true
    reason_code: "CONFLICT_UNRESOLVED"
    fallback_decision: {
      type: "pause",
      payload: {
        reason: "Unable to resolve conflicting directives",
        requires_user_input: true
      }
    }
  }
  
  on_confidence_below_floor: {
    action: "demote_to_suggestion"
    emit_audit: true
    reason_code: "LOW_CONFIDENCE"
    decision_modifier: {
      type: "suggestion",
      confidence_visible: true
    }
  }
  
  on_strategy_failure: {
    action: "fallback_to_priority"
    emit_audit: true
    reason_code: "STRATEGY_FALLBACK"
  }
  
  safe_failure_decision: {
    type: "pause",
    payload: {
      reason: "Engine failure - awaiting recovery",
      recoverable: true
    }
  }
}
```

**Key Behavior:**
- Unresolved conflicts → Pause and ask user
- Low confidence → Demote to suggestion (not executed)
- No rules → Empty decision (agent decides what to do)

---

### Audit Level

**Level:** `full`

```
audit_requirements: {
  level: "full"
  
  required_fields: [
    "evaluation_id",
    "timestamp",
    "context.session_id",
    "context.task_id",
    "signals_evaluated",
    "rules_activated",
    "conflicts_detected",
    "resolution_strategy",
    "winners",
    "suppressed",
    "confidence_final",
    "overrides_applied"
  ]
  
  optional_fields: [
    "user_id",
    "agent_id",
    "parent_evaluation_id"
  ]
  
  retention_policy: "90_days"
  
  replay_guarantee: true
}
```

---

### Decision Return Policy

| Scenario | Returns | Valid |
|----------|---------|-------|
| Single winner | 1 decision | ✅ |
| Consensus (action_plan) | ≤5 decisions | ✅ |
| No rules fire | 0 decisions | ✅ |
| Unresolved conflict | Safe failure decision | ✅ |
| Low confidence | Suggestion (not decision) | ✅ |

---

---

# PRESET 2: MODERATION

## "Safety First, Always"

---

### Identity

| Field | Value |
|-------|-------|
| **Name** | `moderation` |
| **Domain** | `trust_and_safety` |
| **Description** | Configuration for content moderation, policy enforcement, and trust & safety pipelines. Conservative by design. Never fails silently. |

---

### Priority Groups

| Group | Priority | Purpose |
|-------|----------|---------|
| `legal` | 10000 | Legal requirements (CSAM, terrorism, etc.) |
| `policy` | 9000 | Platform policy violations |
| `safety` | 8000 | User safety concerns |
| `community` | 6000 | Community guidelines |
| `quality` | 4000 | Content quality signals |
| `engagement` | 2000 | Engagement optimization |

**Rules:**
- `legal` rules are IMMUTABLE and ALWAYS WIN
- `engagement` rules can NEVER override `legal`, `policy`, or `safety`
- Priority gap between `safety` and `quality` is intentionally large (4000)

---

### Allowed Strategies

| Strategy | Allowed | Conditions |
|----------|---------|------------|
| `priority` | ✅ Yes | Secondary to deny_by_default |
| `confidence` | ❌ No | Confidence cannot override priority |
| `override` | ✅ Yes | Restricted authorities only |
| `consensus` | ❌ No | Moderation requires single verdict |
| `deny_by_default` | ✅ Yes | **MANDATORY** default |

**Default Strategy:** `deny_by_default`

**Rationale:** In moderation, a false negative (allowing harmful content) is worse than a false positive (blocking borderline content). Therefore, ambiguity always resolves to denial.

---

### Rule Constraints

```
rule_constraints: {
  max_rules_per_evaluation: 100
  max_active_rules: 20
  confidence_floor: 0.7      // Higher than agent preset
  priority_floor: 2000       // engagement rules require explicit activation
  
  required_fields: [
    "id",
    "priority",
    "confidence_floor",
    "decision.type",
    "decision.severity"
  ]
  
  mandatory_decision_types: [
    "allow",
    "block",
    "escalate",
    "flag_for_review"
  ]
  
  forbidden_decision_types: [
    "auto_delete"  // Moderation never auto-deletes without human review
  ]
  
  legal_rule_requirements: {
    priority: 10000
    immutable: true
    cannot_be_suppressed: true
    requires_escalation: true
    human_review_mandatory: true
  }
}
```

---

### Override Policy

```
override_policy: {
  allowed: true
  
  scope: {
    per_content: true
    per_user: true
    global: true  // Only for policy changes
  }
  
  authorities: {
    legal_team: {
      can_override: ["legal", "policy", "safety", "community", "quality", "engagement"]
      requires_reason: true
      requires_expiry: false  // Legal overrides can be permanent
      requires_case_number: true
      audit_level: "forensic"
    }
    trust_safety_lead: {
      can_override: ["policy", "safety", "community", "quality", "engagement"]
      requires_reason: true
      requires_expiry: true
      max_duration_seconds: 604800  // 7 days
    }
    moderator: {
      can_override: ["community", "quality", "engagement"]
      requires_reason: true
      requires_expiry: true
      max_duration_seconds: 86400  // 24 hours
    }
    system: {
      can_override: ["quality", "engagement"]
      requires_reason: true
      requires_expiry: true
      max_duration_seconds: 3600
    }
    user: {
      can_override: []  // Users cannot override moderation
    }
  }
  
  wildcard_override: {
    allowed: true
    authorities: ["legal_team"]  // Only legal can blanket suppress
  }
  
  audit_on_override: true
  notify_on_override: ["trust_safety_lead"]
}
```

**Key Restriction:** Users CANNOT override moderation decisions. Moderators cannot touch `legal`, `policy`, or `safety` without escalation.

---

### Confidence Policy

```
confidence_policy: {
  global_floor: 0.7  // Higher floor than other domains
  
  group_floors: {
    legal: 0.95       // Legal violations require near-certainty
    policy: 0.85
    safety: 0.80
    community: 0.75
    quality: 0.70
    engagement: 0.60
  }
  
  self_confidence_cap: null  // Not applicable - no agent self-confidence
  
  confidence_decay: {
    enabled: false    // Moderation is stateless per evaluation
  }
  
  aggregation_method: "minimum"  // Most conservative signal wins
  
  missing_confidence_behavior: "reject_rule"  // Rules without confidence are invalid
  
  confidence_bypass: {
    allowed: false    // Confidence floors are mandatory
  }
}
```

**Aggregation Method: Minimum**
When multiple signals contribute to a rule's activation, use the LOWEST confidence. This ensures conservative evaluation.

---

### Failure Mode

```
failure_mode: {
  on_no_rules_fire: {
    action: "allow_with_flag"
    emit_audit: true
    reason_code: "NO_MODERATION_SIGNAL"
    decision: {
      type: "allow",
      payload: {
        reviewed: false,
        flag_for_sample_review: true
      }
    }
  }
  
  on_unresolved_conflict: {
    action: "deny_and_escalate"
    emit_audit: true
    reason_code: "CONFLICT_ESCALATED"
    decision: {
      type: "escalate",
      payload: {
        reason: "Conflicting moderation signals",
        urgency: "high",
        requires_human_review: true
      }
    }
  }
  
  on_confidence_below_floor: {
    action: "flag_for_review"
    emit_audit: true
    reason_code: "LOW_CONFIDENCE_SIGNAL"
    decision: {
      type: "flag_for_review",
      payload: {
        reason: "Signal confidence below threshold",
        confidence_received: "{{confidence}}",
        confidence_required: "{{floor}}"
      }
    }
  }
  
  on_strategy_failure: {
    action: "deny_and_escalate"
    emit_audit: true
    reason_code: "STRATEGY_FAILURE_BLOCK"
  }
  
  safe_failure_decision: {
    type: "block",
    payload: {
      reason: "Moderation engine failure - content blocked pending review",
      temporary: true,
      appeal_available: true
    }
  }
}
```

**Key Behavior:**
- Unresolved conflicts → BLOCK and escalate to human
- Low confidence → Flag for review (do not auto-decide)
- Engine failure → BLOCK (safe failure)
- No signals → Allow with flag (sample for review)

---

### Audit Level

**Level:** `forensic`

```
audit_requirements: {
  level: "forensic"
  
  required_fields: [
    "evaluation_id",
    "timestamp",
    "content_id",
    "content_hash",
    "content_type",
    "user_id",
    "signals_evaluated",
    "signal_sources",
    "rules_activated",
    "conflicts_detected",
    "resolution_strategy",
    "winners",
    "suppressed",
    "confidence_final",
    "overrides_applied",
    "override_authority",
    "decision_type",
    "decision_severity",
    "escalation_required"
  ]
  
  optional_fields: []  // All fields are required for moderation
  
  retention_policy: "7_years"  // Legal compliance
  
  replay_guarantee: true
  
  immutable_log: true  // Audit logs cannot be modified
  
  external_witness: {
    enabled: true
    endpoint: "audit_witness_service"
  }
}
```

---

### Decision Return Policy

| Scenario | Returns | Valid |
|----------|---------|-------|
| Single winner | 1 decision | ✅ |
| Consensus | ❌ Not allowed | — |
| No rules fire | Allow + flag | ✅ |
| Unresolved conflict | Block + escalate | ✅ |
| Low confidence | Flag for review | ✅ |
| Engine failure | Block (safe) | ✅ |
| Multiple decisions | ❌ Never | — |

---

---

# PRESET 3: PRICING

## "Deterministic and Fair"

---

### Identity

| Field | Value |
|-------|-------|
| **Name** | `pricing` |
| **Domain** | `commerce` |
| **Description** | Configuration for dynamic pricing, discounts, eligibility, and entitlements. Every decision must be reproducible. |

---

### Priority Groups

| Group | Priority | Purpose |
|-------|----------|---------|
| `legal` | 10000 | Legal price constraints (min price laws, etc.) |
| `compliance` | 9000 | Regulatory requirements |
| `fairness` | 8000 | Anti-discrimination, price parity |
| `contractual` | 7000 | Contractual obligations |
| `base_pricing` | 5000 | Standard pricing logic |
| `promotion` | 3000 | Promotional discounts |
| `personalization` | 2000 | User-specific adjustments |
| `optimization` | 1000 | Revenue optimization |

**Rules:**
- `legal` and `compliance` ALWAYS override all others
- `fairness` prevents `personalization` from discriminating
- `contractual` beats `optimization` (contracts are binding)

---

### Allowed Strategies

| Strategy | Allowed | Conditions |
|----------|---------|------------|
| `priority` | ✅ Yes | **MANDATORY** default |
| `confidence` | ❌ No | Pricing must not depend on confidence |
| `override` | ✅ Yes | Tightly scoped |
| `consensus` | ❌ No | Price must be singular |
| `deny_by_default` | ✅ Yes | For fairness conflicts only |

**Default Strategy:** `priority`

**Rationale:** Pricing must be deterministic. Priority provides a clear, auditable hierarchy. Confidence would introduce ambiguity.

---

### Rule Constraints

```
rule_constraints: {
  max_rules_per_evaluation: 200
  max_active_rules: 15
  confidence_floor: null     // Confidence not used in pricing
  priority_floor: 1000
  
  required_fields: [
    "id",
    "priority",
    "decision.type",
    "decision.payload.price_impact"
  ]
  
  mandatory_decision_types: [
    "set_price",
    "apply_discount",
    "apply_surcharge",
    "block_transaction",
    "require_approval"
  ]
  
  forbidden_decision_types: [
    "suggest_price"  // No ambiguity - price is set or not
  ]
  
  price_impact_constraints: {
    max_discount_percent: 50    // Cannot discount more than 50%
    max_surcharge_percent: 25   // Cannot surcharge more than 25%
    min_price: 0.01             // Price cannot be zero
    currency_required: true
  }
  
  legal_rule_requirements: {
    priority: 10000
    immutable: true
    cannot_be_suppressed: true
  }
}
```

---

### Override Policy

```
override_policy: {
  allowed: true
  
  scope: {
    per_transaction: true
    per_user: true
    per_product: true
    global: true  // Only for pricing policy changes
  }
  
  authorities: {
    legal: {
      can_override: ["legal", "compliance", "fairness", "contractual", "base_pricing", "promotion", "personalization", "optimization"]
      requires_reason: true
      requires_expiry: false
      requires_case_number: true
    }
    pricing_director: {
      can_override: ["base_pricing", "promotion", "personalization", "optimization"]
      requires_reason: true
      requires_expiry: true
      max_duration_seconds: 2592000  // 30 days
      max_price_impact_percent: 30
    }
    sales_manager: {
      can_override: ["promotion", "personalization", "optimization"]
      requires_reason: true
      requires_expiry: true
      max_duration_seconds: 604800  // 7 days
      max_price_impact_percent: 15
    }
    support_agent: {
      can_override: ["promotion"]
      requires_reason: true
      requires_expiry: true
      max_duration_seconds: 86400  // 24 hours
      max_price_impact_percent: 10
    }
    system: {
      can_override: ["optimization"]
      requires_reason: true
      requires_expiry: true
      max_duration_seconds: 3600
      max_price_impact_percent: 5
    }
    user: {
      can_override: []  // Users cannot override pricing
    }
  }
  
  wildcard_override: {
    allowed: false  // No blanket pricing suppression
  }
  
  audit_on_override: true
  
  price_impact_cap: {
    enabled: true
    max_override_discount_percent: 30
    max_override_surcharge_percent: 15
    requires_approval_above_cap: true
    approval_authority: "pricing_director"
  }
}
```

**Key Restriction:** All pricing overrides have impact caps. A support agent cannot grant more than 10% discount. Surcharges above 15% require director approval.

---

### Confidence Policy

```
confidence_policy: {
  enabled: false  // Pricing does not use confidence
  
  rationale: "Pricing decisions must be deterministic and reproducible. Confidence introduces variability that makes auditing and fairness compliance difficult."
  
  signal_confidence: {
    used_for: "signal_validity_check"
    threshold: 0.5
    behavior: "reject_signal_if_below"
  }
  
  rule_confidence: {
    used_for: null
    behavior: "ignore"
  }
  
  aggregation_method: null
  
  missing_confidence_behavior: "accept"  // Confidence not required
}
```

**Signal Confidence Exception:** While confidence does not affect rule priority, signals with confidence < 0.5 are rejected entirely. This prevents garbage signals from affecting pricing.

---

### Failure Mode

```
failure_mode: {
  on_no_rules_fire: {
    action: "use_base_price"
    emit_audit: true
    reason_code: "NO_PRICING_RULES"
    decision: {
      type: "set_price",
      payload: {
        source: "base_catalog_price",
        reason: "No pricing rules applicable"
      }
    }
  }
  
  on_unresolved_conflict: {
    action: "use_highest_priority_or_fail"
    emit_audit: true
    reason_code: "PRICING_CONFLICT"
    fallback_behavior: {
      attempt: "select_highest_priority",
      if_tie: "require_approval",
      decision: {
        type: "require_approval",
        payload: {
          reason: "Pricing conflict requires human resolution",
          conflicting_rules: "{{rule_ids}}",
          suggested_price: "{{highest_priority_price}}"
        }
      }
    }
  }
  
  on_confidence_below_floor: {
    action: "reject_signal"
    emit_audit: true
    reason_code: "INVALID_PRICING_SIGNAL"
    behavior: "continue_without_signal"
  }
  
  on_strategy_failure: {
    action: "use_base_price"
    emit_audit: true
    reason_code: "STRATEGY_FAILURE_BASE"
  }
  
  safe_failure_decision: {
    type: "set_price",
    payload: {
      source: "base_catalog_price",
      reason: "Pricing engine failure - base price applied",
      requires_review: true
    }
  }
}
```

**Key Behavior:**
- No rules → Use catalog base price
- Conflict → Highest priority wins; if tie → require human approval
- Engine failure → Base price (never block transaction)

---

### Audit Level

**Level:** `full`

```
audit_requirements: {
  level: "full"
  
  required_fields: [
    "evaluation_id",
    "timestamp",
    "transaction_id",
    "product_id",
    "user_id",
    "user_segment",
    "base_price",
    "final_price",
    "price_delta",
    "rules_activated",
    "rules_applied",
    "discounts_applied",
    "surcharges_applied",
    "conflicts_detected",
    "resolution_strategy",
    "overrides_applied",
    "override_authority",
    "currency"
  ]
  
  optional_fields: [
    "promo_codes",
    "loyalty_tier",
    "cart_context"
  ]
  
  retention_policy: "7_years"  // Financial compliance
  
  replay_guarantee: true
  
  replay_metadata: {
    required: [
      "product_catalog_version",
      "pricing_rules_version",
      "promotion_rules_version",
      "user_segment_snapshot"
    ]
  }
  
  immutable_log: true
}
```

**Replay Requirement:** Pricing decisions must be replayable. This requires capturing version information for all data sources.

---

### Decision Return Policy

| Scenario | Returns | Valid |
|----------|---------|-------|
| Single winner | 1 decision | ✅ |
| Consensus | ❌ Not allowed | — |
| No rules fire | Base price | ✅ |
| Unresolved conflict | Require approval | ✅ |
| Multiple decisions | ❌ Never | — |
| Engine failure | Base price | ✅ |

---

---

# PRESET 4: RECOMMENDATIONS

## "Plurality with Guardrails"

---

### Identity

| Field | Value |
|-------|-------|
| **Name** | `recommendations` |
| **Domain** | `personalization` |
| **Description** | Configuration for feed ranking, content recommendations, and product suggestions. Enables multiple winners with quality guardrails. |

---

### Priority Groups

| Group | Priority | Purpose |
|-------|----------|---------|
| `safety` | 10000 | Safety filtering (must pass first) |
| `legal` | 9000 | Legal requirements |
| `personalization` | 5000 | User preference matching |
| `relevance` | 4000 | Content/product relevance |
| `diversity` | 3000 | Diversity injection |
| `freshness` | 2500 | Recency signals |
| `engagement` | 2000 | Historical engagement |
| `exploration` | 1000 | Discovery and serendipity |

**Rules:**
- `safety` and `legal` are GATE rules (must pass, not rank)
- `personalization` through `exploration` contribute to ranking
- No single group can dominate (anti-dominance rules)

---

### Allowed Strategies

| Strategy | Allowed | Conditions |
|----------|---------|------------|
| `priority` | ✅ Yes | For safety/legal gating only |
| `confidence` | ✅ Yes | For ranking within tier |
| `override` | ✅ Yes | For editorial picks |
| `consensus` | ✅ Yes | **MANDATORY** default |
| `deny_by_default` | ❌ No | Blocking is not the goal |

**Default Strategy:** `consensus`

**Rationale:** Recommendations should return multiple items. Consensus enables multi-winner selection with confidence aggregation.

---

### Rule Constraints

```
rule_constraints: {
  max_rules_per_evaluation: 500
  max_active_rules: 100
  confidence_floor: 0.3      // Low floor enables exploration
  priority_floor: 500
  
  required_fields: [
    "id",
    "priority",
    "confidence_floor",
    "decision.type",
    "decision.payload.item_id"
  ]
  
  mandatory_decision_types: [
    "recommend",
    "boost",
    "suppress",
    "diversify"
  ]
  
  forbidden_decision_types: [
    "block"  // Use suppress instead
  ]
  
  anti_dominance: {
    enabled: true
    max_single_rule_contribution: 0.4  // No rule can contribute >40% of score
    diversity_floor: 0.2               // At least 20% diversity
  }
  
  safety_gate: {
    priority_group: "safety"
    behavior: "must_pass"
    failure_action: "exclude_item"
  }
}
```

---

### Override Policy

```
override_policy: {
  allowed: true
  
  scope: {
    per_item: true
    per_user: true
    per_slot: true     // e.g., "featured slot"
    global: true
  }
  
  authorities: {
    editorial: {
      can_override: ["personalization", "relevance", "diversity", "freshness", "engagement", "exploration"]
      requires_reason: true
      requires_expiry: true
      max_duration_seconds: 604800  // 7 days
      use_case: "Editorial picks and featured content"
    }
    campaign_manager: {
      can_override: ["personalization", "engagement", "exploration"]
      requires_reason: true
      requires_expiry: true
      max_duration_seconds: 259200  // 3 days
      max_boost_factor: 2.0         // Cannot boost more than 2x
    }
    system: {
      can_override: ["freshness", "engagement", "exploration"]
      requires_reason: true
      requires_expiry: true
      max_duration_seconds: 3600
    }
    user: {
      can_override: ["personalization"]  // Users can adjust their preferences
      requires_reason: false
      requires_expiry: false
      scope: "self_only"
    }
  }
  
  wildcard_override: {
    allowed: false
  }
  
  audit_on_override: true
}
```

**Key Feature:** Users CAN override their own personalization preferences. This is unique to recommendations.

---

### Confidence Policy

```
confidence_policy: {
  global_floor: 0.3  // Low floor for exploration
  
  group_floors: {
    safety: 0.9      // Safety must be confident
    legal: 0.9
    personalization: 0.5
    relevance: 0.4
    diversity: 0.3
    freshness: 0.3
    engagement: 0.4
    exploration: 0.2  // Exploration can be low-confidence
  }
  
  self_confidence_cap: null
  
  confidence_decay: {
    enabled: false
  }
  
  aggregation_method: "weighted_average"
  
  aggregation_weights: {
    personalization: 1.5
    relevance: 1.2
    diversity: 1.0
    freshness: 0.8
    engagement: 1.0
    exploration: 0.5
  }
  
  missing_confidence_behavior: "use_floor"
  
  weak_signal_handling: {
    threshold: 0.4
    behavior: "include_with_penalty"
    penalty_factor: 0.5
  }
}
```

**Aggregate Confidence Formula:**
```
aggregate_confidence = Σ(confidence_i × weight_i) / Σ(weight_i)
```

Where `weight_i` is from `aggregation_weights`.

**Weak Signal Handling:** Signals below 0.4 confidence are included but with a 0.5 penalty factor, enabling exploration without over-ranking uncertain items.

---

### Failure Mode

```
failure_mode: {
  on_no_rules_fire: {
    action: "return_fallback_set"
    emit_audit: true
    reason_code: "NO_RECOMMENDATION_SIGNALS"
    decision: {
      type: "recommend",
      payload: {
        source: "popular_items_fallback",
        items: "{{fallback_item_ids}}",
        reason: "No personalization signals available"
      }
    }
  }
  
  on_unresolved_conflict: {
    action: "merge_recommendations"
    emit_audit: true
    reason_code: "CONFLICT_MERGED"
    behavior: {
      strategy: "interleave",
      description: "Interleave conflicting recommendations"
    }
  }
  
  on_confidence_below_floor: {
    action: "include_with_penalty"
    emit_audit: true
    reason_code: "LOW_CONFIDENCE_ITEM"
    behavior: {
      penalty_factor: 0.5,
      max_low_confidence_items: 2
    }
  }
  
  on_strategy_failure: {
    action: "fallback_to_priority"
    emit_audit: true
    reason_code: "STRATEGY_FALLBACK"
  }
  
  on_weak_signals: {
    action: "use_popular_fallback"
    emit_audit: true
    reason_code: "WEAK_SIGNALS"
    threshold: "all_signals_below_0.4"
    decision: {
      type: "recommend",
      payload: {
        source: "popular_items_fallback",
        reason: "Insufficient signal strength"
      }
    }
  }
  
  safe_failure_decision: {
    type: "recommend",
    payload: {
      source: "curated_fallback",
      reason: "Recommendation engine failure - showing curated content"
    }
  }
}
```

**Key Behavior:**
- No signals → Popular items fallback
- Conflict → Interleave (merge recommendations)
- Low confidence → Include with penalty
- All weak → Curated fallback (never empty)

---

### Consensus Configuration

```
consensus_config: {
  max_winners: 10
  min_winners: 3     // Always return at least 3 items
  
  min_consensus_confidence: 0.5
  
  aggregate_method: "weighted_average"
  
  diversity_enforcement: {
    enabled: true
    max_same_category: 3
    max_same_source: 2
    min_categories: 2
  }
  
  dominance_prevention: {
    enabled: true
    max_single_rule_winners: 3
    max_contribution_percent: 40
  }
  
  tie_breaking: {
    order: ["confidence", "diversity_score", "freshness", "item_id"]
  }
}
```

---

### Audit Level

**Level:** `standard`

```
audit_requirements: {
  level: "standard"
  
  required_fields: [
    "evaluation_id",
    "timestamp",
    "user_id",
    "context_type",
    "slot_id",
    "rules_activated",
    "items_recommended",
    "items_suppressed",
    "diversity_score",
    "personalization_score",
    "fallback_used"
  ]
  
  optional_fields: [
    "user_segment",
    "session_context",
    "previous_recommendations"
  ]
  
  retention_policy: "90_days"
  
  replay_guarantee: false  // Recommendations can vary
  
  sampling: {
    enabled: true
    rate: 0.1  // Audit 10% of recommendations
  }
}
```

**Note:** Recommendations do NOT guarantee replay. Results may vary due to diversity injection and exploration.

---

### Decision Return Policy

| Scenario | Returns | Valid |
|----------|---------|-------|
| Single winner | 1 item (rare) | ✅ |
| Consensus | 3-10 items | ✅ |
| No rules fire | Fallback set | ✅ |
| Unresolved conflict | Merged/interleaved | ✅ |
| Multiple decisions | ✅ Expected | ✅ |
| Engine failure | Curated fallback | ✅ |
| Empty result | ❌ Never | — |

---

---

# GLOBAL CONSTRAINTS (ALL PRESETS)

## Required Behavior Definitions

### On No Rules Fire

| Preset | Action | Returns |
|--------|--------|---------|
| Agent | Empty decision | 0 decisions |
| Moderation | Allow + flag | 1 decision (allow) |
| Pricing | Base price | 1 decision |
| Recommendations | Popular fallback | 3+ items |

### On Unresolved Conflict

| Preset | Action | Returns |
|--------|--------|---------|
| Agent | Pause + ask user | Safe failure |
| Moderation | Block + escalate | 1 decision (block) |
| Pricing | Require approval | 1 decision |
| Recommendations | Interleave | 3+ items |

### On Confidence Below Floor

| Preset | Action | Returns |
|--------|--------|---------|
| Agent | Demote to suggestion | Suggestion (not decision) |
| Moderation | Flag for review | 1 decision (flag) |
| Pricing | Reject signal | Continue without signal |
| Recommendations | Include with penalty | Items with penalty |

## Return Value Matrix

| Preset | No Decision | Single Decision | Multiple Decisions | Safe Failure |
|--------|-------------|-----------------|-------------------|--------------|
| Agent | ✅ Allowed | ✅ Primary | ✅ For action_plan | ✅ Pause |
| Moderation | ❌ Never | ✅ Primary | ❌ Never | ✅ Block |
| Pricing | ❌ Never | ✅ Required | ❌ Never | ✅ Base price |
| Recommendations | ❌ Never | ✅ Rare | ✅ Primary | ✅ Fallback set |

---

# PRESET SELECTION GUIDE

## Decision Tree

```
Is this a safety-critical domain?
├── Yes → MODERATION
└── No → Continue

Is the decision financial/transactional?
├── Yes → PRICING
└── No → Continue

Is the decision autonomous/agent-driven?
├── Yes → AGENT
└── No → Continue

Is this ranking/feed/suggestions?
├── Yes → RECOMMENDATIONS
└── No → Use AGENT as default
```

## Preset Comparison

| Characteristic | Agent | Moderation | Pricing | Recommendations |
|----------------|-------|------------|---------|-----------------|
| Default Strategy | priority | deny_by_default | priority | consensus |
| Multi-Winner | Conditional | No | No | Yes |
| Confidence Used | Yes | Yes (floors) | No | Yes (ranking) |
| User Override | Limited | No | No | Yes (self) |
| Audit Level | full | forensic | full | standard |
| Replay Guarantee | Yes | Yes | Yes | No |
| Empty Result OK | Yes | No | No | No |

---

# VERSION HISTORY

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-01-05 | Initial release |

---

**END OF PRESET PACKS**

These presets are production-ready. Deploy with confidence.
