# ITT++ VISUAL DECISION TRACE INSPECTOR
**Version:** 1.0  
**Classification:** Forensics-Grade Observability  
**Date:** January 5, 2026

**Mode:** Read-Only | No Execution | No Modification

---

## PREAMBLE

This specification defines a **Visual Decision Trace Inspector** for the ITT++ engine.

**Purpose:** Enable engineers, auditors, and operators to understand, verify, and trust engine decisions without reading code.

**Invariant:** The inspector NEVER modifies state. It is a forensic lens, not a control plane.

---

## I. CORE DESIGN PRINCIPLES

### Read-Only Guarantee

```
FORBIDDEN_OPERATIONS = [
  "edit_rule",
  "create_rule",
  "delete_rule",
  "create_override",
  "modify_override",
  "re-execute",
  "simulate",
  "approve",
  "reject"
]
```

The inspector has **no write path** to any ITT++ component.

### Schema-First Consumption

The inspector consumes only:
- `InspectorInput` (defined below)
- No external queries
- No hidden joins
- No inferred state

### Determinism Requirement

For identical `InspectorInput`:
- Identical trace rendering
- Identical node positions in graphs
- Identical ordering of elements
- Identical diff results

### Forensics Completeness

Every decision must trace to:
- Signals that informed it
- Rules that activated
- Conflicts that occurred
- Strategy that resolved
- Overrides that applied

**Nothing disappears. Nothing is summarized away.**

---

## II. DATA CONTRACT

### InspectorInput

```
InspectorInput {
  metadata: RunMetadata
  context: EvaluationContext
  signals: Signal[]
  rules: Rule[]
  overrides: Override[]
  engine_result: EngineResult
  validation_report: ValidationReport
  timing: TimingData
}
```

### RunMetadata

```
RunMetadata {
  run_id: string                    // UUID of this evaluation
  engine_version: string            // Engine version used
  schema_version: string            // Schema version
  preset_version: string            // Preset version
  rules_snapshot_id: string         // Rule set version
  timestamp: ISO8601                // When evaluation occurred
  environment: string               // "production", "staging", "test"
  replay_safe: boolean              // Can this run be replayed?
}
```

### EvaluationContext

```
EvaluationContext {
  domain: string
  preset: string
  user_id: string | null
  session_id: string | null
  content_id: string | null
  request_source: string
  timestamp: ISO8601
  custom_context: object
}
```

### Signal (with inspection metadata)

```
Signal {
  id: string
  type: string
  value: any
  confidence: number
  source: string
  timestamp: ISO8601
  
  // Inspection-specific
  _usage: SignalUsage
}

SignalUsage {
  used_by_rules: string[]           // Rule IDs that referenced this signal
  contributed_to_decision: boolean  // Did this signal affect outcome?
  usage_weight: number              // 0-1, how much it contributed
  ignored_reason: string | null     // Why ignored, if applicable
}
```

### Rule (with evaluation trace)

```
Rule {
  id: string
  name: string
  priority: integer
  priority_group: string
  confidence_floor: number
  conditions: Condition[]
  decision: Decision
  enabled: boolean
  
  // Inspection-specific
  _evaluation: RuleEvaluation
}

RuleEvaluation {
  activated: boolean
  final_confidence: number
  condition_results: ConditionResult[]
  status: "triggered" | "suppressed" | "overridden" | "inactive" | "failed_conditions"
  suppression_reason: string | null
  override_id: string | null
  conflict_id: string | null
}

ConditionResult {
  condition_index: integer
  signal_id: string
  operator: string
  expected_value: any
  actual_value: any
  passed: boolean
  weight: number
  confidence_contribution: number
}
```

### Override (with application trace)

```
Override {
  id: string
  target_rule_id: string
  active: boolean
  authority: string
  reason: string
  created_at: ISO8601
  expires_at: ISO8601 | null
  scope: OverrideScope
  
  // Inspection-specific
  _application: OverrideApplication
}

OverrideApplication {
  applied: boolean
  applied_reason: string | null     // "active_match", "expired", "scope_mismatch", "inactive"
  affected_rules: string[]
  evaluation_impact: string         // "rule_forced_win", "rule_suppressed", "no_effect"
}
```

### EngineResult (full trace)

```
EngineResult {
  decisions: Decision[]
  confidence: number
  conflicts: Conflict[]
  audit: AuditTrail
  safe_failure: SafeFailure | null
}

Conflict {
  conflict_id: string
  involved_rules: string[]
  conflict_type: string
  strategy_used: string
  strategy_config: object
  winners: string[]
  suppressed: string[]
  reason_code: string
  explanation: object
  confidence_impact: number
}

SafeFailure {
  triggered: boolean
  failure_type: string
  reason: string
  fallback_decision: Decision
  original_state: object
}
```

### ValidationReport

```
ValidationReport {
  schema_valid: boolean
  schema_errors: SchemaError[]
  preset_compliant: boolean
  preset_violations: PresetViolation[]
  strategy_compliant: boolean
  strategy_violations: StrategyViolation[]
  invariants_passed: boolean
  invariant_failures: InvariantFailure[]
}

SchemaError {
  path: string
  message: string
  severity: "error" | "warning"
}

PresetViolation {
  rule_id: string
  violation_type: string
  expected: any
  actual: any
}

StrategyViolation {
  conflict_id: string
  strategy_attempted: string
  reason: string
}

InvariantFailure {
  invariant_name: string
  expected: string
  actual: string
  severity: "error" | "warning" | "critical"
}
```

### TimingData

```
TimingData {
  total_ms: number
  signal_extraction_ms: number
  condition_evaluation_ms: number
  conflict_detection_ms: number
  conflict_resolution_ms: number
  override_application_ms: number
  output_generation_ms: number
}
```

---

## III. INSPECTOR MODULES

### Module 1: Run Overview Panel

**Purpose:** Immediate orientation for any inspection session.

**Display Elements:**

| Field | Source | Format |
|-------|--------|--------|
| Run ID | `metadata.run_id` | Monospace, copyable |
| Timestamp | `metadata.timestamp` | ISO8601 + relative ("3 hours ago") |
| Domain | `context.domain` | Badge |
| Preset | `context.preset` | Badge + version |
| Environment | `metadata.environment` | Color-coded badge |
| Engine Version | `metadata.engine_version` | Monospace |

**Decision Summary:**

```
DecisionSummary {
  primary_decision: {
    type: string
    payload_preview: string (truncated)
    confidence: number (displayed as percentage)
  }
  additional_decisions: integer (if multi-decision)
  safe_failure_active: boolean
  safe_failure_type: string | null
}
```

**Status Indicators:**

| Indicator | Condition | Display |
|-----------|-----------|---------|
| 🟢 Normal | No failures, no overrides | Green |
| 🟡 Override Active | Any override applied | Yellow |
| 🟠 Low Confidence | confidence < preset.floor | Orange |
| 🔴 Safe Failure | safe_failure.triggered | Red |
| ⚫ Validation Failed | validation_report has errors | Black |

**Interaction:**
- Click any element to jump to relevant module
- All IDs are copyable
- Hover shows full values

---

### Module 2: Signal Timeline

**Purpose:** Show what the engine knew at evaluation time.

**Layout:** Vertical timeline, newest first

**Per-Signal Display:**

```
SignalCard {
  header: {
    signal_id: string
    signal_type: badge
    confidence: percentage bar
  }
  
  body: {
    value: formatted based on type
    source: string
    timestamp: ISO8601
  }
  
  usage_indicator: {
    status: "used" | "partially_used" | "ignored"
    color: green | yellow | gray
    downstream_count: integer
  }
  
  expandable: {
    used_by_rules: RuleReference[]
    contribution_breakdown: ConditionContribution[]
  }
}
```

**Usage Classification:**

| Status | Criteria |
|--------|----------|
| **Used** | Referenced by ≥1 activated rule, contributed to decision |
| **Partially Used** | Referenced by rules, but rules were suppressed/overridden |
| **Ignored** | Not referenced by any rule, or confidence too low |

**Signal → Rule Tracing:**

```
For each signal:
  rules_referencing = filter(rules, r => r.conditions.any(c => c.signal_id == signal.id))
  
  For each rule in rules_referencing:
    show: {
      rule_id
      rule_name
      condition_that_used_signal
      pass/fail status
      contribution_weight
    }
```

**Filtering:**
- By usage status
- By signal type
- By confidence range
- By source

---

### Module 3: Rule Evaluation Graph

**Purpose:** Show complete rule activation/suppression tree.

**Primary View:** Directed graph

**Node Types:**

```
RuleNode {
  id: rule.id
  label: rule.name
  priority: rule.priority
  priority_group: rule.priority_group
  confidence: rule._evaluation.final_confidence
  status: rule._evaluation.status
  
  visual: {
    shape: rectangle
    color: status_color_map[status]
    border: priority_group_color_map[priority_group]
    size: proportional to priority
  }
}

status_color_map = {
  "triggered": green,
  "suppressed": orange,
  "overridden": purple,
  "inactive": gray,
  "failed_conditions": red
}
```

**Edge Types:**

| Edge | From | To | Meaning |
|------|------|----|---------| 
| Conflict | Rule A | Rule B | These rules conflicted |
| Suppression | Winner | Loser | Winner suppressed loser |
| Override | Override | Rule | Override affected rule |
| Dependency | Rule | Signal | Rule used signal |

**Expand/Collapse Behavior:**

```
Collapsed View:
  - Show only activated rules
  - Group suppressed rules as single node with count
  - Hide failed-condition rules

Expanded View (per rule):
  - All conditions visible
  - Each condition shows: signal_id, operator, expected, actual, pass/fail
  - Weight contribution bar
  - Confidence calculation breakdown

Full Expansion:
  - All rules visible regardless of status
  - All edges visible
  - All conditions visible
```

**Rule Detail Panel:**

```
RuleDetailPanel {
  header: {
    id: string
    name: string
    status: badge
  }
  
  priority_section: {
    priority: integer
    priority_group: string
    effective_priority: integer (after any adjustments)
  }
  
  confidence_section: {
    confidence_floor: number
    calculated_confidence: number
    confidence_formula: string
    signal_contributions: SignalContribution[]
  }
  
  conditions_section: {
    total_conditions: integer
    passed_conditions: integer
    failed_conditions: integer
    
    condition_list: [
      {
        index: integer
        signal_id: string (linked)
        operator: string
        expected: any
        actual: any
        result: pass/fail
        weight: number
      }
    ]
  }
  
  decision_section: {
    type: string
    payload: object (collapsible)
  }
  
  status_section: {
    final_status: string
    reason: string
    related_conflict_id: string | null (linked)
    related_override_id: string | null (linked)
  }
}
```

---

### Module 4: Conflict Resolution Viewer

**Purpose:** Make conflict resolution transparent and auditable.

**Layout:** Conflict-centric, one panel per conflict

**Conflict Card:**

```
ConflictCard {
  header: {
    conflict_id: string
    conflict_type: string
    involved_rule_count: integer
    strategy_used: badge
  }
  
  participants: {
    table: [
      { rule_id, priority, confidence, status: "winner" | "suppressed" }
    ]
    sorted_by: resolution_order
  }
  
  resolution_detail: {
    strategy_name: string
    strategy_config: object
    reason_code: string
    explanation: object (formatted)
  }
  
  outcome: {
    winners: RuleReference[]
    suppressed: RuleReference[]
    confidence_impact: number
  }
  
  audit_proof: {
    inputs_snapshot: object
    deterministic: boolean
    replay_command: string (copyable)
  }
}
```

**Resolution Visualization:**

```
Visual: Tournament bracket style

Round 1:
  Rule A (priority: 100, confidence: 0.9) ─┐
                                           ├─► Rule A (winner)
  Rule B (priority: 80, confidence: 0.85) ─┘   reason: PRIORITY_WINNER

Round 2 (if multi-stage):
  Rule A (winner from R1) ─┐
                           ├─► Rule A (final winner)
  Rule C (priority: 100, confidence: 0.95) ─┘
                               reason: PRIORITY_TIE_CONFIDENCE
```

**Input/Output Comparison:**

| Input | Value | Notes |
|-------|-------|-------|
| Rule A priority | 100 | Highest |
| Rule A confidence | 0.90 | Tiebreaker candidate |
| Rule B priority | 80 | Lower |
| Rule B confidence | 0.85 | Not considered |
| Strategy | priority | Preset default |

| Output | Value |
|--------|-------|
| Winner | Rule A |
| Suppressed | Rule B |
| Reason Code | PRIORITY_WINNER |
| Confidence Impact | 0.90 |

**Reason Code Reference:**

Display inline definition for each reason code:

```
PRIORITY_WINNER: "Rule had highest priority among conflicting rules"
PRIORITY_TIE_CONFIDENCE: "Priority tied; confidence used as tiebreaker"
CONFIDENCE_WINNER: "Rule had highest confidence (strategy: confidence)"
OVERRIDE_APPLIED: "Manual override forced this outcome"
```

---

### Module 5: Override Trace Panel

**Purpose:** Make overrides visible, heavy, and accountable.

**Design Philosophy:** Overrides should feel consequential, not casual.

**Override List View:**

```
OverrideListView {
  summary: {
    total_overrides: integer
    active_overrides: integer
    applied_overrides: integer
    expired_overrides: integer
  }
  
  override_list: OverrideCard[]
  
  filters: {
    status: ["active", "expired", "all"]
    applied: ["applied", "not_applied", "all"]
    authority: string[]
  }
}
```

**Override Card:**

```
OverrideCard {
  visual_weight: HEAVY  // Large, distinct, cannot be missed
  
  header: {
    override_id: string
    status: "ACTIVE" | "EXPIRED" (large badge)
    authority: string (prominent display)
  }
  
  target_section: {
    target_rule_id: string (linked)
    target_rule_name: string
    scope: object
    wildcard: boolean (if true, show warning)
  }
  
  timing_section: {
    created_at: ISO8601
    expires_at: ISO8601 | "NEVER" (warning if never)
    duration: human readable
    time_remaining: human readable | "EXPIRED"
    age: human readable
  }
  
  application_section: {
    applied: boolean
    applied_reason: string
    affected_rules: string[] (linked)
    evaluation_impact: string
  }
  
  justification_section: {
    reason: string (full text, not truncated)
    authority_chain: string[] (if delegated)
  }
  
  warnings: [
    { type: "WILDCARD", message: "This override affects ALL rules" },
    { type: "NO_EXPIRY", message: "This override has no expiration" },
    { type: "LONG_DURATION", message: "Override active for >7 days" },
    { type: "HIGH_IMPACT", message: "Override suppressed {n} rules" }
  ]
}
```

**Override Impact Visualization:**

```
Before Override:
  Rule A would win (priority: 100, confidence: 0.9)
  Rule B would lose (priority: 80)

After Override:
  Override OVR-123 targets Rule B
  Rule B forced to win
  Rule A suppressed

Impact Delta:
  Decision changed: allow → block
  Confidence changed: 0.9 → 1.0 (override forces certainty)
  Natural winner suppressed: Rule A
```

**Warning Severity:**

| Warning | Severity | Display |
|---------|----------|---------|
| Wildcard | 🔴 Critical | Red banner, requires acknowledgment |
| No Expiry | 🟠 High | Orange banner |
| >7 days | 🟡 Medium | Yellow indicator |
| >3 rules affected | 🟡 Medium | Yellow indicator |
| Expired but recently active | 🔵 Info | Blue indicator |

---

### Module 6: Audit & Invariants Panel

**Purpose:** Prove system integrity at a glance.

**Validation Status Board:**

```
ValidationStatusBoard {
  overall_status: "PASS" | "WARN" | "FAIL"
  
  checks: [
    {
      name: "Schema Validation"
      status: pass/fail
      details: SchemaError[] | null
    },
    {
      name: "Preset Compliance"
      status: pass/fail
      details: PresetViolation[] | null
    },
    {
      name: "Strategy Allowlist"
      status: pass/fail
      details: StrategyViolation[] | null
    },
    {
      name: "Invariant Checks"
      status: pass/fail
      details: InvariantFailure[] | null
    },
    {
      name: "Override Limits"
      status: pass/fail
      details: string | null
    },
    {
      name: "Domain Isolation"
      status: pass/fail
      details: string | null
    }
  ]
}
```

**Invariant Definitions:**

| Invariant | Check | Expected |
|-----------|-------|----------|
| Single decision (non-consensus) | `decisions.length == 1` if strategy != consensus | True |
| Confidence in range | `0 <= confidence <= 1` | True |
| Winner exists in conflict | `conflict.winners ⊆ conflict.involved_rules` | True |
| No orphan suppression | Every suppressed rule has a conflict | True |
| Override authority valid | Override authority in allowed list | True |
| Strategy allowed | Strategy in preset.allowed_strategies | True |
| Priority ceiling | All rule priorities <= preset.max_priority | True |

**Failure Detail Panel:**

```
FailureDetailPanel {
  failure: InvariantFailure
  
  display: {
    invariant_name: string
    severity: badge
    expected: string
    actual: string
    affected_rules: string[]
    affected_conflicts: string[]
    
    diagnostic: {
      possible_causes: string[]
      recommended_investigation: string[]
      related_documentation: string[]
    }
  }
}
```

**Safe-Failure Trace:**

```
SafeFailureTrace {
  triggered: boolean
  
  if triggered:
    failure_type: string
    reason: string
    original_intent: object
    fallback_decision: Decision
    
    trace: {
      step_where_failed: string
      last_valid_state: object
      error_details: string
    }
}
```

---

### Module 7: Comparative Diff Mode

**Purpose:** Detect drift between runs, versions, or rule sets.

**Comparison Types:**

| Type | Left | Right | Use Case |
|------|------|-------|----------|
| Time Diff | Run at T1 | Run at T2 | Same input, different times |
| Version Diff | Engine V1 | Engine V2 | Engine upgrade validation |
| Rule Set Diff | Rules V1 | Rules V2 | Rule change impact |
| Environment Diff | Production | Staging | Pre-deploy verification |

**Diff Input:**

```
DiffInput {
  left: InspectorInput
  right: InspectorInput
  comparison_type: string
  ignore_fields: string[]  // Fields to exclude from diff
}
```

**Diff Output:**

```
DiffOutput {
  summary: {
    overall_status: "identical" | "minor_changes" | "significant_changes" | "breaking_changes"
    change_count: integer
    change_categories: { category: count }
  }
  
  decision_diff: DecisionDiff
  confidence_diff: ConfidenceDiff
  activation_diff: ActivationDiff
  conflict_diff: ConflictDiff
  override_diff: OverrideDiff
}
```

**Decision Diff:**

```
DecisionDiff {
  changed: boolean
  
  left: {
    type: string
    payload_hash: string
  }
  
  right: {
    type: string
    payload_hash: string
  }
  
  diff_details: {
    type_changed: boolean
    payload_changed: boolean
    payload_diff: object  // JSON diff of payloads
  }
}
```

**Confidence Diff:**

```
ConfidenceDiff {
  left_confidence: number
  right_confidence: number
  delta: number
  delta_percent: number
  significance: "negligible" | "minor" | "significant" | "major"
  
  contributing_factors: [
    {
      factor: string  // "signal_confidence", "rule_confidence", "conflict_resolution"
      left_value: number
      right_value: number
      impact: number
    }
  ]
}

significance_thresholds = {
  negligible: delta < 0.01,
  minor: 0.01 <= delta < 0.05,
  significant: 0.05 <= delta < 0.15,
  major: delta >= 0.15
}
```

**Activation Diff:**

```
ActivationDiff {
  newly_activated: string[]      // Rules that activated in right but not left
  newly_deactivated: string[]    // Rules that activated in left but not right
  status_changed: [
    {
      rule_id: string
      left_status: string
      right_status: string
    }
  ]
  confidence_changed: [
    {
      rule_id: string
      left_confidence: number
      right_confidence: number
      delta: number
    }
  ]
}
```

**Conflict Diff:**

```
ConflictDiff {
  new_conflicts: Conflict[]         // Conflicts in right not in left
  resolved_conflicts: Conflict[]    // Conflicts in left not in right
  winner_changes: [
    {
      conflict_id: string
      left_winners: string[]
      right_winners: string[]
    }
  ]
  strategy_changes: [
    {
      conflict_id: string
      left_strategy: string
      right_strategy: string
    }
  ]
}
```

**Visual Diff Display:**

```
Side-by-Side View:
┌─────────────────────────┬─────────────────────────┐
│ LEFT (Run A)            │ RIGHT (Run B)           │
├─────────────────────────┼─────────────────────────┤
│ Decision: allow         │ Decision: block         │ ← CHANGED
│ Confidence: 0.85        │ Confidence: 0.72        │ ← CHANGED
│ Winner: Rule-A          │ Winner: Rule-B          │ ← CHANGED
│ Strategy: priority      │ Strategy: priority      │
│ Overrides: 0            │ Overrides: 1            │ ← CHANGED
└─────────────────────────┴─────────────────────────┘

Change Summary:
- Decision type changed: allow → block
- Confidence decreased by 0.13 (15%)
- Different rule won conflict
- 1 new override applied
```

**Semantic-Only Diff:**

The diff MUST be semantic, not textual:

| ✅ Semantic Diff | ❌ Textual Diff |
|------------------|-----------------|
| "Winner changed from Rule-A to Rule-B" | "Line 47: 'Rule-A' → 'Rule-B'" |
| "Confidence decreased by 0.13" | "confidence: 0.85 → 0.72" |
| "New conflict detected between Rule-X and Rule-Y" | "Added conflict object" |

---

## IV. INTERACTION PATTERNS

### Navigation

| From | To | Trigger |
|------|----|---------| 
| Run Overview | Any module | Click status indicator |
| Signal | Rules using it | Click downstream count |
| Rule | Conflict it's in | Click conflict_id link |
| Conflict | Participating rules | Click rule_id links |
| Override | Target rule | Click target_rule_id |
| Any failure | Audit panel | Click failure badge |

### Filtering

Every list supports filtering by:
- Status
- Type/Category
- ID search
- Time range (where applicable)

### Export

Each module supports export of its data:
- JSON (complete, schema-valid)
- CSV (tabular summary)
- Markdown (human-readable report)

### Replay Command Generation

For any run, generate deterministic replay command:

```
ReplayCommand {
  engine_version: string
  input_hash: string
  command: string
  
  // Example:
  // itt++ replay --input-hash abc123 --engine-version 2.1.0 --verify-output def456
}
```

---

## V. RENDERING RULES

### Ordering

All lists are ordered deterministically:

| Element | Order |
|---------|-------|
| Signals | By timestamp (newest first) |
| Rules | By priority (descending), then by ID |
| Conflicts | By detection order |
| Overrides | By created_at (newest first) |
| Conditions | By index (as defined in rule) |

### Truncation

| Field | Max Display | Expand Action |
|-------|-------------|---------------|
| Payload | 100 chars | Click to expand |
| Reason | 200 chars | Click to expand |
| Condition list | 5 items | "Show all N conditions" |
| Rule list | 10 items | "Show all N rules" |

**Never truncate:**
- IDs
- Status values
- Confidence values
- Timestamps
- Reason codes

### Precision

| Value Type | Display Precision |
|------------|-------------------|
| Confidence | 2 decimal places (0.85) |
| Percentages | 1 decimal place (85.0%) |
| Timestamps | ISO8601 with milliseconds |
| Durations | Human readable + exact ms |

---

## VI. INVARIANTS

### Inspector Invariants

1. **Completeness:** Every rule in input appears in Rule Evaluation Graph
2. **Traceability:** Every decision traces to at least one rule
3. **Conflict Coverage:** Every suppressed rule is in at least one conflict
4. **Override Visibility:** Every override is displayed, active or not
5. **No Hidden State:** All displayed data comes from InspectorInput

### Display Invariants

1. **Order Stability:** Same input → same visual ordering
2. **No Summarization Loss:** Expand always shows more, never less
3. **Link Integrity:** All internal links resolve to valid elements
4. **Export Fidelity:** Export contains all displayed data

---

## VII. FORENSIC QUERIES

The inspector MUST support these forensic queries:

### Query: Why This Decision?

```
Input: decision_id
Output: {
  decision: Decision
  winning_rule: Rule
  signals_used: Signal[]
  conflicts_resolved: Conflict[]
  overrides_applied: Override[]
  confidence_chain: ConfidenceBreakdown
}
```

### Query: Why Was This Rule Suppressed?

```
Input: rule_id
Output: {
  rule: Rule
  suppression_type: "conflict_loss" | "override" | "failed_conditions" | "inactive"
  
  if conflict_loss:
    conflict: Conflict
    winner: Rule
    reason_code: string
  
  if override:
    override: Override
    authority: string
  
  if failed_conditions:
    failed_conditions: ConditionResult[]
}
```

### Query: What Changed Between Runs?

```
Input: run_id_left, run_id_right
Output: DiffOutput
```

### Query: Override Impact Analysis

```
Input: override_id
Output: {
  override: Override
  without_override: {
    natural_winner: Rule
    natural_decision: Decision
    natural_confidence: number
  }
  with_override: {
    forced_winner: Rule
    forced_decision: Decision
    forced_confidence: number
  }
  delta: {
    decision_changed: boolean
    confidence_delta: number
    rules_affected: integer
  }
}
```

---

## VIII. AUDIT REPORT GENERATION

### Standard Audit Report

```
AuditReport {
  header: {
    report_id: uuid
    generated_at: ISO8601
    run_id: string
    generator_version: string
  }
  
  executive_summary: {
    decision: string
    confidence: string
    status: string
    warnings: string[]
  }
  
  signal_summary: {
    total: integer
    used: integer
    ignored: integer
  }
  
  rule_summary: {
    total: integer
    activated: integer
    suppressed: integer
    overridden: integer
  }
  
  conflict_summary: {
    total: integer
    strategies_used: string[]
  }
  
  override_summary: {
    total: integer
    applied: integer
    authorities: string[]
  }
  
  validation_summary: {
    schema_valid: boolean
    preset_compliant: boolean
    invariants_passed: boolean
  }
  
  detailed_sections: {
    signals: Signal[]
    rules: Rule[]
    conflicts: Conflict[]
    overrides: Override[]
    validation: ValidationReport
  }
  
  attestation: {
    data_hash: string
    inspector_version: string
    timestamp: ISO8601
  }
}
```

---

## IX. VERSION HISTORY

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-01-05 | Initial forensics-grade specification |

---

**END OF SPECIFICATION**

Trust is earned through transparency. This inspector provides it.
