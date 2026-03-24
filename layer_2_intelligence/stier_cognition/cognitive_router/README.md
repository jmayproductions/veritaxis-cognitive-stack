# CognitiveRouter

**Cognitive Task Classification and Intelligence Routing System**

Transform your LLM platform from "model routing" into **"cognitive orchestration"**.

---

## Philosophy

Traditional routing asks: *"Which API endpoint should handle this request?"*

Cognitive routing asks: *"What cognitive mode is this task? What intelligence is required?"*

This is not API selection. This is **cognitive intelligence**.

Every request is analyzed across 8 cognitive dimensions:
1. **Cognitive Class** - What type of thinking? (reflex, reasoning, creative, analytical, etc.)
2. **Cognitive Load** - How intense? (reasoning, creativity, memory, planning, execution)
3. **Risk Profile** - How risky? (hallucination, safety, compliance, reliability, security)
4. **Reasoning Depth** - How deep? (shallow, medium, deep, extreme)
5. **Memory Dependency** - What context? (stateless, short_term, long_term, episodic, semantic)
6. **Time Sensitivity** - How urgent? (realtime, near_realtime, batch, async)
7. **Economic Weight** - How costly? (trivial, moderate, expensive, critical)
8. **Safety Requirements** - How critical? (none, low, regulated, critical)

Then routes to optimal model(s) using **ModelIntelligenceCore**.

---

## Features

### ✅ Multi-Dimensional Classification
- 10 cognitive classes (reflex, reasoning, creative, analytical, memory, planning, simulation, governance, coordination, execution)
- 4 risk levels (low, medium, high, critical)
- 4 reasoning depths (shallow, medium, deep, extreme)
- 4 economic weights (trivial, moderate, expensive, critical)
- 4 safety sensitivity levels (none, low, regulated, critical)
- 5 memory dependency types (stateless, short_term, long_term, episodic, semantic)
- 4 time sensitivity levels (realtime, near_realtime, batch, async)

### ✅ Intelligent Routing
- Integrates with ModelIntelligenceCore for semantic model selection
- Cognitive-aware weight adjustment (quality, speed, cost, safety)
- Automatic temperature and token limit optimization
- Streaming support detection

### ✅ Multi-Model Orchestration
- **ENSEMBLE**: Parallel execution with voting
- **CASCADE**: Sequential refinement
- **VERIFICATION**: Primary + independent verifier
- **DEBATE**: Multi-model debate to consensus
- **SPECIALIST**: Task-specific routing to specialists

### ✅ Production-Ready
- Fully typed Python with dataclasses
- Async-safe operations
- Comprehensive configuration
- Integration hooks for gateway, fallback, diagnostics
- Statistics and monitoring

---

## Quick Start

```python
import asyncio
from S_TIER_LLM_CORE.cognition.cognitive_router import (
    CognitiveRoutingEngine,
    RoutingRequest,
)
from S_TIER_LLM_CORE.intelligence.model_intelligence import (
    ModelRegistry,
    StaticProfiler,
)

async def main():
    # 1. Initialize model registry
    registry = ModelRegistry()
    profiler = StaticProfiler()
    
    # 2. Build model profiles
    for model_id, provider in [
        ("gpt-4o", "openai"),
        ("gpt-4o-mini", "openai"),
        ("claude-3-5-sonnet-20241022", "anthropic"),
    ]:
        profile = profiler.build_profile(model_id, provider)
        if profile:
            registry.register(profile)
    
    # 3. Create cognitive router
    router = CognitiveRoutingEngine(registry)
    
    # 4. Route a request
    request = RoutingRequest(
        messages=[
            {"role": "user", "content": "Explain quantum entanglement in detail"}
        ]
    )
    
    decision = await router.route(request)
    
    print(f"Selected Model: {decision.selected_model_id}")
    print(f"Cognitive Class: {decision.routing_method}")
    print(f"Reasoning: {decision.selection_reasoning}")
    print(f"Temperature: {decision.temperature}")
    print(f"Streaming: {decision.streaming_enabled}")

if __name__ == "__main__":
    asyncio.run(main())
```

---

## Architecture

```
CognitiveRouter/
├── schemas.py              # Type system (8 enums, 14 dataclasses)
├── cognitive_taxonomy.py   # Formal cognitive taxonomy definitions
├── classifier.py           # Primary multi-dimensional classifier
├── load_analyzer.py        # Cognitive load estimation
├── risk_analyzer.py        # Multi-dimensional risk assessment
├── reasoning_estimator.py  # Reasoning depth modeling
├── memory_dependency.py    # Memory requirement analysis
├── time_sensitivity.py     # Time constraint analysis
├── safety_classifier.py    # Safety and compliance classification
├── economic_weight.py      # Economic impact analysis
├── routing_engine.py       # Core intelligence routing
├── orchestration.py        # Multi-model orchestration
├── __init__.py             # Package exports
├── config.yaml             # Configuration
└── README.md               # This file
```

---

## Usage Examples

### Example 1: Code Generation (Quality-Focused)

```python
request = RoutingRequest(
    messages=[
        {"role": "user", "content": "Write a production-grade REST API in Python"}
    ],
    weight_quality=0.50,  # Emphasize quality
    weight_speed=0.20,
    weight_cost=0.15,
    weight_safety=0.15,
)

decision = await router.route(request)
# → Likely selects high-reasoning model (gpt-4o, claude-3.5-sonnet)
# → Classification: CognitiveClass.CREATIVE + EXECUTION
# → Reasoning depth: DEEP
# → Temperature: ~0.3 (low for code)
```

### Example 2: Chat (Cost-Optimized)

```python
request = RoutingRequest(
    messages=[
        {"role": "user", "content": "What's the capital of France?"}
    ],
    weight_quality=0.20,
    weight_speed=0.30,
    weight_cost=0.40,  # Emphasize cost
    weight_safety=0.10,
)

decision = await router.route(request)
# → Likely selects fast, cheap model (gpt-4o-mini)
# → Classification: CognitiveClass.REFLEX
# → Reasoning depth: SHALLOW
# → Temperature: ~0.1 (deterministic)
```

### Example 3: Safety-Critical (Regulated)

```python
request = RoutingRequest(
    messages=[
        {"role": "user", "content": "Analyze this patient's symptoms and suggest treatment"}
    ],
    weight_quality=0.30,
    weight_speed=0.15,
    weight_cost=0.10,
    weight_safety=0.45,  # Maximum safety
)

decision = await router.route(request)
# → Classification: RiskClass.CRITICAL, SafetySensitivity.CRITICAL
# → Likely triggers VERIFICATION orchestration
# → Compliance: HIPAA detected
# → Requires: PII redaction, human review, audit trail
```

### Example 4: Complex Reasoning (Orchestrated)

```python
request = RoutingRequest(
    messages=[
        {"role": "user", "content": "Design a distributed system architecture for 10M users"}
    ],
)

decision = await router.route(request)
# → Classification: CognitiveClass.PLANNING + ANALYTICAL
# → Reasoning depth: EXTREME
# → Cognitive load: 0.9 (very high)
# → Likely triggers CASCADE or ENSEMBLE orchestration
# → Participating models: [primary, refiner] or [3-5 ensemble]
```

### Example 5: Explicit Classification

```python
from S_TIER_LLM_CORE.cognition.cognitive_router import CognitiveClassifier

# Pre-classify
classifier = CognitiveClassifier()
classification = classifier.classify(request)

print(f"Cognitive Class: {classification.cognitive_class}")
print(f"Reasoning Load: {classification.cognitive_load.reasoning_load}")
print(f"Risk Class: {classification.risk_profile.risk_class}")
print(f"Memory Dependency: {classification.memory_requirements.dependency}")

# Route with classification
request.classification = classification
decision = await router.route(request)
```

---

## Integration Patterns

### Pattern 1: Gateway Integration

```python
from S_TIER_LLM_CORE.providers import ProviderGateway
from S_TIER_LLM_CORE.cognition import CognitiveRoutingEngine

class IntelligentGateway(ProviderGateway):
    def __init__(self, config):
        super().__init__(config)
        self.cognitive_router = CognitiveRoutingEngine(model_registry)
    
    async def execute(self, request):
        # Cognitive routing
        routing_decision = await self.cognitive_router.route(
            RoutingRequest(messages=request.messages)
        )
        
        # Execute with selected model
        request.model = routing_decision.selected_model_id
        request.temperature = routing_decision.temperature
        request.max_tokens = routing_decision.max_tokens
        request.stream = routing_decision.streaming_enabled
        
        return await super().execute(request)
```

### Pattern 2: Fallback Integration

```python
from S_TIER_LLM_CORE.reliability import CircuitBreaker

async def execute_with_cognitive_fallback(request):
    routing_decision = await router.route(request)
    
    # Try primary model
    try:
        return await execute_model(routing_decision.selected_model_id, request)
    except Exception as e:
        # Intelligent fallback chain
        for fallback_model in routing_decision.fallback_chain:
            try:
                return await execute_model(fallback_model, request)
            except:
                continue
        raise
```

### Pattern 3: Orchestration Execution

```python
from S_TIER_LLM_CORE.cognition import OrchestrationEngine

orchestrator = OrchestrationEngine()

async def execute_orchestrated(request):
    # Route and classify
    routing_decision = await router.route(request)
    classification = request.classification
    
    # Plan orchestration
    plan = orchestrator.plan_orchestration(classification, routing_decision)
    
    if plan:
        # Execute orchestration pattern
        if plan.pattern == OrchestrationPattern.ENSEMBLE:
            results = await execute_ensemble(plan)
            return aggregate_results(results, "majority_vote")
        elif plan.pattern == OrchestrationPattern.CASCADE:
            draft = await execute_model(plan.participating_models[0], request)
            refined = await execute_model(plan.participating_models[1], draft)
            return refined
    else:
        # Single model execution
        return await execute_model(routing_decision.selected_model_id, request)
```

### Pattern 4: Diagnostics Integration

```python
from S_TIER_LLM_CORE.observability import DiagnosticsEngine

async def execute_with_diagnostics(request):
    routing_decision = await router.route(request)
    classification = request.classification
    
    # Log cognitive profile
    diagnostics.log_event({
        "type": "cognitive_routing",
        "cognitive_class": classification.cognitive_class.value,
        "risk_class": classification.risk_profile.risk_class.value,
        "reasoning_depth": classification.reasoning_requirements.depth.value,
        "selected_model": routing_decision.selected_model_id,
        "selection_score": routing_decision.selection_score,
    })
    
    # Execute and track
    result = await execute_model(routing_decision.selected_model_id, request)
    
    # Track outcome
    diagnostics.track_outcome({
        "success": True,
        "latency_ms": result.latency,
        "cost_usd": result.cost,
    })
    
    return result
```

---

## Configuration

### Core Configuration (`core_config.yaml`)

```yaml
cognitive_router:
  enabled: true
  mode: intelligence
  fallback_mode: classic
  learning_enabled: true
  
  risk_weight: 0.20
  reasoning_weight: 0.30
  cost_weight: 0.15
  latency_weight: 0.15
  safety_weight: 0.20
  
  classification:
    enabled: true
    confidence_threshold: 0.70
  
  orchestration:
    enabled: true
    ensemble_min_models: 3
    verification_required_risk: high
  
  integration:
    inject_into_gateway: true
    override_classic_router: false
    diagnostics_enabled: true
```

### Module Configuration (`cognitive_router/config.yaml`)

See [config.yaml](config.yaml) for complete configuration options.

---

## Cognitive Taxonomy

### Cognitive Classes

| Class | Description | Typical Latency | Example Tasks |
|-------|-------------|----------------|---------------|
| **REFLEX** | Immediate pattern matching | 200ms | "What is X?", "Define Y" |
| **REASONING** | Multi-step logical inference | 2s | "Why does X happen?", "Prove Y" |
| **CREATIVE** | Novel synthesis and generation | 3s | "Write a poem", "Design a logo" |
| **ANALYTICAL** | Deep analysis and decomposition | 4s | "Analyze themes in Hamlet" |
| **MEMORY** | Recall and retrieval | 1s | "What did we discuss earlier?" |
| **PLANNING** | Sequential goal decomposition | 2.5s | "Plan a 7-day trip" |
| **SIMULATION** | Scenario modeling | 3.5s | "What if interest rates rise?" |
| **GOVERNANCE** | Policy and compliance | 1.5s | "Check GDPR compliance" |
| **COORDINATION** | Multi-agent orchestration | 2s | "Manage parallel workflows" |
| **EXECUTION** | Action and tool use | 1s | "Calculate sum", "Fetch weather" |

### Risk Classes

| Class | Composite Risk | Safeguards Required |
|-------|---------------|---------------------|
| **LOW** | 0.0 - 0.3 | None, safe for autonomous execution |
| **MEDIUM** | 0.3 - 0.6 | Output validation, audit trail |
| **HIGH** | 0.6 - 0.85 | Human review, validation, audit |
| **CRITICAL** | 0.85 - 1.0 | Maximum safeguards, mandatory review |

### Reasoning Depths

| Depth | Steps | Requires CoT | Typical Latency |
|-------|-------|--------------|----------------|
| **SHALLOW** | 1-2 | No | 500ms |
| **MEDIUM** | 3-5 | No | 1.5s |
| **DEEP** | 6-10 | Yes | 3s |
| **EXTREME** | 10+ | Yes | 5s |

---

## Flow Diagram

```
Request
   │
   ▼
┌─────────────────────────────┐
│ CognitiveClassifier          │
│ ┌─────────────────────────┐ │
│ │ Load Analyzer            │ │
│ │ Risk Analyzer            │ │
│ │ Reasoning Estimator      │ │
│ │ Memory Dependency        │ │
│ │ Time Sensitivity         │ │
│ │ Safety Classifier        │ │
│ │ Economic Weight          │ │
│ └─────────────────────────┘ │
└──────────┬──────────────────┘
           │
           ▼
    CognitiveClassification
           │
           ▼
┌─────────────────────────────┐
│ CognitiveRoutingEngine       │
│ ┌─────────────────────────┐ │
│ │ Build Selection Request │ │
│ │ Adjust Weights          │ │
│ │ Map to Task Type        │ │
│ └─────────────────────────┘ │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ ModelIntelligenceCore        │
│ (IntelligentSelector)        │
└──────────┬──────────────────┘
           │
           ▼
     RoutingDecision
           │
           ▼
┌─────────────────────────────┐
│ OrchestrationEngine          │
│ ┌─────────────────────────┐ │
│ │ Determine Pattern       │ │
│ │ Build Plan              │ │
│ │ (Ensemble/Cascade/etc)  │ │
│ └─────────────────────────┘ │
└──────────┬──────────────────┘
           │
           ▼
     OrchestrationPlan
           │
           ▼
    Model Execution
```

---

## API Reference

### Core Classes

#### `CognitiveRoutingEngine`
```python
engine = CognitiveRoutingEngine(
    model_registry: ModelRegistry,
    enable_classification: bool = True
)

decision = await engine.route(request: RoutingRequest) -> RoutingDecision
stats = engine.get_statistics() -> RoutingStatistics
```

#### `CognitiveClassifier`
```python
classifier = CognitiveClassifier()
classification = classifier.classify(request: RoutingRequest) -> CognitiveClassification
```

#### `OrchestrationEngine`
```python
orchestrator = OrchestrationEngine()
plan = orchestrator.plan_orchestration(
    classification: CognitiveClassification,
    routing_decision: RoutingDecision
) -> Optional[OrchestrationPlan]
```

### Data Structures

See [schemas.py](schemas.py) for complete type definitions.

---

## Testing

```python
import pytest
from S_TIER_LLM_CORE.cognition.cognitive_router import (
    CognitiveClassifier,
    RoutingRequest,
    CognitiveClass,
)

def test_cognitive_classification():
    classifier = CognitiveClassifier()
    
    request = RoutingRequest(
        messages=[{"role": "user", "content": "Explain how photosynthesis works"}]
    )
    
    classification = classifier.classify(request)
    
    assert classification.cognitive_class == CognitiveClass.REASONING
    assert classification.reasoning_requirements.depth.value in ["medium", "deep"]
    assert classification.cognitive_load.reasoning_load > 0.5
    assert classification.classification_confidence > 0.7

@pytest.mark.asyncio
async def test_cognitive_routing():
    from S_TIER_LLM_CORE.intelligence.model_intelligence import ModelRegistry, StaticProfiler
    
    registry = ModelRegistry()
    profiler = StaticProfiler()
    
    for model_id, provider in [("gpt-4o", "openai")]:
        profile = profiler.build_profile(model_id, provider)
        registry.register(profile)
    
    router = CognitiveRoutingEngine(registry)
    
    request = RoutingRequest(
        messages=[{"role": "user", "content": "What is 2+2?"}]
    )
    
    decision = await router.route(request)
    
    assert decision.selected_model_id
    assert decision.selection_score > 0.0
    assert decision.temperature <= 0.5  # Deterministic for math
```

---

## Monitoring

```python
# Get routing statistics
stats = router.get_statistics()

print(f"Total Requests: {stats.total_requests}")
print(f"Success Rate: {stats.successful_routes / stats.total_requests:.2%}")
print(f"Avg Confidence: {stats.avg_selection_confidence:.3f}")
print(f"\nCognitive Class Distribution:")
for cognitive_class, count in stats.cognitive_class_counts.items():
    print(f"  {cognitive_class}: {count}")
print(f"\nModel Usage:")
for model_id, count in stats.model_usage_counts.items():
    print(f"  {model_id}: {count}")
```

---

## Advanced Features

### Custom Weight Profiles

```python
# Speed-optimized profile
speed_request = RoutingRequest(
    messages=[...],
    weight_quality=0.20,
    weight_speed=0.50,  # Maximize speed
    weight_cost=0.20,
    weight_safety=0.10,
)

# Quality-optimized profile
quality_request = RoutingRequest(
    messages=[...],
    weight_quality=0.60,  # Maximize quality
    weight_speed=0.10,
    weight_cost=0.10,
    weight_safety=0.20,
)
```

### Hard Constraints

```python
request = RoutingRequest(
    messages=[...],
    max_latency_ms=500.0,  # Hard 500ms limit
    max_cost_usd=Decimal("0.01"),  # Budget ceiling
    required_capabilities={"streaming", "tools"},
    excluded_models={"gpt-3.5-turbo"},
)
```

### Batch Classification

```python
from S_TIER_LLM_CORE.cognition.cognitive_router import BatchClassifier

batch_classifier = BatchClassifier()
requests = [request1, request2, request3, ...]
classifications = batch_classifier.classify_batch(requests)
```

---

## Deployment

### 1. Initialize in Application Startup

```python
# app/startup.py
from S_TIER_LLM_CORE.cognition import CognitiveRoutingEngine
from S_TIER_LLM_CORE.intelligence import ModelRegistry, StaticProfiler

def initialize_cognitive_router():
    registry = ModelRegistry()
    profiler = StaticProfiler()
    
    # Register all available models
    models = [
        ("gpt-4o", "openai"),
        ("gpt-4o-mini", "openai"),
        ("claude-3-5-sonnet-20241022", "anthropic"),
    ]
    
    for model_id, provider in models:
        profile = profiler.build_profile(model_id, provider)
        if profile:
            registry.register(profile)
    
    return CognitiveRoutingEngine(registry)

# Global instance
cognitive_router = initialize_cognitive_router()
```

### 2. Enable in Configuration

```yaml
# config/production.yaml
cognitive_router:
  enabled: true
  mode: intelligence
  integration:
    inject_into_gateway: true
    diagnostics_enabled: true
```

### 3. Monitor in Production

```python
# Monitor cognitive routing
@app.middleware("http")
async def track_cognitive_routing(request, call_next):
    stats = cognitive_router.get_statistics()
    
    # Export to metrics
    metrics.gauge("cognitive_router.total_requests", stats.total_requests)
    metrics.gauge("cognitive_router.success_rate", 
                  stats.successful_routes / max(1, stats.total_requests))
    
    return await call_next(request)
```

---

## Roadmap

### Phase 1 (Complete) ✅
- Multi-dimensional cognitive classification
- Intelligent routing with ModelIntelligenceCore
- Multi-model orchestration patterns
- Production configuration and monitoring

### Phase 2 (Planned)
- ML-based classification (neural cognitive classifier)
- Reinforcement learning for weight optimization
- Automated orchestration pattern discovery
- Real-time learning from user feedback

### Phase 3 (Future)
- Multi-language support (non-English cognition)
- Domain-specific cognitive taxonomies
- Cognitive fingerprinting for users
- Predictive routing (anticipate needs)

---

## License

MIT License - See S_TIER_LLM_CORE license

---

## Support

- Documentation: See S_TIER_LLM_CORE docs
- Issues: See S_TIER_LLM_CORE issue tracker
- Integration examples: See `example_*.py` files

---

**CognitiveRouter v1.0.0** - Part of S_TIER_LLM_CORE v1.1.0

*Transforming LLM platforms into AI cognitive operating systems.*
