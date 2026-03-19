# Layer 1 — Decision & Reasoning Engines

9 engines that process logic, decisions, conflicts, assumptions, retrieval, ingestion, verification, and benchmarking.

## Engines

| Directory | ID | Status | Purpose |
|---|---|---|---|
| `decision_os/` | `decision_os` | spec-only* | Deterministic multi-criteria decision engine |
| `conflict_resolution/` | `conflict_resolution` | partial** | 8-layer conflict analysis and resolution |
| `graceful_degradation_engine/` | `graceful_degradation` | importable | Auto-failover when subsystems fail |
| `if_this_then_that++ engine/` | `itt_engine` | importable | Advanced conditional reasoning (Python + TypeScript) |
| `assumption_to_system_translator/` | `assumption_translator` | partial** | Natural language assumptions → formal logic |
| `rag_system/` | `rag_system` | importable | Production RAG with FAISS vector retrieval |
| `universal_ingestion_engine/` | `universal_ingestion_engine` | importable | Multi-format document ingestion (PDF/DOCX/OCR/code) |
| `fact_verification_engine/` | `fact_verification_engine` | importable | Multi-stage claim verification (retrieval → entailment → verdict) |
| `reasoning_benchmark_engine/` | `reasoning_benchmark_engine` | importable | Procedural reasoning challenge generator with algorithmic scoring |

*`decision_os` internal code references old package name `decisionos`.
**Pre-existing bugs in those modules' own code.

## Usage

```python
from bootstrap import CognitiveStack
stack = CognitiveStack()

gde = stack.load("graceful_degradation")
itt = stack.load("itt_engine")
rag = stack.load("rag_system")
```

## Cross-Engine Flow

```
assumption_translator → generates rules
    ↓
decision_os → evaluates options
    ↓
conflict_resolution → resolves conflicts
    ↓
graceful_degradation → handles failures
```
