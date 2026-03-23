# 🎼 INTENT-PLAN-EXECUTE ORCHESTRATOR
## Production Deployment & Security Guide

**Version:** 1.0.0  
**Date:** 2026-01-04  
**Status:** ✅ PRODUCTION READY  
**Security Classification:** 🔴 CRITICAL INFRASTRUCTURE

---

## 📋 EXECUTIVE SUMMARY

The **IntentPlanExecuteOrchestrator** is the **control plane** for all Blender agent activity in MaySkull. It implements a strict separation between LLM planning and deterministic execution, treating Blender as a compiler and modules as build steps.

### Core Design Principles

**1. LLMs Plan, Systems Execute**
- LLMs interpret intent and generate plans
- Orchestrator validates and executes deterministically
- No direct LLM → Blender execution path

**2. Blender is a Compiler**
- Intent = source code
- Modules = build steps  
- Assets = compiled output
- Failures = build failures

**3. Determinism by Default**
- Same input → same output (always)
- Reproducible builds
- Cacheable results
- Full audit trails

**4. No Implicit Execution**
- Mandatory dry-run before execution
- Explicit validation of all preconditions
- No side effects until validation passes
- Structured failure handling

---

## 🏗️ ARCHITECTURE OVERVIEW

### Control Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                          LLM LAYER                              │
│  Role: Intent interpretation & plan generation                  │
│  Input: Natural language                                        │
│  Output: Structured intent JSON                                 │
└─────────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│              ORCHESTRATOR (THIS MODULE)                         │
│  Phase 1: Intent Parsing                                        │
│  Phase 2: DAG Planning                                          │
│  Phase 3: Dry-Run Validation (MANDATORY)                        │
│  Phase 4: Deterministic Execution                               │
│  Phase 5: Failure Handling & Recovery                           │
│  Phase 6: Post-Execution Audit                                  │
└─────────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                   EXECUTION LAYER                               │
│  • ExternalMeshIngestModule (security perimeter)                │
│  • AssetQALintModule (validation)                               │
│  • GameEngineValidationAgent (export validation)                │
│  • PixelSynthCaptureModule (rendering)                          │
│  • [All other Blender modules]                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Data Flow

```
Natural Language Intent
    ↓
ParsedIntent (JSON)
    ↓
ExecutionPlan (DAG)
    ↓
DryRunReport (validation results)
    ↓
[EXECUTION GATE: Pass/Fail]
    ↓ (only if dry-run passed)
ExecutionReport (per-node results)
    ↓
AuditReport (complete trace)
```

---

## 📐 PHASE 1: INTENT PARSING

### Purpose

Convert natural language or structured commands into machine-readable `ParsedIntent` objects.

### Strategy

**A) Natural Language Processing**

```python
from blender_agent.orchestrator import IntentPlanExecuteOrchestrator

orchestrator = IntentPlanExecuteOrchestrator()

# Natural language input
result = orchestrator.orchestrate(
    raw_intent="Create pixel sprites for hero character"
)

# Parsed to:
# ParsedIntent(
#     action=ActionType.GENERATE_SPRITES,
#     target_pipeline=PipelineType.PIXEL,
#     entities=["hero", "character"],
#     constraints=[
#         IntentConstraint(type=STYLE, key="style", value="pixel"),
#         IntentConstraint(type=ENGINE, key="engine", value="gamemaker")
#     ],
#     modules_required=[
#         "ExternalMeshIngestModule",
#         "PixelSynthCaptureModule",
#         "GameEngineValidationAgent"
#     ],
#     confidence=0.90
# )
```

**B) Structured JSON Input**

```python
intent_json = {
    "action": "generate_sprites",
    "target_pipeline": "pixel",
    "entities": ["hero_character"],
    "constraints": {
        "poly_budget": 5000,
        "style": "pixel",
        "engine": "gamemaker",
        "angles": 8
    },
    "input_files": ["character.glb"],
    "execution_strategy": "deterministic"
}

result = orchestrator.orchestrate(json.dumps(intent_json))
```

**C) Hybrid Commands**

```python
# Natural language with structured constraints
result = orchestrator.orchestrate(
    "Create sprites for hero",
    runtime_budget=300,  # seconds
    memory_budget=2048   # MB
)
```

### Entity Extraction

The parser identifies:
- **Assets:** "character", "weapon", "environment"
- **Proper nouns:** "MedievalSword", "ElvenBow"
- **Quoted strings:** "hero_character.glb"
- **Pipeline indicators:** "pixel", "game", "ml"

### Constraint Resolution

When constraints conflict:
```python
# Input: "Create high poly pixel sprites"
# Conflict: "high poly" vs "pixel" (low poly)

# Resolution:
# 1. Detect conflict
parsed_intent.ambiguities = [
    "Conflicting poly budget: 'high poly' vs 'pixel' (low poly typical)"
]

# 2. Use domain knowledge to resolve
parsed_intent.constraints = [
    IntentConstraint(POLY_BUDGET, "poly_budget", 5000)  # Pixel default
]
parsed_intent.confidence = 0.75  # Reduced due to ambiguity
```

### Module Selection

Based on action + pipeline:

| Action | Pipeline | Modules |
|--------|----------|---------|
| generate_sprites | pixel | ExternalMeshIngest → PixelSynth → GameEngineValidation |
| validate_asset | game | ExternalMeshIngest → AssetQALint → GameEngineValidation |
| ingest_mesh | generic | ExternalMeshIngest only |
| batch_process | ml | ExternalMeshIngest → (parallel) → Dataset export |

---

## 🗂️ PHASE 2: DAG PLANNING

### DAG Construction

Converts `ParsedIntent` into a directed acyclic graph of execution steps.

**Example: Pixel Sprite Generation**

```
┌────────────────────────────────────┐
│  Node 1: ExternalMeshIngestModule  │
│  Input: character.glb              │
│  Output: sanitized_object          │
│  Estimated: 5.0s, 150MB            │
└────────────────────────────────────┘
              ↓
┌────────────────────────────────────┐
│  Node 2: AssetQALintModule         │
│  Input: sanitized_object           │
│  Output: qa_report                 │
│  Estimated: 2.0s, 50MB             │
└────────────────────────────────────┘
              ↓
┌────────────────────────────────────┐
│  Node 3: PixelSynthCaptureModule   │
│  Input: sanitized_object           │
│  Output: sprite_sheet              │
│  Estimated: 30.0s, 800MB           │
└────────────────────────────────────┘
              ↓
┌────────────────────────────────────┐
│  Node 4: GameEngineValidationAgent │
│  Input: sprite_sheet               │
│  Output: validation_report         │
│  Estimated: 3.0s, 100MB            │
└────────────────────────────────────┘

Total Estimated: 40s, 800MB peak
```

### DAG Node Schema

```python
@dataclass
class DAGNode:
    node_id: str                    # Unique identifier
    module_name: str                # Module to execute
    
    # Data flow
    inputs: Dict[str, Any]          # Input parameters
    outputs: List[str]              # Output names to register
    
    # Validation
    preconditions: List[str]        # Must be true before execution
    postconditions: List[str]       # Must be true after execution
    
    # Resources
    estimated_runtime_seconds: float
    estimated_memory_mb: int
    timeout_seconds: int = 300      # Max allowed time
    
    # Failure policy
    allow_failure: bool = False     # Can downstream continue?
    retry_count: int = 0            # Auto-retry attempts
    
    # Metadata
    description: str = ""
    tags: List[str] = field(default_factory=list)
```

### Dependency Resolution

**Data Flow Validation:**
```python
# Node A outputs "sanitized_object"
node_a.outputs = ["sanitized_object"]

# Node B requires "sanitized_object" as input
node_b.inputs = {"object_name": "sanitized_object"}

# Validator checks:
# 1. Output exists
# 2. Type compatibility (if typed)
# 3. No circular dependencies
```

**Topological Sorting:**
```python
# Use Kahn's algorithm to order nodes
# Ensures dependencies execute before dependents

plan = dag_planner.plan(parsed_intent)
execution_order = plan.topological_order
# → [node_1, node_2, node_3, node_4]
```

### Resource Estimation

```python
ExecutionPlan(
    nodes=[...],
    edges=[...],
    estimated_total_runtime_seconds=40.0,
    estimated_peak_memory_mb=800,
    estimated_disk_usage_mb=2000,
    parallelizable_nodes=[],  # For future optimization
)
```

---

## ✅ PHASE 3: DRY-RUN VALIDATION

### Purpose

**MANDATORY** validation before any Blender execution.

### Validation Checks

**A) Module Availability**
```python
# Check that all required modules exist and are loaded
for node in plan.nodes:
    module = module_registry.get(node.module_name)
    if not module:
        dry_run_report.blocking_issues.append(
            f"Module not found: {node.module_name}"
        )
```

**B) Input File Existence**
```python
# Verify all input files exist
for node in plan.nodes:
    for input_key, input_value in node.inputs.items():
        if input_key == "file_path":
            if not Path(input_value).exists():
                dry_run_report.blocking_issues.append(
                    f"Input file not found: {input_value}"
                )
```

**C) Schema Validation**
```python
# Check input/output types match module expectations
module = module_registry.get(node.module_name)
expected_inputs = module.get_input_schema()

for key, value in node.inputs.items():
    if key not in expected_inputs:
        dry_run_report.warnings.append(
            f"Unexpected input: {key}"
        )
```

**D) Resource Budget Compliance**
```python
# Check estimated resources vs budgets
if plan.estimated_total_runtime_seconds > runtime_budget:
    dry_run_report.blocking_issues.append(
        f"Estimated runtime {plan.estimated_total_runtime_seconds}s "
        f"exceeds budget {runtime_budget}s"
    )

if plan.estimated_peak_memory_mb > memory_budget:
    dry_run_report.blocking_issues.append(
        f"Estimated memory {plan.estimated_peak_memory_mb}MB "
        f"exceeds budget {memory_budget}MB"
    )
```

**E) Policy Enforcement**
```python
# Organizational policies
if "production" in tags:
    if strictness_level < StrictnessLevel.HIGH:
        dry_run_report.policy_violations.append(
            "Production assets require HIGH strictness"
        )
```

### Dry-Run Report Schema

```python
@dataclass
class DryRunReport:
    execution_plan_id: str
    timestamp: str
    
    # Validation results
    passed: bool
    blocking_issues: List[str]
    warnings: List[str]
    policy_violations: List[str]
    
    # Resource estimates
    estimated_runtime_seconds: float
    estimated_memory_mb: int
    estimated_cost: Optional[float]  # For cloud execution
    
    # Recommendations
    optimization_suggestions: List[str]
    alternative_plans: List[str]
```

### Execution Gate

```python
if not dry_run_report.passed:
    print("❌ Dry-run FAILED. Execution blocked.")
    print(f"Blocking issues: {len(dry_run_report.blocking_issues)}")
    for issue in dry_run_report.blocking_issues:
        print(f"  - {issue}")
    
    return {
        "success": False,
        "dry_run_report": dry_run_report,
        "execution_report": None,  # Not executed
    }
```

---

## ⚙️ PHASE 4: DETERMINISTIC EXECUTION

### Execution Context

**Isolated State Management:**
```python
class ExecutionContext:
    """
    Isolated execution environment.
    
    Maintains:
    - Asset registry (outputs from nodes)
    - Checkpoint states
    - Execution timeline
    - Resource tracking
    """
    
    def __init__(self, execution_id: str, working_directory: str):
        self.execution_id = execution_id
        self.asset_registry: Dict[str, Any] = {}
        self.checkpoints: Dict[str, str] = {}
        self.timeline: List[NodeExecutionResult] = []
        self.determinism_mode = True
```

**Asset Registry:**
```python
# Node outputs are registered by name
context.register_output("sanitized_object", "Cube_Sanitized")
context.register_output("sprite_sheet", "/tmp/sprites/hero_8dir.png")

# Downstream nodes retrieve by name
obj_name = context.get_output("sanitized_object")
```

### Checkpointing

**After Each Successful Node:**
```python
def execute_node(node: DAGNode, context: ExecutionContext):
    try:
        # Execute module
        result = module.execute(node.inputs)
        
        # Register outputs
        for output_name, output_value in result.outputs.items():
            context.register_output(output_name, output_value)
        
        # Save checkpoint
        checkpoint_path = context.save_checkpoint(node.node_id)
        
        return NodeExecutionResult(
            node_id=node.node_id,
            status=NodeStatus.SUCCESS,
            checkpoint_path=checkpoint_path
        )
    
    except Exception as e:
        return NodeExecutionResult(
            node_id=node.node_id,
            status=NodeStatus.FAILED,
            error_message=str(e)
        )
```

### State Isolation

**No Shared State Between Nodes:**
```python
# Each node receives only explicitly declared inputs
node_inputs = {}
for input_key, input_source in node.inputs.items():
    if isinstance(input_source, str) and input_source in context.asset_registry:
        # Retrieve from registry
        node_inputs[input_key] = context.get_output(input_source)
    else:
        # Use literal value
        node_inputs[input_key] = input_source

# Execute with isolated inputs
result = module.execute(node_inputs)
```

### Timeout Enforcement

```python
import signal

def execute_with_timeout(node: DAGNode, timeout: int):
    def timeout_handler(signum, frame):
        raise TimeoutError(f"Node {node.node_id} exceeded timeout {timeout}s")
    
    # Set alarm
    signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(timeout)
    
    try:
        result = module.execute(node.inputs)
        signal.alarm(0)  # Cancel alarm
        return result
    except TimeoutError as e:
        return NodeExecutionResult(
            status=NodeStatus.FAILED,
            failure_type=FailureType.TIMEOUT,
            error_message=str(e)
        )
```

### Execution Report Schema

```python
@dataclass
class ExecutionReport:
    execution_id: str
    execution_plan_id: str
    start_time: datetime
    end_time: datetime
    
    # Overall status
    status: ExecutionStatus  # COMPLETED | FAILED | ROLLED_BACK
    
    # Per-node results
    node_results: List[NodeExecutionResult]
    
    # Resource usage
    total_runtime_seconds: float
    peak_memory_mb: int
    
    # Outputs
    final_outputs: Dict[str, Any]
    output_fingerprints: Dict[str, str]  # SHA256 hashes
    
    # Failure info (if failed)
    failure_diagnostic: Optional[FailureDiagnostic]
```

---

## 🚨 PHASE 5: FAILURE HANDLING & RECOVERY

### Failure Detection

**Node-Level Failures:**
```python
@dataclass
class NodeExecutionResult:
    node_id: str
    status: NodeStatus
    error_message: Optional[str] = None
    failure_type: Optional[FailureType] = None
    stack_trace: Optional[str] = None
```

**Failure Types:**
- `PRECONDITION_FAILURE` — Input validation failed
- `EXECUTION_FAILURE` — Module raised exception
- `VALIDATION_FAILURE` — Output validation failed
- `POLICY_VIOLATION` — Organizational policy blocked
- `TIMEOUT` — Execution time limit exceeded
- `OUT_OF_MEMORY` — Memory limit exceeded

### Abort Strategy

**When a node fails:**

```python
if node_result.status == NodeStatus.FAILED:
    if not node.allow_failure:
        # ABORT: Stop execution, mark downstream as SKIPPED
        for downstream_node in get_downstream_nodes(node):
            results[downstream_node.id] = NodeExecutionResult(
                node_id=downstream_node.id,
                status=NodeStatus.SKIPPED,
                error_message=f"Upstream failure: {node.node_id}"
            )
        
        # Generate failure diagnostic
        diagnostic = FailureDiagnostic(
            failed_node_id=node.node_id,
            failure_type=node_result.failure_type,
            root_cause=node_result.error_message,
            affected_nodes=[n.id for n in get_downstream_nodes(node)],
            remediation_steps=[
                "Check input file exists and is valid",
                "Verify module configuration",
                "Review logs for details"
            ]
        )
        
        return ExecutionReport(
            status=ExecutionStatus.FAILED,
            failure_diagnostic=diagnostic
        )
```

### Rollback

**Undo Partial Changes:**
```python
def rollback_execution(context: ExecutionContext, last_successful_node: str):
    """
    Roll back to last successful checkpoint.
    
    Actions:
    - Delete temporary files created after checkpoint
    - Restore Blender scene state (if applicable)
    - Clear asset registry entries
    - Mark execution as ROLLED_BACK
    """
    checkpoint_path = context.checkpoints.get(last_successful_node)
    if checkpoint_path:
        context.load_checkpoint(last_successful_node)
        
        # Clean up outputs from failed/skipped nodes
        for node_id in context.asset_registry.keys():
            if node_id not in context.checkpoints:
                del context.asset_registry[node_id]
    
    return ExecutionReport(
        status=ExecutionStatus.ROLLED_BACK,
        last_successful_checkpoint=checkpoint_path
    )
```

### Retry Logic

**Automatic Retry for Transient Failures:**
```python
@dataclass
class DAGNode:
    retry_count: int = 0
    retry_on_failure_types: List[FailureType] = field(default_factory=lambda: [
        FailureType.TIMEOUT,
        FailureType.OUT_OF_MEMORY
    ])

def execute_with_retry(node: DAGNode, context: ExecutionContext):
    for attempt in range(node.retry_count + 1):
        result = execute_node(node, context)
        
        if result.status == NodeStatus.SUCCESS:
            return result
        
        if result.failure_type not in node.retry_on_failure_types:
            return result  # Don't retry non-transient failures
        
        print(f"Retrying {node.node_id} (attempt {attempt+1}/{node.retry_count+1})")
    
    return result  # All retries exhausted
```

### Failure Diagnostics

```python
@dataclass
class FailureDiagnostic:
    failed_node_id: str
    failure_type: FailureType
    root_cause: str
    stack_trace: Optional[str]
    
    # Impact analysis
    affected_nodes: List[str]
    outputs_lost: List[str]
    
    # Remediation
    remediation_steps: List[str]
    suggested_fixes: List[str]
    
    # Context
    node_inputs: Dict[str, Any]
    node_outputs: Dict[str, Any]
    execution_log: str
```

---

## 📊 PHASE 6: POST-EXECUTION AUDIT

### Audit Report Generation

**Complete Execution Trace:**
```python
@dataclass
class AuditReport:
    execution_id: str
    timestamp: str
    
    # Input
    raw_intent: str
    parsed_intent: ParsedIntent
    execution_plan: ExecutionPlan
    
    # Execution
    dry_run_report: DryRunReport
    execution_report: ExecutionReport
    
    # Timeline
    timeline: List[NodeExecutionResult]
    total_runtime_seconds: float
    
    # Outputs
    final_outputs: Dict[str, Any]
    asset_lineage: List[AssetLineage]
    output_fingerprints: Dict[str, str]
    
    # Determinism
    determinism_verified: bool
    reproducibility_hash: str
```

### Asset Lineage Tracking

```python
@dataclass
class AssetLineage:
    output_name: str
    output_path: str
    output_fingerprint: str  # SHA256
    
    # Provenance
    created_by_node: str
    created_from_inputs: List[str]
    creation_timestamp: str
    
    # Validation
    validation_reports: List[str]
    trust_classification: Optional[str]  # From ExternalMeshIngest
```

### Determinism Verification

**Reproducibility Hash:**
```python
def compute_reproducibility_hash(audit_report: AuditReport) -> str:
    """
    Generate hash for determinism verification.
    
    Hash includes:
    - Parsed intent (normalized)
    - Execution plan DAG structure
    - Module versions
    - Input file fingerprints
    - Output file fingerprints
    """
    hash_input = []
    
    # Intent
    hash_input.append(json.dumps(audit_report.parsed_intent.to_dict(), sort_keys=True))
    
    # Plan
    for node in audit_report.execution_plan.nodes:
        hash_input.append(f"{node.node_id}:{node.module_name}")
    
    # Outputs
    for name, fingerprint in audit_report.output_fingerprints.items():
        hash_input.append(f"{name}:{fingerprint}")
    
    combined = "|".join(hash_input)
    return hashlib.sha256(combined.encode()).hexdigest()
```

### CI/CD Integration

**Machine-Readable Output:**
```bash
# Execute orchestrator in CI pipeline
python orchestrator_cli.py \
  --intent "Create pixel sprites for hero" \
  --input-file character.glb \
  --output-dir ./build/sprites \
  --dry-run-only false \
  --json-output ./audit_report.json

# Check exit code
if [ $? -ne 0 ]; then
  echo "Orchestration FAILED"
  cat audit_report.json | jq '.failure_diagnostic'
  exit 1
fi

# Verify outputs
cat audit_report.json | jq '.output_fingerprints'
```

---

## 📋 JSON INPUT/OUTPUT SCHEMAS

### Input Schema (OrchestrationRequest)

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "OrchestrationRequest",
  "type": "object",
  "required": ["raw_intent"],
  "properties": {
    "raw_intent": {
      "type": "string",
      "description": "Natural language or structured JSON intent"
    },
    "target_engines": {
      "type": "array",
      "items": {
        "type": "string",
        "enum": ["blender", "unity", "unreal", "godot", "gamemaker"]
      }
    },
    "target_pipelines": {
      "type": "array",
      "items": {
        "type": "string",
        "enum": ["pixel", "game", "ml", "cinematic", "generic"]
      }
    },
    "strictness_level": {
      "type": "string",
      "enum": ["low", "medium", "high", "critical"]
    },
    "max_runtime_budget": {
      "type": "integer",
      "minimum": 1,
      "description": "Max runtime in seconds"
    },
    "max_memory_budget": {
      "type": "integer",
      "minimum": 128,
      "description": "Max memory in MB"
    },
    "allowed_modules": {
      "type": "array",
      "items": {"type": "string"},
      "description": "Whitelist of modules"
    },
    "determinism_mode": {
      "type": "boolean",
      "default": true
    },
    "dry_run_only": {
      "type": "boolean",
      "default": false
    },
    "input_files": {
      "type": "array",
      "items": {"type": "string"}
    },
    "output_directory": {
      "type": "string"
    }
  }
}
```

### Output Schema (AuditReport)

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "AuditReport",
  "type": "object",
  "required": ["execution_id", "status", "timestamp"],
  "properties": {
    "execution_id": {
      "type": "string",
      "format": "uuid"
    },
    "timestamp": {
      "type": "string",
      "format": "date-time"
    },
    "status": {
      "type": "string",
      "enum": ["completed", "failed", "rolled_back", "dry_run_passed", "dry_run_failed"]
    },
    "raw_intent": {
      "type": "string"
    },
    "parsed_intent": {
      "type": "object",
      "properties": {
        "action": {"type": "string"},
        "target_pipeline": {"type": "string"},
        "entities": {"type": "array", "items": {"type": "string"}},
        "confidence": {"type": "number", "minimum": 0, "maximum": 1}
      }
    },
    "execution_plan": {
      "type": "object",
      "properties": {
        "nodes": {"type": "array"},
        "edges": {"type": "array"},
        "estimated_runtime_seconds": {"type": "number"},
        "estimated_memory_mb": {"type": "integer"}
      }
    },
    "dry_run_report": {
      "type": "object",
      "properties": {
        "passed": {"type": "boolean"},
        "blocking_issues": {"type": "array"},
        "warnings": {"type": "array"}
      }
    },
    "execution_report": {
      "type": "object",
      "properties": {
        "node_results": {"type": "array"},
        "total_runtime_seconds": {"type": "number"},
        "peak_memory_mb": {"type": "integer"}
      }
    },
    "final_outputs": {
      "type": "object",
      "additionalProperties": true
    },
    "output_fingerprints": {
      "type": "object",
      "additionalProperties": {"type": "string"}
    },
    "failure_diagnostic": {
      "type": "object",
      "properties": {
        "failed_node_id": {"type": "string"},
        "failure_type": {"type": "string"},
        "root_cause": {"type": "string"},
        "remediation_steps": {"type": "array"}
      }
    },
    "determinism_verified": {
      "type": "boolean"
    },
    "reproducibility_hash": {
      "type": "string"
    }
  }
}
```

---

## 🔧 EXAMPLE EXECUTION PLANS

### Example 1: Pixel Sprite Generation

**Intent:**
```
"Create 8-directional pixel sprites for hero character"
```

**Parsed Intent:**
```json
{
  "action": "generate_sprites",
  "target_pipeline": "pixel",
  "entities": ["hero", "character"],
  "constraints": {
    "angles": 8,
    "style": "pixel",
    "engine": "gamemaker"
  },
  "modules_required": [
    "ExternalMeshIngestModule",
    "PixelSynthCaptureModule",
    "GameEngineValidationAgent"
  ]
}
```

**Execution Plan (DAG):**
```json
{
  "nodes": [
    {
      "node_id": "node_1",
      "module_name": "ExternalMeshIngestModule",
      "inputs": {
        "file_path": "hero_character.glb",
        "target_pipeline": "pixel",
        "strictness": "critical",
        "poly_budget": 5000
      },
      "outputs": ["sanitized_object"],
      "estimated_runtime_seconds": 5.0,
      "estimated_memory_mb": 150
    },
    {
      "node_id": "node_2",
      "module_name": "PixelSynthCaptureModule",
      "inputs": {
        "object_name": "sanitized_object",
        "angles": 8,
        "resolution": 64,
        "style": "pixel"
      },
      "outputs": ["sprite_sheet"],
      "estimated_runtime_seconds": 30.0,
      "estimated_memory_mb": 800
    },
    {
      "node_id": "node_3",
      "module_name": "GameEngineValidationAgent",
      "inputs": {
        "sprite_sheet": "sprite_sheet",
        "target_engine": "gamemaker"
      },
      "outputs": ["validation_report"],
      "estimated_runtime_seconds": 3.0,
      "estimated_memory_mb": 100
    }
  ],
  "edges": [
    {"from": "node_1", "to": "node_2"},
    {"from": "node_2", "to": "node_3"}
  ],
  "estimated_total_runtime_seconds": 38.0,
  "estimated_peak_memory_mb": 800
}
```

### Example 2: Asset Validation Pipeline

**Intent:**
```
"Validate game asset for Unity export"
```

**Execution Plan (DAG):**
```json
{
  "nodes": [
    {
      "node_id": "node_1",
      "module_name": "ExternalMeshIngestModule",
      "inputs": {
        "file_path": "game_prop.fbx",
        "target_pipeline": "game",
        "strictness": "high"
      },
      "outputs": ["sanitized_object"]
    },
    {
      "node_id": "node_2",
      "module_name": "AssetQALintModule",
      "inputs": {
        "object_name": "sanitized_object",
        "profile": "GAME_ASSET"
      },
      "outputs": ["qa_report"]
    },
    {
      "node_id": "node_3",
      "module_name": "GameEngineValidationAgent",
      "inputs": {
        "object_name": "sanitized_object",
        "target_engine": "unity"
      },
      "outputs": ["validation_report", "export_ready"]
    }
  ]
}
```

### Example 3: Batch ML Dataset Generation

**Intent:**
```
"Batch process 100 scans for ML training dataset"
```

**Execution Plan (Parallelizable):**
```json
{
  "nodes": [
    {
      "node_id": "node_1_parallel",
      "module_name": "ExternalMeshIngestModule",
      "inputs": {
        "file_paths": ["scan_001.obj", "scan_002.obj", "...", "scan_100.obj"],
        "target_pipeline": "ml",
        "strictness": "low",
        "batch_mode": true
      },
      "outputs": ["sanitized_objects"],
      "parallel": true,
      "worker_count": 8
    },
    {
      "node_id": "node_2",
      "module_name": "MLDatasetExportModule",
      "inputs": {
        "objects": "sanitized_objects",
        "output_format": "hdf5"
      },
      "outputs": ["dataset_file"]
    }
  ],
  "estimated_total_runtime_seconds": 300.0,
  "parallelizable_nodes": ["node_1_parallel"]
}
```

---

## 🔌 EXTENSION HOOKS

### H1: CI/CD Integration

**GitHub Actions Workflow:**
```yaml
name: Blender Asset Pipeline

on: [push, pull_request]

jobs:
  validate-assets:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Setup Blender
        run: |
          sudo apt-get install blender
      
      - name: Run Orchestrator
        run: |
          python orchestrator_cli.py \
            --intent-file intents.json \
            --dry-run-only false \
            --json-output results.json
      
      - name: Check Results
        run: |
          STATUS=$(jq -r '.status' results.json)
          if [ "$STATUS" != "completed" ]; then
            echo "Pipeline FAILED"
            jq '.failure_diagnostic' results.json
            exit 1
          fi
      
      - name: Upload Artifacts
        uses: actions/upload-artifact@v2
        with:
          name: generated-assets
          path: build/
```

### H2: Dataset Generation Pipeline

**ML Training Dataset Automation:**
```python
from blender_agent.orchestrator import IntentPlanExecuteOrchestrator

def generate_training_dataset(raw_scans_dir: str, output_dir: str):
    """
    Automated ML dataset generation from raw 3D scans.
    """
    orchestrator = IntentPlanExecuteOrchestrator()
    
    # Find all scan files
    scan_files = list(Path(raw_scans_dir).glob("*.obj"))
    
    # Batch intent
    intent = {
        "action": "batch_process",
        "target_pipeline": "ml",
        "input_files": [str(f) for f in scan_files],
        "constraints": {
            "poly_budget": 100000,
            "strictness": "low",
            "normalize_scale": True
        },
        "output_directory": output_dir
    }
    
    # Execute
    result = orchestrator.orchestrate(json.dumps(intent))
    
    if result["success"]:
        print(f"✅ Generated dataset: {len(scan_files)} assets")
        print(f"Output: {output_dir}")
        
        # Save manifest
        manifest = {
            "total_assets": len(scan_files),
            "successful": len([r for r in result["execution_report"].node_results if r.status == "success"]),
            "fingerprints": result["audit_report"].output_fingerprints
        }
        
        with open(Path(output_dir) / "manifest.json", "w") as f:
            json.dump(manifest, f, indent=2)
    else:
        print(f"❌ Dataset generation failed")
        print(result["failure_diagnostic"])
```

### H3: Future Learning Systems

**Reinforcement Learning Integration:**
```python
class OrchestrationOptimizer:
    """
    Learn optimal execution plans from historical data.
    
    Future extension for:
    - DAG optimization (node ordering, parallelization)
    - Resource estimation improvement
    - Failure prediction
    """
    
    def __init__(self):
        self.execution_history = []
    
    def record_execution(self, audit_report: AuditReport):
        """Record execution for learning"""
        self.execution_history.append({
            "intent": audit_report.parsed_intent,
            "plan": audit_report.execution_plan,
            "actual_runtime": audit_report.execution_report.total_runtime_seconds,
            "actual_memory": audit_report.execution_report.peak_memory_mb,
            "success": audit_report.status == "completed"
        })
    
    def optimize_plan(self, parsed_intent: ParsedIntent) -> ExecutionPlan:
        """
        Generate optimized plan based on historical data.
        
        Future ML model could:
        - Predict optimal node ordering
        - Identify parallelizable steps
        - Estimate resources more accurately
        - Suggest alternative module choices
        """
        # TODO: Implement ML-based optimization
        pass
```

### H4: Custom Module Registration

**Extend with Custom Modules:**
```python
from blender_agent.orchestrator import ModuleRegistry

# Create custom registry
registry = ModuleRegistry()

# Register custom module
registry.register_module(
    module_name="CustomMeshOptimizerModule",
    module_class=CustomMeshOptimizer,
    input_schema={
        "object_name": str,
        "target_poly_count": int
    },
    output_schema={
        "optimized_object": str,
        "reduction_ratio": float
    },
    estimated_runtime_seconds=10.0,
    estimated_memory_mb=500
)

# Use custom registry
orchestrator = IntentPlanExecuteOrchestrator(registry=registry)
```

---

## 🚀 PRODUCTION DEPLOYMENT

### Prerequisites

- Blender 3.0+ installed
- Python 3.9+
- All Blender modules loaded
- File system access for checkpoints

### Installation

```bash
# Already part of blender_agent
cd "S:\Stack Template\Modules\blender_agent"

# Verify installation
python -c "from orchestrator import IntentPlanExecuteOrchestrator; print('OK')"
```

### Configuration

```python
orchestrator = IntentPlanExecuteOrchestrator(
    working_directory="/production/orchestrator_checkpoints",
    registry=custom_registry,  # Optional
    enforcer=custom_policy_enforcer  # Optional
)

# Configure behavior
orchestrator.auto_dry_run = True       # Always dry-run first
orchestrator.determinism_mode = True   # Enforce reproducibility
```

### Monitoring

```python
# Log all orchestrations
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/orchestrator.log'),
        logging.StreamHandler()
    ]
)

# Track metrics
from blender_agent.orchestrator import AuditReportGenerator

audit_gen = AuditReportGenerator()
audit_gen.save_to_database(audit_report)  # Store for analytics
```

---

## 🔒 SECURITY CONSIDERATIONS

### Input Validation

- All raw intents are sanitized
- File paths are validated (no directory traversal)
- Module names are whitelisted
- Resource budgets are enforced

### Isolation

- Each execution has isolated working directory
- No shared state between orchestrations
- Checkpoints are execution-scoped

### Policy Enforcement

- Production assets require HIGH strictness
- Budget limits cannot be bypassed
- Dangerous modules can be blacklisted

---

## 📚 CONCLUSION

The **IntentPlanExecuteOrchestrator** implements a production-grade control plane for Blender agent activity, with strict separation between planning and execution, mandatory validation, deterministic execution, and complete audit trails.

**Key Guarantees:**
- ✅ No implicit execution (dry-run mandatory)
- ✅ Deterministic results (same input → same output)
- ✅ Complete audit trails (full provenance)
- ✅ Structured failure handling (no silent errors)
- ✅ CI/CD friendly (machine-readable outputs)

**Production Ready:** YES ✅

**Last Updated:** 2026-01-04  
**Module Version:** 1.0.0
