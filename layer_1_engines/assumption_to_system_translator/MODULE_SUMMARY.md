# Assumption-to-System Translator (AST)
## Framework Summary & Module Contents

**Version:** 3.0.0  
**Status:** Complete with PROMPT 1 (Extraction) + PROMPT 2 (Logic Compilation) + PROMPT 3 (Failure Taxonomy)

---

## 📦 What You Have

A complete, production-ready Python framework for converting founder ideas into executable system logic with failure-first architecture.

### Three-Stage Framework

```
MESSY IDEA 
    ↓
[PROMPT 1: EXTRACT ASSUMPTIONS]
    ├─ assumption.py         ← Data model
    ├─ extractor.py          ← Claude-powered extraction
    ├─ ledger.py             ← Storage & querying
    ├─ exporter.py           ← Multi-format export
    └─ cli.py                ← Command-line interface
    ↓
ASSUMPTION LEDGER (JSON)
    ↓
[PROMPT 2: COMPILE TO LOGIC]
    ├─ logic.py              ← Data model for executable logic
    ├─ compiler.py           ← Claude-powered compilation
    ├─ logic_ledger.py       ← Storage & querying
    ├─ logic_exporter.py     ← Export (JSON, YAML, Pseudocode, CSV, Tests)
    └─ logic_cli.py          ← Command-line interface
    ↓
EXECUTABLE SYSTEM LOGIC (JSON + Pseudocode + Tests)
    ↓
[PROMPT 3: CLASSIFY FAILURES]
    ├─ failure.py            ← FailureTaxonomy data model (9 classes, detection, response)
    ├─ classifier.py         ← Claude-powered failure classification
    ├─ failure_ledger.py     ← Storage, querying, risk assessment
    ├─ failure_exporter.py   ← Runbooks, telemetry specs, compliance docs
    └─ failure_cli.py        ← Command-line interface
    ↓
FAILURE TAXONOMY (JSON + Runbooks + Telemetry + Risk Reports)
    ↓
ENGINEERS BUILD IT + OPS DEPLOYS MONITORING
```

---

## 🚀 15-Second Quick Start

```bash
# 1. Extract assumptions
python -m assumption_to_system_translator.cli extract \
  -i your_idea.txt -l assumptions.json

# 2. Compile to logic
python -m assumption_to_system_translator.logic_cli compile \
  -l assumptions.json -o logic.json

# 3. Classify failures
python -m assumption_to_system_translator.failure_cli classify \
  -l logic.json -o failures.json

# 4. Generate operational artifacts
python -m assumption_to_system_translator.failure_cli runbook \
  -l failures.json -o runbook.md
```

---

## 📁 Module Files

### Core Data Models
- **`assumption.py`** — Assumption class with to_dict/to_markdown methods
- **`logic.py`** — SystemLogic class with to_yaml/to_pseudocode/get_test_spec methods
- **`failure.py`** — FailureTaxonomy class with 9 failure classes, detection, response

### Claude Integration
- **`extractor.py`** — AssumptionExtractor (uses PROMPT 1 system instruction)
- **`compiler.py`** — LogicCompiler (uses PROMPT 2 system instruction)
- **`classifier.py`** — FailureClassifier (uses PROMPT 3 system instruction)

### Ledger Management
- **`ledger.py`** — AssumptionLedger (store, query, filter assumptions)
- **`logic_ledger.py`** — LogicLedger (store, query, filter compiled logic)
- **`failure_ledger.py`** — FailureLedger (store, query, risk assessment)

### Export & Reporting
- **`exporter.py`** — AssumptionExporter (JSON/Markdown/CSV)
- **`logic_exporter.py`** — LogicExporter (JSON/YAML/Pseudocode/CSV)
- **`logic_exporter.py`** — TestGenerator (auto-generate Python tests & matrices)
- **`logic_exporter.py`** — ArchitectureDocument (full spec generation)
- **`failure_exporter.py`** — FailureExporter (JSON/YAML/CSV)
- **`failure_exporter.py`** — IncidentResponseGenerator (runbook generation)
- **`failure_exporter.py`** — TelemetrySpecGenerator (monitoring specs)
- **`failure_exporter.py`** — ComplianceDocGenerator (risk reports)

### CLI Interfaces
- **`cli.py`** — Stage 1 CLI (extract, list, refine, export, report)
- **`logic_cli.py`** — Stage 2 CLI (compile, list, show, export, tests, architecture, critical-path)

### Examples & Documentation
- **`example.py`** — PROMPT 1 workflow example
- **`workflow_example.py`** — Complete end-to-end PROMPT 1 + PROMPT 2 example
- **`README.md`** — Full framework documentation
- **`IMPLEMENTATION_GUIDE.md`** — Step-by-step usage guide
- **`requirements.txt`** — Dependencies (anthropic, python-dotenv)
- **`__init__.py`** — Public API exports

---

## 🎯 What Each Stage Does

### PROMPT 1: Assumption Extraction

**Input:** Messy founder notes  
**Output:** Structured assumption ledger

Each assumption has:
- ID (A1, A2, etc.)
- Statement (clear, testable)
- Type (User Behavior | Technical | Business | Data | Legal | Operational)
- Clarity (Explicit | Implied)
- Severity (Low | Medium | High | Existential)
- Why it exists
- What breaks if it's wrong

**Quality Bar:** 8-15+ assumptions, mix of explicit/implied, some High/Existential severity

### PROMPT 2: Logic Compilation

**Input:** Assumptions  
**Output:** Executable system logic

Each assumption becomes:
- **Inputs:** What the system observes
- **Conditions:** Boolean-testable preconditions
- **Decision Logic:** IF/THEN/AND/OR statements
- **Outputs:** What system produces/changes
- **Failure Case:** How it fails concretely
- **Fallback Strategy:** What system does instead
- **Confidence Level:** High | Medium | Low
- **Implementation Ready:** Yes | No (if unimplementable)

**Quality Bar:** Implementable logic, testable conditions, specific inputs/outputs, actionable fallbacks

---

## 💻 Usage Examples

### Using Python API

```python
from assumption_to_system_translator import AssumptionExtractor, AssumptionLedger
from compiler import LogicCompiler, LogicLedger
from logic_exporter import LogicExporter, TestGenerator

# Extract
extractor = AssumptionExtractor()
assumptions = extractor.extract("My messy product idea...")

# Store
ledger = AssumptionLedger(Path("assumptions.json"))
ledger.add_assumptions(assumptions)
ledger.save()

# Compile
compiler = LogicCompiler()
logic = compiler.compile(assumptions)

# Store logic
logic_ledger = LogicLedger(Path("logic.json"))
logic_ledger.add_logic_batch(logic)
logic_ledger.save()

# Export
LogicExporter.export_ledger(logic_ledger, Path("exports"))
TestGenerator.save_python_tests(logic, Path("test_logic.py"))
```

### Using CLI

```bash
# Stage 1: Extract
python -m assumption_to_system_translator.cli extract -i notes.txt -l assumptions.json
python -m assumption_to_system_translator.cli list -l assumptions.json
python -m assumption_to_system_translator.cli critical -l assumptions.json
python -m assumption_to_system_translator.cli export -l assumptions.json -f all -o ./exports

# Stage 2: Compile
python -m assumption_to_system_translator.logic_cli compile -l assumptions.json -o logic.json
python -m assumption_to_system_translator.logic_cli critical-path -l logic.json
python -m assumption_to_system_translator.logic_cli export -l logic.json -f all -o ./logic_exports
python -m assumption_to_system_translator.logic_cli tests -l logic.json -t python -o tests.py
python -m assumption_to_system_translator.logic_cli architecture -l logic.json
```

---

## 📊 Key Features

✅ **Adversarial extraction** — Exposes risk, doesn't reassure  
✅ **Two-stage workflow** — Assumptions → Executable logic  
✅ **Multi-format export** — JSON, Markdown, YAML, Pseudocode, CSV  
✅ **Test generation** — Auto-generate Python tests from logic  
✅ **Critical path identification** — What to build first  
✅ **Implementation tracking** — Phase 1 (ready) vs. Phase 2 (validate)  
✅ **Ledger persistence** — JSON storage for version control  
✅ **Quality validation** — Vague logic detection, specific checks  
✅ **Architecture documentation** — Auto-generate spec from logic  

---

## 🔧 Configuration

**Environment Variables:**
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

**Model Selection:**
- **PROMPT 1:** Claude Opus (recommended) or Claude Sonnet 4.5
- **PROMPT 2:** Claude Sonnet 4.5 ideal, GPT-4.1 acceptable

**Dependencies:**
```bash
pip install -r requirements.txt
```

Requires: `anthropic>=0.7.0`

---

## 📈 Workflow

### Typical Flow (1-2 hours)

1. **Write messy idea** (15 min) — Voice dump your product concept
2. **Extract assumptions** (5 min) — Run PROMPT 1
3. **Review & refine** (15 min) — Challenge vague ones, add detail
4. **Compile to logic** (10 min) — Run PROMPT 2
5. **Validate quality** (15 min) — Check for unimplementable logic
6. **Identify critical path** (5 min) — What to build first
7. **Export for team** (5 min) — Generate all artifacts
8. **Engineers implement** (ongoing) — Use exported logic as spec

### Deliverables

After running both stages, you have:
- ✅ `assumptions.json` — Machine-readable assumption ledger
- ✅ `assumptions.md` — Team-readable assumption summary
- ✅ `assumptions.csv` — Spreadsheet for tracking
- ✅ `logic.json` — Compiled system logic (JSON)
- ✅ `logic.yaml` — Human-readable logic specification
- ✅ `logic.pseudo` — Directly implementable pseudocode
- ✅ `test_logic.py` — Auto-generated Python tests
- ✅ `test_matrix.md` — Test coverage matrix
- ✅ `architecture.md` — Full architecture specification

---

## ✅ Quality Checklist

### After PROMPT 1 Extraction

- [ ] 8-15+ assumptions extracted
- [ ] At least 1-2 "Existential" or "High" severity
- [ ] Mix of "Explicit" and "Implied"
- [ ] Clear, testable statements (no vague language)
- [ ] All assumptions have why/what-breaks

### After PROMPT 2 Compilation

- [ ] All assumptions produce logic (none unimplementable)
- [ ] Inputs are specific and observable
- [ ] Conditions are boolean-testable
- [ ] Failure cases are concrete
- [ ] Fallback strategies are actionable
- [ ] Confidence levels reflect reality
- [ ] Critical path identified
- [ ] Tests generated

---

## 🚨 Common Pitfalls

❌ **Vague inputs** ("user intent", "system state")  
→ Make specific: "user clicks button", "API returns 200"

❌ **Generic failure cases** ("it doesn't work", "error")  
→ Be concrete: "response time exceeds 5 seconds", "API timeout"

❌ **Hand-wavy fallbacks** ("notify admin", "handle gracefully")  
→ Specify action: "switch to cached response", "degrade to read-only mode"

❌ **Too few assumptions** (<8)  
→ Dig deeper: add more detail to input, ask "what if" questions

❌ **All high confidence** (shouldn't happen)  
→ Realistic? Mark low-confidence ones that need validation

---

## 📞 Support

For issues or improvements:
1. Check `IMPLEMENTATION_GUIDE.md` for troubleshooting
2. Review `example.py` or `workflow_example.py` for patterns
3. Run with verbose output to see Claude responses

---

## 🎓 Philosophy

> "Most teams design features, skip assumptions, discover reality in production.  
> This framework forces assumptions into reality before you code."

Each assumption becomes:
- ✅ Attackable (engineers can test it)
- ✅ Observable (system can verify it)
- ✅ Fallible (we know what breaks)
- ✅ Recoverable (we have a backup plan)

---

**Ready to use. Good luck!**
