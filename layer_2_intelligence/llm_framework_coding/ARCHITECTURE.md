# Mayskull Coding Intelligence Framework
# Multi-Domain Modular Agent System

## Vision

Production-grade coding intelligence spanning ALL development domains:
- **Audio/VST**: JUCE plugins, DSP algorithms, real-time audio
- **Game Development**: Unity, Unreal, Godot, GameMaker engines
- **General Development**: Web, APIs, tools, systems programming
- **Audio-Visual**: Creative coding, shaders, interactive media
- **Embedded Systems**: IoT, firmware, real-time systems
- **Data Science**: ML pipelines, data engineering, analysis

## Architecture Principles

### 1. Modular Domain Agents
Each domain has specialized knowledge, validators, and generators:
```
coding_agent/
├── core/                    # Shared framework
│   ├── base_agent.py       # Abstract base for all agents
│   ├── orchestrator.py     # Multi-agent coordination
│   ├── llm_client.py       # Unified LLM interface
│   └── knowledge_base.py   # Cross-domain knowledge
├── domains/
│   ├── vst_agent/          # Audio plugin development
│   ├── gamedev/            # Game engine expertise
│   │   ├── unity/
│   │   ├── unreal/
│   │   └── godot/
│   ├── general_dev/        # Web, APIs, general programming
│   ├── audiovisual/        # Creative coding, shaders
│   └── embedded/           # IoT, firmware
└── tools/                  # Shared utilities
```

### 2. Deterministic Build Loops
- Understand → Plan → Generate → Test → Validate → Harden
- No placeholders, no incomplete implementations
- Production-ready or nothing

### 3. Domain-Specific Knowledge
Each agent maintains:
- Framework/engine documentation indices
- Best practices databases
- Code pattern libraries
- Validation rules
- Test harnesses

### 4. Unified Interface
```bash
mayskull create <domain> "<description>"
mayskull analyze <file> --domain <domain>
mayskull validate <project> --standards <level>
mayskull optimize <code> --target <performance|size|readability>
```

## Domain Agent Capabilities

### VST Agent (COMPLETE ✓)
- JUCE plugin scaffolding
- Real-time safety validation
- DSP algorithm library
- CMake build generation
- Sample-accurate testing

### Game Dev Agents (PLANNED)
- Engine-specific project templates
- Component/actor pattern generation
- Performance profiling integration
- Asset pipeline automation
- Multiplayer/networking scaffolds

### General Dev Agent (PLANNED)
- Multi-language support (Python, TS, Rust, Go, C++)
- API design & implementation
- Database schema generation
- Testing framework integration
- CI/CD pipeline creation

### Audio-Visual Agent (PLANNED)
- GLSL/HLSL shader generation
- Processing/p5.js creative coding
- TouchDesigner network design
- Max/MSP patch generation
- Real-time rendering optimization

## Integration Strategy

### Phase 1: Core Framework (NOW)
- Abstract base agent class
- Orchestrator for multi-agent workflows
- Shared LLM client with retry/fallback
- Knowledge base system

### Phase 2: Domain Expansion
- Migrate existing agents to new architecture
- Add missing domain agents
- Build cross-domain workflow support

### Phase 3: Mayskull Integration
- Plugin architecture for external systems
- API server for remote access
- VS Code extension
- Web interface

## Current Status

**Production Ready:**
- VST Agent (validated, tested)

**In Progress:**
- Core framework architecture
- Orchestrator design

**Planned:**
- General dev, gamedev, audiovisual agents
- Cross-domain knowledge sharing
- Advanced validation systems

## Design Philosophy

**NO COMPROMISES:**
- Production-grade code only
- Complete implementations
- Rigorous testing
- Real-world validation

**ADAPTABILITY:**
- Easy to add new domains
- Modular knowledge bases
- Extensible validation rules

**INTELLIGENCE:**
- Context-aware suggestions
- Best practices enforcement
- Performance optimization
- Security hardening
