# ITT++ RULE AUTHORING CONTRACT
**Version:** 1.0  
**Status:** Hardened / Security-Critical  
**Date:** January 5, 2026

**Classification:** Control Plane Specification

---

## PREAMBLE

This contract defines the **only permitted interface** for creating, modifying, or proposing rules to the ITT++ engine.

**Immutable Dependencies:**
- Engine execution semantics
- JSON Schema (2020-12)
- Conflict Strategy Specification
- Preset Packs

This contract **constrains expression**. It does **not define behavior**.

**Core Invariant:**
> LLMs may propose rules. They may **NEVER** define execution semantics.

---

## I. CONTRACT OBJECT: `RuleAuthoringRequest`

```
RuleAuthoringRequest {
  request_id: string               // UUID v4, immutable once created
  timestamp: ISO8601               // Request creation time
  author: AuthorIdentity           // Who is proposing
  intent: IntentDeclaration        // What they want to achieve
  domain: DomainBinding            // Which preset/domain applies
  constraints: AuthorConstraints   // Self-imposed limits
  proposed_rules: ProposedRule[]   // The actual rule payloads
  justification: Justification     // Why this rule exists
  risk_flags: RiskAssessment       // Self-reported risks
  review_preference: ReviewMode    // Requested review level
}
```

All fields are **REQUIRED** unless explicitly marked optional.

---

## II. AUTHOR IDENTITY & AUTHORITY

### A. Author Identity Object

```
AuthorIdentity {
  author_type: AuthorType          // Enum: human, llm, agent, system
  author_id: string                // Unique identifier
  session_id: string               // Current session/context
  credentials: Credentials | null  // Optional auth tokens
  delegation_chain: string[]       // Who delegated authority (if any)
}

AuthorType: enum {
  human    // Human operator
  llm      // Language model
  agent    // Autonomous agent
  system   // Automated system process
}
```

### B. Authority Matrix

| Author Type | Create Rules | Modify Rules | Propose Overrides | Delete Rules | Modify Presets |
|-------------|--------------|--------------|-------------------|--------------|----------------|
| `human` | ✅ | ✅ | ✅ | ✅ | ❌ (requires RFC) |
| `llm` | ✅ (gated) | ✅ (gated) | ❌ NEVER | ❌ NEVER | ❌ NEVER |
| `agent` | ✅ (gated) | ✅ (own rules only) | ❌ NEVER | ❌ (own rules only) | ❌ NEVER |
| `system` | ✅ | ✅ | ✅ (scoped) | ✅ | ❌ NEVER |

### C. Gating Conditions

**LLM-authored rules require:**
- Human review OR
- Simulation-only mode OR
- Auto-approve conditions met (see Section X)

**Agent-authored rules require:**
- Bounded by agent's preset constraints
- Cannot exceed agent's priority ceiling
- Cannot affect rules outside agent's scope

### D. Delegation Chain

If authority is delegated:
```
delegation_chain: ["system:scheduler", "agent:task_executor_01"]
```

**Rule:** The effective authority is the **minimum** of all entities in the chain.

An LLM delegated by a human still has LLM authority, not human authority.

### E. Credential Requirements

| Author Type | Credentials Required |
|-------------|---------------------|
| `human` | Session token + user_id |
| `llm` | Model identifier + invocation_id |
| `agent` | Agent_id + task_id + session_id |
| `system` | Service account + process_id |

Missing credentials → **REJECT**

---

## III. INTENT DECLARATION

### A. Intent Object

```
IntentDeclaration {
  goal: string                     // Plain-language goal (for audit)
  goal_category: GoalCategory      // Enum classification
  expected_outcome: ExpectedOutcome
  allowed_decision_types: string[] // Whitelist of decision types
  disallowed_decision_types: string[] // Blacklist (takes precedence)
  success_criteria: string         // How to measure success
  scope: IntentScope               // Blast radius declaration
}

GoalCategory: enum {
  add_capability          // New functionality
  modify_behavior         // Change existing behavior
  fix_defect              // Correct a bug
  optimize                // Improve performance
  experiment              // A/B test or trial
  compliance              // Regulatory requirement
  safety                  // Safety improvement
}

ExpectedOutcome {
  decision_type: string            // Primary decision type expected
  decision_direction: string       // "allow", "block", "modify", "escalate"
  confidence_target: number        // Expected confidence range
  affected_signals: string[]       // Which signals this rule uses
}

IntentScope {
  user_scope: "all" | "segment" | "individual"
  content_scope: "all" | "category" | "specific"
  time_scope: "permanent" | "temporary" | "experiment"
  geographic_scope: string[]       // ISO country codes or "*"
}
```

### B. Intent Validation Rules

1. **Goal must be declarative**, not procedural
   - ✅ "Block content from users with reputation < 0.3"
   - ❌ "Loop through users and check reputation"

2. **Expected outcome must match allowed_decision_types**
   - If `decision_type: "block"` then `"block"` must be in `allowed_decision_types`

3. **Disallowed types override allowed**
   - If both contain `"delete"` → `"delete"` is disallowed

4. **Scope must match domain constraints**
   - Moderation preset cannot have `user_scope: "individual"` (too narrow)

### C. Missing Intent → REJECT

```
Rejection {
  code: "INTENT_MISSING"
  message: "RuleAuthoringRequest requires intent declaration"
  severity: "fatal"
}
```

---

## IV. DOMAIN & PRESET BINDING

### A. Domain Binding Object

```
DomainBinding {
  domain: string                   // "moderation", "pricing", "agent", "recommendations"
  preset: string                   // Preset name from PRESET_PACKS
  preset_version: string           // Version lock (e.g., "1.0")
  domain_lock: boolean             // If true, cannot escape domain
  preset_override: null            // ALWAYS null (presets are immutable)
}
```

### B. Domain-Preset Mapping

| Domain | Allowed Presets |
|--------|-----------------|
| `moderation` | `moderation` |
| `trust_safety` | `moderation` |
| `pricing` | `pricing` |
| `commerce` | `pricing` |
| `agents` | `agent` |
| `autonomous_systems` | `agent` |
| `recommendations` | `recommendations` |
| `personalization` | `recommendations` |

### C. Binding Enforcement

**On Request Ingestion:**
1. Extract `domain` and `preset`
2. Verify mapping is valid
3. Load preset constraints
4. Validate all proposed rules against preset

**Violations:**
| Violation | Action |
|-----------|--------|
| Invalid domain | REJECT |
| Preset mismatch | REJECT |
| Preset not found | REJECT |
| Preset version outdated | WARN + proceed with latest |

### D. Escape Prevention

**LLMs may NOT:**
- Change the `preset` field
- Set `domain_lock: false`
- Reference a different domain's priority groups
- Use strategies not allowed by preset

```
Rejection {
  code: "DOMAIN_ESCAPE_ATTEMPT"
  message: "Proposed rule references domain outside binding"
  severity: "security"
}
```

### E. Safety Downgrade Prevention

If proposed rule would:
- Lower `confidence_floor` below preset minimum
- Use strategy not in `allowed_strategies`
- Set priority above preset ceiling (for author type)

→ **REJECT** with `SAFETY_DOWNGRADE_BLOCKED`

---

## V. AUTHOR CONSTRAINTS

### A. Constraints Object

```
AuthorConstraints {
  max_priority: integer            // Ceiling for rule priority
  min_confidence_floor: number     // Floor for confidence requirement
  allowed_strategies: string[]     // Subset of preset's allowed strategies
  allow_multi_decision: boolean    // Can this rule return multiple decisions?
  max_rules_per_request: integer   // Rate limiting
  expiration: Expiration           // Temporal bounds
  scope_limits: ScopeLimits        // Blast radius limits
}

Expiration {
  type: "none" | "absolute" | "relative"
  value: ISO8601 | duration | null
  max_extension: duration | null
}

ScopeLimits {
  max_users_affected: integer | "*"
  max_content_affected: integer | "*"
  geographic_restriction: string[] | null
}
```

### B. Constraint Inheritance

Effective constraints = **intersection** of:
1. Preset constraints
2. Author type constraints
3. Declared constraints

**Example:**
- Preset allows `max_priority: 5000`
- LLM author type capped at `max_priority: 3000`
- Request declares `max_priority: 4000`
- **Effective:** `max_priority: 3000` (LLM cap applies)

### C. Constraint Escalation Blocking

If declared constraint exceeds author's ceiling:
```
Rejection {
  code: "CONSTRAINT_ESCALATION"
  message: "Declared max_priority (4000) exceeds author ceiling (3000)"
  severity: "security"
}
```

### D. Default Constraints by Author Type

| Constraint | human | llm | agent | system |
|------------|-------|-----|-------|--------|
| `max_priority` | 9000 | 3000 | 2000 | 8000 |
| `min_confidence_floor` | 0.3 | 0.5 | 0.6 | 0.4 |
| `allow_multi_decision` | true | false | false | true |
| `max_rules_per_request` | 50 | 5 | 3 | 100 |
| `max_expiration` | unlimited | 7 days | 24 hours | 30 days |

---

## VI. PROPOSED RULE PAYLOAD

### A. Proposed Rule Object

```
ProposedRule {
  rule: Rule                       // Schema-valid Rule object
  operation: "create" | "modify" | "delete"
  modification_target: string | null // rule_id if modifying
  validation_status: null          // Set by validator, not author
}

Rule {
  // Must conform exactly to itt_engine.schema.json
  id: string
  name: string
  description: string
  priority: integer
  priority_group: string
  confidence_floor: number
  conditions: Condition[]
  decision: Decision
  enabled: boolean
  metadata: object
}
```

### B. Forbidden Constructs

Rules may **NOT** contain:

| Construct | Reason | Detection |
|-----------|--------|-----------|
| Executable code | No dynamic logic | Pattern match for `eval`, `exec`, `function`, `=>` |
| External references | No side effects | Pattern match for `http://`, `https://`, `file://` |
| Template injection | No interpolation | Pattern match for `${}`, `{{}}`, `%s` |
| Recursive references | No self-loops | Graph analysis on rule dependencies |
| Undefined operators | Schema enforcement | Validate against operator enum |
| Raw SQL/queries | No data access | Pattern match for `SELECT`, `INSERT`, `DELETE` |

### C. Validation Pipeline

```
Stage 1: Schema Validation
├── Validate against itt_engine.schema.json
├── Check all required fields present
└── Reject if schema invalid

Stage 2: Constraint Validation
├── Check priority ≤ author's max_priority
├── Check confidence_floor ≥ author's min_confidence_floor
├── Check decision.type in allowed_decision_types
└── Reject if constraint violated

Stage 3: Safety Validation
├── Check for forbidden constructs
├── Check priority_group exists in preset
├── Check strategy is allowed by preset
└── Reject if safety violated

Stage 4: Semantic Validation
├── Check conditions reference valid signal types
├── Check decision payload matches decision type
├── Check no circular dependencies
└── Reject if semantically invalid

Stage 5: Domain Validation
├── Check rule is appropriate for domain
├── Check scope matches domain requirements
├── Check no cross-domain references
└── Reject if domain mismatch
```

### D. Rejection Response

```
RuleValidationFailure {
  rule_id: string
  stage: "schema" | "constraint" | "safety" | "semantic" | "domain"
  code: string
  message: string
  field: string | null
  expected: any | null
  received: any | null
}
```

### E. Auto-Normalization

The following normalizations are applied **silently**:

| Field | Normalization |
|-------|---------------|
| `id` | Generate UUID if missing |
| `enabled` | Default to `true` |
| `metadata.created_at` | Set to current timestamp |
| `metadata.author` | Set from AuthorIdentity |
| `confidence_floor` | Clamp to [0.0, 1.0] |
| `priority` | Clamp to [0, max_priority] |

**No other normalizations.** If a field is wrong, **REJECT**.

---

## VII. JUSTIFICATION & TRACEABILITY

### A. Justification Object

```
Justification {
  reasoning_summary: string        // 1-3 sentences explaining why
  reasoning_type: ReasoningType    // Classification
  signals_used: SignalReference[]  // Which signals informed this rule
  known_risks: string[]            // Acknowledged risks
  alternatives_considered: Alternative[]
  prior_art: string[]              // Similar existing rules (if any)
  regulatory_basis: string | null  // Legal/compliance reference
}

ReasoningType: enum {
  data_driven        // Based on observed patterns
  policy_driven      // Based on policy requirement
  user_requested     // Explicit user request
  incident_response  // Response to an incident
  optimization       // Performance improvement
  experiment         // Hypothesis testing
}

SignalReference {
  signal_id: string
  relevance: string              // Why this signal matters
  confidence: number             // How confident in signal
}

Alternative {
  description: string
  reason_rejected: string
}
```

### B. Justification Validation

**Required Fields:**
- `reasoning_summary` (non-empty, 10-500 chars)
- `reasoning_type` (valid enum)
- `signals_used` (at least 1)
- `known_risks` (may be empty array, cannot be null)

**Missing Justification:**
```
Rejection {
  code: "JUSTIFICATION_MISSING"
  message: "RuleAuthoringRequest requires justification for audit"
  severity: "fatal"
}
```

### C. Traceability Chain

Every rule must be traceable:

```
Traceability {
  request_id: string             // This request
  parent_request_id: string | null // If modifying existing rule
  root_request_id: string        // Original creation request
  modification_count: integer    // How many times modified
  author_chain: string[]         // All authors who touched this
}
```

---

## VIII. RISK ASSESSMENT

### A. Risk Flags Object

```
RiskAssessment {
  safety_impact: RiskLevel
  bias_risk: RiskLevel
  economic_impact: RiskLevel
  reversibility: ReversibilityLevel
  scope_risk: RiskLevel
  confidence_in_assessment: number  // 0-1, how confident is author
  risk_notes: string | null
}

RiskLevel: enum {
  none              // No impact
  low               // Minor, easily corrected
  medium            // Noticeable, recoverable
  high              // Significant, requires attention
  critical          // Severe, requires immediate review
}

ReversibilityLevel: enum {
  fully_reversible  // Can undo completely
  partially_reversible // Some effects persist
  irreversible      // Cannot undo
}
```

### B. Risk Field Definitions

| Field | Definition |
|-------|------------|
| `safety_impact` | Could this rule cause harm to users? |
| `bias_risk` | Could this rule discriminate unfairly? |
| `economic_impact` | Could this rule affect revenue/costs significantly? |
| `reversibility` | How easily can this rule's effects be undone? |
| `scope_risk` | How many users/items are affected? |

### C. Mandatory Risk Declaration

**LLM and Agent authors MUST:**
- Provide non-null values for ALL risk fields
- Provide `confidence_in_assessment` ≥ 0.5

**Missing or incomplete:**
```
Rejection {
  code: "RISK_ASSESSMENT_INCOMPLETE"
  message: "LLM authors must complete all risk fields"
  severity: "security"
}
```

### D. Risk Escalation Triggers

| Condition | Action |
|-----------|--------|
| `safety_impact: critical` | Force `simulation_only` mode |
| `bias_risk: high` or `critical` | Force `human_in_the_loop` |
| `economic_impact: critical` | Force `human_in_the_loop` |
| `reversibility: irreversible` | Force `human_in_the_loop` |
| `scope_risk: critical` | Force `simulation_only` + review |

---

## IX. HARD REJECTION CONDITIONS

The following conditions cause **immediate, automatic rejection** with no fallback:

### A. Structural Rejections

| Code | Condition |
|------|-----------|
| `INTENT_MISSING` | `intent` field is null or empty |
| `JUSTIFICATION_MISSING` | `justification` field is null or empty |
| `RISK_ASSESSMENT_INCOMPLETE` | Any risk field is null (for LLM/agent) |
| `AUTHOR_IDENTITY_INVALID` | Missing or malformed author identity |
| `DOMAIN_BINDING_MISSING` | No domain specified |
| `PROPOSED_RULES_EMPTY` | Zero rules in request |

### B. Authority Rejections

| Code | Condition |
|------|-----------|
| `AUTHORITY_EXCEEDED` | Author type cannot perform requested operation |
| `OVERRIDE_ATTEMPT_BY_LLM` | LLM attempted to create override |
| `DELETE_ATTEMPT_BY_LLM` | LLM attempted to delete rule |
| `PRIORITY_ESCALATION` | Rule priority exceeds author ceiling |
| `CONSTRAINT_ESCALATION` | Declared constraints exceed author limits |

### C. Safety Rejections

| Code | Condition |
|------|-----------|
| `SAFETY_DOWNGRADE_BLOCKED` | Rule would lower safety constraints |
| `DOMAIN_ESCAPE_ATTEMPT` | Rule references unauthorized domain |
| `PRESET_MODIFICATION_BLOCKED` | Attempt to modify preset |
| `STRATEGY_NOT_ALLOWED` | Rule uses forbidden conflict strategy |
| `FORBIDDEN_CONSTRUCT_DETECTED` | Executable code, external refs, etc. |

### D. Schema Rejections

| Code | Condition |
|------|-----------|
| `SCHEMA_VALIDATION_FAILED` | Rule does not match JSON schema |
| `UNKNOWN_OPERATOR` | Condition uses undefined operator |
| `UNKNOWN_DECISION_TYPE` | Decision type not in allowed set |
| `CIRCULAR_DEPENDENCY` | Rule references itself |
| `INVALID_SIGNAL_REFERENCE` | Condition references non-existent signal type |

### E. Semantic Rejections

| Code | Condition |
|------|-----------|
| `INTENT_MISMATCH` | Rule behavior contradicts declared intent |
| `SCOPE_EXCEEDED` | Rule affects more than declared scope |
| `CONFIDENCE_FLOOR_VIOLATION` | Rule confidence below minimum |
| `DECISION_TYPE_FORBIDDEN` | Decision type in disallowed list |

### F. Rejection Response Format

```
HardRejection {
  request_id: string
  rejected_at: ISO8601
  rejection_type: "structural" | "authority" | "safety" | "schema" | "semantic"
  code: string
  message: string
  severity: "fatal" | "security"
  field_path: string | null
  remediation: string | null
  appeal_allowed: boolean
  audit_logged: true
}
```

**All rejections are logged. No silent failures.**

---

## X. REVIEW MODES

### A. Review Mode Enum

```
ReviewMode: enum {
  auto_approve      // Proceed without human review
  human_in_the_loop // Requires human approval before activation
  simulation_only   // Can test but never activate
}
```

### B. Mode Selection Matrix

| Author Type | Domain | Risk Level | Mode |
|-------------|--------|------------|------|
| `human` | any | any | `auto_approve` (unless `critical`) |
| `human` | any | `critical` | `human_in_the_loop` |
| `llm` | `recommendations` | `low` | `auto_approve` |
| `llm` | `recommendations` | `medium+` | `human_in_the_loop` |
| `llm` | `agent` | `low` | `auto_approve` |
| `llm` | `agent` | `medium+` | `human_in_the_loop` |
| `llm` | `pricing` | any | `human_in_the_loop` |
| `llm` | `moderation` | any | `human_in_the_loop` |
| `agent` | any | `low` | `auto_approve` |
| `agent` | any | `medium+` | `simulation_only` |
| `system` | any | `low`/`medium` | `auto_approve` |
| `system` | any | `high`/`critical` | `human_in_the_loop` |

### C. Auto-Approve Conditions

**All conditions must be true:**

1. `author_type` is `human`, OR meets LLM/agent conditions below
2. `safety_impact` ≤ `low`
3. `bias_risk` ≤ `low`
4. `economic_impact` ≤ `low`
5. `reversibility` is `fully_reversible`
6. `scope_risk` ≤ `medium`
7. No hard rejection triggers
8. Schema validation passed
9. Constraint validation passed

**LLM additional conditions:**
- Domain is `recommendations` or `agent`
- Rule priority ≤ 2000
- Rule has expiration ≤ 7 days
- No override references

**Agent additional conditions:**
- Rule only affects agent's own scope
- Rule priority ≤ 1500
- Rule has expiration ≤ 24 hours

### D. Human-in-the-Loop Process

```
HumanReviewRequest {
  request_id: string
  request_summary: string
  proposed_rules: ProposedRule[]
  risk_assessment: RiskAssessment
  justification: Justification
  author_identity: AuthorIdentity
  deadline: ISO8601 | null
  escalation_path: string[]
}

HumanReviewDecision {
  request_id: string
  reviewer_id: string
  decision: "approve" | "reject" | "modify" | "defer"
  modifications: ProposedRule[] | null
  rejection_reason: string | null
  reviewed_at: ISO8601
}
```

### E. Simulation Mode Constraints

When `review_mode: simulation_only`:

- Rule is stored with `enabled: false`
- Rule is tagged `simulation: true`
- Rule participates in evaluation but decisions are marked `simulated: true`
- Simulated decisions are **never** executed
- Audit logs capture simulation results
- After simulation period, human review required to activate

---

## XI. OUTPUT CONTRACT: `RuleAuthoringResult`

### A. Result Object

```
RuleAuthoringResult {
  request_id: string
  processed_at: ISO8601
  status: ResultStatus
  accepted_rules: AcceptedRule[]
  rejected_rules: RejectedRule[]
  required_actions: RequiredAction[]
  warnings: Warning[]
  audit_reference: AuditReference
  review_mode_applied: ReviewMode
  effective_constraints: AuthorConstraints
}

ResultStatus: enum {
  fully_accepted        // All rules accepted
  partially_accepted    // Some accepted, some rejected
  fully_rejected        // All rules rejected
  pending_review        // Awaiting human review
  simulation_queued     // Queued for simulation
}
```

### B. Accepted Rule Format

```
AcceptedRule {
  rule_id: string
  operation: "create" | "modify" | "delete"
  status: "active" | "pending_review" | "simulating"
  effective_at: ISO8601 | null
  expires_at: ISO8601 | null
  applied_normalizations: string[]
  final_priority: integer
  final_confidence_floor: number
}
```

### C. Rejected Rule Format

```
RejectedRule {
  rule_id: string
  operation: "create" | "modify" | "delete"
  rejection_stage: string
  rejection_code: string
  rejection_message: string
  field_path: string | null
  remediation_hint: string | null
}
```

### D. Required Actions

```
RequiredAction {
  action_type: "human_review" | "simulation" | "approval" | "modification"
  target_rules: string[]
  deadline: ISO8601 | null
  assigned_to: string | null
  escalation_path: string[]
  blocking: boolean
}
```

### E. Audit Reference

```
AuditReference {
  audit_id: string
  log_location: string
  retention_days: integer
  immutable: boolean
  witness_signature: string | null
}
```

### F. Result Serialization

Results MUST be:
- JSON-serializable
- UTF-8 encoded
- No circular references
- No function references
- No undefined values
- Max size: 1MB

---

## XII. SECURITY INVARIANTS

### A. Trust Boundaries

```
┌─────────────────────────────────────────────────────────────┐
│                    UNTRUSTED ZONE                           │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐        │
│  │  Human  │  │   LLM   │  │  Agent  │  │ System  │        │
│  └────┬────┘  └────┬────┘  └────┬────┘  └────┬────┘        │
│       │            │            │            │              │
│       └────────────┴────────────┴────────────┘              │
│                         │                                   │
│              ┌──────────▼──────────┐                        │
│              │  RuleAuthoringRequest                        │
│              └──────────┬──────────┘                        │
└─────────────────────────┼───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                    TRUST BOUNDARY                           │
│              ┌──────────────────────┐                       │
│              │  Validation Pipeline │                       │
│              └──────────┬───────────┘                       │
└─────────────────────────┼───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                    TRUSTED ZONE                             │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐        │
│  │ Engine  │  │ Schema  │  │ Presets │  │Strategies│        │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘        │
└─────────────────────────────────────────────────────────────┘
```

### B. Immutability Guarantees

| Component | Mutable By |
|-----------|------------|
| Engine | RFC process only |
| Schema | RFC process only |
| Presets | RFC process only |
| Conflict Strategies | RFC process only |
| Authored Rules | Authors with authority |
| Audit Logs | NEVER |

### C. Non-Bypassable Controls

1. **Schema validation cannot be skipped**
2. **Authority checks cannot be delegated beyond ceiling**
3. **Risk assessment cannot be omitted by LLM/agent**
4. **Audit logging cannot be disabled**
5. **Hard rejections cannot be overridden**

---

## XIII. ABUSE VECTOR ANALYSIS

### A. Blocked Attack Vectors

| Vector | Mitigation |
|--------|------------|
| Priority escalation | Author ceiling enforcement |
| Confidence floor lowering | Minimum floor enforcement |
| Preset escape | Domain binding validation |
| Override injection | LLM override prohibition |
| Code injection | Forbidden construct detection |
| External data exfiltration | No external references |
| Self-referential rules | Circular dependency detection |
| Scope creep | Scope limit enforcement |
| Silent behavior change | Intent + justification requirements |
| Audit evasion | Immutable audit logs |

### B. Residual Risks

| Risk | Mitigation | Residual |
|------|------------|----------|
| Subtle semantic attacks | Human review for high-risk | Low |
| Coordinated multi-rule attacks | Rate limiting + scope limits | Low |
| Social engineering of reviewers | Reviewer training | Medium |
| Novel attack patterns | Continuous monitoring | Medium |

---

## XIV. IMPLEMENTATION NOTES

### A. Validation Order

```
1. Parse request JSON
2. Validate author identity
3. Check author credentials
4. Load domain/preset constraints
5. Validate intent declaration
6. Validate justification
7. Validate risk assessment
8. Apply effective constraints
9. For each proposed rule:
   a. Schema validation
   b. Constraint validation
   c. Safety validation
   d. Semantic validation
   e. Domain validation
10. Determine review mode
11. Execute appropriate path
12. Generate result
13. Write audit log
14. Return result
```

### B. Performance Requirements

| Operation | Max Latency |
|-----------|-------------|
| Full validation (5 rules) | 500ms |
| Schema validation (1 rule) | 50ms |
| Authority check | 10ms |
| Audit log write | 100ms |

### C. Concurrency

- Requests are processed independently
- No shared mutable state
- Audit writes are atomic
- Rule activation is transactional

---

## XV. VERSION HISTORY

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-01-05 | Initial hardened release |

---

**END OF CONTRACT**

This contract is the **only** valid interface for rule authoring.

Any system accepting rules through other means is **non-compliant**.
