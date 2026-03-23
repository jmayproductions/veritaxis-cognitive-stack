# 🎼 INTENT-PLAN-EXECUTE ORCHESTRATOR
## Architecture & Design Philosophy

**Module:** `IntentPlanExecuteOrchestrator`  
**Role:** Control Plane & Execution Governor  
**Status:** Production-Grade Specification  
**Date:** January 2026

---

## 🎯 MISSION STATEMENT

**LLMs do NOT execute actions directly. They orchestrate deterministic systems.**

The IntentPlanExecuteOrchestrator is the **control plane** of the MaySkull Blender pipeline.  
It treats Blender as a **compiler**, modules as **build steps**, and failures as **build failures**.

This orchestrator exists because:
- **LLMs are non-deterministic** (they plan, but don't execute)
- **Blender is a compiler** (it transforms assets deterministically)
- **Pipelines are DAGs** (directed acyclic graphs of steps)
- **Failures must be auditable** (no silent errors)

---

## 🏗️ CORE PHILOSOPHY

### **Principle 1: LLMs Plan, Systems Execute**

```
┌─────────────────────────────────────────────────────────────────┐
│                         LLM LAYER                               │
│  • Interpret natural language                                   │
│  • Understand intent                                            │
│  • Generate execution plans                                     │
│  • Validate constraints                                         │
└─────────────────────────────────────────────────────────────────┘
                            ↓ (Plan JSON)
┌─────────────────────────────────────────────────────────────────┐
│                    ORCHESTRATOR LAYER                           │
│  • Parse structured intent                                      │
│  • Build DAG of steps                                           │
│  • Validate preconditions                                       │
│  • Execute deterministically                                    │
│  • Audit results                                                │
└─────────────────────────────────────────────────────────────────┘
                            ↓ (Module Calls)
┌─────────────────────────────────────────────────────────────────┐
│                      EXECUTION LAYER                            │
│  • ExternalMeshIngestModule                                     │
│  • AssetQALintModule                                            │
│  • GameEngineValidationAgent                                    │
│  • PixelSynthCaptureModule                                      │
│  • [All other Blender modules]                                  │
└─────────────────────────────────────────────────────────────────┘
```

**LLMs are not trusted executors. They are trusted planners.**

### **Principle 2: Blender is a Compiler**

```python
# Traditional compiler workflow
source_code → lexer → parser → optimizer → codegen → binary

# MaySkull workflow
intent → parser → planner → validator → executor → assets
```

**Key Insight:** Treat asset pipelines like software builds.
- **Source:** User intent + input assets
- **Compiler:** Blender + modules
- **Build Steps:** Module invocations (DAG nodes)
- **Output:** Validated, fingerprinted assets
- **Errors:** Structured, actionable, deterministic

### **Principle 3: Failures are First-Class Citizens**

```python
# BAD: Silent failure
try:
    mesh = import_mesh("file.glb")
except:
    mesh = None  # ❌ Silent failure

# GOOD: Structured failure
result = orchestrator.execute(plan)
if result.status == "FAILED":
    print(result.failure_diagnostic.root_cause)
    print(result.failure_diagnostic.remediation_steps)
```

**Failures must be:**
- Explainable (root cause analysis)
- Actionable (remediation steps)
- Auditable (full execution trace)
- Recoverable (rollback + retry)

### **Principle 4: Determinism by Default**

```python
# Same intent + same assets = same output (always)
result1 = orchestrator.execute(intent, assets)
result2 = orchestrator.execute(intent, assets)

assert result1.output_fingerprint == result2.output_fingerprint
```

**Determinism guarantees:**
- Reproducible builds
- Cacheable results
- Testable pipelines
- Auditable lineage

---

## 🔄 ORCHESTRATION LIFECYCLE

### **Phase 1: Intent Parsing**

```
Input: Natural language or structured JSON
Output: ParsedIntent object

Example:
  "Create pixel sprites for hero character"
  
  →
  
  ParsedIntent(
    action="generate_sprites",
    target_pipeline="pixel",
    entities=["hero_character"],
    constraints={"style": "pixel", "engine": "gamemaker"},
    modules_required=["ExternalMeshIngestModule", 
                      "PixelSynthCaptureModule",
                      "GameEngineValidationAgent"]
  )
```

**Parsing Strategy:**
1. Extract action verb (create, validate, export, etc.)
2. Identify target pipeline (pixel, game, ml, cinematic)
3. Extract entities (character, weapon, environment)
4. Parse constraints (style, engine, budget)
5. Map to required modules

**Intent Ambiguity Resolution:**
- Use confidence scores
- Request clarification if confidence < 0.8
- Provide suggested interpretations

### **Phase 2: Execution Planning (DAG)**

```
Input: ParsedIntent
Output: ExecutionPlan (DAG)

Example DAG:
  
  [ExternalMeshIngestModule]
           ↓
    [AssetQALintModule]
           ↓
  [GameEngineValidationAgent]
           ↓
  [PixelSynthCaptureModule]
           ↓
      [ExportModule]
```

**DAG Construction Rules:**
1. Topological sort (dependencies first)
2. No cycles allowed
3. Each node has inputs/outputs
4. Validate data flow compatibility

**Node Schema:**
```python
DAGNode(
  module="ExternalMeshIngestModule",
  inputs={"file_path": "character.glb"},
  outputs={"sanitized_object": "obj_name"},
  preconditions=["file_exists", "blender_available"],
  estimated_runtime=5.0,  # seconds
  allow_failure=False
)
```

### **Phase 3: Dry-Run Validation (MANDATORY)**

```
Input: ExecutionPlan (DAG)
Output: DryRunReport

Validation Checks:
✓ All modules exist and are loaded
✓ All input files exist
✓ All schemas are valid
✓ No circular dependencies
✓ Runtime budget not exceeded
✓ Policy limits respected
```

**Critical Rule:** NO Blender execution during dry-run.

**Dry-Run Checks:**
- Module availability (is it installed?)
- Input validation (do files exist?)
- Schema validation (are inputs valid JSON?)
- Constraint validation (within poly budget?)
- Resource estimation (will it fit in memory?)
- Policy enforcement (is this allowed?)

**Dry-Run Report:**
```json
{
  "dry_run_id": "uuid",
  "plan_valid": true,
  "estimated_runtime": 45.2,
  "estimated_memory_mb": 1024,
  "warnings": [
    "High poly count detected: 150k triangles"
  ],
  "blocking_issues": [],
  "ready_for_execution": true
}
```

### **Phase 4: Deterministic Execution**

```
Input: ExecutionPlan + DryRunReport
Output: ExecutionReport

Execution Strategy:
1. Create isolated execution context
2. Execute DAG nodes in topological order
3. Checkpoint after each node
4. Validate outputs before next node
5. Abort on failure (unless allow_failure=True)
```

**Execution Guarantees:**
- **Isolation:** Each node runs in clean state
- **Checkpointing:** State saved after each node
- **Rollback:** Failed nodes don't corrupt state
- **Idempotency:** Re-running same node = same output

**Execution Context:**
```python
ExecutionContext(
  blender_version="3.6.5",
  execution_id="uuid",
  working_directory="/tmp/exec_uuid",
  asset_registry={},
  checkpoint_enabled=True,
  determinism_mode=True
)
```

**Node Execution:**
```python
for node in execution_plan.dag.topological_sort():
    # Validate preconditions
    if not validate_preconditions(node):
        abort_execution("Precondition failed")
    
    # Execute module
    result = execute_module(node.module, node.inputs)
    
    # Checkpoint
    checkpoint_state(node, result)
    
    # Validate outputs
    if not validate_outputs(node, result):
        abort_execution("Output validation failed")
    
    # Pass outputs to next node
    context.asset_registry[node.outputs] = result
```

### **Phase 5: Failure Handling & Recovery**

```
On Failure:
1. Capture full execution trace
2. Identify root cause
3. Roll back to last checkpoint
4. Emit structured diagnostic
5. Suggest remediation
```

**Failure Taxonomy:**
```
A. PRECONDITION_FAILURE
   - Input file missing
   - Module not available
   - Schema validation failed
   → Fix: Provide missing inputs

B. EXECUTION_FAILURE
   - Module crashed
   - Blender error
   - Timeout exceeded
   → Fix: Check module logs, retry

C. VALIDATION_FAILURE
   - Output doesn't match schema
   - Asset rejected by validator
   - Constraint violation
   → Fix: Adjust parameters, regenerate

D. POLICY_VIOLATION
   - Runtime budget exceeded
   - Poly count too high
   - Unauthorized module
   → Fix: Reduce scope, increase budget
```

**Structured Diagnostic:**
```json
{
  "failure_id": "uuid",
  "failure_type": "VALIDATION_FAILURE",
  "failed_node": "GameEngineValidationAgent",
  "root_cause": "Non-manifold geometry unfixable",
  "execution_trace": [...],
  "remediation_steps": [
    "Regenerate mesh with stricter topology rules",
    "Use ExternalMeshIngestModule with auto_fix=True",
    "Manually repair mesh in Blender"
  ],
  "rollback_checkpoint": "node_2_checkpoint"
}
```

**Rollback Strategy:**
```python
def rollback(execution_context, checkpoint_id):
    # Restore Blender state
    restore_blender_state(checkpoint_id)
    
    # Clear outputs from failed node onward
    clear_outputs_after(checkpoint_id)
    
    # Reset execution context
    execution_context.current_node = checkpoint_id
    execution_context.status = "ROLLED_BACK"
```

### **Phase 6: Post-Execution Audit**

```
Input: ExecutionReport
Output: AuditReport

Audit Contents:
• Full execution timeline
• Module success/failure status
• Asset lineage graph
• Output fingerprints (SHA256)
• Determinism verification
• Resource usage metrics
```

**Audit Report Schema:**
```json
{
  "audit_id": "uuid",
  "execution_id": "uuid",
  "execution_timeline": [
    {
      "node": "ExternalMeshIngestModule",
      "start_time": "2026-01-04T10:00:00Z",
      "end_time": "2026-01-04T10:00:05Z",
      "duration_seconds": 5.2,
      "status": "SUCCESS"
    }
  ],
  "asset_lineage": {
    "input_mesh.glb": {
      "fingerprint": "sha256:abc123...",
      "transformed_to": ["sanitized_mesh_001"]
    },
    "sanitized_mesh_001": {
      "fingerprint": "sha256:def456...",
      "produced_by": "ExternalMeshIngestModule",
      "transformed_to": ["sprite_dataset_001"]
    }
  },
  "output_artifacts": [
    {
      "name": "sprite_dataset_001",
      "type": "sprite_sheet",
      "fingerprint": "sha256:ghi789...",
      "path": "/outputs/sprites_001.png"
    }
  ],
  "determinism_verified": true,
  "total_runtime_seconds": 45.8,
  "peak_memory_mb": 1024
}
```

---

## 📐 ARCHITECTURE DIAGRAM

```
┌────────────────────────────────────────────────────────────────────────────┐
│                    INTENT-PLAN-EXECUTE ORCHESTRATOR                        │
└────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│  PHASE 1: INTENT PARSING                                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│  Input:  Natural language or JSON                                          │
│  Output: ParsedIntent                                                       │
│                                                                             │
│  Components:                                                                │
│  • IntentParser                                                             │
│  • EntityExtractor                                                          │
│  • ConstraintResolver                                                       │
│  • PipelineMapper                                                           │
└─────────────────────────────────────────────────────────────────────────────┘
                                   ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│  PHASE 2: EXECUTION PLANNING (DAG)                                          │
├─────────────────────────────────────────────────────────────────────────────┤
│  Input:  ParsedIntent                                                       │
│  Output: ExecutionPlan (DAG)                                                │
│                                                                             │
│  Components:                                                                │
│  • DAGPlanner                                                               │
│  • DependencyResolver                                                       │
│  • ModuleRegistry                                                           │
│  • DataFlowValidator                                                        │
└─────────────────────────────────────────────────────────────────────────────┘
                                   ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│  PHASE 3: DRY-RUN VALIDATION (MANDATORY)                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│  Input:  ExecutionPlan                                                      │
│  Output: DryRunReport                                                       │
│                                                                             │
│  Components:                                                                │
│  • PreconditionValidator                                                    │
│  • SchemaValidator                                                          │
│  • ResourceEstimator                                                        │
│  • PolicyEnforcer                                                           │
│                                                                             │
│  ⚠️  NO BLENDER EXECUTION ALLOWED ⚠️                                       │
└─────────────────────────────────────────────────────────────────────────────┘
                                   ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│  PHASE 4: DETERMINISTIC EXECUTION                                           │
├─────────────────────────────────────────────────────────────────────────────┤
│  Input:  ExecutionPlan + DryRunReport                                       │
│  Output: ExecutionReport                                                    │
│                                                                             │
│  Components:                                                                │
│  • DAGExecutor                                                              │
│  • CheckpointManager                                                        │
│  • StateIsolator                                                            │
│  • OutputValidator                                                          │
└─────────────────────────────────────────────────────────────────────────────┘
                                   ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│  PHASE 5: FAILURE HANDLING & RECOVERY                                       │
├─────────────────────────────────────────────────────────────────────────────┤
│  Triggered on: Any node failure                                            │
│  Output: FailureDiagnostic                                                  │
│                                                                             │
│  Components:                                                                │
│  • FailureClassifier                                                        │
│  • RootCauseAnalyzer                                                        │
│  • RollbackManager                                                          │
│  • RemediationSuggester                                                     │
└─────────────────────────────────────────────────────────────────────────────┘
                                   ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│  PHASE 6: POST-EXECUTION AUDIT                                              │
├─────────────────────────────────────────────────────────────────────────────┤
│  Input:  ExecutionReport + all outputs                                     │
│  Output: AuditReport                                                        │
│                                                                             │
│  Components:                                                                │
│  • TimelineRecorder                                                         │
│  • AssetLineageTracker                                                      │
│  • FingerprintGenerator                                                     │
│  • DeterminismVerifier                                                      │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔧 DESIGN PATTERNS

### **Pattern 1: Command Pattern**
Each DAG node is a Command with:
- `execute()` - Run the module
- `undo()` - Rollback changes
- `validate()` - Check preconditions

### **Pattern 2: Chain of Responsibility**
Validation pipeline:
- Schema validation → Precondition validation → Policy validation → Resource validation

### **Pattern 3: Strategy Pattern**
Execution strategies:
- `DeterministicStrategy` - Strict reproducibility
- `BestEffortStrategy` - Allow partial failures
- `DryRunStrategy` - Validation only

### **Pattern 4: Observer Pattern**
Progress notifications:
- Node started → Node completed → Node failed

### **Pattern 5: Memento Pattern**
Checkpointing:
- Save Blender state before each node
- Restore on rollback

---

## 🛡️ SAFETY MECHANISMS

### **1. Dry-Run Gate**
```python
if not dry_run_report.ready_for_execution:
    raise ExecutionBlocked(dry_run_report.blocking_issues)
```

### **2. Timeout Enforcement**
```python
with timeout(node.max_runtime_seconds):
    result = execute_module(node)
```

### **3. Memory Limits**
```python
if estimated_memory_mb > MAX_MEMORY_MB:
    raise ResourceExceeded("Memory limit exceeded")
```

### **4. Sandboxing**
```python
with isolated_context():
    result = execute_module(node)
    # Changes are isolated until commit
```

### **5. Audit Trail**
```python
# Every action logged
audit_log.record(
    action="execute_node",
    node=node.id,
    timestamp=now(),
    user=current_user
)
```

---

## 🎓 EXAMPLE WORKFLOWS

### **Workflow 1: PixelSynth Sprite Generation**

```
Intent: "Create pixel sprites for hero character"

ParsedIntent:
  action: generate_sprites
  target_pipeline: pixel
  entities: [hero_character]
  
ExecutionPlan (DAG):
  1. ExternalMeshIngestModule (sanitize input)
  2. AssetQALintModule (validate hygiene)
  3. GameEngineValidationAgent (validate GameMaker)
  4. PixelSynthCaptureModule (render sprites)
  5. ExportModule (save sprite sheet)

Dry-Run:
  ✓ All modules available
  ✓ Input file exists
  ✓ Estimated runtime: 30s
  ✓ Ready for execution

Execution:
  [1] ExternalMeshIngestModule → SUCCESS (5s)
  [2] AssetQALintModule → SUCCESS (2s)
  [3] GameEngineValidationAgent → SUCCESS (3s)
  [4] PixelSynthCaptureModule → SUCCESS (15s)
  [5] ExportModule → SUCCESS (1s)

Audit:
  Total runtime: 26s
  Determinism: ✓
  Output: sprite_sheet_hero.png (sha256:abc123)
```

### **Workflow 2: Batch Mesh Ingestion (CI/CD)**

```
Intent: "Ingest 50 meshes from Meshy API"

ParsedIntent:
  action: batch_ingest
  source: meshy_api
  count: 50
  
ExecutionPlan (DAG):
  FOR EACH mesh:
    1. MeshyIngestHook (fetch from API)
    2. ExternalMeshIngestModule (sanitize)
    3. AssetQALintModule (validate)

Dry-Run:
  ✓ API credentials valid
  ✓ Estimated runtime: 250s (5s per mesh)
  ⚠  Warning: High volume, consider parallelization
  ✓ Ready for execution

Execution:
  [1-50] Processing...
  [1] SUCCESS
  [2] SUCCESS
  [3] FAILED (non-manifold unfixable)
  [4-50] SUCCESS

Audit:
  Total: 50 meshes
  Success: 49
  Failed: 1
  Failure reason: Non-manifold geometry in mesh #3
```

---

## 📊 PERFORMANCE CONSIDERATIONS

### **Parallel Execution**
```python
# DAG nodes with no dependencies can run in parallel
parallel_nodes = dag.get_independent_nodes()
results = parallel_execute(parallel_nodes)
```

### **Caching**
```python
# Cache module outputs by fingerprint
cache_key = hash(node.module + node.inputs)
if cache_key in cache:
    return cache[cache_key]
```

### **Resource Pooling**
```python
# Reuse Blender instances across nodes
with blender_pool.acquire() as bpy:
    result = execute_module(node, bpy)
```

---

## 🚀 FUTURE EXTENSIONS

### **Learning Loops**
```python
# Feed execution results back to LLM
learning_data = {
    "intent": original_intent,
    "plan": execution_plan,
    "success": execution_report.success,
    "feedback": user_feedback
}
llm.fine_tune(learning_data)
```

### **Adaptive Planning**
```python
# Adjust plans based on past failures
if past_failures.get("ExternalMeshIngestModule") > 0.1:
    plan.add_redundancy("ExternalMeshIngestModule")
```

### **Policy Learning**
```python
# Learn optimal poly budgets from success rates
optimal_budget = learn_budget_from_history(
    target_pipeline="pixel",
    success_threshold=0.95
)
```

---

**END OF ARCHITECTURE**
