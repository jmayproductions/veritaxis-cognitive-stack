# Contributing to Graceful Degradation Engine

Thank you for your interest in contributing! This document explains how to set up your development environment and submit contributions.

## Code of Conduct

Be respectful, inclusive, and professional. All contributors are expected to maintain a welcoming environment.

## Getting Started

### 1. Fork and Clone

```bash
git clone https://github.com/yourusername/graceful-degradation-engine.git
cd graceful-degradation-engine
```

### 2. Set Up Development Environment

```bash
# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# Install in editable mode with dev dependencies
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install
```

### 3. Verify Setup

```bash
# Run tests
pytest tests/ -v

# Run linting
flake8 gde/
black --check gde/
mypy gde/
```

---

## Development Workflow

### Making Changes

1. Create a feature branch:
   ```bash
   git checkout -b feature/my-feature
   ```

2. Make your changes following the style guide (below)

3. Write tests for new functionality:
   ```bash
   # Tests go in tests/
   pytest tests/test_my_feature.py -v
   ```

4. Run all checks:
   ```bash
   # Format code
   black gde/
   
   # Lint
   flake8 gde/
   
   # Type check
   mypy gde/
   
   # Test
   pytest tests/ -v --cov=gde
   ```

5. Commit with clear message:
   ```bash
   git commit -m "Add feature: descriptive message"
   ```

6. Push and open a Pull Request

### Code Style

We follow PEP 8 with black formatting:

```python
# Good
def get_decision(
    user_id: str,
    request_type: Optional[str] = None
) -> Decision:
    """Get degradation decision for a request.
    
    Args:
        user_id: User identifier
        request_type: Type of request (optional)
    
    Returns:
        Decision object with strategy and metadata
    """
    # Implementation
    pass

# Bad
def getDecision(userId, requestType=None):  # camelCase, no docstring
    # Implementation
```

### Type Hints

All functions must have type hints:

```python
from typing import Optional, Dict, List

def signal_system_state(
    service_name: str,
    latency_ms: float,
    error_rate: float = 0.0
) -> None:
    """Signal system state."""
    pass

def get_status() -> Dict[str, any]:
    """Get engine status."""
    pass
```

### Documentation

- Docstrings required for all public functions/classes
- Use Google-style docstrings
- Include examples for complex functions

```python
def set_tenant_budget(
    tenant_id: str,
    daily_tokens: int
) -> None:
    """Set daily token budget for a tenant.
    
    This method enforces token limits and triggers
    degradation when budget is exceeded.
    
    Args:
        tenant_id: Tenant identifier
        daily_tokens: Daily token limit
    
    Raises:
        ValueError: If daily_tokens is negative
    
    Example:
        >>> engine.set_tenant_budget("acme-corp", 1_000_000)
    """
    if daily_tokens < 0:
        raise ValueError("daily_tokens must be non-negative")
    # Implementation
```

---

## Testing

### Writing Tests

Tests go in `tests/` directory, mirroring module structure:

```
tests/
├── test_engine.py
├── test_config.py
├── middleware/
│   └── test_fastapi_middleware.py
├── chaos/
│   └── test_failure_injector.py
└── fixtures/
    └── sample_config.yaml
```

### Test Example

```python
import pytest
from gde import GracefulDegradationEngine, EngineConfig

@pytest.fixture
def engine():
    config = EngineConfig(max_failures_before_degradation=3)
    return GracefulDegradationEngine(config)

def test_decision_normal_state(engine):
    """Test decision returns normal when system healthy."""
    engine.signal_system_state(
        service_name="api",
        latency_ms=100,
        error_rate=0.01
    )
    
    decision = engine.get_decision(user_id="user123")
    
    assert not decision.is_degraded
    assert decision.strategy is None

def test_degradation_triggered(engine):
    """Test degradation when latency exceeds threshold."""
    # Trigger failure
    for _ in range(3):
        engine.signal_system_state(
            service_name="api",
            latency_ms=5000,
            error_rate=0.0
        )
    
    decision = engine.get_decision(user_id="user123")
    
    assert decision.is_degraded
```

### Run Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_engine.py::test_decision_normal_state -v

# Run with coverage
pytest tests/ --cov=gde --cov-report=html

# Run only fast tests
pytest tests/ -m "not slow"
```

---

## Project Structure

```
graceful-degradation-engine/
├── gde/
│   ├── __init__.py           # Public API exports
│   ├── core.py               # Core classes
│   ├── engine.py             # Main engine
│   ├── config.py             # Configuration loading
│   ├── signals.py            # System signals
│   ├── decisions.py          # Decision logic
│   ├── strategies.py         # Degradation strategies
│   ├── recovery.py           # Recovery management
│   ├── audit.py              # Audit logging
│   ├── middleware/           # Framework integrations
│   │   └── fastapi.py        # FastAPI middleware
│   ├── router/               # LLM routing
│   │   └── router.py         # Provider routing
│   ├── config_loader/        # YAML configuration
│   │   └── loader.py         # Config loading
│   ├── chaos/                # Chaos testing
│   │   ├── injector.py       # Failure injection
│   │   └── scorer.py         # Resilience scoring
│   ├── tenancy/              # Multi-tenant support
│   │   └── tenant.py         # Tenant management
│   └── observability/        # Metrics & tracing
│       ├── prometheus.py     # Prometheus export
│       └── otel.py           # OpenTelemetry
├── docs/
│   ├── ARCHITECTURE.md
│   ├── API.md
│   ├── DEPLOYMENT.md
│   └── ...
├── examples/
│   ├── basic_example.py
│   ├── fastapi_example.py
│   └── config.yaml
├── tests/
│   ├── test_engine.py
│   ├── test_config.py
│   └── ...
├── setup.py                  # Package metadata
├── requirements.txt          # Requirements summary
├── requirements-*.txt        # Modular requirements
├── README.md                 # Project overview
├── CONTRIBUTING.md           # This file
├── LICENSE                   # MIT License
└── .gitignore               # Git ignore rules
```

---

## Adding Features

### Adding a New Degradation Strategy

1. **Define the strategy** in `gde/strategies.py`:

```python
@dataclass
class MyStrategy(DegradationStrategy):
    """Custom degradation strategy."""
    
    priority: int = 15
    name: str = "my_strategy"
    
    def execute(self, request: Request) -> Response:
        """Execute the strategy."""
        # Implementation
        return response
```

2. **Register in config** in `gde/config.py`:

```python
SUPPORTED_STRATEGIES = {
    "model_switch": ModelSwitchStrategy,
    "cached_response": CachedResponseStrategy,
    "my_strategy": MyStrategy,  # Add here
}
```

3. **Test the strategy**:

```python
def test_my_strategy():
    strategy = MyStrategy()
    response = strategy.execute(request)
    assert response.is_valid()
```

4. **Document in YAML config**:

```yaml
strategies:
  my_strategy:
    priority: 15
    # Strategy-specific config
```

### Adding a New Failure Class

1. **Define in `gde/signals.py`**:

```python
class MyFailure(SystemSignal):
    """Custom failure type."""
    severity = Severity.MEDIUM
    detectors = ["latency", "error_rate"]
```

2. **Add detection logic in `gde/decisions.py`**

3. **Write tests in `tests/test_signals.py`**

### Adding Observability

1. **Add metrics in `gde/observability/prometheus.py`**:

```python
my_metric = Counter(
    "gde_my_metric_total",
    "Description of metric"
)

my_metric.inc()
```

2. **Add tracing in `gde/observability/otel.py`**

3. **Document in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md#monitoring--alerts)**

---

## Version Management

Versions follow semantic versioning: MAJOR.MINOR.PATCH

- **MAJOR**: Breaking API changes
- **MINOR**: New features (backwards compatible)
- **PATCH**: Bug fixes

Update `gde/__init__.py`:
```python
__version__ = "1.7.0"  # Update this
```

Update `setup.py`:
```python
version="1.7.0",  # Update this too
```

---

## Submitting Changes

### Pull Request Process

1. Update `CHANGELOG.md` with your changes
2. Ensure all tests pass
3. Update documentation if needed
4. Write a clear PR description:
   - What problem does it solve?
   - How does it work?
   - Any breaking changes?
5. Request review from maintainers
6. Address feedback
7. Merge!

### PR Title Convention

```
[feature|fix|docs|refactor] Brief description
```

Examples:
- `[feature] Add multi-region failover support`
- `[fix] Correct recovery timeout calculation`
- `[docs] Update deployment guide for K8s`

---

## Reporting Issues

### Bug Report Template

```markdown
**Describe the bug**
Clear description of what went wrong.

**Steps to reproduce**
1. ...
2. ...
3. ...

**Expected behavior**
What should happen.

**Actual behavior**
What actually happened.

**Environment**
- Python version: 3.11
- GDE version: 1.7.0
- OS: Linux

**Error message**
```
Stack trace here
```
```

### Feature Request Template

```markdown
**Is your feature related to a problem?**
Describe the problem...

**Describe the solution you'd like**
Describe what you want to add...

**Alternatives considered**
Other approaches...

**Example use case**
How would this be used?
```

---

## Development Tips

### Debugging

```python
# Enable detailed logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Use pdb
import pdb; pdb.set_trace()

# Pretty print
from pprint import pprint
pprint(decision)
```

### Performance Testing

```bash
# Profile code
python -m cProfile -s cumulative app.py

# Memory profiling
pip install memory_profiler
python -m memory_profiler app.py
```

### Integration Testing

```bash
# Test with real FastAPI app
pytest tests/integration/ -v

# Test with Docker
docker build -t gde-test .
docker run gde-test pytest
```

---

## Questions?

- Open a discussion on GitHub
- Check existing issues first
- Join our community chat
- Read the [Architecture guide](docs/ARCHITECTURE.md)

**Thank you for contributing!** ❤️
