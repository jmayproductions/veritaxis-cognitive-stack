# ITT++ Deterministic Decision Engine

**Version:** 1.0.0  
**Status:** Production-Ready (All 8 Layers Complete)  
**License:** Proprietary

---

## Executive Summary

The ITT++ Deterministic Decision Engine is a production-grade system for making auditable, legally defensible, and adversarially resilient decisions. It learns from outcomes without hallucinating, evolves without drifting, accepts human governance without surrendering determinism, and survives audits, lawsuits, and adversaries.

**What makes this different:**
- **Zero Ambiguity**: Every conflict, weight, deadlock, and resolution is precisely classified
- **Full Auditability**: Every decision can be replayed and verified cryptographically
- **Truth-Preserving Learning**: Learn from outcomes without introducing drift or hallucination
- **Adversarial Resilience**: Defend against poisoning, Sybil attacks, and collusion
- **Constitutional Governance**: Only 5 approval actions permitted; history never mutates
- **Deterministic Always**: Same inputs always produce same outputs, even with learning

---

## System Architecture

The engine consists of 8 layers that form a complete decision pipeline:

```
┌─────────────────────────────────────────────────────────────┐
│                    Layer 8: Human Approval                   │
│          (Governance, Versioning, Explainability)           │
└─────────────────────────────────────────────────────────────┘
                              ↑
┌─────────────────────────────────────────────────────────────┐
│              Layer 7: Adversarial Defense                    │
│    (Trust Scoring, Anomaly Detection, Quarantine)           │
└─────────────────────────────────────────────────────────────┘
                              ↑
┌─────────────────────────────────────────────────────────────┐
│         Layer 6: Truth-Preserving Learning                   │
│       (Outcome Memory, Confidence Adjustment)                │
└─────────────────────────────────────────────────────────────┘
                              ↑
┌─────────────────────────────────────────────────────────────┐
│         Layer 5: Resolution & Audit Trail                    │
│    (7 Strategies, Immutable Audit Chains)                    │
└─────────────────────────────────────────────────────────────┘
                              ↑
┌─────────────────────────────────────────────────────────────┐
│            Layer 4: Escalation Pathways                      │
│  (6 Classes, Authority Transfer, Reentry Conditions)         │
└─────────────────────────────────────────────────────────────┘
                              ↑
┌─────────────────────────────────────────────────────────────┐
│            Layer 3: Deadlock Detection                       │
│     (10 Types, State Graph, Cycle Detection)                 │
└─────────────────────────────────────────────────────────────┘
                              ↑
┌─────────────────────────────────────────────────────────────┐
│            Layer 2: Weight Calculation                       │
│  (6 Components, Bias Detection, Scoring Breakdown)           │
└─────────────────────────────────────────────────────────────┘
                              ↑
┌─────────────────────────────────────────────────────────────┐
│            Layer 1: Conflict Detection                       │
│         (14 Types, Deterministic Detection)                  │
└─────────────────────────────────────────────────────────────┘
```

---

## Layer-by-Layer Breakdown

### Layer 1: Conflict Detection

**Purpose:** Detect and classify all conflicts in the decision space with zero ambiguity.

**Key Capabilities:**
- 14 canonical conflict types:
  - `SIGNAL_CONFLICT`: Contradictory input signals
  - `RULE_CONTRADICTION`: Incompatible rule decisions
  - `AGENT_DISAGREEMENT`: Agents produce conflicting outputs
  - `PRIORITY_COLLISION`: Equal-priority entities that cannot coexist
  - `TEMPORAL_CONFLICT`: Time-based inconsistencies
  - `OVERRIDE_LOOP`: Circular override chains
  - `NESTED_CONFLICT`: Conflicts within conflict resolution
  - `AMBIGUOUS_STATE`: Multiple valid interpretations
  - `MISSING_REQUIRED_SIGNAL`: Critical inputs absent
  - `AGENT_FAILURE`: Agent produced error/timeout
  - `RULE_COVERAGE_GAP`: No rule applies to current state
  - `SIGNAL_STALENESS`: Data too old to be reliable
  - `MULTIPLE_OVERRIDES`: Conflicting override chains
  - `DEADLOCK`: System cannot proceed (detected here, analyzed in Layer 3)

**Outputs:**
- `ConflictBatch`: Collection of detected conflicts
- `DetectedConflict`: Individual conflict with full evidence
- Severity scores and resolution class recommendations

**Guarantees:**
- Every conflict is classified to exactly one type
- Detection is deterministic and reproducible
- Full evidence chain for every detection

---

### Layer 2: Weight Calculation

**Purpose:** Assign transparent, defensible weights to entities based on 6 independent components.

**Key Capabilities:**
- 6 weight components:
  - **Authority**: Official position, credentials, system role
  - **Confidence**: Entity's self-reported certainty
  - **Reliability**: Historical accuracy and consistency
  - **Context Fit**: Relevance to current situation
  - **Temporal Decay**: Recency weighting
  - **Diversity**: Penalty for redundancy with other entities

- **Bias Detection**: Identifies and mitigates bias in weighting
- **Transparent Scoring**: Full breakdown of how each weight was computed
- **Missing Data Handling**: Explicit penalties for incomplete data

**Outputs:**
- `WeightedEntity`: Entity with weight breakdown
- `WeightBreakdown`: Component scores and final weight
- `ComponentScore`: Individual component with justification

**Guarantees:**
- Weights always in [0.0, 1.0]
- Sum of component contributions = final weight
- Bias detection runs on every calculation
- Missing data never results in silent failures

---

### Layer 3: Deadlock Detection

**Purpose:** Detect when the system cannot proceed and provide formal proofs of deadlock.

**Key Capabilities:**
- 10 deadlock types:
  - `CYCLIC_DEPENDENCY`: Circular dependency chains
  - `FIXED_POINT`: No state transitions available
  - `CONSTRAINT_CONTRADICTION`: Unsatisfiable constraints
  - `PRIORITY_LOCK`: Mutual priority blocking
  - `RESOURCE_EXHAUSTION`: All escalation paths exhausted
  - `TEMPORAL_DEADLOCK`: Time-based impossibility
  - `MUTUAL_EXCLUSION`: All options mutually exclusive
  - `INFINITE_LOOP`: Repeating state sequence
  - `AUTHORIZATION_DEADLOCK`: No one authorized to proceed
  - `POLICY_CONFLICT`: Irreconcilable policy requirements

- **State Graph Analysis**: Build and analyze system state transitions
- **Formal Proofs**: Mathematical proof of deadlock existence
- **Escalation Class**: Recommend escalation level based on deadlock type

**Outputs:**
- `DetectedDeadlock`: Deadlock with formal proof
- `DeadlockProof`: Witness path or fixed-point evidence
- `DeadlockAnalysisResult`: System-wide deadlock analysis

**Guarantees:**
- Every deadlock has a formal proof
- No false positives (if detected, deadlock exists)
- Deterministic detection (same state → same result)

---

### Layer 4: Escalation Pathways

**Purpose:** Transfer authority to higher levels when automated resolution is insufficient.

**Key Capabilities:**
- 6 escalation classes:
  - `ROUTINE`: Standard automated escalation
  - `ELEVATED`: Requires human review
  - `URGENT`: Time-sensitive escalation
  - `EXECUTIVE`: Senior leadership decision
  - `BOARD_LEVEL`: Board of directors
  - `JUDICIAL`: External legal/regulatory authority

- **Authority Transfer**: Explicit transfer of decision rights
- **Reversibility Tracking**: Can the decision be reversed?
- **Reentry Conditions**: When can system re-engage?
- **Trigger Evaluation**: What conditions trigger escalation?

**Outputs:**
- `EscalationDecision`: Full escalation with authority transfer
- `AuthorityTransfer`: From whom to whom, with justification
- `ReentryCondition`: Conditions for automated re-engagement

**Guarantees:**
- Authority transfers are explicit and recorded
- Reversibility is assessed and documented
- Reentry conditions are machine-checkable
- No silent escalations

---

### Layer 5: Resolution & Audit Trail

**Purpose:** Apply resolution strategies and create immutable audit trails.

**Key Capabilities:**
- 7 resolution strategies:
  - `WEIGHTED_DOMINANCE`: Highest-weight entity wins
  - `MAJORITY_CONSENSUS`: Majority agreement among entities
  - `AUTHORITY_OVERRIDE`: Explicit override prevails
  - `POLICY_PRECEDENCE`: Policy rules override other signals
  - `RISK_MINIMIZATION`: Choose lowest-risk option
  - `DEFERRAL`: Escalate for human decision
  - `HYBRID`: Combine multiple strategies

- **Tradeoff Analysis**: What is gained/lost by each strategy?
- **Precondition Checking**: Can this strategy be applied?
- **Audit Chains**: Cryptographically linked audit entries
- **Verification**: Replay and verify any decision

**Outputs:**
- `ResolutionOutcome`: Final decision with full justification
- `AuditTrail`: Immutable chain of audit entries
- `StrategyEvaluation`: Why this strategy was chosen

**Guarantees:**
- Every resolution has a complete audit trail
- Audit chains are cryptographically verifiable
- Strategies are applied consistently
- Tradeoffs are explicit and documented

---

### Layer 6: Truth-Preserving Learning

**Purpose:** Learn from outcomes without hallucinating or drifting from ground truth.

**Key Capabilities:**
- 6 learning hook types:
  - `RECORD_OUTCOME`: Store observed outcome in memory
  - `COMPARE_EXPECTATIONS`: Compare observed vs. expected
  - `ADJUST_CONFIDENCE`: Update confidence based on accuracy
  - `UPDATE_RELIABILITY`: Update entity reliability scores
  - `ESCALATION_FEEDBACK`: Learn from escalation outcomes
  - `REVERSAL_SIGNAL`: Learn from decision reversals

- **Outcome Memory**: Append-only storage with replay protection
- **Confidence Adjustment**: Bounded updates to prevent drift
- **Reliability Updates**: Entity-specific learning
- **Conservative Learning**: Aggressive vs. conservative configs

**Outputs:**
- `LearningSuggestion`: Proposed adjustment with justification
- `LearningEvent`: Record of what was learned
- `OutcomeMemory`: Immutable outcome storage

**Guarantees:**
- Adjustments are bounded (no runaway drift)
- Outcome memory is append-only
- Suggestions require approval (Layer 8)
- Learning never mutates historical data

---

### Layer 7: Adversarial Defense

**Purpose:** Defend against adversarial feedback and learning poisoning without suppressing legitimate dissent.

**Key Capabilities:**
- 7 threat types detected:
  - `FEEDBACK_POISONING`: Deliberately misleading feedback
  - `SYBIL_FEEDBACK`: Multiple fake identities
  - `DELAY_ATTACK`: Strategic timing manipulation
  - `SELECTIVE_REPORTING`: Cherry-picking outcomes
  - `COLLUSIVE_CONFIRMATION`: Coordinated false validation
  - `REWARD_HACKING`: Gaming metrics
  - `DATA_STARVATION`: Withholding critical feedback

- **Dynamic Trust Scoring**: Trust earned through accuracy, decays over time
- **Anomaly Detection**: Timing, content, and behavioral anomalies
- **Correlation Analysis**: Detect suspicious source correlation
- **Quarantine System**: Review-based, auto-expiring, reversible
- **Influence Capping**: Limit damage without censorship

**Outputs:**
- `FeedbackAnalysis`: Trust score, anomalies, influence cap
- `DetectedAttack`: Identified threat with evidence
- `AttackMitigation`: Applied mitigation strategy
- `QuarantinedFeedback`: Feedback under review

**Guarantees:**
- Trust scoring is transparent and auditable
- Quarantine has time limits and review processes
- No feedback is deleted (only influence-capped or quarantined)
- Defense configs are explicit (paranoid/balanced/permissive)

---

### Layer 8: Human Approval & Versioning (FINAL LOCK)

**Purpose:** Allow humans to intervene without violating determinism; maintain immutable version history.

**Key Capabilities:**
- **5 Constitutional Approval Actions** (ONLY these are permitted):
  - `APPROVE_SUGGESTION`: Accept learning suggestion
  - `REJECT_SUGGESTION`: Reject learning suggestion
  - `REQUEST_MORE_EVIDENCE`: Need additional data
  - `DEFER_DECISION`: Postpone decision
  - `ROLLBACK_TO_VERSION`: Revert to previous version

- **Immutable Versioning**: Versions never mutate; rollback creates new version
- **Explainability Diffs**: Show before/after, scope, risk deltas
- **Risk-Based Authorization**: 5 risk levels with role-based permissions
- **Version Graph**: Navigable directed acyclic graph of versions
- **Audit Hashes**: Cryptographic integrity verification

**Outputs:**
- `ApprovalDecision`: Human decision with justification
- `PolicyVersion`: Immutable version with lineage
- `ExplainabilityDiff`: Before/after comparison
- `ApprovalEvent`: Record of approval action

**Guarantees:**
- History never mutates (append-only)
- Rollback creates new version (doesn't delete old)
- Every version has audit hash
- Authorization is explicit and verified
- Risk levels are assessed and enforced

---

## End-to-End Workflow

Here's how a decision flows through all 8 layers:

### Example: Fraud Detection Decision

```python
from conflict_resolution import (
    detect_conflicts, calculate_weights, detect_deadlocks,
    resolve_conflict, record_and_learn, DefenseOrchestrator,
    ApprovalEngine, VersionManager, DiffGenerator
)

# === SETUP ===
defense = DefenseOrchestrator()
version_manager = VersionManager()
diff_generator = DiffGenerator()
approval_engine = ApprovalEngine(version_manager, diff_generator)

# === LAYER 1: DETECT CONFLICTS ===
# Input: Signals, rules, agent outputs
batch = detect_conflicts(
    signals={
        "transaction_amount": SignalValue("transaction_amount", 5000.0, ...),
        "user_location": SignalValue("user_location", "Nigeria", ...)
    },
    rules=[
        RuleDecision("high_value_rule", "BLOCK", ...),
        RuleDecision("geo_whitelist", "ALLOW", ...)  # CONFLICT!
    ],
    agents=[
        AgentOutput("fraud_ml_model", "HIGH_RISK", 0.87, ...),
        AgentOutput("behavior_analyzer", "SUSPICIOUS", 0.65, ...)
    ],
    state=current_state
)
# Output: ConflictBatch with RULE_CONTRADICTION detected

# === LAYER 2: CALCULATE WEIGHTS ===
weighted = calculate_weights(
    batch=batch,
    entity_data={
        "high_value_rule": EntityInputData(
            authority_level=0.9,  # High authority
            historical_accuracy=0.88,
            ...
        ),
        "geo_whitelist": EntityInputData(
            authority_level=0.7,  # Lower authority
            historical_accuracy=0.75,
            ...
        )
    }
)
# Output: WeightedConflict with entity weights

# === LAYER 3: CHECK FOR DEADLOCKS ===
deadlocks = detect_deadlocks(
    conflicts=[weighted],
    state_history=recent_states
)
# Output: No deadlocks detected (conflict is resolvable)

# === LAYER 4: ESCALATION (if needed) ===
# In this case, conflict weight differential is sufficient, no escalation needed
# If deadlock was detected, would trigger escalation to human review

# === LAYER 5: RESOLVE CONFLICT ===
outcome = resolve_conflict(
    conflict=weighted,
    context=ResolutionContext(
        available_strategies=[
            ResolutionStrategy.WEIGHTED_DOMINANCE,
            ResolutionStrategy.AUTHORITY_OVERRIDE
        ],
        ...
    ),
    policy=RESOLUTION_BALANCED_POLICY
)
# Output: ResolutionOutcome - BLOCK transaction (high_value_rule wins)
# Audit trail created automatically

# === LAYER 6: LEARN FROM OUTCOME ===
# Later: Observe actual outcome
observed = ObservedOutcome(
    decision_made="BLOCK",
    actual_result="FRAUD_CONFIRMED",  # Good decision!
    observed_at=...,
    ...
)

suggestions = record_and_learn(
    resolution_outcome=outcome,
    observed_outcome=observed,
    learning_config=BALANCED_LEARNING
)
# Output: LearningSuggestion to increase confidence in high_value_rule

# === LAYER 7: DEFEND AGAINST ADVERSARIAL FEEDBACK ===
# When feedback arrives about this decision
feedback = FeedbackSource(
    source_id="user_12345",
    feedback_type="APPEAL",
    content="This was a legitimate transaction!",
    ...
)

analysis = defense.process_feedback(
    feedback=feedback,
    feedback_content="Transaction was legitimate",
    defense_config=BALANCED_DEFENSE
)
# Output: FeedbackAnalysis with trust score, anomalies detected
# If suspicious: influence capped or quarantined

# === LAYER 8: HUMAN APPROVAL FOR HIGH-RISK CHANGES ===
# Learning suggestion from Layer 6 requires approval
reviewer = ReviewerIdentity(
    reviewer_id="senior_analyst_001",
    name="Jane Smith",
    authorized_actions=[ApprovalAction.APPROVE_SUGGESTION, ...],
    max_risk_level=RiskLevel.HIGH
)

request = approval_engine.submit_suggestion_for_approval(
    suggestion=suggestions[0],
    requester="learning_system"
)
# Output: ApprovalRequest with explainability diff

# Human reviews the diff:
# - BEFORE: high_value_rule confidence = 0.88
# - AFTER:  high_value_rule confidence = 0.92
# - RISK: LOW (small adjustment, well-justified)
# - SCOPE: Only affects high_value_rule

decision = approval_engine.review_request(
    request_id=request.request_id,
    reviewer=reviewer,
    action=ApprovalAction.APPROVE_SUGGESTION,
    justification="Confirmed fraud case supports confidence increase"
)
# Output: New PolicyVersion created and activated
# History preserved: v1 → v2 (immutable chain)
```

---

## Key Design Principles

### 1. Determinism Without Brittleness

**Problem:** Most deterministic systems are brittle (can't adapt).  
**Solution:** Learning is deterministic but requires explicit approval. Same inputs + same approval history → same outputs.

### 2. Auditability Without Performance Loss

**Problem:** Full audit trails are expensive.  
**Solution:** Cryptographic hashing + append-only storage. Verification is O(n) in chain length, but creation is O(1).

### 3. Learning Without Hallucination

**Problem:** ML systems hallucinate and drift.  
**Solution:** All adjustments are bounded, justified, and require approval. Outcome memory prevents "learning" from imagined data.

### 4. Human Governance Without Chaos

**Problem:** Human intervention introduces non-determinism.  
**Solution:** Only 5 approval actions permitted. Every approval is recorded. History never mutates. Rollback creates new version.

### 5. Defense Without Censorship

**Problem:** Blocking adversarial feedback can suppress legitimate dissent.  
**Solution:** Influence capping + quarantine (time-limited review) instead of deletion. Trust scoring is transparent.

### 6. Complexity Without Opacity

**Problem:** Complex systems become black boxes.  
**Solution:** Every layer outputs full justifications. Explainability diffs show before/after. Weights have breakdowns.

---

## Architectural Constraints

The system maintains these invariants:

1. **No External Dependencies**: Pure Python 3.x, dataclasses only
2. **Immutability**: All records are frozen dataclasses
3. **Append-Only Storage**: History never mutates
4. **Deterministic Hashing**: SHA-256 for reproducibility
5. **Explicit Evidence**: Every decision has full justification
6. **No Silent Failures**: All errors are explicit and recorded
7. **Constitutional Constraints**: Only 5 approval actions, 14 conflict types, etc.

---

## Testing Strategy

### Unit Tests
- Each layer has comprehensive unit tests
- Test determinism: Same inputs → same outputs
- Test edge cases: Missing data, malformed inputs, extreme values

### Integration Tests
- Test full pipeline: Layer 1 → Layer 8
- Test conflict → resolution → learning → approval
- Test deadlock → escalation → human intervention
- Test adversarial scenarios: Poisoning, Sybil, collusion

### Audit Tests
- Verify cryptographic chains
- Test replay: Re-execute decisions and verify identical results
- Test rollback: Ensure history preservation

### Adversarial Tests
- Inject poisoned feedback
- Simulate Sybil attacks
- Test collusive behavior detection
- Verify quarantine and influence caps work correctly

---

## Performance Characteristics

### Time Complexity
- Layer 1 (Conflict Detection): O(n²) worst case (n = entities)
- Layer 2 (Weight Calculation): O(n) per entity
- Layer 3 (Deadlock Detection): O(n³) worst case (state graph)
- Layer 4 (Escalation): O(1) per decision
- Layer 5 (Resolution): O(k) where k = strategies
- Layer 6 (Learning): O(m) where m = outcomes
- Layer 7 (Adversarial Defense): O(n log n) (sorting for anomaly detection)
- Layer 8 (Approval): O(1) per approval

### Space Complexity
- Audit trails grow linearly: O(d) where d = decisions
- Version graph grows linearly: O(v) where v = versions
- Outcome memory grows linearly: O(o) where o = outcomes
- Trust scores per source: O(s) where s = sources

### Scalability Considerations
- Use bounded history windows for temporal analysis
- Prune old audit trails (keep hashes for verification)
- Index version graph for fast traversal
- Cache weight calculations for repeated entities

---

## Legal & Regulatory Compliance

### Auditability Requirements
✅ **GDPR Article 22**: Right to explanation → Full audit trails + explainability diffs  
✅ **EU AI Act**: High-risk AI system requirements → Formal conflict detection, human oversight (Layer 8)  
✅ **SOC 2 Type II**: Audit trails → Cryptographic verification, immutable chains  
✅ **ISO 27001**: Information security → No external dependencies, deterministic outputs  

### Litigation Defense
- **Reproducibility**: Replay any decision with cryptographic verification
- **Justification**: Every decision has explicit reasoning
- **Human Oversight**: Layer 8 provides constitutional governance
- **Bias Detection**: Layer 2 explicitly detects and mitigates bias

### Regulatory Defense
- **No Black Boxes**: Every weight, score, and decision is explainable
- **Adversarial Resilience**: Layer 7 detects and mitigates manipulation
- **Version Control**: Layer 8 tracks all policy changes with approval
- **Appeal Process**: Quarantine system in Layer 7 provides review mechanism

---

## Threat Model

### Threats Defended Against

1. **Feedback Poisoning** (Layer 7)
   - Detection: Content anomalies, trust scoring
   - Mitigation: Influence capping, quarantine

2. **Sybil Attacks** (Layer 7)
   - Detection: Correlation analysis, behavioral patterns
   - Mitigation: Influence capping per source cluster

3. **Collusion** (Layer 7)
   - Detection: Correlation analysis, timing anomalies
   - Mitigation: Diversity penalties, quarantine

4. **Reward Hacking** (Layer 7)
   - Detection: Selective reporting patterns
   - Mitigation: Trust decay, influence capping

5. **Policy Manipulation** (Layer 8)
   - Defense: Only 5 approval actions, role-based authorization
   - Detection: Audit hashes, version graph validation

6. **History Rewriting** (Layer 8)
   - Defense: Immutable versions, rollback creates new version
   - Detection: Audit hash verification

7. **Escalation Exploitation** (Layer 4)
   - Defense: Explicit authority transfers, reversibility tracking
   - Detection: Reentry condition validation

### Threats NOT Defended Against

- **Compromised Approval Authority**: If attacker has valid reviewer credentials
- **Physical Compromise**: If system hardware is compromised
- **Initial Data Poisoning**: Layer 7 only defends against ongoing poisoning
- **Cryptographic Breaks**: SHA-256 collision resistance is assumed

---

## Future Enhancements

### Phase 2 (Potential)
- Distributed deployment with consensus protocols
- Real-time dashboard for Layer 8 approval requests
- Advanced anomaly detection (ML-based, but validated)
- Automated testing framework for Layer 7 defenses

### Phase 3 (Research)
- Formal verification of deadlock detection algorithms
- Zero-knowledge proofs for privacy-preserving audits
- Adaptive defense configs based on threat environment
- Federated learning with adversarial defense

---

## Getting Started

### Installation
```python
# No dependencies required - pure Python
import conflict_resolution
```

### Quick Start
```python
from conflict_resolution import detect_conflicts, calculate_weights, resolve_conflict

# 1. Detect conflicts
batch = detect_conflicts(signals, rules, agents, state)

# 2. Calculate weights
weighted = calculate_weights(batch, entity_data)

# 3. Resolve
outcome = resolve_conflict(weighted[0], context, policy)

print(outcome.to_json())  # Full audit trail
```

### Full Pipeline
See "End-to-End Workflow" section above for complete example.

---

## Support & Contact

**Documentation:** This file + inline docstrings  
**Testing:** `test_*.py` files in module directory  
**Issues:** Check audit trails for diagnostics  

---

## Version History

- **1.0.0** (2024): Initial release
  - All 8 layers complete
  - Production-ready
  - Full audit trails and determinism
  - Adversarial defense and human governance

---

## Conclusion

The ITT++ Deterministic Decision Engine is not just a conflict resolution system - it's an **operating system for decisions**. It provides:

- **Detection** (Layer 1): Know what's wrong
- **Weighting** (Layer 2): Know what matters
- **Deadlock Analysis** (Layer 3): Know when you're stuck
- **Escalation** (Layer 4): Know when to ask for help
- **Resolution** (Layer 5): Know how to decide
- **Learning** (Layer 6): Know how to improve
- **Defense** (Layer 7): Know when you're under attack
- **Governance** (Layer 8): Know when to let humans lead

It's designed to survive audits, lawsuits, and adversaries while maintaining the trust and transparency required for high-stakes decision-making.

**Status:** Ready for production deployment. ✅
