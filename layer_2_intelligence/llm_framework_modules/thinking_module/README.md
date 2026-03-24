# THINKING MODULE - Universal AI Thinking Type System

A comprehensive, standalone Python module that teaches AI systems to think using various cognitive paradigms. Now with **10 different thinking types** for diverse problem-solving approaches.

## 🌟 Features

### Set 1: Core Thinking Types
- **🔬 Quantum Thinking**: Superposition, entanglement, and interference patterns for exploring multiple possibilities simultaneously
- **🔍 Critical Thinking**: Evidence-based reasoning with bias detection and fallacy identification
- **🎨 Lateral Thinking**: Creative problem-solving through alternative perspectives and analogies
- **🌐 Systems Thinking**: Holistic analysis of interconnections, feedback loops, and emergent properties
- **📊 Probabilistic Thinking**: Bayesian belief updating with uncertainty quantification

### Set 2: Extended Thinking Types
- **⚫ Binary Thinking**: True/false classification with logical operations (AND, OR, NOT, XOR)
- **🔄 Recursive Thinking**: Self-referential, nested reasoning with meta-cognition
- **⚖️ Dialectical Thinking**: Thesis-antithesis-synthesis (Hegelian dialectic) reasoning
- **🔎 Abductive Thinking**: Inference to the best explanation using Occam's Razor
- **🔗 Analogical Thinking**: Cross-domain reasoning through analogies and pattern transfer

### Orchestration
- **🔀 Mesh Engine**: Combines multiple thinking types for robust, multi-perspective reasoning

## 🚀 Quick Start

### Basic Usage - Single Module

```python
from THINKING_MODULE import QuantumThinkingModule

# Create a quantum thinking module
quantum = QuantumThinkingModule()

# Ingest information
quantum.ingest("The future of AI is uncertain but promising")

# Reason about it
result = quantum.reason()

# View results
print(result.to_json())
```

### Advanced Usage - Mesh Engine

```python
from THINKING_MODULE import create_thinking_mesh

# Create a mesh combining multiple thinking types
mesh = create_thinking_mesh("quantum", "critical", "lateral")

# Ingest a complex problem
mesh.ingest_all("How should we approach climate change policy?")

# Get fused results from all thinking modules
result = mesh.reason_mesh(execution_mode="parallel")

# View insights
for insight in result.insights:
    print(insight)
```

### One-Liner for Simple Cases

```python
from THINKING_MODULE import quick_think

result = quick_think("Is quantum computing practical?", "critical")
print(result["insights"])
```

## 📦 Installation

Simply copy the `THINKING_MODULE` folder to your project:

```bash
# Clone or download
git clone <repository_url>

# Or copy the folder
cp -r THINKING_MODULE /your/project/path/
```

### Requirements

```bash
pip install numpy
```

That's it! The module has minimal dependencies.

## 🧠 Thinking Types Explained

### 1. Quantum Thinking 🔬

Simulates quantum cognitive processes:
- **Superposition**: Hold multiple contradictory beliefs simultaneously
- **Entanglement**: Create correlations between related beliefs
- **Interference**: Amplify coherent ideas, cancel contradictions
- **Tunneling**: Explore unlikely but potentially correct paths
- **Measurement**: Collapse possibilities to actionable conclusions

```python
from THINKING_MODULE import QuantumThinkingModule

quantum = QuantumThinkingModule()
quantum.ingest([
    "Quantum computing will revolutionize cryptography",
    "Quantum computers are decades away from practical use"
])
result = quantum.reason()

# Access quantum state information
quantum_states = quantum.get_quantum_state_vector()
```

### 2. Critical Thinking 🔍

Evidence-based skeptical reasoning:
- Evidence quality assessment
- Source credibility evaluation
- Logical fallacy detection
- Bias identification
- Claim verification

```python
from THINKING_MODULE import CriticalThinkingModule

critical = CriticalThinkingModule()
critical.ingest({
    "claims": [{
        "claim": "Coffee improves cognitive performance",
        "evidence": ["peer-reviewed study", "Harvard research"],
        "source": "academic journal"
    }]
})
result = critical.reason()
```

### 3. Lateral Thinking 🎨

Creative, non-linear problem solving:
- Random provocations
- Alternative perspectives
- Pattern breaking
- Analogical reasoning
- Constraint relaxation

```python
from THINKING_MODULE import LateralThinkingModule

lateral = LateralThinkingModule()
lateral.ingest("How can we reduce traffic congestion?")
result = lateral.reason()

# Get creative alternatives
print(result.insights)
```

### 4. Systems Thinking 🌐

Holistic interconnected analysis:
- Feedback loop identification
- Emergent property detection
- Leverage point identification
- Connection mapping
- System boundary analysis

```python
from THINKING_MODULE import SystemsThinkingModule

systems = SystemsThinkingModule()
systems.ingest({
    "elements": ["population", "resources", "pollution"],
    "connections": [
        {"from": "population", "to": "resources", "strength": 0.8},
        {"from": "resources", "to": "pollution", "strength": 0.7}
    ]
})
result = systems.reason()
```

### 5. Probabilistic Thinking 📊

Bayesian belief updating:
- Prior/posterior tracking
- Uncertainty quantification
- Probability distributions
- Confidence intervals
- Evidence integration

```python
from THINKING_MODULE import ProbabilisticThinkingModule

prob = ProbabilisticThinkingModule()
prob.ingest({
    "Hypothesis A": {"prior": 0.6},
    "Hypothesis B": {"prior": 0.4}
})
result = prob.reason()
```

### 6. Binary Thinking ⚫

True/false classification with logic:
- Strict binary categorization
- Logical operations (AND, OR, NOT, XOR)
- Clear boundaries, no ambiguity
- Fast decision making
- Boolean logic circuits

```python
from THINKING_MODULE import BinaryThinkingModule

binary = BinaryThinkingModule()
binary.ingest({"claims": [
    {"claim": "System A is operational", "confidence": 0.95},
    {"claim": "System B is operational", "confidence": 0.85}
]})
result = binary.reason()  # Shows TRUE/FALSE with logic operations
```

### 7. Recursive Thinking 🔄

Self-referential nested reasoning:
- Meta-cognitive awareness
- Recursive depth control
- Self-reference handling
- Convergence detection
- Nested belief examination

```python
from THINKING_MODULE import RecursiveThinkingModule

recursive = RecursiveThinkingModule()
recursive.ingest("What is the nature of consciousness?")
result = recursive.reason()  # Explores nested layers of meaning
```

### 8. Dialectical Thinking ⚖️

Thesis-antithesis-synthesis:
- Hegelian dialectic process
- Opposition synthesis
- Contradiction resolution
- Balanced perspective
- Conflict integration

```python
from THINKING_MODULE import DialecticalThinkingModule

dialectical = DialecticalThinkingModule()
dialectical.ingest("Freedom vs. Security: how to maximize both?")
result = dialectical.reason()  # Shows thesis, antithesis, synthesis
```

### 9. Abductive Thinking 🔎

Inference to best explanation:
- Hypothesis generation
- Occam's Razor application
- Complexity vs. fit scoring
- Multiple explanations
- Best explanation selection

```python
from THINKING_MODULE import AbductiveThinkingModule

abductive = AbductiveThinkingModule()
abductive.ingest("The lights are out. What explains this?")
result = abductive.reason()  # Generates and ranks hypotheses
```

### 10. Analogical Thinking 🔗

Cross-domain reasoning:
- Analogy detection
- Structural mapping
- Pattern transfer
- Similarity scoring
- Knowledge generalization

```python
from THINKING_MODULE import AnalogicalThinkingModule

analogical = AnalogicalThinkingModule()
analogical.ingest("Managing a project is like...")
result = analogical.reason()  # Finds analogies from other domains
```

## 🔀 Mesh Engine

The Thinking Mesh Engine orchestrates multiple thinking modules to work together:

### Fusion Strategies

1. **Weighted Average**: Weight modules by expertise
2. **Max Confidence**: Take most confident conclusion
3. **Min Confidence**: Conservative approach
4. **Consensus**: Only include agreed-upon beliefs
5. **Adaptive**: Choose strategy based on agreement

```python
from THINKING_MODULE import ThinkingMeshEngine

# Create custom mesh
mesh = ThinkingMeshEngine()
mesh.add_module(QuantumThinkingModule(), weight=0.3)
mesh.add_module(CriticalThinkingModule(), weight=0.5)
mesh.add_module(LateralThinkingModule(), weight=0.2)

# Set fusion strategy
mesh.set_fusion_strategy("consensus")

# Execute
mesh.ingest_all("Complex problem here...")
result = mesh.reason_mesh(execution_mode="parallel")
```

### Sequential Processing

Modules can build on each other's outputs:

```python
mesh = create_thinking_mesh("lateral", "critical", "systems")

# Sequential: lateral generates ideas → critical evaluates → systems analyzes
result = mesh.reason_mesh(execution_mode="sequential")
```

## 🔌 Easy Integration

The module is designed for easy integration into any AI system:

### As a Library

```python
from THINKING_MODULE import ThinkingModule

class MyCustomThinkingType(ThinkingModule):
    def _initialize_parameters(self):
        return {"custom_param": 0.5}
    
    def ingest(self, input_data, context=None):
        # Your ingestion logic
        pass
    
    def reason(self):
        # Your reasoning logic
        return ThinkingOutput(...)
```

### As a Microservice

```python
from flask import Flask, request, jsonify
from THINKING_MODULE import quick_think

app = Flask(__name__)

@app.route('/think', methods=['POST'])
def think():
    data = request.json
    result = quick_think(
        data['input'],
        data.get('type', 'quantum')
    )
    return jsonify(result)

app.run(port=5000)
```

### With LLMs

```python
from THINKING_MODULE import create_thinking_mesh

def enhance_llm_reasoning(llm_output: str) -> dict:
    """Enhance LLM output with structured thinking."""
    mesh = create_thinking_mesh("quantum", "critical")
    mesh.ingest_all(llm_output)
    result = mesh.reason_mesh()
    
    return {
        "original": llm_output,
        "enhanced_beliefs": result.belief_updates,
        "insights": result.insights,
        "contradictions": [c.to_dict() for c in result.contradictions]
    }
```

## 📊 Output Format

All modules return standardized `ThinkingOutput`:

```python
{
    "module_name": "QuantumThinking",
    "belief_updates": {
        "claim_1": 0.87,
        "claim_2": 0.45
    },
    "contradictions": [
        {
            "belief_a": "claim_1",
            "belief_b": "claim_3",
            "severity": 0.66,
            "explanation": "Quantum entanglement reveals contradiction"
        }
    ],
    "insights": [
        "Initiating quantum superposition analysis...",
        "Quantum measurement collapsed to high-confidence state"
    ],
    "metadata": {
        "processing_time": 0.0234,
        "module_specific_data": {}
    }
}
```

## 🧪 Examples

See the `examples/` folder for comprehensive demonstrations:

- `basic_usage.py` - Single module examples
- `mesh_engine_demo.py` - Advanced mesh engine usage
- `integration_examples.py` - Integration patterns
- `custom_module.py` - Creating custom thinking types

Run examples:

```bash
cd THINKING_MODULE/examples
python basic_usage.py
python mesh_engine_demo.py
```

## 🏗️ Architecture

```
THINKING_MODULE/
├── __init__.py              # Main module interface
├── core/
│   ├── base.py             # Base classes and abstractions
│   └── __init__.py
├── thinking_types/
│   ├── quantum_thinking.py      # Quantum reasoning
│   ├── advanced_thinking.py     # Critical, Lateral, Systems, Probabilistic
│   └── __init__.py
├── mesh_engine/
│   ├── orchestrator.py     # Multi-module orchestration
│   └── __init__.py
├── examples/
│   ├── basic_usage.py
│   └── mesh_engine_demo.py
└── tests/
    └── test_modules.py
```

## 🎯 Use Cases

1. **AI Decision Support**: Enhance AI reasoning with multiple perspectives
2. **Research Analysis**: Analyze complex research questions from multiple angles
3. **Strategic Planning**: Combine creative and critical thinking for strategy
4. **Risk Assessment**: Use probabilistic + systems thinking for risk analysis
5. **Creative Problem Solving**: Lateral + quantum thinking for innovation
6. **Fact Checking**: Critical thinking for claim verification
7. **Complex Systems**: Systems thinking for interconnected problems
8. **Uncertainty Management**: Quantum + probabilistic for handling uncertainty

## 🔬 Scientific Foundation

### Quantum Thinking
Based on quantum cognition research and quantum probability theory:
- Superposition: Represent mutually exclusive beliefs simultaneously
- Interference: Constructive/destructive patterns in decision making
- Non-commutativity: Order of questions affects beliefs

### Critical Thinking
Implements evidence-based reasoning frameworks:
- Toulmin's argument model
- Logical fallacy taxonomy
- Source credibility assessment
- Bias detection patterns

### Lateral Thinking
Inspired by Edward de Bono's lateral thinking techniques:
- Random entry provocation
- Concept extraction
- Challenge assumptions
- Reversal technique

### Systems Thinking
Based on system dynamics and complexity theory:
- Causal loop diagrams
- Stock and flow models
- Leverage points (Meadows)
- Emergence and self-organization

### Probabilistic Thinking
Implements Bayesian inference:
- Prior/posterior updates
- Likelihood ratios
- Uncertainty quantification
- Information theory

## 🤝 Contributing

To add a new thinking type:

1. Inherit from `ThinkingModule`
2. Implement required methods:
   - `_initialize_parameters()`
   - `ingest()`
   - `reason()`
3. Return `ThinkingOutput`
4. Add to `__init__.py`

Example:

```python
from THINKING_MODULE.core.base import ThinkingModule, ThinkingOutput

class EmotionalThinkingModule(ThinkingModule):
    def _initialize_parameters(self):
        return {"empathy_level": 0.8}
    
    def ingest(self, input_data, context=None):
        # Process emotional content
        pass
    
    def reason(self):
        # Emotional reasoning logic
        return ThinkingOutput(
            module_name=self.name,
            belief_updates={},
            contradictions=[],
            insights=[]
        )
```

## 📝 License

MIT License - feel free to use in any project!

## 🙏 Acknowledgments

Inspired by:
- Quantum cognition research
- Critical thinking frameworks
- Lateral thinking techniques (Edward de Bono)
- Systems dynamics (Jay Forrester, Donella Meadows)
- Bayesian reasoning

## 📧 Support

For issues, questions, or contributions, please refer to the examples and documentation.

---

**Built with ❤️ for advancing AI reasoning capabilities**
