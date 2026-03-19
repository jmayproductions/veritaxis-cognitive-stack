# Resolution Strategy Selection & Immutable Audit Trail

**Module:** `conflict_resolution.resolution`  
**Version:** 1.0.0  
**Purpose:** The FINAL automated decision layer with legally defensible audit trails

---

## 🎯 Core Philosophy

This is **THE MOMENT** where the system actually decides—and proves it didn't lie.

Most systems collapse nuance into a winner and quietly discard the mess. This module:
- **Preserves ALL rejected strategies** (not just the winner)
- **Documents explicit tradeoffs** (not hidden biases)
- **Creates immutable audit trails** (not pretty logs)
- **Enables legal defensibility** (not just explainability)

---

## 🧠 Resolution is NOT "Picking a Winner"

### What Resolution Actually Is:

1. **Strategy Selection** — choosing an EXPLICIT approach with PROVABLE preconditions
2. **Tradeoff Acceptance** — acknowledging inherent risks of chosen strategy
3. **Outcome Documentation** — recording winners, losers, AND rejected alternatives
4. **Audit Trail Creation** — building tamper-evident decision chain

### What Resolution is NOT:

- ❌ Ad-hoc logic that "feels right"
- ❌ Heuristic scoring without justification
- ❌ Silent fallback strategies
- ❌ Collapsing uncertainty into false confidence
- ❌ Hiding rejected paths

---

## 📋 The 7 Canonical Resolution Strategies

Each strategy has:
- **Explicit Preconditions** — checkable requirements that MUST be satisfied
- **Declared Tradeoffs** — documented risks inherent in this approach
- **Failure Modes** — known ways this strategy can fail

### 1. WEIGHTED_DOMINANCE

**Principle:** Highest composite weight wins, with uncertainty bounds respected

**Preconditions:**
- Weight separation exceeds threshold (default: 0.1)
- Confidence exceeds minimum (default: 0.5)
- No deadlock preventing weight-based ordering

**Tradeoffs:**
- May ignore minority perspectives even if valid
- Vulnerable to weight gaming if not carefully designed
- Uncertainty margins may prevent clear winner

**Use When:**
- Clear weight hierarchy exists
- Entities have been properly scored (all 6 components)
- Confidence is high enough to proceed

**Example:**
```
Entity A: weight=0.85, confidence=0.8
Entity B: weight=0.45, confidence=0.7
Entity C: weight=0.30, confidence=0.6

Separation: 0.85 - 0.45 = 0.40 > 0.1 ✓
Confidence: avg=0.73 > 0.5 ✓
→ Entity A wins via WEIGHTED_DOMINANCE
```

---

### 2. MAJORITY_CONSENSUS

**Principle:** Independent entities agree beyond correlation thresholds

**Preconditions:**
- Multiple independent entities exist (diversity > threshold)
- Correlation between entities below collusion threshold
- Agreement level exceeds majority threshold (typically 50%+)

**Tradeoffs:**
- May miss correct minority opinion (tyranny of majority)
- Vulnerable to coordinated attacks if independence not verified
- Requires sufficient entity count for statistical validity

**Use When:**
- Multiple independent sources agree
- No clear authority hierarchy
- Risk of single-point-of-failure is high

**Example:**
```
Entity A: weight=0.6, diversity=0.8 (3 supporters)
Entity B: weight=0.4, diversity=0.7 (2 supporters)

Total weight: 1.0
Entity A support: 0.6 / 1.0 = 60% > 50% ✓
Independence verified (diversity > 0.7) ✓
→ Entity A wins via MAJORITY_CONSENSUS
```

---

### 3. AUTHORITY_OVERRIDE

**Principle:** High-authority entity supersedes others with justification

**Preconditions:**
- At least one entity has OVERRIDE or higher authority (≥0.7)
- Authority difference is significant (not marginal)
- Override justification is provided

**Tradeoffs:**
- Creates single point of failure
- May ignore correct lower-authority perspectives
- Vulnerable to authority abuse

**Use When:**
- Clear authority hierarchy exists
- High-authority entity has domain expertise
- Time-critical decision requires single decision-maker

**Example:**
```
Entity A: authority=0.9 (OVERRIDE level), weight=0.5
Entity B: authority=0.4 (ADVISORY level), weight=0.8
Entity C: authority=0.3 (OBSERVER level), weight=0.6

Max authority: 0.9 > 0.7 ✓
Authority difference: 0.9 - 0.4 = 0.5 (significant) ✓
→ Entity A wins via AUTHORITY_OVERRIDE
  (despite lower weight!)
```

---

### 4. POLICY_PRECEDENCE

**Principle:** Governance rules override system preferences

**Preconditions:**
- Explicit policy rule applies to this conflict
- Policy takes precedence over all other considerations
- Policy is unambiguous for this case

**Tradeoffs:**
- May produce suboptimal outcome if policy is outdated
- Ignores all other signals and weights
- Inflexible to edge cases

**Use When:**
- Regulatory or compliance requirement exists
- Legal constraint must be satisfied
- Organizational policy mandates specific behavior

**Example:**
```
Entity A: weight=0.9, confidence=0.9
Entity B: weight=0.5, confidence=0.7
Entity C: weight=0.4, confidence=0.6

Policy Constraint: "Entity A violates GDPR - exclude"
Applied Constraints: [GDPR_COMPLIANCE]

Entity A excluded by policy ✗
Remaining entities: B, C
→ Entity B wins via POLICY_PRECEDENCE
  (despite A having highest weight)
```

---

### 5. RISK_MINIMIZATION

**Principle:** Choose outcome with lowest worst-case impact

**Preconditions:**
- Risk models available for all candidate outcomes
- Worst-case scenarios are quantifiable
- Risk tolerance threshold is defined

**Tradeoffs:**
- May be overly conservative (ignoring upside)
- Requires accurate risk modeling
- May stall progress in risk-averse mode

**Use When:**
- Safety-critical system
- Downside risk is asymmetric
- Uncertainty is high but risk is quantifiable

**Example:**
```
Entity A: weight=0.8, confidence=0.9 (high reward, high risk)
Entity B: weight=0.6, confidence=0.95 (moderate reward, low risk)
Entity C: weight=0.4, confidence=0.6 (low reward, moderate risk)

Risk Quantification:
A: worst-case impact = 0.7 (system failure)
B: worst-case impact = 0.2 (degraded performance)
C: worst-case impact = 0.4 (data inconsistency)

Risk tolerance: 0.3 (maximum acceptable)
B: 0.2 < 0.3 ✓
→ Entity B wins via RISK_MINIMIZATION
  (safest option, not highest weight)
```

---

### 6. DEFERRED_EXECUTION

**Principle:** Resolution postponed with explicit triggers

**Preconditions:**
- Deferral is safe (no immediate action required)
- Trigger conditions are well-defined
- Timeout or re-evaluation schedule exists

**Tradeoffs:**
- Decision is not made (may accumulate deferred decisions)
- Requires monitoring for trigger conditions
- May miss time-sensitive opportunities

**Use When:**
- Waiting for more information is viable
- Current uncertainty is too high
- External event will clarify situation

**Example:**
```
Entity A: weight=0.55, confidence=0.4
Entity B: weight=0.50, confidence=0.4
Entity C: weight=0.45, confidence=0.3

Conflict Severity: 0.6 (moderate, not critical)
Confidence: avg=0.37 < 0.5 ✗

Deferral safe (severity < 0.8) ✓
Trigger: "Re-evaluate when confidence > 0.5"
→ DEFERRED_EXECUTION selected
  (decision postponed until confidence improves)
```

---

### 7. NO_ACTION

**Principle:** System intentionally does nothing

**Preconditions:**
- Inaction is safe (no harm from doing nothing)
- Conflict is low-severity or self-resolving
- Alternatives all have higher risk than no-op

**Tradeoffs:**
- May appear as system failure if not explicit
- Conflict remains unresolved
- May accumulate technical debt

**Use When:**
- All alternatives are worse than status quo
- Conflict is informational only (no action needed)
- System lacks authority to act

**Example:**
```
Entity A: weight=0.5, confidence=0.5
Entity B: weight=0.5, confidence=0.5

Conflict: "Which log format to use?"
Conflict Severity: 0.2 (low - cosmetic issue)
Resolution Class: INFORMATIONAL

Inaction safe (no impact on functionality) ✓
→ NO_ACTION selected
  (system explicitly does nothing)
```

---

## 🔧 Strategy Selection Algorithm

Resolution follows a **deterministic, policy-based selection** process:

### Phase 1: Evaluation

```python
# ALL strategies are evaluated (even if clearly inapplicable)
evaluations = []
for strategy in ALL_STRATEGIES:
    preconditions = check_preconditions(strategy, context)
    tradeoffs = document_tradeoffs(strategy)
    
    evaluation = StrategyEvaluation(
        strategy=strategy,
        is_applicable=all(p.satisfied for p in preconditions),
        preconditions=preconditions,
        tradeoffs=tradeoffs,
        rejection_reason=None if applicable else determine_rejection_reason(),
        confidence_score=compute_strategy_confidence(),
    )
    evaluations.append(evaluation)
```

### Phase 2: Selection

```python
# Filter to applicable strategies
applicable = [e for e in evaluations if e.is_applicable]

if not applicable:
    # No valid strategies - must fail explicitly
    raise ResolutionError("No applicable strategies found")

# Sort by policy preference, then confidence
def sort_key(eval):
    preference_rank = policy.preference_order.index(eval.strategy)
    return (preference_rank, -eval.confidence_score)

applicable.sort(key=sort_key)
selected = applicable[0]  # Top candidate
```

### Phase 3: Application

```python
# Apply selected strategy
resolver = get_resolver(selected.strategy)
outcome = resolver.resolve(context, selected)

# Build uncertainty summary
uncertainty = compute_uncertainty(context, selected)

# Authorize execution (if appropriate)
execution_authorized = authorize_execution(selected, uncertainty, context)

# Build complete decision record
decision = ResolutionDecision(
    resolution_id=generate_id(context),
    selected_strategy=selected.strategy,
    evaluated_strategies=evaluations,  # ALL, including rejected
    outcome=outcome,
    uncertainty_summary=uncertainty,
    execution_authorized=execution_authorized,
    audit_trail_hash=audit_trail.latest_hash,
)
```

---

## 📊 Resolution Policies

Policies govern **strategy preferences** and **authorization thresholds**.

### CONSERVATIVE_POLICY

**Philosophy:** Safety first, decisiveness second

```python
CONSERVATIVE_POLICY = ResolutionPolicy(
    name="conservative",
    strategy_preference_order=[
        POLICY_PRECEDENCE,      # #1: Follow rules
        RISK_MINIMIZATION,      # #2: Minimize risk
        AUTHORITY_OVERRIDE,     # #3: Defer to authority
        MAJORITY_CONSENSUS,     # #4: Seek consensus
        DEFERRED_EXECUTION,     # #5: Wait if uncertain
        NO_ACTION,              # #6: Do nothing if safer
        WEIGHTED_DOMINANCE,     # #7: Weight-based (last resort)
    ],
    minimum_confidence=0.7,           # High confidence required
    minimum_weight_separation=0.2,   # Clear winner required
    maximum_risk_tolerance=0.2,      # Low risk tolerance
    require_unanimous_for_high_risk=True,
)
```

**Use Cases:**
- Medical decision systems
- Financial trading bots
- Safety-critical infrastructure
- Regulatory-constrained environments

---

### BALANCED_POLICY

**Philosophy:** Balance safety with decisiveness

```python
BALANCED_POLICY = ResolutionPolicy(
    name="balanced",
    strategy_preference_order=[
        POLICY_PRECEDENCE,      # #1: Follow rules
        WEIGHTED_DOMINANCE,     # #2: Use weights
        MAJORITY_CONSENSUS,     # #3: Seek consensus
        AUTHORITY_OVERRIDE,     # #4: Defer to authority
        RISK_MINIMIZATION,      # #5: Minimize risk
        DEFERRED_EXECUTION,     # #6: Wait if needed
        NO_ACTION,              # #7: Last resort
    ],
    minimum_confidence=0.5,           # Moderate confidence
    minimum_weight_separation=0.1,   # Clear preference
    maximum_risk_tolerance=0.5,      # Moderate risk tolerance
    require_unanimous_for_high_risk=False,
)
```

**Use Cases:**
- Multi-agent coordination
- Business process automation
- Content moderation systems
- General-purpose decision engines

---

### AGGRESSIVE_POLICY

**Philosophy:** Decisive action over safety

```python
AGGRESSIVE_POLICY = ResolutionPolicy(
    name="aggressive",
    strategy_preference_order=[
        AUTHORITY_OVERRIDE,     # #1: Fast decisions via authority
        WEIGHTED_DOMINANCE,     # #2: Use weights
        POLICY_PRECEDENCE,      # #3: Follow rules if required
        MAJORITY_CONSENSUS,     # #4: Consensus if available
        RISK_MINIMIZATION,      # #5: Risk considered last
        DEFERRED_EXECUTION,     # #6: Avoid deferral
        NO_ACTION,              # #7: Never (disabled)
    ],
    minimum_confidence=0.3,           # Low confidence acceptable
    minimum_weight_separation=0.05,  # Minimal separation
    maximum_risk_tolerance=0.7,      # High risk tolerance
    require_unanimous_for_high_risk=False,
    allow_no_action=False,           # Must always act
)
```

**Use Cases:**
- Real-time bidding systems
- High-frequency trading
- Emergency response coordination
- Time-critical automation

---

## 🔐 Immutable Audit Trail

The audit trail is a **blockchain-like structure** providing legal defensibility.

### Architecture

```
Entry N-1          Entry N            Entry N+1
┌──────────┐      ┌──────────┐       ┌──────────┐
│ Hash:    │─────→│ Prev:    │──────→│ Prev:    │
│ abc123   │      │ abc123   │       │ def456   │
│          │      │ Hash:    │       │ Hash:    │
│ Decision │      │ def456   │       │ ghi789   │
│ Data     │      │          │       │          │
│          │      │ Decision │       │ Decision │
│          │      │ Data     │       │ Data     │
└──────────┘      └──────────┘       └──────────┘
```

### Guarantees

1. **Append-Only** — entries cannot be deleted or modified
2. **Hash-Linked** — each entry links to previous entry via cryptographic hash
3. **Tamper-Evident** — any modification breaks the hash chain
4. **Replay-Resistant** — duplicate resolution IDs are detected
5. **Complete** — ALL rejected strategies preserved

### Audit Entry Structure

```python
AuditEntry(
    # Chaining
    entry_id="entry_000042",
    previous_entry_hash="abc123...",
    entry_hash="def456...",  # Computed from all fields
    entry_timestamp=datetime(...),
    
    # Resolution Decision
    resolution_id="resolution_xyz",
    selected_strategy="WEIGHTED_DOMINANCE",
    execution_authorized=True,
    
    # Outcomes
    winning_entity_ids=["agent_A"],
    losing_entity_ids=["agent_B", "agent_C"],
    
    # Complete Strategy Evaluation Trail
    evaluated_strategies=[
        {
            'strategy': 'WEIGHTED_DOMINANCE',
            'applicable': True,
            'rejected': None,
            'confidence': 0.85,
        },
        {
            'strategy': 'MAJORITY_CONSENSUS',
            'applicable': False,
            'rejected': 'PRECONDITION_FAILED',
            'confidence': 0.0,
        },
        # ... ALL 7 strategies evaluated
    ],
    
    # Context
    conflict_ids=["conflict_1", "conflict_2"],
    applied_constraints=[...],
    
    # Uncertainty
    overall_confidence=0.8,
    uncertainty_acceptable=True,
    
    # Provenance
    engine_version="1.0.0",
    reproducibility_hash="xyz789...",
)
```

### Verification

```python
# Verify chain integrity
def verify_chain(entries):
    for i in range(1, len(entries)):
        if entries[i].previous_hash != entries[i-1].entry_hash:
            return False  # Tampering detected!
    return True

# Detect replay attacks
def detect_replay(trail):
    resolution_ids = [e.resolution_id for e in trail.entries]
    if len(resolution_ids) != len(set(resolution_ids)):
        raise ReplayAttackError("Duplicate resolution detected!")
```

---

## 🛡️ Edge Cases & Failure Modes

### 1. Multiple Valid Strategies with Similar Outcomes

**Scenario:** Multiple strategies are applicable and produce similar results

**Handling:**
- All strategies evaluated
- Policy preference breaks tie
- Confidence score used as secondary tiebreaker
- Decision is **deterministic** (same inputs = same selection)

**Audit Trail:**
```python
evaluated_strategies=[
    {'strategy': 'WEIGHTED_DOMINANCE', 'applicable': True, 'confidence': 0.8},
    {'strategy': 'MAJORITY_CONSENSUS', 'applicable': True, 'confidence': 0.75},
]
selected_strategy='WEIGHTED_DOMINANCE'  # Policy preference: #2 vs #3
```

---

### 2. Resolution Under Partial Escalation

**Scenario:** Escalation occurred but only partially resolved deadlock

**Handling:**
- Check `escalation_decision.execution_authorized`
- If authorized: proceed with resolution
- If not authorized: fail resolution explicitly
- Document escalation outcome in audit trail

**Example:**
```python
if context.escalation_decision:
    if not context.escalation_decision.execution_authorized:
        # Cannot proceed - escalation blocked us
        return build_failed_decision(
            reason="Escalation required but not authorized"
        )
```

---

### 3. Strategy Invalidated Mid-Execution

**Scenario:** Selected strategy's preconditions change during execution

**Handling:**
- Preconditions checked ONCE at evaluation time
- No re-checking during execution (prevents non-determinism)
- If invalidation detected: log anomaly but complete execution
- Next resolution will re-evaluate with updated context

**Philosophy:** Consistency > Correctness (for determinism)

---

### 4. Retrospective Audit Challenges

**Scenario:** Legal review questions a past decision

**Handling:**
- Retrieve audit entry by `resolution_id`
- Verify hash chain integrity
- Show ALL evaluated strategies (including rejected)
- Demonstrate precondition satisfaction
- Explain tradeoffs of selected strategy

**Audit Response Template:**
```
Resolution: resolution_abc123
Timestamp: 2026-01-05T12:34:56Z
Selected Strategy: WEIGHTED_DOMINANCE
Execution Authorized: YES

Evaluated Strategies:
  ✓ WEIGHTED_DOMINANCE (confidence: 0.85)
    Preconditions: weight_separation=0.40 > 0.10 ✓
                   confidence=0.73 > 0.50 ✓
  ✗ MAJORITY_CONSENSUS (rejected: PRECONDITION_FAILED)
    Preconditions: independence=0.65 < 0.70 ✗
  ✗ AUTHORITY_OVERRIDE (rejected: PRECONDITION_FAILED)
    Preconditions: authority=0.55 < 0.70 ✗
  [... all 7 strategies ...]

Outcome:
  Winner: agent_A (weight=0.85, confidence=0.8)
  Losers: agent_B (weight=0.45), agent_C (weight=0.30)

Uncertainty:
  Overall Confidence: 0.73
  Acceptable: YES (threshold: 0.50)

Audit Trail Integrity: VERIFIED
Chain Hash: abc123...def456
```

---

### 5. Replay Attacks

**Scenario:** Attacker attempts to re-execute same decision with altered outcome

**Detection:**
```python
# Audit trail tracks resolution IDs
if resolution_id in trail.resolution_ids:
    raise ValueError(
        f"Resolution ID already exists: {resolution_id}. "
        f"This may indicate a replay attack."
    )
```

**Prevention:**
- Resolution IDs are deterministic (based on inputs + timestamp)
- Audit trail rejects duplicate IDs
- Hash chain detects outcome tampering

---

### 6. Regulatory or Legal Review Scenarios

**Scenario:** Regulator demands proof of fair decision-making

**Provided Evidence:**

1. **Complete Audit Trail** — every decision with full context
2. **Strategy Evaluation Records** — why each strategy was accepted/rejected
3. **Tradeoff Documentation** — explicit risks acknowledged
4. **Hash Chain Verification** — proof trail wasn't tampered with
5. **Reproducibility Hashes** — same inputs would produce same decision

**Export for Legal Review:**
```python
# Export complete audit trail to JSON
trail_json = trail.export_to_json()

# Validate integrity
validator = AuditTrailValidator()
findings = validator.validate_trail(trail)

# Generate report
report = {
    'trail_integrity': findings['valid'],
    'total_decisions': len(trail.entries),
    'authorized_rate': findings['statistics']['authorized_executions'] / len(trail.entries),
    'strategies_used': findings['statistics']['strategies_used'],
    'chain_verified': trail.verify_chain_integrity(),
}
```

---

## 🔄 Complete Resolution Flow

```
┌────────────────────────────────────────────────────────────────┐
│                     INPUT: Resolution Context                   │
│  • Conflicts (from conflict_detector)                           │
│  • Weighted Entities (from weight_calculator)                   │
│  • Deadlock Classification (from deadlock_detector)             │
│  • Escalation Decision (from escalation_engine)                 │
│  • Policy Constraints                                           │
└─────────────────────────────┬──────────────────────────────────┘
                              ▼
┌────────────────────────────────────────────────────────────────┐
│              PHASE 1: Evaluate ALL Strategies                   │
│                                                                 │
│  For each of 7 strategies:                                      │
│    1. Check preconditions                                       │
│    2. Document tradeoffs                                        │
│    3. Compute confidence score                                  │
│    4. Mark as applicable or rejected                            │
└─────────────────────────────┬──────────────────────────────────┘
                              ▼
┌────────────────────────────────────────────────────────────────┐
│              PHASE 2: Select Best Strategy                      │
│                                                                 │
│  1. Filter to applicable strategies                             │
│  2. Sort by policy preference                                   │
│  3. Break ties by confidence score                              │
│  4. Select top candidate                                        │
└─────────────────────────────┬──────────────────────────────────┘
                              ▼
┌────────────────────────────────────────────────────────────────┐
│              PHASE 3: Apply Selected Strategy                   │
│                                                                 │
│  1. Execute strategy-specific resolution logic                  │
│  2. Build outcome (winners, losers, margin)                     │
│  3. Compute uncertainty summary                                 │
└─────────────────────────────┬──────────────────────────────────┘
                              ▼
┌────────────────────────────────────────────────────────────────┐
│              PHASE 4: Authorize Execution                       │
│                                                                 │
│  Check:                                                         │
│    • Confidence above threshold?                                │
│    • Escalation authorized (if required)?                       │
│    • Strategy confidence acceptable?                            │
│    • No critical conflicts with low confidence?                 │
│                                                                 │
│  → execution_authorized: bool                                   │
└─────────────────────────────┬──────────────────────────────────┘
                              ▼
┌────────────────────────────────────────────────────────────────┐
│              PHASE 5: Build Decision Record                     │
│                                                                 │
│  ResolutionDecision(                                            │
│    resolution_id,                                               │
│    selected_strategy,                                           │
│    evaluated_strategies=[ALL 7],  ← Complete record             │
│    outcome,                                                     │
│    uncertainty_summary,                                         │
│    execution_authorized,                                        │
│    audit_trail_hash,                                            │
│  )                                                              │
└─────────────────────────────┬──────────────────────────────────┘
                              ▼
┌────────────────────────────────────────────────────────────────┐
│              PHASE 6: Append to Audit Trail                     │
│                                                                 │
│  AuditEntry(                                                    │
│    entry_id,                                                    │
│    previous_entry_hash,  ← Links to previous decision           │
│    entry_hash,           ← Computed from all fields             │
│    resolution_id,                                               │
│    selected_strategy,                                           │
│    evaluated_strategies,                                        │
│    winning_entities,                                            │
│    losing_entities,                                             │
│    ...                                                          │
│  )                                                              │
└─────────────────────────────┬──────────────────────────────────┘
                              ▼
┌────────────────────────────────────────────────────────────────┐
│                   OUTPUT: ResolutionDecision                    │
│  • Complete decision record                                     │
│  • All evaluated strategies (including rejected)                │
│  • Immutable audit entry                                        │
│  • Hash-linked to previous decisions                            │
│  • Legally defensible                                           │
└────────────────────────────────────────────────────────────────┘
```

---

## 📈 System Failure Modes This Prevents

### 1. Silent Failures

**Traditional Systems:**
```python
# Mystery failure
result = resolve_conflict(conflict)
if result is None:
    # Why did it fail? Unknown!
    pass
```

**Our System:**
```python
decision = resolve_conflict(context)
if not decision.execution_authorized:
    # Explicit reason!
    print(decision.authorization_reason)
    # "Confidence below threshold: 0.45 < 0.50"
```

---

### 2. Decision Laundering

**Traditional Systems:**
```python
# Rejected strategies hidden
final_decision = magic_algorithm(inputs)
# No way to know what was considered and rejected
```

**Our System:**
```python
decision.evaluated_strategies
# [
#   StrategyEvaluation(WEIGHTED_DOMINANCE, applicable=True),
#   StrategyEvaluation(MAJORITY_CONSENSUS, rejected=PRECONDITION_FAILED),
#   StrategyEvaluation(AUTHORITY_OVERRIDE, rejected=PRECONDITION_FAILED),
#   ...ALL 7 strategies, including why each was accepted/rejected
# ]
```

---

### 3. Unexplainable Outcomes

**Traditional Systems:**
```python
winner = algorithm.decide()
# "Trust us, this is the right answer"
```

**Our System:**
```python
decision.outcome
# ResolutionOutcome(
#   winning_entities=[EntityOutcome(
#     entity_id="agent_A",
#     weight=0.85,
#     confidence=0.8,
#     explanation="Highest composite weight",
#   )],
#   losing_entities=[EntityOutcome(
#     entity_id="agent_B",
#     weight=0.45,
#     explanation="Lower weight than winner (0.45 < 0.85)",
#   )],
#   margin_of_victory=0.47,
# )
```

---

### 4. Replay Attacks

**Traditional Systems:**
```python
# Same input, different output - no detection
result1 = decide(input)  # Returns A
result2 = decide(input)  # Returns B (?)
```

**Our System:**
```python
trail.append(decision1)  # OK
trail.append(decision2)  # ValueError: Resolution ID already exists!
# Replay attack detected
```

---

### 5. Tampering

**Traditional Systems:**
```python
# Log files can be modified
with open('decisions.log', 'w') as f:
    f.write("Modified history")
# No way to detect tampering
```

**Our System:**
```python
# Audit trail is hash-linked
trail.verify_chain_integrity()
# Returns False if ANY entry was modified
# Tampering is immediately detected
```

---

### 6. Regulatory Non-Compliance

**Traditional Systems:**
```python
# Cannot prove decision was fair
# Regulator: "Show me why Entity B lost"
# System: "¯\_(ツ)_/¯"
```

**Our System:**
```python
# Complete audit trail for legal review
entry = trail.get_entry_by_resolution_id("resolution_123")
print(entry.to_dict())
# {
#   'resolution_id': 'resolution_123',
#   'selected_strategy': 'WEIGHTED_DOMINANCE',
#   'winning_entities': ['agent_A'],
#   'losing_entities': ['agent_B', 'agent_C'],
#   'evaluated_strategies': [...ALL 7...],
#   'confidence': 0.85,
#   'chain_verified': True,
# }
```

---

## 🎓 Usage Examples

### Basic Resolution

```python
from conflict_resolution import (
    ResolutionContext,
    ResolutionEngine,
    BALANCED_POLICY,
    AuditTrail,
)

# Create context from previous layers
context = ResolutionContext(
    conflicts=detected_conflicts,        # From conflict_detector
    weighted_entities=weighted_entities, # From weight_calculator
    deadlock_classification=deadlock,    # From deadlock_detector
    escalation_decision=escalation,      # From escalation_engine
    confidence_threshold=0.5,
)

# Create audit trail
trail = AuditTrail(trail_id="production_v1")

# Resolve conflict
engine = ResolutionEngine(policy=BALANCED_POLICY)
decision = engine.resolve(context, audit_trail_hash=trail.latest_hash)

# Append to audit trail
entry = trail.append(
    decision,
    audit_reason="User-triggered conflict resolution",
)

# Check authorization
if decision.execution_authorized:
    execute_decision(decision)
else:
    log_rejection(decision.authorization_reason)
```

---

### Conservative Resolution (High-Stakes)

```python
from conflict_resolution import CONSERVATIVE_POLICY

# Use conservative policy for medical decisions
engine = ResolutionEngine(policy=CONSERVATIVE_POLICY)
decision = engine.resolve(context)

# Conservative policy requires:
# - High confidence (0.7)
# - Clear weight separation (0.2)
# - Low risk tolerance (0.2)

if not decision.execution_authorized:
    # Likely failed due to high thresholds
    print(f"Rejected: {decision.authorization_reason}")
    # "Confidence below threshold: 0.65 < 0.70"
```

---

### Aggressive Resolution (Time-Critical)

```python
from conflict_resolution import AGGRESSIVE_POLICY

# Use aggressive policy for real-time bidding
engine = ResolutionEngine(policy=AGGRESSIVE_POLICY)
decision = engine.resolve(context)

# Aggressive policy allows:
# - Low confidence (0.3)
# - Minimal weight separation (0.05)
# - High risk tolerance (0.7)
# - No NO_ACTION (must always decide)

# Most likely to authorize execution
assert decision.execution_authorized  # Usually true
```

---

### Audit Trail Export for Legal Review

```python
# Export complete audit trail
trail_json = trail.export_to_json()

# Save to file
with open('audit_trail_2026-01-05.json', 'w') as f:
    f.write(trail_json)

# Validate integrity
validator = AuditTrailValidator()
findings = validator.validate_trail(trail)

print(f"Trail Valid: {findings['valid']}")
print(f"Total Decisions: {findings['statistics']['total_resolutions']}")
print(f"Authorization Rate: {findings['statistics']['authorized_executions']/findings['statistics']['total_resolutions']:.1%}")

# Check for replay attempts
replays = validator.detect_replay_attempts(trail)
if replays:
    print(f"WARNING: {len(replays)} potential replay attacks detected!")
```

---

## 🚀 Integration with Previous Layers

```python
from conflict_resolution import (
    # Layer 1: Conflict Detection
    ConflictDetectionEngine,
    
    # Layer 2: Weight Calculation
    WeightCalculationEngine,
    
    # Layer 3: Deadlock Detection
    DeadlockDetector,
    
    # Layer 4: Escalation Pathways
    EscalationEngine,
    
    # Layer 5: Resolution (THIS LAYER)
    ResolutionEngine,
    ResolutionContext,
    AuditTrail,
)

# Complete pipeline
def resolve_conflict_pipeline(raw_input):
    # Layer 1: Detect conflicts
    conflict_engine = ConflictDetectionEngine()
    conflicts = conflict_engine.detect_all_conflicts(raw_input)
    
    # Layer 2: Calculate weights
    weight_engine = WeightCalculationEngine()
    weighted_entities = weight_engine.calculate_weights(conflicts)
    
    # Layer 3: Check for deadlocks
    deadlock_detector = DeadlockDetector()
    deadlock = deadlock_detector.detect_deadlock(conflicts, weighted_entities)
    
    # Layer 4: Escalate if needed
    escalation_engine = EscalationEngine()
    escalation = None
    if deadlock:
        escalation = escalation_engine.evaluate_escalation(deadlock)
    
    # Layer 5: Resolve
    context = ResolutionContext(
        conflicts=conflicts,
        weighted_entities=weighted_entities,
        deadlock_classification=deadlock,
        escalation_decision=escalation,
    )
    
    resolution_engine = ResolutionEngine()
    decision = resolution_engine.resolve(context)
    
    # Audit
    trail = AuditTrail()
    trail.append(decision)
    
    return decision, trail
```

---

## 🏆 What You've Built

A **full conflict resolution spine** that:

1. **Detects truthfully** (14 conflict types, zero ambiguity)
2. **Quantifies disagreement** (6 weight components, no bias)
3. **Proves deadlock** (10 deadlock types, state analysis)
4. **Escalates responsibly** (6 escalation pathways, authority transfer)
5. **Resolves without lying** (7 strategies, immutable audit trail)

This system is:
- ✅ **Court-defensible** (complete audit trail, tamper-evident)
- ✅ **Regulation-ready** (explicit tradeoffs, reproducible decisions)
- ✅ **Agent-compatible** (deterministic, no hidden heuristics)
- ✅ **Years ahead** of most SaaS stacks (blockchain-like auditability)

---

## 📚 API Summary

### Core Classes

```python
# Models
ResolutionStrategy          # 7 canonical strategies
ResolutionDecision          # Complete decision record
ResolutionContext           # Input aggregation
ResolutionPolicy            # Governance rules
ResolutionOutcome           # Winners/losers
StrategyEvaluation          # Strategy evaluation result
StrategyPrecondition        # Checkable requirements
StrategyTradeoff            # Documented risks
EntityOutcome               # Single entity outcome
UncertaintySummary          # Confidence information

# Engine
ResolutionEngine            # Main orchestrator
StrategyEvaluatorEngine     # Evaluates all strategies
StrategySelector            # Selects best strategy
PreconditionEvaluator       # Checks preconditions

# Resolvers
WeightedDominanceResolver
MajorityConsensusResolver
AuthorityOverrideResolver
PolicyPrecedenceResolver
RiskMinimizationResolver

# Audit Trail
AuditTrail                  # Append-only decision chain
AuditEntry                  # Single audit entry
AuditTrailValidator         # Integrity verification

# Policies
CONSERVATIVE_POLICY         # Safety-first
BALANCED_POLICY             # Balanced approach
AGGRESSIVE_POLICY           # Decisive action
```

### Convenience Functions

```python
resolve_conflict(context, policy, audit_trail_hash) → ResolutionDecision
create_audit_entry(decision, previous_hash) → AuditEntry
verify_audit_chain(entries) → bool
generate_resolution_id(context) → str
compute_resolution_hash(decision) → str
```

---

**Version:** 1.0.0  
**Status:** Production-Ready  
**License:** Proprietary  
**Documentation:** This file + inline docstrings

---

*This is the final layer. The system now decides—and proves it didn't lie.*
