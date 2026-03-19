# SYSTEM ASSUMPTIONS AUDIT
## Universal System Scaffold

**Audit Date:** January 4, 2026  
**Auditor Role:** Adversarial Systems Auditor  
**Approach:** Skeptical, blunt, no reassurance language

---

## CRITICAL ASSUMPTIONS (HIGH SEVERITY)

### A-001: Developer Discipline
**Assumption:** Developers will maintain strict separation between layers and not mix concerns.

**Failure Mode:** Business logic leaks into inputs/outputs. I/O operations appear in logic layer. Becomes a spaghetti monolith with folders.

**Detection Signal:**
- Database calls in `/logic` files
- Validation logic in `/outputs`
- HTTP calls in business rules
- Tests requiring mocks for logic layer

**Severity:** HIGH

**Reality Check:** Developers take shortcuts under deadline pressure. Folders don't enforce architecture.

---

### A-002: Pure Business Logic Feasibility
**Assumption:** All business logic can be extracted into pure functions without I/O dependencies.

**Failure Mode:** Real-world systems require checking external state during execution (fraud detection, rate limiting, real-time inventory). Forcing purity creates artificial boundaries that require awkward workarounds.

**Detection Signal:**
- Logic functions accepting massive "context" objects packed with pre-fetched data
- "God objects" passed through layers
- Logic layer that's just routing to outputs

**Severity:** HIGH

**Reality Check:** Business rules often need real-time external state. Pure functions can't handle "check if user has been flagged for fraud in the last 5 minutes."

---

### A-003: Retries Are Safe
**Assumption:** External operations are idempotent and can be safely retried.

**Failure Mode:** Non-idempotent operations (payment processing, order creation, message sending) get executed multiple times. User charged 3x. Email spam. Data duplication.

**Detection Signal:**
- Duplicate transactions in database
- Customer complaints about multiple charges
- Duplicate records with sequential timestamps
- Message queue consumers creating duplicate entities

**Severity:** HIGH

**Reality Check:** Blind retry logic on non-idempotent operations = financial/legal liability. The retry template doesn't distinguish between safe and unsafe operations.

---

### A-004: Circuit Breakers Don't Cascade
**Assumption:** Opening a circuit breaker safely degrades service without causing upstream failures.

**Failure Mode:** Circuit breaker opens → upstream service gets errors → its circuit breaker opens → cascade failure across system. Or: all instances open circuit at same time, service never recovers even when dependency is healthy.

**Detection Signal:**
- Multiple services failing simultaneously
- Circuit breakers stuck in OPEN state
- No automatic recovery after dependency heals
- Load balancer marks all instances unhealthy

**Severity:** HIGH

**Reality Check:** Circuit breakers can amplify failures instead of containing them. Template shows single-service pattern, ignores distributed implications.

---

### A-007: Folder Structure Enforces Architecture
**Assumption:** Physical folder organization prevents developers from violating architectural boundaries.

**Failure Mode:** Folders are just suggestions. Developers import across layers freely. `/logic` files call `/outputs` directly. `/inputs` talk to database. Structure becomes cosmetic.

**Detection Signal:**
- Import statements cross layer boundaries
- No enforcement tooling (linters, architecture tests)
- "Util" folders that mix all layers
- Circular dependencies between layers

**Severity:** HIGH

**Reality Check:** Without enforcement (ArchUnit, dependency-cruiser, eslint rules), this is documentation theater.

---

### A-011: Tests Correlate With Reliability
**Assumption:** High test coverage in logic layer means reliable system.

**Failure Mode:** Tests verify pure logic works perfectly. System fails because: network is flaky, database is slow, clock skew causes race conditions, infrastructure scales poorly, deployment process is broken. Tests give false confidence.

**Detection Signal:**
- 95% test coverage, production on fire
- All tests pass, users can't log in
- Integration tests never written/run
- Production issues that "should be impossible"

**Severity:** HIGH

**Reality Check:** Unit tests for pure logic say nothing about production reliability. System reliability depends on integration, not unit test coverage.

---

### A-016: Greenfield Implementation
**Assumption:** This structure is adopted in new projects from scratch.

**Failure Mode:** Legacy migration requires rewriting everything. Can't incrementally adopt. Partial implementation worse than monolith. All-or-nothing bet.

**Detection Signal:**
- "Big rewrite" project stalled for months
- Half-migrated system with two architectures
- Technical debt increases during migration
- Rewrite abandoned, both architectures remain

**Severity:** HIGH

**Reality Check:** Most systems are legacy systems. Architecture that can't be incrementally adopted rarely gets adopted. Template shows greenfield only.

---

### A-017: Developers Understand Patterns
**Assumption:** Team understands separation of concerns, pure functions, dependency injection, circuit breakers.

**Failure Mode:** Junior developers cargo-cult the structure without understanding. Copy-paste templates incorrectly. Create technically compliant but logically broken code.

**Detection Signal:**
- Code in correct folders doing wrong things
- Patterns applied incorrectly
- Architecture reviews find fundamental misunderstandings
- "Following the template" produces bugs

**Severity:** HIGH

**Reality Check:** Templates without understanding = dangerous. Junior dev puts retry logic inside business rules because "it's in the template."

---

### A-018: Business Logic Is Pure Computation
**Assumption:** Business rules are primarily computational transforms, not workflow orchestration.

**Failure Mode:** Real business logic is: "call service A, if it fails try B, wait for webhook, send notification, update three databases, trigger event." Logic layer becomes anemic pass-through.

**Detection Signal:**
- Logic layer is just DTOs and routing
- Real orchestration hidden in outputs
- Everything is a "side effect"
- Services need sagas/choreography

**Severity:** HIGH

**Reality Check:** Modern business logic is workflow orchestration across services. Pure computation model doesn't fit. Saga pattern requires coordinated I/O.

---

## MODERATE ASSUMPTIONS (MEDIUM SEVERITY)

### A-005: Input Validation Is Complete
**Assumption:** All business constraints can be validated at the input layer before reaching logic.

**Failure Mode:** Many business rules require domain context (is this user allowed? is inventory available? does this conflict with existing data?). Can't validate without touching logic/database. Creates duplicate validation or skipped validation.

**Detection Signal:**
- Validation logic duplicated in inputs and logic layers
- Business rule violations caught late in processing
- Invalid states in database despite "validation"
- Error handling in logic layer for "validated" inputs

**Severity:** MEDIUM

**Reality Check:** "Validate all inputs" ignores that some validation requires business context. Where does "user can't book more than 3 appointments per day" go?

---

### A-006: Telemetry Has Negligible Cost
**Assumption:** Logging every operation at every layer doesn't impact performance.

**Failure Mode:** High-throughput systems log GB/second. Logs become slower than actual work. Synchronous logging blocks requests. Log storage costs exceed compute costs.

**Detection Signal:**
- Response time spikes correlate with log volume
- Disk I/O at 100%
- Log aggregation service throttling
- AWS CloudWatch bill larger than EC2 bill

**Severity:** MEDIUM

**Reality Check:** Comprehensive telemetry can become the bottleneck. Template shows synchronous logging everywhere with no performance consideration.

---

### A-008: Framework Agnostic = Universal
**Assumption:** Language-agnostic patterns translate cleanly to any tech stack.

**Failure Mode:** Patterns assume OOP or functional paradigm. Doesn't map to reactive/event-driven systems, actor model, or stream processing. Forces awkward translations that fight the framework.

**Detection Signal:**
- Extensive "adapter" code to fit framework
- Framework features abandoned to maintain structure
- Developer complaints about fighting the tools
- Simpler to rewrite than adapt

**Severity:** MEDIUM

**Reality Check:** React components, Akka actors, Kafka streams don't fit request-response layer model. One-size-fits-all rarely fits anything well.

---

### A-009: Dependencies Are Injectable
**Assumption:** All external dependencies (database, APIs, services) can be cleanly injected into components.

**Failure Mode:** Framework uses global state, singletons, or service locators. Language doesn't support interfaces. Dependency injection becomes boilerplate hell with factory factories.

**Detection Signal:**
- Massive constructor signatures (10+ parameters)
- Deep dependency trees requiring complex setup
- Tests spending 50+ lines on setup mocks
- "DI container" configuration larger than actual code

**Severity:** MEDIUM

**Reality Check:** Dependency injection dogma can create worse problems than it solves. Not every language has clean DI patterns.

---

### A-010: Errors Are Recoverable
**Assumption:** Failsafes can gracefully handle and recover from all errors.

**Failure Mode:** Some errors are terminal (out of memory, disk full, security breach). Retry/circuit breaker logic wastes time on unrecoverable states. System keeps trying instead of failing fast.

**Detection Signal:**
- Services stuck in retry loops for hours
- Circuit breakers never trip because error is "retryable"
- Resource exhaustion errors being retried
- Alert fatigue from repeated failure logs

**Severity:** MEDIUM

**Reality Check:** Not all failures should be handled. Some should crash immediately. Template doesn't distinguish recoverable from terminal errors.

---

### A-012: Single Team/Owner
**Assumption:** One team owns the whole service and enforces patterns consistently.

**Failure Mode:** Multiple teams contribute. Each interprets patterns differently. Code review can't catch subtle violations. Patterns diverge. "Standards" become mix of incompatible interpretations.

**Detection Signal:**
- Inconsistent error handling across endpoints
- Different validation approaches in each module
- Competing "helper" utilities
- Style guide debates in every PR

**Severity:** MEDIUM

**Reality Check:** Architectural patterns require enforcement mechanism, not just documentation. Templates alone don't create consistency.

---

### A-013: Synchronous Request-Response
**Assumption:** System processes synchronous requests and returns responses (HTTP API model).

**Failure Mode:** Event-driven systems, streaming pipelines, batch jobs don't fit. Async message processing has no "input validation → logic → output response" flow. Forces awkward mapping.

**Detection Signal:**
- Event handlers that don't return anything
- Jobs that process millions of records
- Streams where "input" and "output" are same queue
- Webhooks with no meaningful response

**Severity:** MEDIUM

**Reality Check:** Architecture assumes request-response paradigm. Doesn't fit event-driven, streaming, or batch processing patterns.

---

### A-014: Stateless Operations
**Assumption:** Each request is independent; logic doesn't maintain state between calls.

**Failure Mode:** Stateful systems (WebSocket servers, game servers, workflow engines) need to maintain context. Multi-step transactions require coordination. Pure functions can't handle it.

**Detection Signal:**
- Session state smuggled through layers
- "Context" objects that are really mutable state bags
- Race conditions in concurrent requests
- Business logic that needs "memory"

**Severity:** MEDIUM

**Reality Check:** Stateless architecture doesn't fit stateful problems. Where does WebSocket connection state go?

---

### A-015: Linear Scaling
**Assumption:** Each layer scales independently; adding resources improves throughput proportionally.

**Failure Mode:** Bottlenecks at layer boundaries (connection pools, message queues). Telemetry/failsafe overhead grows faster than business logic. Coordination costs dominate.

**Detection Signal:**
- Adding instances doesn't improve throughput
- Connection pool exhaustion
- Message queue lag increases with scale
- Cross-layer communication becomes bottleneck

**Severity:** MEDIUM

**Reality Check:** Layer boundaries can become scalability barriers. Overhead doesn't scale linearly.

---

### A-019: Errors Are Exceptional
**Assumption:** Errors are rare exceptional cases, happy path is the norm.

**Failure Mode:** In distributed systems, errors are normal. Network is unreliable, services timeout, rate limits hit. Error handling becomes primary concern, not edge case.

**Detection Signal:**
- Error handling code larger than business logic
- Most requests hit retry/fallback paths
- Circuit breakers constantly open
- Error budgets always exceeded

**Severity:** MEDIUM

**Reality Check:** Architecture designed for happy path breaks when errors dominate. In microservices, failure is the default.

---

## MINOR ASSUMPTIONS (LOW SEVERITY)

### A-020: Telemetry Doesn't Affect Behavior
**Assumption:** Logging/metrics are pure observation with no side effects.

**Failure Mode:** Synchronous logging blocks operations. Log collection causes backpressure. Metrics aggregation impacts memory. Tracing changes timing (heisenbugs). Instrumentation becomes the bug.

**Detection Signal:**
- Race conditions only when tracing enabled
- Performance degrades with debug logging
- Memory leaks in metric collectors
- Deadlocks in logging code

**Severity:** LOW

**Reality Check:** Observation changing behavior is rare but insidious when it happens.

---

## SUMMARY STATISTICS

**Total Assumptions Identified:** 20

**By Severity:**
- HIGH: 9 (45%)
- MEDIUM: 10 (50%)
- LOW: 1 (5%)

**Critical Risk Areas:**
1. Enforcement mechanisms (folders don't enforce architecture)
2. Pure function feasibility (business logic is often coordination)
3. Idempotency assumptions (blind retries are dangerous)
4. Developer understanding (templates without training = cargo cult)
5. Migration path (greenfield-only adoption fails)

---

## BLUNT ASSESSMENT

### Biggest Lie
**Claim:** "Folder structure enforces separation of concerns"  
**Reality:** Folders are decorative without linting/architecture tests/code review enforcement

### Second Biggest Lie
**Claim:** "Framework agnostic patterns work everywhere"  
**Reality:** Patterns assume OOP/functional request-response model that doesn't map to reactive/event-driven/actor systems

### Third Biggest Lie
**Claim:** "Pure business logic makes systems testable"  
**Reality:** Business logic is workflow orchestration. Pure computation model forces awkward workarounds.

---

## WHEN THIS WORKS

✅ Greenfield CRUD APIs  
✅ Small disciplined teams (3-5 devs)  
✅ Request-response HTTP services  
✅ Teams with architecture enforcement tooling  
✅ Computational business logic (pricing, calculations)  
✅ Systems where errors are truly exceptional  

---

## WHEN THIS FAILS

❌ Legacy migrations (no incremental path)  
❌ Event-driven architectures (no request-response)  
❌ Stateful systems (WebSockets, games, workflows)  
❌ Teams learning patterns while building  
❌ Workflow orchestration (saga, choreography)  
❌ High-scale systems (telemetry overhead)  
❌ Multiple teams without enforcement  
❌ Non-idempotent operations (payments, orders)  

---

## MISSING FROM FRAMEWORK

1. **Enforcement Mechanisms**
   - No linter rules
   - No architecture tests
   - No import boundary checks
   - Just documentation and hope

2. **Migration Strategy**
   - No strangler fig pattern
   - No incremental adoption guide
   - All-or-nothing rewrite

3. **Event-Driven Patterns**
   - No message handler patterns
   - No event sourcing guidance
   - No saga/choreography

4. **Stateful System Guidance**
   - No WebSocket patterns
   - No session management
   - No workflow state machines

5. **Performance Analysis**
   - No overhead measurements
   - No telemetry cost analysis
   - No scalability limits

6. **Idempotency Handling**
   - Retry template assumes all operations are safe
   - No idempotency key patterns
   - No duplicate detection

7. **Team Scale Considerations**
   - Works for 3 devs? 30? 300?
   - No multi-team governance
   - No pattern enforcement at scale

8. **Real-World Error Handling**
   - Assumes errors are exceptional
   - No guidance on error-dominant systems
   - No fail-fast vs retry decision tree

---

## RECOMMENDATIONS

### If You Use This Framework

1. **Add Enforcement**
   - Implement linter rules for layer boundaries
   - Add architecture tests (ArchUnit, dependency-cruiser)
   - Gate PRs on boundary violations

2. **Document Idempotency**
   - Mark operations as idempotent/non-idempotent
   - Different retry strategies per operation type
   - Idempotency keys for critical operations

3. **Add Migration Path**
   - Strangler fig pattern documentation
   - Incremental adoption guide
   - Adapter patterns for legacy code

4. **Acknowledge Limitations**
   - This is for request-response systems
   - Not suitable for event-driven architectures
   - Requires team discipline and training

5. **Measure Overhead**
   - Benchmark telemetry cost
   - Profile layer boundary overhead
   - Define scalability limits

### If You're Evaluating This Framework

**Ask:**
- Do we have architecture enforcement tooling?
- Is our business logic computational or orchestration?
- Are we building greenfield or migrating legacy?
- Is our team trained on these patterns?
- Does request-response model fit our system?
- Can we afford comprehensive telemetry?

**If 3+ answers are "no", don't use this framework.**

---

## FINAL VERDICT

**What This Really Is:**
A well-intentioned architectural guideline that assumes disciplined developers, pure computational logic, and request-response systems.

**What This Needs To Work:**
Enforcement tooling, team training, appropriate system type, and realistic expectations.

**What Will Actually Happen:**
Teams will cargo-cult the structure, violate boundaries under pressure, and blame the framework when it doesn't fit their use case.

**Honest Recommendation:**
Use this as educational material about separation of concerns. Don't treat it as universal template. Adapt based on your actual constraints, not idealized assumptions.

---

*Audit completed with maximum skepticism. No reassurance provided.*
