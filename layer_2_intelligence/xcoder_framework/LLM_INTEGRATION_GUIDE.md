# 🔌 LLM Stack Integration Guide

## Overview

XCODER now includes a **universal LLM Stack Adapter** that plugs seamlessly into your existing LLM framework infrastructure. This provides:

- ✅ Unified interface for multiple LLM providers (OpenAI, Anthropic, Ollama)
- ✅ Automatic cost tracking and token management
- ✅ Response caching for performance
- ✅ Retry logic and error handling
- ✅ Compatible with the universal adapter registry
- ✅ Drop-in replacement for direct API calls

## Quick Start

### 1. Basic Usage

```python
from xcoder.llm_adapter import create_llm_adapter

# Create adapter with OpenAI
adapter = create_llm_adapter(
    provider="openai",
    model="gpt-4",
    api_key="your-key-here"  # or use OPENAI_API_KEY env var
)

# Complete a prompt
response = adapter.complete("Translate this code to Swift...")
print(response.content)
print(f"Tokens: {response.tokens_used}, Cost: ${response.cost:.4f}")
```

### 2. Integration with XCODER Agent

```python
from xcoder import XcoderAgent, autonomous_port
from xcoder.llm_adapter import create_llm_adapter

# Create adapter
llm_adapter = create_llm_adapter("openai", "gpt-4")

# Use with agent
result = autonomous_port(
    source_path="./my_app",
    output_path="./ios_app",
    llm_func=llm_adapter.get_function()  # Simple callable
)

# Check usage stats
stats = llm_adapter.get_stats()
print(f"Total cost: ${stats['total_cost']:.2f}")
print(f"Cache hits: {stats['cache_rate']:.1%}")
```

### 3. Direct Function Approach

```python
from xcoder.llm_adapter import get_llm_function
from xcoder import CodeTranslator

# Get a simple function
llm_func = get_llm_function("openai", "gpt-4")

# Use with translator
translator = CodeTranslator(llm_func=llm_func)
result = translator.translate(code_unit)
```

## Configuration

### Environment Variables (.env)

```bash
# Copy .env.example to .env and configure
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

LLM_PROVIDER=openai
LLM_MODEL=gpt-4
LLM_MAX_TOKENS=4096
LLM_TEMPERATURE=0.1
LLM_CACHE_ENABLED=true
```

### YAML Configuration (config.yaml)

```yaml
llm:
  provider: "openai"
  model: "gpt-4"
  api_key: ""  # Use env var
  max_tokens: 4096
  temperature: 0.1
  timeout: 60
  max_retries: 3
  cache_enabled: true
  cost_tracking_enabled: true
```

### Python Configuration

```python
from xcoder.llm_adapter import LLMConfig, LLMStackAdapter

config = LLMConfig(
    provider="openai",
    model="gpt-4",
    max_tokens=4096,
    temperature=0.1,
    cache_enabled=True,
    cost_tracking_enabled=True
)

adapter = LLMStackAdapter(config=config)
```

## Supported Providers

### OpenAI

```python
adapter = create_llm_adapter(
    provider="openai",
    model="gpt-4",  # or gpt-4-turbo, gpt-3.5-turbo
    api_key=os.getenv("OPENAI_API_KEY")
)
```

**Supported Models:**
- `gpt-4` - Most capable
- `gpt-4-turbo` - Faster, cheaper
- `gpt-3.5-turbo` - Fast and economical

### Anthropic (Claude)

```python
adapter = create_llm_adapter(
    provider="anthropic",
    model="claude-3-sonnet-20240229",
    api_key=os.getenv("ANTHROPIC_API_KEY")
)
```

**Supported Models:**
- `claude-3-opus-20240229` - Most capable
- `claude-3-sonnet-20240229` - Balanced
- `claude-3-haiku-20240307` - Fast and economical

### Ollama (Local Models)

```python
adapter = create_llm_adapter(
    provider="ollama",
    model="llama2"  # or codellama, mistral, etc.
)
```

**No API key needed** - runs locally!

### Mock Provider (Testing)

```python
adapter = create_llm_adapter(
    provider="mock",
    model="mock-model"
)
```

**For testing without API calls.**

## Advanced Features

### Cost Tracking

```python
from xcoder.llm_adapter import LLMStackAdapter, LLMConfig

config = LLMConfig(cost_tracking_enabled=True)
adapter = LLMStackAdapter(config)

# Make requests
response1 = adapter.complete("Task 1...")
response2 = adapter.complete("Task 2...")

# Get stats
stats = adapter.get_stats()
print(f"Total requests: {stats['requests']}")
print(f"Total tokens: {stats['total_tokens']}")
print(f"Total cost: ${stats['total_cost']:.4f}")
```

### Response Caching

```python
config = LLMConfig(cache_enabled=True)
adapter = LLMStackAdapter(config)

# First call - makes API request
response1 = adapter.complete("Translate code X")
print(f"Cached: {response1.cached}")  # False

# Second call - uses cache
response2 = adapter.complete("Translate code X")
print(f"Cached: {response2.cached}")  # True

# Clear cache
adapter.clear_cache()
```

### Retry Logic

```python
config = LLMConfig(
    max_retries=3,
    timeout=60
)
adapter = LLMStackAdapter(config)

# Automatically retries on failure with exponential backoff
response = adapter.complete("Translate...")
```

### Response Metadata

```python
response = adapter.complete("Translate...")

print(f"Content: {response.content}")
print(f"Provider: {response.provider}")
print(f"Model: {response.model}")
print(f"Tokens: {response.tokens_used}")
print(f"Cost: ${response.cost:.4f}")
print(f"Latency: {response.latency:.2f}s")
print(f"Cached: {response.cached}")
print(f"Timestamp: {response.timestamp}")

# Export to dict
data = response.to_dict()
```

## Framework Integration

### Universal Adapter Registry

The adapter automatically registers with the universal adapter registry if available:

```python
# In parent frameworks/adapter.py registry
from xcoder.llm_adapter import XcoderLLMAdapter

adapter = XcoderLLMAdapter()
print(adapter.get_metadata())
# {
#   "name": "XcoderLLMAdapter",
#   "version": "1.0.0",
#   "source_format": "code",
#   "target_format": "swift",
#   "supported_types": ["python", "csharp", "java", "cpp"]
# }

# Use it
swift_code = adapter.convert(python_code)
```

### LLM Framework Modules

If the LLM framework is installed, the adapter automatically uses:
- Cost tracking from `llm_framework.modules.observability.cost_tracking`
- Error handling from `llm_framework.core.exceptions`
- Rate limiting and retry strategies

```python
# Detects LLM framework automatically
adapter = LLMStackAdapter()
# ✅ LLM Framework detected - enhanced features enabled
```

## CLI Integration

The CLI automatically uses the adapter:

```bash
# With OpenAI
python -m xcoder port ./source ./output --llm openai --model gpt-4

# With Anthropic
python -m xcoder port ./source ./output --llm anthropic --model claude-3-sonnet-20240229

# With environment configuration
export OPENAI_API_KEY=sk-...
python -m xcoder port ./source ./output --llm openai
```

## Examples

### Complete Porting Workflow

```python
from xcoder import autonomous_port
from xcoder.llm_adapter import create_llm_adapter

# Setup adapter
llm_adapter = create_llm_adapter(
    provider="openai",
    model="gpt-4",
    cache_enabled=True,
    cost_tracking_enabled=True
)

# Port project
result = autonomous_port(
    source_path="./windows_app",
    output_path="./ios_app",
    llm_func=llm_adapter.get_function()
)

# Report usage
if result.success:
    stats = llm_adapter.get_stats()
    print(f"✅ Success!")
    print(f"Files translated: {result.files_translated}")
    print(f"LLM requests: {stats['requests']}")
    print(f"Cache hits: {stats['cache_hits']}")
    print(f"Total cost: ${stats['total_cost']:.2f}")
    print(f"Tokens used: {stats['total_tokens']:,}")
```

### Multiple Adapters

```python
from xcoder.llm_adapter import create_llm_adapter

# Fast adapter for simple tasks
fast_adapter = create_llm_adapter("openai", "gpt-3.5-turbo")

# Powerful adapter for complex tasks
powerful_adapter = create_llm_adapter("openai", "gpt-4")

# Use based on complexity
if complexity == "high":
    llm_func = powerful_adapter.get_function()
else:
    llm_func = fast_adapter.get_function()
```

### Cost Optimization

```python
from xcoder.llm_adapter import LLMConfig, LLMStackAdapter

# Aggressive caching and rate limiting
config = LLMConfig(
    provider="openai",
    model="gpt-3.5-turbo",  # Cheaper model
    cache_enabled=True,
    max_tokens=2048,  # Limit tokens
    temperature=0.0,  # Deterministic for better caching
)

adapter = LLMStackAdapter(config)

# Process many files
for code_file in files:
    response = adapter.complete(f"Translate: {code_file}")
    
    # Check if cached
    if not response.cached:
        print(f"API call: ${response.cost:.4f}")

# Final report
stats = adapter.get_stats()
savings = stats['cache_hits'] * 0.02  # Estimate
print(f"Cache saved ~${savings:.2f}")
```

## Troubleshooting

### Missing API Key

```python
# Error: No API key provided
adapter = create_llm_adapter("openai")

# Solution 1: Environment variable
export OPENAI_API_KEY=sk-...

# Solution 2: Direct config
adapter = create_llm_adapter("openai", api_key="sk-...")
```

### Import Errors

```bash
# Install LLM provider packages
pip install openai anthropic ollama

# Or install all optional dependencies
pip install -e .[llm]
```

### Rate Limiting

```python
# Configure retry behavior
config = LLMConfig(
    max_retries=5,  # More retries
    timeout=120,    # Longer timeout
)
adapter = LLMStackAdapter(config)
```

## Best Practices

1. **Use environment variables** for API keys (never hardcode)
2. **Enable caching** to reduce costs and latency
3. **Track costs** with `get_stats()` for visibility
4. **Use appropriate models** - GPT-3.5 for simple, GPT-4 for complex
5. **Clear cache periodically** if using different prompts
6. **Monitor token usage** to stay within budget
7. **Use mock provider** for testing without API calls

## API Reference

See [llm_adapter.py](llm_adapter.py) for complete API documentation.

**Key Classes:**
- `LLMStackAdapter` - Main adapter class
- `LLMConfig` - Configuration
- `LLMResponse` - Response with metadata
- `XcoderLLMAdapter` - Universal adapter registry integration

**Key Functions:**
- `create_llm_adapter()` - Factory function
- `get_llm_function()` - Get simple callable

---

**Ready to integrate with your LLM stack!** 🚀
