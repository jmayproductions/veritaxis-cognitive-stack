# 🚀 AST Framework - Production Ready

**Version**: 7.0.0  
**Status**: ✅ Complete & Hardened  
**Release Date**: 2024  

## Quick Summary

The **Assumption-to-System Translator (AST)** is a production-ready Python framework that transforms messy product ideas into structured system contracts through seven sequential stages:

```
Messy Idea 
  → Assumptions (PROMPT 1)
  → Logic (PROMPT 2) 
  → Failures (PROMPT 3)
  → Degradation (PROMPT 4)
  → Telemetry (PROMPT 5)
  → System Contract (PROMPT 6)
  → Automated Workflow (PROMPT 7)
```

## Installation

```bash
# Option 1: From source (development)
git clone <repo>
cd assumption_to_system_translator
pip install -e ".[dev]"

# Option 2: From PyPI (when published)
pip install assumption-to-system-translator

# Option 3: Docker
docker run -e ANTHROPIC_API_KEY=sk-ant-... ast run <system-name> <version>
```

## Quick Start

```bash
# Set up environment
export ANTHROPIC_API_KEY="sk-ant-..."

# Run interactive workflow
ast init my-system 1.0.0
ast run my-system

# Check results
ast status my-system
```

## What's Included

### 📦 Core Modules (48 files)

| Stage | Module | Purpose |
|-------|--------|---------|
| 1 | `assumption.*` | Extract & track assumptions from ideas |
| 2 | `logic.*` | Compile assumptions into executable logic |
| 3 | `failure.*` | Classify failure modes and taxonomy |
| 4 | `degradation.*` | Design survival strategies |
| 5 | `telemetry.*` | Design observability and early warning |
| 6 | `contract.*` | Generate system contract & schemas |
| 7 | `workflow.*` | Orchestrate all 6 stages + CLI |

### 🛠️ Infrastructure Files

- **setup.py** - Package installation configuration
- **pyproject.toml** - Modern Python packaging (PEP 517/518)
- **requirements.txt** - Core dependencies (anthropic, python-dotenv, pydantic)
- **requirements-dev.txt** - Development tools (pytest, black, mypy, flake8)
- **Makefile** - Task automation (install, test, lint, format)
- **config.py** - Configuration management from environment/files
- **logging_config.py** - Structured logging with rotation
- **.env.example** - Configuration template
- **.gitignore** - Git ignore patterns

### 📚 Documentation

- **README.md** - Full framework documentation
- **INSTALL.md** - Installation & setup guide
- **CONTRIBUTING.md** - Developer guidelines
- **PROMPT_1_SUMMARY.md** through **PROMPT_7_SUMMARY.md** - Stage-specific docs
- **HARDENING_CHECKLIST.md** - Production readiness checklist
- **VERIFICATION_CHECKLIST.md** - Verification procedures

## Features

✅ **Production Ready**
- Error handling with 7 exit codes
- Type hints for IDE support
- Structured logging with rotation
- Configuration management
- Input validation

✅ **Developer Friendly**
- Clear documentation
- Example workflows
- Development tooling (black, isort, mypy)
- Contributing guide
- Pre-commit hook support

✅ **Operations Ready**
- Structured logging
- Log rotation (10MB max)
- Configuration via environment
- Exit codes for scripting
- Docker-ready

✅ **Enterprise Grade**
- Dependency pinning
- Security best practices (no API keys in code)
- Comprehensive error messages
- Audit trails via logging
- Modular architecture

## Architecture

```python
WorkflowOrchestrator
├── AssumptionExtractor
├── LogicCompiler
├── FailureClassifier
├── DegradationDesigner
├── TelemetryDesigner
├── ContractCompiler
└── [CLI Interface] → Export (JSON, Markdown, YAML)
```

## Usage Examples

### Python Library

```python
from assumption_to_system_translator import WorkflowOrchestrator

# Initialize
orchestrator = WorkflowOrchestrator(
    api_key="sk-ant-...",
    project_dir="./my_projects"
)

# Run complete pipeline
result = orchestrator.run_full_pipeline(
    system_name="payment-system",
    messy_idea="Build a payment processor that never fails"
)

# Access results
contract = result['contract']
failures = result['failures']
degradation = result['degradation']
```

### Command Line

```bash
# Interactive mode (guided)
ast init my-system 1.0.0
ast run my-system

# Batch mode (scripted)
ast run my-system --mode batch

# Strict mode (no retries)
ast run my-system --mode strict

# Export results
ast export my-system --format json

# View status
ast status my-system
```

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Validation Error (bad input) |
| 2 | Configuration Error (missing API key, etc) |
| 3 | File System Error |
| 4 | Claude API Error |
| 5 | State Management Error |
| 6 | Output Generation Error |
| 130 | User interrupted (Ctrl+C) |

## Configuration

### Environment Variables

```bash
export ANTHROPIC_API_KEY="sk-ant-..."          # Required: API key
export AST_LOG_LEVEL="INFO"                    # Optional: DEBUG/INFO/WARNING/ERROR
export AST_PROJECT_DIR="./ast_projects"       # Optional: Project directory
export AST_MODE="batch"                        # Optional: interactive/batch/strict
```

### .env File

```bash
cp .env.example .env
# Edit .env with your values
```

### Programmatic

```python
from assumption_to_system_translator import ConfigManager

config = ConfigManager(
    api_key="sk-ant-...",
    project_dir="./my_projects",
    log_level="DEBUG"
)
```

## Development

```bash
# Install with dev tools
make install-dev

# Run tests
make test

# Check code quality
make lint

# Format code
make format

# Clean build artifacts
make clean

# Run example
make run-example
```

## Quality Standards

- ✅ Type hints on all public APIs
- ✅ Docstrings with examples
- ✅ Error handling on all I/O
- ✅ Logging at key decision points
- ✅ Exit codes for scripting
- ✅ Input validation
- ✅ Configuration validation
- ✅ Comprehensive test coverage

## Troubleshooting

### "API key not found"
```bash
# Set your key
export ANTHROPIC_API_KEY="sk-ant-..."

# Or use .env file
cp .env.example .env
# Edit .env and add your key
```

### "ImportError: No module named anthropic"
```bash
# Install dependencies
pip install -r requirements.txt
```

### "Permission denied" on project directory
```bash
# Ensure project directory exists and is writable
mkdir -p ./ast_projects
chmod 755 ./ast_projects
```

## Support

- 📖 See [INSTALL.md](INSTALL.md) for installation help
- 👨‍💻 See [CONTRIBUTING.md](CONTRIBUTING.md) for development
- 📋 See [HARDENING_CHECKLIST.md](HARDENING_CHECKLIST.md) for production readiness
- 📚 See [README.md](README.md) for complete documentation

## Version History

| Version | Date | Status |
|---------|------|--------|
| 7.0.0 | 2024 | ✅ Production Ready |
| 6.0.0 | 2024 | System Contract Stage |
| 5.0.0 | 2024 | Telemetry Stage |
| 4.0.0 | 2024 | Degradation Stage |
| 3.0.0 | 2024 | Failure Taxonomy Stage |
| 2.0.0 | 2024 | Logic Compilation Stage |
| 1.0.0 | 2024 | Assumption Extraction Stage |

## License

See LICENSE file in repository.

## Ready to Use?

```bash
# 1. Install
pip install -e .

# 2. Configure
cp .env.example .env
# Edit .env with your ANTHROPIC_API_KEY

# 3. Run
ast init my-system 1.0.0
ast run my-system

# 4. Verify
ast status my-system

# 5. Export
ast export my-system --format markdown
```

---

**🎉 AST is production-ready. Start building better systems today!**
