# Installation & Quick Start Guide

## Prerequisites

- **Python 3.11** or higher
- **pip** (Python package installer)
- **git** (for cloning the repository)
- **Virtual environment** (recommended)

## Installation

### Option 1: From Source (Development)

```bash
# Clone the repository
git clone https://github.com/yourusername/conflict-resolution.git
cd conflict-resolution

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install in development mode
pip install -e .

# Install dev dependencies (for testing)
pip install -e ".[dev]"
```

### Option 2: From PyPI (Once Published)

```bash
pip install conflict-resolution
```

## Verify Installation

```bash
# Check Python version
python --version  # Should be 3.11 or higher

# Test import
python -c "import conflict_resolution; print('✅ Installation successful')"

# Run quick test
python -m pytest tests/ -v --tb=short
```

## Configuration

### Optional: Environment Variables

```bash
# Enable debug logging (optional)
export CONFLICT_RESOLUTION_DEBUG=1

# Set log level (optional)
export CONFLICT_RESOLUTION_LOG_LEVEL=INFO
```

## Quick Start

### Example 1: Basic Conflict Resolution

```python
from conflict_resolution import ConflictDetector, WeightCalculator, ResolutionEngine

# Create instances
detector = ConflictDetector()
calc = WeightCalculator()
resolver = ResolutionEngine()

# Detect and resolve conflicts
conflicts = detector.detect(decisions=[...])
weighted = calc.calculate(conflicts)
result = resolver.apply(weighted[0])

print(f"Winner: {result.winning_entity_id}")
```

### Example 2: ML Sandbox Analysis

```python
from conflict_resolution.ml_sandbox import create_sandbox_boundary, PatternDetector

# Create sandbox with read-only access
audit_source = YourAuditSource()
sandbox = create_sandbox_boundary(audit_source)

# Analyze patterns
detector = PatternDetector(sandbox)
snapshot = sandbox.create_snapshot(
    start_time="2025-01-01T00:00:00",
    end_time="2025-01-31T23:59:59",
)
report = detector.analyze(snapshot)

print(f"Trust Level: {report.trust_level}")
print(f"Actionable: {report.is_actionable}")
```

## Testing

### Run All Tests

```bash
# Using pytest
python -m pytest tests/ -v

# Using unittest
python tests/test_conflict_detection.py
```

### Run Specific Tests

```bash
# Conflict detection tests only
python -m pytest tests/test_conflict_detection.py -v

# ML Sandbox tests
python conflict_resolution/ml_sandbox/tests/test_ml_sandbox.py

# With coverage report
python -m pytest tests/ --cov=conflict_resolution --cov-report=html
```

### Expected Test Results

```
tests/test_conflict_detection.py     ✅ PASSED
tests/test_weight_calculation.py     ✅ PASSED
tests/test_deadlock_detection.py     ✅ PASSED
tests/test_escalation.py             ✅ PASSED
tests/test_resolution.py             ✅ PASSED
tests/test_learning.py               ✅ PASSED
tests/test_integration.py            ✅ PASSED

conflict_resolution/ml_sandbox/tests/test_ml_sandbox.py       (43 tests) ✅
conflict_resolution/ml_sandbox/tests/test_e2e_workflow.py     (20 tests) ✅

Total: 63/63 tests passing ✅
```

## Troubleshooting

### Issue: Python version error

```
Error: Python 3.11+ required
```

**Solution:**
```bash
# Check your Python version
python --version

# Use python3 if available
python3 -m venv .venv
```

### Issue: Virtual environment not activating

```
Error: .venv\Scripts\activate not found
```

**Solution:**
```bash
# Windows PowerShell might require execution policy change
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Or use the .ps1 version explicitly
.\.venv\Scripts\Activate.ps1
```

### Issue: Import errors after installation

```
Error: ModuleNotFoundError: No module named 'conflict_resolution'
```

**Solution:**
```bash
# Ensure virtual environment is activated
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\activate      # Windows

# Reinstall in development mode
pip install -e .
```

### Issue: Tests fail after installation

**Solution:**
```bash
# Ensure dev dependencies installed
pip install -e ".[dev]"

# Run tests with verbose output
python -m pytest tests/ -v --tb=long
```

## Virtual Environment Reference

### Creating a virtual environment

```bash
# Using venv (built-in)
python -m venv .venv

# Using conda (if installed)
conda create -n conflict-resolution python=3.11
```

### Activating virtual environment

```bash
# Windows (cmd)
.venv\Scripts\activate.bat

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS/Linux (bash/zsh)
source .venv/bin/activate

# conda
conda activate conflict-resolution
```

### Deactivating virtual environment

```bash
# All systems
deactivate

# conda
conda deactivate
```

## Next Steps

1. **Read the Documentation**: Start with [docs/SYSTEM_OVERVIEW.md](docs/SYSTEM_OVERVIEW.md)
2. **Run Examples**: Check the README.md for usage examples
3. **Run Tests**: Verify everything works with `pytest tests/ -v`
4. **Explore Code**: Browse the [conflict_resolution/](conflict_resolution/) package
5. **Contribute**: See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines

## Package Contents

```
conflict-resolution/
├── conflict_resolution/          # Main package
│   ├── ml_sandbox/              # ML Sandbox (Layer 8)
│   ├── debugger/                # Visual debugger
│   └── *.py                     # Core modules
├── tests/                        # Test suite (7 integration tests)
├── docs/                         # Documentation
├── setup.py                      # Setup configuration
├── pyproject.toml               # PEP 517 config
├── README.md                     # Project overview
└── LICENSE                       # MIT License
```

## System Requirements

| Component | Requirement |
|-----------|-------------|
| Python | 3.11+ |
| RAM | 512 MB minimum (1 GB recommended) |
| Disk Space | ~50 MB for installation |
| OS | Windows, macOS, Linux |

## Getting Help

- **Documentation**: See [docs/](docs/) directory
- **Examples**: Check README.md and docstrings
- **Issues**: Report bugs on GitHub Issues
- **Discussions**: Use GitHub Discussions for questions

## Success Checklist

After installation, verify:

- [ ] Python 3.11+ installed: `python --version`
- [ ] Virtual environment activated
- [ ] Package installed: `pip list | grep conflict-resolution`
- [ ] Import works: `python -c "import conflict_resolution"`
- [ ] Tests pass: `python -m pytest tests/ -v`
- [ ] Documentation accessible in `docs/` directory

---

**Installation Guide Last Updated**: January 5, 2025

**Ready to go!** 🚀
