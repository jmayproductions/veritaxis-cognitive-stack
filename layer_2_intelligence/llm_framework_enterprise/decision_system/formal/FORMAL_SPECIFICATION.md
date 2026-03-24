# DecisionOS Formal Specification

**Version:** 1.0.0  
**Classification:** Legal-Grade Documentation  
**Purpose:** Define what the system guarantees, forbids, and refuses to hide

---

## 1. System Guarantees (Plain Language)

DecisionOS makes the following **binding guarantees** that are machine-checkable and legally defensible:

### 1.1 Determinism Guarantee
> **Given identical inputs, DecisionOS will ALWAYS produce identical outputs.**

This means:
- No hidden random state
- No time-dependent logic in core paths
- No unordered data structures affecting output
- Replay will produce bit-identical results

**Violation Response:** HARD_FAILURE → System Halt

---

### 1.2 Auditability Guarantee
> **Every decision can be fully reconstructed from its audit trail.**

This means:
- All inputs are recorded
- All intermediate steps are logged
- All outputs are hashed
- Replay verification is always possible

**Violation Response:** HARD_FAILURE → System Halt

---

### 1.3 Non-Retroactivity Guarantee
> **Past decisions are NEVER modified. History is append-only.**

This means:
- Once recorded, a decision is immutable
- Rollback creates a NEW version, not modifying the old
- Version numbers are strictly monotonic
- Hash chains prevent silent modification

**Violation Response:** HARD_FAILURE → System Halt

---

### 1.4 Escalation Integrity Guarantee
> **Authority transfer is ALWAYS explicit, authorized, and logged.**

This means:
- Original authority is recorded
- New authority is recorded
- Authorization proof is required
- Audit trail contains transfer record

**Violation Response:** SOFT_FAILURE → Escalation Blocked

---

### 1.5 Learning Constraints Guarantee
> **Learning may suggest, but NEVER auto-mutate production logic.**

This means:
- Suggestions require human approval
- Bounds limit how much can change
- Only observed outcomes are used (no hallucination)
- Approval bypass is impossible

**Violation Response:** HARD_FAILURE → System Halt

---

### 1.6 Conflict Completeness Guarantee
> **Conflicts are NEVER silently ignored.**

This means:
- Every detected conflict is resolved, escalated, or explicitly deferred
- Deferral requires a reason
- Unhandled conflicts cause failure

**Violation Response:** HARD_FAILURE → System Halt

---

### 1.7 Deadlock Visibility Guarantee
> **When a deadlock exists, it MUST be provable.**

This means:
- No deadlock claim without formal proof
- Proofs are machine-verifiable
- False negatives are design bugs

**Violation Response:** SOFT_FAILURE (claim blocked) or UNACCEPTABLE_FAILURE (design bug)

---

### 1.8 Human Boundary Guarantee
> **Humans may approve changes, but NOT rewrite past outcomes.**

This means:
- Only 5 valid human actions exist
- Past decisions cannot be edited
- Rollback creates new version
- Unauthorized actions are blocked

**Violation Response:** HARD_FAILURE → System Halt

---

## 2. Formal Invariants

### Invariant Registry

| ID | Class | Description | Failure Class |
|----|-------|-------------|---------------|
| INV-DET-001 | DETERMINISM | Identical inputs → identical outputs | HARD |
| INV-DET-002 | DETERMINISM | Replay produces identical hash | HARD |
| INV-AUD-001 | AUDITABILITY | Complete audit trail with valid hash | HARD |
| INV-AUD-002 | AUDITABILITY | Decision reconstructable from trail | HARD |
| INV-NRO-001 | NON_RETROACTIVITY | Past decisions immutable | HARD |
| INV-NRO-002 | NON_RETROACTIVITY | Version numbers monotonic | HARD |
| INV-ESC-001 | ESCALATION_INTEGRITY | Authority transfer explicit | SOFT |
| INV-ESC-002 | ESCALATION_INTEGRITY | Reversibility declared | OBSERVABLE |
| INV-LRN-001 | LEARNING_CONSTRAINTS | No auto-mutation | HARD |
| INV-LRN-002 | LEARNING_CONSTRAINTS | Suggestions within bounds | OBSERVABLE |
| INV-LRN-003 | LEARNING_CONSTRAINTS | No hallucinated outcomes | HARD |
| INV-CON-001 | CONFLICT_COMPLETENESS | No silent ignoring | HARD |
| INV-CON-002 | CONFLICT_COMPLETENESS | Deferrals have reasons | OBSERVABLE |
| INV-DLK-001 | DEADLOCK_VISIBILITY | Deadlocks have proofs | SOFT |
| INV-DLK-002 | DEADLOCK_VISIBILITY | No false negatives | UNACCEPTABLE |
| INV-HUM-001 | HUMAN_BOUNDARY | Valid actions only | HARD |
| INV-HUM-002 | HUMAN_BOUNDARY | Rollback creates version | HARD |

### Failure Classes

| Class | Meaning | Required Response |
|-------|---------|-------------------|
| HARD_FAILURE | System integrity compromised | HALT immediately |
| SOFT_FAILURE | Operation cannot proceed | Block and escalate |
| OBSERVABLE_FAILURE | Issue detected | Flag and continue |
| UNACCEPTABLE_FAILURE | Design bug | HALT + code fix required |

---

## 3. Module Contracts

### 3.1 Conflict Detection Contract

**Module:** `decisionos.conflict_detection`

| Aspect | Specification |
|--------|---------------|
| **Preconditions** | `input_data ≠ null`, `signals ≠ null`, `rules ≠ null` |
| **Postconditions** | List of conflicts with unique IDs, valid types (1-14), evidence, severity ∈ [0,1] |
| **Invariants** | All 14 types checked, evidence chain complete, deterministic |
| **Forbidden** | Conflict exists but not detected, detection without evidence |
| **On Failure** | Raise `ConflictDetectionError`, no partial results |

---

### 3.2 Weighting Contract

**Module:** `decisionos.weighting`

| Aspect | Specification |
|--------|---------------|
| **Preconditions** | `conflicts ≠ null`, `entity_data ≠ null` |
| **Postconditions** | All entities have weights ∈ [0,1], 6-component breakdown |
| **Invariants** | Formula is fixed, no hidden adjustments |
| **Forbidden** | Weight outside [0,1], hidden bias applied |
| **On Failure** | Cap/floor at bounds, log warning |

---

### 3.3 Deadlock Detection Contract

**Module:** `decisionos.deadlock`

| Aspect | Specification |
|--------|---------------|
| **Preconditions** | `conflicts ≠ null`, `max_iterations` defined |
| **Postconditions** | Every deadlock has verifiable proof |
| **Invariants** | All 10 types checked, proof verification deterministic |
| **Forbidden** | Deadlock without proof, false positive |
| **On Failure** | SOFT_FAILURE with partial result, or UNACCEPTABLE for design bugs |

---

### 3.4 Escalation Contract

**Module:** `decisionos.escalation`

| Aspect | Specification |
|--------|---------------|
| **Preconditions** | `conflict ≠ null`, `policy ≠ null` |
| **Postconditions** | Authority transfer explicit, reversibility declared |
| **Invariants** | Authority chain unbroken, class valid (1-6) |
| **Forbidden** | Implicit transfer, CONDITIONAL without conditions |
| **On Failure** | Block escalation, raise `EscalationError` |

---

### 3.5 Resolution Contract

**Module:** `decisionos.resolution`

| Aspect | Specification |
|--------|---------------|
| **Preconditions** | `conflict ≠ null`, `candidates.length ≥ 1` |
| **Postconditions** | Winner ∈ candidates, strategy recorded, confidence ∈ [0,1] |
| **Invariants** | Deterministic, ties explicit |
| **Forbidden** | Winner not in candidates, unresolved without escalation |
| **On Failure** | Escalate with proof |

---

### 3.6 Learning Contract (Enterprise)

**Module:** `decisionos.learning`

| Aspect | Specification |
|--------|---------------|
| **Preconditions** | Outcome exists and verified, capability enabled |
| **Postconditions** | Suggestion requires approval, within bounds |
| **Invariants** | No auto-mutation, no hallucination |
| **Forbidden** | Auto-apply, exceed bounds, reference non-existent outcome |
| **On Failure** | HARD_FAILURE if approval bypassed |

---

### 3.7 Adversarial Defense Contract (Enterprise)

**Module:** `decisionos.adversarial`

| Aspect | Specification |
|--------|---------------|
| **Preconditions** | Feedback exists, entity known, capability enabled |
| **Postconditions** | Trust score logged, quarantine has expiry |
| **Invariants** | Scoring transparent, quarantine reversible, no deletion |
| **Forbidden** | Unlogged trust change, permanent quarantine, data deletion |
| **On Failure** | HARD_FAILURE for integrity issues |

---

### 3.8 Governance Contract (Enterprise)

**Module:** `decisionos.governance`

| Aspect | Specification |
|--------|---------------|
| **Preconditions** | Action ∈ {5 valid}, user authorized, capability enabled |
| **Postconditions** | Rollback creates new version, source unchanged |
| **Invariants** | History append-only, versions immutable, 5 actions only |
| **Forbidden** | Action outside set, history modified |
| **On Failure** | HARD_FAILURE if history modification attempted |

**Valid Actions:**
1. `APPROVE_SUGGESTION`
2. `REJECT_SUGGESTION`
3. `REQUEST_MORE_EVIDENCE`
4. `DEFER_DECISION`
5. `ROLLBACK_TO_VERSION`

---

### 3.9 Audit Trail Contract

**Module:** `decisionos.audit`

| Aspect | Specification |
|--------|---------------|
| **Preconditions** | Entry complete, previous hash known |
| **Postconditions** | Entry appended, chain valid, retrievable |
| **Invariants** | Append-only, entries immutable, SHA-256 |
| **Forbidden** | Entry modified, chain broken, entry deleted |
| **On Failure** | HARD_FAILURE - decision cannot proceed |

---

## 4. Proof Object Schema

### 4.1 Proof Types

| Type | Purpose | When Generated |
|------|---------|----------------|
| `StateTransitionProof` | Valid state change | Every state transition |
| `InvariantHoldProof` | Invariant checked and passed | Invariant check success |
| `InvariantViolationProof` | Invariant failed | Invariant check failure |
| `AuditChainProof` | Chain integrity | Audit verification |
| `ReplayProof` | Replay matched/diverged | Replay verification |
| `DeadlockProof` | Formal deadlock proof | Deadlock detected |
| `ResolutionProof` | Resolution justified | Resolution complete |
| `TamperDetectionProof` | Tampering found | Hash mismatch |
| `DecisionProof` | Complete decision bundle | Decision complete |

### 4.2 Proof Structure

```
ProofObject (base)
├── proof_id: str (unique)
├── proof_type: ProofType
├── timestamp: str (ISO 8601)
└── proof_hash: str (SHA-256 of contents)

DecisionProof (complete bundle)
├── decision_id: str
├── input_hash: str
├── output_hash: str  
├── audit_hash: str
├── state_transition_proof_hashes: List[str]
├── invariant_proofs_checked: int
├── invariant_proofs_held: int
├── invariant_violations: List[str]
├── resolution_proof_hash: str
├── deadlock_proof_hash: str (if any)
├── escalation_proof_hash: str (if any)
├── config_hash: str
└── total_duration_ms: float
```

### 4.3 Proof Verification

Every proof supports:
- `to_dict()` → Serializable representation
- `to_canonical_json()` → Deterministic JSON
- `proof_hash` → SHA-256 of canonical form
- `verify()` → Self-consistency check
- `get_status()` → VALID | INVALID | INCONCLUSIVE | TAMPERED

---

## 5. Invariant Checker Logic

### 5.1 Checker Configuration

```python
CheckerConfig:
    check_determinism: bool = True
    check_auditability: bool = True
    check_non_retroactivity: bool = True
    check_escalation_integrity: bool = True
    check_learning_constraints: bool = True
    check_conflict_completeness: bool = True
    check_deadlock_visibility: bool = True
    check_human_boundary: bool = True
    
    halt_on_hard_failure: bool = True
    halt_on_unacceptable_failure: bool = True
```

### 5.2 Checker Flow

```
1. Initialize checker with config
2. For each enabled invariant:
   a. Extract required context
   b. Run invariant.check(context)
   c. If violation:
      - Categorize by failure class
      - Generate proof object
   d. If held:
      - Generate hold proof (optional)
3. Aggregate results
4. If HARD_FAILURE or UNACCEPTABLE_FAILURE:
   - Raise SystemHaltRequired
5. Return CheckerResult
```

### 5.3 Checker Result

```python
CheckerResult:
    timestamp: str
    invariants_checked: int
    invariants_held: int
    invariants_violated: int
    
    hard_failures: List[InvariantViolation]
    soft_failures: List[InvariantViolation]
    observable_failures: List[InvariantViolation]
    unacceptable_failures: List[InvariantViolation]
    
    requires_halt: bool
    all_held: bool
```

---

## 6. Example: Violation → Detection → Proof

### Scenario: Non-Deterministic Behavior

**Setup:**
```python
input_hash = "abc123..."
output_hash_1 = "def456..."  # First execution
output_hash_2 = "ghi789..."  # Second execution (DIFFERENT!)
```

**Detection:**
```python
checker = InvariantChecker(PARANOID_CONFIG)
result = checker.check_determinism(
    input_hash=input_hash,
    output_hash_1=output_hash_1,
    output_hash_2=output_hash_2,
)
```

**Violation Generated:**
```python
InvariantViolation(
    invariant_id="INV-DET-001",
    invariant_class="DETERMINISM",
    failure_class=FailureClass.HARD_FAILURE,
    timestamp="2026-01-05T12:00:00Z",
    description="Non-deterministic behavior detected: same input produced different outputs",
    evidence={
        "input_hash": "abc123...",
        "output_hash_1": "def456...",
        "output_hash_2": "ghi789...",
        "divergence_detected": True,
    },
    expected="output_hash_1 == output_hash_2",
    actual="def456... != ghi789...",
    remediation="HALT SYSTEM. Investigate source of non-determinism.",
)
```

**Proof Generated:**
```python
InvariantViolationProof(
    proof_id="IVP-a1b2c3d4e5f6",
    proof_type=ProofType.INVARIANT_VIOLATION,
    timestamp="2026-01-05T12:00:00Z",
    invariant_id="INV-DET-001",
    invariant_class="DETERMINISM",
    failure_class="HARD_FAILURE",
    description="Non-deterministic behavior detected...",
    expected="output_hash_1 == output_hash_2",
    actual="def456... != ghi789...",
    evidence_hash="sha256:...",
    context_hash="sha256:...",
    remediation="HALT SYSTEM...",
)
```

**System Response:**
```python
raise SystemHaltRequired(result)
# Message: "SYSTEM HALT REQUIRED - INVARIANT VIOLATION DETECTED"
```

---

## 7. Failures This System Refuses to Hide

DecisionOS will **NEVER**:

### 7.1 Silent Failures
- ❌ Swallow exceptions
- ❌ Return partial results as complete
- ❌ Ignore conflicts
- ❌ Skip invariant checks
- ❌ Use "best effort" recovery

### 7.2 Hidden Modifications
- ❌ Modify past decisions
- ❌ Change audit trails
- ❌ Alter version history
- ❌ Apply learning without approval
- ❌ Adjust weights secretly

### 7.3 Ambiguous States
- ❌ Claim deadlock without proof
- ❌ Transfer authority implicitly
- ❌ Escalate without logging
- ❌ Defer without reason
- ❌ Resolve without justification

### 7.4 Probabilistic Enforcement
- ❌ "Usually" deterministic
- ❌ "Mostly" auditable
- ❌ "Generally" consistent
- ❌ "Typically" reproducible
- ❌ "Often" correct

---

## 8. Verification Commands

### Check All Invariants
```python
from decisionos.formal import InvariantChecker, PARANOID_CONFIG

checker = InvariantChecker(PARANOID_CONFIG)
result = checker.check_all(context)

if result.requires_halt:
    print(format_violation_report(result.hard_failures))
    raise SystemHaltRequired(result)
```

### Verify Audit Chain
```python
result = checker.check_audit_chain(
    decision_id="dec-123",
    audit_trail=trail,
    expected_steps=["conflict_detection", "weighting", "resolution"],
    computed_hash=compute_hash(trail),
    recorded_hash=trail["audit_hash"],
)
```

### Verify Replay
```python
result = checker.check_replay(
    decision_id="dec-123",
    original_audit_hash="abc...",
    replay_audit_hash="abc...",  # Must match!
)
```

---

## 9. Legal Notice

This formal specification constitutes the **binding contract** between DecisionOS and its users. Violations of HARD_FAILURE invariants indicate system compromise and require immediate investigation.

The guarantees in this document are:
- Machine-checkable
- Cryptographically verifiable
- Legally defensible
- Forensically complete

Any deviation from these guarantees is a **bug**, not a feature.

---

**Document Status:** AUTHORITATIVE  
**Last Updated:** 2026-01-05  
**Maintainer:** DecisionOS Formal Methods Team
