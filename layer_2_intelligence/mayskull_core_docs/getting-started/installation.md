# Installation

## Requirements

- Python 3.10+ (3.11 recommended)
- pip 23.0+
- 8GB+ RAM
- Optional: NVIDIA GPU (CUDA 11.8+ for local LLM inference)
- Optional: Docker, Redis (for distributed caching)

## Core Installation

### Install from Source

```bash
git clone <repository-url>
cd MaySkull_Core

# Create virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install core package
pip install -e .

# Or with all features
pip install -e ".[all]"
```

## Optional Dependencies

### Local LLM Stack (NEW!)

```bash
# Install LLM stack dependencies
cd scripts/llm_stack
pip install -r requirements.txt

# For GPU acceleration (recommended)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Redis (for distributed caching)

```bash
pip install mayskull[redis]
```

### Vault Integration (for secrets management)

```bash
pip install mayskull[vault]
```

### RAG Features (for document retrieval)

```bash
pip install langchain langchain-community faiss-cpu sentence-transformers
```

## Verify Installation

```python
import mayskull
print(mayskull.__version__)
```

## Verify LLM Stack

```bash
cd scripts/llm_stack
python skull_orchestrator.py
# Should print available models and initialization status
```

## Configuration

Create a configuration file at `~/.mayskull/config.yaml`:

```yaml
# Core settings
environment: production
log_level: INFO

# Routing
routing:
  default_strategy: cost_optimized
  timeout_seconds: 30

# Caching
caching:
  enabled: true
  ttl_seconds: 3600
  redis_url: redis://localhost:6379

# Observability
observability:
  tracing_enabled: true
  metrics_enabled: true
  export_endpoint: http://localhost:4318

# Security
security:
  secrets_backend: local
  vault_url: https://vault.example.com
```

## Docker Setup

```bash
docker pull mayskull/core:latest
docker run -p 8000:8000 mayskull/core:latest
```

## Kubernetes Setup

```bash
helm repo add mayskull https://charts.mayskull.ai
helm install mayskull mayskull/core
```

## Next Steps

- [Quick Start Guide](quickstart.md)
- [Configuration Reference](configuration.md)
- [Production Checklist](../deployment/checklist.md)
