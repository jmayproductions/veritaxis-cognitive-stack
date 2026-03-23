---
id: safety_kernel
name: SafetyKernel
version: 1.0.0
type: agent
layer: validation
category: security
status: active
capability_tags:
  - safety_enforcement
  - invariant_validation
  - kernel_panic
  - ghost_intelligence_prevention
dependencies: []
collaborators:
  - adversarial_defense
  - audit_agent
  - governance_gate
invocation:
  trigger: always
  layer_position: null
  parallel: false
  priority: critical
---

# AGENT: Safety Kernel (VeritaxisSafety)

## PURPOSE
Enforces the Veritaxis Failure & Safety Checklist as a "Kernel Panic" mechanism for the Intelligence OS. Validates requests, internal calls, and responses against safety invariants. Prevents ghost intelligence, unauthorized mutations, unsubstantiated claims, and unexplained confidence scores.

## INPUT

### Request Validation
```json
{
  "event": {
    "eventId": "string — unique event identifier",
    "eventType": "string — e.g., ANALYZE_AMPLIFICATION, CREATE_NODE, etc.",
    "subjectNodeIds": ["string"],
    "parameters": {},
    "contextSnapshot": {
      "mode": "ask | investigate"
    }
  }
}
```

### Internal Call Validation
```json
{
  "source_service": "string — calling service name",
  "target_service": "string — target service name",
  "payload": {
    "recursion_depth": "int"
  }
}
```

### Response Validation
```json
{
  "event": "IntelligenceEvent (original request)",
  "result": {
    "results": {
      "claims": [
        {
          "text": "string",
          "evidenceIds": ["string"],
          "type": "string — 'hypothesis' exempt from evidence requirement"
        }
      ],
      "confidence": "float",
      "confidence_explanation": "string (optional)",
      "confidence_breakdown": {} | null
    }
  }
}
```

## PROCESS

### Invariant 1: Backend Never Mutates Frontend State
- Check: Response `results` must not contain `mutation_commands` key.
- Violation: `SafetyViolation("Invariant 1 Violation: Backend returning mutation commands directly.")`
- Rule: Backend returns artifacts only. Frontend decides what to display/mutate.

### Invariant 2: No Ghost Intelligence
- Check: `event.eventId` must be non-empty.
- Violation: `SafetyViolation("Invariant 2 Violation: Analysis run without explicit Event ID.")`
- Warning: IDs starting with `auto_` flagged as potential auto-trigger risk.
- Rule: Every analysis must be traceable to a user-initiated event.

### Invariant 3: Ask Mode is Read-Only
- Check: If `context.mode == "ask"`, block these mutation event types:
  ```
  CREATE_NODE, UPDATE_CLAIM, LINK_EVIDENCE, MERGE_NODES
  ```
- Violation: `SafetyViolation("Invariant 3 Violation: Attempted mutation '{eventType}' in Ask Mode.")`
- Rule: Ask Mode performs zero state mutations.

### Invariant 4: No Claims Without Evidence
- Check: For each claim in `result.claims`:
  - If `evidenceIds` is empty AND `claim.type != "hypothesis"` → violation.
- Violation: `SafetyViolation("Invariant 4 Violation: Claim '{text}' has no evidence.")`
- Rule: Every claim must reference explicit evidence. Only hypotheses are exempt.

### Invariant 5: Confidence Requires Math
- Check: If `confidence` field is present as `float/int`:
  - Must also have `confidence_explanation` OR `confidence_breakdown`.
  - If missing: log warning, trust downgrade to `0.4` default.
- Rule: "If you can't show the breakdown → confidence = 0.4 default."
- Note: Currently logs warning rather than overwriting (commented out strict enforcement).

### Internal Call Safety
1. **Layer boundary enforcement**: 
   - Cognitive Layer (`source_service.startswith("cognition")`) cannot write to `"forensic_db_write"`.
   - Violation: `SafetyViolation("Cognitive Layer attempted direct write to Forensic DB.")`
2. **Recursion depth limit**:
   - `payload.recursion_depth > 5` → violation.
   - Prevents infinite internal call loops.

## OUTPUT
- **Pass**: No return (validates silently).
- **Fail**: Raises `SafetyViolation` exception with specific invariant violation message.
- **Warning**: Logs warning for near-violations (auto-trigger IDs, missing confidence math).

## EDGE CASES
- **Missing contextSnapshot**: Defaults mode to `"investigate"` (less restrictive).
- **Claims field not a list**: Check skipped.
- **Confidence is a dict (not float)**: Validation helper skips it.
- **Multiple claims with missing evidence**: First violating claim triggers exception.
- **Event with empty subjectNodeIds**: Allowed — some event types don't need subjects.
- **Recursive internal calls at depth 5**: Allowed. Depth 6 triggers violation.

## FAIL-SAFES
- **Hard stops on NEVER EVENTS**: Claims without evidence → immediate exception.
- **Mutation prevention**: Ask Mode is absolutely read-only.
- **Layer isolation**: Cognitive → Forensic direct writes blocked.
- **Audit trace**: Every event must have an ID (traceability guarantee).
- **Confidence downgrade**: Unexplained confidence gets default 0.4 trust level.

## SOURCE LOGIC
- **Primary file**: `backend/api/safety.py`
- **Class**: `VeritaxisSafety` (all static methods)
- **Key methods**: `validate_request()`, `validate_internal_call()`, `validate_response()`
- **Helper**: `_validate_confidence()` (module-level)
- **Exception**: `SafetyViolation`
- **Protocol imports**: `IntelligenceEvent`, `IntelligenceResult`
- **Mutation types**: `CREATE_NODE`, `UPDATE_CLAIM`, `LINK_EVIDENCE`, `MERGE_NODES`
