# Contributing to DecisionOS

Thank you for considering contributing to DecisionOS!

## Getting Started

### Prerequisites

- Python 3.9+
- Git
- Virtual environment tool (venv, conda)

### Setup

```bash
git clone https://github.com/decisionos/decisionos.git
cd decisionos
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -e ".[dev]"
```

---

## Development Workflow

### 1. Discuss First

For non-trivial changes:
1. Open a GitHub Discussion
2. Describe problem and proposed solution
3. Wait for feedback from maintainers

### 2. Create Branch

```bash
git checkout -b feature/your-feature-name
```

### 3. Make Changes

- Follow code style (black, isort)
- Add tests for new functionality
- Update documentation
- Add type hints

### 4. Test

```bash
# Run all tests
python -m pytest

# Run specific module
python -m pytest tests/test_core.py

# Check coverage
python -m pytest --cov=decisionos --cov-report=html
```

### 5. Submit PR

- Reference issue number
- Describe changes clearly
- Include test results
- Request reviewers

---

## Code Style

### Python Style Guide

- **Formatter:** black (line length 100)
- **Import sorting:** isort
- **Type checking:** mypy (strict mode)
- **Docstrings:** Google style

### Example

```python
"""
Module docstring describing purpose.

This module implements X functionality for Y use case.
"""

from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class Example:
    """
    Brief description.
    
    Longer description explaining design principles.
    
    Args:
        field1: Description of field1
        field2: Description of field2
    """
    
    field1: str
    field2: int
    optional_field: Optional[str] = None
    
    def method(self, arg: str) -> bool:
        """
        Brief description of method.
        
        Args:
            arg: Description of argument
            
        Returns:
            Description of return value
            
        Raises:
            ValueError: When arg is invalid
        """
        if not arg:
            raise ValueError("arg cannot be empty")
        return True
```

---

## Testing Guidelines

### Test Structure

```
tests/
├── unit/           # Unit tests (fast, isolated)
├── integration/    # Integration tests (slower, end-to-end)
├── security/       # Security tests (adversarial scenarios)
└── fixtures/       # Test data
```

### Writing Tests

```python
def test_conflict_detection_basic():
    """Test basic conflict detection functionality."""
    # Arrange
    input_data = DecisionInput(signals={...}, rules={...})
    engine = DecisionEngine(minimal_config())
    
    # Act
    output = engine.decide(input_data)
    
    # Assert
    assert output.status == DecisionStatus.SUCCESS
    assert len(output.audit_trail['steps']) > 0
```

### Coverage Requirements

- **Core modules:** 95%+
- **Layer modules:** 80%+
- **Integration tests:** Key workflows covered

---

## Pull Request Checklist

Before submitting:

- [ ] Tests pass locally
- [ ] Code coverage meets requirements
- [ ] Type checking passes (mypy)
- [ ] Code formatted (black, isort)
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] No new dependencies (or justified)
- [ ] Backward compatibility maintained

---

## Review Process

### Criteria for Approval

1. **Correctness:** Does it work as intended?
2. **Tests:** Are there adequate tests?
3. **Documentation:** Is it documented?
4. **Style:** Does it follow conventions?
5. **Design:** Does it fit architecture?

### Review Timeline

- **Simple changes:** 1-2 days
- **Complex changes:** 1 week
- **Breaking changes:** 2+ weeks (requires RFC)

---

## Community

- **GitHub Discussions:** Questions and proposals
- **GitHub Issues:** Bug reports and feature requests
- **Security:** security@decisionos.dev (private)

---

## License

By contributing, you agree your contributions are licensed under Apache 2.0 (for OSS components).
