# DeterministicDatasetCICDMode
## Production-Grade Dataset Generation Architecture

**System Role**: Principal ML Infrastructure Component  
**Version**: 1.0.0  
**Status**: Architecture Design  
**Owner**: MaySkull LLM Ecosystem  

---

## EXECUTIVE SUMMARY

`DeterministicDatasetCICDMode` transforms Blender from a creative tool into a deterministic data factory. It enforces reproducibility, versioning, and CI/CD compatibility for all dataset generation pipelines.

**Core Principle**: *If a dataset cannot be rebuilt bit-for-bit, it is invalid.*

---

## A) DATASET-AS-ARTIFACT PHILOSOPHY

### Paradigm Shift

Traditional view:
```
Blender → Art → Creative Output → One-off Asset
```

Production view:
```
Dataset Spec → Build Pipeline → Versioned Artifact → Reproducible Product
```

### Artifacts vs. Creative Outputs

| Aspect | Creative Output | Dataset Artifact |
|--------|----------------|------------------|
| **Reproducibility** | Optional | Mandatory |
| **Versioning** | File-based | Git-like |
| **Validation** | Subjective | Deterministic |
| **CI/CD** | N/A | First-class |
| **Lineage** | None | Full tracking |
| **Rollback** | N/A | Required |
| **Diffing** | Visual | Hash + Metadata |

### Dataset Types

1. **Training Datasets**: ML model consumption
2. **Validation Datasets**: Model evaluation benchmarks
3. **Asset Datasets**: Game engine delivery
4. **Benchmark Datasets**: Performance testing
5. **Derived Datasets**: Transformations of parent datasets

### Immutability Contract

Once published, a dataset version is **immutable**:
- Cannot be modified
- Can only be superseded
- Can be deprecated
- Can be rebuilt for verification
- Hash acts as fingerprint

---

## B) DETERMINISM ENFORCEMENT STRATEGY

### Determinism Levels

```python
class DeterminismLevel(Enum):
    STRICT = "strict"           # Bit-for-bit reproducibility
    REPRODUCIBLE = "reproducible"  # Statistical equivalence
    RELAXED = "relaxed"         # Best-effort determinism
```

### STRICT Mode Requirements

When `STRICT` mode is enabled:

#### 1. Random Seed Control
```python
{
  "global_seed": 42,
  "module_seeds": {
    "PixelSynthCaptureModule": 1337,
    "AssetQALintModule": 2001,
    "ExternalMeshIngestModule": 8080
  },
  "blender_seed": 42,
  "python_seed": 42
}
```

#### 2. Temporal Determinism
- Fixed frame step: No variable delta time
- Locked frame rate: 30 FPS enforced
- Ordered execution: No async/parallel operations
- Physics determinism: Sub-stepping locked

#### 3. Spatial Determinism
- Camera transforms: Locked to JSON definition
- Light positions: Immutable during run
- Object transforms: Seeded randomization only
- Bone poses: Recorded and locked

#### 4. Render Determinism
- Engine: Cycles only (Eevee is non-deterministic)
- Samples: Fixed count
- Denoising: Disabled (non-deterministic)
- GPU compute: Disabled (hardware variance)
- Tile order: Sequential
- Resolution: Locked

#### 5. Filesystem Determinism
- Write order: Alphabetical + frame sorted
- Timestamps: Normalized to build time
- Metadata: Sorted keys
- File permissions: Uniform

#### 6. Blender Feature Lockdown
Disabled features in STRICT mode:
- Adaptive sampling
- Light tree (non-deterministic acceleration)
- GPU denoising
- Time remapping
- Dynamic resolution
- Background jobs

### Enforcement Mechanism

```python
class DeterminismEnforcer:
    """Blocks non-deterministic operations at runtime"""
    
    def __init__(self, level: DeterminismLevel):
        self.level = level
        self.violations = []
    
    def validate_blender_settings(self, scene):
        """Audit Blender scene for non-deterministic config"""
        if scene.render.engine == 'BLENDER_EEVEE':
            raise DeterminismViolation("Eevee is non-deterministic")
        
        if scene.cycles.use_adaptive_sampling:
            raise DeterminismViolation("Adaptive sampling disabled")
    
    def lock_randomness(self):
        """Override all RNG sources"""
        random.seed(self.global_seed)
        np.random.seed(self.global_seed)
        bpy.context.scene.cycles.seed = self.blender_seed
    
    def validate_output_determinism(self, outputs: List[Path]):
        """Hash all outputs and verify against manifest"""
        for output in outputs:
            computed_hash = sha256_file(output)
            expected_hash = self.manifest.file_hashes[output.name]
            if computed_hash != expected_hash:
                raise DeterminismViolation(
                    f"{output.name}: hash mismatch"
                )
```

### Violation Handling

**STRICT Mode**: Hard failure, abort build  
**REPRODUCIBLE Mode**: Log warning, continue  
**RELAXED Mode**: Log info, continue  

---

## C) DATASET VERSIONING & LINEAGE MODEL

### Versioning Strategy

#### Semantic Versioning for Datasets

```
v<major>.<minor>.<patch>-<build>

v1.0.0-20260104T153022Z
```

- **Major**: Breaking schema changes
- **Minor**: Asset additions, policy changes
- **Patch**: Bug fixes, re-renders
- **Build**: Timestamp of build

#### Version Triggers

A new version is created when:
- Input assets change (fingerprint mismatch)
- Module versions update
- Blender version changes
- Execution plan modified
- Policy profile altered
- Manual version bump

### Lineage Tracking

#### Dataset Graph

```
DatasetNode {
  id: UUID
  version: SemanticVersion
  parent_ids: List[UUID]
  child_ids: List[UUID]
  derived_from: Optional[UUID]
  consumed_by: List[ConsumerRef]
}
```

#### Example Lineage Graph

```
[Base Dataset v1.0.0]
       |
       ├─→ [Training Split v1.0.0] → [Model v2.3]
       ├─→ [Validation Split v1.0.0]
       └─→ [Unity Asset Pack v1.0.0] → [Game Build v0.8]

[Base Dataset v1.1.0]
       |
       └─→ [Training Split v1.1.0] → [Model v2.4]
```

#### Lineage Operations

```python
class DatasetLineage:
    def create_version(self, spec: DatasetSpec) -> DatasetVersion:
        """Create new dataset version with lineage"""
        
    def derive_dataset(self, parent_id: UUID, transform: str):
        """Create derived dataset with parent link"""
        
    def get_ancestors(self, dataset_id: UUID) -> List[DatasetVersion]:
        """Walk lineage graph backwards"""
        
    def get_descendants(self, dataset_id: UUID):
        """Find all children datasets"""
        
    def verify_rebuild(self, dataset_id: UUID) -> bool:
        """Rebuild and compare hashes"""
```

### Storage Model

```
datasets/
  ├── registry.db              # SQLite lineage database
  ├── manifests/               # JSON manifests
  │   ├── dataset_v1.0.0.json
  │   └── dataset_v1.1.0.json
  └── artifacts/               # Immutable storage
      ├── dataset_v1.0.0/
      │   ├── frames/
      │   ├── metadata/
      │   └── .hash
      └── dataset_v1.1.0/
```

---

## D) CI/CD EXECUTION FLOW

### Build Pipeline Stages

```
┌─────────────────────────────────────────────────────────┐
│ Stage 1: Spec Validation                                │
├─────────────────────────────────────────────────────────┤
│ • Parse dataset spec JSON                               │
│ • Validate schema                                       │
│ • Check asset fingerprints                              │
│ • Verify module versions                                │
│ • Compute execution plan hash                           │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│ Stage 2: Environment Setup                              │
├─────────────────────────────────────────────────────────┤
│ • Initialize DeterministicDatasetCICDMode               │
│ • Lock random seeds                                     │
│ • Configure Blender scene                               │
│ • Validate determinism settings                         │
│ • Prepare output directory                              │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│ Stage 3: Asset Ingestion                                │
├─────────────────────────────────────────────────────────┤
│ • Load source assets                                    │
│ • Verify asset hashes                                   │
│ • Apply transformations                                 │
│ • Run asset QA lint                                     │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│ Stage 4: Dataset Generation                             │
├─────────────────────────────────────────────────────────┤
│ • Execute pipeline modules                              │
│ • Capture frames/poses/metadata                         │
│ • Write ordered outputs                                 │
│ • Log determinism checkpoints                           │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│ Stage 5: Validation & QA                                │
├─────────────────────────────────────────────────────────┤
│ • Verify frame count                                    │
│ • Hash all outputs                                      │
│ • Validate metadata schema                              │
│ • Run regression tests                                  │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│ Stage 6: Manifest Generation                            │
├─────────────────────────────────────────────────────────┤
│ • Generate dataset manifest                             │
│ • Record lineage                                        │
│ • Compute artifact hash                                 │
│ • Tag dataset version                                   │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│ Stage 7: Publishing                                     │
├─────────────────────────────────────────────────────────┤
│ • Upload to artifact storage                            │
│ • Update registry                                       │
│ • Emit build report                                     │
│ • Trigger downstream jobs                               │
└─────────────────────────────────────────────────────────┘
```

### Headless Execution

```bash
# Local CI
blender --background --python dataset_build.py -- \
  --spec dataset_spec.json \
  --mode deterministic \
  --ci-profile strict \
  --output ./artifacts

# Exit codes
# 0: Success
# 1: Spec validation failed
# 2: Determinism violation
# 3: Asset verification failed
# 4: Regression detected
# 5: Budget exceeded
```

### CI Configuration Examples

#### GitHub Actions
```yaml
name: Dataset Build

on:
  push:
    paths:
      - 'dataset_specs/**'
      - 'source_assets/**'

jobs:
  build-dataset:
    runs-on: ubuntu-latest
    container:
      image: mayskull/blender-deterministic:4.0
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Build Dataset
        run: |
          blender --background --python build_dataset.py -- \
            --spec dataset_specs/training_v1.json \
            --mode deterministic \
            --ci-profile strict
      
      - name: Upload Artifacts
        uses: actions/upload-artifact@v3
        with:
          name: dataset-artifacts
          path: ./artifacts/
      
      - name: Regression Check
        run: python check_regression.py --baseline v1.0.0
```

#### GitLab CI
```yaml
dataset:build:
  image: mayskull/blender-deterministic:4.0
  script:
    - blender --background --python build_dataset.py
  artifacts:
    paths:
      - artifacts/
    reports:
      junit: test-results.xml
  only:
    changes:
      - dataset_specs/**
```

### Budget Enforcement

```python
class BuildBudget:
    max_duration: int  # seconds
    max_frame_count: int
    max_output_size: int  # bytes
    max_memory: int  # MB
    
    def enforce(self):
        if self.elapsed_time > self.max_duration:
            raise BudgetExceeded("Time budget exceeded")
```

---

## E) REGRESSION DETECTION LOGIC

### Detection Categories

#### 1. Structural Regression
- Frame count mismatch
- Metadata schema change
- File count change
- Directory structure change

#### 2. Content Regression
- Pixel variance beyond threshold
- Camera matrix drift
- Pose drift (bone transforms)
- Bounding box drift

#### 3. Performance Regression
- Render time increase > 10%
- Memory usage increase > 15%
- File size change > 5%

#### 4. Metadata Regression
- Schema version mismatch
- Required fields missing
- Type violations

### Regression Rules

```python
class RegressionRule:
    name: str
    category: str
    threshold: float
    severity: str  # "error" | "warning" | "info"
    enabled: bool

REGRESSION_RULES = [
    RegressionRule(
        name="frame_count_exact",
        category="structural",
        threshold=0.0,
        severity="error",
        enabled=True
    ),
    RegressionRule(
        name="pixel_variance_l2",
        category="content",
        threshold=0.01,  # 1% variance allowed
        severity="warning",
        enabled=True
    ),
    RegressionRule(
        name="render_time_regression",
        category="performance",
        threshold=0.10,  # 10% slower allowed
        severity="warning",
        enabled=True
    )
]
```

### Diff Computation

```python
class DatasetDiff:
    def __init__(self, baseline: DatasetVersion, current: DatasetVersion):
        self.baseline = baseline
        self.current = current
        
    def compute_structural_diff(self) -> StructuralDiff:
        """Compare frame counts, file lists, directories"""
        
    def compute_content_diff(self) -> ContentDiff:
        """Compare pixel data, metadata values"""
        
    def compute_performance_diff(self) -> PerformanceDiff:
        """Compare timing, memory, file sizes"""
        
    def generate_report(self) -> RegressionReport:
        """Compile all diffs into report"""
```

### Example Regression Report

```json
{
  "comparison": {
    "baseline_version": "v1.0.0",
    "current_version": "v1.0.1",
    "timestamp": "2026-01-04T15:30:22Z"
  },
  "structural": {
    "frame_count_diff": 0,
    "file_count_diff": 0,
    "status": "PASS"
  },
  "content": {
    "pixel_variance": {
      "l2_norm": 0.0089,
      "max_pixel_diff": 3,
      "affected_frames": [12, 45, 89],
      "status": "PASS"
    },
    "camera_drift": {
      "max_translation_drift": 0.0001,
      "max_rotation_drift": 0.00005,
      "status": "PASS"
    }
  },
  "performance": {
    "render_time": {
      "baseline": 1234.5,
      "current": 1245.2,
      "change_percent": 0.87,
      "status": "PASS"
    },
    "memory_peak": {
      "baseline": 4096,
      "current": 4123,
      "change_percent": 0.66,
      "status": "PASS"
    }
  },
  "overall_status": "PASS",
  "violations": []
}
```

---

## F) JSON SCHEMAS

### 1. Dataset Specification Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "DatasetSpecification",
  "type": "object",
  "required": [
    "name",
    "version",
    "intent",
    "determinism_level",
    "source_assets",
    "pipeline_steps",
    "output_format"
  ],
  "properties": {
    "name": {
      "type": "string",
      "pattern": "^[a-z0-9_-]+$",
      "description": "Dataset identifier"
    },
    "version": {
      "type": "string",
      "pattern": "^v\\d+\\.\\d+\\.\\d+$",
      "description": "Semantic version"
    },
    "intent": {
      "type": "string",
      "enum": [
        "ml_training",
        "ml_validation",
        "game_asset",
        "benchmark",
        "derived"
      ]
    },
    "description": {
      "type": "string"
    },
    "target_consumers": {
      "type": "array",
      "items": {
        "type": "string",
        "enum": [
          "pytorch",
          "tensorflow",
          "unity",
          "godot",
          "unreal",
          "gamemaker"
        ]
      }
    },
    "determinism_level": {
      "type": "string",
      "enum": ["strict", "reproducible", "relaxed"]
    },
    "ci_policy_profile": {
      "type": "string",
      "description": "Reference to CI policy configuration"
    },
    "source_assets": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["path", "type", "hash"],
        "properties": {
          "path": {
            "type": "string",
            "description": "Asset file path"
          },
          "type": {
            "type": "string",
            "enum": ["mesh", "rig", "material", "texture", "scene"]
          },
          "hash": {
            "type": "string",
            "pattern": "^[a-f0-9]{64}$",
            "description": "SHA-256 hash"
          },
          "version": {
            "type": "string"
          }
        }
      }
    },
    "pipeline_steps": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["module", "config"],
        "properties": {
          "module": {
            "type": "string",
            "enum": [
              "PixelSynthCaptureModule",
              "AssetQALintModule",
              "GameEngineValidationAgent",
              "ExternalMeshIngestModule"
            ]
          },
          "version": {
            "type": "string"
          },
          "config": {
            "type": "object"
          },
          "seed": {
            "type": "integer",
            "description": "Module-specific random seed"
          }
        }
      }
    },
    "render_settings": {
      "type": "object",
      "properties": {
        "engine": {
          "type": "string",
          "enum": ["CYCLES"],
          "description": "Only Cycles supported in strict mode"
        },
        "samples": {
          "type": "integer",
          "minimum": 1
        },
        "resolution": {
          "type": "object",
          "properties": {
            "width": {"type": "integer"},
            "height": {"type": "integer"}
          }
        },
        "frame_range": {
          "type": "object",
          "properties": {
            "start": {"type": "integer"},
            "end": {"type": "integer"},
            "step": {"type": "integer", "default": 1}
          }
        }
      }
    },
    "random_seeds": {
      "type": "object",
      "properties": {
        "global_seed": {
          "type": "integer"
        },
        "blender_seed": {
          "type": "integer"
        },
        "python_seed": {
          "type": "integer"
        },
        "module_seeds": {
          "type": "object",
          "additionalProperties": {
            "type": "integer"
          }
        }
      }
    },
    "output_format": {
      "type": "object",
      "required": ["type"],
      "properties": {
        "type": {
          "type": "string",
          "enum": ["frames", "video", "poses", "metadata", "combined"]
        },
        "frame_format": {
          "type": "string",
          "enum": ["PNG", "EXR", "JPEG"]
        },
        "metadata_format": {
          "type": "string",
          "enum": ["JSON", "YAML", "COCO", "YOLO"]
        },
        "compression": {
          "type": "boolean"
        }
      }
    },
    "storage_targets": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "type": {
            "type": "string",
            "enum": ["local", "s3", "gcs", "azure"]
          },
          "path": {
            "type": "string"
          },
          "credentials_ref": {
            "type": "string"
          }
        }
      }
    },
    "budget": {
      "type": "object",
      "properties": {
        "max_duration_seconds": {
          "type": "integer"
        },
        "max_frame_count": {
          "type": "integer"
        },
        "max_output_size_mb": {
          "type": "integer"
        },
        "max_memory_mb": {
          "type": "integer"
        }
      }
    },
    "regression_rules": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "name": {"type": "string"},
          "category": {
            "type": "string",
            "enum": ["structural", "content", "performance", "metadata"]
          },
          "threshold": {"type": "number"},
          "severity": {
            "type": "string",
            "enum": ["error", "warning", "info"]
          },
          "enabled": {"type": "boolean"}
        }
      }
    },
    "parent_dataset_id": {
      "type": "string",
      "format": "uuid",
      "description": "For derived datasets"
    },
    "tags": {
      "type": "array",
      "items": {"type": "string"}
    },
    "metadata": {
      "type": "object",
      "description": "Arbitrary metadata"
    }
  }
}
```

### 2. Dataset Manifest Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "DatasetManifest",
  "type": "object",
  "required": [
    "dataset_id",
    "version",
    "build_timestamp",
    "spec_hash",
    "outputs",
    "determinism_report"
  ],
  "properties": {
    "dataset_id": {
      "type": "string",
      "format": "uuid"
    },
    "version": {
      "type": "string",
      "pattern": "^v\\d+\\.\\d+\\.\\d+-[0-9TZ]+$"
    },
    "name": {
      "type": "string"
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
      "pattern": "^[a-f0-9]{64}$",
      "description": "SHA-256 of dataset spec"
    },
    "execution_plan_hash": {
      "type": "string",
      "pattern": "^[a-f0-9]{64}$"
    },
    "environment": {
      "type": "object",
      "properties": {
        "blender_version": {"type": "string"},
        "python_version": {"type": "string"},
        "platform": {"type": "string"},
        "hostname": {"type": "string"},
        "module_versions": {
          "type": "object",
          "additionalProperties": {"type": "string"}
        }
      }
    },
    "source_assets": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "path": {"type": "string"},
          "hash": {"type": "string"},
          "size_bytes": {"type": "integer"}
        }
      }
    },
    "outputs": {
      "type": "object",
      "properties": {
        "frames": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "frame_number": {"type": "integer"},
              "file_path": {"type": "string"},
              "hash": {"type": "string"},
              "size_bytes": {"type": "integer"},
              "render_time_seconds": {"type": "number"}
            }
          }
        },
        "metadata_files": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "file_path": {"type": "string"},
              "hash": {"type": "string"},
              "size_bytes": {"type": "integer"}
            }
          }
        },
        "total_frame_count": {"type": "integer"},
        "total_size_bytes": {"type": "integer"}
      }
    },
    "determinism_report": {
      "type": "object",
      "required": ["level", "validated", "violations"],
      "properties": {
        "level": {
          "type": "string",
          "enum": ["strict", "reproducible", "relaxed"]
        },
        "validated": {
          "type": "boolean"
        },
        "violations": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "type": {"type": "string"},
              "message": {"type": "string"},
              "severity": {"type": "string"}
            }
          }
        },
        "random_seeds": {
          "type": "object"
        },
        "reproducibility_hash": {
          "type": "string",
          "description": "Composite hash of all outputs"
        }
      }
    },
    "regression_report": {
      "type": "object",
      "properties": {
        "baseline_version": {"type": "string"},
        "comparison_timestamp": {"type": "string"},
        "structural": {"type": "object"},
        "content": {"type": "object"},
        "performance": {"type": "object"},
        "overall_status": {
          "type": "string",
          "enum": ["PASS", "FAIL", "WARNING"]
        },
        "violations": {"type": "array"}
      }
    },
    "lineage": {
      "type": "object",
      "properties": {
        "parent_dataset_ids": {
          "type": "array",
          "items": {"type": "string"}
        },
        "child_dataset_ids": {
          "type": "array",
          "items": {"type": "string"}
        },
        "derived_from": {"type": "string"},
        "consumed_by": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "consumer_type": {"type": "string"},
              "consumer_id": {"type": "string"},
              "timestamp": {"type": "string"}
            }
          }
        }
      }
    },
    "performance_metrics": {
      "type": "object",
      "properties": {
        "total_render_time_seconds": {"type": "number"},
        "average_frame_time_seconds": {"type": "number"},
        "peak_memory_mb": {"type": "number"},
        "cpu_utilization_percent": {"type": "number"}
      }
    },
    "qa_report": {
      "type": "object",
      "properties": {
        "passed": {"type": "boolean"},
        "checks": {"type": "array"}
      }
    },
    "storage_locations": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "type": {"type": "string"},
          "url": {"type": "string"},
          "uploaded_at": {"type": "string"}
        }
      }
    },
    "tags": {
      "type": "array",
      "items": {"type": "string"}
    },
    "metadata": {
      "type": "object"
    }
  }
}
```

### 3. Lineage Record Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "DatasetLineageRecord",
  "type": "object",
  "required": [
    "dataset_id",
    "version",
    "created_at"
  ],
  "properties": {
    "dataset_id": {
      "type": "string",
      "format": "uuid"
    },
    "version": {
      "type": "string"
    },
    "name": {
      "type": "string"
    },
    "created_at": {
      "type": "string",
      "format": "date-time"
    },
    "created_by": {
      "type": "string"
    },
    "status": {
      "type": "string",
      "enum": ["active", "deprecated", "archived", "failed"]
    },
    "parent_datasets": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "dataset_id": {"type": "string"},
          "version": {"type": "string"},
          "relationship": {
            "type": "string",
            "enum": ["derived", "merged", "split", "augmented"]
          }
        }
      }
    },
    "child_datasets": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "dataset_id": {"type": "string"},
          "version": {"type": "string"},
          "created_at": {"type": "string"}
        }
      }
    },
    "consumers": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "consumer_type": {
            "type": "string",
            "enum": [
              "ml_model",
              "game_engine",
              "benchmark",
              "dataset_derived",
              "marketplace"
            ]
          },
          "consumer_id": {"type": "string"},
          "consumer_version": {"type": "string"},
          "consumed_at": {"type": "string"},
          "metadata": {"type": "object"}
        }
      }
    },
    "rebuild_history": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "rebuild_timestamp": {"type": "string"},
          "hash_match": {"type": "boolean"},
          "reason": {"type": "string"}
        }
      }
    },
    "manifest_hash": {
      "type": "string",
      "description": "Hash of the dataset manifest"
    },
    "artifact_url": {
      "type": "string",
      "format": "uri"
    },
    "size_bytes": {
      "type": "integer"
    },
    "frame_count": {
      "type": "integer"
    },
    "tags": {
      "type": "array",
      "items": {"type": "string"}
    }
  }
}
```

---

## G) EXAMPLE CI RUN OUTPUTS

### Successful Build

```
═══════════════════════════════════════════════════════════
  DETERMINISTIC DATASET BUILD
═══════════════════════════════════════════════════════════

Dataset: combat_training_dataset
Version: v1.2.0-20260104T153022Z
Mode: STRICT DETERMINISM

[Stage 1] Spec Validation
  ✓ Schema valid
  ✓ Source assets verified (5/5)
  ✓ Module versions compatible
  ✓ Execution plan hash: 8a3f2b...

[Stage 2] Environment Setup
  ✓ Blender 4.0.0
  ✓ DeterministicDatasetCICDMode initialized
  ✓ Random seeds locked: global=42
  ✓ Cycles configured (CPU only, 128 samples)
  ✓ Non-deterministic features disabled

[Stage 3] Asset Ingestion
  ✓ warrior_rig.fbx (hash match)
  ✓ arena_environment.blend (hash match)
  ✓ QA lint passed (0 errors, 2 warnings)

[Stage 4] Dataset Generation
  ✓ Frame 0-299 rendered
  ✓ Metadata captured (300 frames)
  ✓ Determinism checkpoints: 30/30 passed

[Stage 5] Validation & QA
  ✓ Frame count: 300 (expected 300)
  ✓ Output hashes computed
  ✓ Metadata schema valid
  ✓ No regressions detected

[Stage 6] Manifest Generation
  ✓ Manifest created: dataset_v1.2.0.json
  ✓ Lineage recorded
  ✓ Artifact hash: f7e9c4...

[Stage 7] Publishing
  ✓ Uploaded to s3://datasets/combat_training_dataset/v1.2.0/
  ✓ Registry updated
  ✓ Build report: build_report_20260104T153022Z.json

═══════════════════════════════════════════════════════════
  BUILD SUCCESSFUL
═══════════════════════════════════════════════════════════

Duration: 1834 seconds (30m 34s)
Frames: 300
Total Size: 2.4 GB
Reproducibility Hash: f7e9c45a8b3d...

Exit Code: 0
```

### Build with Regression Detection

```
═══════════════════════════════════════════════════════════
  DETERMINISTIC DATASET BUILD
═══════════════════════════════════════════════════════════

Dataset: combat_training_dataset
Version: v1.2.1-20260104T160522Z
Mode: STRICT DETERMINISM
Baseline: v1.2.0

[Stage 1-4] ... ✓ (omitted for brevity)

[Stage 5] Validation & QA
  ✓ Frame count: 300 (expected 300)
  ✓ Output hashes computed
  ✓ Metadata schema valid
  ⚠ Regression detected

[Regression Report]
  Baseline: v1.2.0
  Current: v1.2.1
  
  Structural: PASS
    Frame count: 300 → 300
    File count: 305 → 305
  
  Content: WARNING
    Pixel variance (L2): 0.0123 (threshold: 0.01)
    Affected frames: 45, 89, 134
    Max pixel diff: 7
    Status: EXCEEDS THRESHOLD
  
  Performance: PASS
    Render time: 1834s → 1798s (-1.96%)
    Memory: 4096MB → 4102MB (+0.15%)
  
  Overall: WARNING

[Stage 6-7] ... ✓

═══════════════════════════════════════════════════════════
  BUILD SUCCESSFUL WITH WARNINGS
═══════════════════════════════════════════════════════════

Exit Code: 0 (warnings non-blocking)
```

### Build Failure - Determinism Violation

```
═══════════════════════════════════════════════════════════
  DETERMINISTIC DATASET BUILD
═══════════════════════════════════════════════════════════

Dataset: combat_training_dataset
Version: v1.2.2-20260104T163022Z
Mode: STRICT DETERMINISM

[Stage 1] Spec Validation ✓

[Stage 2] Environment Setup
  ✓ Blender 4.0.0
  ✓ DeterministicDatasetCICDMode initialized
  ✗ Determinism validation FAILED

[DETERMINISM VIOLATIONS DETECTED]
  
  Error: Adaptive sampling enabled
    Location: Scene.cycles.use_adaptive_sampling
    Severity: BLOCKER
    
  Error: GPU compute requested
    Location: Scene.render.engine
    Device: CUDA
    Severity: BLOCKER
    
  Warning: Denoising enabled
    Location: Scene.cycles.use_denoising
    Severity: BLOCKER in STRICT mode

═══════════════════════════════════════════════════════════
  BUILD FAILED
═══════════════════════════════════════════════════════════

Reason: Determinism violations detected
Fix: Update dataset spec to disable non-deterministic features

Exit Code: 2
```

---

## H) EXTENSION HOOKS

### 1. ML Training Pipeline Integration

```python
class MLTrainingIntegration:
    """Hook for ML training pipelines"""
    
    def on_dataset_published(self, manifest: DatasetManifest):
        """Trigger when dataset is published"""
        
        # Auto-trigger retraining
        if self.should_retrain(manifest):
            self.trigger_training_job(
                dataset_id=manifest.dataset_id,
                model_config=self.model_config
            )
        
        # Register dataset with ML registry
        self.ml_registry.register_dataset(
            name=manifest.name,
            version=manifest.version,
            format="blender_synthetic",
            splits=self.auto_split_dataset(manifest)
        )
    
    def export_format_adapter(self, 
                             manifest: DatasetManifest,
                             target: str) -> Path:
        """Convert to ML framework format"""
        
        if target == "pytorch":
            return self.export_pytorch(manifest)
        elif target == "tensorflow":
            return self.export_tfrecord(manifest)
```

### 2. Game Asset Delivery

```python
class GameEngineDelivery:
    """Hook for game engine asset pipelines"""
    
    def on_dataset_ready(self, manifest: DatasetManifest):
        """Package for game engines"""
        
        for engine in manifest.target_consumers:
            if engine in ["unity", "godot", "unreal", "gamemaker"]:
                self.package_for_engine(manifest, engine)
    
    def package_for_engine(self, 
                          manifest: DatasetManifest,
                          engine: str):
        """Create engine-specific package"""
        
        # Unity: Create AssetBundle
        if engine == "unity":
            self.create_unity_assetbundle(manifest)
        
        # Godot: Create .pck
        elif engine == "godot":
            self.create_godot_package(manifest)
        
        # Unreal: Create .uasset
        elif engine == "unreal":
            self.create_unreal_package(manifest)
    
    def register_with_engine_store(self, package: Path):
        """Upload to engine asset store"""
        pass
```

### 3. Dataset Marketplace

```python
class DatasetMarketplace:
    """Hook for commercial dataset marketplace"""
    
    def on_dataset_approved(self, manifest: DatasetManifest):
        """Publish to marketplace"""
        
        # Generate preview images
        previews = self.generate_previews(manifest)
        
        # Create product listing
        listing = self.create_listing(
            name=manifest.name,
            version=manifest.version,
            description=manifest.metadata.get("description"),
            previews=previews,
            price=self.calculate_price(manifest),
            license=manifest.metadata.get("license")
        )
        
        # Upload to marketplace
        self.marketplace_api.publish(listing)
    
    def track_consumption(self, dataset_id: str, buyer_id: str):
        """Track dataset purchases and usage"""
        
        # Update lineage with commercial consumer
        self.lineage_tracker.add_consumer(
            dataset_id=dataset_id,
            consumer_type="marketplace_purchase",
            consumer_id=buyer_id,
            metadata={"purchase_timestamp": datetime.now()}
        )
```

### 4. Continuous Learning Loop

```python
class ContinuousLearningLoop:
    """Hook for active learning and dataset improvement"""
    
    def on_model_evaluation(self, 
                           model_id: str,
                           dataset_id: str,
                           metrics: dict):
        """Analyze model performance on dataset"""
        
        # Detect weak areas
        weak_classes = self.find_weak_classes(metrics)
        
        # Request dataset augmentation
        if weak_classes:
            self.request_dataset_update(
                parent_dataset_id=dataset_id,
                augmentation_strategy={
                    "focus_classes": weak_classes,
                    "additional_samples": 1000,
                    "variation_types": ["lighting", "pose", "background"]
                }
            )
    
    def on_dataset_derived(self, 
                          parent: DatasetManifest,
                          child: DatasetManifest):
        """Track dataset evolution"""
        
        # Compare performance
        parent_metrics = self.get_metrics(parent.dataset_id)
        child_metrics = self.get_metrics(child.dataset_id)
        
        if child_metrics["accuracy"] > parent_metrics["accuracy"]:
            # Child is better, promote
            self.promote_dataset(child.dataset_id)
        
        # Store learning feedback
        self.feedback_db.store(
            parent_id=parent.dataset_id,
            child_id=child.dataset_id,
            improvement=child_metrics["accuracy"] - parent_metrics["accuracy"]
        )
```

### 5. Multi-Modal Dataset Federation

```python
class DatasetFederation:
    """Hook for multi-modal dataset combination"""
    
    def federate_datasets(self, 
                         dataset_ids: List[str],
                         federation_strategy: str) -> str:
        """Combine multiple datasets"""
        
        # Load manifests
        manifests = [self.load_manifest(id) for id in dataset_ids]
        
        # Validate compatibility
        if not self.validate_compatibility(manifests):
            raise IncompatibleDatasetsError()
        
        # Create federated dataset spec
        fed_spec = self.create_federated_spec(
            parent_manifests=manifests,
            strategy=federation_strategy  # "merge" | "interleave" | "split"
        )
        
        # Build federated dataset
        fed_dataset_id = self.build_dataset(fed_spec)
        
        # Track lineage
        self.lineage_tracker.record_federation(
            federated_id=fed_dataset_id,
            source_ids=dataset_ids
        )
        
        return fed_dataset_id
```

---

## INTEGRATION REQUIREMENTS

### System Layer Integration

```
┌──────────────────────────────────────────────────────┐
│         DeterministicDatasetCICDMode                 │
│                 (New Layer)                          │
├──────────────────────────────────────────────────────┤
│ • Determinism enforcement                            │
│ • Versioning & lineage                               │
│ • CI/CD orchestration                                │
│ • Regression detection                               │
└─────────────────┬────────────────────────────────────┘
                  │
                  ↓
┌──────────────────────────────────────────────────────┐
│      IntentPlanExecuteOrchestrator                   │
│            (Existing)                                │
├──────────────────────────────────────────────────────┤
│ • Intent parsing                                     │
│ • Execution planning                                 │
│ • Module coordination                                │
└─────────────────┬────────────────────────────────────┘
                  │
        ┌─────────┴─────────┬─────────────┬─────────┐
        ↓                   ↓             ↓         ↓
┌───────────────┐  ┌─────────────┐  ┌──────────┐  ┌────────┐
│ PixelSynth    │  │ AssetQALint │  │ GameEng  │  │ Mesh   │
│ Capture       │  │ Module      │  │ Valid    │  │ Ingest │
└───────────────┘  └─────────────┘  └──────────┘  └────────┘
```

### Module Behavior Override

When `DeterministicDatasetCICDMode` is enabled:

1. **Override random sources**
   - Inject controlled seeds
   - Block uncontrolled randomness
   
2. **Lock temporal behavior**
   - Disable variable frame times
   - Enforce synchronous execution
   
3. **Validate outputs**
   - Hash every output file
   - Verify against manifest
   
4. **Block unsafe operations**
   - Prevent GPU usage
   - Disable adaptive features
   
5. **Enforce write order**
   - Alphabetical + frame sorted
   - Deterministic timestamps

### State & Policy Integration

```python
# Mode activation
mayskull_state.activate_mode("DeterministicDatasetCICD")

# Policy enforcement
policy_engine.enforce_policy("dataset_determinism_strict")

# Audit trail
audit_log.record_mode_activation(
    mode="DeterministicDatasetCICD",
    user=current_user,
    timestamp=now()
)
```

---

## IMPLEMENTATION ROADMAP

### Phase 1: Core Infrastructure (Weeks 1-2)
- [ ] Determinism enforcer module
- [ ] Dataset spec validator
- [ ] Basic versioning system
- [ ] File hash utilities

### Phase 2: CI/CD Integration (Weeks 3-4)
- [ ] Headless execution wrapper
- [ ] Exit code standardization
- [ ] Build report generator
- [ ] Artifact publishing

### Phase 3: Regression System (Weeks 5-6)
- [ ] Diff computation engine
- [ ] Regression rule engine
- [ ] Baseline comparison
- [ ] Report generation

### Phase 4: Lineage Tracking (Weeks 7-8)
- [ ] SQLite lineage database
- [ ] Graph traversal APIs
- [ ] Consumer tracking
- [ ] Rebuild verification

### Phase 5: Extension Hooks (Weeks 9-10)
- [ ] ML pipeline integration
- [ ] Game engine adapters
- [ ] Marketplace hooks
- [ ] Learning loop feedback

---

## CRITICAL SUCCESS METRICS

1. **Reproducibility Rate**: 100% bit-for-bit match on rebuild
2. **CI Build Time**: < 5min overhead vs non-deterministic
3. **Regression Detection Accuracy**: > 99%
4. **Lineage Tracking Coverage**: 100% of dataset operations
5. **Adoption Rate**: Used for all production datasets

---

## FINAL NOTES

This system transforms Blender from a creative tool into a **deterministic data factory**.

**Key Principles**:
- Reproducibility is non-negotiable
- Datasets are build artifacts, not files
- Lineage is mandatory
- CI/CD is first-class
- Violations cause hard failures

**Not Supported**:
- Creative workflows (use normal Blender)
- Non-deterministic features (Eevee, GPU, etc)
- Manual dataset modifications
- Undocumented lineage

**Philosophy**:
*If you can't rebuild it, you can't trust it.*

---

**Document Version**: 1.0.0  
**Last Updated**: 2026-01-04  
**Status**: Architecture Complete, Ready for Implementation  
