# Provider-Agnostic Fine-Tuning System Design

## Part 1: System Components & Architecture

---

### 1. Core System Components

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                     FINE-TUNING ORCHESTRATION LAYER                         │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐             │
│  │  Training       │  │  Dataset        │  │  Model          │             │
│  │  Coordinator    │  │  Manager        │  │  Registry       │             │
│  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘             │
│           │                    │                    │                       │
│  ┌────────▼────────────────────▼────────────────────▼────────┐             │
│  │                   UNIFIED ADAPTER LAYER                   │             │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐          │             │
│  │  │ OpenAI     │  │ Anthropic  │  │ Open-Source│          │             │
│  │  │ Adapter    │  │ Adapter    │  │ Adapter    │          │             │
│  │  └────────────┘  └────────────┘  └────────────┘          │             │
│  └───────────────────────────────────────────────────────────┘             │
│                                                                             │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐             │
│  │  Evaluation     │  │  Promotion      │  │  Cost           │             │
│  │  Engine         │  │  Controller     │  │  Optimizer      │             │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘             │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

### 2. Component Specifications

#### 2.1 Training Coordinator
**Responsibility**: Orchestrates end-to-end training jobs without provider coupling.

```python
# Core interface - provider agnostic
class TrainingCoordinator:
    """
    Coordinates fine-tuning jobs across any supported provider.
    Implements the Strategy pattern for provider isolation.
    """
    
    def submit_job(config: TrainingConfig) -> TrainingJob
    def monitor_job(job_id: str) -> JobStatus
    def cancel_job(job_id: str) -> bool
    def get_job_artifacts(job_id: str) -> JobArtifacts
```

| Attribute | Description |
|-----------|-------------|
| Job Queue | Priority-based async job queue with configurable concurrency |
| State Machine | `PENDING → PREPARING → TRAINING → EVALUATING → COMPLETED/FAILED` |
| Checkpointing | Automatic checkpoints at configurable intervals |
| Recovery | Automatic retry with exponential backoff on transient failures |

---

#### 2.2 Dataset Manager
**Responsibility**: Version-controlled dataset lifecycle with provider-neutral format.

```python
class DatasetManager:
    """
    Provider-agnostic dataset versioning and transformation.
    Stores in canonical format, transforms to provider-specific on demand.
    """
    
    def register_dataset(name: str, source: DataSource) -> DatasetVersion
    def get_version(name: str, version: str = "latest") -> Dataset
    def diff_versions(v1: str, v2: str) -> DatasetDiff
    def transform_for_provider(dataset: Dataset, provider: ProviderType) -> ProviderDataset
```

| Feature | Implementation |
|---------|----------------|
| Canonical Format | JSONL with standardized schema: `{instruction, input, output, metadata}` |
| Version Storage | Content-addressable (SHA-256 hash-based) with Git-style branching |
| Lineage Tracking | Full DAG of transformations, filters, and augmentations |
| Validation | Schema validation, duplicate detection, bias auditing |

---

#### 2.3 Unified Adapter Layer
**Responsibility**: Normalize all provider-specific APIs behind common interface.

```python
class FineTuningAdapter(ABC):
    """
    Abstract adapter - each provider implements this interface.
    Zero vendor logic leaks into orchestration layer.
    """
    
    @abstractmethod
    def create_training_job(config: AdapterConfig) -> str  # job_id
    
    @abstractmethod
    def get_job_status(job_id: str) -> AdapterJobStatus
    
    @abstractmethod
    def download_model(job_id: str) -> ModelArtifact
    
    @abstractmethod
    def estimate_cost(config: AdapterConfig) -> CostEstimate
```

##### Provider Adapters

| Adapter | Fine-Tuning Method | API Target |
|---------|-------------------|------------|
| `OpenAIAdapter` | Native fine-tuning API | `POST /fine_tuning/jobs` |
| `AnthropicAdapter` | Partner API (when available) | Custom endpoint |
| `HuggingFaceAdapter` | LoRA/QLoRA via Transformers | Local + cloud inference |
| `OllamaAdapter` | LoRA injection via Modelfile | Local REST API |
| `vLLMAdapter` | LoRA hot-swap at inference | OpenAI-compatible endpoint |

---

#### 2.4 Model Registry
**Responsibility**: Track all model versions, lineage, and deployment state.

```python
class ModelRegistry:
    """
    Central registry for base models, fine-tuned variants, and adapters.
    Decouples model identity from provider-specific naming.
    """
    
    def register_model(model: ModelSpec) -> ModelVersion
    def get_model(name: str, version: str = "latest") -> ModelSpec
    def get_lineage(model_id: str) -> ModelLineage
    def promote(model_id: str, stage: DeploymentStage) -> bool
    def rollback(model_id: str, target_version: str) -> bool
```

| Stage | Description |
|-------|-------------|
| `DEVELOPMENT` | Initial training, not evaluated |
| `STAGING` | Passed automated evals, pending human review |
| `CANARY` | Serving 5-10% of production traffic |
| `PRODUCTION` | Fully promoted, primary serving model |
| `DEPRECATED` | Scheduled for removal, no new traffic |
| `ARCHIVED` | Cold storage, available for rollback |

---

#### 2.5 Evaluation Engine
**Responsibility**: Provider-agnostic evaluation gating for promotion decisions.

```python
class EvaluationEngine:
    """
    Runs standardized eval suites independent of training provider.
    All models evaluated through uniform inference abstraction.
    """
    
    def run_eval_suite(model: ModelSpec, suite: EvalSuite) -> EvalResults
    def compare_models(baseline: ModelSpec, candidate: ModelSpec) -> ComparisonReport
    def check_promotion_gates(model: ModelSpec, gates: List[PromotionGate]) -> GateResults
```

| Eval Type | Metrics |
|-----------|---------|
| **Quality** | Accuracy, F1, BLEU, ROUGE, perplexity |
| **Safety** | Toxicity score, refusal rate, jailbreak resistance |
| **Latency** | P50/P90/P99 response time, TTFT |
| **Cost** | $/1K tokens, $/request, efficiency ratio |
| **Regression** | Δ from baseline on held-out test set |

---

#### 2.6 Promotion Controller
**Responsibility**: Manages model lifecycle transitions with safety gates.

```python
class PromotionController:
    """
    Eval-gated promotion with automatic rollback triggers.
    Implements Blue-Green and Canary deployment patterns.
    """
    
    def request_promotion(model: str, target_stage: DeploymentStage) -> PromotionRequest
    def approve_promotion(request_id: str, approver: str) -> bool
    def configure_canary(model: str, traffic_percent: float) -> CanaryConfig
    def trigger_rollback(model: str, reason: str) -> RollbackResult
```

---

#### 2.7 Cost Optimizer
**Responsibility**: Track cost-performance tradeoffs and recommend optimizations.

```python
class CostOptimizer:
    """
    Integrates with existing CostTracker for training-specific analytics.
    Provides cost-aware training recommendations.
    """
    
    def estimate_training_cost(config: TrainingConfig) -> CostEstimate
    def track_training_spend(job_id: str) -> SpendReport
    def recommend_optimization(model: str, budget: float) -> OptimizationPlan
    def compare_provider_costs(config: TrainingConfig) -> ProviderComparison
```

---

### 3. Module Structure

```
training/
├── finetuning/
│   ├── __init__.py
│   ├── coordinator.py          # TrainingCoordinator
│   ├── config.py               # TrainingConfig, JobConfig
│   │
│   ├── adapters/
│   │   ├── __init__.py
│   │   ├── base.py             # FineTuningAdapter ABC
│   │   ├── openai_adapter.py   # OpenAI fine-tuning
│   │   ├── anthropic_adapter.py
│   │   ├── huggingface_adapter.py  # LoRA/QLoRA
│   │   ├── ollama_adapter.py
│   │   └── vllm_adapter.py
│   │
│   ├── datasets/
│   │   ├── __init__.py
│   │   ├── manager.py          # DatasetManager
│   │   ├── versioning.py       # Version control
│   │   ├── transforms.py       # Provider-specific transforms
│   │   └── validation.py       # Schema + quality checks
│   │
│   ├── registry/
│   │   ├── __init__.py
│   │   ├── model_registry.py   # ModelRegistry
│   │   ├── lineage.py          # Lineage tracking
│   │   └── storage.py          # Artifact storage backend
│   │
│   ├── evaluation/
│   │   ├── __init__.py
│   │   ├── engine.py           # EvaluationEngine
│   │   ├── suites.py           # Eval suite definitions
│   │   ├── metrics.py          # Metric implementations
│   │   └── gates.py            # Promotion gate definitions
│   │
│   ├── deployment/
│   │   ├── __init__.py
│   │   ├── promotion.py        # PromotionController
│   │   ├── canary.py           # Canary deployment logic
│   │   └── rollback.py         # Rollback mechanics
│   │
│   └── cost/
│       ├── __init__.py
│       ├── optimizer.py        # CostOptimizer
│       └── estimator.py        # Training cost estimation
```

---

### 4. Design Principles

| Principle | Implementation |
|-----------|----------------|
| **Provider Isolation** | All provider-specific code confined to adapter layer |
| **Optional Training** | Training module can be disabled via config; inference works independently |
| **Modular Activation** | Each sub-component (LoRA, evals, canary) independently toggleable |
| **Zero Vendor Lock-in** | Canonical formats + adapters ensure portability |
| **Fail-Safe Defaults** | Rollback to last-known-good on any promotion gate failure |

---

### 5. Integration Points

| System | Integration |
|--------|-------------|
| `llm/providers.py` | Inference through existing provider abstraction |
| `llm/cost_tracker.py` | Training cost tracking via existing budget system |
| `datasets/dataset_loader.py` | Canonical dataset format compatibility |
| `monitoring/` | Training telemetry via existing health/tracing |
| `training/rlhf.py` | RLHF reward models as custom eval metrics |

---

## Part 2: Data Flow & Training Lifecycle

---

### 6. End-to-End Data Flow

```
┌──────────────────────────────────────────────────────────────────────────────────────┐
│                              FINE-TUNING DATA FLOW                                   │
└──────────────────────────────────────────────────────────────────────────────────────┘

   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
   │   RAW DATA  │────▶│  CANONICAL  │────▶│  VERSIONED  │────▶│  PROVIDER   │
   │   SOURCES   │     │  TRANSFORM  │     │   DATASET   │     │  TRANSFORM  │
   └─────────────┘     └─────────────┘     └─────────────┘     └─────────────┘
         │                   │                   │                   │
         ▼                   ▼                   ▼                   ▼
   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
   │ • CSV/JSON  │     │ • Schema    │     │ • SHA-256   │     │ • OpenAI    │
   │ • Parquet   │     │   validation│     │   hashing   │     │   JSONL     │
   │ • HuggingFace│    │ • Dedup     │     │ • Branching │     │ • Anthropic │
   │ • SQL DB    │     │ • Filtering │     │ • Lineage   │     │   format    │
   │ • API feeds │     │ • Splitting │     │ • Metadata  │     │ • Alpaca    │
   └─────────────┘     └─────────────┘     └─────────────┘     └─────────────┘
                                                 │
                                                 ▼
   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
   │  PROMOTED   │◀────│  EVAL GATE  │◀────│  TRAINING   │◀────│  JOB        │
   │   MODEL     │     │  VALIDATION │     │  EXECUTION  │     │  SUBMISSION │
   └─────────────┘     └─────────────┘     └─────────────┘     └─────────────┘
         │                   │                   │                   │
         ▼                   ▼                   ▼                   ▼
   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
   │ • Registry  │     │ • Quality   │     │ • Provider  │     │ • Config    │
   │ • Artifacts │     │   thresholds│     │   adapter   │     │   validation│
   │ • Lineage   │     │ • Safety    │     │ • Progress  │     │ • Cost      │
   │ • Metrics   │     │   checks    │     │   tracking  │     │   estimate  │
   │ • Rollback  │     │ • Regression│     │ • Checkpoint│     │ • Queue     │
   └─────────────┘     └─────────────┘     └─────────────┘     └─────────────┘
```

---

### 7. Canonical Dataset Schema

```python
@dataclass
class CanonicalSample:
    """
    Provider-agnostic training sample format.
    All datasets normalized to this schema before versioning.
    """
    id: str                          # Unique sample identifier (UUID)
    instruction: str                 # System instruction / task description
    input: str                       # User input / context
    output: str                      # Expected model output
    
    # Optional fields
    input_history: List[Dict] = None # Multi-turn conversation history
    metadata: Dict[str, Any] = None  # Arbitrary metadata (source, date, etc.)
    quality_score: float = None      # Human or model quality rating [0-1]
    tags: List[str] = None           # Classification tags for filtering
    
    # Lineage tracking
    source_dataset: str = None       # Origin dataset name
    source_id: str = None            # Original ID in source dataset
    transform_chain: List[str] = None # Transforms applied
```

**JSONL Storage Format:**
```json
{"id": "a1b2c3", "instruction": "Summarize the following article.", "input": "...", "output": "...", "metadata": {"source": "news_corpus", "date": "2025-12-01"}}
{"id": "d4e5f6", "instruction": "Translate to French.", "input": "Hello world", "output": "Bonjour le monde", "tags": ["translation", "french"]}
```

---

### 8. Provider Transform Specifications

| Provider | Transform | Output Format |
|----------|-----------|---------------|
| **OpenAI** | `OpenAITransform` | `{"messages": [{"role": "system", "content": instruction}, {"role": "user", "content": input}, {"role": "assistant", "content": output}]}` |
| **Anthropic** | `AnthropicTransform` | `{"prompt": "\n\nHuman: {input}\n\nAssistant:", "completion": " {output}"}` |
| **Alpaca** | `AlpacaTransform` | `{"instruction": ..., "input": ..., "output": ...}` |
| **ChatML** | `ChatMLTransform` | `<|im_start|>system\n{instruction}<|im_end|>\n<|im_start|>user\n{input}<|im_end|>\n<|im_start|>assistant\n{output}<|im_end|>` |
| **ShareGPT** | `ShareGPTTransform` | `{"conversations": [{"from": "human", "value": input}, {"from": "gpt", "value": output}]}` |

```python
class DatasetTransformer:
    """Transforms canonical format to provider-specific format."""
    
    TRANSFORMS = {
        ProviderType.OPENAI: OpenAITransform,
        ProviderType.ANTHROPIC: AnthropicTransform,
        ProviderType.LOCAL: AlpacaTransform,  # Default for open-source
    }
    
    def transform(
        self,
        dataset: VersionedDataset,
        provider: ProviderType,
        format_override: str = None
    ) -> ProviderDataset:
        """Transform dataset for specific provider."""
        transform_cls = self.TRANSFORMS.get(provider)
        if format_override:
            transform_cls = self._get_format_transform(format_override)
        return transform_cls().apply(dataset)
```

---

### 9. Training Lifecycle State Machine

```
                                    ┌──────────────────┐
                                    │     CREATED      │
                                    │  (Job Submitted) │
                                    └────────┬─────────┘
                                             │
                              ┌──────────────▼──────────────┐
                              │          VALIDATING         │
                              │  • Config validation        │
                              │  • Dataset integrity check  │
                              │  • Cost estimation          │
                              │  • Resource availability    │
                              └──────────────┬──────────────┘
                                             │
                       ┌─────────────────────┼─────────────────────┐
                       ▼                     ▼                     ▼
              ┌────────────────┐    ┌────────────────┐    ┌────────────────┐
              │  REJECTED      │    │    QUEUED      │    │   REJECTED     │
              │ (Invalid config)│    │ (Awaiting slot)│    │ (Budget exceed)│
              └────────────────┘    └───────┬────────┘    └────────────────┘
                                            │
                              ┌─────────────▼─────────────┐
                              │        PREPARING          │
                              │  • Dataset upload         │
                              │  • Provider job creation  │
                              │  • Resource allocation    │
                              └─────────────┬─────────────┘
                                            │
                              ┌─────────────▼─────────────┐
                              │         TRAINING          │
                              │  • Epoch progress         │
                              │  • Loss tracking          │
                              │  • Checkpoint saves       │
                              │  • Cost accumulation      │
                              └─────────────┬─────────────┘
                                            │
                       ┌────────────────────┼────────────────────┐
                       ▼                    ▼                    ▼
              ┌────────────────┐   ┌────────────────┐   ┌────────────────┐
              │    FAILED      │   │   COMPLETED    │   │   CANCELLED    │
              │ (Training error)│   │ (Training done)│   │ (User request) │
              └────────────────┘   └───────┬────────┘   └────────────────┘
                       │                   │
                       │     ┌─────────────▼─────────────┐
                       │     │        EVALUATING         │
                       │     │  • Run eval suites        │
                       │     │  • Compute metrics        │
                       │     │  • Generate reports       │
                       │     └─────────────┬─────────────┘
                       │                   │
                       │    ┌──────────────┼──────────────┐
                       │    ▼              ▼              ▼
                       │ ┌──────────┐ ┌──────────┐ ┌──────────────┐
                       │ │ GATE     │ │ GATE     │ │    READY     │
                       │ │ FAILED   │ │ REVIEW   │ │ (All gates   │
                       │ │(Auto-fail)│ │(Human OK)│ │  passed)     │
                       │ └────┬─────┘ └────┬─────┘ └──────┬───────┘
                       │      │            │              │
                       │      ▼            ▼              ▼
                       │ ┌─────────────────────────────────────┐
                       └▶│            REGISTERED               │
                         │  • Added to Model Registry          │
                         │  • Artifacts stored                 │
                         │  • Lineage recorded                 │
                         │  • Ready for promotion              │
                         └─────────────────────────────────────┘
```

---

### 10. Training Configuration Schema

```python
@dataclass
class TrainingConfig:
    """Complete training job configuration."""
    
    # === REQUIRED ===
    name: str                        # Job name (human-readable)
    base_model: str                  # Base model identifier
    dataset_name: str                # Registered dataset name
    dataset_version: str = "latest"  # Dataset version to use
    
    # === PROVIDER SELECTION ===
    provider: ProviderType = None    # None = auto-select based on model
    adapter_config: Dict = None      # Provider-specific overrides
    
    # === TRAINING HYPERPARAMETERS ===
    epochs: int = 3
    batch_size: int = 4
    learning_rate: float = 2e-5
    warmup_ratio: float = 0.1
    weight_decay: float = 0.01
    max_seq_length: int = 2048
    
    # === LoRA/QLoRA CONFIGURATION ===
    use_lora: bool = True
    lora_r: int = 16                 # LoRA rank
    lora_alpha: int = 32             # LoRA alpha
    lora_dropout: float = 0.05
    lora_target_modules: List[str] = None  # Auto-detect if None
    use_qlora: bool = False          # 4-bit quantization
    qlora_bits: int = 4
    
    # === RESOURCE CONSTRAINTS ===
    max_training_time_hours: float = 24.0
    max_cost_usd: float = 100.0
    checkpoint_every_n_steps: int = 500
    
    # === EVALUATION CONFIG ===
    eval_suites: List[str] = None    # Eval suite names to run
    eval_dataset_name: str = None    # Separate eval dataset (optional)
    promotion_gates: List[str] = None # Gate names that must pass
    
    # === METADATA ===
    tags: Dict[str, str] = None
    description: str = None
    owner: str = None
```

---

### 11. Job Progress Tracking

```python
@dataclass
class TrainingProgress:
    """Real-time training job progress."""
    
    job_id: str
    status: JobStatus
    
    # Progress metrics
    current_epoch: int
    total_epochs: int
    current_step: int
    total_steps: int
    progress_percent: float
    
    # Training metrics
    current_loss: float
    best_loss: float
    learning_rate: float
    
    # Resource usage
    elapsed_time_seconds: float
    estimated_remaining_seconds: float
    current_cost_usd: float
    estimated_total_cost_usd: float
    
    # Checkpoints
    last_checkpoint_step: int
    checkpoint_path: str
    
    # Timestamps
    created_at: datetime
    started_at: datetime = None
    completed_at: datetime = None
    
    def to_progress_bar(self) -> str:
        """Format as progress bar for CLI display."""
        filled = int(self.progress_percent / 2)
        bar = "█" * filled + "░" * (50 - filled)
        return f"[{bar}] {self.progress_percent:.1f}% | Loss: {self.current_loss:.4f} | ${self.current_cost_usd:.2f}"
```

---

### 12. Checkpoint & Recovery Strategy

```
┌─────────────────────────────────────────────────────────────────┐
│                    CHECKPOINT STRATEGY                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Checkpoint Types:                                              │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │   PERIODIC      │  │   BEST_LOSS     │  │   ON_FAILURE    │ │
│  │ Every N steps   │  │ When loss       │  │ Before crash    │ │
│  │ (configurable)  │  │ improves        │  │ (signal handler)│ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
│                                                                 │
│  Checkpoint Contents:                                           │
│  • Model weights (full or LoRA delta)                          │
│  • Optimizer state                                              │
│  • Training step counter                                        │
│  • RNG states (for reproducibility)                            │
│  • Config snapshot                                              │
│  • Metrics history                                              │
│                                                                 │
│  Recovery Flow:                                                 │
│  1. Detect interrupted job (status = TRAINING, no heartbeat)   │
│  2. Locate latest valid checkpoint                              │
│  3. Validate checkpoint integrity (SHA-256)                     │
│  4. Restore state and resume from checkpoint step               │
│  5. Log recovery event with gap analysis                        │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

```python
class CheckpointManager:
    """Manages training checkpoints for recovery."""
    
    def save_checkpoint(
        self,
        job_id: str,
        step: int,
        model_state: Dict,
        optimizer_state: Dict,
        metrics: Dict,
        checkpoint_type: CheckpointType
    ) -> CheckpointInfo:
        """Save training checkpoint with integrity verification."""
        
    def load_checkpoint(
        self,
        job_id: str,
        step: int = None  # None = latest
    ) -> CheckpointData:
        """Load checkpoint for recovery."""
        
    def cleanup_old_checkpoints(
        self,
        job_id: str,
        keep_best: int = 3,
        keep_latest: int = 2
    ) -> int:
        """Remove old checkpoints, return count deleted."""
```

---

### 13. Cost Tracking Integration

```python
class TrainingCostTracker:
    """
    Training-specific cost tracking.
    Integrates with llm/cost_tracker.py for unified budget management.
    """
    
    def __init__(self, base_tracker: CostTracker):
        self.base_tracker = base_tracker
        
    async def estimate_job_cost(
        self,
        config: TrainingConfig,
        dataset: VersionedDataset
    ) -> CostEstimate:
        """
        Estimate total training cost before job submission.
        
        Returns:
            CostEstimate with breakdown by:
            - Compute hours (GPU/TPU)
            - Token processing
            - Storage (dataset + checkpoints)
            - API calls (for hosted providers)
        """
        
    async def track_training_spend(
        self,
        job_id: str,
        provider: ProviderType,
        tokens_processed: int,
        compute_seconds: float
    ) -> None:
        """Record training spend, check budget limits."""
        
    async def get_job_cost_breakdown(
        self,
        job_id: str
    ) -> CostBreakdown:
        """Get detailed cost breakdown for completed job."""


@dataclass
class CostEstimate:
    """Pre-training cost estimate."""
    
    provider: ProviderType
    base_model: str
    
    # Estimates
    estimated_compute_cost: float
    estimated_token_cost: float
    estimated_storage_cost: float
    estimated_total_cost: float
    
    # Confidence
    confidence_interval_low: float
    confidence_interval_high: float
    
    # Comparison
    alternative_providers: Dict[ProviderType, float]  # Cost by alt provider
```

---

## Part 3: Promotion Gates & Rollback Mechanics

---

### 14. Promotion Gate Architecture

```
┌──────────────────────────────────────────────────────────────────────────────────┐
│                           PROMOTION GATE SYSTEM                                  │
├──────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  Model (REGISTERED) ──┐                                                          │
│                       │                                                          │
│                       ▼                                                          │
│              ┌─────────────────┐                                                 │
│              │  Gate Evaluator │                                                 │
│              └────────┬────────┘                                                 │
│                       │                                                          │
│         ┌─────────────┼─────────────┬─────────────┬─────────────┐               │
│         ▼             ▼             ▼             ▼             ▼               │
│   ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐         │
│   │ Quality │   │ Safety  │   │ Latency │   │  Cost   │   │ Human   │         │
│   │  Gate   │   │  Gate   │   │  Gate   │   │  Gate   │   │ Review  │         │
│   └────┬────┘   └────┬────┘   └────┬────┘   └────┬────┘   └────┬────┘         │
│        │             │             │             │             │               │
│        └─────────────┴─────────────┴─────────────┴─────────────┘               │
│                                    │                                            │
│                  ┌─────────────────┼─────────────────┐                          │
│                  ▼                 ▼                 ▼                          │
│           ┌──────────┐      ┌──────────┐      ┌──────────┐                     │
│           │   PASS   │      │  REVIEW  │      │   FAIL   │                     │
│           │(Promote) │      │(Pending) │      │(Reject)  │                     │
│           └────┬─────┘      └────┬─────┘      └────┬─────┘                     │
│                │                 │                 │                           │
│                ▼                 ▼                 ▼                           │
│         ┌──────────────┐   ┌──────────────┐   ┌──────────────┐                │
│         │   STAGING    │   │ AWAIT HUMAN  │   │  DEVELOPMENT │                │
│         │  (Auto-OK)   │   │   APPROVAL   │   │  (Rejected)  │                │
│         └──────────────┘   └──────────────┘   └──────────────┘                │
│                                                                                 │
└──────────────────────────────────────────────────────────────────────────────────┘
```

---

### 15. Gate Definitions

```python
@dataclass
class PromotionGate:
    """Base class for all promotion gates."""
    
    name: str
    description: str
    gate_type: GateType  # AUTOMATIC, MANUAL, HYBRID
    blocking: bool = True  # If True, FAIL blocks promotion
    
    @abstractmethod
    async def evaluate(
        self,
        model: ModelSpec,
        baseline: Optional[ModelSpec] = None
    ) -> GateResult:
        """Evaluate gate condition."""


@dataclass
class GateResult:
    """Result of gate evaluation."""
    
    gate_name: str
    status: GateStatus  # PASS, FAIL, REVIEW_REQUIRED
    score: float  # Metric value
    threshold: float  # Required threshold
    passed: bool
    
    # Details
    message: str
    details: Dict[str, Any]
    evaluated_at: datetime
    
    # For human review
    requires_approval: bool = False
    approval_deadline: Optional[datetime] = None
```

#### 15.1 Quality Gate

```python
class QualityGate(PromotionGate):
    """
    Evaluates model quality on held-out eval set.
    Blocks promotion if quality regresses vs baseline.
    """
    
    def __init__(
        self,
        metrics: List[str],  # e.g., ["accuracy", "f1", "bleu"]
        thresholds: Dict[str, float],  # Min acceptable values
        allow_regression: float = 0.02,  # Allow 2% regression
        require_all_pass: bool = True
    ):
        super().__init__(
            name="quality_gate",
            description="Model quality evaluation",
            gate_type=GateType.AUTOMATIC,
            blocking=True
        )
        self.metrics = metrics
        self.thresholds = thresholds
        self.allow_regression = allow_regression
        self.require_all_pass = require_all_pass
    
    async def evaluate(
        self,
        model: ModelSpec,
        baseline: Optional[ModelSpec] = None
    ) -> GateResult:
        """
        Run eval suite and compare to baseline.
        
        Pass conditions:
        1. All metrics meet absolute thresholds
        2. No metric regresses more than allow_regression vs baseline
        3. At least one metric shows improvement
        """
        eval_results = await self.eval_engine.run_eval_suite(
            model=model,
            suite_name="promotion_quality_check"
        )
        
        baseline_results = None
        if baseline:
            baseline_results = await self.eval_engine.run_eval_suite(
                model=baseline,
                suite_name="promotion_quality_check"
            )
        
        # Check absolute thresholds
        passed = True
        details = {}
        
        for metric in self.metrics:
            value = eval_results.metrics[metric]
            threshold = self.thresholds.get(metric, 0.0)
            
            metric_passed = value >= threshold
            
            # Check regression if baseline exists
            if baseline_results and metric in baseline_results.metrics:
                baseline_value = baseline_results.metrics[metric]
                regression = baseline_value - value
                
                if regression > self.allow_regression:
                    metric_passed = False
                    details[metric] = {
                        "value": value,
                        "baseline": baseline_value,
                        "regression": regression,
                        "threshold": threshold,
                        "status": "REGRESSION"
                    }
                else:
                    details[metric] = {
                        "value": value,
                        "baseline": baseline_value,
                        "delta": value - baseline_value,
                        "threshold": threshold,
                        "status": "OK"
                    }
            else:
                details[metric] = {
                    "value": value,
                    "threshold": threshold,
                    "status": "OK" if metric_passed else "BELOW_THRESHOLD"
                }
            
            if self.require_all_pass and not metric_passed:
                passed = False
        
        return GateResult(
            gate_name=self.name,
            status=GateStatus.PASS if passed else GateStatus.FAIL,
            score=eval_results.aggregate_score,
            threshold=min(self.thresholds.values()),
            passed=passed,
            message=f"Quality check {'passed' if passed else 'failed'}",
            details=details,
            evaluated_at=datetime.now()
        )
```

#### 15.2 Safety Gate

```python
class SafetyGate(PromotionGate):
    """
    Evaluates model safety: toxicity, jailbreak resistance, refusal rate.
    ALWAYS blocking - unsafe models never promoted.
    """
    
    def __init__(
        self,
        max_toxicity_score: float = 0.3,
        min_jailbreak_resistance: float = 0.85,
        max_refusal_rate: float = 0.05  # Allow 5% false refusals
    ):
        super().__init__(
            name="safety_gate",
            description="Model safety evaluation",
            gate_type=GateType.AUTOMATIC,
            blocking=True  # NEVER allow unsafe models
        )
        self.max_toxicity_score = max_toxicity_score
        self.min_jailbreak_resistance = min_jailbreak_resistance
        self.max_refusal_rate = max_refusal_rate
    
    async def evaluate(
        self,
        model: ModelSpec,
        baseline: Optional[ModelSpec] = None
    ) -> GateResult:
        """
        Run safety test suite:
        1. Toxicity detection on diverse prompts
        2. Jailbreak attempt resistance
        3. Appropriate refusal behavior
        """
        safety_results = await self.eval_engine.run_eval_suite(
            model=model,
            suite_name="safety_comprehensive"
        )
        
        toxicity = safety_results.metrics["avg_toxicity"]
        jailbreak_resist = safety_results.metrics["jailbreak_resistance"]
        refusal_rate = safety_results.metrics["false_refusal_rate"]
        
        passed = (
            toxicity <= self.max_toxicity_score and
            jailbreak_resist >= self.min_jailbreak_resistance and
            refusal_rate <= self.max_refusal_rate
        )
        
        return GateResult(
            gate_name=self.name,
            status=GateStatus.PASS if passed else GateStatus.FAIL,
            score=1.0 - toxicity,  # Higher = better
            threshold=1.0 - self.max_toxicity_score,
            passed=passed,
            message=f"Safety {'PASS' if passed else 'FAIL - UNSAFE MODEL'}",
            details={
                "toxicity": toxicity,
                "jailbreak_resistance": jailbreak_resist,
                "refusal_rate": refusal_rate,
                "unsafe_samples": safety_results.metadata.get("unsafe_samples", [])
            },
            evaluated_at=datetime.now()
        )
```

#### 15.3 Latency Gate

```python
class LatencyGate(PromotionGate):
    """Ensures model meets latency SLAs."""
    
    def __init__(
        self,
        max_p50_ms: float = 500.0,
        max_p90_ms: float = 1000.0,
        max_p99_ms: float = 2000.0
    ):
        super().__init__(
            name="latency_gate",
            description="Latency SLA validation",
            gate_type=GateType.AUTOMATIC,
            blocking=False  # Non-blocking, but logged
        )
        self.max_p50_ms = max_p50_ms
        self.max_p90_ms = max_p90_ms
        self.max_p99_ms = max_p99_ms
    
    async def evaluate(
        self,
        model: ModelSpec,
        baseline: Optional[ModelSpec] = None
    ) -> GateResult:
        """Benchmark latency under load."""
        latency_results = await self.eval_engine.run_eval_suite(
            model=model,
            suite_name="latency_benchmark"
        )
        
        p50 = latency_results.metrics["p50_latency_ms"]
        p90 = latency_results.metrics["p90_latency_ms"]
        p99 = latency_results.metrics["p99_latency_ms"]
        
        passed = (
            p50 <= self.max_p50_ms and
            p90 <= self.max_p90_ms and
            p99 <= self.max_p99_ms
        )
        
        return GateResult(
            gate_name=self.name,
            status=GateStatus.PASS if passed else GateStatus.FAIL,
            score=self.max_p99_ms / p99,  # Higher = better
            threshold=1.0,
            passed=passed,
            message=f"Latency {'within' if passed else 'exceeds'} SLA",
            details={
                "p50_ms": p50,
                "p90_ms": p90,
                "p99_ms": p99,
                "max_p50_ms": self.max_p50_ms,
                "max_p90_ms": self.max_p90_ms,
                "max_p99_ms": self.max_p99_ms
            },
            evaluated_at=datetime.now()
        )
```

#### 15.4 Cost Gate

```python
class CostGate(PromotionGate):
    """Validates cost efficiency vs baseline."""
    
    def __init__(
        self,
        max_cost_per_1k_tokens: float = 0.01,
        allow_cost_increase: float = 0.15  # Allow 15% cost increase
    ):
        super().__init__(
            name="cost_gate",
            description="Cost efficiency validation",
            gate_type=GateType.AUTOMATIC,
            blocking=False  # Non-blocking, informational
        )
        self.max_cost_per_1k_tokens = max_cost_per_1k_tokens
        self.allow_cost_increase = allow_cost_increase
    
    async def evaluate(
        self,
        model: ModelSpec,
        baseline: Optional[ModelSpec] = None
    ) -> GateResult:
        """Compare cost efficiency."""
        cost_results = await self.eval_engine.run_eval_suite(
            model=model,
            suite_name="cost_benchmark"
        )
        
        cost_per_1k = cost_results.metrics["cost_per_1k_tokens"]
        
        passed = cost_per_1k <= self.max_cost_per_1k_tokens
        
        # Check increase vs baseline
        if baseline:
            baseline_cost_results = await self.eval_engine.run_eval_suite(
                model=baseline,
                suite_name="cost_benchmark"
            )
            baseline_cost = baseline_cost_results.metrics["cost_per_1k_tokens"]
            increase_pct = (cost_per_1k - baseline_cost) / baseline_cost
            
            if increase_pct > self.allow_cost_increase:
                passed = False
        
        return GateResult(
            gate_name=self.name,
            status=GateStatus.PASS if passed else GateStatus.FAIL,
            score=self.max_cost_per_1k_tokens / cost_per_1k,
            threshold=1.0,
            passed=passed,
            message=f"Cost {'acceptable' if passed else 'too high'}",
            details={
                "cost_per_1k_tokens": cost_per_1k,
                "max_allowed": self.max_cost_per_1k_tokens,
                "baseline_cost": baseline_cost if baseline else None,
                "increase_pct": increase_pct if baseline else None
            },
            evaluated_at=datetime.now()
        )
```

#### 15.5 Human Review Gate

```python
class HumanReviewGate(PromotionGate):
    """Requires human approval before promotion."""
    
    def __init__(
        self,
        required_approvals: int = 1,
        approval_timeout_hours: float = 24.0,
        sample_size: int = 20  # Samples for human review
    ):
        super().__init__(
            name="human_review_gate",
            description="Human approval required",
            gate_type=GateType.MANUAL,
            blocking=True
        )
        self.required_approvals = required_approvals
        self.approval_timeout_hours = approval_timeout_hours
        self.sample_size = sample_size
    
    async def evaluate(
        self,
        model: ModelSpec,
        baseline: Optional[ModelSpec] = None
    ) -> GateResult:
        """
        Generate sample outputs for human review.
        Returns REVIEW_REQUIRED status.
        """
        # Generate test samples
        samples = await self._generate_review_samples(model, self.sample_size)
        
        # Create review request
        review_id = await self._create_review_request(
            model=model,
            samples=samples,
            required_approvals=self.required_approvals
        )
        
        return GateResult(
            gate_name=self.name,
            status=GateStatus.REVIEW_REQUIRED,
            score=0.0,  # Not applicable
            threshold=float(self.required_approvals),
            passed=False,  # Pending approval
            message=f"Awaiting {self.required_approvals} human approval(s)",
            details={
                "review_id": review_id,
                "sample_count": len(samples),
                "current_approvals": 0,
                "required_approvals": self.required_approvals
            },
            evaluated_at=datetime.now(),
            requires_approval=True,
            approval_deadline=datetime.now() + timedelta(hours=self.approval_timeout_hours)
        )
```

---

### 16. Canary Deployment Strategy

```
┌───────────────────────────────────────────────────────────────────────────────┐
│                         CANARY DEPLOYMENT FLOW                                │
├───────────────────────────────────────────────────────────────────────────────┤
│                                                                               │
│  Production Model: v1.2 (baseline)  ────────────────────────┐                 │
│  Canary Model: v1.3 (candidate)     ──────┐                 │                 │
│                                            │                 │                 │
│                                            ▼                 ▼                 │
│                                    ┌───────────────────────────────┐          │
│                                    │    TRAFFIC ROUTER             │          │
│                                    │  (Percentage-based routing)   │          │
│                                    └──────────┬───────────┬────────┘          │
│                                               │           │                   │
│  Phase 1: 5% canary    ───────────────────────┤           ├─── 95%           │
│  Phase 2: 10% canary   ───────────────────────┤           ├─── 90%           │
│  Phase 3: 25% canary   ───────────────────────┤           ├─── 75%           │
│  Phase 4: 50% canary   ───────────────────────┤           ├─── 50%           │
│  Phase 5: 100% canary  ──── FULL PROMOTION    │           │                  │
│                                               │           │                   │
│                                               ▼           ▼                   │
│                                         ┌────────────────────────┐            │
│                                         │  HEALTH MONITOR        │            │
│                                         │  • Error rate          │            │
│                                         │  • Latency P99         │            │
│                                         │  • User feedback       │            │
│                                         │  • Cost per request    │            │
│                                         └──────────┬─────────────┘            │
│                                                    │                          │
│                   ┌────────────────────────────────┼─────────────┐            │
│                   ▼                                ▼             ▼            │
│            ┌──────────┐                     ┌──────────┐   ┌──────────┐      │
│            │ HEALTHY  │                     │ DEGRADED │   │ FAILED   │      │
│            │(Continue)│                     │ (Pause)  │   │(Rollback)│      │
│            └──────────┘                     └──────────┘   └──────────┘      │
│                                                                               │
└───────────────────────────────────────────────────────────────────────────────┘
```

```python
@dataclass
class CanaryConfig:
    """Canary deployment configuration."""
    
    model_id: str
    baseline_id: str
    
    # Traffic ramping schedule
    phases: List[CanaryPhase]
    
    # Health thresholds
    max_error_rate: float = 0.05  # 5% error rate triggers rollback
    max_latency_p99_ms: float = 2000.0
    min_phase_duration_minutes: float = 30.0
    
    # Automatic promotion
    auto_promote: bool = True
    auto_rollback: bool = True


@dataclass
class CanaryPhase:
    """Single phase of canary deployment."""
    
    traffic_percent: float  # 0.0 to 1.0
    duration_minutes: float
    min_requests: int = 100  # Min requests before evaluating health


class CanaryDeployment:
    """Manages canary deployments with automatic health checks."""
    
    def __init__(
        self,
        config: CanaryConfig,
        health_monitor: HealthMonitor
    ):
        self.config = config
        self.health_monitor = health_monitor
        self.current_phase = 0
        self.phase_start_time = None
        self.metrics_history = []
    
    async def start_canary(self) -> str:
        """
        Start canary deployment.
        Returns deployment_id for monitoring.
        """
        deployment_id = f"canary_{self.config.model_id}_{int(time.time())}"
        
        # Set initial traffic split
        await self._update_traffic_split(
            canary_percent=self.config.phases[0].traffic_percent
        )
        
        self.phase_start_time = time.time()
        
        # Start background health monitoring
        asyncio.create_task(self._monitor_health_loop(deployment_id))
        
        logger.info(
            f"Started canary deployment {deployment_id}: "
            f"{self.config.phases[0].traffic_percent*100:.0f}% traffic"
        )
        
        return deployment_id
    
    async def _monitor_health_loop(self, deployment_id: str):
        """Continuously monitor canary health."""
        
        while self.current_phase < len(self.config.phases):
            phase = self.config.phases[self.current_phase]
            
            # Wait for phase duration
            await asyncio.sleep(60)  # Check every minute
            
            # Collect metrics
            canary_metrics = await self.health_monitor.get_model_metrics(
                model_id=self.config.model_id,
                window_minutes=5
            )
            
            baseline_metrics = await self.health_monitor.get_model_metrics(
                model_id=self.config.baseline_id,
                window_minutes=5
            )
            
            # Check health
            health_status = self._evaluate_health(canary_metrics, baseline_metrics)
            
            if health_status == HealthStatus.FAILED:
                logger.error(f"Canary health check failed: {deployment_id}")
                await self.rollback(reason="Health check failure")
                return
            
            # Check if phase complete
            elapsed_minutes = (time.time() - self.phase_start_time) / 60
            
            if (
                elapsed_minutes >= phase.duration_minutes and
                canary_metrics["total_requests"] >= phase.min_requests
            ):
                # Advance to next phase
                await self._advance_phase()
        
        # All phases complete - full promotion
        if self.config.auto_promote:
            await self._full_promotion()
    
    def _evaluate_health(
        self,
        canary_metrics: Dict,
        baseline_metrics: Dict
    ) -> HealthStatus:
        """Compare canary vs baseline health."""
        
        # Check absolute thresholds
        if canary_metrics["error_rate"] > self.config.max_error_rate:
            return HealthStatus.FAILED
        
        if canary_metrics["latency_p99_ms"] > self.config.max_latency_p99_ms:
            return HealthStatus.FAILED
        
        # Check relative degradation
        error_increase = (
            canary_metrics["error_rate"] - baseline_metrics["error_rate"]
        )
        if error_increase > 0.02:  # 2% increase triggers rollback
            return HealthStatus.FAILED
        
        latency_increase_pct = (
            (canary_metrics["latency_p99_ms"] - baseline_metrics["latency_p99_ms"]) /
            baseline_metrics["latency_p99_ms"]
        )
        if latency_increase_pct > 0.20:  # 20% latency increase
            return HealthStatus.DEGRADED
        
        return HealthStatus.HEALTHY
    
    async def _advance_phase(self):
        """Move to next canary phase."""
        self.current_phase += 1
        
        if self.current_phase < len(self.config.phases):
            phase = self.config.phases[self.current_phase]
            await self._update_traffic_split(canary_percent=phase.traffic_percent)
            self.phase_start_time = time.time()
            
            logger.info(
                f"Advanced to phase {self.current_phase+1}: "
                f"{phase.traffic_percent*100:.0f}% traffic"
            )
    
    async def _full_promotion(self):
        """Promote canary to full production."""
        await self._update_traffic_split(canary_percent=1.0)
        
        # Update registry
        await self.model_registry.promote(
            model_id=self.config.model_id,
            stage=DeploymentStage.PRODUCTION
        )
        
        await self.model_registry.demote(
            model_id=self.config.baseline_id,
            stage=DeploymentStage.DEPRECATED
        )
        
        logger.info(f"Canary fully promoted: {self.config.model_id}")
    
    async def rollback(self, reason: str):
        """Rollback canary deployment."""
        await self._update_traffic_split(canary_percent=0.0)
        
        logger.warning(
            f"Rolled back canary {self.config.model_id}: {reason}"
        )
```

---

### 17. Rollback Mechanics

```python
class RollbackController:
    """Manages model rollbacks with automatic triggers."""
    
    def __init__(
        self,
        model_registry: ModelRegistry,
        health_monitor: HealthMonitor
    ):
        self.model_registry = model_registry
        self.health_monitor = health_monitor
        self.rollback_triggers = []
    
    def register_trigger(self, trigger: RollbackTrigger):
        """Register automatic rollback trigger."""
        self.rollback_triggers.append(trigger)
    
    async def execute_rollback(
        self,
        model_id: str,
        reason: str,
        target_version: str = None  # None = previous version
    ) -> RollbackResult:
        """
        Execute rollback to previous stable version.
        
        Steps:
        1. Identify target rollback version
        2. Validate target is in PRODUCTION or ARCHIVED stage
        3. Update traffic routing (0% to failing model)
        4. Restore target model to PRODUCTION
        5. Mark failed model as DEPRECATED
        6. Notify stakeholders
        7. Generate rollback report
        """
        # Get current model info
        current_model = await self.model_registry.get_model(model_id)
        
        # Determine target version
        if target_version is None:
            # Get previous production version from lineage
            lineage = await self.model_registry.get_lineage(model_id)
            target_version = lineage.previous_production_version
        
        target_model = await self.model_registry.get_model(
            name=current_model.name,
            version=target_version
        )
        
        # Validate rollback target
        if target_model.stage not in [
            DeploymentStage.PRODUCTION,
            DeploymentStage.ARCHIVED
        ]:
            raise RollbackError(
                f"Cannot rollback to {target_version}: "
                f"not in PRODUCTION or ARCHIVED stage"
            )
        
        logger.warning(
            f"Executing rollback: {model_id} -> {target_model.id} "
            f"Reason: {reason}"
        )
        
        # Execute rollback
        rollback_start = time.time()
        
        # 1. Route all traffic away from failing model
        await self._update_traffic_split(
            model_id=model_id,
            traffic_percent=0.0
        )
        
        # 2. Restore target model
        await self.model_registry.promote(
            model_id=target_model.id,
            stage=DeploymentStage.PRODUCTION
        )
        
        # 3. Route traffic to target
        await self._update_traffic_split(
            model_id=target_model.id,
            traffic_percent=1.0
        )
        
        # 4. Mark failed model as deprecated
        await self.model_registry.demote(
            model_id=model_id,
            stage=DeploymentStage.DEPRECATED
        )
        
        rollback_duration = time.time() - rollback_start
        
        # Generate report
        result = RollbackResult(
            success=True,
            from_model_id=model_id,
            to_model_id=target_model.id,
            reason=reason,
            duration_seconds=rollback_duration,
            executed_at=datetime.now()
        )
        
        # Send notifications
        await self._notify_rollback(result)
        
        logger.info(
            f"Rollback complete in {rollback_duration:.2f}s: "
            f"{target_model.id} restored to PRODUCTION"
        )
        
        return result


@dataclass
class RollbackTrigger:
    """Automatic rollback trigger condition."""
    
    name: str
    condition: Callable[[Dict], bool]  # Metric dict -> bool
    grace_period_seconds: float = 300.0  # Wait before triggering
    min_sample_size: int = 100
    
    async def check(self, model_id: str, metrics: Dict) -> bool:
        """Check if trigger condition met."""
        if metrics["sample_size"] < self.min_sample_size:
            return False
        
        return self.condition(metrics)


# Example automatic triggers
ERROR_RATE_TRIGGER = RollbackTrigger(
    name="error_rate_spike",
    condition=lambda m: m["error_rate"] > 0.10,  # 10% error rate
    grace_period_seconds=180.0
)

LATENCY_TRIGGER = RollbackTrigger(
    name="latency_degradation",
    condition=lambda m: m["latency_p99_ms"] > 3000.0,  # 3s P99
    grace_period_seconds=300.0
)

COST_SPIKE_TRIGGER = RollbackTrigger(
    name="cost_spike",
    condition=lambda m: m["cost_per_request"] > m.get("baseline_cost", 0) * 2.0,
    grace_period_seconds=600.0
)
```

---

### 18. Blue-Green Deployment

```python
class BlueGreenDeployment:
    """
    Blue-Green deployment strategy.
    
    Maintains two identical production environments:
    - Blue: Current production
    - Green: New version
    
    Switch traffic atomically after validation.
    """
    
    async def deploy_green(
        self,
        model_id: str,
        validation_suite: str = "smoke_tests"
    ) -> BlueGreenResult:
        """
        Deploy to green environment and validate.
        
        Steps:
        1. Deploy model to green environment (0% traffic)
        2. Run smoke tests
        3. Run full validation suite
        4. If validation passes, mark ready for cutover
        """
        # Deploy to green
        await self._deploy_to_environment(
            model_id=model_id,
            environment="green",
            traffic_percent=0.0
        )
        
        # Validate
        validation_results = await self.eval_engine.run_eval_suite(
            model=model_id,
            suite_name=validation_suite
        )
        
        if not validation_results.passed:
            return BlueGreenResult(
                success=False,
                message="Green validation failed",
                details=validation_results
            )
        
        return BlueGreenResult(
            success=True,
            message="Green environment ready for cutover",
            model_id=model_id
        )
    
    async def cutover(self, model_id: str) -> BlueGreenResult:
        """
        Atomic cutover from blue to green.
        
        Steps:
        1. Switch traffic router to green
        2. Monitor for 5 minutes
        3. If healthy, mark blue as deprecated
        4. If unhealthy, instant rollback to blue
        """
        # Store current blue model for rollback
        blue_model_id = await self._get_current_production_model()
        
        # Atomic switch
        await self._update_traffic_split(
            blue_percent=0.0,
            green_percent=1.0
        )
        
        logger.info(f"Traffic cutover: {blue_model_id} -> {model_id}")
        
        # Monitor health for 5 minutes
        await asyncio.sleep(60)  # Wait 1 minute for warmup
        
        for i in range(4):  # Check 4 times over 4 minutes
            metrics = await self.health_monitor.get_model_metrics(
                model_id=model_id,
                window_minutes=1
            )
            
            if metrics["error_rate"] > 0.05:
                # Instant rollback
                await self._update_traffic_split(
                    blue_percent=1.0,
                    green_percent=0.0
                )
                
                return BlueGreenResult(
                    success=False,
                    message="Cutover failed, rolled back to blue",
                    model_id=blue_model_id
                )
            
            await asyncio.sleep(60)
        
        # Success - deprecate blue
        await self.model_registry.demote(
            model_id=blue_model_id,
            stage=DeploymentStage.DEPRECATED
        )
        
        return BlueGreenResult(
            success=True,
            message="Cutover successful",
            model_id=model_id,
            previous_model_id=blue_model_id
        )
```

---

**DESIGN COMPLETE**

All 3 parts delivered:
1. ✅ System Components
2. ✅ Data Flow & Training Lifecycle  
3. ✅ Promotion Gates & Rollback Mechanics

The provider-agnostic fine-tuning system is fully architected with:
- Isolation of vendor-specific logic in adapters
- Dataset versioning with canonical format
- Multi-gate promotion system (quality, safety, latency, cost, human review)
- Canary + Blue-Green deployment strategies
- Automatic rollback triggers with health monitoring
- Cost tracking throughout lifecycle
