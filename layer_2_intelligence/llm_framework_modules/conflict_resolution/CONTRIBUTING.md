# Contributing to Conflict Resolution Engine

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to the project.

## Code of Conduct

Be respectful, inclusive, and professional. All contributors are expected to treat each other with courtesy.

## Getting Started

### Prerequisites
- Python 3.11+
- git
- Virtual environment (venv or conda)

### Setup Development Environment

```bash
# Clone the repository
git clone https://github.com/yourusername/conflict-resolution.git
cd conflict-resolution

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # macOS/Linux

# Install package in editable mode
pip install -e ".[dev]"
```

## Development Workflow

### 1. Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

### 2. Make Your Changes

- Write clear, descriptive commit messages
- Follow PEP 8 style guidelines
- Add docstrings to new functions/classes
- Add type hints where applicable

### 3. Write Tests

- Add tests for new functionality
- Ensure all tests pass before committing
- Aim for >90% code coverage

```bash
# Run all tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=conflict_resolution

# Run specific test file
python -m pytest tests/test_conflict_detection.py -v
```

### 4. Commit Your Changes

```bash
git add .
git commit -m "Clear description of changes"
```

**Commit message format:**
```
<type>: <subject>

<body>

<footer>
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `chore`

Example:
```
feat: add pattern detection to ML sandbox

- Implement PatternDetector observer
- Add pattern finding data model
- Include 15 test cases for edge cases

Closes #123
```

### 5. Push and Create Pull Request

```bash
git push origin feature/your-feature-name
```

Then open a Pull Request on GitHub with:
- Clear title and description
- Reference to related issues
- List of changes made
- Any breaking changes

## Style Guide

### Python Code

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- Use 4 spaces for indentation
- Max line length: 100 characters
- Use type hints: `def foo(x: int) -> str:`

### Docstrings

```python
def resolve_conflict(conflict: Conflict, context: Context) -> Resolution:
    """
    Apply resolution strategy to conflict.
    
    Args:
        conflict: The conflict to resolve
        context: Resolution context with policies
        
    Returns:
        Resolution with decision, strategy, and audit trail
        
    Raises:
        ValueError: If conflict is invalid
        
    Example:
        >>> result = resolve_conflict(conflict, context)
        >>> print(result.winning_entity_id)
    """
    pass
```

### Comments

```python
# Good: Explain WHY, not WHAT
# Use bounded window to prevent memory explosion with large histories
recent_decisions = decisions[-WINDOW_SIZE:]

# Avoid: Redundant comments
x = x + 1  # increment x
```

## Testing Guidelines

### Test Structure

```python
import unittest
from conflict_resolution import ConflictDetector

class TestConflictDetection(unittest.TestCase):
    
    def setUp(self):
        """Initialize test fixtures"""
        self.detector = ConflictDetector()
    
    def test_detects_direct_conflict(self):
        """Should detect when two rules directly conflict"""
        # Arrange
        rule1 = create_rule("ALLOW")
        rule2 = create_rule("BLOCK")
        
        # Act
        conflicts = self.detector.detect([rule1, rule2])
        
        # Assert
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0].type, "DIRECT_CONFLICT")
    
    def test_no_false_positives(self):
        """Should not detect conflicts when none exist"""
        rule1 = create_rule("ALLOW", domain="A")
        rule2 = create_rule("BLOCK", domain="B")
        
        conflicts = self.detector.detect([rule1, rule2])
        
        self.assertEqual(len(conflicts), 0)
```

### Test Coverage

Minimum coverage requirements:
- Core business logic: 100%
- Edge cases: >90%
- Error handling: >85%

## Documentation

### Code Documentation
- Docstrings on all public functions/classes
- Type hints on all parameters and returns
- Usage examples in docstrings

### External Documentation
- Update README.md for new features
- Add architectural docs in `docs/` for major changes
- Keep API documentation up to date

## Reporting Issues

### Bug Reports

Include:
- Python version and OS
- Steps to reproduce
- Expected behavior
- Actual behavior
- Error messages/stack traces

### Feature Requests

Include:
- Clear description of feature
- Motivation/use case
- Proposed API (if applicable)
- Any implementation ideas

## Performance Considerations

When contributing, consider:
- Time complexity (worst case)
- Space complexity
- Scalability with large datasets
- Memory usage for long-running processes

Run performance tests:
```bash
python -m pytest tests/ -v --benchmark
```

## Security

- Don't commit secrets (API keys, passwords)
- Use `.gitignore` for sensitive files
- Report security issues privately to maintainers
- Follow secure coding practices

## Review Process

1. **Automated Checks**: Tests, linting, coverage
2. **Code Review**: At least one maintainer review
3. **Approval**: Changes approved for merge
4. **Merge**: Fast-forward or squash merge

## Release Process

Releases follow [Semantic Versioning](https://semver.org/):
- MAJOR.MINOR.PATCH
- MAJOR: Breaking API changes
- MINOR: New functionality (backwards compatible)
- PATCH: Bug fixes

## Questions?

- Check existing documentation in `docs/`
- Review similar implementations in codebase
- Open an issue with the `question` label
- Discuss in pull request comments

## Thank You!

Your contributions make this project better. We appreciate your time and effort!

---

**Last Updated**: January 5, 2025
