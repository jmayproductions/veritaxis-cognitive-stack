# DeterministicDatasetCICDMode Architecture

**Version:** 1.0.0  
**Author:** MaySkull Team  
**Date:** 2026-01-04

---

## Mission Statement

> **Datasets are NOT creative outputs. They are build artifacts.**

In the MaySkull ecosystem, Blender-generated datasets must be:
- **Deterministic**: Identical inputs → identical outputs, always
- **Versioned**: Like code, not like folders
- **Reproducible**: Rebuild bit-for-bit from specification
- **Auditable**: Complete lineage from source to consumer
- **CI/CD-native**: Headless, automated, regression-tested

If a dataset cannot be rebuilt identically, **it is invalid**.

---

## Core Philosophy

### 1. Datasets as Build Artifacts

Traditional ML/game dataset generation treats outputs as:
- Manual creative work
- One-time generations
- Untracked folder hierarchies
- Irreproducible "magic"

**DeterministicDatasetCICDMode** treats datasets as:
```
Source Assets + Pipeline Spec → Deterministic Build → Versioned Artifact
```

Just like compiling code:
- **Source**: 3D assets, specifications
- **Compiler**: Blender + modules (PixelSynth, AssetQA, etc.)
- **Artifact**: Dataset with manifest
- **Build**: Deterministic, reproducible, versioned

### 2. Reproducibility > Speed

Traditional approach: "Generate fast, iterate manually"  
**Our approach:** "Build slow once, rebuild identically forever"

Trade-offs we accept:
- ✅ Slower initial builds (determinism overhead)
- ✅ Strict execution constraints
- ✅ No manual intervention allowed
- ✅ Hard failures on ambiguity

Trade-offs we reject:
- ❌ "Close enough" reproduction
- ❌ Manual post-processing
- ❌ Undocumented tweaks
- ❌ Silent regressions

### 3. Lineage as First-Class Citizen

Every dataset must answer:
1. **What sources?** (asset fingerprints)
2. **What process?** (pipeline spec + module versions)
3. **What environment?** (Blender version + seed + settings)
4. **What parents?** (derived from which datasets?)
5. **What children?** (used to produce which datasets?)
6. **What consumers?** (ML model? Unity? Godot? Marketplace?)

Lineage is stored in immutable records, forming a directed acyclic graph (DAG) of dataset evolution.

### 4. CI/CD Native by Design

Dataset generation is NOT:
- An artist's workflow
- An interactive session
- A creative process

Dataset generation IS:
- A headless CI job
- A deterministic build step
- A regression-tested pipeline
- An artifact publishing process

Every dataset build must:
- Run unattended
- Exit with clear success/failure code
- Produce machine-readable reports
- Support diff/comparison with previous builds
- Integrate with artifact stores (S3, GCS, Artifactory)

---

## System Architecture

### Architectural Layers

```
┌───────────────────────────────────────────────────────────┐
│                    ML/Game Consumers                      │
│         (Training Pipelines, Unity, Godot, etc.)         │
└───────────────────────────────────────────────────────────┘
                             ▲
                             │ Versioned Datasets
                             │
┌───────────────────────────────────────────────────────────┐
│          DeterministicDatasetCICDMode (THIS)              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │
│  │ Determinism │  │  Versioning │  │  CI/CD      │      │
│  │  Enforcer   │  │  & Lineage  │  │  Executor   │      │
│  └─────────────┘  └─────────────┘  └─────────────┘      │
│  ┌─────────────┐  ┌─────────────┐                        │
│  │ Regression  │  │   Dataset   │                        │
│  │  Detector   │  │  Manifest   │                        │
│  └─────────────┘  └─────────────┘                        │
└───────────────────────────────────────────────────────────┘
                             ▲
                             │ Dataset Spec (JSON)
                             │
┌───────────────────────────────────────────────────────────┐
│       IntentPlanExecuteOrchestrator (BELOW)               │
│  (Handles module orchestration, DAG execution)            │
└───────────────────────────────────────────────────────────┘
                             ▲
                             │ Execution Plan
                             │
┌───────────────────────────────────────────────────────────┐
│                 Blender Modules (BOTTOM)                  │
│  PixelSynth | AssetQA | GameEngineValidation | etc.      │
└───────────────────────────────────────────────────────────┘
```

### Component Responsibilities

#### 1. DeterminismEnforcer
**Purpose:** Guarantee bit-for-bit reproducibility

**Responsibilities:**
- Set global random seed (Python + NumPy + Blender)
- Lock Blender render settings (samples, resolution, engine)
- Lock camera transforms (no animation, no jitter)
- Lock frame timing (fixed step, no interpolation)
- Disable non-deterministic features (adaptive sampling, denoise randomness)
- Verify output hashes match expected

**Enforcement Levels:**
- `strict`: Any non-deterministic operation → hard failure
- `relaxed`: Allow minor variance (e.g., floating point noise)

#### 2. DatasetVersioner
**Purpose:** Git-like versioning for datasets

**Responsibilities:**
- Generate version IDs (semantic versioning: `v1.0.0`)
- Calculate dataset fingerprints (SHA256 of spec + inputs + modules)
- Track parent datasets (derived from)
- Track child datasets (used to produce)
- Store lineage DAG
- Support rollback (rebuild from version)

**Version Increment Rules:**
- **Major**: Breaking changes (schema, asset topology)
- **Minor**: Additive changes (new samples, new classes)
- **Patch**: Bug fixes (corrected labels, fixed poses)

#### 3. CICDExecutor
**Purpose:** Headless, automated, CI-compatible execution

**Responsibilities:**
- Parse dataset spec JSON
- Orchestrate build via IntentPlanExecuteOrchestrator
- Enforce resource budgets (time, memory, disk)
- Capture build logs
- Publish artifacts (datasets + manifests)
- Report exit status (0 = success, 1+ = failure types)

**Execution Modes:**
- `build`: Full dataset generation
- `verify`: Check existing dataset matches spec
- `rebuild`: Reproduce specific version
- `diff`: Compare two dataset versions

#### 4. RegressionDetector
**Purpose:** Detect unintended changes between builds

**Responsibilities:**
- Frame count comparison (exact match required)
- Camera matrix drift detection (threshold: 1e-6)
- Pose drift detection (joint angle variance)
- Pixel variance analysis (per-frame MSE)
- Metadata schema validation
- Performance regression (build time, memory)

**Regression Thresholds:**
```python
DEFAULT_THRESHOLDS = {
    "frame_count_variance": 0.0,        # Must be exact
    "camera_matrix_epsilon": 1e-6,      # Floating point tolerance
    "pose_joint_variance_deg": 0.1,     # 0.1 degree max drift
    "pixel_mse_threshold": 0.001,       # Tiny pixel variance allowed
    "metadata_schema_strict": True,     # No schema drift
    "build_time_regression_pct": 20.0,  # 20% slower = warning
}
```

#### 5. Dataset Manifest
**Purpose:** Comprehensive metadata for every build

**Contents:**
- Dataset version ID
- Build timestamp
- Input asset fingerprints
- Module versions used
- Blender version
- Execution plan hash
- Determinism verification (passed/failed)
- Regression comparison (if applicable)
- Output file inventory (paths + hashes)
- Lineage references (parent/child datasets)
- Consumer targets (ML, Unity, Godot, etc.)

---

## Determinism Enforcement Strategy

### Problem: Blender Non-Determinism

Blender has MANY sources of non-determinism:
1. **Random number generators**: Scene animation, particle systems, noise textures
2. **Adaptive rendering**: Sample count varies per pixel
3. **Denoisers**: Use random subsampling
4. **Physics simulation**: Floating point order-of-operations varies
5. **File I/O ordering**: `os.listdir()` order undefined
6. **Timestamp-based naming**: Auto-generated names include time
7. **Multi-threading**: Race conditions in parallel tasks

### Solution: Global Determinism Lock

When `DeterministicDatasetCICDMode` is enabled:

#### Phase 1: Seed Control
```python
# Global seed propagation
random.seed(DATASET_SEED)
np.random.seed(DATASET_SEED)
bpy.context.scene.cycles.seed = DATASET_SEED

# Per-module seed offset
module_seed = DATASET_SEED + hash(module_name) % 10000
```

#### Phase 2: Render Settings Lock
```python
# Disable adaptive sampling
cycles.use_adaptive_sampling = False
cycles.samples = FIXED_SAMPLES  # e.g., 128

# Disable denoising (or use deterministic denoiser)
cycles.use_denoising = False

# Lock resolution
render.resolution_x = FIXED_WIDTH
render.resolution_y = FIXED_HEIGHT
render.resolution_percentage = 100  # No scaling

# Disable motion blur (introduces temporal variance)
render.use_motion_blur = False
```

#### Phase 3: Camera Lock
```python
# Freeze camera transform
camera.animation_data = None  # Remove all animation
camera.location = FIXED_LOCATION
camera.rotation_euler = FIXED_ROTATION
camera.scale = (1.0, 1.0, 1.0)

# Lock frame range
scene.frame_start = FIXED_START
scene.frame_end = FIXED_END
scene.frame_step = 1  # No frame skipping
```

#### Phase 4: File I/O Determinism
```python
# Sorted writes
output_files = sorted(output_files)  # Alphabetical order
for filepath in output_files:
    write_deterministic(filepath)

# No timestamp-based naming
# BAD:  f"sprite_{time.time()}.png"
# GOOD: f"sprite_{frame_idx:06d}.png"
```

#### Phase 5: Hash Verification
```python
# After generation, verify outputs
expected_hash = spec["expected_output_hash"]
actual_hash = compute_dataset_hash(output_dir)

if actual_hash != expected_hash:
    raise DeterminismViolation(
        f"Hash mismatch: {actual_hash} != {expected_hash}"
    )
```

### Verification Strategy

After each build:
1. **Compute dataset fingerprint**: Hash of all output files + metadata
2. **Compare with previous build**: If spec unchanged, hash MUST match
3. **Store fingerprint**: In manifest for future comparison
4. **Fail if mismatch**: Hard failure, no silent pass

---

## Dataset Versioning & Lineage Model

### Versioning Scheme

**Semantic Versioning:** `v{major}.{minor}.{patch}`

**Version Increment Triggers:**
```python
# Major version bump (breaking change)
- Asset topology changed (vertex count, bone hierarchy)
- Output schema changed (new JSON fields, removed fields)
- Target engine changed (Unity → Unreal)

# Minor version bump (additive change)
- New samples added (10 → 15 characters)
- New class/category added
- New output format added (PNG → PNG + EXR)

# Patch version bump (bug fix)
- Corrected label/metadata
- Fixed incorrect pose
- Fixed lighting bug
```

**Example Version History:**
```
v1.0.0: Initial release (100 sprites, GameMaker target)
v1.1.0: Added 50 more sprites (150 total)
v1.1.1: Fixed lighting on sprite #42
v2.0.0: Changed to Unity target (schema breaking change)
```

### Fingerprint Calculation

**Dataset Fingerprint Formula:**
```
fingerprint = SHA256(
    dataset_spec_json +
    sorted([asset_fingerprint for asset in inputs]) +
    sorted([module_version for module in pipeline]) +
    blender_version +
    execution_plan_hash +
    policy_profile_hash
)
```

**Key Properties:**
- Identical specs → identical fingerprints
- Changed spec → different fingerprint → version bump
- Fingerprint collisions → impossible (SHA256)

### Lineage DAG

Datasets form a directed acyclic graph:
```
                    ┌─────────────┐
                    │ raw_meshes  │
                    │   v1.0.0    │
                    └─────────────┘
                           │
              ┌────────────┴────────────┐
              ▼                         ▼
       ┌─────────────┐          ┌─────────────┐
       │ pixel_chars │          │  ml_meshes  │
       │   v1.0.0    │          │   v1.0.0    │
       └─────────────┘          └─────────────┘
              │                         │
              ▼                         ▼
       ┌─────────────┐          ┌─────────────┐
       │ gamemaker_  │          │ classifier_ │
       │   sprites   │          │   dataset   │
       │   v1.0.0    │          │   v1.0.0    │
       └─────────────┘          └─────────────┘
```

**Lineage Record:**
```json
{
  "dataset_id": "pixel_chars_v1.0.0",
  "version": "v1.0.0",
  "fingerprint": "sha256:abc123...",
  "parents": [
    {
      "dataset_id": "raw_meshes_v1.0.0",
      "fingerprint": "sha256:def456...",
      "relationship": "derived_from"
    }
  ],
  "children": [
    {
      "dataset_id": "gamemaker_sprites_v1.0.0",
      "fingerprint": "sha256:ghi789...",
      "relationship": "used_to_produce"
    }
  ],
  "consumers": ["GameMaker", "Unity"],
  "build_timestamp": "2026-01-04T12:00:00Z"
}
```

### Rollback & Rebuild

**Rollback to previous version:**
```python
# Retrieve spec from lineage
spec = lineage.get_spec("pixel_chars_v1.0.0")

# Rebuild with same spec
rebuilt_dataset = executor.build(spec)

# Verify fingerprint matches
assert rebuilt_dataset.fingerprint == "sha256:abc123..."
```

**Incremental rebuild:**
- If parent dataset unchanged → reuse cached intermediates
- If parent changed → full rebuild required
- Lineage tracks which builds are affected

---

## CI/CD Execution Flow

### Build Lifecycle

```
1. Parse Dataset Spec (JSON)
2. Validate Spec Schema
3. Compute Expected Version
4. Check if Already Built
   ├─ Yes → Skip or Verify
   └─ No  → Proceed
5. Enforce Determinism Settings
6. Orchestrate via IntentPlanExecuteOrchestrator
7. Capture Build Logs
8. Verify Output Hashes
9. Detect Regressions (if previous build exists)
10. Generate Manifest
11. Store Lineage Record
12. Publish Artifacts
13. Exit with Status Code
```

### Execution Modes

#### 1. Build Mode
**Purpose:** Generate new dataset from spec

```bash
dataset_cli build \
  --spec dataset_spec.json \
  --output-dir ./artifacts \
  --determinism strict \
  --publish s3://datasets/
```

**Behavior:**
- Check if dataset already exists (fingerprint match)
- If exists AND verify passed → skip build
- If not exists OR verify failed → full build
- Exit 0 on success, 1 on failure

#### 2. Verify Mode
**Purpose:** Check existing dataset matches spec

```bash
dataset_cli verify \
  --spec dataset_spec.json \
  --dataset-dir ./existing_dataset
```

**Behavior:**
- Load dataset manifest
- Recompute fingerprint
- Compare with manifest fingerprint
- Check all output files present + hashes match
- Exit 0 if verified, 1 if mismatch

#### 3. Rebuild Mode
**Purpose:** Reproduce specific version

```bash
dataset_cli rebuild \
  --dataset-id pixel_chars_v1.0.0 \
  --lineage-db ./lineage.db \
  --output-dir ./rebuild
```

**Behavior:**
- Load spec from lineage DB
- Set determinism seed from original build
- Rebuild dataset
- Compare fingerprint with original
- Exit 0 if exact match, 1 if drift detected

#### 4. Diff Mode
**Purpose:** Compare two dataset versions

```bash
dataset_cli diff \
  --dataset-a pixel_chars_v1.0.0 \
  --dataset-b pixel_chars_v1.1.0 \
  --output diff_report.json
```

**Behavior:**
- Load both manifests
- Compare frame counts
- Compare metadata schemas
- Compute pixel-level diff (if applicable)
- Generate diff report
- Exit 0 (always, diff is informational)

### Resource Budgets

**Time Budget:**
```json
{
  "max_build_time_seconds": 3600,
  "timeout_per_sample": 60,
  "warning_threshold_seconds": 2700
}
```

**Memory Budget:**
```json
{
  "max_memory_mb": 16384,
  "warning_threshold_mb": 12288
}
```

**Disk Budget:**
```json
{
  "max_output_size_gb": 100,
  "warning_threshold_gb": 80
}
```

**Enforcement:**
- Exceeded budget → build aborted
- Approaching budget → warning logged
- Budget tracking per-sample (PixelSynth) or per-module

### Exit Codes

```python
EXIT_SUCCESS = 0
EXIT_SPEC_INVALID = 1
EXIT_DETERMINISM_VIOLATION = 2
EXIT_REGRESSION_DETECTED = 3
EXIT_BUDGET_EXCEEDED = 4
EXIT_BUILD_FAILED = 5
EXIT_VERIFICATION_FAILED = 6
EXIT_ARTIFACT_PUBLISH_FAILED = 7
```

**CI Pipeline Integration:**
```yaml
# GitHub Actions
- name: Build Dataset
  run: dataset_cli build --spec pixel_chars.json --output artifacts/
  
- name: Check Exit Code
  if: failure()
  run: |
    if [ $? -eq 2 ]; then
      echo "❌ Determinism violation detected"
    elif [ $? -eq 3 ]; then
      echo "⚠️ Regression detected"
    fi
```

---

## Regression Detection Logic

### Types of Regressions

#### 1. Frame Count Regression
**Definition:** Number of output frames changed

**Detection:**
```python
prev_frame_count = prev_manifest["frame_count"]
curr_frame_count = curr_manifest["frame_count"]

if prev_frame_count != curr_frame_count:
    raise FrameCountRegression(
        f"Expected {prev_frame_count}, got {curr_frame_count}"
    )
```

**Severity:** BLOCKING (hard failure)

#### 2. Camera Matrix Drift
**Definition:** Camera transform changed beyond tolerance

**Detection:**
```python
prev_camera_matrix = prev_manifest["camera_matrix"]
curr_camera_matrix = curr_manifest["camera_matrix"]

diff = np.abs(prev_camera_matrix - curr_camera_matrix)
max_diff = np.max(diff)

if max_diff > CAMERA_EPSILON:
    raise CameraDriftRegression(
        f"Max drift: {max_diff} > {CAMERA_EPSILON}"
    )
```

**Severity:** BLOCKING (if determinism=strict)

#### 3. Pose Drift
**Definition:** Character joint angles drifted

**Detection:**
```python
prev_poses = load_poses(prev_dataset)
curr_poses = load_poses(curr_dataset)

for frame_idx in range(len(prev_poses)):
    joint_variance = compute_joint_variance(
        prev_poses[frame_idx],
        curr_poses[frame_idx]
    )
    
    if joint_variance > POSE_VARIANCE_THRESHOLD:
        raise PoseDriftRegression(
            f"Frame {frame_idx}: variance {joint_variance}"
        )
```

**Severity:** WARNING (if < 1.0°), BLOCKING (if > 1.0°)

#### 4. Pixel Variance
**Definition:** Rendered pixels changed

**Detection:**
```python
prev_images = load_images(prev_dataset)
curr_images = load_images(curr_dataset)

for frame_idx in range(len(prev_images)):
    mse = mean_squared_error(
        prev_images[frame_idx],
        curr_images[frame_idx]
    )
    
    if mse > PIXEL_MSE_THRESHOLD:
        raise PixelVarianceRegression(
            f"Frame {frame_idx}: MSE {mse}"
        )
```

**Severity:** WARNING (if < 0.001), BLOCKING (if > 0.01)

#### 5. Metadata Schema Drift
**Definition:** Output JSON schema changed

**Detection:**
```python
prev_schema = extract_schema(prev_manifest["metadata"])
curr_schema = extract_schema(curr_manifest["metadata"])

if prev_schema != curr_schema:
    raise SchemaRegressionRegression(
        f"Schema changed: {prev_schema} → {curr_schema}"
    )
```

**Severity:** BLOCKING (strict mode), WARNING (relaxed mode)

#### 6. Performance Regression
**Definition:** Build time increased significantly

**Detection:**
```python
prev_build_time = prev_manifest["build_time_seconds"]
curr_build_time = curr_manifest["build_time_seconds"]

regression_pct = (
    (curr_build_time - prev_build_time) / prev_build_time * 100
)

if regression_pct > PERF_REGRESSION_THRESHOLD:
    raise PerformanceRegression(
        f"Build time increased {regression_pct:.1f}%"
    )
```

**Severity:** WARNING (informational, not blocking)

### Regression Report

```json
{
  "regression_id": "reg_20260104_120000",
  "comparison": {
    "previous": "pixel_chars_v1.0.0",
    "current": "pixel_chars_v1.1.0"
  },
  "regressions_detected": [
    {
      "type": "pixel_variance",
      "severity": "warning",
      "frames_affected": [12, 23, 34],
      "max_mse": 0.0023,
      "threshold": 0.001,
      "details": "Minor lighting variance detected"
    }
  ],
  "blocking_issues": [],
  "recommended_action": "Review frames 12, 23, 34 for lighting drift",
  "passed": true
}
```

---

## JSON Schema Specifications

### 1. DatasetSpec (Input Contract)

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": [
    "dataset_name",
    "dataset_version",
    "intent",
    "target_engines",
    "source_assets",
    "pipeline_steps",
    "determinism_level",
    "output_formats"
  ],
  "properties": {
    "dataset_name": {
      "type": "string",
      "description": "Unique dataset identifier",
      "pattern": "^[a-z0-9_]+$"
    },
    "dataset_version": {
      "type": "string",
      "description": "Semantic version",
      "pattern": "^v\\d+\\.\\d+\\.\\d+$"
    },
    "intent": {
      "type": "string",
      "description": "Human-readable purpose"
    },
    "target_engines": {
      "type": "array",
      "items": {
        "type": "string",
        "enum": ["ML", "Unity", "Godot", "GameMaker", "Unreal", "Marketplace"]
      }
    },
    "source_assets": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "asset_path": {"type": "string"},
          "asset_type": {"type": "string", "enum": ["mesh", "texture", "armature"]},
          "fingerprint": {"type": "string", "pattern": "^sha256:[a-f0-9]{64}$"}
        }
      }
    },
    "pipeline_steps": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "module": {"type": "string"},
          "config": {"type": "object"}
        }
      }
    },
    "determinism_level": {
      "type": "string",
      "enum": ["strict", "relaxed"],
      "default": "strict"
    },
    "determinism_seed": {
      "type": "integer",
      "minimum": 0,
      "maximum": 4294967295,
      "default": 42
    },
    "ci_policy_profile": {
      "type": "object",
      "properties": {
        "max_build_time_seconds": {"type": "integer", "default": 3600},
        "max_memory_mb": {"type": "integer", "default": 16384},
        "max_output_size_gb": {"type": "integer", "default": 100}
      }
    },
    "output_formats": {
      "type": "array",
      "items": {
        "type": "string",
        "enum": ["png", "exr", "json", "fbx", "glb", "npz"]
      }
    },
    "storage_targets": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "type": {"type": "string", "enum": ["local", "s3", "gcs", "artifactory"]},
          "path": {"type": "string"}
        }
      }
    },
    "regression_thresholds": {
      "type": "object",
      "properties": {
        "camera_epsilon": {"type": "number", "default": 1e-6},
        "pose_variance_deg": {"type": "number", "default": 0.1},
        "pixel_mse": {"type": "number", "default": 0.001},
        "perf_regression_pct": {"type": "number", "default": 20.0}
      }
    }
  }
}
```

### 2. DatasetManifest (Output Contract)

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": [
    "dataset_id",
    "version",
    "fingerprint",
    "build_timestamp",
    "spec_hash",
    "determinism_verification",
    "output_inventory",
    "lineage"
  ],
  "properties": {
    "dataset_id": {
      "type": "string",
      "description": "Unique dataset identifier with version"
    },
    "version": {
      "type": "string",
      "pattern": "^v\\d+\\.\\d+\\.\\d+$"
    },
    "fingerprint": {
      "type": "string",
      "pattern": "^sha256:[a-f0-9]{64}$",
      "description": "Hash of spec + inputs + outputs"
    },
    "build_timestamp": {
      "type": "string",
      "format": "date-time"
    },
    "build_duration_seconds": {
      "type": "number"
    },
    "spec_hash": {
      "type": "string",
      "pattern": "^sha256:[a-f0-9]{64}$"
    },
    "input_asset_fingerprints": {
      "type": "array",
      "items": {"type": "string"}
    },
    "module_versions": {
      "type": "object",
      "additionalProperties": {"type": "string"}
    },
    "blender_version": {
      "type": "string"
    },
    "execution_plan_hash": {
      "type": "string"
    },
    "determinism_verification": {
      "type": "object",
      "properties": {
        "passed": {"type": "boolean"},
        "seed_used": {"type": "integer"},
        "expected_hash": {"type": "string"},
        "actual_hash": {"type": "string"},
        "violations": {"type": "array", "items": {"type": "string"}}
      }
    },
    "regression_comparison": {
      "type": ["object", "null"],
      "properties": {
        "compared_with": {"type": "string"},
        "regressions_detected": {"type": "array"},
        "blocking_issues": {"type": "array"},
        "passed": {"type": "boolean"}
      }
    },
    "output_inventory": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "filepath": {"type": "string"},
          "filetype": {"type": "string"},
          "size_bytes": {"type": "integer"},
          "hash": {"type": "string"}
        }
      }
    },
    "lineage": {
      "type": "object",
      "properties": {
        "parents": {"type": "array"},
        "children": {"type": "array"},
        "consumers": {"type": "array"}
      }
    },
    "resource_usage": {
      "type": "object",
      "properties": {
        "peak_memory_mb": {"type": "number"},
        "total_cpu_seconds": {"type": "number"},
        "disk_usage_gb": {"type": "number"}
      }
    }
  }
}
```

### 3. LineageRecord

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["dataset_id", "version", "fingerprint", "build_timestamp"],
  "properties": {
    "dataset_id": {"type": "string"},
    "version": {"type": "string"},
    "fingerprint": {"type": "string"},
    "build_timestamp": {"type": "string", "format": "date-time"},
    "spec_snapshot": {
      "type": "object",
      "description": "Full spec used for this build"
    },
    "parents": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "dataset_id": {"type": "string"},
          "fingerprint": {"type": "string"},
          "relationship": {"type": "string", "enum": ["derived_from", "augmented_from", "merged_from"]}
        }
      }
    },
    "children": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "dataset_id": {"type": "string"},
          "fingerprint": {"type": "string"},
          "relationship": {"type": "string", "enum": ["used_to_produce", "contributed_to"]}
        }
      }
    },
    "consumers": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "type": {"type": "string", "enum": ["ML", "Unity", "Godot", "GameMaker", "Unreal", "Marketplace"]},
          "project_id": {"type": "string"},
          "timestamp": {"type": "string", "format": "date-time"}
        }
      }
    },
    "rebuild_count": {
      "type": "integer",
      "description": "Number of times this exact version was rebuilt"
    },
    "last_verified": {
      "type": "string",
      "format": "date-time"
    }
  }
}
```

---

## Integration with MaySkull Ecosystem

### Relationship to IntentPlanExecuteOrchestrator

**DatasetMode sits ABOVE orchestrator:**
```
User Intent
    ↓
DeterministicDatasetCICDMode (enforces determinism + versioning)
    ↓
IntentPlanExecuteOrchestrator (executes pipeline)
    ↓
Blender Modules (PixelSynth, AssetQA, etc.)
```

**Integration Points:**
1. **Spec to Intent**: Dataset spec → parsed intent for orchestrator
2. **Determinism Injection**: Override orchestrator defaults with dataset seed/settings
3. **Output Capture**: Collect orchestrator outputs for manifest
4. **Failure Handling**: Dataset mode wraps orchestrator failures with regression context

### Module Override Behavior

When dataset mode is enabled:
- **PixelSynthCaptureModule**: Use determinism seed, disable random poses
- **AssetQALintModule**: Run in strict mode, no warnings-only
- **GameEngineValidationAgent**: Lock target engine from spec
- **ExternalMeshIngestModule**: Verify input fingerprints

### State & Policy Integration

**State Layer:**
- Store lineage records in MaySkull state DB
- Track dataset versions alongside asset versions

**Policy Layer:**
- Enforce CI budget policies (time, memory, disk)
- Block datasets exceeding organizational limits
- Require approval for major version bumps

---

## Extension Hooks

### 1. ML Training Pipeline Integration

**Use Case:** Consume dataset for model training

```python
# Training script
from blender_agent.dataset_cicd_mode import DatasetLoader

dataset = DatasetLoader.load("pixel_chars_v1.0.0")

# Verify dataset integrity
assert dataset.verify()

# Load samples
train_samples = dataset.get_samples(split="train")
val_samples = dataset.get_samples(split="val")

# Track dataset in experiment
experiment.log_dataset(
    dataset_id=dataset.id,
    fingerprint=dataset.fingerprint,
    lineage=dataset.lineage
)

# Train model
model.fit(train_samples, val_samples)
```

**Extension Hook:**
- `post_build_callback(dataset_manifest)`: Notify training pipeline
- `dataset_ready_webhook`: Trigger training on new dataset
- `mlflow_integration`: Auto-log dataset to MLflow

### 2. Game Asset Delivery

**Use Case:** Export dataset to Unity/Godot/GameMaker

```python
# Asset exporter
from blender_agent.dataset_cicd_mode import AssetExporter

exporter = AssetExporter(
    dataset="pixel_chars_v1.0.0",
    target_engine="Unity"
)

# Export with engine-specific formatting
unity_assets = exporter.export(
    format="unity_package",
    output_path="./UnityAssets/Characters.unitypackage"
)

# Generate manifest for Unity
unity_manifest = exporter.generate_unity_manifest(
    sprites=unity_assets,
    metadata=dataset.metadata
)
```

**Extension Hook:**
- `engine_export_plugins`: Register custom exporters
- `asset_transform_pipeline`: Apply engine-specific transforms
- `validation_rules`: Verify compatibility with target engine

### 3. Dataset Marketplace

**Use Case:** Publish dataset for sale/distribution

```python
# Marketplace publisher
from blender_agent.dataset_cicd_mode import MarketplacePublisher

publisher = MarketplacePublisher(
    marketplace="itch.io",
    credentials=credentials
)

# Publish with license
publisher.publish(
    dataset="pixel_chars_v1.0.0",
    license="CC-BY-4.0",
    price_usd=29.99,
    metadata={
        "tags": ["pixel", "characters", "sprites"],
        "description": "100 pixel character sprites",
        "sample_images": ["preview1.png", "preview2.png"]
    }
)
```

**Extension Hook:**
- `marketplace_adapters`: Support multiple platforms
- `licensing_enforcement`: Embed license in manifest
- `analytics_tracking`: Monitor downloads/usage

### 4. Future Learning Loops

**Use Case:** Feed dataset performance back to generation

```python
# Learning loop
from blender_agent.dataset_cicd_mode import LearningLoop

loop = LearningLoop(
    dataset="pixel_chars_v1.0.0",
    model="classifier_v2.0.0",
    metrics=["accuracy", "f1", "inference_time"]
)

# Train and evaluate
results = loop.train_and_evaluate()

# If performance regression detected
if results["accuracy"] < previous_results["accuracy"]:
    # Analyze dataset quality
    quality_report = loop.analyze_dataset_quality()
    
    # Suggest dataset improvements
    suggestions = loop.suggest_improvements(quality_report)
    
    # Automatically trigger dataset regeneration
    if suggestions["regenerate"]:
        new_spec = loop.generate_improved_spec(suggestions)
        executor.build(new_spec)
```

**Extension Hook:**
- `performance_feedback_loop`: Model metrics → dataset regeneration
- `quality_analyzer`: Detect dataset issues (label errors, distribution drift)
- `auto_improvement`: Generate improved dataset specs from failures

---

## Safety & Compliance

### Safety Mechanisms

1. **No Silent Rebuilds**: Every build logged and versioned
2. **No Mutable Datasets**: Datasets are immutable artifacts
3. **No Partial Success**: Build succeeds completely or fails completely
4. **Reproducibility Guaranteed**: Bit-for-bit reproduction or hard failure
5. **Audit Trail**: Complete lineage from source to consumer

### Compliance Features

1. **Provenance Tracking**: Every output traceable to inputs
2. **Version Control**: Git-like versioning for regulatory approval
3. **Determinism Proof**: Cryptographic verification of reproducibility
4. **Resource Auditing**: Time/memory/disk usage tracked
5. **Regression Prevention**: Automated regression detection

### Organizational Policies

**Policy Profiles:**
```json
{
  "development": {
    "determinism_level": "relaxed",
    "max_build_time_seconds": 7200,
    "regression_severity": "warning"
  },
  "staging": {
    "determinism_level": "strict",
    "max_build_time_seconds": 3600,
    "regression_severity": "blocking"
  },
  "production": {
    "determinism_level": "strict",
    "max_build_time_seconds": 1800,
    "regression_severity": "blocking",
    "require_approval": true
  }
}
```

---

## Performance Considerations

### Build Time Optimization

**Caching Strategy:**
- Cache intermediate outputs (e.g., ingested meshes)
- Cache keyed by (module, inputs, seed)
- Invalidate on module version change

**Parallel Execution:**
- Independent samples can be generated in parallel
- Determinism maintained via per-sample seed offset
- Resource pooling for Blender instances

**Incremental Builds:**
- Detect unchanged inputs (fingerprint match)
- Skip unchanged pipeline steps
- Only regenerate affected outputs

### Storage Optimization

**Compression:**
- PNG compression for sprites
- EXR compression for high-dynamic-range
- NPZ compression for ML datasets

**Deduplication:**
- Hash-based deduplication across versions
- Shared asset pool for common inputs
- Content-addressed storage

**Archival:**
- Cold storage for old versions
- S3 Glacier for compliance archives
- Manifest-only retention for ancient versions

---

## Future Roadmap

### v1.1 (Q1 2026)
- Distributed builds on render farms
- Kubernetes job orchestration
- WebUI for dataset management

### v1.2 (Q2 2026)
- Learning loop integration
- Auto-improvement from model feedback
- Dataset quality scoring

### v1.3 (Q3 2026)
- Multi-modal datasets (video + audio + text)
- Cross-engine validation
- Marketplace publishing automation

### v2.0 (Q4 2026)
- Adaptive sampling (smart frame selection)
- Neural dataset compression
- Federated dataset building

---

## Conclusion

**DeterministicDatasetCICDMode** transforms Blender dataset generation from:
- **Creative process** → **Build process**
- **Manual workflow** → **Automated pipeline**
- **Irreproducible "magic"** → **Deterministic compilation**
- **Folder hierarchies** → **Versioned artifacts**
- **Hope and pray** → **Verify and guarantee**

This system enables:
- ✅ ML teams to trust dataset provenance
- ✅ Game teams to rebuild assets identically
- ✅ Compliance teams to audit full lineage
- ✅ CI/CD teams to automate dataset delivery
- ✅ Future systems to learn from dataset performance

**Next Steps:**
1. Implement core schemas and enforcement
2. Integrate with IntentPlanExecuteOrchestrator
3. Build CI/CD templates
4. Test with real PixelSynth datasets
5. Deploy to production

---

**End of Architecture Document**
