# Mayskull Coding Intelligence

Multi-domain modular agent system for production-grade code generation across ALL development domains.

## Quick Start

```bash
# Activate environment
cd "S:\Stack Template\frameworks\llm_framework\coding_agent"
.\.venv\Scripts\Activate.ps1

# List available domains
python mayskull.py domains

# Get system info
python mayskull.py info

# Create a VST audio plugin
python mayskull.py create vst_audio "Create a stereo delay plugin with feedback control"

# Analyze existing code
python mayskull.py analyze path/to/code.cpp --domain vst_audio
```

## Architecture

```
coding_agent/
├── core/                      # Shared framework
│   ├── base_agent.py         # Abstract base for all agents
│   ├── orchestrator.py       # Multi-agent coordination  
│   ├── llm_client.py         # Unified LLM interface
│   └── __init__.py
├── domains/                   # Domain-specific agents
│   ├── vst_agent_integrated.py      # ✓ Audio plugins
│   ├── general_dev_agent.py         # ○ General dev
│   └── __init__.py
├── vst_agent/                # VST domain implementation
│   ├── core/                 # Agent logic
│   ├── validators/           # Real-time safety checks
│   ├── templates/            # JUCE scaffolding
│   ├── knowledge/            # DSP patterns
│   ├── generators/           # CMake generation
│   └── tests/                # Validation suite
├── mayskull.py               # CLI interface
└── test_framework.py         # Integration tests
```

## Available Domains

| Domain | Status | Description |
|--------|--------|-------------|
| **vst_audio** | ✓ Production | JUCE plugins, DSP, real-time audio |
| **general_dev** | ○ Framework Ready | Python, TS, Rust, Go, C++ |
| **unity** | ○ Planned | Unity C# game development |
| **unreal** | ○ Planned | Unreal C++/Blueprint |
| **godot** | ○ Planned | Godot GDScript |
| **gamemaker** | ○ Planned | GameMaker GML |
| **web_frontend** | ○ Planned | React, Vue, Angular |
| **web_backend** | ○ Planned | APIs, servers, databases |
| **audiovisual** | ○ Planned | Shaders, creative coding |
| **shader** | ○ Planned | GLSL, HLSL |
| **embedded** | ○ Planned | IoT, firmware |
| **data_science** | ○ Planned | ML pipelines |

## Core Features

### Multi-Agent Orchestration
- Route tasks to appropriate domain experts
- Coordinate cross-domain workflows
- Manage dependencies between agents
- Aggregate results intelligently

### Domain-Specific Intelligence
Each agent provides:
- Framework/engine expertise
- Best practices enforcement
- Validation rules
- Code pattern libraries
- Testing harnesses

### Production Standards
- No placeholders or stubs
- Complete implementations only
- Rigorous testing
- Performance validation
- Security hardening

## VST Agent (Production Ready)

**Capabilities:**
- Complete JUCE plugin scaffolding
- Real-time safety validation (15+ violation types)
- DSP algorithm library
- CMake build generation
- 380-page JUCE reference book indexed
- Sample-accurate testing

**Example:**
```bash
python mayskull.py create vst_audio "Create a parametric EQ with 4 bands"
```

## Development Roadmap

### Phase 1: Core Framework ✓
- [x] Base agent architecture
- [x] Agent registry system
- [x] Multi-agent orchestrator
- [x] Unified LLM client
- [x] VST agent integration

### Phase 2: Domain Expansion (Current)
- [ ] General dev agent (Python, TS, Rust)
- [ ] Unity game dev agent
- [ ] Web development agents
- [ ] Shader programming agent

### Phase 3: Advanced Features
- [ ] Cross-domain workflows
- [ ] Automated testing integration
- [ ] Performance profiling
- [ ] Security analysis
- [ ] Documentation generation

### Phase 4: Mayskull Integration
- [ ] Plugin architecture
- [ ] API server
- [ ] VS Code extension
- [ ] Web interface

## Testing

```bash
# Test core framework
python test_framework.py

# Test VST agent (Layer 2 validation)
cd vst_agent
python test_layer2.py
python test_validator.py
python test_generators.py
python test_knowledge.py
```

## Configuration

Each agent supports custom configuration:

```yaml
# vst_agent_config.yaml
llm:
  provider: "anthropic"
  model: "claude-sonnet-4-20250514"
  temperature: 0.1

validation:
  enable_realtime_checks: true
  strict_mode: true

output_dir: "./generated_plugins"
```

## Adding New Domains

1. Create agent class inheriting from `BaseAgent`
2. Implement required methods:
   - `generate_code()`
   - `analyze_code()`
   - `validate_code()`
   - `get_capabilities()`
3. Register with `AgentRegistry`
4. Add tests

Example:
```python
from core import BaseAgent, AgentDomain, AgentCapability

class MyAgent(BaseAgent):
    def get_domain(self) -> AgentDomain:
        return AgentDomain.MY_DOMAIN
    
    # Implement other required methods...
```

## Philosophy

**DETERMINISTIC BUILD LOOPS:**
Understand → Plan → Generate → Test → Validate → Harden

**NO COMPROMISES:**
- Production-ready code only
- Complete implementations
- Rigorous testing
- Real-world validation

**MODULAR & EXTENSIBLE:**
- Easy domain addition
- Shared knowledge bases
- Cross-domain workflows
- Plugin architecture

## Status

**Current Version:** 1.0.0-alpha

**Production Ready:** VST Agent
**Framework:** Complete
**Next:** General dev, game dev, audiovisual agents

---

*Part of the Mayskull AI Framework*
