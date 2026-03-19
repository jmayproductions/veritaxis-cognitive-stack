# Quick Start Guide

Get MaySkull up and running in 5 minutes with either the core system or the Local LLM Stack.

## 🚀 LLM Stack Quick Start (Recommended)

The Local LLM Stack provides complete multimodal AI inference ready to use:

### 30-Second Setup

```bash
cd scripts/llm_stack
pip install -r requirements.txt

# Windows
jam_mode.bat

# Linux/Mac
./jam_mode.sh
```

Then open http://localhost:8010/static/index.html and start analyzing images and audio!

**[→ Full LLM Stack Documentation](../FINAL_ROADMAP_MODULES.md)**

---

## Core MaySkull Installation

This guide will get you up and running with MaySkull in 5 minutes.

## Step 1: Install MaySkull

```bash
pip install mayskull
```

## Step 2: Basic Usage

### Simple Request Routing

```python
from mayskull.routing import get_router, ModelEndpoint

# Get router instance
router = get_router()

# Register model endpoints
router.register_endpoint(ModelEndpoint(
    model_id="gpt-4",
    provider="openai",
    cost_per_1k_tokens=0.03,
    avg_latency_ms=1500,
    quality_score=0.95
))

router.register_endpoint(ModelEndpoint(
    model_id="claude-3-opus",
    provider="anthropic",
    cost_per_1k_tokens=0.015,
    avg_latency_ms=1200,
    quality_score=0.92
))

# Select best model based on strategy
model_id = router.select_model(
    prompt="Explain quantum computing",
    strategy="cost_optimized"
)

print(f"Selected model: {model_id}")
# Output: Selected model: claude-3-opus (cheaper)
```

### Add Caching

```python
from mayskull.caching import get_cache

# Get cache instance
cache = get_cache()

# Check cache first
prompt = "What is AI?"
result = cache.get(prompt)

if not result:
    # Generate response
    result = your_llm_call(prompt)
    
    # Cache for 1 hour
    cache.set(prompt, result, ttl=3600)

print(result)
```

### Add Observability

```python
from mayskull.observability import get_tracer, SpanKind

# Get tracer
tracer = get_tracer()

# Trace your operations
with tracer.span("user_query", SpanKind.INTERNAL) as span:
    span.set_attribute("user_id", "user123")
    span.set_attribute("prompt_length", len(prompt))
    
    # Your inference code
    result = generate_response(prompt)
    
    span.set_attribute("response_length", len(result))

# View traces in Jaeger or Zipkin
```

### Complete Pipeline Example

```python
from mayskull.routing import get_router, ModelEndpoint
from mayskull.caching import get_cache
from mayskull.observability import get_tracer, SpanKind

def process_request(prompt: str, user_id: str) -> str:
    """Complete request processing with routing, caching, and tracing"""
    
    router = get_router()
    cache = get_cache()
    tracer = get_tracer()
    
    with tracer.span("process_request") as span:
        span.set_attribute("user_id", user_id)
        span.set_attribute("prompt", prompt)
        
        # Check cache
        with tracer.span("cache_lookup", SpanKind.INTERNAL):
            cached_result = cache.get(prompt)
        
        if cached_result:
            span.set_attribute("cache_hit", True)
            return cached_result
        
        span.set_attribute("cache_hit", False)
        
        # Select model
        with tracer.span("model_selection", SpanKind.INTERNAL):
            model_id = router.select_model(prompt)
            span.set_attribute("selected_model", model_id)
        
        # Generate response
        with tracer.span("inference", SpanKind.INTERNAL):
            result = your_inference_function(model_id, prompt)
        
        # Cache result
        with tracer.span("cache_store", SpanKind.INTERNAL):
            cache.set(prompt, result, ttl=3600)
        
        return result

# Use it
response = process_request(
    prompt="Explain machine learning",
    user_id="user123"
)
print(response)
```

## Step 3: Production Features

### Secrets Management

```python
from mayskull.security import SecretsManager

secrets = SecretsManager()

# Store API key
secrets.set("openai_api_key", "sk-...", expires_in_days=90)

# Retrieve securely
api_key = secrets.get("openai_api_key")
```

### Multi-Region Deployment

```python
from mayskull.deployment import get_region_manager, Region

manager = get_region_manager()

# Select optimal region
region = manager.select_region(prefer_latency=True)

# Get endpoint
endpoint = manager.get_endpoint(region)
print(f"Using endpoint: {endpoint.endpoint_url}")
```

### Performance Profiling

```python
from mayskull.performance import get_profiler

profiler = get_profiler()

# Profile code block
with profiler.profile("inference_call"):
    result = expensive_operation()

# Get performance report
report = profiler.generate_report()
print(f"Slowest operations: {report['slowest_operations']}")
```

### Compliance Verification

```python
from mayskull.compliance import ComplianceVerifier

verifier = ComplianceVerifier()

# Verify GDPR compliance
gdpr_result = verifier.verify_gdpr_requirements()
print(f"GDPR Status: {gdpr_result['status']}")

# Generate full report
report = verifier.generate_compliance_report()
```

## Step 4: Testing

```python
# Run integration tests
pytest tests/integration/

# Run load tests
python -m mayskull.load_test --requests 1000 --concurrency 100
```

## Next Steps

- [Architecture Overview](../concepts/architecture.md)
- [API Reference](../api/security.md)
- [Deployment Guide](../deployment/checklist.md)
- [Performance Tuning](../operations/performance.md)

## Common Patterns

### Pattern 1: Cost-Optimized AI

```python
router.strategy = "cost_optimized"
model = router.select_model(prompt)  # Selects cheapest model
```

### Pattern 2: Quality-First

```python
router.strategy = "quality_first"
model = router.select_model(prompt)  # Selects highest quality
```

### Pattern 3: A/B Testing

```python
from mayskull.routing import ABTestConfig

config = ABTestConfig(
    variant_a="gpt-4",
    variant_b="claude-3",
    traffic_split=0.5
)
model = router.select_model(prompt, ab_config=config)
```

### Pattern 4: Canary Deployment

```python
from mayskull.routing import CanaryConfig

config = CanaryConfig(
    stable_model="gpt-4-0314",
    canary_model="gpt-4-0613",
    canary_percent=10.0
)
model = router.select_model(prompt, canary_config=config)
```

## Troubleshooting

**Cache not working?**
```python
# Check Redis connection
cache.health_check()
```

**Traces not appearing?**
```python
# Verify exporter configuration
tracer.export_spans()
```

**Performance issues?**
```python
# Generate profiling report
profiler.export_report("performance.json")
```

## Support

Need help? Check out:
- [Troubleshooting Guide](../operations/troubleshooting.md)
- [GitHub Issues](https://github.com/yourusername/mayskull/issues)
- [Community Discord](https://discord.gg/mayskull)
