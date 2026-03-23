# ARCHITECTURE_FROZEN.md

**Date Frozen:** STEP 3 Complete
**Status:** 🔒 LOCKED - Changes require architectural review

---

## 1. System Overview

The Blender Agent is an **Intent-Plan-Execute Orchestrator** that transforms natural language requests into deterministic DAG executions against a pluggable module system.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         BLENDER AGENT ARCHITECTURE                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  User Intent ──► IntentParser ──► PlanBuilder ──► DAGExecutor ──► Outputs   │
│                       │              │               │                       │
│                       ▼              ▼               ▼                       │
│              ParsedIntent      ExecutionPlan    ExecutionReport              │
│                                  (DAG)           + Artifacts                 │
│                                    │                                         │
│                                    ▼                                         │
│                            ┌──────────────┐                                  │
│                            │ModuleRegistry│                                  │
│                            └──────────────┘                                  │
│                                    │                                         │
│            ┌───────────┬──────────┼──────────┬───────────┐                  │
│            ▼           ▼          ▼          ▼           ▼                  │
│       SceneModule  ExportModule  GIS    PixelSynth  Validation...           │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Core Contracts (FROZEN)

### 2.1 BaseModule Contract

Every module MUST implement this contract:

```python
class BaseModule(ABC):
    """Abstract base for all Blender modules."""
    
    def __init__(self, agent):
        """Initialize with agent reference."""
        self.agent = agent
        self._spec = None
    
    @abstractmethod
    def get_spec(self) -> ModuleSpec:
        """Return module specification."""
        pass
    
    @abstractmethod
    def execute(self, command: str, context) -> Dict[str, Any]:
        """Execute a command with context."""
        pass
    
    def supports_command(self, command: str) -> bool:
        """Check if module supports a command."""
        return command in self.spec.commands
    
    def check_preconditions(self, command: str, context) -> Dict[str, Any]:
        """Verify prerequisites before execution."""
        pass
    
    def recover(self, context, error: Exception) -> bool:
        """Attempt recovery from failure."""
        return False
```

### 2.2 ModuleSpec Contract

```python
@dataclass
class ModuleSpec:
    name: str                              # Unique module name
    version: str                           # Semantic version
    category: ModuleCategory               # SCENE, GEOMETRY, EXPORT, etc.
    description: str                       # Human-readable description
    commands: Dict[str, CommandSpec]       # Available commands
    dependencies: List[str] = []           # Required modules

@dataclass
class CommandSpec:
    name: str                              # Command identifier
    description: str                       # What it does
    inputs: Dict[str, Any]                 # Required parameters
    outputs: Dict[str, Any]                # Produced outputs
    preconditions: List[str]               # Must be true before
    failure_modes: List[str]               # Known failure cases
    recovery_actions: List[str]            # How to recover
```

### 2.3 DAG Execution Contract

```python
@dataclass
class DAGNode:
    node_id: str                           # Unique node identifier
    module_name: str                       # Target module
    command: str = "execute"               # Method to invoke
    inputs: Dict[str, Any]                 # Parameters (may reference outputs)
    outputs: Dict[str, str]                # Canonical registry keys
    depends_on: List[str] = []             # Node dependencies
    estimated_runtime_seconds: float = 10.0
    allow_failure: bool = False

class DAGExecutor:
    def execute(
        self,
        plan: ExecutionPlan,
        dry_run_report: DryRunReport,
        working_directory: str
    ) -> ExecutionReport
```

### 2.4 ModuleContext Contract

```python
class ModuleContext:
    """Context passed to module.execute()"""
    parameters: Dict[str, Any]             # Mutable: input parameters
    execution: ExecutionContext            # Read-only: execution state
```

---

## 3. Module Registry (FROZEN)

### 3.1 Registered Modules

| Name | Class | Category | Status |
|------|-------|----------|--------|
| `scene` | SceneModule | SCENE | ✅ |
| `asset_import` | AssetImportModule | SCENE | ✅ |
| `geometry_nodes` | GeometryNodesModule | GEOMETRY | ✅ |
| `material` | MaterialModule | MATERIAL | ✅ |
| `rigging` | RiggingModule | RIGGING | ✅ |
| `animation` | AnimationModule | ANIMATION | ✅ |
| `camera_array` | CameraArrayModule | CAMERA | ✅ |
| `pixel_shader` | PixelShaderModule | RENDER | ✅ |
| `lighting` | LightingModule | RENDER | ✅ |
| `render` | RenderModule | RENDER | ✅ |
| `post_process` | PostProcessModule | RENDER | ✅ |
| `export` | ExportModule | EXPORT | ✅ |
| `dataset_capture` | DatasetCaptureModule | DATASET | ✅ |
| `validation` | ValidationModule | VALIDATION | ✅ |
| `recovery` | RecoveryModule | UTILITY | ✅ |
| `mesh_utils` | MeshUtilsModule | GEOMETRY | ✅ |
| `unreal_export` | UnrealExportModule | EXPORT | ✅ |
| `gis_terrain` | GISTerrainModule | GEOMETRY | ✅ |
| `asset_qa_lint` | AssetQALintModule | VALIDATION | ✅ |
| `pixel_synth_capture` | PixelSynthCaptureModule | DATASET | ✅ |

### 3.2 Registry API

```python
class ModuleRegistry:
    def load_all_modules(self, strict: bool = False) -> int
    def load_module(self, name: str, module_path: str) -> bool
    def get_module(self, name: str) -> Optional[BaseModule]
    def get_module_strict(self, name: str) -> BaseModule  # Raises if not found
    def get_all_specs(self) -> Dict[str, ModuleSpec]
    def find_module_for_command(self, command: str) -> Optional[str]
```

---

## 4. Execution Pipeline (FROZEN)

### 4.1 Four-Phase Pipeline

```
PHASE 1: Intent Parsing
  Input:  Natural language string
  Output: ParsedIntent (action, entities, constraints)

PHASE 2: Plan Building
  Input:  ParsedIntent + ModuleRegistry
  Output: ExecutionPlan (DAG of nodes)

PHASE 3: Dry-Run Validation
  Input:  ExecutionPlan
  Output: DryRunReport (pass/fail, issues)

PHASE 4: DAG Execution
  Input:  ExecutionPlan + DryRunReport
  Output: ExecutionReport + Artifacts
```

### 4.2 Execution Flow

```
DAGExecutor.execute(plan, dry_run_report)
  │
  ├─► Create ExecutionContext(execution_id, working_directory)
  │
  └─► FOR EACH node_id IN plan.topological_order:
        │
        ├─► node = plan.nodes[node_id]
        │
        ├─► ModuleExecutor.execute(node, context)
        │     │
        │     ├─► Resolve inputs from asset_registry
        │     ├─► Snapshot inputs for determinism
        │     ├─► module = registry.get_module_strict(node.module_name)
        │     ├─► result = module.execute(command=node.command, context=module_context)
        │     └─► Register outputs: context.register_output(key, value)
        │
        ├─► IF success: checkpoint(node_id)
        │
        └─► IF failure AND NOT allow_failure: ABORT + rollback
```

---

## 5. Hardening Layer (FROZEN)

### 5.1 Security Validators

| Validator | Purpose |
|-----------|---------|
| `SecurePathValidator` | Prevent path traversal attacks |
| `SafeScriptGenerator` | JSON-based script generation (no interpolation) |
| `BoundedParameterValidator` | Resource exhaustion prevention |
| `MeshObjectValidator` | Validate Blender objects exist |
| `RateLimiter` | Prevent abuse (100 ops/sec, 6000/minute) |
| `GISCoordinateValidator` | Validate CRS codes and coordinates |
| `SafeSubprocessExecutor` | Sandboxed subprocess execution |
| `HardeningManager` | Unified validation orchestration |

### 5.2 Hardening API

```python
class RateLimiter:
    def check_rate_limit(self, user_id: str) -> Tuple[bool, Optional[str]]

class GISCoordinateValidator:
    @classmethod
    def validate_crs_code(cls, crs_code: str) -> str
    @classmethod
    def validate_coordinates(cls, lat: float, lon: float) -> Tuple[float, float]
```

---

## 6. Data Flow Contracts (FROZEN)

### 6.1 Asset Registry

```python
# Outputs are registered with canonical names
context.register_output("sanitized_object", blender_obj)
context.register_output("export_path", "/path/to/file.fbx")

# Inputs can reference outputs via ${node_outputs.key}
node.inputs = {
    "object": "${node_0_ExternalMeshIngestModule_outputs.sanitized_object}"
}
```

### 6.2 Output Registration Rules

1. DAGNode.outputs defines **canonical registry keys**
2. Module.execute() MUST return a dict with **exactly** those keys
3. Executor validates all expected outputs are produced
4. Missing outputs raise `ValueError`

---

## 7. Test Infrastructure (FROZEN)

### 7.1 Test Distribution

| Category | Count | Notes |
|----------|-------|-------|
| Passed | 197 | Core functionality |
| Skipped | 5 | Blender-dependent (expected) |
| Failed | 0 | Zero tolerance |

### 7.2 Blender-Dependent Tests

Tests requiring `bpy` runtime are isolated:
- `test_external_mesh_ingest.py` - Module-level skip
- `TestMeshObjectValidator` - 4 individual skips

Detection: `isinstance(bpy.app.version, tuple)`

---

## 8. Directory Structure (FROZEN)

```
blender_agent/
├── core/
│   ├── registry.py          # ModuleRegistry + BaseModule
│   ├── hardening.py         # Security validators
│   └── agent.py             # Main BlenderAgent class
├── orchestrator/
│   ├── orchestrator_schemas.py    # All dataclasses
│   ├── dag_executor.py            # DAG execution engine
│   ├── intent_parser.py           # Phase 1
│   └── plan_builder.py            # Phase 2
├── modules/
│   ├── scene_module.py
│   ├── export_module.py
│   ├── ... (20 modules)
│   └── __init__.py
└── tests/
    ├── conftest.py                # Fixtures + bpy mock
    ├── test_*.py                  # Test suites
    └── TIER1_TESTS_STABLE.md      # Test baseline marker
```

---

## 9. Change Control

### 9.1 Frozen Components (Require Review)

| Component | File | Reason |
|-----------|------|--------|
| BaseModule contract | registry.py | All modules depend on it |
| DAGNode schema | orchestrator_schemas.py | Execution depends on structure |
| ModuleExecutor dispatch | dag_executor.py | Core execution path |
| Asset registry semantics | dag_executor.py | Data flow depends on it |

### 9.2 Extensible Components

| Component | How to Extend |
|-----------|---------------|
| New modules | Add to BUILTIN_MODULES, implement BaseModule |
| New commands | Add to module's CommandSpec dict |
| New validators | Add to hardening.py, wire in HardeningManager |

---

## 10. Signatures

```
ARCHITECTURE_FROZEN
Version: 1.0.0
Components Locked: 4 (BaseModule, DAGNode, ModuleExecutor, Registry)
Modules Registered: 20
Tests Passing: 197/202 (97.5%)
Status: PRODUCTION-READY (Tier 1)
```

---

**Next Steps:**
- STEP 4: Vertical Slice Demo
- STEP 5: Split Products
- STEP 6: Optional Expansions
