# Layer 0 — Cognitive Foundation

32 thinking paradigm classes. The cognitive substrate that all higher layers use.

## Modules

| File | Classes | Paradigms |
|---|---|---|
| `quantum_thinking.py` | `QuantumThinkingModule`, `QuantumBeliefState` | Superposition, entanglement, quantum gates |
| `advanced_thinking.py` | `CriticalThinkingModule`, `LateralThinkingModule`, `SystemsThinkingModule`, `ProbabilisticThinkingModule` | Critical, lateral, systems, probabilistic |
| `more_thinking.py` | `BinaryThinkingModule`, `RecursiveThinkingModule`, `DialecticalThinkingModule`, `AbductiveThinkingModule`, `AnalogicalThinkingModule` | Binary, recursive, dialectical, abductive, analogical |
| `forensic_thinking.py` | 12 classes | Spectrum, nodal, temporal, ethical, hivemind, relational, tributary, modular, interdisciplinary, causal, adversarial, reflexive |

## Usage

```python
from bootstrap import CognitiveStack
stack = CognitiveStack()

# Load individual engine
qt = stack.load("quantum_thinking")
instance = qt.QuantumThinkingModule()

# Load all 32 via thinking namespace
ns = stack.thinking
ct = ns.CriticalThinkingModule()
```

## Package Note
Files use `from ..core.base import ThinkingModule` — they must be registered under the `thinking_module.thinking_types` package namespace, which `bootstrap.py` handles automatically.
