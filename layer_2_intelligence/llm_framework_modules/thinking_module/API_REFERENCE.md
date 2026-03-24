# API REFERENCE - THINKING MODULE

Complete API documentation for all classes, methods, and functions.

## Table of Contents

1. [Core Classes](#core-classes)
2. [Thinking Modules](#thinking-modules)
3. [Mesh Engine](#mesh-engine)
4. [Helper Functions](#helper-functions)
5. [Data Classes](#data-classes)

---

## Core Classes

### `ThinkingModule` (Abstract Base Class)

Base class for all thinking modules.

**Constructor:**
```python
ThinkingModule(name: str, config: Optional[Dict[str, Any]] = None)
```

**Abstract Methods (must implement):**

- `_initialize_parameters() -> Dict[str, float]`
  - Initialize module-specific parameters
  - Returns dictionary of parameter names to values

- `ingest(input_data: Any, context: Optional[Dict[str, Any]] = None) -> None`
  - Process input data and context
  - Store internally for reasoning

- `reason() -> ThinkingOutput`
  - Perform main reasoning logic
  - Returns ThinkingOutput with results

**Public Methods:**

- `train(feedback: Dict[str, Any]) -> None`
  - Adjust parameters based on feedback
  
- `export() -> Dict[str, Any]`
  - Export module state
  
- `reset() -> None`
  - Reset module to initial state

- `update_belief(claim: str, delta_confidence: float, evidence: Optional[List[str]]) -> None`
  - Update or create a belief

- `get_belief_vector() -> np.ndarray`
  - Get belief confidences as numpy array

**Example:**
```python
class MyModule(ThinkingModule):
    def _initialize_parameters(self):
        return {"param1": 0.5}
    
    def ingest(self, input_data, context=None):
        self.beliefs["claim"] = BeliefState(claim=input_data, confidence=0.5)
    
    def reason(self):
        return ThinkingOutput(
            module_name=self.name,
            belief_updates={"claim": 0.8},
            contradictions=[],
            insights=["Insight 1"]
        )
```

---

### `CompositeThinkingModule`

Combines multiple thinking modules into one.

**Constructor:**
```python
CompositeThinkingModule(
    name: str,
    modules: List[ThinkingModule],
    weights: Optional[Dict[str, float]] = None
)
```

**Methods:**
- Inherits all `ThinkingModule` methods
- Automatically fuses outputs from sub-modules

**Example:**
```python
composite = CompositeThinkingModule(
    "Hybrid",
    modules=[QuantumThinkingModule(), CriticalThinkingModule()],
    weights={"QuantumThinking": 0.6, "CriticalThinking": 0.4}
)
```

---

## Thinking Modules

### `QuantumThinkingModule`

Simulated quantum cognitive processing.

**Constructor:**
```python
QuantumThinkingModule(name: str = "QuantumThinking", config: Optional[Dict] = None)
```

**Parameters:**
- `superposition_threshold`: 0.3 - Min amplitude for superposition
- `entanglement_strength`: 0.5 - Correlation strength
- `tunneling_probability`: 0.1 - Explore unlikely paths
- `decoherence_rate`: 0.05 - Rate of collapse
- `interference_weight`: 0.7 - Interference strength
- `measurement_noise`: 0.02 - Quantum uncertainty

**Special Methods:**

- `get_quantum_state_vector() -> Dict[str, np.ndarray]`
  - Returns quantum state vectors for all beliefs

**Example:**
```python
quantum = QuantumThinkingModule()
quantum.ingest(["Claim A", "Claim B"], context={
    "relations": [{"claim_a": "Claim A", "claim_b": "Claim B", "strength": 0.7}]
})
result = quantum.reason()
```

---

### `CriticalThinkingModule`

Evidence-based skeptical reasoning.

**Constructor:**
```python
CriticalThinkingModule(name: str = "CriticalThinking", config: Optional[Dict] = None)
```

**Parameters:**
- `evidence_threshold`: 0.6 - Min evidence quality
- `skepticism_level`: 0.7 - Skepticism factor
- `source_credibility_weight`: 0.8 - Source importance
- `logical_consistency_weight`: 0.9 - Logic importance
- `bias_detection_sensitivity`: 0.5 - Bias detection

**Input Format:**
```python
{
    "claims": [
        {
            "claim": "Statement",
            "evidence": ["evidence1", "evidence2"],
            "source": "source name"
        }
    ]
}
```

**Example:**
```python
critical = CriticalThinkingModule()
critical.ingest({
    "claims": [{
        "claim": "Coffee improves focus",
        "evidence": ["study 1", "study 2"],
        "source": "peer-reviewed journal"
    }]
})
result = critical.reason()
```

---

### `LateralThinkingModule`

Creative non-linear problem solving.

**Constructor:**
```python
LateralThinkingModule(name: str = "LateralThinking", config: Optional[Dict] = None)
```

**Parameters:**
- `creativity_factor`: 0.8 - Creativity level
- `randomness`: 0.6 - Random provocation frequency
- `perspective_diversity`: 0.7 - Alternative viewpoints
- `constraint_relaxation`: 0.5 - Constraint breaking
- `analogy_strength`: 0.6 - Analogy confidence

**Generates:**
- Random provocations
- Alternative perspectives
- Analogies from different domains
- Pattern-breaking ideas

**Example:**
```python
lateral = LateralThinkingModule()
lateral.ingest("How to reduce urban traffic?")
result = lateral.reason()
# Access creative alternatives
for insight in result.insights:
    print(insight)
```

---

### `SystemsThinkingModule`

Holistic interconnected analysis.

**Constructor:**
```python
SystemsThinkingModule(name: str = "SystemsThinking", config: Optional[Dict] = None)
```

**Parameters:**
- `connection_threshold`: 0.4 - Min connection strength
- `feedback_sensitivity`: 0.6 - Loop detection sensitivity
- `emergence_factor`: 0.7 - Emergent property weight
- `holistic_weight`: 0.8 - System-wide perspective
- `delay_awareness`: 0.5 - Time delay consideration

**Input Format:**
```python
{
    "elements": ["element1", "element2"],
    "connections": [
        {"from": "element1", "to": "element2", "strength": 0.8}
    ]
}
```

**Features:**
- Feedback loop detection
- Leverage point identification
- Emergence calculation
- Connection mapping

**Example:**
```python
systems = SystemsThinkingModule()
systems.ingest({
    "elements": ["population", "resources", "pollution"],
    "connections": [
        {"from": "population", "to": "resources", "strength": 0.8},
        {"from": "resources", "to": "pollution", "strength": 0.7},
        {"from": "pollution", "to": "population", "strength": -0.3}
    ]
})
result = systems.reason()
```

---

### `ProbabilisticThinkingModule`

Bayesian belief updating.

**Constructor:**
```python
ProbabilisticThinkingModule(name: str = "ProbabilisticThinking", config: Optional[Dict] = None)
```

**Parameters:**
- `prior_weight`: 0.3 - Prior probability weight
- `likelihood_weight`: 0.7 - Likelihood weight
- `uncertainty_tolerance`: 0.2 - Uncertainty acceptance
- `update_rate`: 0.5 - Belief update rate
- `evidence_threshold`: 0.6 - Evidence requirement

**Input Format:**
```python
{
    "Hypothesis A": {"prior": 0.6},
    "Hypothesis B": {"prior": 0.4}
}
```

**Example:**
```python
prob = ProbabilisticThinkingModule()
prob.ingest({
    "Market will rise": {"prior": 0.6},
    "Market will fall": {"prior": 0.4}
})
result = prob.reason()
# Access posteriors
print(result.belief_updates)
```

---

## Mesh Engine

### `ThinkingMeshEngine`

Orchestrates multiple thinking modules.

**Constructor:**
```python
ThinkingMeshEngine(modules: Optional[List[ThinkingModule]] = None)
```

**Methods:**

- `add_module(module: ThinkingModule, weight: float = 1.0) -> None`
  - Add a module to the mesh

- `remove_module(module_name: str) -> None`
  - Remove a module by name

- `set_fusion_strategy(strategy: str) -> None`
  - Set fusion strategy
  - Options: "weighted_average", "max_confidence", "min_confidence", "consensus", "adaptive"

- `ingest_all(input_data: Any, context: Optional[Dict] = None) -> None`
  - Feed input to all modules

- `reason_parallel() -> Dict[str, ThinkingOutput]`
  - Execute modules in parallel

- `reason_sequential(order: Optional[List[str]] = None) -> Dict[str, ThinkingOutput]`
  - Execute modules sequentially

- `reason_mesh(execution_mode: str = "parallel") -> ThinkingOutput`
  - Execute full mesh and fuse results

- `detect_cross_module_contradictions(outputs: Dict) -> List[Contradiction]`
  - Find contradictions between modules

- `adjust_weights_by_performance(feedback: Dict[str, float]) -> None`
  - Update weights based on performance

- `get_statistics() -> Dict[str, Any]`
  - Get mesh performance stats

- `export_mesh_state() -> Dict[str, Any]`
  - Export complete mesh state

**Example:**
```python
mesh = ThinkingMeshEngine()
mesh.add_module(QuantumThinkingModule(), weight=0.4)
mesh.add_module(CriticalThinkingModule(), weight=0.6)
mesh.set_fusion_strategy("consensus")

mesh.ingest_all("Complex problem")
result = mesh.reason_mesh(execution_mode="parallel")

# Get stats
stats = mesh.get_statistics()
print(f"Avg time: {stats['avg_processing_time']}")
```

---

## Helper Functions

### `create_thinking_mesh()`

Factory function to quickly create a mesh.

**Signature:**
```python
create_thinking_mesh(
    *thinking_types: str,
    **kwargs
) -> ThinkingMeshEngine
```

**Parameters:**
- `*thinking_types`: Names of thinking types ("quantum", "critical", "lateral", "systems", "probabilistic")
- `fusion_strategy`: Optional fusion strategy
- `weights`: Optional dict of module weights

**Example:**
```python
mesh = create_thinking_mesh(
    "quantum", "critical", "lateral",
    fusion_strategy="consensus",
    weights={"QuantumThinking": 0.5, "CriticalThinking": 0.3, "LateralThinking": 0.2}
)
```

---

### `quick_think()`

One-shot thinking for simple use cases.

**Signature:**
```python
quick_think(input_text: str, thinking_type: str = "quantum") -> dict
```

**Parameters:**
- `input_text`: Text to analyze
- `thinking_type`: Type of thinking ("quantum", "critical", "lateral", "systems", "probabilistic")

**Returns:** Dictionary with result

**Example:**
```python
result = quick_think("Is AI beneficial?", "critical")
print(result["insights"])
```

---

## Data Classes

### `BeliefState`

Represents a belief with confidence.

**Attributes:**
- `claim: str` - The belief statement
- `confidence: float` - Confidence level (0-1)
- `evidence: List[str]` - Supporting evidence
- `metadata: Dict` - Additional data
- `timestamp: str` - Creation time

**Methods:**
- `to_dict() -> Dict` - Convert to dictionary

---

### `Contradiction`

Represents a contradiction between beliefs.

**Attributes:**
- `belief_a: str` - First belief
- `belief_b: str` - Second belief
- `severity: float` - Contradiction severity (0-1)
- `explanation: str` - Why contradictory

**Methods:**
- `to_dict() -> Dict` - Convert to dictionary

---

### `ThinkingOutput`

Standard output from all modules.

**Attributes:**
- `module_name: str` - Name of module
- `belief_updates: Dict[str, float]` - Belief → confidence mappings
- `contradictions: List[Contradiction]` - Detected contradictions
- `insights: List[str]` - Generated insights
- `metadata: Dict` - Additional information
- `processing_time: float` - Time taken

**Methods:**
- `to_dict() -> Dict` - Convert to dictionary
- `to_json() -> str` - Convert to JSON string

---

## Advanced Usage

### Custom Thinking Module

```python
from THINKING_MODULE.core.base import ThinkingModule, ThinkingOutput

class EmotionalThinkingModule(ThinkingModule):
    def _initialize_parameters(self):
        return {"empathy": 0.8, "emotional_weight": 0.6}
    
    def ingest(self, input_data, context=None):
        # Your ingestion logic
        self.update_belief("emotional_content", 0.5)
    
    def reason(self):
        # Your reasoning logic
        return ThinkingOutput(
            module_name=self.name,
            belief_updates={"positive_emotion": 0.7},
            contradictions=[],
            insights=["Emotional analysis complete"]
        )

# Use it
emotional = EmotionalThinkingModule("EmotionalThinking")
emotional.ingest("Happy text")
result = emotional.reason()
```

### Integration Pattern

```python
# As middleware for LLM
from THINKING_MODULE import create_thinking_mesh

def enhance_llm(llm_output: str) -> dict:
    mesh = create_thinking_mesh("quantum", "critical")
    mesh.ingest_all(llm_output)
    result = mesh.reason_mesh()
    return {
        "original": llm_output,
        "enhanced": result.to_dict()
    }

# Use
enhanced = enhance_llm("AI is transforming healthcare")
```

---

## Error Handling

All methods may raise:
- `ValueError`: Invalid input or parameters
- `AttributeError`: Missing required attributes
- Standard Python exceptions

Recommended:
```python
try:
    result = quantum.reason()
except ValueError as e:
    print(f"Invalid input: {e}")
except Exception as e:
    print(f"Error: {e}")
```

---

For more examples, see `examples/` folder.
