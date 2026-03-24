# PROMPT 7: CLI Interface & Workflow Orchestration

## 🎯 Purpose

Transform AST from "framework with stages" into "runnable infrastructure" that:
- Accepts messy ideas
- Runs the pipeline step-by-step
- Outputs validated contracts
- Fails loudly when input is bad
- Integrates into CI/CD pipelines

**Philosophy**: "Most frameworks stay in docs. AST runs in terminals."

---

## 🏗️ Architecture

### Core Components

1. **workflow.py** (~25KB): Orchestration engine
   - `WorkflowOrchestrator`: Coordinates all six prompts
   - `WorkflowState`: Tracks completion, artifacts, validation
   - `WorkflowMode`: Interactive, Batch, Strict execution
   - `WorkflowStage`: Enum of all pipeline stages

2. **workflow_cli.py** (~16KB): Command-line interface
   - `WorkflowCLI`: Main CLI handler
   - 10 commands: init, extract-assumptions, compile-logic, map-failures, design-degradation, define-telemetry, compile-contract, validate, export, run, status, reset
   - Exit codes: 0-6 (success, validation, dependency, file, API, input, init errors)

### Key Design Decisions

✅ **Deterministic Stages**: Each stage produces artifact before next runs
✅ **Validation as Hard Stops**: Invalid artifacts halt execution
✅ **Stateful Execution**: `ast_state.json` tracks progress
✅ **Partial Runs**: Can run stages independently
✅ **Three Modes**:
   - **Interactive**: Stops after each stage, prompts confirmation
   - **Batch**: Runs all stages without stopping
   - **Strict**: Batch mode + fails immediately on validation errors

❌ **No UI** (CLI first = discipline)
❌ **No Auto-Retry** (failures should be examined, not hidden)
❌ **No Implicit Stages** (user must explicitly request each stage)

---

## 📁 Directory Structure

```
/ast_project
  /inputs              - Raw messy ideas
  /assumptions         - PROMPT 1 outputs (assumption_ledger.json)
  /logic               - PROMPT 2 outputs (logic_ledger.json)
  /failures            - PROMPT 3 outputs (failure_ledger.json)
  /degraded_modes      - PROMPT 4 outputs (degradation_ledger.json)
  /telemetry           - PROMPT 5 outputs (telemetry_ledger.json)
  /contracts           - PROMPT 6 outputs (contract_ledger.json)
  /schemas             - JSON schemas for validation
  /logs                - Execution logs
  ast_state.json       - Workflow state tracker
```

**Purpose of Each Folder**:
- **inputs**: Store original product ideas, user feedback, requirements docs
- **assumptions**: All extracted assumptions with IDs, types, severity, traceability
- **logic**: Compiled system logic (inputs, conditions, outputs, failures)
- **failures**: Formal failure taxonomy with detection, recovery, blast radius
- **degraded_modes**: Survival postures for each critical failure
- **telemetry**: Signals, events, metrics for observability
- **contracts**: Immutable system contracts with JSON Schema
- **schemas**: Machine-readable validation schemas
- **logs**: Execution history, API calls, validation results

---

## 🔧 CLI Commands

### 1. init
**Initialize AST project directory structure**

```bash
ast init ./my-system --api-key $ANTHROPIC_API_KEY
```

- Creates directory structure
- Initializes empty ledgers
- Sets up state tracking
- **Idempotent**: Safe to run multiple times (use `--force` to reinitialize)

**Outputs**:
- Directory structure
- Empty ledger files
- `ast_state.json`

---

### 2. extract-assumptions
**Run PROMPT 1: Extract assumptions from messy idea**

```bash
ast extract-assumptions ./my-system --idea idea.txt --api-key $KEY
ast extract-assumptions ./my-system --idea "Inline idea text"
ast extract-assumptions ./my-system --idea idea.txt --feedback "Add security assumptions"
```

**Required**:
- `--idea`: Path to file or inline text
- `--api-key`: Anthropic API key (or env: `ANTHROPIC_API_KEY`)

**Optional**:
- `--feedback`: Refinement instructions for Claude

**Outputs**:
- `assumptions/assumption_ledger.json`

**Failure Conditions**:
- Invalid idea format
- API error
- Empty assumptions list

---

### 3. compile-logic
**Run PROMPT 2: Compile assumptions to executable logic**

```bash
ast compile-logic ./my-system --api-key $KEY
ast compile-logic ./my-system --assumption-ids A1 A3 A7
```

**Required**:
- Previous stage: `extract-assumptions`

**Optional**:
- `--assumption-ids`: Compile specific assumptions only

**Outputs**:
- `logic/logic_ledger.json`

**Failure Conditions**:
- Assumptions not extracted
- Logic compilation error
- API error

---

### 4. map-failures
**Run PROMPT 3: Classify failures into taxonomy**

```bash
ast map-failures ./my-system --api-key $KEY
```

**Required**:
- Previous stage: `compile-logic`

**Outputs**:
- `failures/failure_ledger.json`

**Failure Conditions**:
- Logic not compiled
- Classification error
- API error

---

### 5. design-degradation
**Run PROMPT 4: Design degradation strategies**

```bash
ast design-degradation ./my-system --api-key $KEY
```

**Required**:
- Previous stage: `map-failures`

**Outputs**:
- `degraded_modes/degradation_ledger.json`

**Failure Conditions**:
- Failures not mapped
- Design error
- API error

---

### 6. define-telemetry
**Run PROMPT 5: Define telemetry and observability**

```bash
ast define-telemetry ./my-system --api-key $KEY
```

**Required**:
- Previous stages: `compile-logic`, `map-failures`
- Optional: `design-degradation` (recommended)

**Outputs**:
- `telemetry/telemetry_ledger.json`

**Failure Conditions**:
- Required stages not complete
- Telemetry design error
- API error

---

### 7. compile-contract
**Run PROMPT 6: Compile system contract with JSON Schema**

```bash
ast compile-contract ./my-system \
  --system-name "User Authentication System" \
  --version "1.0.0" \
  --purpose "Secure multi-factor authentication" \
  --owner "Security Team"
```

**Required**:
- Previous stages: `extract-assumptions`, `compile-logic`, `map-failures`
- `--system-name`: Name of system
- `--version`: Semantic version (e.g., "1.0.0")
- `--purpose`: Brief purpose statement
- `--owner`: System owner/team

**Optional**:
- Previous stages: `design-degradation`, `define-telemetry` (included if available)

**Outputs**:
- `contracts/contract_ledger.json`

**Failure Conditions**:
- Required stages not complete
- Contract validation error (in strict mode)
- ID consistency errors

**Note**: Contract compilation is **deterministic** (no Claude API used)

---

### 8. validate
**Validate artifacts at any stage**

```bash
ast validate ./my-system --stage contract
ast validate ./my-system --stage assumptions
ast validate ./my-system --stage failures
```

**Required**:
- `--stage`: Stage to validate (assumptions, logic, failures, degradation, telemetry, contract)

**Outputs**:
- Validation report (stdout)
- Exit code 0 (success) or 1 (errors)

**Validation Checks**:
- **assumptions**: Non-empty ledger, valid assumption IDs
- **logic**: Non-empty ledger, valid logic IDs
- **contract**: ID consistency (assumptions in logic exist, failures in degradation exist, etc.)

---

### 9. export
**Export contract to various formats**

```bash
# Export as JSON
ast export ./my-system --format json --output contract.json

# Export as human-readable spec
ast export ./my-system --format spec --output contract_spec.md

# Export as JSON Schema (strict validation)
ast export ./my-system --format schema --output contract_schema.json

# Export as package specification
ast export ./my-system --format package --output package_spec.md

# Export all formats
ast export ./my-system --format all --output ./contract_exports

# Export specific contract version
ast export ./my-system --format json --output contract.json --contract-id CONTRACT_20240115_143022
```

**Required**:
- `--format`: json, spec, schema, package, all
- `--output`: Output path (file or directory for "all")

**Optional**:
- `--contract-id`: Specific contract ID (default: latest)

**Outputs**:
- Contract in requested format(s)

---

### 10. run
**Run full AST pipeline (messy idea → contract)**

```bash
ast run ./my-system \
  --idea idea.txt \
  --system-name "Auth System" \
  --version "1.0.0" \
  --purpose "Secure authentication" \
  --owner "Security Team" \
  --api-key $KEY \
  --mode batch
```

**Required**:
- `--idea`: Path to idea file or inline text
- `--system-name`, `--version`, `--purpose`, `--owner`: Contract metadata
- `--api-key`: Anthropic API key

**Optional**:
- `--feedback`: Refinement for assumptions
- `--mode`: interactive, batch (default), strict

**Outputs**:
- All six stage artifacts
- Contract ledger
- Summary report

**Behavior by Mode**:
- **interactive**: Prompts after each stage, user confirms continue
- **batch**: Runs all stages, continues on non-critical errors
- **strict**: Batch mode + fails immediately on validation errors

---

### 11. status
**Show workflow status**

```bash
ast status ./my-system
```

**Outputs**:
```
AST Workflow Status
============================================================
Project: ./my-system
Initialized: True
Mode: batch

Completed stages: 6/6
  ✅ extract-assumptions
  ✅ compile-logic
  ✅ map-failures
  ✅ design-degradation
  ✅ define-telemetry
  ✅ compile-contract

Last completed: compile-contract
```

---

### 12. reset
**Reset workflow state (keep directory structure)**

```bash
ast reset ./my-system --confirm
```

**Required**:
- `--confirm`: Confirmation flag (prevents accidental resets)

**Behavior**:
- Resets `ast_state.json` (clears completed stages)
- **Preserves** all ledger files and artifacts
- Allows re-running pipeline from scratch

---

## 🚦 Exit Codes

| Code | Meaning | When Triggered |
|------|---------|----------------|
| 0 | SUCCESS | Command completed successfully |
| 1 | VALIDATION_ERROR | Artifact validation failed, ID consistency error, contract invalid |
| 2 | MISSING_DEPENDENCY | Required stage not completed (e.g., compile-logic before extract-assumptions done) |
| 3 | FILE_NOT_FOUND | Ledger file missing, idea file not found |
| 4 | API_ERROR | Anthropic API error, network error, rate limit |
| 5 | INVALID_INPUT | Invalid command arguments, malformed idea, bad version format |
| 6 | NOT_INITIALIZED | Project not initialized (run `ast init` first) |

**Usage in Scripts**:
```bash
#!/bin/bash
ast run ./my-system --idea idea.txt --system-name "Auth" --version "1.0.0" --purpose "Auth system" --owner "Team"

if [ $? -ne 0 ]; then
  echo "Pipeline failed with exit code $?"
  exit 1
fi

echo "Pipeline succeeded!"
```

---

## 🔄 Workflow Modes

### 1. Interactive Mode
**Use when**: Developing/refining system, want to review each stage

```bash
ast run ./my-system --idea idea.txt --mode interactive
```

**Behavior**:
- Runs PROMPT 1 → stops
- User reviews assumptions → confirms continue
- Runs PROMPT 2 → stops
- Continues until contract compiled

**Pros**: Maximum control, catch errors early
**Cons**: Requires human intervention, not automatable

---

### 2. Batch Mode (Default)
**Use when**: Running in CI/CD, stable pipeline, production

```bash
ast run ./my-system --idea idea.txt --mode batch
```

**Behavior**:
- Runs all six stages sequentially
- Continues on non-critical errors (e.g., degradation optional)
- Stops on critical errors (e.g., API failure, validation error)

**Pros**: Fully automatable, production-ready
**Cons**: Errors may not be noticed immediately

---

### 3. Strict Mode
**Use when**: High confidence required, contract for compliance/legal

```bash
ast run ./my-system --idea idea.txt --mode strict
```

**Behavior**:
- Runs all six stages sequentially
- **Fails immediately** on any validation error
- All stages treated as required (including degradation, telemetry)
- Contract must pass ID consistency validation

**Pros**: Maximum quality bar, no silent failures
**Cons**: May fail on minor issues, requires high-quality inputs

---

## 📊 Example Workflows

### Workflow 1: First-Time Project Setup
```bash
# 1. Initialize project
ast init ./auth-system --api-key $ANTHROPIC_API_KEY

# 2. Create idea file
echo "Build secure authentication with MFA, biometrics, and fallback" > idea.txt

# 3. Run full pipeline
ast run ./auth-system \
  --idea idea.txt \
  --system-name "Auth System" \
  --version "1.0.0" \
  --purpose "Secure multi-factor authentication" \
  --owner "Security Team" \
  --mode batch

# 4. Validate contract
ast validate ./auth-system --stage contract

# 5. Export all formats
ast export ./auth-system --format all --output ./deliverables

# Result: ./deliverables/ contains:
# - contract.json
# - contract_spec.md
# - contract_schema.json
# - package_spec.md
```

---

### Workflow 2: Step-by-Step Execution
```bash
# 1. Initialize
ast init ./payment-system --api-key $KEY

# 2. Extract assumptions
ast extract-assumptions ./payment-system --idea "Payment processing with Stripe"

# 3. Review assumptions, add feedback
ast extract-assumptions ./payment-system \
  --idea "Payment processing with Stripe" \
  --feedback "Add assumptions about PCI compliance and refunds"

# 4. Compile logic
ast compile-logic ./payment-system

# 5. Map failures
ast map-failures ./payment-system

# 6. Design degradation
ast design-degradation ./payment-system

# 7. Define telemetry
ast define-telemetry ./payment-system

# 8. Compile contract
ast compile-contract ./payment-system \
  --system-name "Payment System" \
  --version "1.0.0" \
  --purpose "Stripe payment processing" \
  --owner "Payments Team"

# 9. Export schema for CI/CD validation
ast export ./payment-system --format schema --output payment_schema.json
```

---

### Workflow 3: CI/CD Integration
```bash
# .github/workflows/ast-validation.yml

name: AST Contract Validation

on: [push, pull_request]

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Install AST CLI
        run: pip install assumption-to-system-translator
      
      - name: Run AST Pipeline
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
        run: |
          ast run ./system \
            --idea requirements.txt \
            --system-name "My System" \
            --version "1.0.0" \
            --purpose "System purpose" \
            --owner "Team" \
            --mode strict
      
      - name: Validate Contract
        run: ast validate ./system --stage contract
      
      - name: Export Schema
        run: ast export ./system --format schema --output contract_schema.json
      
      - name: Upload Artifacts
        uses: actions/upload-artifact@v2
        with:
          name: ast-contract
          path: contract_schema.json
```

---

### Workflow 4: Iterative Refinement
```bash
# Run initial pipeline
ast run ./system --idea idea.txt --system-name "System" --version "1.0.0" --purpose "Purpose" --owner "Team"

# Review assumptions, realize missing critical assumption
ast extract-assumptions ./system --idea idea.txt --feedback "Add assumption about API rate limits"

# Recompile logic with new assumption
ast compile-logic ./system

# Remap failures (new logic may introduce new failures)
ast map-failures ./system

# Check status
ast status ./system

# Re-compile contract
ast compile-contract ./system --system-name "System" --version "1.1.0" --purpose "Purpose" --owner "Team"

# Export updated contract
ast export ./system --format all --output ./v1.1
```

---

## 🚨 Non-Goals (Explicit)

This CLI does **NOT**:

❌ **Generate implementation code** (contract is spec, not code)
❌ **Execute the system** (no runtime, no servers)
❌ **Monitor production** (outputs telemetry specs, not monitoring system)
❌ **Auto-fix validation errors** (failures are explicit, require human judgment)
❌ **Manage API keys** (user responsible for secure key management)
❌ **Version control artifacts** (user commits ledgers to git as needed)
❌ **Retry failed API calls** (network errors surface immediately)
❌ **Merge contracts** (contracts are immutable, versioning enforced)
❌ **Provide UI/web interface** (CLI first, UI later if needed)

---

## 🎯 Quality Standards

### ✅ A good CLI output has:

1. **Predictable artifacts**: Same input → same output path
2. **Clear exit codes**: Success/failure unambiguous
3. **Validation before execution**: Fails fast on bad input
4. **Scriptability**: Works in bash/CI/CD without human interaction
5. **Progress indicators**: User knows what's happening
6. **Error messages**: Specific, actionable (not "something went wrong")
7. **Idempotency**: Re-running doesn't corrupt state
8. **Stateful tracking**: Can resume after failure

### 🚫 Invalid if:

- Exit code 0 when validation failed
- Silent failures (errors not reported)
- Commands require manual edits to ledgers
- State tracking out of sync with artifacts
- Validation passes with inconsistent IDs

---

## 🔗 Integration Surfaces

### 1. Engineering Teams
```bash
# Extract assumptions from PRD
ast extract-assumptions ./project --idea prd.md

# Use compiled logic for architecture decisions
ast compile-logic ./project

# Export tests and pseudocode
ast export ./project --format logic --output logic.yaml
```

### 2. Operations Teams
```bash
# Generate operational playbooks
ast design-degradation ./project
ast export ./project --format playbook --output ops_playbook.md

# Create alert rules from telemetry
ast define-telemetry ./project
ast export ./project --format alerts --output alert_rules.yaml
```

### 3. Compliance/Legal
```bash
# Compile immutable contract for audit trail
ast compile-contract ./project --system-name "System" --version "1.0.0" --purpose "Purpose" --owner "Team"

# Export package spec for regulatory review
ast export ./project --format package --output compliance_package.md

# Validate ID consistency for traceability
ast validate ./project --stage contract
```

### 4. CI/CD Pipelines
```bash
# Run in strict mode for production contracts
ast run ./project --idea requirements.txt --mode strict

# Fail build if contract validation fails
ast validate ./project --stage contract || exit 1

# Export schema for downstream validation
ast export ./project --format schema --output contract.schema.json
```

---

## 📈 Metrics & Observability

### What to Track
- **Pipeline execution time** (per stage, total)
- **Validation failure rate** (by stage)
- **API call count** (per stage)
- **Artifact sizes** (ledger file sizes over time)
- **Exit code distribution** (success vs. error types)

### Implementation
```bash
# Add to workflow.py
import time
start = time.time()
# ... run stage ...
duration = time.time() - start
print(f"Stage completed in {duration:.2f}s")
```

---

## 🔧 Future Enhancements (Not in PROMPT 7)

These are **NOT** part of PROMPT 7, but natural next steps:

1. **Parallel stage execution** (when stages don't depend on each other)
2. **Watch mode** (`ast watch ./project --idea idea.txt` re-runs on file change)
3. **Dry-run mode** (`ast run --dry-run` shows what would happen)
4. **Diff mode** (`ast diff ./project --version1 1.0.0 --version2 1.1.0`)
5. **Interactive prompts** (ask for missing args instead of failing)
6. **Progress bars** (for long-running stages)
7. **Retry with backoff** (for transient API errors)
8. **Contract signing** (cryptographic signatures for immutability)

---

## 🎓 Summary

**PROMPT 7 transforms AST from "methodology" to "infrastructure"**

Before PROMPT 7:
- Framework existed in code
- Manual execution per stage
- No coordination between stages
- No state tracking
- No validation enforcement

After PROMPT 7:
- **Runnable**: `ast run` executes full pipeline
- **Automatable**: Works in CI/CD without human intervention
- **Integratable**: CLI commands scriptable, predictable
- **Stateful**: Tracks progress, can resume after failure
- **Validated**: Hard stops on errors, explicit exit codes

**Key Philosophy**: "Good developer tools say no clearly."

AST is now ready to hand to:
- Engineers (implement logic from contracts)
- Agencies (run pipeline for clients)
- Internal teams (automate system design)
- CI/CD pipelines (validate contracts on every commit)

Most frameworks stop at advice. AST runs in production.
