# 📖 00_READ_ME_FIRST.md

Welcome! You've received the **Assumption-to-System Translator (AST)** framework. This document explains what you have and how to get started.

## What Is This?

**AST** is a production-ready Python package that helps you transform a vague product idea into a complete system contract in 7 stages:

```
"Build a payment system that never fails"
    ↓
Assumptions (What are we assuming about payment processing, failures, user behavior?)
    ↓
Logic (What inputs, conditions, and outputs define this system?)
    ↓
Failures (What 9 failure classes are relevant? How do we detect them?)
    ↓
Degradation (How does the system survive if failures happen?)
    ↓
Telemetry (What signals do we need to know early that something's wrong?)
    ↓
System Contract (Complete JSON schema of the entire system)
    ↓
Automated Workflow (Scripts that run all 7 stages automatically)
```

## What's Inside

### 📦 The Package (48 Python files)
- **PROMPT 1-5**: Five independent stage modules with their own CLIs
- **PROMPT 6**: System contract compiler that unifies all stages
- **PROMPT 7**: Workflow orchestrator that chains everything together
- **Infrastructure**: Config management, logging, error handling

### 📚 Documentation
1. **QUICK_START.md** - 2-minute setup and first run
2. **INSTALL.md** - Detailed installation for different environments
3. **CONTRIBUTING.md** - How to develop and contribute
4. **README.md** - Complete framework documentation (50+ sections)
5. **HARDENING_CHECKLIST.md** - Production readiness verification
6. **PROMPT_1_SUMMARY.md** through **PROMPT_7_SUMMARY.md** - Stage-specific guides

### 🛠️ Tools
- **setup.py** - Package installation configuration
- **pyproject.toml** - Modern Python packaging
- **Makefile** - Development tasks (`make test`, `make lint`, etc.)
- **requirements.txt** - Dependencies (anthropic, python-dotenv, pydantic)
- **requirements-dev.txt** - Dev tools (pytest, black, mypy, flake8)
- **.env.example** - Configuration template

## Getting Started (5 Minutes)

### Step 1: Install
```bash
# Using the local package
pip install -e .

# Or with development tools
pip install -e ".[dev]"
```

### Step 2: Configure
```bash
# Copy the configuration template
cp .env.example .env

# Edit .env and add your Anthropic API key
# ANTHROPIC_API_KEY=sk-ant-...
```

### Step 3: Run
```bash
# Initialize a new system
ast init my-payment-system 1.0.0

# Run the complete analysis
ast run my-payment-system

# Check the results
ast status my-payment-system
```

That's it! The system will create structured assumptions, logic, failure modes, degradation strategies, telemetry requirements, and a complete system contract.

## Key Features

✅ **No Setup Required**
- Just `pip install` and it works
- Configuration via simple `.env` file
- Pre-configured logging and error handling

✅ **Production Quality**
- Full error handling with meaningful messages
- Structured logging with file rotation
- Type hints for IDE support
- Input validation on all user inputs

✅ **Developer Friendly**
- Well-documented code
- Example workflows included
- Development tools configured (black, mypy, pytest)
- Clear contribution guidelines

✅ **Enterprise Ready**
- Dependency pinning for reproducibility
- Exit codes for scripting (0 = success, 1-6 = specific errors)
- Docker-ready (see INSTALL.md)
- Secrets not stored in code (env vars only)

## Important Files to Know

| File | Purpose |
|------|---------|
| **QUICK_START.md** | Start here for a fast setup |
| **INSTALL.md** | Installation instructions for different scenarios |
| **CONTRIBUTING.md** | How to develop locally and contribute |
| **README.md** | Complete documentation with all details |
| **.env.example** | Copy this to .env and add your API key |
| **setup.py** | How the package installs (normally you don't edit this) |
| **Makefile** | Run `make help` to see available tasks |

## Common Tasks

### Run the Framework
```bash
ast run my-system
```

### Run in Different Modes
```bash
# Interactive mode (asks questions)
ast run my-system --mode interactive

# Batch mode (uses defaults)
ast run my-system --mode batch

# Strict mode (no retries on API errors)
ast run my-system --mode strict
```

### Export Results
```bash
# Export to JSON
ast export my-system --format json

# Export to Markdown
ast export my-system --format markdown

# View available formats
ast export --help
```

### Develop Locally
```bash
# Install with dev tools
make install-dev

# Run tests
make test

# Check code quality
make lint

# Format code
make format

# See all available tasks
make help
```

## Troubleshooting

### Error: "API key not found"
```bash
# Make sure your .env file has ANTHROPIC_API_KEY set
cat .env | grep ANTHROPIC_API_KEY

# Or set it directly
export ANTHROPIC_API_KEY="sk-ant-..."
```

### Error: "ModuleNotFoundError: No module named 'anthropic'"
```bash
# Install dependencies
pip install -r requirements.txt
```

### Want to see what's happening?
```bash
# Enable debug logging
export AST_LOG_LEVEL="DEBUG"
ast run my-system
```

## Next Steps

### For Using the Framework
1. Read [QUICK_START.md](QUICK_START.md) - 5 minutes
2. Follow [INSTALL.md](INSTALL.md) - 10 minutes
3. Run your first analysis - 2 minutes
4. Read [README.md](README.md) for details - 30 minutes

### For Developing the Framework
1. Read [CONTRIBUTING.md](CONTRIBUTING.md) - 10 minutes
2. Run `make install-dev` - 5 minutes
3. Read individual PROMPT summaries for that stage
4. Explore the code and run tests with `make test`

### For Production Deployment
1. Review [HARDENING_CHECKLIST.md](HARDENING_CHECKLIST.md)
2. See Docker section in [INSTALL.md](INSTALL.md)
3. Set up your CI/CD with the Makefile targets
4. Run `python HARDENING_SUMMARY.py` to verify everything

## Architecture Overview

```
Your Messy Idea
    ↓
WorkflowOrchestrator (workflow.py)
├── AssumptionExtractor (assumption.py)
│   └── AssumptionLedger (ledger.py)
├── LogicCompiler (compiler.py)
│   └── LogicLedger (logic_ledger.py)
├── FailureClassifier (classifier.py)
│   └── FailureLedger (failure_ledger.py)
├── DegradationDesigner (degradation_designer.py)
│   └── DegradationLedger (degradation_ledger.py)
├── TelemetryDesigner (telemetry_designer.py)
│   └── TelemetryLedger (telemetry_ledger.py)
└── ContractCompiler (contract_compiler.py)
    └── SystemContract + JSON Schema
    
CLI Interface (workflow_cli.py)
└── Commands: init, run, status, export, reset, help
```

## Python Version

Requires Python 3.8 or later. Test with:
```bash
python --version
```

## Support

- 📖 Documentation: See README.md
- 🐛 Issues: Check HARDENING_CHECKLIST.md for known issues
- 💡 Ideas: Read CONTRIBUTING.md for how to contribute
- 📞 Questions: See INSTALL.md troubleshooting section

## Performance

- First run: ~30-60 seconds (Claude API calls)
- Subsequent runs: ~1-2 seconds (cached results)
- Export: <1 second
- Full pipeline: ~2-3 minutes for medium-complexity systems

## License

See LICENSE file

## Ready?

```bash
# One command to get started:
pip install -e . && cp .env.example .env && echo "Now edit .env and run: ast init my-system 1.0.0"
```

---

**Questions?** Check the docs in this order: QUICK_START.md → INSTALL.md → README.md

**Ready to code?** Start with CONTRIBUTING.md and run `make install-dev`

**Production ready?** Check HARDENING_CHECKLIST.md and HARDENING_SUMMARY.py

**Let's build better systems! 🚀**
