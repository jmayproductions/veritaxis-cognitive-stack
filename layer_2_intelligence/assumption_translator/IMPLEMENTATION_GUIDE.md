# AST Framework Implementation Guide

A step-by-step guide for using the Assumption-to-System Translator (PROMPT 1 + PROMPT 2 + PROMPT 3) in practice.

## Quick Reference

| Stage | Purpose | Input | Output | CLI |
|-------|---------|-------|--------|-----|
| **PROMPT 1** | Extract assumptions | Messy idea/notes | Assumption ledger | `cli.py` |
| **PROMPT 2** | Compile to logic | Assumptions | Logic ledger + code | `logic_cli.py` |
| **PROMPT 3** | Classify failures | Logic | Failure taxonomy + runbooks | `failure_cli.py` |

## End-to-End Example

### 1. Extract Assumptions from Messy Idea

**Input:** Your founder notes or product description

```bash
# From file
python -m assumption_to_system_translator.cli extract \
  -i founder_notes.txt \
  -l assumptions.json

# Or from stdin
cat founder_notes.txt | python -m assumption_to_system_translator.cli extract \
  -l assumptions.json
```

**Output:** `assumptions.json` (structured assumption ledger)

### 2. Review Assumptions

```bash
# List all
python -m assumption_to_system_translator.cli list -l assumptions.json

# Show critical only
python -m assumption_to_system_translator.cli critical -l assumptions.json

# Filter by type
python -m assumption_to_system_translator.cli list -l assumptions.json -t Business

# Filter by severity
python -m assumption_to_system_translator.cli list -l assumptions.json -s High
```

### 3. Refine with Feedback (Optional)

```bash
# Add clarifications
python -m assumption_to_system_translator.cli refine \
  -f "We're only targeting North America initially, not global" \
  -l assumptions.json
```

### 4. Export for Stakeholders

```bash
# For team sharing (Markdown)
python -m assumption_to_system_translator.cli export \
  -l assumptions.json \
  -f markdown \
  -o assumptions.md

# For engineers (JSON)
python -m assumption_to_system_translator.cli export \
  -l assumptions.json \
  -f json \
  -o assumptions.json

# For tracking (CSV)
python -m assumption_to_system_translator.cli export \
  -l assumptions.json \
  -f csv \
  -o assumptions.csv

# All formats
python -m assumption_to_system_translator.cli export \
  -l assumptions.json \
  -f all \
  -o ./assumption_exports
```

### 5. Compile to Executable Logic (PROMPT 2)

Convert each assumption into implementation-ready logic:

```bash
python -m assumption_to_system_translator.logic_cli compile \
  -l assumptions.json \
  -o logic.json
```

**Output:** `logic.json` - Each assumption now has:
- Inputs (what system observes)
- Conditions (what must be true)
- Decision Logic (IF/THEN statements)
- Outputs (what system produces)
- Failure Case (how it breaks)
- Fallback Strategy (what to do instead)
- Confidence Level (High/Medium/Low)

### 6. Validate Logic Quality

```bash
# Show what's ready vs. needs redesign
python -m assumption_to_system_translator.logic_cli list -l logic.json

# Show implementation-ready only
python -m assumption_to_system_translator.logic_cli list \
  -l logic.json \
  --implementable

# Show what needs work
python -m assumption_to_system_translator.logic_cli list \
  -l logic.json \
  --unimplementable
```

### 7. Identify Critical Path

What to build first:

```bash
python -m assumption_to_system_translator.logic_cli critical-path -l logic.json
```

This shows:
- **Phase 1:** High/Medium confidence + implementable (build now)
- **Phase 2:** Low confidence or unimplementable (validate/redesign first)

### 8. Export for Engineers

```bash
# JSON (for APIs/tools)
python -m assumption_to_system_translator.logic_cli export \
  -l logic.json \
  -f json \
  -o logic.json

# YAML (human-readable)
python -m assumption_to_system_translator.logic_cli export \
  -l logic.json \
  -f yaml \
  -o logic.yaml

# Pseudocode (directly implementable)
python -m assumption_to_system_translator.logic_cli export \
  -l logic.json \
  -f pseudocode \
  -o logic.pseudo

# CSV (for tracking/filtering)
python -m assumption_to_system_translator.logic_cli export \
  -l logic.json \
  -f csv \
  -o logic.csv

# All formats
python -m assumption_to_system_translator.logic_cli export \
  -l logic.json \
  -f all \
  -o ./logic_exports
```

### 9. Generate Tests

Auto-generate test suite from assumptions:

```bash
# Python unit tests
python -m assumption_to_system_translator.logic_cli tests \
  -l logic.json \
  -t python \
  -o test_assumptions.py

# Test coverage matrix
python -m assumption_to_system_translator.logic_cli tests \
  -l logic.json \
  -t matrix \
  -o test_matrix.md
```

### 10. Generate Architecture Spec

Full specification document for the team:

```bash
python -m assumption_to_system_translator.logic_cli architecture \
  -l logic.json \
  -o architecture.md
```

---

## PROMPT 3: Failure Taxonomy & Incident Response

### 11. Classify Failures

Convert failures from logic into formal taxonomy:

```bash
python -m assumption_to_system_translator.failure_cli classify \
  -l logic.json \
  -o failures.json
```

**Output:** `failures.json` - Each failure now has:
- Failure Class (9 categories: Input/Logic/Data/Dependency/Performance/Security/Harm/Legal/Unknown)
- Detection Method & Time-to-Detection
- Blast Radius (Local/System/External/Legal)
- Acceptability Status
- Recovery Strategies

### 12. Review Unacceptable Failures

Failures that cannot be accepted and must be redesigned:

```bash
python -m assumption_to_system_translator.failure_cli unacceptable \
  -l failures.json
```

### 13. Identify Silent Failures (Detection Gaps)

Failures with no detection mechanism:

```bash
python -m assumption_to_system_translator.failure_cli list \
  -l failures.json \
  --silent
```

**Action:** Add monitoring for these or redesign to make failure obvious.

### 14. View Failure Stress Map

See where failures cluster and identify high-risk zones:

```bash
python -m assumption_to_system_translator.failure_cli stress-map \
  -l failures.json
```

### 15. Generate Incident Response Runbook

Operations playbook for handling failures:

```bash
python -m assumption_to_system_translator.failure_cli runbook \
  -l failures.json \
  -o incident_response_runbook.md
```

**Output:** Markdown document with:
- Detection procedures for each failure
- Immediate response actions
- Recovery procedures
- Escalation conditions

### 16. Generate Telemetry Specification

What to monitor and alert on:

```bash
python -m assumption_to_system_translator.failure_cli telemetry \
  -l failures.json \
  -o telemetry_spec.md
```

**Output:** Monitoring requirements:
- Metrics to track
- Alert thresholds
- Log retention policies

### 17. Generate Risk Assessment Report

For stakeholders and compliance:

```bash
python -m assumption_to_system_translator.failure_cli risk-report \
  -l failures.json \
  -o risk_assessment.md
```

**Output:** Executive summary with:
- High-risk zones
- Unacceptable failures
- Mitigation strategies
- Compliance considerations

### 18. Export Failure Taxonomy

```bash
# JSON (for tools/automation)
python -m assumption_to_system_translator.failure_cli export \
  -l failures.json \
  -f json \
  -o failures.json

# YAML (human-readable)
python -m assumption_to_system_translator.failure_cli export \
  -l failures.json \
  -f yaml \
  -o failures.yaml

# CSV (for tracking)
python -m assumption_to_system_translator.failure_cli export \
  -l failures.json \
  -f csv \
  -o failures.csv

# All formats
python -m assumption_to_system_translator.failure_cli export \
  -l failures.json \
  -f all \
  -o ./failure_exports
```

---

## Python API Usage

### Programmatic Workflow

```python
from pathlib import Path
from assumption_to_system_translator import (
    AssumptionExtractor,
    AssumptionLedger,
)
from compiler import LogicCompiler, LogicLedger
from logic_exporter import LogicExporter, TestGenerator

# Step 1: Extract
extractor = AssumptionExtractor()
assumptions = extractor.extract(open("idea.txt").read())

# Step 2: Store
ledger = AssumptionLedger(Path("assumptions.json"))
ledger.add_assumptions(assumptions)
ledger.save()

# Step 3: Validate quality
quality = extractor.validate_quality(assumptions)
print(f"Quality Issues: {quality['quality_issues']}")

# Step 4: Compile to logic
compiler = LogicCompiler()
logic = compiler.compile(assumptions)

# Step 5: Store logic
logic_ledger = LogicLedger(Path("logic.json"))
logic_ledger.add_logic_batch(logic)
logic_ledger.save()

# Step 6: Check implementation status
impl = logic_ledger.implementation_status()
print(f"Phase 1 (Ready): {len(impl['phase_1_ready'])}")
print(f"Phase 2 (Validate): {len(impl['phase_2_validate'])}")

# Step 7: Get critical path
critical = logic_ledger.get_critical_path()
for logic_obj in critical:
    print(f"Build: {logic_obj.assumption_id} - {logic_obj.assumption_statement}")

# Step 8: Export
LogicExporter.export_ledger(logic_ledger, Path("exports"))

# Step 9: Generate tests
TestGenerator.save_python_tests(logic, Path("test_logic.py"))
TestGenerator.save_test_matrix(logic, Path("test_matrix.md"))
```

## Decision Flow

```
┌─────────────────────────────────────────────────────────────┐
│ Start: Messy founder notes / product description            │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
         ┌─────────────────────────┐
         │  PROMPT 1: Extract      │
         │  Get assumptions         │
         │  Quality check           │
         └────────────┬─────────────┘
                      │
                      ▼
         ┌──────────────────────────┐
         │ Review assumptions        │
         │ High/Existential risk?    │ ◄── If too few or vague:
         │ Explicit & Implied mix?   │      Refine → Go back
         └────────────┬──────────────┘
                      │
                      ▼
         ┌──────────────────────────┐
         │  PROMPT 2: Compile       │
         │  to Logic                │
         │  Inputs/Conditions/Etc   │
         └────────────┬──────────────┘
                      │
                      ▼
         ┌──────────────────────────┐
         │ Validate Logic            │
         │ Implementable?            │ ◄── If unimplementable:
         │ Testable?                 │      Redesign assumption
         └────────────┬──────────────┘
                      │
                      ▼
         ┌──────────────────────────┐
         │ Identify Critical Path    │
         │ Phase 1: Build now        │
         │ Phase 2: Validate first   │
         └────────────┬──────────────┘
                      │
                      ▼
         ┌──────────────────────────┐
         │ Export for team/engineers │
         │ Tests, specs, pseudocode  │
         └────────────┬──────────────┘
                      │
                      ▼
         ┌──────────────────────────┐
         │ Engineers implement logic │
         └────────────┬──────────────┘
                      │
                      ▼
         ┌──────────────────────────┐
         │ Monitor: When assumptions │
         │ break, trigger fallbacks  │
         └──────────────────────────┘
```

## Common Tasks

### I have messy founder notes. What do I do?

1. Run PROMPT 1 extraction
2. Review for quality (8-15+ assumptions, some High/Existential)
3. Export as Markdown to share with team
4. Refine if needed
5. Move to PROMPT 2

### I want to know what to build first

1. Run PROMPT 2 compilation on your assumptions
2. Run `critical-path` command
3. Phase 1 items are ready to build immediately
4. Phase 2 items need validation or redesign first

### I want to share with engineers

1. Complete PROMPT 2 compilation
2. Export as JSON (`system_logic.json`)
3. Generate pseudocode (`system_logic.pseudo`)
4. Provide generated tests (`test_compiled_logic.py`)
5. Engineers implement from these artifacts

### I want to share with investors

1. Complete PROMPT 1 extraction
2. Export as Markdown (`assumptions.md`)
3. Run investor report generator
4. Highlights key risks and validation gaps

### I want to verify everything is testable

1. Complete PROMPT 2 compilation
2. Generate Python tests (`test_compiled_logic.py`)
3. Generate test matrix (`test_matrix.md`)
4. Tests directly validate assumption assumptions

## Troubleshooting

### "Fewer than 8 assumptions extracted"

The extraction was too shallow. Try:
1. Add more detail to your input (use voice dumps, not bullet points)
2. Explicitly mention vague statements ("probably", "I think")
3. Run refine with feedback: "Extract more detail on X"

### "Logic marked as unimplementable"

The assumption is too vague or contradictory. Fix:
1. Read the implementation notes
2. Make the assumption more specific
3. Split into multiple assumptions
4. Re-run compilation

### "All assumptions are explicit"

No implied assumptions detected. This might mean:
1. You're not thinking critically enough
2. Add adversarial feedback: "What if this breaks?"
3. Identify dependencies between assumptions

## Performance Notes

- **Extraction:** ~30 seconds per 10 assumptions
- **Compilation:** ~10 seconds per assumption
- **Export:** <1 second per format
- **Test generation:** ~5 seconds per assumption

Use `workflow_example.py` to see complete workflow in action.
