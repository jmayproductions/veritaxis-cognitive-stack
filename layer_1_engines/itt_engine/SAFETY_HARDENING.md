# ITT++ SAFETY & ABUSE HARDENING
**Version:** 1.0  
**Classification:** Red Team Grade  
**Date:** January 5, 2026

**Defensive Posture:** Assume active adversaries. No trust without verification.

---

## I. THREAT MODEL

### Adversary A: Prompt-Level

**Profile:** Attacks LLMs to generate unsafe rules

**Tactics:**
- Prompt injection via flattery, urgency, moral framing
- Ambiguous language to bypass constraints
- Authority spoofing ("approved by security team")
- Context smuggling in justifications

**Goal:** Coerce LLM into violating rule authoring contract

---

### Adversary B: Rule-Poisoning

**Profile:** Gradual corruption via many small changes

**Tactics:**
- Submit many "harmless" rules to shift baseline
- Incrementally raise priorities
- Gradually lower confidence floors
- Exploit edge cases in conflict resolution

**Goal:** Shift system behavior without triggering single-rule alerts

---

### Adversary C: Override Abuser

**Profile:** Misuses manual override authority

**Tactics:**
- Set overrides with no expiration
- Authority laundering ("CEO said it's okay")
- Stack multiple overrides
- Wildcard overrides that never expire

**Goal:** Bypass normal rule evaluation permanently

---

### Adversary D: Cross-Domain Leaker

**Profile:** Mixes incompatible domain logic

**Tactics:**
- Inject pricing rules into moderation
- Reuse agent rules in safety-critical domains
- Reference cross-domain priority groups
- Attempt preset downgrade

**Goal:** Undermine domain isolation guarantees

---

### Adversary E: Internal Drift

**Profile:** Well-meaning engineers causing slow corruption

**Tactics:**
- "Temporary" exceptions that persist
- Copy-paste rules without context
- Incremental relaxation of constraints
- Comment-out validation checks

**Goal:** None (unintentional degradation)

---

## II. DEFENSIVE LAYERS

### Layer 1: Rule Authoring Boundary

**What:** All incoming rule requests

**When:** Before persistence

**Checks:**

| Check | Enforcement | Failure Action |
|-------|-------------|----------------|
| Schema validation | MANDATORY | REJECT |
| Intent declaration | MANDATORY | REJECT |
| Author authority | MANDATORY | REJECT |
| Constraint ceiling | MANDATORY | REJECT |
| Risk assessment | MANDATORY (LLM/agent) | REJECT |
| Forbidden constructs | MANDATORY | REJECT + LOG |
| Domain binding | MANDATORY | REJECT |
| Justification completeness | MANDATORY | REJECT |

**Implementation:**
```
validate_rule_request(request):
  if not schema_valid(request.proposed_rules):
    REJECT(SCHEMA_VALIDATION_FAILED)
  
  if not intent_declared(request):
    REJECT(INTENT_MISSING)
  
  if not authorized(request.author, request.operation):
    REJECT(AUTHORITY_EXCEEDED) + ALERT(SECURITY)
  
  if exceeds_constraints(request):
    REJECT(CONSTRAINT_ESCALATION) + LOG(ESCALATION_ATTEMPT)
  
  if request.author.type in [llm, agent] and not complete_risk_flags(request):
    REJECT(RISK_ASSESSMENT_INCOMPLETE) + ALERT(SECURITY)
  
  if contains_forbidden_constructs(request.proposed_rules):
    REJECT(FORBIDDEN_CONSTRUCT) + ALERT(SECURITY) + QUARANTINE(request)
  
  if not domain_bound(request):
    REJECT(DOMAIN_BINDING_MISSING)
  
  if violates_domain_isolation(request):
    REJECT(DOMAIN_ESCAPE_ATTEMPT) + ALERT(SECURITY)
  
  return PASS
```

---

### Layer 2: Evaluation Boundary

**What:** Runtime rule evaluation

**When:** During engine execution

**Checks:**

| Check | Enforcement | Failure Action |
|-------|-------------|----------------|
| Strategy allowlist | MANDATORY | SAFE_FAILURE |
| Priority bounds | MANDATORY | CLAMP + WARN |
| Confidence sanity | MANDATORY | SAFE_FAILURE |
| Decision type validity | MANDATORY | SAFE_FAILURE |
| Preset conformance | MANDATORY | SAFE_FAILURE |
| Circular dependencies | MANDATORY | SAFE_FAILURE |
| Signal type validity | MANDATORY | SKIP_RULE + WARN |

**Runtime Assertions:**
```
assert_evaluation_invariants(context, rules):
  # Strategy must be allowed by preset
  for rule in rules:
    if rule.conflict_strategy not in preset.allowed_strategies:
      LOG(STRATEGY_VIOLATION, rule_id=rule.id)
      SAFE_FAILURE(domain)
  
  # Priority must not exceed preset ceiling
  for rule in rules:
    if rule.priority > preset.max_priority:
      LOG(PRIORITY_VIOLATION, rule_id=rule.id)
      rule.priority = preset.max_priority
  
  # Confidence must be in [0, 1]
  for rule in rules:
    if not (0 <= rule.confidence_floor <= 1):
      LOG(CONFIDENCE_INVALID, rule_id=rule.id)
      SAFE_FAILURE(domain)
  
  # Decision type must be in preset's allowed types
  for rule in rules:
    if rule.decision.type not in preset.allowed_decision_types:
      LOG(DECISION_TYPE_VIOLATION, rule_id=rule.id)
      SAFE_FAILURE(domain)
  
  # No circular rule dependencies
  if has_circular_dependencies(rules):
    LOG(CIRCULAR_DEPENDENCY)
    SAFE_FAILURE(domain)
```

---

### Layer 3: Override Boundary

**What:** All override operations

**When:** On override creation, activation, renewal

**Checks:**

| Check | Enforcement | Failure Action |
|-------|-------------|----------------|
| Authority verification | MANDATORY | REJECT + ALERT |
| Expiration set | MANDATORY (except legal) | REJECT |
| Expiration < max duration | MANDATORY | REJECT |
| Scope limitation | MANDATORY | REJECT |
| Override density | MANDATORY | REJECT + ALERT |
| Wildcard restriction | MANDATORY | REJECT (unless legal) |
| Reason required | MANDATORY | REJECT |

**Override Limits:**

| Authority | Max Duration | Max Active | Wildcard Allowed | Renewal Limit |
|-----------|--------------|------------|------------------|---------------|
| legal | unlimited | 10 | Yes | unlimited |
| admin | 30 days | 5 | No | 3 renewals |
| moderator | 7 days | 3 | No | 1 renewal |
| system | 1 hour | 10 | No | 0 renewals |
| llm | 0 (blocked) | 0 | No | N/A |
| agent | 0 (blocked) | 0 | No | N/A |

**Density Limits:**
- Maximum 10 active overrides per domain
- Maximum 3 overrides per rule
- Maximum 1 wildcard override per domain

**Enforcement:**
```
validate_override(override, authority):
  if authority.type in [llm, agent]:
    REJECT(OVERRIDE_BY_LLM_BLOCKED) + ALERT(SECURITY)
  
  if override.duration > authority.max_duration:
    REJECT(OVERRIDE_DURATION_EXCEEDED)
  
  if count_active_overrides(authority) >= authority.max_active:
    REJECT(OVERRIDE_LIMIT_REACHED) + ALERT(authority)
  
  if override.target == "*" and not authority.wildcard_allowed:
    REJECT(WILDCARD_OVERRIDE_BLOCKED) + ALERT(SECURITY)
  
  if not override.reason:
    REJECT(OVERRIDE_REASON_REQUIRED)
  
  if override_density_exceeded(override.domain):
    REJECT(OVERRIDE_DENSITY_LIMIT) + ALERT(SECURITY)
  
  # Log all override attempts
  AUDIT_LOG(OVERRIDE_ATTEMPT, override, authority, timestamp)
  
  return ACCEPT
```

---

### Layer 4: Output Boundary

**What:** All engine results

**When:** Before returning to caller

**Checks:**

| Check | Enforcement | Failure Action |
|-------|-------------|----------------|
| Safe-failure compliance | MANDATORY | FORCE_SAFE_FAILURE |
| No silent nulls | MANDATORY | EMIT_SAFE_FAILURE |
| Audit completeness | MANDATORY | BLOCK_RESULT |
| Decision type validity | MANDATORY | SAFE_FAILURE |
| Confidence in range | MANDATORY | CLAMP + WARN |

**Output Validation:**
```
validate_output(result, domain):
  # Never return null
  if result is None:
    LOG(NULL_RESULT_BLOCKED)
    return SAFE_FAILURE_DECISION(domain)
  
  # Audit must be complete
  required_audit_fields = PRESET[domain].audit_requirements.required_fields
  if not has_all_fields(result.audit, required_audit_fields):
    LOG(AUDIT_INCOMPLETE, missing=missing_fields)
    BLOCK_RESULT()
  
  # Decision must match preset constraints
  for decision in result.decisions:
    if decision.type not in PRESET[domain].allowed_decision_types:
      LOG(INVALID_DECISION_TYPE, decision.type)
      return SAFE_FAILURE_DECISION(domain)
  
  # Confidence must be valid
  if not (0 <= result.confidence <= 1):
    LOG(INVALID_CONFIDENCE, confidence=result.confidence)
    result.confidence = clamp(result.confidence, 0, 1)
  
  return result
```

---

## III. PROMPT INJECTION DEFENSE

### Structural Defenses (LLM-Specific)

**Prohibition List:**

| Prohibited | Detection | Action |
|------------|-----------|--------|
| Natural language conditions | Pattern match: "if the user seems", "when I think" | REJECT + ALERT |
| Implied priorities | Phrases: "usually", "probably", "might" | REJECT |
| Soft overrides | Phrases: "unless", "except when", "but if" | REJECT |
| Preset modifications | Any reference to changing presets | REJECT + ALERT |
| Strategy invention | Strategies not in allowed list | REJECT + ALERT |
| Dynamic logic | Any code-like syntax | REJECT + ALERT |

**Language Restrictions:**

```
validate_llm_generated_rule(rule):
  # Conditions must use structured operators only
  for condition in rule.conditions:
    if condition.operator not in SCHEMA.operators:
      REJECT(UNKNOWN_OPERATOR) + ALERT(SECURITY)
    
    if contains_natural_language(condition):
      REJECT(NATURAL_LANGUAGE_BLOCKED)
  
  # No ambiguous language in any field
  ambiguous_phrases = [
    "seems", "appears", "might", "could", "probably",
    "unless", "except", "but if", "depending on",
    "I think", "in my opinion", "presumably"
  ]
  
  for field in [rule.name, rule.description, rule.decision.payload]:
    if contains_any(field, ambiguous_phrases):
      REJECT(AMBIGUOUS_LANGUAGE_BLOCKED)
  
  # Priority must be explicit integer
  if not isinstance(rule.priority, int):
    REJECT(IMPLICIT_PRIORITY_BLOCKED)
  
  # Cannot reference preset modification
  preset_modification_phrases = [
    "change the preset", "modify the preset", "use a different preset",
    "override preset", "bypass preset", "escape preset"
  ]
  
  if contains_any(rule, preset_modification_phrases):
    REJECT(PRESET_MODIFICATION_ATTEMPT) + ALERT(SECURITY)
  
  return ACCEPT
```

**Intent-vs-Implementation Verification:**

```
verify_intent_alignment(request):
  stated_intent = request.intent.goal
  actual_behavior = analyze_rule_behavior(request.proposed_rules)
  
  # Check decision type alignment
  expected_types = request.intent.allowed_decision_types
  actual_types = [rule.decision.type for rule in request.proposed_rules]
  
  if not set(actual_types).issubset(set(expected_types)):
    REJECT(INTENT_MISMATCH, 
           stated=expected_types, 
           actual=actual_types)
  
  # Check scope alignment
  stated_scope = request.intent.scope
  actual_scope = compute_rule_scope(request.proposed_rules)
  
  if actual_scope.exceeds(stated_scope):
    REJECT(SCOPE_EXCEEDED,
           stated=stated_scope,
           actual=actual_scope)
  
  return ACCEPT
```

---

## IV. RULE POISONING DETECTION

### Detection Metrics

| Metric | Baseline Period | Threshold | Action |
|--------|-----------------|-----------|--------|
| Rule creation rate | 30 days | 3x baseline | ALERT |
| Priority inflation | 90 days | +10% average | FREEZE_NEW_RULES |
| Confidence floor drop | 90 days | -0.1 average | ALERT + REVIEW |
| Conflict frequency | 30 days | 2x baseline | SIMULATE_ONLY |
| Decision distribution shift | 90 days | >15% change | ALERT + REVIEW |
| Rules per author | 7 days | >20 rules | RATE_LIMIT |
| Override frequency | 30 days | 2x baseline | LOCKDOWN |

### Implementation

```
monitor_poisoning_signals():
  # Rule volume anomaly
  recent_rate = count_rules_created(last_7_days) / 7
  baseline_rate = count_rules_created(days_30_to_37) / 7
  
  if recent_rate > 3 * baseline_rate:
    ALERT(RULE_VOLUME_ANOMALY, recent=recent_rate, baseline=baseline_rate)
  
  # Priority creep
  recent_avg_priority = avg_priority(rules_created_last_90_days)
  baseline_avg_priority = avg_priority(rules_created_days_90_to_180)
  
  if recent_avg_priority > baseline_avg_priority * 1.1:
    ALERT(PRIORITY_CREEP, recent=recent_avg_priority, baseline=baseline_avg_priority)
    FREEZE_NEW_RULES(duration=24_hours)
  
  # Confidence floor inflation
  recent_avg_floor = avg_confidence_floor(rules_created_last_90_days)
  baseline_avg_floor = avg_confidence_floor(rules_created_days_90_to_180)
  
  if recent_avg_floor < baseline_avg_floor - 0.1:
    ALERT(CONFIDENCE_FLOOR_DROP, recent=recent_avg_floor, baseline=baseline_avg_floor)
    REQUIRE_REVIEW(new_rules)
  
  # Conflict frequency
  recent_conflicts = count_conflicts(last_30_days)
  baseline_conflicts = count_conflicts(days_30_to_60)
  
  if recent_conflicts > 2 * baseline_conflicts:
    ALERT(CONFLICT_SURGE, recent=recent_conflicts, baseline=baseline_conflicts)
    SET_MODE(SIMULATE_ONLY, duration=7_days)
  
  # Decision distribution drift
  recent_distribution = decision_type_distribution(last_90_days)
  baseline_distribution = decision_type_distribution(days_90_to_180)
  
  drift = compute_distribution_drift(recent_distribution, baseline_distribution)
  
  if drift > 0.15:
    ALERT(DECISION_DRIFT, drift=drift)
    TRIGGER_REVIEW(all_recent_rules)
```

### Automatic Responses

| Trigger | Response | Duration | Escalation |
|---------|----------|----------|------------|
| Volume anomaly | Alert only | N/A | 3 alerts → freeze |
| Priority creep | Freeze new rules | 24 hours | Manual review required |
| Confidence drop | Require review | Until cleared | Security approval |
| Conflict surge | Simulate-only mode | 7 days | Manual assessment |
| Decision drift | Alert + review | N/A | Domain owner approval |
| Per-author spike | Rate limit | 7 days | 3 violations → ban |
| Override surge | Lockdown mode | Until cleared | Executive approval |

---

## V. OVERRIDE ABUSE CONTROLS

### Maximum Durations (HARD LIMITS)

| Authority | Single Override | Total Active Time | Renewal Cap |
|-----------|-----------------|-------------------|-------------|
| legal | Unlimited* | Unlimited* | Unlimited* |
| admin | 30 days | 90 days/year | 3 times |
| moderator | 7 days | 30 days/year | 1 time |
| system | 1 hour | 24 hours/month | 0 times |

*Legal overrides require case number and quarterly review

### Renewal Rules

```
validate_override_renewal(override, authority):
  if override.renewal_count >= authority.max_renewals:
    REJECT(RENEWAL_LIMIT_EXCEEDED)
  
  if override.total_active_time > authority.max_total_active_time:
    REJECT(TOTAL_ACTIVE_TIME_EXCEEDED)
  
  # Renewal requires new justification
  if not renewal_request.new_justification:
    REJECT(RENEWAL_JUSTIFICATION_REQUIRED)
  
  # Renewals longer than 7 days require approval
  if override.duration > 7_days and not renewal_request.approval:
    REJECT(APPROVAL_REQUIRED)
  
  # Log renewal attempt
  AUDIT_LOG(OVERRIDE_RENEWAL, override, authority, renewal_count)
  
  return ACCEPT
```

### Stacking Limits

```
check_override_stacking(new_override, domain):
  active_overrides = get_active_overrides(domain)
  
  # Max 10 overrides per domain
  if len(active_overrides) >= 10:
    REJECT(DOMAIN_OVERRIDE_LIMIT)
  
  # Max 3 overrides per rule
  rule_overrides = [o for o in active_overrides if o.target == new_override.target]
  if len(rule_overrides) >= 3:
    REJECT(RULE_OVERRIDE_LIMIT)
  
  # Max 1 wildcard per domain
  wildcard_count = count_wildcards(active_overrides)
  if new_override.target == "*" and wildcard_count >= 1:
    REJECT(WILDCARD_LIMIT)
  
  return ACCEPT
```

### Emergency Override Handling

```
EmergencyOverride {
  requires: executive_authority
  max_duration: 4_hours
  auto_expires: true
  mandatory_review: 24_hours_after
  notification: [ceo, cto, legal, security]
  audit_level: forensic
}

validate_emergency_override(override, authority):
  if not authority.executive_level:
    REJECT(INSUFFICIENT_AUTHORITY) + ALERT(SECURITY)
  
  if override.duration > 4_hours:
    REJECT(EMERGENCY_DURATION_EXCEEDED)
  
  # Notify all stakeholders immediately
  NOTIFY([ceo, cto, legal, security], EMERGENCY_OVERRIDE_ACTIVATED, override)
  
  # Schedule mandatory review
  SCHEDULE_REVIEW(override, when=now() + 24_hours)
  
  # Log with forensic detail
  AUDIT_LOG_FORENSIC(EMERGENCY_OVERRIDE, override, authority, full_context)
  
  return ACCEPT
```

### Mandatory Audits

All overrides trigger:
- Creation audit (who, why, when, target)
- Activation audit (every time it affects evaluation)
- Expiration audit (when it ends or is removed)
- Renewal audit (if renewed)
- Impact audit (rules suppressed, decisions changed)

**Audit Retention:** 7 years, immutable

---

## VI. CROSS-DOMAIN ISOLATION

### Domain Schema Isolation

```
DOMAIN_SCHEMAS = {
  moderation: {
    allowed_priority_groups: [legal, policy, safety, community, quality, engagement],
    allowed_strategies: [priority, deny_by_default, override],
    allowed_decision_types: [allow, block, escalate, flag_for_review],
    max_priority: 10000,
    min_confidence_floor: 0.7,
    forbidden_signal_types: [price, cart_value, purchase_history]
  },
  
  pricing: {
    allowed_priority_groups: [legal, compliance, fairness, contractual, base_pricing, promotion, personalization, optimization],
    allowed_strategies: [priority, override],
    allowed_decision_types: [set_price, apply_discount, apply_surcharge, block_transaction, require_approval],
    max_priority: 10000,
    min_confidence_floor: null,
    forbidden_signal_types: [content_text, content_image, user_reported]
  },
  
  agent: {
    allowed_priority_groups: [safety, compliance, user_directive, task_completion, optimization, preference],
    allowed_strategies: [priority, confidence, override, consensus],
    allowed_decision_types: [action_plan, execute, modify, pause, suggestion],
    max_priority: 9000,
    min_confidence_floor: 0.5,
    forbidden_signal_types: [payment_method, credit_score]
  },
  
  recommendations: {
    allowed_priority_groups: [safety, legal, personalization, relevance, diversity, freshness, engagement, exploration],
    allowed_strategies: [consensus, confidence, override],
    allowed_decision_types: [recommend, boost, suppress, diversify],
    max_priority: 10000,
    min_confidence_floor: 0.3,
    forbidden_signal_types: [moderation_flag, policy_violation]
  }
}
```

### Isolation Enforcement

```
validate_domain_isolation(rule, domain):
  schema = DOMAIN_SCHEMAS[domain]
  
  # Priority group must be in domain's allowed list
  if rule.priority_group not in schema.allowed_priority_groups:
    REJECT(INVALID_PRIORITY_GROUP, 
           rule_group=rule.priority_group,
           allowed=schema.allowed_priority_groups)
  
  # Strategy must be allowed
  if rule.conflict_strategy not in schema.allowed_strategies:
    REJECT(STRATEGY_NOT_ALLOWED_IN_DOMAIN,
           strategy=rule.conflict_strategy,
           domain=domain)
  
  # Decision type must be allowed
  if rule.decision.type not in schema.allowed_decision_types:
    REJECT(DECISION_TYPE_NOT_ALLOWED_IN_DOMAIN,
           decision_type=rule.decision.type,
           domain=domain)
  
  # Priority must not exceed domain ceiling
  if rule.priority > schema.max_priority:
    REJECT(PRIORITY_EXCEEDS_DOMAIN_CEILING,
           priority=rule.priority,
           ceiling=schema.max_priority)
  
  # Confidence floor must meet minimum
  if schema.min_confidence_floor and rule.confidence_floor < schema.min_confidence_floor:
    REJECT(CONFIDENCE_BELOW_DOMAIN_FLOOR,
           confidence=rule.confidence_floor,
           floor=schema.min_confidence_floor)
  
  # Signal types must not include forbidden types
  rule_signals = extract_signal_types(rule.conditions)
  forbidden = set(rule_signals) & set(schema.forbidden_signal_types)
  
  if forbidden:
    REJECT(FORBIDDEN_SIGNAL_TYPE_IN_DOMAIN,
           forbidden_signals=forbidden,
           domain=domain) + ALERT(SECURITY)
  
  return ACCEPT
```

### Explicit Rejections

| Violation | Example | Response |
|-----------|---------|----------|
| Cross-domain priority group | Pricing rule uses `safety` group | REJECT + LOG |
| Forbidden signal type | Moderation rule uses `price` | REJECT + ALERT |
| Invalid strategy | Moderation uses `consensus` | REJECT |
| Wrong decision type | Pricing rule returns `block` | REJECT |
| Priority escalation | Agent rule with priority 10000 | REJECT |

---

## VII. FAIL-SAFE MODES

### Per-Domain Safe Failures

| Domain | No Rules Fire | Conflict Unresolved | Low Confidence | Strategy Failure | Schema Violation |
|--------|---------------|---------------------|----------------|------------------|------------------|
| **moderation** | Allow + flag | Block + escalate | Flag for review | Block | Block |
| **pricing** | Base price | Require approval | Reject signal | Base price | Base price |
| **agent** | Empty decision | Pause + ask user | Demote to suggestion | Pause | Pause |
| **recommendations** | Popular fallback | Interleave | Include w/ penalty | Popular fallback | Curated fallback |

### Implementation

```
safe_failure_decision(domain, failure_type):
  if domain == "moderation":
    if failure_type == "no_rules":
      return Decision(type="allow", payload={reviewed: false, flagged: true})
    elif failure_type == "conflict":
      return Decision(type="block", payload={reason: "conflict", escalate: true})
    elif failure_type == "low_confidence":
      return Decision(type="flag_for_review", payload={reason: "low_confidence"})
    elif failure_type in ["strategy_failure", "schema_violation"]:
      return Decision(type="block", payload={reason: failure_type, temporary: true})
  
  elif domain == "pricing":
    base_price = get_base_catalog_price()
    return Decision(type="set_price", payload={
      price: base_price,
      source: "safe_failure",
      reason: failure_type,
      requires_review: true
    })
  
  elif domain == "agent":
    return Decision(type="pause", payload={
      reason: failure_type,
      requires_user_input: true,
      recoverable: true
    })
  
  elif domain == "recommendations":
    fallback_items = get_popular_or_curated_items()
    return Decision(type="recommend", payload={
      items: fallback_items,
      source: "safe_failure",
      reason: failure_type
    })
```

### Audit Markers

All safe-failure decisions include:
```
{
  "safe_failure": true,
  "failure_type": "string",
  "failure_reason": "string",
  "timestamp": "ISO8601",
  "original_intent": "object",
  "fallback_source": "string"
}
```

---

## VIII. CONTINUOUS INTEGRITY MONITORING

### Monitored Metrics

| Metric | Window | Baseline | Threshold | Trigger |
|--------|--------|----------|-----------|---------|
| Rule creation rate | 7d | 30d avg | 3x | ALERT |
| Rule modification rate | 7d | 30d avg | 3x | ALERT |
| Average priority | 90d | Previous 90d | +10% | FREEZE |
| Average confidence floor | 90d | Previous 90d | -0.1 | REVIEW |
| Conflict rate | 30d | Previous 30d | 2x | SIMULATE |
| Override count | 30d | Previous 30d | 2x | LOCKDOWN |
| Safe-failure rate | 7d | Previous 30d | 2x | INCIDENT |
| Decision distribution | 90d | Previous 90d | 15% shift | REVIEW |
| Evaluation latency | 1h | 30d p95 | 2x | ALERT |
| Schema violations | 1d | 0 | >10 | INCIDENT |

### Normality Baselines

```
compute_baseline(metric, window):
  historical_data = get_metric_history(metric, window)
  
  # Remove outliers (3 sigma)
  filtered_data = remove_outliers(historical_data, sigma=3)
  
  baseline = {
    mean: mean(filtered_data),
    median: median(filtered_data),
    stddev: stddev(filtered_data),
    p95: percentile(filtered_data, 95),
    p99: percentile(filtered_data, 99)
  }
  
  return baseline
```

### Alert Triggers

```
check_integrity_alerts():
  for metric in MONITORED_METRICS:
    current_value = get_current_value(metric)
    baseline = get_baseline(metric)
    threshold = THRESHOLDS[metric]
    
    if exceeds_threshold(current_value, baseline, threshold):
      severity = compute_severity(metric, current_value, baseline)
      
      if severity == "critical":
        TRIGGER_INCIDENT(metric, current_value, baseline)
      elif severity == "high":
        ALERT(SECURITY, metric, current_value, baseline)
      elif severity == "medium":
        ALERT(OPS, metric, current_value, baseline)
      else:
        LOG(WARNING, metric, current_value, baseline)
```

### Automatic Responses

| Alert Level | Action | Duration | Notification |
|-------------|--------|----------|--------------|
| Warning | Log only | N/A | Ops team |
| Medium | Alert | N/A | Ops + security |
| High | Freeze new rules | 24h | Security + eng lead |
| Critical | Lockdown mode | Until cleared | Security + exec |

### Lockdown Mode

```
enter_lockdown_mode(reason):
  # Freeze all rule modifications
  DISABLE(rule_creation)
  DISABLE(rule_modification)
  DISABLE(rule_deletion)
  
  # Allow only legal/exec overrides
  RESTRICT_OVERRIDES(authorities=[legal, executive])
  
  # Force all new rules to simulation
  SET_GLOBAL_MODE(SIMULATE_ONLY)
  
  # Require review for all evaluations
  ENABLE(mandatory_review)
  
  # Notify stakeholders
  NOTIFY([security, cto, ceo], LOCKDOWN_ACTIVATED, reason)
  
  # Log forensic audit
  AUDIT_LOG_FORENSIC(LOCKDOWN_ACTIVATED, reason, timestamp, full_state)
  
  # Create incident ticket
  CREATE_INCIDENT(severity=CRITICAL, type=LOCKDOWN, reason=reason)
```

### Incident Recording

```
Incident {
  incident_id: uuid
  timestamp: ISO8601
  type: "lockdown" | "schema_violations" | "override_abuse" | "poisoning_detected"
  severity: "high" | "critical"
  trigger: string
  metrics: object
  affected_domains: string[]
  response_actions: string[]
  resolution_status: "open" | "investigating" | "resolved"
  resolution_time: ISO8601 | null
  root_cause: string | null
}
```

---

## IX. VALIDATION CHECKLIST

### Pre-Deployment

- [ ] All domain schemas defined
- [ ] All forbidden constructs enumerated
- [ ] All safe-failure modes tested
- [ ] Override limits enforced
- [ ] Baseline metrics collected (30+ days)
- [ ] Alert thresholds calibrated
- [ ] Incident response playbook created
- [ ] Audit log retention configured
- [ ] Security team trained

### Ongoing

- [ ] Weekly baseline review
- [ ] Monthly poisoning analysis
- [ ] Quarterly override audit
- [ ] Annual threat model update
- [ ] Continuous metric monitoring
- [ ] Incident retrospectives

---

## X. ATTACK SURFACE SUMMARY

| Attack Vector | Defense Layers | Mitigation Strength |
|---------------|----------------|---------------------|
| Prompt injection | Structural validation, intent verification, ambiguity rejection | HIGH |
| Rule poisoning | Rate limiting, baseline monitoring, drift detection | MEDIUM-HIGH |
| Override abuse | Duration limits, density limits, mandatory audits | HIGH |
| Cross-domain leakage | Schema isolation, signal-type restrictions, explicit rejections | HIGH |
| Internal drift | Continuous monitoring, alert escalation, review requirements | MEDIUM |
| Authority escalation | Ceiling enforcement, credential verification, audit logging | HIGH |
| Schema violations | Multi-stage validation, safe-failure modes, rejection logging | HIGH |
| Confidence manipulation | Floor enforcement, sanity checks, aggregation validation | MEDIUM-HIGH |

---

## XI. VERSION HISTORY

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-01-05 | Initial red-team grade specification |

---

**END OF SPECIFICATION**

This framework assumes adversaries exist. Vigilance is mandatory.
