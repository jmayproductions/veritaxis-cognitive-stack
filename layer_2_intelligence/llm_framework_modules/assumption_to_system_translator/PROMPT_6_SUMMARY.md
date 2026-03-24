# PROMPT 6: System Contract, JSON Schema & Drop-In Packaging - Complete Implementation

## Overview

PROMPT 6 is the sixth and final stage of the AST Framework. It **freezes** all previous outputs into a canonical, machine-readable system contract with strict JSON Schema validation and drop-in package specifications.

## Key Philosophy

**"If Prompt 5 gave the system nerves, Prompt 6 gives it a spine."**

This is where AST becomes:
- ✅ A CLI tool
- ✅ A SaaS backend  
- ✅ A consulting deliverable
- ✅ A licensed framework

Most frameworks stop at advice. **AST ends with contracts and schemas.**

## Implementation Files

### 1. `contract.py` - Data Models

**Core Classes:**
- `SystemContract`: Complete canonical representation
- `ContractMetadata`: System name, version, purpose, owner, compilation date
- `ContractAssumption`: Frozen assumption (ID, statement, type, severity, why/what breaks)
- `ContractInput`: System input (ID, name, type, source, required, validation rules)
- `ContractLogicBlock`: Executable logic (ID, assumptions, inputs, conditions, decision rules, outputs, failures)
- `ContractFailurePolicy`: Failure handling (ID, class, severity, acceptable, detection, blast radius, degraded mode)
- `ContractDegradedMode`: Degradation strategy (ID, entry, allowed/disabled capabilities, exit criteria, time limits)
- `ContractTelemetrySignal`: Observability signal (ID, domain, thresholds, linked failures)
- `ContractTelemetryEvent`: Log event (ID, trigger, severity, retention)
- `ContractTelemetryMetric`: Aggregated metric (ID, aggregation method, alert threshold)

**Key Features:**
- `to_dict()`: Convert to dictionary for JSON serialization
- `to_json()`: Export as JSON string
- `to_human_readable()`: Generate markdown specification
- `validate_consistency()`: Check ID consistency across all sections

**Validation Rules:**
- Every assumption ID referenced in logic blocks must exist
- Every failure ID referenced in degraded modes must exist
- Every degraded mode ID referenced in failure policies must exist
- Every failure ID referenced in telemetry signals must exist

### 2. `contract_compiler.py` - Deterministic Compilation

**Purpose:** Compiles outputs from PROMPTS 1-5 into system contract.

**CRITICAL:** This does NOT use Claude for compilation. Using Claude would add interpretation, violating the rule "freeze exactly as defined." This is pure deterministic transformation.

**Compilation Process:**
1. `_compile_assumptions()`: Map Assumption → ContractAssumption
2. `_compile_inputs()`: Extract unique inputs from logic, link to assumptions
3. `_compile_logic_blocks()`: Map SystemLogic → ContractLogicBlock
4. `_compile_failure_policies()`: Map FailureTaxonomy → ContractFailurePolicy
5. `_compile_degraded_modes()`: Map DegradationStrategy → ContractDegradedMode
6. `_link_modes_to_failures()`: Connect degraded mode IDs to failure policies
7. `_compile_telemetry()`: Map TelemetryDomain → Signals/Events/Metrics with sequential IDs

**ID Generation:**
- Assumptions: Use existing `A1`, `A2`, etc.
- Inputs: Generate `IN001`, `IN002`, etc.
- Logic: Use existing `L1`, `L2`, etc.
- Failures: Use existing `F1`, `F2`, etc.
- Degraded Modes: Use existing `D1`, `D2`, etc.
- Signals: Generate `SIG001`, `SIG002`, etc.
- Events: Generate `EVT001`, `EVT002`, etc.
- Metrics: Generate `MET001`, `MET002`, etc.

**Validation:**
- Calls `contract.validate_consistency()` after compilation
- Returns validation result with issues list

### 3. `contract_ledger.py` - Storage & Versioning

**Purpose:** Persistent storage for system contracts with immutable versioning.

**Key Methods:**

**Storage:**
- `add_contract(contract)`: Add contract to ledger (immutable once added)
- `get_contract(contract_id)`: Retrieve by contract ID
- `get_latest()`: Get most recently compiled contract
- `get_by_version(version)`: Get contract by system version (e.g., "1.0.0")
- `save()` / `load()`: Persist to `contract_ledger.json`

**Analysis:**
- `list_versions()`: List all contracts with metadata
- `compare_versions(v1, v2)`: Diff two versions showing additions

**Versioning Rules:**
- Contracts are **immutable** once compiled
- Changes require recompiling with new version number
- Ledger stores complete history
- Enables auditing and rollback

### 4. `contract_exporter.py` - JSON Schema & Package Spec

**Purpose:** Export contract in multiple formats + generate JSON Schema + package specification.

**Components:**

**ContractExporter:**
- `to_json(contract)`: Export as JSON
- `to_human_readable(contract)`: Export as markdown spec
- `export_all(contract, output_dir)`: Export all formats:
  - `{contract_id}.json`: Machine-readable JSON
  - `{contract_id}_spec.md`: Human-readable specification
  - `{contract_id}_schema.json`: JSON Schema (draft-07)
  - `{contract_id}_package.md`: Drop-in package specification

**JSONSchemaGenerator:**
Generates strict JSON Schema (draft-07) that enforces:

1. **Required Fields**
   - contract_id, metadata, assumptions, logic_blocks, failure_policies are required
   - Each section has required sub-fields

2. **Enum Constraints**
   - AssumptionType: User Behavior | Technical | Business | Data | Legal | Operational
   - Severity: Low | Medium | High | Existential (assumptions)
   - Severity: Low | Medium | High | Critical | Existential (failures)
   - FailureClass: 9 predefined classes
   - TimeToDetection: Immediate | Delayed | Silent
   - FallbackPriority: Degrade | Freeze | Rollback | Shut Down
   - AggregationMethod: Sum | Avg | Min | Max | Count | P50 | P95 | P99
   - And more...

3. **ID Patterns (Regex)**
   - contract_id: `^CONTRACT_[0-9]{8}_[0-9]{6}$`
   - assumption_id: `^A[0-9]+$`
   - input_id: `^IN[0-9]{3}$`
   - logic_id: `^L[0-9]+$`
   - failure_case_id: `^F[0-9]+$`
   - mode_id: `^D[0-9]+$`
   - signal_id: `^SIG[0-9]{3}$`
   - event_id: `^EVT[0-9]{3}$`
   - metric_id: `^MET[0-9]{3}$`

4. **No Additional Properties**
   - `"additionalProperties": false` on all objects
   - **Strict schema**: only defined fields allowed
   - Prevents drift and ambiguity

**PackageSpecGenerator:**
Generates comprehensive drop-in package specification including:

1. **Package Metadata**
   - Package name (system-name-contract)
   - Version, owner, last updated

2. **Intended Use Cases**
   - Engineering teams (implementation reference)
   - Operations teams (playbooks, alerts)
   - Compliance/audit (traceability)
   - Automated systems (CI/CD validation)

3. **Integration Surfaces**
   - **CLI Tool**: `ast-validate`, `ast-test-gen`, `ast-diff`
   - **Notion Integration**: Database import, requirement linking
   - **LLM Chain**: Context for code generation
   - **REST API**: `/api/v1/contract/*` endpoints

4. **Required Inputs**
   - PROMPT 1-3 outputs (required)
   - PROMPT 4-5 outputs (optional)

5. **Produced Outputs**
   - System contract JSON
   - JSON Schema
   - Human-readable spec
   - Package spec (this document)

6. **Extension Points**
   - Custom validators
   - Domain-specific exporters (Terraform, Kubernetes, etc.)
   - Monitoring integration

7. **Explicit Non-Goals** ⚠️
   - ❌ NOT a code generator (defines WHAT, not HOW)
   - ❌ NOT an implementation
   - ❌ NOT a runtime system
   - ❌ NOT a testing framework
   - ❌ NOT a monitoring system
   - ❌ NOT a guarantee (real systems drift)
   
   **What this means:**
   - Engineers implement logic conforming to contract
   - Operations use playbooks as runbooks
   - QA generates test cases from failure policies
   - Contract is infrastructure for trust, not automation

8. **Versioning Strategy**
   - Semantic versioning (MAJOR.MINOR.PATCH)
   - MAJOR: Breaking changes (assumption removed, failure → unacceptable)
   - MINOR: Additive changes (new assumption, logic, telemetry)
   - PATCH: Non-functional updates (clarifications, typos)
   - Contracts are immutable—changes require new version

9. **Quality Metrics**
   - Unacceptable failures count
   - Silent failures count
   - Failures with degradation coverage

10. **Validation Status**
    - ID consistency check results

### 5. `contract_cli.py` - Command-Line Interface

**Commands:**

**Compile Contract:**
```bash
python -m assumption_to_system_translator.contract_cli compile \
  -a assumptions_ledger.json \
  -l logic_ledger.json \
  -f failure_ledger.json \
  -d degradation_ledger.json \
  -t telemetry_ledger.json \
  -n "System Name" \
  -v "1.0.0" \
  -p "System purpose statement" \
  -w "Owner/Team" \
  -o contract_ledger.json
```
- Loads all PROMPT outputs
- Compiles into canonical contract
- Validates ID consistency
- Saves to contract ledger

**List Contracts:**
```bash
python -m assumption_to_system_translator.contract_cli list -l contract_ledger.json
```
- Shows all contracts in ledger with metadata

**Show Contract:**
```bash
python -m assumption_to_system_translator.contract_cli show CONTRACT_20260104_123456 -l contract_ledger.json
# Or by version:
python -m assumption_to_system_translator.contract_cli show -v 1.0.0 -l contract_ledger.json
```
- Displays human-readable contract specification

**Validate Contract:**
```bash
python -m assumption_to_system_translator.contract_cli validate -l contract_ledger.json -v 1.0.0
```
- Checks ID consistency
- Reports validation issues

**Export Contract:**
```bash
# Export as JSON
python -m assumption_to_system_translator.contract_cli export \
  -l contract_ledger.json -f json -o contract.json

# Export JSON Schema
python -m assumption_to_system_translator.contract_cli export \
  -l contract_ledger.json -f schema -o schema.json

# Export package spec
python -m assumption_to_system_translator.contract_cli export \
  -l contract_ledger.json -f package -o package.md

# Export all formats
python -m assumption_to_system_translator.contract_cli export \
  -l contract_ledger.json -f all -o ./contract_export
```

**Compare Versions:**
```bash
python -m assumption_to_system_translator.contract_cli diff \
  --old 1.0.0 --new 1.1.0 -l contract_ledger.json
```
- Shows what was added/removed between versions

## Quality Standards

### ✅ Good Contract

1. **All IDs are consistent**
   - No orphaned references
   - No duplicate IDs
   - Pattern-compliant IDs

2. **Everything traces back to assumptions**
   - Logic blocks reference originating assumptions
   - Failures reference logic
   - Degradation references failures
   - Telemetry references failures

3. **Schema is strict, not permissive**
   - `additionalProperties: false` everywhere
   - All enums defined
   - All required fields enforced
   - Regex patterns for IDs

4. **Version is semantic**
   - MAJOR.MINOR.PATCH format
   - Breaking changes increment MAJOR
   - Additions increment MINOR

5. **Explicit non-goals documented**
   - Clear about what contract is NOT
   - Prevents scope creep
   - Sets realistic expectations

### 🚫 Bad Contract

1. **IDs drift or duplicate**
   - Logic references non-existent assumption
   - Failure references missing degraded mode
   - Signals reference invalid failure IDs

2. **Schema allows arbitrary fields**
   - `additionalProperties: true` (too permissive)
   - No enum constraints
   - No ID patterns

3. **Degraded modes underspecified**
   - No entry conditions
   - No exit criteria
   - No time limits

4. **Non-goals missing**
   - Promises too much
   - Sets up for failure
   - "This will automatically fix everything" ❌

5. **Logic isn't traceable**
   - Can't map logic → assumption
   - Can't map failure → logic
   - Audit trail broken

## Integration with Previous Prompts

### PROMPT 1 (Assumptions) → Contract Assumptions
- assumption_id preserved
- statement, type, severity, clarity frozen
- why_exists, what_breaks_if_wrong captured

### PROMPT 2 (Logic) → Contract Logic Blocks + Inputs
- logic_id preserved
- Inputs extracted and deduplicated across all logic
- Inputs linked to originating assumptions
- Decision rules frozen as-is

### PROMPT 3 (Failures) → Contract Failure Policies
- failure_case_id preserved
- Classification, detection, blast radius frozen
- Linked to originating logic

### PROMPT 4 (Degradation) → Contract Degraded Modes
- mode_id preserved (degradation_id)
- Entry/exit criteria frozen
- Linked to failure policies via degraded_mode_id

### PROMPT 5 (Telemetry) → Contract Telemetry Signals/Events/Metrics
- Generate new IDs (SIG001, EVT001, MET001)
- Domain preserved
- Thresholds frozen
- Linked to failure IDs

## Example Output

### System Contract (JSON excerpt)
```json
{
  "contract_id": "CONTRACT_20260104_123456",
  "metadata": {
    "system_name": "AI-Powered Code Review Bot",
    "version": "1.0.0",
    "purpose": "Automated code review with quality standards",
    "owner": "Engineering Team",
    "last_compiled_date": "2026-01-04T12:34:56.789Z"
  },
  "assumptions": [
    {
      "assumption_id": "A1",
      "statement": "Users will spend 2+ hours daily on the platform",
      "type": "User Behavior",
      "severity": "High",
      "clarity": "Explicit",
      "why_exists": "Industry benchmarks",
      "what_breaks": "If users only spend 20 minutes, ads won't generate revenue"
    }
  ],
  "logic_blocks": [
    {
      "logic_id": "L1",
      "description": "User authentication flow",
      "originating_assumption_ids": ["A2"],
      "inputs": ["email", "password"],
      "conditions": ["email_format_valid", "password_meets_requirements"],
      "decision_rules": "IF all conditions true THEN authenticate ELSE reject",
      "outputs": ["auth_token"],
      "failure_cases": ["Rate limit exceeded"],
      "confidence_level": "High"
    }
  ],
  "failure_policies": [
    {
      "failure_case_id": "F1",
      "failure_class": "Data Integrity Corruption",
      "severity": "Critical",
      "is_acceptable": false,
      "detection_method": "Database write latency monitoring",
      "time_to_detection": "Immediate",
      "blast_radius": ["System-Wide"],
      "immediate_action": "Enter read-only mode",
      "degraded_mode_id": "D1",
      "automatic_recovery": false,
      "manual_recovery_required": true,
      "data_repair_required": false
    }
  ],
  "degraded_modes": [
    {
      "mode_id": "D1",
      "failure_case_id": "F1",
      "entry_conditions": ["Database write latency > 5 seconds for 30 seconds"],
      "allowed_capabilities": ["Read from cache", "Display static content"],
      "disabled_capabilities": ["Write to database", "Process new transactions"],
      "user_facing_behavior": "We're in read-only mode. New submissions will be available soon.",
      "data_handling_rules": "Queue writes to message bus, no data loss",
      "time_limit_minutes": 15,
      "exit_criteria_signals": ["Database write latency < 1 second for 60 seconds"],
      "manual_approval_required": false,
      "fallback_priority": "Degrade"
    }
  ],
  "telemetry_signals": [
    {
      "signal_id": "SIG001",
      "domain": "Performance",
      "signal_name": "write_latency_ms",
      "data_type": "float",
      "normal_range": "10-50",
      "failure_threshold": ">5000",
      "linked_failure_cases": ["F1"],
      "alert_severity": "ERROR"
    }
  ]
}
```

### JSON Schema (excerpt)
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "System Contract",
  "type": "object",
  "required": ["contract_id", "metadata", "assumptions", "logic_blocks", "failure_policies"],
  "additionalProperties": false,
  "properties": {
    "contract_id": {
      "type": "string",
      "pattern": "^CONTRACT_[0-9]{8}_[0-9]{6}$"
    },
    "assumptions": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["assumption_id", "statement", "type", "severity"],
        "additionalProperties": false,
        "properties": {
          "assumption_id": {"type": "string", "pattern": "^A[0-9]+$"},
          "type": {
            "type": "string",
            "enum": ["User Behavior", "Technical", "Business", "Data", "Legal", "Operational"]
          },
          "severity": {
            "type": "string",
            "enum": ["Low", "Medium", "High", "Existential"]
          }
        }
      }
    }
  }
}
```

### Package Specification (excerpt)
```markdown
# DROP-IN PACKAGE SPECIFICATION

## Package Metadata
**Package Name**: `ai-powered-code-review-bot-contract`
**Version**: 1.0.0

## Explicit Non-Goals

This contract is **NOT**:

❌ **A code generator** - It defines WHAT to build, not HOW
❌ **An implementation** - Engineers still write code
❌ **A runtime system** - It's a specification, not executable

### What This Means
- **Engineers** implement logic that conforms to contract
- **Operations** use degradation playbooks as runbooks
- **QA** generates test cases from failure policies

The contract is **infrastructure for trust**, not automation.

## Versioning Strategy
**MAJOR.MINOR.PATCH** (e.g., `1.2.3`)

- **MAJOR**: Breaking changes (assumption removed, failure → unacceptable)
- **MINOR**: Additive changes (new assumption, logic, telemetry)
- **PATCH**: Non-functional updates (clarifications)

Contracts are **immutable**. Changes require recompilation.
```

## Benefits

### 1. Machine-Readable
- Validates against JSON Schema
- CI/CD integration
- Automated contract testing
- Version-controlled artifact

### 2. Human-Auditable
- Markdown specification
- Assumption → logic → failure → degradation → telemetry traceability
- Executive summary for stakeholders

### 3. Integration-Ready
- CLI tool for validation
- Notion import
- LLM context for code generation
- REST API endpoints

### 4. Legally Defensible
- Immutable versioning
- Complete audit trail
- Explicit non-goals prevent liability

### 5. Sellable Infrastructure
- Drop-in package specification
- Clear integration surfaces
- Extension points documented
- Professional deliverable

## Common Patterns

### Pattern 1: Contract-Driven Development
```python
# 1. Compile contract from requirements
contract = compiler.compile(...)

# 2. Generate test cases from contract
tests = TestGenerator.from_contract(contract)

# 3. Implement system
# ...

# 4. Validate implementation against contract
validator.validate(implementation, contract)
```

### Pattern 2: Version Comparison
```python
# Compare two versions to understand changes
ledger = ContractLedger()
diff = ledger.compare_versions("1.0.0", "1.1.0")

# Generate migration guide
if diff['assumptions_added'] > 0:
    print("New assumptions require architecture review")
if diff['failures_added'] < 0:
    print("⚠️ Failures removed - breaking change!")
```

### Pattern 3: Notion Integration
```python
# Export contract to Notion database
notion = NotionClient()
for assumption in contract.assumptions:
    notion.create_page(
        database_id="assumptions_db",
        properties={
            "ID": assumption.assumption_id,
            "Statement": assumption.statement,
            "Severity": assumption.severity
        }
    )
```

## Files Generated

- `contract_ledger.json`: Persistent storage of all contracts
- `{contract_id}.json`: Machine-readable contract
- `{contract_id}_spec.md`: Human-readable specification
- `{contract_id}_schema.json`: JSON Schema for validation
- `{contract_id}_package.md`: Drop-in package specification

## Next Steps After PROMPT 6

1. **Store Contract in Version Control**
   - Commit `contract_ledger.json` to git
   - Track changes over time
   - Code review contract changes

2. **Validate Implementation**
   - Write contract validation tests
   - CI/CD pipeline checks implementation conforms to contract
   - Fail build if drift detected

3. **Generate Artifacts**
   - Test cases from failure policies
   - Infrastructure as code from degraded modes
   - Monitoring configs from telemetry

4. **Distribute Package**
   - Share contract with stakeholders
   - Audit/compliance reviews
   - Engineering onboarding material

5. **Monitor for Drift**
   - Real system behavior vs contract
   - Alert when new failure modes discovered
   - Recompile contract with learnings

## Success Criteria

✅ Contract validates against schema
✅ All IDs are consistent (validation passes)
✅ Everything traces back to assumptions
✅ Version history maintained in ledger
✅ Explicit non-goals documented
✅ Package specification generated
✅ Drop-in ready for CLI/Notion/LLM/API integration

## Conclusion

PROMPT 6 completes the AST framework by freezing the system into a **canonical, machine-readable contract**. This is not documentation—this is **infrastructure**.

The contract is:
- **Strict** (JSON Schema enforcement)
- **Traceable** (assumptions → telemetry)
- **Versionable** (immutable, auditable)
- **Integrable** (CLI, Notion, LLM, API)
- **Sellable** (professional deliverable)

**AST doesn't stop at advice. It ends with contracts.**
