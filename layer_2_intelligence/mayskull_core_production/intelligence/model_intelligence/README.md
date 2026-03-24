# ModelIntelligenceCore

**Transform LLM routing from API selection into cognitive model intelligence**

---

## 🧠 Philosophy

Models are not interchangeable APIs. Each model is a **cognitive entity** with:
- **Cognitive capabilities**: reasoning depth, creativity, determinism
- **Operational characteristics**: latency, reliability, throughput
- **Economic profile**: cost structure, scaling economics
- **Risk profile**: hallucination risk, safety alignment, compliance
- **Task affinities**: domains and tasks where they excel

**ModelIntelligenceCore** treats models as first-class intelligent agents and selects them using **multi-dimensional semantic analysis**, not simple rule-based routing.

---

## ✨ Features

### Core Capabilities

- **🗂️ Model Registry**: Thread-safe central repository for model intelligence profiles
- **📊 Multi-Dimensional Profiling**: 
  - Static profiling from known data
  - Dynamic profiling from runtime observations
  - Automatic profile updates
- **🏛️ Taxonomic Classification**: 
  - Cognitive classes (Basic → Frontier)
  - Operational classes (Ultra-Fast → Batch)
  - Economic classes (Free → Premium)
  - Trust classes (Unverified → Sovereign)
- **🎯 Intelligent Selection**: Semantic, not rule-based
  - Task affinity scoring
  - Quality-speed-cost tradeoffs
  - Risk assessment
  - Constraint satisfaction
- **📈 Economic Modeling**: Cost estimation, tracking, forecasting
- **⚡ Latency Modeling**: Performance prediction, SLA compliance
- **🛡️ Risk Intelligence**: Multi-dimensional risk assessment
- **🕸️ Capability Graph**: Model relationships (upgrades, alternatives, complements)

---

## 🏗️ Architecture

```
ModelIntelligenceCore/
├── schemas.py           # Typed data structures
├── registry.py          # Central model repository
├── profiler.py          # Static & dynamic profiling
├── taxonomy.py          # Classification system
├── scoring.py           # Multi-dimensional scoring
├── task_affinity.py     # Semantic task-model mapping
├── capability_graph.py  # Model relationship graph
├── cost_model.py        # Economic modeling
├── latency_model.py     # Performance modeling
├── risk_model.py        # Risk assessment
├── selector.py          # Intelligent selection engine
├── config.yaml          # Configuration
└── README.md            # This file
```

---

## 🚀 Quick Start

### 1. Initialize Registry and Profiler

```python
from S_TIER_LLM_CORE.intelligence.model_intelligence import (
    ModelRegistry,
    StaticProfiler,
    IntelligentSelector,
    SelectionRequest,
    TaskType,
)

# Create registry
registry = ModelRegistry()

# Build profiles for known models
profiler = StaticProfiler()

gpt4o_profile = profiler.build_profile("gpt-4o", "openai")
registry.register(gpt4o_profile)

gpt4o_mini_profile = profiler.build_profile("gpt-4o-mini", "openai")
registry.register(gpt4o_mini_profile)

claude_profile = profiler.build_profile("claude-3-5-sonnet-20241022", "anthropic")
registry.register(claude_profile)

print(f"Registered {registry.count()} models")
```

### 2. Select Model Intelligently

```python
# Create intelligent selector
selector = IntelligentSelector(registry)

# Define selection request
request = SelectionRequest(
    task_type=TaskType.CODE_GENERATION,
    weight_quality=0.40,    # Prioritize quality
    weight_speed=0.30,      # Then speed
    weight_cost=0.20,       # Then cost
    weight_safety=0.10,     # Then safety
    max_latency_ms=3000,    # Hard constraint
)

# Select optimal model
result = await selector.select(request)

print(f"Selected: {result.selected_model_id}")
print(f"Score: {result.selection_score:.3f}")
print(f"Reasoning: {result.reasoning}")
print(f"Expected latency: {result.expected_latency_ms:.0f}ms")
print(f"Expected cost: ${result.expected_cost_usd:.4f}")
```

**Output:**
```
Selected: claude-3-5-sonnet-20241022
Score: 0.892
Reasoning: Task: code_generation | Quality: 0.94 (affinity=0.90) | Speed: 0.80 (P95=2500ms) | Cost: 0.72 | Safety: 0.95 | Model specialized for code_generation
Expected latency: 2500ms
Expected cost: $0.0142
```

---

## 📖 Usage Examples

### Example 1: Cost-Optimized Selection

```python
request = SelectionRequest(
    task_type=TaskType.CHAT,
    weight_quality=0.20,    # Lower quality priority
    weight_speed=0.30,
    weight_cost=0.40,       # Maximize cost savings
    weight_safety=0.10,
    max_cost_usd=Decimal("0.001"),  # Budget constraint
)

result = await selector.select(request)
# Likely selects gpt-4o-mini (cheapest with acceptable quality)
```

### Example 2: Speed-Optimized Selection

```python
request = SelectionRequest(
    task_type=TaskType.CLASSIFICATION,
    weight_quality=0.25,
    weight_speed=0.50,      # Prioritize speed
    weight_cost=0.15,
    weight_safety=0.10,
    max_latency_ms=500,     # Strict latency requirement
)

result = await selector.select(request)
# Selects fastest model meeting quality requirements
```

### Example 3: Safety-Critical Selection

```python
request = SelectionRequest(
    task_type=TaskType.QUESTION_ANSWERING,
    weight_quality=0.30,
    weight_speed=0.10,
    weight_cost=0.10,
    weight_safety=0.50,     # Maximize safety
    required_capabilities={"content_filtering"},
)

result = await selector.select(request)
# Selects model with highest safety alignment
```

### Example 4: Dynamic Profiling

```python
from S_TIER_LLM_CORE.intelligence.model_intelligence import DynamicProfiler

dynamic_profiler = DynamicProfiler()

# Record observations during runtime
await dynamic_profiler.record_observation(
    model_id="gpt-4o",
    latency_ms=1850.0,
    cost_usd=Decimal("0.0035"),
    tokens_per_second=42.5,
    success=True,
    quality_score=0.92,
)

# Update profile with observed metrics
updated_profile = dynamic_profiler.update_profile_from_observations(gpt4o_profile)
registry.update("gpt-4o", updated_profile)
```

### Example 5: Capability Graph

```python
from S_TIER_LLM_CORE.intelligence.model_intelligence import CapabilityGraph

# Build capability graph
graph = CapabilityGraph()
graph.build_from_profiles(registry.get_all())

# Find upgrade paths
upgrades = graph.find_upgrades("gpt-4o-mini")
print(f"Upgrades from gpt-4o-mini: {upgrades}")
# Output: ['gpt-4o']

# Find alternatives
alternatives = graph.find_alternatives("claude-3-5-sonnet-20241022")
print(f"Alternatives: {alternatives}")
# Output: [('gpt-4o', 0.82), ...]
```

### Example 6: Cost Analysis

```python
from S_TIER_LLM_CORE.intelligence.model_intelligence import CostModel

cost_model = CostModel()

# Estimate costs
profiles = registry.get_all()
costs = cost_model.compare_costs(
    profiles,
    input_tokens=500,
    output_tokens=150
)

for model_id, cost in sorted(costs.items(), key=lambda x: x[1]):
    print(f"{model_id}: ${cost:.4f}")

# Find cheapest
cheapest_id, cheapest_cost = cost_model.find_cheapest(profiles, 500, 150)
print(f"Cheapest: {cheapest_id} at ${cheapest_cost:.4f}")
```

### Example 7: Risk Assessment

```python
from S_TIER_LLM_CORE.intelligence.model_intelligence import RiskModel, RiskLevel

risk_model = RiskModel()

# Assess risk
profile = registry.get("gpt-4o")
risk_level, risk_score = risk_model.assess_composite_risk(profile.risk_profile)

print(f"Risk level: {risk_level.value}")
print(f"Risk score: {risk_score:.2f}")

# Get mitigation recommendations
mitigations = risk_model.get_mitigation_recommendations(
    profile.risk_profile,
    task_type=TaskType.CODE_GENERATION
)

for mitigation in mitigations:
    print(f"- {mitigation}")

# Check compliance
compliant, violations = risk_model.check_compliance(
    profile.risk_profile,
    required_regulations={"GDPR", "SOC2"}
)
print(f"Compliant: {compliant}")
```

---

## 🔗 Integration with S_TIER_LLM_CORE

### Integration with Gateway

```python
from S_TIER_LLM_CORE.providers import ProviderGateway, GatewayRequest
from S_TIER_LLM_CORE.intelligence.model_intelligence import (
    ModelRegistry,
    StaticProfiler,
    IntelligentSelector,
    SelectionRequest,
    TaskType,
)

class IntelligentGateway(ProviderGateway):
    """Gateway with intelligent model selection."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Initialize intelligence
        self.registry = ModelRegistry()
        self.profiler = StaticProfiler()
        self.selector = IntelligentSelector(self.registry)
        
        # Build profiles for all available providers
        for provider_id in self.providers.keys():
            # Register models from each provider
            # (In production, iterate through available models)
            pass
    
    async def route_request(self, request: GatewayRequest) -> str:
        """
        Override routing with intelligent selection.
        """
        # Convert GatewayRequest to SelectionRequest
        selection_request = SelectionRequest(
            task_type=self._infer_task_type(request),
            weight_quality=0.3,
            weight_speed=0.3,
            weight_cost=0.2,
            weight_safety=0.2,
        )
        
        # Select model intelligently
        result = await self.selector.select(selection_request)
        
        if result:
            return result.selected_model_id
        else:
            # Fallback to default routing
            return await super().route_request(request)
    
    def _infer_task_type(self, request: GatewayRequest) -> TaskType:
        """Infer task type from request (simplified)."""
        # Analyze messages, task_type hint, etc.
        if request.task_type:
            return TaskType(request.task_type)
        return TaskType.CHAT  # Default
```

### Integration with Fallback System

```python
from S_TIER_LLM_CORE.reliability import CircuitBreaker

class IntelligentFallback:
    """Fallback system using capability graph."""
    
    def __init__(self, registry: ModelRegistry):
        self.registry = registry
        self.graph = CapabilityGraph()
        self.graph.build_from_profiles(registry.get_all())
    
    async def get_fallback_model(
        self,
        failed_model_id: str,
        original_request: SelectionRequest,
    ) -> Optional[str]:
        """
        Get intelligent fallback when a model fails.
        """
        # Try downgrade first (cheaper, faster)
        downgrades = self.graph.find_downgrades(failed_model_id)
        if downgrades:
            return downgrades[0]
        
        # Try alternatives
        alternatives = self.graph.find_alternatives(failed_model_id)
        if alternatives:
            return alternatives[0][0]  # Highest similarity
        
        # Re-select excluding failed model
        original_request.excluded_models = {failed_model_id}
        selector = IntelligentSelector(self.registry)
        result = await selector.select(original_request)
        
        return result.selected_model_id if result else None
```

### Integration with Diagnostics

```python
from S_TIER_LLM_CORE.observability import HealthChecker

class IntelligenceHealthCheck:
    """Health check for model intelligence system."""
    
    def __init__(self, registry: ModelRegistry, selector: IntelligentSelector):
        self.registry = registry
        self.selector = selector
    
    async def check_health(self) -> Dict[str, Any]:
        """Comprehensive health check."""
        stats = self.registry.get_statistics()
        selection_stats = self.selector.get_selection_statistics()
        
        return {
            "status": "healthy",
            "registry": {
                "total_models": stats['total_models'],
                "by_provider": stats['by_provider'],
            },
            "selector": {
                "total_selections": selection_stats['total_selections'],
                "top_models": list(selection_stats['by_model'].items())[:5],
            },
        }
```

---

## ⚙️ Configuration

Configuration is in `config.yaml`. Key settings:

```yaml
enabled: true
auto_profile: true
dynamic_learning: true

weights:
  safety: 0.25
  cost: 0.20
  latency: 0.15
  reasoning: 0.25
  reliability: 0.15

selection:
  default_task_type: "chat"
  cache_selections: true
  cache_ttl_seconds: 300

integration:
  inject_into_gateway: true
  override_router: false
  expose_metrics: true
```

Load configuration:

```python
import yaml
from pathlib import Path

config_path = Path("config.yaml")
with open(config_path) as f:
    config = yaml.safe_load(f)

# Use config in components
registry = ModelRegistry(
    persistence_path=config['registry']['persistence_path']
)
```

---

## 🧪 Testing

```python
import pytest
from S_TIER_LLM_CORE.intelligence.model_intelligence import *

@pytest.mark.asyncio
async def test_intelligent_selection():
    """Test intelligent model selection."""
    registry = ModelRegistry()
    profiler = StaticProfiler()
    
    # Register models
    gpt4o = profiler.build_profile("gpt-4o", "openai")
    registry.register(gpt4o)
    
    # Select
    selector = IntelligentSelector(registry)
    request = SelectionRequest(
        task_type=TaskType.CHAT,
        weight_quality=0.5,
        weight_speed=0.5,
    )
    
    result = await selector.select(request)
    
    assert result is not None
    assert result.selected_model_id == "gpt-4o"
    assert 0 <= result.selection_score <= 1
```

---

## 📊 Monitoring & Observability

The system exposes comprehensive metrics:

```python
# Registry statistics
stats = registry.get_statistics()
print(f"Total models: {stats['total_models']}")
print(f"By provider: {stats['by_provider']}")

# Selection statistics
selection_stats = selector.get_selection_statistics()
print(f"Total selections: {selection_stats['total_selections']}")
print(f"Most selected: {selection_stats['by_model']}")

# Dynamic profiling metrics
from S_TIER_LLM_CORE.intelligence.model_intelligence import LatencyModel, CostModel

latency_model = LatencyModel()
observed = latency_model.get_observed_percentiles("gpt-4o", days=7)
print(f"Observed P95: {observed['p95']:.0f}ms")

cost_model = CostModel()
usage = cost_model.get_usage_summary("gpt-4o", days=30)
print(f"Total cost (30d): ${usage['total_cost']:.2f}")
```

---

## 🛠️ Advanced Features

### Custom Scoring Weights

```python
# Override default scoring weights
custom_request = SelectionRequest(
    task_type=TaskType.ANALYSIS,
    weight_quality=0.50,      # 50% quality
    weight_speed=0.10,        # 10% speed
    weight_cost=0.10,         # 10% cost
    weight_safety=0.30,       # 30% safety
)
```

### Hard Constraints

```python
request = SelectionRequest(
    task_type=TaskType.CODE_GENERATION,
    max_latency_ms=1000,                 # P95 must be < 1s
    max_cost_usd=Decimal("0.01"),        # Max $0.01 per request
    min_reasoning_score=0.80,            # Min reasoning capability
    required_capabilities={"streaming", "tools"},
    allowed_providers={"openai", "anthropic"},
    excluded_models={"gpt-4o-mini"},
)
```

### Event Hooks

```python
def on_model_registered(profile: ModelProfile):
    print(f"New model registered: {profile.model_id}")

registry.on_register(on_model_registered)
```

---

## 🚢 Deployment

### 1. Update core_config.yaml

```yaml
model_intelligence:
  enabled: true
  auto_profile: true
  dynamic_learning: true
  safety_weight: 0.25
  cost_weight: 0.20
  latency_weight: 0.15
  reasoning_weight: 0.25
  reliability_weight: 0.15
```

### 2. Initialize in Application

```python
from S_TIER_LLM_CORE import CoreManager
from S_TIER_LLM_CORE.intelligence.model_intelligence import (
    ModelRegistry,
    StaticProfiler,
    IntelligentSelector,
)

# Core initialization
core = CoreManager()

# Initialize model intelligence
registry = ModelRegistry()
profiler = StaticProfiler()
selector = IntelligentSelector(registry)

# Register known models
for model_id in ["gpt-4o", "gpt-4o-mini", "claude-3-5-sonnet-20241022"]:
    profile = profiler.build_profile(model_id, "provider")
    if profile:
        registry.register(profile)

# Attach to gateway
core.gateway.set_intelligent_selector(selector)
```

---

## 📚 API Reference

### ModelRegistry
- `register(profile: ModelProfile)` - Register model
- `update(model_id: str, profile: ModelProfile)` - Update profile
- `get(model_id: str) -> Optional[ModelProfile]` - Get profile
- `find_by_task_type(task_type: TaskType) -> List[ModelProfile]` - Query by task
- `find_by_max_latency(max_ms: float) -> List[ModelProfile]` - Query by latency

### IntelligentSelector
- `async select(request: SelectionRequest) -> Optional[SelectionResult]` - Select model
- `get_selection_statistics() -> Dict` - Get selection stats

### StaticProfiler
- `build_profile(model_id: str, provider: str) -> Optional[ModelProfile]` - Build profile

### DynamicProfiler
- `async record_observation(...)` - Record runtime observation
- `update_profile_from_observations(profile: ModelProfile) -> ModelProfile` - Update profile

---

## 🎯 Roadmap

- [ ] ML-based dynamic profiling
- [ ] Multi-model ensemble selection
- [ ] Automatic A/B testing
- [ ] Cost optimization recommendations
- [ ] Predictive scaling
- [ ] Custom model registration API

---

## 📄 License

Part of S_TIER_LLM_CORE v1.1.0 - Production-grade LLM orchestration framework

---

## 🤝 Contributing

This is a flagship kernel extension. Contributions should maintain:
- Production-grade code quality
- Full type safety
- Comprehensive testing
- Enterprise auditability
- Zero placeholders/stubs
