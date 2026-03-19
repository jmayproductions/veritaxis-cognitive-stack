# ITT++ CONFLICT RESOLUTION STRATEGY FRAMEWORK
**Version:** 1.0  
**Status:** Canonical Specification  
**Date:** January 5, 2026

**Authority:** This specification defines conflict resolution behavior for all ITT++ implementations.

---

## I. STRATEGY INTERFACE CONTRACT

### A. Input Contract

Every conflict resolution strategy MUST accept the following inputs:

```
ConflictInput {
  active_rules: ActivatedRule[]
  context: EvaluationContext
  overrides: Override[]
  conflict_metadata: ConflictMetadata
}

ActivatedRule {
  rule_id: string
  priority: integer
  priority_group: string | null
  confidence: number (0-1)
  decision: Decision
  conditions_met: string[]
}

ConflictMetadata {
  conflict_id: string
  detection_timestamp: ISO8601
  conflict_type: string  // "decision_type", "payload", "domain_specific"
  domain: string | null
}
```

### B. Output Contract

Every strategy MUST return:

```
ConflictResolution {
  winners: string[]           // Rule IDs that won
  suppressed: string[]        // Rule IDs that lost
  strategy_name: string       // Which strategy was used
  reason_code: string         // Machine-readable reason
  explanation: object         // Structured explanation
  confidence_impact: number   // 0-1, how resolution affects confidence
  deterministic: boolean      // Was resolution deterministic?
}
```

### C. Determinism Guarantee

For identical inputs, a strategy MUST produce:
- Identical `winners` array (same order)
- Identical `suppressed` array (same order)
- Identical `reason_code`
- Identical `confidence_impact`

**No randomness. No timestamps in logic. No external calls.**

---

## II. BUILT-IN STRATEGY SPECIFICATIONS

### Strategy 1: `priority`

**Purpose:** Highest priority rule wins. Simple, deterministic hierarchy.

**Behavior:**

1. **Sort Rules:**
   - Group by `priority_group` (if present)
   - Within group, sort by `priority` (descending)
   - Tiebreaker: `confidence` (descending)
   - Final tiebreaker: `rule_id` (lexicographic)

2. **Select Winner:**
   - First rule in sorted list wins

3. **Suppression:**
   - All other rules are suppressed

4. **Confidence Impact:**
   - Winner's confidence becomes aggregate confidence
   - No averaging

**Reason Codes:**
- `PRIORITY_WINNER` - Rule had highest priority
- `PRIORITY_TIE_CONFIDENCE` - Tie broken by confidence
- `PRIORITY_TIE_ID` - Tie broken by rule ID

**Example:**

```json
{
  "input": {
    "active_rules": [
      {"rule_id": "R1", "priority": 100, "confidence": 0.9},
      {"rule_id": "R2", "priority": 50, "confidence": 0.95}
    ]
  },
  "output": {
    "winners": ["R1"],
    "suppressed": ["R2"],
    "strategy_name": "priority",
    "reason_code": "PRIORITY_WINNER",
    "explanation": {
      "winner_priority": 100,
      "suppressed_priorities": [50]
    },
    "confidence_impact": 0.9,
    "deterministic": true
  }
}
```

**Edge Cases:**
- If all rules have same priority → use confidence
- If priority is negative → treat as 0
- If priority is missing → treat as 0

---

### Strategy 2: `confidence`

**Purpose:** Highest confidence rule wins. Quality over rank.

**Behavior:**

1. **Priority Floor (Optional):**
   - If `min_priority_threshold` set, filter rules below threshold
   - Default: no filtering

2. **Sort Rules:**
   - Sort by `confidence` (descending)
   - Tiebreaker: `priority` (descending)
   - Final tiebreaker: `rule_id` (lexicographic)

3. **Select Winner:**
   - First rule in sorted list wins

4. **Confidence Impact:**
   - Winner's confidence becomes aggregate confidence

**Configuration:**
```json
{
  "strategy": "confidence",
  "config": {
    "min_priority_threshold": 50,  // Optional: ignore low-priority rules
    "min_confidence_delta": 0.05    // Optional: require 5% confidence gap
  }
}
```

**Reason Codes:**
- `CONFIDENCE_WINNER` - Rule had highest confidence
- `CONFIDENCE_TIE_PRIORITY` - Tie broken by priority
- `CONFIDENCE_INSUFFICIENT_DELTA` - Winner not sufficiently more confident
- `CONFIDENCE_BELOW_THRESHOLD` - All rules filtered by priority floor

**Example:**

```json
{
  "input": {
    "active_rules": [
      {"rule_id": "R1", "priority": 50, "confidence": 0.95},
      {"rule_id": "R2", "priority": 100, "confidence": 0.85}
    ]
  },
  "output": {
    "winners": ["R1"],
    "suppressed": ["R2"],
    "strategy_name": "confidence",
    "reason_code": "CONFIDENCE_WINNER",
    "explanation": {
      "winner_confidence": 0.95,
      "suppressed_confidences": [0.85],
      "confidence_delta": 0.10
    },
    "confidence_impact": 0.95,
    "deterministic": true
  }
}
```

**Edge Cases:**
- If confidence is missing → treat as 0.0
- If confidence > 1.0 → clamp to 1.0
- If confidence < 0.0 → treat as 0.0

---

### Strategy 3: `override`

**Purpose:** Manual or system overrides bypass normal resolution.

**Behavior:**

1. **Check Overrides:**
   - Scan `overrides` array for active entries
   - Match `target_rule_id` against conflicting rules
   - Check `active` flag and `expires_at` timestamp

2. **Apply Override:**
   - If override targets `*` (wildcard) → suppress all rules
   - If override targets specific rule → that rule wins
   - Multiple overrides → highest priority override wins

3. **Audit:**
   - Log `override_id`, `authority`, `reason`

4. **Confidence Impact:**
   - Override confidence = 1.0 (absolute certainty)

**Reason Codes:**
- `OVERRIDE_APPLIED` - Override forced resolution
- `OVERRIDE_WILDCARD` - Global override suppressed all
- `OVERRIDE_EXPIRED` - Override was expired
- `OVERRIDE_INACTIVE` - Override was disabled

**Example:**

```json
{
  "input": {
    "active_rules": [
      {"rule_id": "R1", "priority": 100, "confidence": 0.9},
      {"rule_id": "R2", "priority": 50, "confidence": 0.8}
    ],
    "overrides": [
      {
        "id": "OVR1",
        "target_rule_id": "R2",
        "active": true,
        "authority": "admin@example.com",
        "reason": "Executive decision"
      }
    ]
  },
  "output": {
    "winners": ["R2"],
    "suppressed": ["R1"],
    "strategy_name": "override",
    "reason_code": "OVERRIDE_APPLIED",
    "explanation": {
      "override_id": "OVR1",
      "authority": "admin@example.com",
      "target_rule": "R2",
      "natural_winner": "R1"
    },
    "confidence_impact": 1.0,
    "deterministic": true
  }
}
```

**Edge Cases:**
- Multiple overrides on same rule → newest wins (by timestamp)
- Override on non-conflicting rule → ignored
- Expired override → fallback to next strategy

---

### Strategy 4: `consensus`

**Purpose:** Allow multiple rules to win. For recommendation systems.

**Behavior:**

1. **Filter by Threshold:**
   - Only rules with `confidence >= min_consensus_confidence` qualify
   - Default threshold: 0.7

2. **Select Top N:**
   - Sort by `confidence` (descending)
   - Take top `max_winners` rules
   - Default `max_winners`: 3

3. **Compute Aggregate Confidence:**
   - Average confidence of all winners
   - OR weighted average by priority

4. **No Suppression:**
   - Rules below threshold are suppressed
   - Winners co-exist

**Configuration:**
```json
{
  "strategy": "consensus",
  "config": {
    "max_winners": 3,
    "min_consensus_confidence": 0.7,
    "aggregate_method": "average"  // "average" | "weighted"
  }
}
```

**Reason Codes:**
- `CONSENSUS_MULTI_WINNER` - Multiple rules won
- `CONSENSUS_THRESHOLD_MET` - Rules met confidence bar
- `CONSENSUS_CAP_REACHED` - Hit max_winners limit
- `CONSENSUS_INSUFFICIENT` - Not enough qualified rules

**Example:**

```json
{
  "input": {
    "active_rules": [
      {"rule_id": "R1", "priority": 100, "confidence": 0.95},
      {"rule_id": "R2", "priority": 90, "confidence": 0.88},
      {"rule_id": "R3", "priority": 80, "confidence": 0.75},
      {"rule_id": "R4", "priority": 70, "confidence": 0.60}
    ]
  },
  "output": {
    "winners": ["R1", "R2", "R3"],
    "suppressed": ["R4"],
    "strategy_name": "consensus",
    "reason_code": "CONSENSUS_MULTI_WINNER",
    "explanation": {
      "qualified_count": 3,
      "max_winners": 3,
      "threshold": 0.7,
      "winner_confidences": [0.95, 0.88, 0.75]
    },
    "confidence_impact": 0.86,  // (0.95 + 0.88 + 0.75) / 3
    "deterministic": true
  }
}
```

**Edge Cases:**
- If fewer than `max_winners` qualify → return all qualified
- If zero rules qualify → return empty winners, reason `CONSENSUS_INSUFFICIENT`
- If all have same confidence → use priority as tiebreaker

---

### Strategy 5: `deny_by_default`

**Purpose:** Safety-first resolution. If conflict is unclear, block everything.

**Behavior:**

1. **Attempt Primary Resolution:**
   - Try `priority` strategy first
   - Check if winner has `confidence >= safety_threshold`

2. **Evaluate Safety:**
   - If winner confidence < threshold → DENY ALL
   - If priority delta < `min_priority_gap` → DENY ALL
   - If resolution is ambiguous → DENY ALL

3. **Emit Safe Failure:**
   - Return empty `winners`
   - All rules suppressed
   - Special reason code

4. **Confidence Impact:**
   - Always 0.0 (no confidence in denied state)

**Configuration:**
```json
{
  "strategy": "deny_by_default",
  "config": {
    "safety_threshold": 0.8,
    "min_priority_gap": 10,
    "fallback_decision": {
      "type": "block",
      "payload": {"reason": "conflict_unresolved"}
    }
  }
}
```

**Reason Codes:**
- `DENY_LOW_CONFIDENCE` - Winner confidence too low
- `DENY_AMBIGUOUS_PRIORITY` - Priority gap insufficient
- `DENY_UNCLEAR_RESOLUTION` - Could not determine winner safely
- `DENY_SAFETY_OVERRIDE` - Safety policy triggered

**Example:**

```json
{
  "input": {
    "active_rules": [
      {"rule_id": "R1", "priority": 100, "confidence": 0.75},
      {"rule_id": "R2", "priority": 95, "confidence": 0.73}
    ],
    "config": {
      "safety_threshold": 0.8,
      "min_priority_gap": 10
    }
  },
  "output": {
    "winners": [],
    "suppressed": ["R1", "R2"],
    "strategy_name": "deny_by_default",
    "reason_code": "DENY_LOW_CONFIDENCE",
    "explanation": {
      "attempted_winner": "R1",
      "attempted_confidence": 0.75,
      "required_confidence": 0.8,
      "priority_gap": 5,
      "required_gap": 10
    },
    "confidence_impact": 0.0,
    "deterministic": true
  }
}
```

**Edge Cases:**
- If all rules have perfect confidence → allow priority to win
- If domain is marked `safety_critical` → always use this strategy
- If zero rules → return empty winners (not an error)

---

## III. STRATEGY SELECTION LOGIC

### A. Selection Hierarchy

Strategies are chosen in this order:

1. **Override Check First**
   - If active override exists → use `override` strategy
   - Overrides bypass all other logic

2. **Per-Rule Strategy**
   - Each rule can specify `conflict_strategy` field
   - First rule in conflict with explicit strategy → use that
   - Precedence: highest priority rule's preference

3. **Per-Domain Strategy**
   - Configuration can set domain defaults:
     ```json
     {
       "domain_strategies": {
         "moderation": "deny_by_default",
         "pricing": "priority",
         "recommendations": "consensus"
       }
     }
     ```

4. **Global Default**
   - If no rule or domain strategy → use `priority`
   - `priority` is the universal fallback

### B. Strategy Precedence Rules

When multiple strategies are specified:

```
OVERRIDE > RULE_PREFERENCE > DOMAIN_DEFAULT > GLOBAL_DEFAULT
```

**Example:**
- Rule A prefers `confidence`
- Rule B prefers `priority`
- Domain is `moderation` (default: `deny_by_default`)
- **Resolution:** Use Rule A's preference (highest priority rule wins strategy choice)

### C. Fallback Behavior

If a strategy **fails** (throws error, invalid state):

1. Log failure reason
2. Attempt next strategy in precedence chain
3. Ultimate fallback: `priority`
4. If `priority` fails → `deny_by_default`

**Failure is never silent.**

---

## IV. AUDIT & EXPLAINABILITY

### A. Required Audit Fields

Every conflict resolution MUST emit:

```json
{
  "conflict_resolution": {
    "conflict_id": "uuid",
    "timestamp": "ISO8601",
    "strategy_used": "string",
    "strategy_config": "object | null",
    "input_rules": ["rule_id1", "rule_id2"],
    "winners": ["rule_id"],
    "suppressed": ["rule_id"],
    "reason_code": "string",
    "explanation": {
      "primary_factor": "string",
      "tiebreakers": ["string"],
      "confidence_deltas": {"rule_id": 0.1},
      "priority_deltas": {"rule_id": 50}
    },
    "confidence_impact": 0.85,
    "deterministic": true
  }
}
```

### B. Reason Code Registry

All strategies MUST use reason codes from this registry:

**Priority Strategy:**
- `PRIORITY_WINNER`
- `PRIORITY_TIE_CONFIDENCE`
- `PRIORITY_TIE_ID`

**Confidence Strategy:**
- `CONFIDENCE_WINNER`
- `CONFIDENCE_TIE_PRIORITY`
- `CONFIDENCE_INSUFFICIENT_DELTA`
- `CONFIDENCE_BELOW_THRESHOLD`

**Override Strategy:**
- `OVERRIDE_APPLIED`
- `OVERRIDE_WILDCARD`
- `OVERRIDE_EXPIRED`
- `OVERRIDE_INACTIVE`

**Consensus Strategy:**
- `CONSENSUS_MULTI_WINNER`
- `CONSENSUS_THRESHOLD_MET`
- `CONSENSUS_CAP_REACHED`
- `CONSENSUS_INSUFFICIENT`

**Deny-by-Default Strategy:**
- `DENY_LOW_CONFIDENCE`
- `DENY_AMBIGUOUS_PRIORITY`
- `DENY_UNCLEAR_RESOLUTION`
- `DENY_SAFETY_OVERRIDE`

**System Codes:**
- `STRATEGY_FALLBACK` - Fallback strategy used
- `STRATEGY_ERROR` - Strategy execution failed
- `NO_CONFLICT` - Only one rule active

### C. Explanation Payload Structure

The `explanation` object MUST be:
- **Serializable** - JSON-safe types only
- **Deterministic** - Same input = same output
- **Machine-readable** - Parseable by other systems
- **Complete** - Sufficient to replay decision

**Required Fields:**
```json
{
  "explanation": {
    "primary_factor": "priority | confidence | override | consensus | safety",
    "winner_value": 100,
    "suppressed_values": [50, 30],
    "tiebreakers": ["confidence", "rule_id"],
    "overrides_applied": ["override_id"],
    "safety_violations": []
  }
}
```

### D. Replay Capability

Given:
- Original `ConflictInput`
- Strategy name
- Strategy config

An auditor MUST be able to:
1. Re-run the strategy
2. Verify `winners` and `suppressed` match
3. Validate `reason_code`
4. Confirm `deterministic` flag

**No hidden state. No side effects.**

---

## V. DOMAIN-SPECIFIC RECOMMENDATIONS

### A. Content Moderation

**Recommended:** `deny_by_default`

**Rationale:**
- Safety is paramount
- False positives (blocking good content) < false negatives (allowing bad content)
- Ambiguous conflicts should block

**Config:**
```json
{
  "strategy": "deny_by_default",
  "config": {
    "safety_threshold": 0.85,
    "min_priority_gap": 20
  }
}
```

### B. Pricing Engines

**Recommended:** `priority`

**Rationale:**
- Business rules have explicit priority
- Deterministic pricing required
- Revenue rules > discount rules

**Config:**
```json
{
  "strategy": "priority",
  "config": {
    "priority_groups": {
      "compliance": 1000,
      "base_pricing": 800,
      "discounts": 600
    }
  }
}
```

### C. Recommendation Systems

**Recommended:** `consensus`

**Rationale:**
- Multiple recommendations are expected
- Diversity is valuable
- Users benefit from choices

**Config:**
```json
{
  "strategy": "consensus",
  "config": {
    "max_winners": 5,
    "min_consensus_confidence": 0.6,
    "aggregate_method": "weighted"
  }
}
```

### D. Policy Enforcement

**Recommended:** `override` → `priority`

**Rationale:**
- Legal overrides must always win
- Clear policy hierarchy
- Audit trail critical

**Config:**
```json
{
  "strategy": "override",
  "fallback": "priority"
}
```

### E. Agent Decision-Making

**Recommended:** `confidence` → `deny_by_default`

**Rationale:**
- Agent actions based on signal quality
- Low confidence should not execute
- Safety nets required

**Config:**
```json
{
  "strategy": "confidence",
  "config": {
    "min_priority_threshold": 50,
    "min_confidence_delta": 0.1
  },
  "fallback": "deny_by_default"
}
```

---

## VI. IMPLEMENTATION GUIDELINES

### A. Strategy Registration

Engines MUST support:

```python
# Python
strategy_registry.register("custom_strategy", CustomStrategyClass())

# TypeScript
strategyRegistry.register("custom_strategy", new CustomStrategy());
```

### B. Custom Strategies

Developers can implement custom strategies if they:
1. Implement the `ConflictInput` → `ConflictResolution` interface
2. Are deterministic
3. Emit valid reason codes
4. Pass validation suite

### C. Testing Requirements

Each strategy MUST pass:

1. **Determinism Test**
   - Same input → same output (100 runs)

2. **Tiebreaker Test**
   - Identical priorities → confidence breaks tie
   - Identical confidence → rule_id breaks tie

3. **Edge Case Tests**
   - Single rule (no conflict)
   - All rules identical
   - Missing fields
   - Invalid data

4. **Audit Test**
   - Output is serializable
   - Reason codes are valid
   - Explanation is complete

### D. Performance Requirements

Conflict resolution MUST:
- Complete in < 10ms for 100 rules
- Scale linearly O(n log n)
- Not allocate excessive memory

---

## VII. FORBIDDEN BEHAVIORS

### ❌ NEVER Do This

1. **Use Randomness**
   - No `Math.random()`, `random.choice()`, etc.
   - Breaks determinism

2. **Call External Services**
   - No HTTP requests
   - No database queries
   - Breaks evaluation purity

3. **Use Current Time in Logic**
   - Only use `context.timestamp`
   - Breaks replay

4. **Mutate Input**
   - Inputs are immutable
   - Create new objects

5. **Silent Failures**
   - Always return valid `ConflictResolution`
   - Always emit reason code

6. **Prose Explanations**
   - Use structured data, not sentences
   - Machine-readable only

---

## VIII. VALIDATION CHECKLIST

Before deploying a strategy implementation:

- [ ] Determinism verified (100+ runs)
- [ ] All reason codes documented
- [ ] Edge cases handled
- [ ] Audit output tested
- [ ] Performance benchmarked
- [ ] Python/TypeScript parity confirmed
- [ ] Safety domains tested
- [ ] Replay capability verified
- [ ] No external dependencies
- [ ] No randomness

---

## IX. FUTURE STRATEGIES (Reserved)

The following strategy names are **reserved** for future use:

- `weighted_voting` - Rules vote with confidence weights
- `round_robin` - Rotate winner (stateful, special use)
- `ml_resolver` - Learned conflict resolution (research)
- `domain_expert` - Custom domain-specific logic hooks

**Do not implement these without RFC approval.**

---

## X. AUTHORITY & VERSIONING

**This specification is canonical.**

Changes require:
1. RFC with justification
2. Proof of determinism
3. Backward compatibility or migration path
4. Python + TypeScript implementation

**Version:** 1.0.0  
**Effective:** January 5, 2026  
**Status:** Locked

---

**END OF SPECIFICATION**

All ITT++ engine implementations MUST conform to this document.
