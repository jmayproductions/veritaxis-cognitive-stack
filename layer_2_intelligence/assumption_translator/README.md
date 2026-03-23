# Assumption-to-System Translator (AST) Framework

A production-grade Python framework for transforming messy product ideas into validated, runnable system contracts. Extracts assumptions, compiles logic, classifies failures, designs degradation, creates observability, freezes contracts, and orchestrates the full pipeline via CLI. Bridges the gap between "what we believe" and "what we build" with failure-first thinking, survival postures, early-warning signals, machine-readable contracts, and automated workflows.

**Seven-Stage Framework:**
- **PROMPT 1:** Adversarial assumption extraction from messy ideas
- **PROMPT 2:** Logic compilation—assumptions become executable, testable system components
- **PROMPT 3:** Failure taxonomy—classify failures, define detection, build incident response
- **PROMPT 4:** Degradation design—systems limp before they collapse, preserving trust and data
- **PROMPT 5:** Telemetry design—failures detected early, not explained later
- **PROMPT 6:** System contract—freeze into canonical, machine-readable contract with JSON Schema
- **PROMPT 7:** CLI interface & workflow orchestration—runnable, automatable, integratable

## 🚀 Quick Start

```bash
# Install
pip install assumption-to-system-translator

# Initialize project
ast init ./my-system --api-key $ANTHROPIC_API_KEY

# Run full pipeline
ast run ./my-system \
  --idea "Your messy product idea here" \
  --system-name "My System" \
  --version "1.0.0" \
  --purpose "System purpose" \
  --owner "Your Team" \
  --mode batch

# Validate and export
ast validate ./my-system --stage contract
ast export ./my-system --format all --output ./deliverables
```

**Result**: Complete system contract with assumptions, logic, failures, degradation, telemetry, and strict JSON Schema—ready for engineering, operations, compliance, and CI/CD.

## 🎯 Purpose

This framework solves a critical problem in product development:

- **Messy ideas** contain hidden assumptions
- **Hidden assumptions** lead to architecture failures
- **Failures need formal classification** to be survivable
- **Systems need degraded modes** to fail professionally
- **Failures need telemetry** to be detected before users complain
- **Systems need contracts** to prevent drift and enable trust
- **This module** forces assumptions out into the open, where they can be attacked, validated, and designed around—then maps exactly how the system will fail, survive, recover, alert, and contract

## 🎯 What This Framework Does

### Stage 1: Extract Assumptions (PROMPT 1)
Takes founder notes/product descriptions and forces out hidden assumptions:
```
Messy Idea → Explicit Assumptions → Assumption Ledger
```

### Stage 2: Compile to Logic (PROMPT 2)
Converts assumptions into implementation-ready system logic:
```
Assumptions → Inputs/Conditions/Logic/Outputs/Failures → Executable Code
```

### Stage 3: Classify Failures (PROMPT 3)
Takes failures from logic and creates formal taxonomy with detection/response:
```
Failures → 9 Failure Classes → Detection Methods → Incident Response → Telemetry Specs
```

### Stage 4: Design Degradation Strategies (PROMPT 4)
Takes classified failures and designs explicit survival postures:
```
Failures → Degraded Modes → Feature Flags → Recovery Procedures → Operational Playbooks
```

### Stage 5: Design Telemetry & Early-Warning (PROMPT 5)
Takes logic + failures + degradation and designs minimum viable observability:
```
System → Signals → Events → Metrics → Alert Rules → Dashboards → Coverage Reports
```

### Stage 6: Freeze System Contract (PROMPT 6)
Takes all outputs and compiles into canonical, machine-readable contract:
```
All Outputs → System Contract → JSON Schema → Package Spec → Drop-In Ready
```

### Stage 7: CLI Interface & Workflow Orchestration (PROMPT 7)
Provides production-grade command-line interface for running the entire pipeline:
```
CLI Commands → Automated Workflow → State Tracking → Validation → CI/CD Integration
```

Result Stage 3: Every failure has:
- Formal classification (Input/Logic/Data/Dependency/Performance/Security/Harm/Legal/Unknown)
- Detection method and time-to-detection
- Blast radius (Local/System/External/Legal)
- Acceptability status (Yes/No)
- Immediate action, degraded mode, escalation conditions
- Recovery strategy and data repair requirements

Result Stage 4: Every critical/unacceptable failure has:
- Primary system mode (healthy operation)
- Degraded mode (reduced capabilities, preserved trust)
- Fallback priority (Degrade/Freeze/Rollback/Shut Down)
- Exit criteria (signals required to restore normal operation)
- Feature flags and time limits

Result Stage 5: Every domain has:
- Signals (measurable indicators with failure thresholds)
- Events (discrete occurrences to log with severity)
- Metrics (aggregated measurements with alert thresholds)
- Confidence indicators (degradation triggers)
- Retention requirements (audit compliance)
- Coverage analysis (which failures have telemetry, which are silent)

Result Stage 6: System contract includes:
- All assumptions, logic, failures, degradation, telemetry frozen in place
- Strict JSON Schema (draft-07) with enum constraints, ID patterns, no additional properties
- Drop-in package specification (CLI, Notion, LLM, API integration)
- Versioning strategy (semantic versioning, immutable contracts)
- Explicit non-goals (what contract is NOT)
- Traceability from assumptions → telemetry
Result Stage 7: CLI provides:
- Full pipeline automation (`ast run` command)
- Step-by-step execution (each stage independently)
- State tracking (resume after failure)
- Validation enforcement (fails loudly on errors)
- Multiple modes (interactive, batch, strict)
- CI/CD integration (exit codes, scriptable)
- Export to all formats (JSON, spec, schema, package)
## ⚙️ Installation & Setup

```bash
# Install from PyPI (when published)
pip install assumption-to-system-translator

# Or install from source
git clone https://github.com/your-org/assumption-to-system-translator
cd assumption-to-system-translator
pip install -r requirements.txt
```

**Requirements**:
- Python 3.8+
- Anthropic API key

```bash
# Set API key
export ANTHROPIC_API_KEY="sk-ant-..."
```

## 🚀 Quick Start

### Option 1: CLI Workflow (Recommended)

```bash
# Initialize project
ast init ./my-system --api-key $ANTHROPIC_API_KEY

# Run full pipeline
ast run ./my-system \
  --idea "Social network for cats that share photos" \
  --system-name "Cat Social Network" \
  --version "1.0.0" \
  --purpose "Photo sharing platform for felines" \
  --owner "Product Team" \
  --mode batch

# Check status
ast status ./my-system

# Validate contract
ast validate ./my-system --stage contract

# Export deliverables
ast export ./my-system --format all --output ./deliverables
```

**Result**: `./deliverables/` contains:
- `contract.json` (machine-readable)
- `contract_spec.md` (human-readable)
- `contract_schema.json` (strict JSON Schema)
- `package_spec.md` (drop-in documentation)

---

### Option 2: Step-by-Step CLI

```bash
# Step 1: Extract assumptions
ast extract-assumptions ./my-system --idea idea.txt

# Step 2: Compile logic
ast compile-logic ./my-system

# Step 3: Map failures
ast map-failures ./my-system

# Step 4: Design degradation
ast design-degradation ./my-system

# Step 5: Define telemetry
ast define-telemetry ./my-system

# Step 6: Compile contract
ast compile-contract ./my-system \
  --system-name "My System" \
  --version "1.0.0" \
  --purpose "System purpose" \
  --owner "Team"
```

---

### Option 3: Python API (Programmatic)

```python
from assumption_to_system_translator import (
    WorkflowOrchestrator,
    WorkflowMode
)

# Create orchestrator
orchestrator = WorkflowOrchestrator(
    project_dir="./my-system",
    api_key="your-api-key",
    mode=WorkflowMode.BATCH
)

# Initialize project
orchestrator.initialize_project()

# Run full pipeline
artifacts = orchestrator.run_full_pipeline(
    idea="Your messy product idea...",
    system_name="My System",
    version="1.0.0",
    purpose="System purpose",
    owner="Your Team"
)

# Access artifacts
print(f"Contract: {artifacts['contract']}")
print(f"Assumptions: {artifacts['assumptions']}")
print(f"Logic: {artifacts['logic']}")
```

---

### Option 4: Individual Stages (Python)

```python
from assumption_to_system_translator import (
    AssumptionExtractor, AssumptionLedger,
    LogicCompiler, LogicRepository,
    FailureClassifier, FailureLedger,
    DegradationDesigner, DegradationLedger,
    TelemetryDesigner, TelemetryLedger,
    ContractCompiler, ContractLedger
)

# STAGE 1: Extract Assumptions
extractor = AssumptionExtractor(api_key)
assumptions = extractor.extract_assumptions("Your messy idea...")
assumption_ledger = AssumptionLedger()
for assumption in assumptions:
    assumption_ledger.add_assumption(assumption)

# STAGE 2-6: Similar pattern...
# See full example in PROMPT_7_SUMMARY.md
```

## 📋 CLI Command Reference (PROMPT 7)

### Workflow Commands

```bash
# Initialize project
ast init <project_dir> --api-key <key> [--force]

# Run full pipeline
ast run <project_dir> \
  --idea <idea_file_or_text> \
  --system-name <name> \
  --version <version> \
  --purpose <purpose> \
  --owner <owner> \
  [--mode interactive|batch|strict]

# Show workflow status
ast status <project_dir>

# Reset workflow state
ast reset <project_dir> --confirm
```

### Stage Commands

```bash
# Stage 1-6: Extract, compile, map, design, define, compile
ast extract-assumptions <project_dir> --idea <idea>
ast compile-logic <project_dir>
ast map-failures <project_dir>
ast design-degradation <project_dir>
ast define-telemetry <project_dir>
ast compile-contract <project_dir> --system-name <name> --version <ver> --purpose <purpose> --owner <owner>
```

### Validation & Export

```bash
# Validate artifacts
ast validate <project_dir> --stage contract

# Export contract
ast export <project_dir> --format all --output ./deliverables
```

**See [PROMPT_7_SUMMARY.md](PROMPT_7_SUMMARY.md) for complete CLI documentation.**

---

## 📋 Individual Stage CLIs (Legacy)

For granular control, each prompt has its own CLI:

### Option 4: Individual Stages (Python)

```python
from assumption_to_system_translator import (
    AssumptionExtractor, AssumptionLedger,
    LogicCompiler, LogicRepository,
    FailureClassifier, FailureLedger,
    DegradationDesigner, DegradationLedger
)
from degradation_exporter import OperationalPlaybook

# STAGE 1: Extract Assumptions
extractor = AssumptionExtractor()
assumptions = extractor.extract("Your messy product idea...")
ledger = AssumptionLedger()
ledger.add_assumptions(assumptions)

# STAGE 2: Compile to Logic
compiler = LogicCompiler()
logic = compiler.compile(assumptions)
logic_ledger = LogicRepository()
logic_ledger.add_logic_batch(logic)

# STAGE 3: Classify Failures
classifier = FailureClassifier()
failures = classifier.classify(logic)
failure_ledger = FailureLedger()
failure_ledger.add_failures_batch(failures)

# STAGE 4: Design Degradation Strategies
designer = DegradationDesigner()
strategies = designer.design(failures)
degradation_ledger = DegradationLedger()
degradation_ledger.add_strategies_batch(strategies)

# Generate operational artifacts
OperationalPlaybook.save_playbook(degradation_ledger, Path("playbook.md"))
```

### Using the API (Stage 1 Only)

```python
from assumption_to_system_translator import AssumptionExtractor, AssumptionLedger

# Extract assumptions from messy input
extractor = AssumptionExtractor()
assumptions = extractor.extract("""
We're building a social network for cats.
Everyone will use it. 
Cats will share photos.
We'll make money with ads.
""")

# Manage in a ledger
ledger = AssumptionLedger()
ledger.add_assumptions(assumptions)

# Get critical assumptions
critical = ledger.get_critical()
for a in critical:
    print(f"{a.id}: {a.statement}")

# Export for engineers
from assumption_to_system_translator import AssumptionExporter
json_str = AssumptionExporter.to_json(assumptions)
```

### Using the CLI

**Stage 1: Assumption Extraction**
```bash
# Extract from file
python -m assumption_to_system_translator.cli extract -i idea.txt -l ledger.json

# List assumptions
python -m assumption_to_system_translator.cli list -l ledger.json

# Show critical assumptions
python -m assumption_to_system_translator.cli critical -l ledger.json

# Export for teams/investors
python -m assumption_to_system_translator.cli export -l ledger.json -f all -o ./exports
```

**Stage 2: Logic Compilation**
```bash
# Compile to logic
python -m assumption_to_system_translator.logic_cli compile -l assumptions_ledger.json -o logic_ledger.json

# List compiled logic
python -m assumption_to_system_translator.logic_cli list -l logic_ledger.json

# Show specific logic
python -m assumption_to_system_translator.logic_cli show A1 -l logic_ledger.json

# Export for engineers
python -m assumption_to_system_translator.logic_cli export -l logic_ledger.json -f all -o ./logic_export

# Generate tests
python -m assumption_to_system_translator.logic_cli tests -l logic_ledger.json -t python -o test_logic.py

# Generate architecture spec
python -m assumption_to_system_translator.logic_cli architecture -l logic_ledger.json

# Show what to build first
python -m assumption_to_system_translator.logic_cli critical-path -l logic_ledger.json
```

### Using the CLI (Stage 3: Failure Taxonomy)

```bash
# Classify failures from logic
python -m assumption_to_system_translator.failure_cli classify -l logic_ledger.json -o failure_ledger.json

# List failures
python -m assumption_to_system_translator.failure_cli list -l failure_ledger.json

# Show unacceptable failures
python -m assumption_to_system_translator.failure_cli unacceptable -l failure_ledger.json

# Show silent failures (detection gaps)
python -m assumption_to_system_translator.failure_cli list -l failure_ledger.json --silent

# Show failure stress map
python -m assumption_to_system_translator.failure_cli stress-map -l failure_ledger.json

# Generate incident response runbook
python -m assumption_to_system_translator.failure_cli runbook -l failure_ledger.json -o runbook.md

# Generate telemetry specification
python -m assumption_to_system_translator.failure_cli telemetry -l failure_ledger.json -o telemetry.md

# Generate risk assessment report
python -m assumption_to_system_translator.failure_cli risk-report -l failure_ledger.json -o risk.md

# Export failures
python -m assumption_to_system_translator.failure_cli export -l failure_ledger.json -f yaml -o failures.yaml
```

### Using the CLI (Stage 4: Degradation Design)

```bash
# Design degradation strategies from failures
python -m assumption_to_system_translator.degradation_cli design -f failure_ledger.json -o degradation_ledger.json

# List strategies
python -m assumption_to_system_translator.degradation_cli list -l degradation_ledger.json

# Show degradation decision matrix
python -m assumption_to_system_translator.degradation_cli matrix -l degradation_ledger.json

# Show strategies requiring shutdown
python -m assumption_to_system_translator.degradation_cli list -l degradation_ledger.json --shutdown

# Show manual recovery strategies
python -m assumption_to_system_translator.degradation_cli list -l degradation_ledger.json --manual-recovery

# Generate operational playbook
python -m assumption_to_system_translator.degradation_cli playbook -l degradation_ledger.json -o playbook.md

# Generate architecture decision record
python -m assumption_to_system_translator.degradation_cli adr -l degradation_ledger.json -o adr.md

# Export feature flag specification
python -m assumption_to_system_translator.degradation_cli export -l degradation_ledger.json -f feature-flags -o flags.md

# Export all formats
python -m assumption_to_system_translator.degradation_cli export -l degradation_ledger.json -f all -o ./exports
```

### Using the CLI (Stage 5: Telemetry & Observability Design)

```bash
# Design telemetry from logic, failures, and strategies
python -m assumption_to_system_translator.telemetry_cli design \
  -l logic_ledger.json \
  -f failure_ledger.json \
  -d degradation_ledger.json \
  -o telemetry_ledger.json

# List telemetry domains
python -m assumption_to_system_translator.telemetry_cli list -l telemetry_ledger.json

# Show detailed domain
python -m assumption_to_system_translator.telemetry_cli show TEL001 -l telemetry_ledger.json

# Show coverage analysis
python -m assumption_to_system_translator.telemetry_cli coverage \
  -l telemetry_ledger.json \
  -f failure_ledger.json

# Generate alert rules specification
python -m assumption_to_system_translator.telemetry_cli alerts \
  -l telemetry_ledger.json \
  -o alert_rules.md

# Generate dashboard specification
python -m assumption_to_system_translator.telemetry_cli dashboard \
  -l telemetry_ledger.json \
  -o dashboard_spec.md

# Generate logging specification
python -m assumption_to_system_translator.telemetry_cli logging \
  -l telemetry_ledger.json \
  -o logging_spec.md

# Generate coverage report (shows silent failures)
python -m assumption_to_system_translator.telemetry_cli coverage-report \
  -l telemetry_ledger.json \
  -f failure_ledger.json \
  -o coverage_report.md

# Export all formats
python -m assumption_to_system_translator.telemetry_cli export \
  -l telemetry_ledger.json \
  -f all \
  -o ./exports
```

### Using the CLI (Stage 6: System Contract & JSON Schema)

```bash
# Compile system contract from all prior prompts
python -m assumption_to_system_translator.contract_cli compile \
  --system-name "User Authentication System" \
  --version "1.0.0" \
  --purpose "Secure multi-factor authentication with degradation" \
  --owner "Security Team" \
  -a assumption_ledger.json \
  -l logic_ledger.json \
  -f failure_ledger.json \
  -d degradation_ledger.json \
  -t telemetry_ledger.json \
  -o contract_ledger.json

# List all contracts
python -m assumption_to_system_translator.contract_cli list -l contract_ledger.json

# Show human-readable contract
python -m assumption_to_system_translator.contract_cli show \
  --contract-id CONTRACT_20240115_143022 \
  -l contract_ledger.json

# Show contract by version
python -m assumption_to_system_translator.contract_cli show \
  --version "1.0.0" \
  -l contract_ledger.json

# Validate contract consistency
python -m assumption_to_system_translator.contract_cli validate \
  --contract-id CONTRACT_20240115_143022 \
  -l contract_ledger.json

# Export as JSON
python -m assumption_to_system_translator.contract_cli export \
  --contract-id CONTRACT_20240115_143022 \
  -l contract_ledger.json \
  -f json \
  -o contract.json

# Export as JSON Schema (strict validation)
python -m assumption_to_system_translator.contract_cli export \
  --contract-id CONTRACT_20240115_143022 \
  -l contract_ledger.json \
  -f schema \
  -o contract_schema.json

# Export as package specification
python -m assumption_to_system_translator.contract_cli export \
  --contract-id CONTRACT_20240115_143022 \
  -l contract_ledger.json \
  -f package \
  -o package_spec.md

# Export human-readable spec
python -m assumption_to_system_translator.contract_cli export \
  --contract-id CONTRACT_20240115_143022 \
  -l contract_ledger.json \
  -f spec \
  -o contract_spec.md

# Export all formats
python -m assumption_to_system_translator.contract_cli export \
  --contract-id CONTRACT_20240115_143022 \
  -l contract_ledger.json \
  -f all \
  -o ./contract_exports

# Compare two contract versions
python -m assumption_to_system_translator.contract_cli diff \
  --version1 "1.0.0" \
  --version2 "1.1.0" \
  -l contract_ledger.json
```

## 📋 Data Structures

### Assumption Structure (PROMPT 1)

Each assumption has:

```
Assumption ID: A1
Statement: Users will spend 2+ hours daily on the platform
Type: User Behavior | Technical | Business | Data | Legal | Operational
Clarity: Explicit | Implied
Why It Exists: Industry benchmarks show engagement at this level
What Breaks: If users only spend 20 minutes, ads won't generate revenue
Severity: Low | Medium | High | Existential
```

### Logic Structure (PROMPT 2)

Each logic object has:

```
Logic ID: L1
Description: User authentication flow
Inputs: [email, password, device_fingerprint]
Conditions: [email_format_valid, password_meets_requirements, not_rate_limited]
Decision Logic: IF all conditions true THEN authenticate ELSE reject
Outputs: [auth_token, user_session]
Failure Case: If rate limit exceeded, user is locked out
Fallback Strategy: Show CAPTCHA, temporary 5-minute lockout
Confidence Level: High
```

### Failure Taxonomy (PROMPT 3)

Each failure has:

```
Failure Case ID: F1
Originating Assumption: A1
Failure Class: Input Corruption | Logic Error | Data Integrity | Dependency | 
               Performance | Security | User Harm | Business/Legal | Unknown
Trigger Signal: What causes this failure
Detection Method: How we know it happened
Time to Detection: Immediate | Delayed | Silent
Blast Radius: [Local, System-Wide, External Users, Legal/Reputational]
Severity: Low | Medium | High | Critical | Existential
Is Acceptable: Yes | No
Immediate Action: What happens right now
Degraded Mode: How system continues operating
Escalation Condition: When to escalate to humans
Hard Stop Condition: When to completely stop system
Automatic Recovery: Can system self-heal?
Manual Recovery: What humans must do
Data Repair Required: Does data need fixing?
Logging Requirement: What to log
Retention Importance: How long to keep logs
```

### Degradation Strategy (PROMPT 4)

Each degradation strategy has:

```
Degradation ID: D1
Failure Case ID: F1
Failure Class: Data Integrity Corruption
Severity: Critical

Primary System Mode (Healthy):
- Allowed Capabilities: [Write to database, Read from cache, Process transactions]
- Disallowed Capabilities: [None]

Degraded Mode:
- Entry Condition: Database write latency > 5 seconds for 30 seconds
- Allowed Capabilities: [Read from cache, Display static content]
- Disabled Capabilities: [Write to database, Process new transactions]
- User-Facing Behavior: "We're in read-only mode. New submissions will be available soon."
- Data Handling Rules: Queue writes to message bus, no data loss
- Time Limit: 15 minutes

Fallback Priority: Degrade

Exit Criteria:
- Signals Required: [Database write latency < 1 second for 60 seconds, Queue depth < 100]
- Manual Approval Required: No
```

### Telemetry Domain (PROMPT 5)

Each telemetry domain has:

```
Telemetry ID: TEL001
Domain Name: Database Performance
Covers Failure IDs: [F1, F5, F12]

Signals:
- write_latency_ms (float, normal: 10-50, threshold: >5000) → Triggers F1
- connection_pool_exhaustion (boolean, threshold: true) → Triggers F5

Events to Log:
- database_connection_failed (trigger: connection timeout, severity: ERROR)
- query_timeout (trigger: query > 30s, severity: WARNING)

Metrics:
- avg_query_latency_ms (aggregation: P95, alert: >1000ms)
- failed_queries_per_minute (aggregation: Count, alert: >10)

Confidence Indicators:
- replication_lag_seconds (degrade when: >10, meaning: data staleness)

Retention Requirements:
- Query performance logs (90 days, audit: HIGH)
- Error events (365 days, audit: HIGH)
```

## 🎓 Use Cases

### For Founders
- **Scope cuts**: "Which assumptions can we drop to launch faster?"
- **Investor pitch**: "Here are our key risks and validation plan"
- **Team alignment**: "Everyone agrees on these assumptions"

### For Engineers
- **Architecture decisions**: "What if this assumption fails?"
- **Test planning**: "Which assumptions must be validated?"
- **Technical spec**: Assumptions → requirements

### For Investors
- **Due diligence**: "What unvalidated bets is this company making?"
- **Risk assessment**: "How many existential risks exist?"
- **Go/no-go decision**: "Can these assumptions be validated?"

## 🏗️ Architecture

**Stage 1: Assumption Extraction (PROMPT 1)**
```
assumption.py          → Core data model (Assumption class)
extractor.py           → Claude integration for extraction
ledger.py              → Storage and querying
exporter.py            → Multi-format export (JSON, Markdown, CSV)
cli.py                 → Command-line interface
```

**Stage 2: Logic Compilation (PROMPT 2)**
```
logic.py               → SystemLogic data model (Inputs/Conditions/Logic/Outputs/Failures)
compiler.py            → Claude integration for logic compilation
logic_ledger.py        → Storage and querying compiled logic
logic_exporter.py      → Multi-format export for engineers (JSON, YAML, Pseudocode, Tests)
logic_cli.py           → Command-line interface for compilation & deployment
```

**Stage 3: Failure Taxonomy (PROMPT 3)**
```
failure.py             → FailureTaxonomy data model (9 failure classes, detection, response)
classifier.py          → Claude integration for failure classification
failure_ledger.py      → Storage, querying, risk assessment
failure_exporter.py    → Incident response runbooks, telemetry specs, compliance docs
failure_cli.py         → Command-line interface for operations
```

**Stage 4: Degradation Design (PROMPT 4)**
```
degradation.py         → DegradationStrategy data model (survival postures, recovery criteria)
degradation_designer.py → Claude integration for degradation strategy design
degradation_ledger.py  → Storage, decision matrix, complexity analysis
degradation_exporter.py → Feature flags, operational playbooks, ADRs
degradation_cli.py     → Command-line interface for degradation management
```

**Supporting Files**
```
__init__.py            → Public API exports for all stages
requirements.txt       → anthropic, python-dotenv
```

## ⚠️ Quality Standards

### Assumption Extraction (PROMPT 1)

✅ 8-15+ assumptions extracted (for real products)
✅ At least one "Existential" or "High" severity
✅ Mix of Explicit and Implied assumptions
✅ Clear, testable statements (not vague)

🚫 If output is polite, reassuring, or avoids risk → **rerun with stricter instructions**

### Logic Compilation (PROMPT 2)

✅ Every assumption produces executable logic
✅ Inputs are specific, observable (not vague like "user intent")
✅ Conditions are boolean-testable (if X then Y)
✅ Failure cases are concrete, not generic
✅ Fallback strategies are actionable, not "notify admin"
✅ Confidence levels are realistic

🚫 If logic is unimplementable → marked for redesign before building

### Failure Taxonomy (PROMPT 3)

✅ Every failure has formal classification (9 classes)
✅ Detection methods are specific, not vague
✅ Time-to-detection is honest (many are "Silent")
✅ Blast radius includes external/legal impact
✅ Unacceptable failures are flagged for redesign
✅ Recovery strategies are concrete and testable
✅ Hard stop conditions prevent catastrophic harm

🚫 If failures are all "acceptable" → system not stress-tested enough
🚫 If detection is all "Immediate" → unrealistic, add monitoring gaps

### Degradation Design (PROMPT 4)

✅ Every Critical/Existential failure has degraded mode
✅ Degraded mode has fewer capabilities than primary mode
✅ User-facing behavior is specific and predictable
✅ Data handling rules are explicit
✅ Exit criteria have measurable signals
✅ Fallback priorities match severity
✅ Manual approval required for high-risk recoveries

🚫 If everything degrades to shutdown → not resilient enough
🚫 If degraded modes are "best effort" → too vague, redesign
🚫 If no time limits → indefinite degradation is suspect

### Telemetry Design (PROMPT 5)

✅ Every critical failure has at least one signal
✅ Signals have concrete thresholds (not "seems slow")
✅ Signal-to-noise ratio < 10 (avoid logging everything)
✅ Coverage analysis shows which failures are silent
✅ Alert rules map directly to failure modes
✅ Dashboards organized by domain (Inputs/Logic/Outputs/Performance/Safety)
✅ Retention requirements match audit/compliance needs

🚫 If all failures covered → unrealistic, acknowledge gaps
🚫 If signal-to-noise > 20 → logging explosion, refine signals
🚫 If no confidence indicators → can't trigger degradation
🚫 If retention = 7 days for everything → ignores legal/audit requirements

### System Contract (PROMPT 6)

✅ Contract compiles deterministically (no Claude interpretation)
✅ All IDs traceable: assumptions → logic → failures → degradation → telemetry → contract
✅ JSON Schema is STRICT: additionalProperties: false everywhere
✅ ID patterns enforced via regex (^A[0-9]+$, ^L[0-9]+$, ^F[0-9]+$, etc.)
✅ Enum constraints for all categorical fields (9 failure classes, severity levels, etc.)
✅ Package spec includes EXPLICIT NON-GOALS
✅ Contracts are immutable once compiled (changes require new version)
✅ Versioning follows semantic versioning (MAJOR.MINOR.PATCH)

🚫 If schema allows additionalProperties → not strict enough, violates "freeze" principle
🚫 If IDs not traceable → defeats contract purpose (no audit trail)
🚫 If non-goals missing → scope creep likely (contract becomes implementation)
🚫 If contract modifiable → defeats immutability (use versioning instead)

### CLI Workflow (PROMPT 7)

✅ Commands are predictable (same input → same output path)
✅ Exit codes are unambiguous (0 = success, 1-6 = specific errors)
✅ Validation runs before execution (fails fast on bad input)
✅ State tracking is accurate (can resume after failure)
✅ Artifacts are persistent (survives crashes)
✅ All commands are scriptable (no interactive prompts in batch mode)
✅ Error messages are actionable (not "something went wrong")

🚫 If exit code 0 when validation failed → violates contract
🚫 If silent failures (errors not reported) → unreliable
🚫 If commands require manual ledger edits → not self-contained
🚫 If state file out of sync with artifacts → corrupted state

## 🔄 Complete Workflow

### Stage 1: Assumption Extraction (PROMPT 1)
1. **Extract**: Paste messy idea → get structured assumptions
2. **Review**: Look for missing assumptions, challenge vague ones
3. **Refine**: Add feedback → Claude re-extracts refined list
4. **Validate**: Prioritize by severity
5. **Export**: Share assumptions with team

### Stage 2: Logic Compilation (PROMPT 2)
6. **Compile**: Convert each assumption to Inputs/Conditions/Logic/Outputs/Failures
7. **Validate**: Check logic is implementable and testable
8. **Identify**: Critical path (what to build first vs. validate first)
9. **Generate**: Tests, architecture spec, pseudocode
10. **Implement**: Engineers execute the compiled logic
11. **Monitor**: Track when assumptions break, trigger fallback strategies

### Stage 3: Failure Taxonomy (PROMPT 3)
12. **Classify**: Map each failure to 9 formal classes with detection methods
13. **Identify**: Unacceptable failures, silent failures, hard stops
14. **Generate**: Incident response runbooks for operations teams
15. **Specify**: Telemetry requirements (what to monitor and when)
16. **Document**: Risk assessment for compliance/stakeholders
17. **Deploy**: Implement monitoring, runbooks, and recovery procedures
18. **Test**: Chaos engineering to validate failure detection and recovery

### Stage 4: Degradation Design (PROMPT 4)
19. **Design**: Create survival postures for each critical/unacceptable failure
20. **Define**: Primary mode vs degraded mode capabilities
21. **Specify**: Fallback priorities (Degrade/Freeze/Rollback/Shut Down)
22. **Document**: Feature flags for each degraded capability
23. **Generate**: Operational playbook for degradation management
24. **Create**: Architecture decision records for stakeholders
25. **Implement**: Feature flags, circuit breakers, and degradation logic
26. **Validate**: Chaos tests to ensure graceful degradation

### Stage 5: Telemetry & Observability Design (PROMPT 5)
27. **Design**: Create telemetry domains covering all failure modes
28. **Define**: Signals (with thresholds), Events (with severity), Metrics (with alerts)
29. **Analyze**: Coverage analysis—which failures have telemetry vs silent
30. **Generate**: Alert rules specification for monitoring system
31. **Create**: Dashboard specification organized by domain
32. **Document**: Logging specification with retention requirements
33. **Implement**: Instrumentation, metrics collection, alert rules
34. **Validate**: Trigger each failure mode and verify telemetry fires correctly

### Stage 6: System Contract & JSON Schema (PROMPT 6)
35. **Compile**: Deterministically transform all PROMPT 1-5 outputs into canonical contract
36. **Validate**: Check ID consistency across all sections (assumptions in logic exist, etc.)
37. **Generate**: Strict JSON Schema with regex patterns, enum constraints, no additional properties
38. **Document**: Package specification with explicit non-goals and integration surfaces
39. **Version**: Add to ledger as immutable contract (semantic versioning)
40. **Export**: json/spec/schema/package formats for different consumers
41. **Integrate**: Use in CI/CD validation, operations playbooks, legal review, LLM tools
42. **Audit**: Contracts provide immutable trail of what was committed to when

### Stage 7: CLI Workflow & Automation (PROMPT 7)
43. **Initialize**: Create project directory structure with `ast init`
44. **Execute**: Run full pipeline with `ast run` (or step-by-step with individual commands)
45. **Track**: Monitor progress with `ast status` (shows completed stages, artifacts)
46. **Validate**: Enforce quality with `ast validate --stage contract`
47. **Export**: Generate deliverables with `ast export --format all`
48. **Automate**: Integrate into CI/CD pipelines (exit codes, scriptable)
49. **Resume**: Continue after failure using state tracking
50. **Iterate**: Reset and refine with `ast reset --confirm`

**Result**: Fully automated, runnable, integratable infrastructure. AST goes from "framework in docs" to "tool in production."

## 🤝 Integration

### With Product Development
- Use assumptions to define MVP scope
- Track validation of each assumption over time
- Adjust product strategy when assumptions break

### With Engineering
- Convert assumptions to test cases
- Architecture decisions based on assumption dependencies
- Failure handling for high-risk assumptions
- **System contracts**: CI/CD validation against canonical spec

### With Investor Relations
- Due diligence materials
- Risk communication
- Validation roadmap

### With Compliance & Legal
- **System contracts**: Immutable audit trail of what system was designed to do
- **Failure policies**: Evidence of risk awareness and mitigation
- **Package specs**: Drop-in documentation for regulatory review

### With Operations
- **Degradation playbooks**: How to manage failures professionally
- **Telemetry dashboards**: What to monitor and when to escalate
- **System contracts**: Source of truth for incident response

### With Automated Systems (LLMs, CI/CD, Monitoring)
- **JSON Schema**: Machine validation of system conformance
- **CLI tools**: Integration into build pipelines
- **API contracts**: LLM chains can query contract for system behavior

## 📊 Example Output

### Critical Assumption
```markdown
🔴 [A2] Existential Risk
"Designers in developing countries will prefer this platform over local alternatives"

Why: Revenue model depends on global supply of designers willing to work on our platform
What Breaks: If designers use competitors instead, supply-side network effects fail
```

### Business Assumption
```markdown
🟠 [A5] High Risk
"We can sustain 15% commission globally without losing competitiveness"

Why: Stripe + payment processor costs are ~5%, leaving margin for operations
What Breaks: If developers demand <10% commission, we can't operate profitably
```

## 🛠️ API Reference

### Stage 1: Assumption Extraction

**AssumptionExtractor**
```python
extractor = AssumptionExtractor(model="claude-3-5-sonnet-20241022")
assumptions = extractor.extract(messy_input)
refined = extractor.refine(feedback)
quality = extractor.validate_quality(assumptions)
```

**AssumptionLedger**
```python
ledger = AssumptionLedger(Path("ledger.json"))
ledger.add_assumptions(assumptions)
ledger.get_critical()  # High + Existential
ledger.get_by_severity("High")
ledger.get_implied()   # Requires validation
ledger.save()
ledger.summary()
```

**AssumptionExporter**
```python
json_str = AssumptionExporter.to_json(assumptions)
md_str = AssumptionExporter.to_markdown(assumptions, title="My Ledger")
csv_str = AssumptionExporter.to_csv(assumptions)

AssumptionExporter.save_json(assumptions, Path("out.json"))
paths = AssumptionExporter.export_ledger(ledger, Path("exports"))
```

### Stage 2: Logic Compilation

**LogicCompiler**
```python
compiler = LogicCompiler(model="claude-3-5-sonnet-20241022")
logic = compiler.compile(assumptions)  # List[SystemLogic]
logic = compiler.compile_assumption(single_assumption)
validation = compiler.validate_logic(logic_obj)
test_spec = logic_obj.get_test_spec()
```

**LogicLedger**
```python
logic_ledger = LogicLedger(Path("logic.json"))
logic_ledger.add_logic_batch(logic_objects)
logic_ledger.get_implementable()  # Ready to build
logic_ledger.get_unimplementable()  # Needs redesign
logic_ledger.get_critical_path()  # What to build first
logic_ledger.get_risk_path()  # What to validate first
logic_ledger.implementation_status()  # Phased plan
logic_ledger.save()
logic_ledger.summary()
```

**LogicExporter**
```python
LogicExporter.to_json(logic_objects)
LogicExporter.to_yaml_structure(logic_objects)
LogicExporter.to_pseudocode(logic_objects)
LogicExporter.to_csv(logic_objects)

LogicExporter.export_ledger(logic_ledger, Path("exports"))  # All formats
```

**TestGenerator**
```python
python_tests = TestGenerator.generate_python_tests(logic_objects)
test_matrix = TestGenerator.generate_test_matrix(logic_objects)

TestGenerator.save_python_tests(logic_objects, Path("test_logic.py"))
```

**ArchitectureDocument**
```python
arch_spec = ArchitectureDocument.generate_architecture_spec(logic_ledger)
ArchitectureDocument.save_architecture_spec(logic_ledger, Path("arch.md"))
```

## 📝 Notes

**Assumption Extraction (PROMPT 1):**
- Claude Opus recommended (best for adversarial reasoning)
- Claude Sonnet 4.5 acceptable
- Do NOT use Haiku (too shallow)

**Logic Compilation (PROMPT 2):**
- Claude Sonnet 4.5 ideal (structured + precise)
- GPT-4.1 acceptable
- Claude Opus not required (this is compilation, not debate)
- Do NOT use Haiku

**Environment:**
- Requires `ANTHROPIC_API_KEY` environment variable
- Both stages use Claude API

## 📄 License

See LICENSE file.

## 🤝 Contributing

This module is part of the Stack Template framework. For improvements or extensions, see the parent project documentation.
