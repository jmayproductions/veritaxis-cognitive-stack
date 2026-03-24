# Contributing to AST

Thank you for considering contributing to the Assumption-to-System Translator (AST) framework!

## Development Setup

### 1. Clone and Setup

```bash
git clone https://github.com/your-org/assumption-to-system-translator.git
cd assumption-to-system-translator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -e ".[dev]"
```

### 2. Environment Configuration

```bash
# Copy example config
cp .env.example .env

# Edit .env with your API keys
export ANTHROPIC_API_KEY="sk-ant-..."
```

### 3. Pre-commit Hooks (Optional)

```bash
pre-commit install
```

## Development Workflow

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=assumption_to_system_translator

# Run specific test
pytest tests/test_workflow.py::test_init
```

### Code Quality

```bash
# Format code
black assumption_to_system_translator/ tests/

# Sort imports
isort assumption_to_system_translator/ tests/

# Lint code
flake8 assumption_to_system_translator/

# Type checking
mypy assumption_to_system_translator/
```

### Testing Locally

```bash
# Test CLI directly
python -m assumption_to_system_translator init ./test-project --api-key $ANTHROPIC_API_KEY

# Run example workflow
python workflow_example_cli.py
```

## Code Standards

### Style Guide
- Follow PEP 8
- Use type hints for function arguments and returns
- Write docstrings for all public functions
- Line length: 100 characters (configured in pyproject.toml)

### Example Function

```python
def process_assumptions(
    ideas: List[str],
    severity_threshold: str = "HIGH"
) -> Dict[str, Any]:
    """
    Process assumptions from ideas.
    
    Args:
        ideas: List of messy product ideas
        severity_threshold: Minimum severity to include (LOW|MEDIUM|HIGH|EXISTENTIAL)
    
    Returns:
        Dictionary mapping idea to extracted assumptions
    
    Raises:
        ValueError: If severity_threshold is invalid
        APIError: If API call fails
    """
    logger.info(f"Processing {len(ideas)} ideas with threshold {severity_threshold}")
    # Implementation...
```

### Logging

Always use the logging module:

```python
import logging
logger = logging.getLogger(__name__)

logger.debug("Detailed debug info")
logger.info("General information")
logger.warning("Warning message")
logger.error("Error occurred", exc_info=True)  # Include traceback for errors
```

### Error Handling

Use specific exceptions and provide context:

```python
try:
    result = api_call()
except APIError as e:
    logger.error(f"API call failed with status {e.status_code}: {e.message}")
    raise ValueError(f"Cannot process assumptions: {e}") from e
except Exception as e:
    logger.error(f"Unexpected error: {e}", exc_info=True)
    raise
```

## Commit Messages

Follow conventional commits:

```
feat: add new feature (PROMPT 8)
fix: correct error in workflow validation
docs: update README for CLI
refactor: simplify state management
test: add tests for edge cases
chore: update dependencies
```

## Pull Requests

1. Create a feature branch: `git checkout -b feature/my-feature`
2. Make your changes with clear, atomic commits
3. Add tests for new functionality
4. Update documentation
5. Run full test suite: `make test` or `pytest`
6. Push and create PR with description of changes

### PR Checklist
- [ ] Code follows style guide
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] No breaking changes (or clearly documented)
- [ ] Tested with at least one example
- [ ] Exit codes correct (for CLI changes)
- [ ] Logging added for key operations

## Architecture Guidelines

### Adding a New PROMPT (e.g., PROMPT 8)

1. Create module files:
   - `prompt8.py` - Core data models
   - `prompt8_compiler.py` - Claude integration
   - `prompt8_ledger.py` - Persistence
   - `prompt8_exporter.py` - Format export
   - `prompt8_cli.py` - Command-line interface

2. Update WorkflowOrchestrator:
   ```python
   def design_prompt8(self) -> str:
       """Run PROMPT 8: Your feature"""
       # Validate previous stages
       # Load artifacts
       # Call compiler
       # Save to ledger
       # Track state
       return str(ledger_path)
   ```

3. Update WorkflowCLI:
   ```python
   def cmd_design_prompt8(self, args):
       # Implementation
   ```

4. Update `__init__.py` to export new classes

5. Update README.md with new stage documentation

6. Update version to next minor version (e.g., 7.1.0)

### Quality Checklist for New Features
- ✅ Type hints on all public functions
- ✅ Comprehensive docstrings
- ✅ Proper error handling with logging
- ✅ Unit tests with >80% coverage
- ✅ Example usage in docstrings
- ✅ CLI integration (if applicable)
- ✅ State tracking in workflow
- ✅ Validation at stage boundaries
- ✅ Documentation in README
- ✅ Exit codes defined (for CLI)

## Reporting Issues

### Bug Reports
Include:
- Python version
- AST version
- Command that failed
- Full error output with traceback
- Steps to reproduce

### Feature Requests
Include:
- Problem you're solving
- Proposed solution
- Alternative approaches considered
- Example usage

## Questions?

- Check [PROMPT_7_SUMMARY.md](PROMPT_7_SUMMARY.md) for CLI documentation
- Check [README.md](README.md) for framework overview
- Review existing code in `/assumption_to_system_translator/`
- Open a discussion issue

## License

By contributing, you agree your contributions will be licensed under the MIT License.
