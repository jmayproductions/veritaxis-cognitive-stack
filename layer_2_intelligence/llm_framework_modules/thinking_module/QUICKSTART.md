# THINKING MODULE - Quick Start Guide

## Installation

```bash
# Copy the THINKING_MODULE folder to your project
cp -r THINKING_MODULE /your/project/

# Install dependencies
pip install numpy
```

## Usage in 30 Seconds

### Option 1: One-Liner
```python
from THINKING_MODULE import quick_think

result = quick_think("Is AI beneficial?", "quantum")
print(result["insights"])
```

### Option 2: Single Module
```python
from THINKING_MODULE import QuantumThinkingModule

quantum = QuantumThinkingModule()
quantum.ingest("Your input here")
result = quantum.reason()
print(result.to_json())
```

### Option 3: Mesh Engine
```python
from THINKING_MODULE import create_thinking_mesh

mesh = create_thinking_mesh("quantum", "critical", "lateral")
mesh.ingest_all("Complex problem here")
result = mesh.reason_mesh()
```

## Available Thinking Types

- `"quantum"` - Quantum Thinking (superposition, entanglement)
- `"critical"` - Critical Thinking (evidence-based, skeptical)
- `"lateral"` - Lateral Thinking (creative, non-linear)
- `"systems"` - Systems Thinking (holistic, interconnected)
- `"probabilistic"` - Probabilistic Thinking (Bayesian updates)

## Common Patterns

### Analyze Text
```python
mesh = create_thinking_mesh("quantum", "critical")
mesh.ingest_all("Your text to analyze")
result = mesh.reason_mesh()
```

### Evaluate Claims
```python
from THINKING_MODULE import CriticalThinkingModule

critical = CriticalThinkingModule()
critical.ingest({
    "claims": [{
        "claim": "Statement to verify",
        "evidence": ["source 1", "source 2"],
        "source": "credible source"
    }]
})
result = critical.reason()
```

### Creative Problem Solving
```python
from THINKING_MODULE import LateralThinkingModule

lateral = LateralThinkingModule()
lateral.ingest("Problem to solve")
result = lateral.reason()
print(result.insights)  # Creative alternatives
```

### System Analysis
```python
from THINKING_MODULE import SystemsThinkingModule

systems = SystemsThinkingModule()
systems.ingest({
    "elements": ["A", "B", "C"],
    "connections": [
        {"from": "A", "to": "B", "strength": 0.8}
    ]
})
result = systems.reason()
```

## Outputs

All modules return `ThinkingOutput` with:
- `belief_updates`: Dict of beliefs → confidence scores
- `contradictions`: List of detected contradictions
- `insights`: List of generated insights
- `metadata`: Additional information
- `processing_time`: Time taken

## Run Examples

```bash
cd THINKING_MODULE
python __main__.py              # Quick demo
python examples/basic_usage.py  # Basic examples
python examples/mesh_engine_demo.py  # Advanced
python tests/test_modules.py    # Run tests
```

## Need More?

- See `README.md` for full documentation
- See `examples/` folder for comprehensive examples
- See `examples/integration_examples.py` for integration patterns
