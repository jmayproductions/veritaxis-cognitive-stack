# ITT++ ENGINE — CORE ARCHITECTURE
**If-This-Then-That Plus Plus**  
Production-Grade Conditional Reasoning Engine

**Version:** 1.0  
**Date:** January 5, 2026  
**Status:** Core Design — Implementation Ready

---

## A. ENGINE MENTAL MODEL

### Execution Flow (Sequential)

```
INPUT
  ↓
SIGNAL EXTRACTION
  ↓
CONDITION EVALUATION
  ↓
RULE ACTIVATION
  ↓
CONFLICT DETECTION
  ↓
PRIORITY + CONFIDENCE STACKING
  ↓
CONFLICT RESOLUTION
  ↓
OVERRIDE APPLICATION
  ↓
DECISION SYNTHESIS
  ↓
OUTPUT GENERATION
```

### Flow Description

1. **INPUT** — Raw data enters the system (user event, sensor data, API call, etc.)
2. **SIGNAL EXTRACTION** — Input is transformed into typed signals the engine understands
3. **CONDITION EVALUATION** — Each condition in each rule is evaluated against available signals
4. **RULE ACTIVATION** — Rules whose condition sets are satisfied become active candidates
5. **CONFLICT DETECTION** — System identifies when multiple active rules produce incompatible decisions
6. **PRIORITY + CONFIDENCE STACKING** — Active rules are ranked by priority tier, then by confidence within tier
7. **CONFLICT RESOLUTION** — Conflicts are resolved via resolution strategy (highest priority, weighted consensus, domain logic, etc.)
8. **OVERRIDE APPLICATION** — Manual, system, or emergency overrides are applied if present
9. **DECISION SYNTHESIS** — Final decision(s) are constructed with provenance metadata
10. **OUTPUT GENERATION** — Decision + confidence + explanation + audit trail is returned

---

## B. CORE ABSTRACTIONS

### 1. Rule

**Definition:**  
A named, priority-tagged logical unit that evaluates a condition set and, if activated, proposes a decision.

**Anatomy:**
- **ID** — Unique identifier
- **Name** — Human-readable label
- **Priority** — Numeric rank (higher = more important)
- **Priority Group** — Categorical tier (e.g., SAFETY > COMPLIANCE > UX > MONETIZATION)
- **Condition Set** — Logical expression of conditions (AND/OR/NOT)
- **Decision Template** — What the rule proposes if activated
- **Confidence Formula** — How to compute confidence from signal strength
- **Conflict Strategy** — How this rule behaves in conflicts (OVERRIDE, MERGE, DEFER)
- **Metadata** — Author, version, rationale, tags

**Behavior:**
- Evaluated independently
- May activate, partially activate, or fail to activate
- Emits confidence score when activated
- Does NOT execute actions — it proposes decisions

---

### 2. Condition

**Definition:**  
A single testable assertion about a signal.

**Types:**

**HARD Condition** — Binary (true/false)
- Example: `user.age >= 18`
- Must be satisfied for rule activation

**SOFT Condition** — Probabilistic (0–1 signal strength)
- Example: `sentiment_score > 0.7`
- Contributes to confidence, not activation

**COMPOSITE Condition** — Logical combination
- Example: `(age >= 18 AND country == "US") OR is_verified`

**Anatomy:**
- **Signal Reference** — Which signal to evaluate
- **Operator** — Comparison method (==, >, <, IN, CONTAINS, MATCHES, etc.)
- **Threshold** — Expected value
- **Weight** — Importance within condition set (default 1.0)
- **Fallback** — Behavior when signal is missing (FAIL, SKIP, DEFAULT)

---

### 3. Signal

**Definition:**  
A typed, named value extracted from input data.

**Anatomy:**
- **Name** — Canonical identifier (e.g., `user.age`, `content.toxicity`)
- **Type** — Data type (NUMBER, STRING, BOOLEAN, ENUM, ARRAY, OBJECT)
- **Value** — Actual data
- **Confidence** — How certain we are this signal is accurate (0–1)
- **Source** — Where it came from (user input, ML model, database, sensor, etc.)
- **Timestamp** — When it was generated

**Behavior:**
- Signals are immutable within an evaluation
- Missing signals do NOT crash evaluation — conditions handle absence
- Low-confidence signals reduce rule confidence

---

### 4. Decision

**Definition:**  
A proposed action or output state.

**Anatomy:**
- **Type** — What kind of decision (ALLOW, BLOCK, REDIRECT, RECOMMEND, PRICE, etc.)
- **Payload** — Structured data (e.g., `{"action": "block", "reason": "spam"}`)
- **Confidence** — How confident the engine is in this decision (0–1)
- **Provenance** — Which rules contributed to this decision
- **Conflicts** — Other decisions that were suppressed
- **Override Applied** — Whether manual/system override altered this decision

**Behavior:**
- Multiple decisions may be emitted if non-conflicting
- Decisions are NOT executed by the engine — the caller decides whether to execute

---

### 5. Conflict

**Definition:**  
A state where multiple activated rules propose incompatible decisions.

**Detection:**
- Decision type collision (e.g., ALLOW vs. BLOCK)
- Mutually exclusive payloads (e.g., route to A vs. route to B)
- Domain-specific logic (e.g., two price recommendations)

**Resolution Strategies:**

**PRIORITY_WINS** — Highest priority rule wins
- Simplest
- Ignores confidence

**CONFIDENCE_WINS** — Highest confidence wins
- Useful when priority is equal

**WEIGHTED_PRIORITY_CONFIDENCE** — Score = priority × confidence
- Balanced approach

**DOMAIN_SPECIFIC** — Custom logic
- Example: For pricing, take average of top 3 rules
- Example: For safety, BLOCK always wins regardless of priority

**OVERRIDE_FIRST** — Check for overrides before applying other strategies

**MULTI_WINNER** — Allow multiple decisions if domain permits
- Example: Multiple recommendations

---

### 6. Override

**Definition:**  
A mechanism to short-circuit normal evaluation and force a specific decision.

**Types:**

**MANUAL_OVERRIDE** — Human operator
- Highest authority
- Time-bound or permanent
- Must include reason

**SYSTEM_OVERRIDE** — Automated system logic
- Example: Circuit breaker triggered
- Example: Rate limit exceeded

**EMERGENCY_OVERRIDE** — Kill-switch
- Immediate, unconditional
- Bypasses all rules
- Example: "Block all content from domain X"

**Anatomy:**
- **ID** — Unique identifier
- **Type** — MANUAL | SYSTEM | EMERGENCY
- **Scope** — What it applies to (specific rule, rule group, all rules)
- **Decision** — Forced decision
- **Reason** — Explanation
- **Author** — Who/what created it
- **Valid From / Until** — Time window (optional)
- **Audit Trail** — Logged to immutable store

**Behavior:**
- Evaluated BEFORE normal rule evaluation (for pre-emption)
- Or AFTER conflict resolution (for post-resolution correction)
- Always logged
- Can be revoked

---

### 7. Evaluation Context

**Definition:**  
The complete runtime state for a single evaluation.

**Contents:**
- **Signals** — All extracted signals
- **Active Rules** — Rules eligible for evaluation
- **Overrides** — Active overrides at evaluation time
- **Metadata** — Timestamp, session ID, user ID, etc.
- **Historical State** — Optional: prior decisions, feedback

**Behavior:**
- Immutable during evaluation
- May include derived signals computed from raw signals
- Passed to all evaluation stages

---

## C. EVALUATION LIFECYCLE

### Step 1: INPUT INGESTION

**Input:** Raw data (JSON, event, API request, etc.)

**Process:**
- Validate input schema
- Extract timestamp, session identifiers
- Create evaluation context

**Output:** Evaluation Context (partial)

---

### Step 2: SIGNAL EXTRACTION

**Input:** Raw data + signal extraction rules

**Process:**
- Apply signal extractors (parsers, ML models, lookups)
- Transform raw data into typed signals
- Attach confidence to each signal
- Handle missing/malformed data gracefully

**Output:** Evaluation Context (with signals)

**Example:**
```
Input: {"user_id": 123, "message": "Hello!", "ip": "192.168.1.1"}

Signals:
- user.id = 123 (confidence: 1.0, source: input)
- content.text = "Hello!" (confidence: 1.0, source: input)
- content.length = 6 (confidence: 1.0, source: derived)
- user.ip_reputation = 0.95 (confidence: 0.8, source: external_api)
- content.toxicity = 0.02 (confidence: 0.9, source: ml_model)
```

---

### Step 3: CONDITION EVALUATION

**Input:** Signals + Rule Set

**Process:**
- For each rule:
  - For each condition in the rule's condition set:
    - Check if required signal exists
    - If missing:
      - Apply fallback strategy (FAIL, SKIP, DEFAULT)
    - If present:
      - Evaluate condition against signal value
      - Record result (true/false) and strength (0–1)
  - Combine condition results via boolean logic (AND/OR/NOT)
  - Apply condition weights

**Output:** Per-rule evaluation result (ACTIVATED | PARTIAL | FAILED)

**Example:**
```
Rule: "Block Spam"
Conditions:
- content.toxicity > 0.8 (weight: 1.0) → FALSE (value: 0.02)
- user.ip_reputation < 0.5 (weight: 0.5) → FALSE (value: 0.95)
Logic: OR
Result: FAILED (neither condition satisfied)
```

---

### Step 4: RULE ACTIVATION

**Input:** Condition evaluation results

**Process:**
- Filter rules to only those with ACTIVATED status
- For each activated rule:
  - Compute confidence score using rule's confidence formula
  - Formula considers:
    - Signal confidence (e.g., average of all signal confidences)
    - Condition strength (for soft conditions)
    - Historical accuracy (optional)
  - Instantiate decision template with signal values

**Output:** List of active rules with proposed decisions + confidence

**Example:**
```
Active Rules:
1. Rule "Approve High-Rep User"
   - Priority: 100
   - Priority Group: UX
   - Decision: ALLOW
   - Confidence: 0.92
   
2. Rule "Flag New Account"
   - Priority: 80
   - Priority Group: COMPLIANCE
   - Decision: REVIEW
   - Confidence: 0.85
```

---

### Step 5: CONFLICT DETECTION

**Input:** Active rules with proposed decisions

**Process:**
- Compare decision types across active rules
- Detect incompatibilities:
  - Type collision (ALLOW vs. BLOCK)
  - Payload collision (route to A vs. route to B)
  - Domain-specific collision (defined per deployment)
- Group conflicting rules into conflict sets

**Output:** Conflict sets (groups of mutually exclusive rules)

**Example:**
```
Conflict Set 1:
- Rule "Approve High-Rep User" → ALLOW (priority: 100, confidence: 0.92)
- Rule "Block Banned Keyword" → BLOCK (priority: 200, confidence: 0.78)
```

---

### Step 6: PRIORITY + CONFIDENCE STACKING

**Input:** Conflict sets

**Process:**
- For each conflict set:
  - Group rules by priority group (SAFETY > COMPLIANCE > UX > MONETIZATION)
  - Within each priority group, sort by:
    - Numeric priority (descending)
    - Confidence (descending, as tiebreaker)
  - Create ranked list

**Output:** Ranked conflict sets

**Example:**
```
Conflict Set 1 (ranked):
1. Rule "Block Banned Keyword" → BLOCK
   - Priority Group: SAFETY
   - Priority: 200
   - Confidence: 0.78
   
2. Rule "Approve High-Rep User" → ALLOW
   - Priority Group: UX
   - Priority: 100
   - Confidence: 0.92
```

---

### Step 7: CONFLICT RESOLUTION

**Input:** Ranked conflict sets

**Process:**
- For each conflict set:
  - Apply resolution strategy:
    - **PRIORITY_WINS:** Select highest priority
    - **CONFIDENCE_WINS:** Select highest confidence
    - **WEIGHTED:** Select highest (priority × confidence)
    - **DOMAIN_SPECIFIC:** Apply custom logic
    - **MULTI_WINNER:** Keep all if allowed
  - Suppress non-winning rules
  - Record suppression reason

**Output:** Resolved decisions with suppression metadata

**Example:**
```
Resolution Strategy: PRIORITY_WINS (within priority group)

Winning Decision:
- Rule "Block Banned Keyword" → BLOCK
- Confidence: 0.78
- Reason: Priority Group SAFETY > UX

Suppressed Decisions:
- Rule "Approve High-Rep User" → ALLOW
- Suppression Reason: "Lower priority group (UX < SAFETY)"
```

---

### Step 8: OVERRIDE APPLICATION

**Input:** Resolved decisions + active overrides

**Process:**
- Check if any overrides apply to current context
- If override matches:
  - Replace resolved decision with override decision
  - Record original decision in audit trail
  - Attach override metadata (reason, author, timestamp)
- Overrides bypass all prior logic

**Output:** Final decisions with override metadata

**Example:**
```
Original Decision: BLOCK (from "Block Banned Keyword")

Active Override:
- Type: MANUAL_OVERRIDE
- Scope: user.id == 123
- Decision: ALLOW
- Reason: "VIP user exception"
- Author: admin@company.com
- Valid Until: 2026-02-01

Final Decision: ALLOW (overridden)
```

---

### Step 9: DECISION SYNTHESIS

**Input:** Final decisions + full evaluation state

**Process:**
- Aggregate all final decisions
- Compute aggregate confidence (if multiple decisions)
- Compile provenance:
  - Rules triggered
  - Rules suppressed
  - Conflicts detected
  - Overrides applied
- Generate human-readable explanation

**Output:** Decision object(s)

---

### Step 10: OUTPUT GENERATION

**Input:** Decision objects

**Process:**
- Serialize to output format (JSON, protobuf, etc.)
- Include full audit trail
- Return to caller

**Output:** Engine response

**Example Output Schema:**
```json
{
  "decisions": [
    {
      "type": "ALLOW",
      "payload": {"action": "approve", "confidence": 0.92},
      "confidence": 0.92,
      "rules_triggered": ["Approve High-Rep User"],
      "rules_suppressed": [],
      "override_applied": {
        "type": "MANUAL_OVERRIDE",
        "reason": "VIP user exception",
        "author": "admin@company.com"
      }
    }
  ],
  "conflicts_detected": [
    {
      "rules": ["Block Banned Keyword", "Approve High-Rep User"],
      "resolution_strategy": "PRIORITY_WINS",
      "winner": "Block Banned Keyword",
      "suppressed": ["Approve High-Rep User"]
    }
  ],
  "signals_used": [
    {"name": "user.id", "value": 123, "confidence": 1.0},
    {"name": "content.toxicity", "value": 0.02, "confidence": 0.9}
  ],
  "evaluation_time_ms": 45,
  "timestamp": "2026-01-05T12:34:56Z"
}
```

---

## D. DESIGN CONSTRAINTS

### What ITT++ WILL NOT Do

#### 1. NO Execution
- The engine proposes decisions
- The engine does NOT execute actions
- Execution is the caller's responsibility
- Rationale: Separation of concerns, auditability, testability

#### 2. NO Action Scheduling
- No cron jobs
- No delayed execution
- No retry logic
- Rationale: This is not a workflow orchestrator (use Temporal/Airflow for that)

#### 3. NO Data Storage
- No built-in database
- No state persistence (except optional audit log integration)
- Caller provides signals; engine evaluates
- Rationale: Stay stateless for horizontal scaling

#### 4. NO UI
- No dashboards
- No rule builder GUI
- Rules are JSON/YAML/code
- Rationale: UI is a separate layer; engine is a library/service

#### 5. NO Magic AI
- No "auto-learn best rules"
- No "GPT, figure it out"
- Rules are explicit, authored by humans or deterministic systems
- Rationale: Determinism and auditability are non-negotiable

#### 6. NO External API Calls During Evaluation
- Signals must be provided upfront
- No mid-evaluation network requests
- Rationale: Evaluation must be fast, deterministic, testable

#### 7. NO Multi-Tenancy Logic
- Engine is single-tenant per evaluation
- Caller handles multi-tenancy
- Rationale: Keep core simple

#### 8. NO Business Logic Hardcoding
- Engine is domain-agnostic
- Domain logic lives in rules, not engine code
- Rationale: Maximum reusability

---

## ENGINEERING CONTRACTS

### Performance Guarantees

- **Latency:** < 100ms for typical rule sets (< 1000 rules)
- **Scalability:** Linear complexity with rule count (O(n))
- **Concurrency:** Thread-safe, stateless evaluation

### Determinism Guarantee

- Same signals + same rules + same overrides = same decision
- No hidden state
- No random behavior (unless explicitly in signal extraction)

### Auditability Guarantee

- Every decision is fully traceable
- Every suppression is logged
- Every override is recorded
- Output contains complete provenance

### Extensibility Points

- Signal extractors (plug in custom parsers/models)
- Conflict resolution strategies (plug in domain logic)
- Confidence formulas (plug in custom scoring)
- Override sources (plug in external systems)

---

## NEXT STEPS (NOT IN THIS DOCUMENT)

Once this architecture is approved:

1. Define JSON schema for rules, conditions, signals
2. Implement in Python (reference implementation)
3. Implement in TypeScript (web/edge deployment)
4. Create test suite with adversarial cases
5. Build audit log schema
6. Write API specification (REST/gRPC)
7. Create LLM integration guide (for agent-driven rule generation)

---

## APPROVAL CHECKLIST

- [ ] Execution flow is unambiguous
- [ ] Core abstractions are clearly defined
- [ ] Evaluation lifecycle is step-by-step reproducible
- [ ] Design constraints prevent scope creep
- [ ] Another team could implement this without guessing
- [ ] No hand-wavy "AI magic" language
- [ ] Production-grade thinking (performance, auditability, scalability)

---

**END OF CORE ARCHITECTURE**

This document is the source of truth for ITT++ engine behavior.  
All implementations must conform to this specification.
