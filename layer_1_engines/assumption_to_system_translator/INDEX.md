# Assumption-to-System Translator (AST) Framework
## Complete Module Index

**Start here:** Read in this order

---

## 📖 Documentation (Read First)

1. **[README.md](README.md)** ← START HERE
   - Overview of both PROMPT 1 & PROMPT 2
   - Quick start for both API and CLI
   - Feature list and architecture

2. **[MODULE_SUMMARY.md](MODULE_SUMMARY.md)** ← Quick Reference
   - What you have (16 files)
   - 15-second quick start
   - Key features checklist
   - Quality checklist

3. **[IMPLEMENTATION_GUIDE.md](IMPLEMENTATION_GUIDE.md)** ← Step-by-Step
   - End-to-end walkthrough
   - CLI commands with examples
   - Decision flowchart
   - Troubleshooting

---

## 🧪 Examples (Run These)

### Complete Workflow Example
```bash
python workflow_example_full.py
```
**File:** [workflow_example_full.py](workflow_example_full.py)
- Full PROMPT 1 + PROMPT 2 + PROMPT 3 demonstration
- Shows all three stages working together
- Generates runbooks, telemetry specs, and risk reports

### PROMPT 1+2 Workflow Example
```bash
python workflow_example.py
```
**File:** [workflow_example.py](workflow_example.py)
- PROMPT 1 + PROMPT 2 demonstration
- Shows all export formats
- Generates test suite
- Creates architecture spec

### PROMPT 1 Only Example
```bash
python example.py
```
**File:** [example.py](example.py)
- Assumption extraction walkthrough
- Ledger operations
- Multi-format export
- Investor/engineering reports

---

## 🏗️ Core Architecture

### Stage 1: Assumption Extraction (PROMPT 1)

**Data Model:**
- [assumption.py](assumption.py) — `Assumption` class
  - Statement, Type, Clarity, Severity
  - to_dict(), to_markdown(), __str__()

**Extraction Engine:**
- [extractor.py](extractor.py) — `AssumptionExtractor` class
  - extract(messy_input) → List[Assumption]
  - refine(feedback) → List[Assumption]
  - validate_quality(assumptions) → dict

**Storage & Querying:**
- [ledger.py](ledger.py) — `AssumptionLedger` class
  - add_assumptions(), get_critical(), get_by_severity()
  - get_implied(), get_by_type()
  - save(), load(), summary()

**Export:**
- [exporter.py](exporter.py) — `AssumptionExporter` class
  - to_json(), to_markdown(), to_csv()
  - save_json(), save_markdown(), save_csv()
  - export_ledger() — all formats at once
- [exporter.py](exporter.py) — `ReportGenerator` class
  - investor_report() — risk summary for stakeholders
  - engineering_requirements() — tech spec from assumptions

**CLI:**
- [cli.py](cli.py) — `ASTCli` class + main()
  - extract-command, list-command, critical-command
  - export-command, refine-command, report-command

### Stage 2: Logic Compilation (PROMPT 2)

**Data Model:**
- [logic.py](logic.py) — `SystemLogic` class
  - Inputs, Conditions, Decision Logic, Outputs
  - Failure Case, Fallback Strategy, Confidence Level
  - to_dict(), to_yaml_like(), to_pseudocode()
  - get_test_spec()

**Compilation Engine:**
- [compiler.py](compiler.py) — `LogicCompiler` class
  - compile(assumptions) → List[SystemLogic]
  - compile_assumption(single_assumption) → SystemLogic
  - validate_logic(logic_obj) → dict
  - generate_test_cases(logic_obj) → dict

**Storage & Querying:**
- [logic_ledger.py](logic_ledger.py) — `LogicLedger` class
  - add_logic(), add_logic_batch()
  - get_critical_path() — what to build first
  - get_risk_path() — what to validate first
  - get_implementable(), get_unimplementable()
  - implementation_status() — phased plan
  - save(), load(), summary()

**Export:**
- [logic_exporter.py](logic_exporter.py) — `LogicExporter` class
  - to_json(), to_yaml_structure(), to_pseudocode(), to_csv()
  - save_json(), save_yaml(), save_pseudocode(), save_csv()
  - export_ledger() — all formats at once

**Test Generation:**
- [logic_exporter.py](logic_exporter.py) — `TestGenerator` class
  - generate_python_tests() — unit test suite
  - generate_test_matrix() — coverage matrix
  - save_python_tests(), save_test_matrix()

**Architecture Documentation:**
- [logic_exporter.py](logic_exporter.py) — `ArchitectureDocument` class
  - generate_architecture_spec() — full spec document
  - save_architecture_spec()

**CLI:**
- [logic_cli.py](logic_cli.py) — `LogicCli` class + main()
  - compile-command, list-command, show-command
  - export-command, tests-command
  - architecture-command, critical-path-command

### Stage 3: Failure Taxonomy (PROMPT 3)

**Data Model:**
- [failure.py](failure.py) — `FailureTaxonomy` class
  - Failure Class (9 types), Detection Method, Time-to-Detection
  - Blast Radius, Severity, Acceptability
  - Immediate Action, Degraded Mode, Recovery Strategies
  - to_dict(), to_yaml_like(), to_incident_response()
  - is_critical(), is_unacceptable(), is_silent()

**Classification Engine:**
- [classifier.py](classifier.py) — `FailureClassifier` class
  - classify(logic_objects) → List[FailureTaxonomy]
  - classify_failure(logic_obj) → FailureTaxonomy
  - validate_taxonomy(failure) → dict
  - generate_stress_map(failures) → dict

**Storage & Querying:**
- [failure_ledger.py](failure_ledger.py) — `FailureLedger` class
  - add_failure(), add_failures_batch()
  - get_unacceptable(), get_silent(), get_critical()
  - get_hard_stops(), get_by_blast_radius()
  - risk_assessment() — high-risk zone identification
  - save(), load(), summary()

**Export & Operations:**
- [failure_exporter.py](failure_exporter.py) — `FailureExporter` class
  - to_json(), to_yaml_structure(), to_csv()
  - save_json(), save_yaml(), save_csv()
  - export_ledger() — all formats at once

**Incident Response:**
- [failure_exporter.py](failure_exporter.py) — `IncidentResponseGenerator` class
  - generate_runbook() — operations playbook
  - save_runbook()

**Telemetry:**
- [failure_exporter.py](failure_exporter.py) — `TelemetrySpecGenerator` class
  - generate_telemetry_spec() — monitoring requirements
  - save_telemetry_spec()

**Compliance:**
- [failure_exporter.py](failure_exporter.py) — `ComplianceDocGenerator` class
  - generate_risk_report() — stakeholder risk assessment
  - save_risk_report()

**CLI:**
- [failure_cli.py](failure_cli.py) — `FailureCli` class + main()
  - classify-command, list-command, show-command
  - unacceptable-command, export-command
  - runbook-command, telemetry-command, risk-report-command
  - stress-map-command

---

## 🚀 Usage Quick Reference

### Python API

```python
# PROMPT 1: Extract
from assumption_to_system_translator import AssumptionExtractor, AssumptionLedger
extractor = AssumptionExtractor()
assumptions = extractor.extract(messy_input)

# PROMPT 2: Compile
from assumption_to_system_translator import LogicCompiler, LogicRepository
compiler = LogicCompiler()
logic = compiler.compile(assumptions)

# PROMPT 3: Classify
from assumption_to_system_translator import FailureClassifier, FailureLedger
classifier = FailureClassifier()
failures = classifier.classify(logic)
```

### CLI

```bash
# PROMPT 1
python -m assumption_to_system_translator.cli extract -i idea.txt -l assumptions.json
python -m assumption_to_system_translator.cli list -l assumptions.json

# PROMPT 2
python -m assumption_to_system_translator.logic_cli compile -l assumptions.json -o logic.json
python -m assumption_to_system_translator.logic_cli critical-path -l logic.json

# PROMPT 3
python -m assumption_to_system_translator.failure_cli classify -l logic.json -o failures.json
python -m assumption_to_system_translator.failure_cli runbook -l failures.json -o runbook.md
```

---

## 📂 Files at a Glance

| File | Purpose | Stage |
|------|---------|-------|
| [assumption.py](assumption.py) | Data model for assumptions | 1 |
| [extractor.py](extractor.py) | Claude extraction engine | 1 |
| [ledger.py](ledger.py) | Assumption storage & querying | 1 |
| [exporter.py](exporter.py) | Export & reporting | 1 |
| [cli.py](cli.py) | Stage 1 command-line interface | 1 |
| [logic.py](logic.py) | Data model for system logic | 2 |
| [compiler.py](compiler.py) | Claude compilation engine | 2 |
| [logic_ledger.py](logic_ledger.py) | Logic storage & querying | 2 |
| [logic_exporter.py](logic_exporter.py) | Logic export, tests, specs | 2 |
| [logic_cli.py](logic_cli.py) | Stage 2 command-line interface | 2 |
| [failure.py](failure.py) | Data model for failure taxonomy | 3 |
| [classifier.py](classifier.py) | Claude classification engine | 3 |
| [failure_ledger.py](failure_ledger.py) | Failure storage & querying | 3 |
| [failure_exporter.py](failure_exporter.py) | Runbooks, telemetry, compliance | 3 |
| [failure_cli.py](failure_cli.py) | Stage 3 command-line interface | 3 |
| [example.py](example.py) | PROMPT 1 example | Demo |
| [workflow_example.py](workflow_example.py) | PROMPT 1+2 example | Demo |
| [workflow_example_full.py](workflow_example_full.py) | PROMPT 1+2+3 example | Demo |
| [__init__.py](__init__.py) | Public API exports | Core |
| [requirements.txt](requirements.txt) | Dependencies | Core |
| [logic_cli.py](logic_cli.py) | Stage 2 command-line interface | 2 |
| [example.py](example.py) | PROMPT 1 workflow demo | 1 |
| [workflow_example.py](workflow_example.py) | Complete PROMPT 1+2 demo | 1-2 |
| [__init__.py](__init__.py) | Public API exports | Both |
| [requirements.txt](requirements.txt) | Dependencies | Both |
| [README.md](README.md) | Full documentation | Both |
| [MODULE_SUMMARY.md](MODULE_SUMMARY.md) | Quick reference | Both |
| [IMPLEMENTATION_GUIDE.md](IMPLEMENTATION_GUIDE.md) | Step-by-step guide | Both |

---

## 🎯 Common Workflows

### Extract assumptions from idea
→ [cli.py](cli.py) : `extract` command

### Review assumptions
→ [cli.py](cli.py) : `list` / `critical` commands

### Refine with feedback
→ [cli.py](cli.py) : `refine` command

### Compile to logic
→ [logic_cli.py](logic_cli.py) : `compile` command

### Identify what to build first
→ [logic_cli.py](logic_cli.py) : `critical-path` command

### Export for engineers
→ [logic_cli.py](logic_cli.py) : `export` command with `all` format

### Generate test suite
→ [logic_cli.py](logic_cli.py) : `tests` command

### Generate architecture spec
→ [logic_cli.py](logic_cli.py) : `architecture` command

---

## 🔑 Key Classes

**PROMPT 1:**
- `Assumption` — Individual assumption with metadata
- `AssumptionExtractor` — Claude-powered extraction
- `AssumptionLedger` — Storage and queries
- `AssumptionExporter` — Multi-format export
- `ReportGenerator` — Stakeholder reports

**PROMPT 2:**
- `SystemLogic` — Executable logic representation
- `LogicCompiler` — Claude-powered compilation
- `LogicLedger` — Storage and queries
- `LogicExporter` — Export in engineer formats
- `TestGenerator` — Test suite generation
- `ArchitectureDocument` — Spec generation

---

## ✅ Checklist

- [ ] Read [README.md](README.md)
- [ ] Read [MODULE_SUMMARY.md](MODULE_SUMMARY.md)
- [ ] Install requirements: `pip install -r requirements.txt`
- [ ] Set `ANTHROPIC_API_KEY` environment variable
- [ ] Run [example.py](example.py) to understand PROMPT 1
- [ ] Run [workflow_example.py](workflow_example.py) for complete demo
- [ ] Try CLI: `python -m assumption_to_system_translator.cli --help`
- [ ] Try Logic CLI: `python -m assumption_to_system_translator.logic_cli --help`
- [ ] Read [IMPLEMENTATION_GUIDE.md](IMPLEMENTATION_GUIDE.md) for your workflow

---

**Version:** 2.0.0  
**Last Updated:** January 4, 2026  
**Status:** Production Ready
