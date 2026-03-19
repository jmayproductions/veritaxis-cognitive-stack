# MaySkull Repository Structure - Quick Reference

**Last Updated:** 2026-01-29 | **New:** Local LLM Stack Integrated v1.0.0

---

## 🚀 What's New: Local LLM Stack

MaySkull Core now includes a complete **multimodal AI inference stack** ready for production:

- **9 Production Modules** - Task routing, API servers, model management, training pipeline
- **1,500+ Line Technical Reference** - Complete documentation with code examples
- **One-Click Deployment** - Cross-platform launchers (Windows/Linux/Mac)
- **Full Integration** - Works seamlessly with MaySkull agents and orchestration

**[→ Quick Start (5 minutes)](docs/getting-started/quickstart.md#-llm-stack-quick-start-recommended)**

---

## 📦 Repository Layout

```
MaySkull_Core/
│
├── 📄 README.md ........................ Main documentation & getting started
│                                      (✨ Now features LLM Stack!)
├── 📄 CHANGELOG.md ..................... Version history (v1.0.0)
├── 📄 pyproject.toml ................... Project configuration
├── 📄 requirements.txt ................. Production dependencies
├── 📄 requirements-dev.txt ............. Development dependencies
├── 📄 LICENSE .......................... MIT License
│
├── 📁 mayskull/ ....................... Source code (main package)
│   ├── core/ .......................... Core kernel & config
│   ├── agents/ ........................ Agent framework
│   ├── cognition/ ..................... Reasoning & multimodal
│   ├── memory/ ........................ Memory systems
│   ├── orchestration/ ................. Multi-agent coordination
│   ├── integration/ ................... Integrations & orchestrators
│   ├── deployment/ .................... Deployment tools
│   ├── security/ ...................... Security & secrets
│   ├── storage/ ....................... Data persistence
│   ├── compliance/ .................... Compliance verification
│   ├── governance/ .................... Policies & retention
│   ├── observability/ ................. Monitoring & tracing
│   └── [other modules]
│
├── 📁 tests/ .......................... Test suite (1,220 tests)
│   ├── unit/ .......................... Unit tests
│   ├── integration/ ................... Integration tests
│   └── [test files] ................... Various test modules
│
├── 📁 docs/ ........................... All documentation
│   ├── 📄 FINAL_ROADMAP_MODULES.md ... 🆕 LLM Stack technical deep dive (1,500+ lines)
│   ├── 📄 LLM_STACK_UPDATE.md ........ 🆕 What's new in v1.0.0
│   ├── 📄 LLM_STACK_COMPLETE.md ..... 🆕 Completion report & benchmarks
│   ├── 📄 NAVIGATION.md ............... 🆕 Updated with LLM Stack prominence
│   ├── 📄 INDEX.md .................... 🆕 Features LLM Stack section
│   │
│   ├── 📁 reports/ .................... 7 verification reports
│   │   ├── COMPLETENESS_VERIFICATION_REPORT.md
│   │   ├── HARDENING_COMPLETION_REPORT.md
│   │   ├── PRODUCTION_VALIDATION_COMPLETE.md
│   │   ├── FINAL_DEPLOYMENT_VERIFICATION_REPORT.md
│   │   ├── SECURITY_FINDINGS_REVIEW.md
│   │   ├── HARDENING_AND_CLEANUP_COMPLETE.md
│   │   └── MINOR_NOTES_RESOLUTION.md
│   │
│   ├── 📁 phases/ ..................... 8 phase completion docs
│   │   ├── PHASE_3_2_MULTIMODAL_MEMORY_COMPLETE.md
│   │   ├── PHASE_3_3_MULTIMODAL_ROUTING_COMPLETE.md
│   │   ├── PHASE_3_4_MULTIMODAL_TOOLS_COMPLETE.md
│   │   ├── PHASE_3_5_MULTIMODAL_RAG_COMPLETE.md
│   │   ├── PHASE_3_6_COMPLETE.md
│   │   ├── PHASE_3_6_INTEGRATION_STATUS.md
│   │   ├── PHASE_3_VERIFICATION_COMPLETE.md
│   │   └── MULTIMODAL_IMPLEMENTATION_COMPLETE.md
│   │
│   ├── 📁 deployment/ ................. Deployment documentation
│   │   ├── 🆕 LLM_STACK_DEPLOYMENT.md  Complete deployment guide
│   │   ├── DEPLOYMENT_READY_SUMMARY.md
│   │   ├── TEST_MULTIMODAL_INTEGRATION_STATUS.md
│   │   └── checklist.md
│   │
│   ├── 📁 security/ ................... Security scan results
│   │   └── security_scan.json
│   │
│   ├── 📁 getting-started/ ............ Tutorials
│   │   ├── 🆕 quickstart.md ........... (Updated with LLM Stack!)
│   │   └── installation.md ............ (Updated with LLM Stack!)
│   │
│   ├── 📄 NAVIGATION.md ............... Main documentation navigation
│   └── 📄 INDEX.md .................... API reference
│
├── 📁 examples/ ....................... Usage examples
├── 📁 scripts/ ........................ Utility scripts
│   ├── 📁 llm_stack/ .................. 🆕 Local LLM inference stack
│   │   ├── README.md .................. LLM Stack user guide
│   │   ├── multimodal_mixbot.py ....... Multimodal inference API (8010)
│   │   ├── monitor_api.py ............. System metrics API (8020)
│   │   ├── skull_orchestrator.py ...... Task router & model registry
│   │   ├── audio_lora_train.py ........ Audio classifier LoRA training
│   │   ├── llm_agent_testbench.py .... Performance benchmarking suite
│   │   ├── model_registry.json ........ Model configurations (4 models)
│   │   ├── agent_memory.json .......... Inference audit trail
│   │   ├── jam_mode.bat ............... Windows one-click launcher
│   │   ├── jam_mode.sh ................ Linux/Mac launcher
│   │   ├── ollama_stack_bootstrap.ps1  Automated Ollama setup
│   │   ├── frontend/
│   │   │   └── mixbot_ui.html ......... Interactive web interface
│   │   ├── examples/
│   │   │   └── integration_demo.py .... MaySkull integration examples
│   │   ├── logs/ ...................... Service logs (auto-created)
│   │   └── requirements.txt ........... LLM stack dependencies
│   ├── setup.py ....................... Setup utilities
│   └── verify_*.py .................... Verification scripts
├── 📁 config/ ......................... Configuration files
├── 📁 k8s/ ............................ Kubernetes manifests
│
├── 📁 .data/ .......................... Data files (gitignored)
│   └── mayskull.db .................... Local database
│
└── 📁 .mayskull/ ...................... MaySkull internal data
```

---

## 🎯 Quick Find

### For Developers
- **Start Here:** [README.md](../README.md)
- **Setup:** [docs/getting-started/installation.md](docs/getting-started/installation.md)
- **Examples:** [examples/](../examples/)
- **Changes:** [CHANGELOG.md](../CHANGELOG.md)

### For Documentation
- **Navigation Guide:** [docs/NAVIGATION.md](docs/NAVIGATION.md)
- **All Reports:** [docs/reports/](docs/reports/)
- **Phase Docs:** [docs/phases/](docs/phases/)
- **API Docs:** [docs/INDEX.md](docs/INDEX.md)

### For Testing/QA
- **Test Suite:** [tests/](../tests/)
- **Test Status:** [docs/deployment/TEST_MULTIMODAL_INTEGRATION_STATUS.md](docs/deployment/TEST_MULTIMODAL_INTEGRATION_STATUS.md)
- **Verification:** [docs/reports/COMPLETENESS_VERIFICATION_REPORT.md](docs/reports/COMPLETENESS_VERIFICATION_REPORT.md)

### For Deployment/DevOps
- **Deployment Guide:** [docs/deployment/DEPLOYMENT_READY_SUMMARY.md](docs/deployment/DEPLOYMENT_READY_SUMMARY.md)
- **Checklist:** [docs/deployment/checklist.md](docs/deployment/checklist.md)
- **Verification:** [docs/reports/FINAL_DEPLOYMENT_VERIFICATION_REPORT.md](docs/reports/FINAL_DEPLOYMENT_VERIFICATION_REPORT.md)

### For Security Review
- **Security Findings:** [docs/reports/SECURITY_FINDINGS_REVIEW.md](docs/reports/SECURITY_FINDINGS_REVIEW.md)
- **Scan Results:** [docs/security/security_scan.json](docs/security/security_scan.json)
- **Production Validation:** [docs/reports/PRODUCTION_VALIDATION_COMPLETE.md](docs/reports/PRODUCTION_VALIDATION_COMPLETE.md)

---

## 📊 File Counts

| Category | Count | Location |
|----------|-------|----------|
| **Documentation Files** | 19 | docs/ (organized) |
| **Phase Reports** | 8 | docs/phases/ |
| **Verification Reports** | 7 | docs/reports/ |
| **Deployment Docs** | 3 | docs/deployment/ |
| **Security Files** | 1 | docs/security/ |
| **Test Files** | 1,220 tests | tests/ |
| **Source Modules** | 17+ modules | mayskull/ |
| **Configuration Files** | 5 | root |

---

## 🔍 Search Tips

### Find by Topic
```bash
# Search all documentation
grep -r "topic" docs/

# Search reports only
grep -r "topic" docs/reports/

# Search phases only
grep -r "topic" docs/phases/
```

### Find by File Type
```bash
# All markdown docs
find docs/ -name "*.md"

# All reports
ls docs/reports/

# All phase docs
ls docs/phases/
```

---

## 📝 Recent Changes (2026-01-29)

### Organized
- ✅ Moved 17 documentation files into organized directories
- ✅ Created docs/reports/ (7 files)
- ✅ Created docs/phases/ (8 files)
- ✅ Created docs/deployment/ (3 files)
- ✅ Created docs/security/ (1 file)

### Cleaned
- ✅ Removed collection_test.txt
- ✅ Moved mayskull.db to .data/
- ✅ Moved security_scan.json to docs/security/

### Created
- ✅ docs/NAVIGATION.md - Complete navigation guide
- ✅ .data/ directory for data files

### Root Directory
- ✅ Kept only essential files (README, CHANGELOG, config files)
- ✅ Clean, professional structure

---

## 🎨 Color Key

```
📦 = Repository root
📁 = Directory
📄 = File
✅ = Complete/Ready
⚠️ = In Progress
❌ = Not Started
```

---

*Repository structure maintained by MaySkull Core Team*
