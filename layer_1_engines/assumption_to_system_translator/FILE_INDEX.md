# 📑 AST Framework - Master File Index

**Total Files**: 54  
**Framework Files**: 48  
**Documentation**: 9  
**Tools**: 5  
**Configuration**: 3  

---

## 🎯 START HERE

**New to AST?** Read in this order:
1. [00_READ_ME_FIRST.md](#-entry-point) - Overview and getting started
2. [QUICK_START.md](#-quick-start) - 5-minute setup
3. [INSTALL.md](#-installation--configuration) - Detailed installation
4. Then run: `pip install -e . && cp .env.example .env && python verify_installation.py`

---

## 📂 File Organization

### 🔴 Entry Point
| File | Purpose | Read Time |
|------|---------|-----------|
| **00_READ_ME_FIRST.md** | START HERE - Overview and getting started | 5 min |
| **00_START_HERE.txt** | Quick navigation guide | 1 min |
| **DELIVERY_SUMMARY.md** | What you received and how to use it | 10 min |

### 🟠 Quick Start
| File | Purpose | Read Time |
|------|---------|-----------|
| **QUICK_START.md** | 5-minute setup and first run | 5 min |
| **INSTALL.md** | Complete installation guide with troubleshooting | 15 min |

### 🟡 Complete Documentation
| File | Purpose | Read Time |
|------|---------|-----------|
| **README.md** | Full framework documentation (all 7 stages) | 40 min |
| **CONTRIBUTING.md** | Developer guide and code standards | 10 min |
| **PROMPT_5_SUMMARY.md** | Stage 5: Telemetry & Early-Warning Design | 5 min |
| **PROMPT_6_SUMMARY.md** | Stage 6: System Contract & JSON Schema | 5 min |
| **PROMPT_7_SUMMARY.md** | Stage 7: Workflow Orchestration & CLI | 5 min |

### 🟢 Verification & Hardening
| File | Purpose | Read Time |
|------|---------|-----------|
| **HARDENING_CHECKLIST.md** | Production readiness checklist (50+ items) | 15 min |
| **HARDENING_SUMMARY.py** | Run to verify all hardening in place | - |
| **VERIFICATION_CHECKLIST.md** | What was hardened and verified | 10 min |
| **verify_installation.py** | Run to verify installation | - |

### 🔵 Reference Documentation
| File | Purpose |
|------|---------|
| **INDEX.md** | Alternative file index |
| **MODULE_SUMMARY.md** | Module organization guide |
| **IMPLEMENTATION_GUIDE.md** | Implementation notes |

---

## 🐍 Framework Modules (48 files)

### PROMPT 1: Assumption Extraction (5 files)
```
assumption.py           - Core assumption data model
extractor.py           - Claude-powered extraction engine
ledger.py              - Assumption storage and queries
exporter.py            - Multi-format export (JSON, CSV, Markdown)
cli.py                 - Command-line interface
```

### PROMPT 2: Logic Compilation (5 files)
```
logic.py               - System logic model (Inputs/Conditions/Logic/Outputs/Failures)
compiler.py            - Claude-powered logic compilation
logic_ledger.py        - Logic storage and queries
logic_exporter.py      - Engineer-friendly export (JSON, YAML, pseudocode, tests)
logic_cli.py           - Command-line interface
```

### PROMPT 3: Failure Taxonomy (5 files)
```
failure.py             - Failure taxonomy model (9 failure classes)
classifier.py          - Claude-powered failure classification
failure_ledger.py      - Failure storage with risk assessment
failure_exporter.py    - Export runbooks and compliance docs
failure_cli.py         - Command-line interface
```

### PROMPT 4: Degradation Design (5 files)
```
degradation.py         - Degradation strategy model
degradation_designer.py - Claude-powered strategy design
degradation_ledger.py  - Storage with decision matrix
degradation_exporter.py - Feature flags and playbooks
degradation_cli.py     - Command-line interface
```

### PROMPT 5: Telemetry & Early-Warning (5 files)
```
telemetry.py           - Telemetry domain model
telemetry_designer.py  - Claude-powered telemetry design
telemetry_ledger.py    - Storage with coverage analysis
telemetry_exporter.py  - Alert rules and dashboards
telemetry_cli.py       - Command-line interface
```

### PROMPT 6: System Contract (5 files)
```
contract.py            - System contract data model (9 classes)
contract_compiler.py   - Unifies all 5 prompts into contract
contract_ledger.py     - Contract storage
contract_exporter.py   - JSON Schema and package spec generation
contract_cli.py        - Command-line interface
```

### PROMPT 7: Workflow Orchestration (6 files)
```
workflow.py            - WorkflowOrchestrator class (main orchestration)
workflow_cli.py        - WorkflowCLI class (10+ commands, 3 modes)
__main__.py            - Module entry point (python -m ast...)
workflow_example.py    - Example workflow implementation
workflow_example_cli.py - Example CLI usage with explanations
workflow_example_full.py - Full end-to-end example with output
```

### Infrastructure & Core (3 files)
```
__init__.py            - Package exports (90+ public APIs, version 7.0.0)
config.py              - Configuration management (env vars, .env file, API)
logging_config.py      - Structured logging with rotation
```

### Supporting Modules (2 files)
```
example.py             - Additional examples
exporter.py            - Base exporter utilities
```

---

## 🛠️ Infrastructure & Configuration (7 files)

| File | Purpose | Type |
|------|---------|------|
| **setup.py** | Setuptools configuration for pip install | Config |
| **pyproject.toml** | Modern PEP 517/518 packaging | Config |
| **requirements.txt** | Core dependencies (pinned versions) | Config |
| **requirements-dev.txt** | Development tools (pytest, black, mypy, flake8) | Config |
| **.env.example** | Configuration template (copy to .env) | Template |
| **.gitignore** | Git ignore patterns | Config |
| **Makefile** | Development automation (make test, make lint, etc.) | Build |

---

## 🔧 Tools & Scripts (2 files)

| File | Purpose | Usage |
|------|---------|-------|
| **verify_installation.py** | Verify installation and dependencies | `python verify_installation.py` |
| **HARDENING_SUMMARY.py** | Verify all hardening is in place | `python HARDENING_SUMMARY.py` |

---

## 📚 Documentation Map

### Reading Order by Use Case

#### 🎯 **I want to use AST immediately**
1. [00_READ_ME_FIRST.md](#-entry-point)
2. [QUICK_START.md](#-quick-start)
3. [INSTALL.md](#-installation--configuration)
4. Run: `pip install -e .`

#### 🏗️ **I want to understand the framework**
1. [README.md](#-complete-documentation)
2. [PROMPT_5_SUMMARY.md](#-complete-documentation) (Telemetry)
3. [PROMPT_6_SUMMARY.md](#-complete-documentation) (Contract)
4. [PROMPT_7_SUMMARY.md](#-complete-documentation) (Workflow)
5. Browse source code in framework modules

#### 👨‍💻 **I want to develop/extend it**
1. [CONTRIBUTING.md](#-complete-documentation)
2. [README.md](#-complete-documentation) (architecture section)
3. Run: `pip install -e ".[dev]"` then `make install-dev`
4. Run: `make test` and `make lint`
5. Explore source code

#### 🚀 **I want to deploy to production**
1. [HARDENING_CHECKLIST.md](#-verification--hardening)
2. [INSTALL.md](#-installation--configuration) (Docker section)
3. [CONTRIBUTING.md](#-complete-documentation) (code standards)
4. Run: `python verify_installation.py`
5. Run: `python HARDENING_SUMMARY.py`

---

## 🎯 Quick Reference

### Installation
```bash
pip install -e .
```

### Configuration
```bash
cp .env.example .env
# Edit .env with your ANTHROPIC_API_KEY
```

### Run
```bash
ast init my-system 1.0.0
ast run my-system
```

### Development
```bash
make install-dev
make test
make lint
make format
```

### Verification
```bash
python verify_installation.py
python HARDENING_SUMMARY.py
```

---

## 📊 File Statistics

| Category | Count |
|----------|-------|
| **Framework Modules** | 48 |
| **Documentation** | 9 |
| **Tools/Scripts** | 2 |
| **Configuration/Setup** | 7 |
| **Reference** | 3 |
| **Template** | 1 |
| **Hidden (.gitignore)** | 1 |
| **Other** | 4 |
| **TOTAL** | 54+ |

---

## ✅ What's Included (Checklist)

### Core Framework
- [x] PROMPT 1: Assumption Extraction (5 files)
- [x] PROMPT 2: Logic Compilation (5 files)
- [x] PROMPT 3: Failure Taxonomy (5 files)
- [x] PROMPT 4: Degradation Design (5 files)
- [x] PROMPT 5: Telemetry & Early-Warning (5 files)
- [x] PROMPT 6: System Contract (5 files)
- [x] PROMPT 7: Workflow Orchestration (6 files)
- [x] Core Infrastructure (3 files)

### Configuration & Build
- [x] setup.py (pip install support)
- [x] pyproject.toml (PEP 517/518)
- [x] requirements.txt (dependency pinning)
- [x] requirements-dev.txt (dev tools)
- [x] .env.example (config template)
- [x] .gitignore (git ignore patterns)
- [x] Makefile (development automation)

### Documentation
- [x] 00_READ_ME_FIRST.md (entry point)
- [x] QUICK_START.md (5-min setup)
- [x] README.md (complete docs)
- [x] INSTALL.md (installation guide)
- [x] CONTRIBUTING.md (dev guide)
- [x] PROMPT_5_SUMMARY.md (Stage 5)
- [x] PROMPT_6_SUMMARY.md (Stage 6)
- [x] PROMPT_7_SUMMARY.md (Stage 7)
- [x] HARDENING_CHECKLIST.md (QA)
- [x] VERIFICATION_CHECKLIST.md (verification)
- [x] DELIVERY_SUMMARY.md (what you got)

### Tools & Verification
- [x] verify_installation.py (verification script)
- [x] HARDENING_SUMMARY.py (hardening verification)

---

## 🚀 Next Steps

### For First-Time Users
1. Read [00_READ_ME_FIRST.md](00_READ_ME_FIRST.md) (5 minutes)
2. Run `python verify_installation.py` to check setup
3. Follow [QUICK_START.md](QUICK_START.md) (5 minutes)

### For Developers
1. Read [CONTRIBUTING.md](CONTRIBUTING.md) (10 minutes)
2. Run `pip install -e ".[dev]"` 
3. Run `make test` and `make lint`

### For Production Deployment
1. Review [HARDENING_CHECKLIST.md](HARDENING_CHECKLIST.md)
2. Run `python HARDENING_SUMMARY.py`
3. See Docker section in [INSTALL.md](INSTALL.md)

---

## 📋 File Size Summary

| Category | Approx Size |
|----------|------------|
| Framework modules | ~350 KB |
| Documentation | ~150 KB |
| Configuration | ~25 KB |
| Tools | ~30 KB |
| **TOTAL** | ~555 KB |

---

## 🔐 Version Information

| Component | Version |
|-----------|---------|
| **AST Framework** | 7.0.0 |
| **Python** | 3.8+ |
| **anthropic** | ≥0.7.0 |
| **pydantic** | ≥2.0.0 |
| **python-dotenv** | ≥0.19.0 |

---

## 🎓 How to Find What You Need

### "I need to install this"
→ [QUICK_START.md](QUICK_START.md) or [INSTALL.md](INSTALL.md)

### "I'm getting an error"
→ [INSTALL.md](INSTALL.md) Troubleshooting section

### "I want to understand how it works"
→ [README.md](README.md) Architecture section

### "I want to extend/modify the code"
→ [CONTRIBUTING.md](CONTRIBUTING.md)

### "I need to deploy to production"
→ [HARDENING_CHECKLIST.md](HARDENING_CHECKLIST.md) + [INSTALL.md](INSTALL.md)

### "I want to use it as a library"
→ [README.md](README.md) Python API section

### "I want to use the CLI"
→ [QUICK_START.md](QUICK_START.md) + `ast --help`

### "I need details about a specific stage"
→ [PROMPT_5_SUMMARY.md](PROMPT_5_SUMMARY.md) through [PROMPT_7_SUMMARY.md](PROMPT_7_SUMMARY.md)

---

## 💡 Pro Tips

1. **Check Python version**: `python --version` (requires 3.8+)
2. **Verify installation**: `python verify_installation.py`
3. **Check API key**: `echo $ANTHROPIC_API_KEY`
4. **View all commands**: `ast --help`
5. **Enable debug logging**: `export AST_LOG_LEVEL=DEBUG` then run
6. **Check logs**: Look in `./ast_projects/my-system/logs/`
7. **Run tests**: `make test` (requires dev install)
8. **Format code**: `make format` (requires dev install)

---

## ✨ You're All Set!

Everything you need is here:
- ✅ 48 framework modules
- ✅ Complete documentation
- ✅ Installation tools
- ✅ Verification scripts
- ✅ Development environment
- ✅ Production checklist

**Start with** [00_READ_ME_FIRST.md](00_READ_ME_FIRST.md) and follow the Quick Start section.

**Questions?** Check the relevant documentation file above.

**Ready to build better systems?** 🚀
