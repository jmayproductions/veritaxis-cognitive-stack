# VST Plugin Development Intelligence System

## God-Tier VST Building Assistant

Production-grade coding agent specialized in JUCE/C++ audio plugin development.

### Core Capabilities

- **Complete Plugin Generation**: Full VST3/AU/AAX project scaffolding
- **DSP Algorithm Library**: Pre-validated real-time safe implementations
- **Real-Time Safety Analysis**: Automated detection of audio thread violations
- **JUCE Best Practices**: Architecture patterns from Hollemans & JUCE docs
- **Build System Generation**: CMake + cross-platform configuration
- **Sample-Accurate Testing**: Automated validation framework

### Architecture

```
vst_agent/
├── core/                  # Agent core logic
├── knowledge/             # JUCE API & DSP knowledge base
├── templates/             # Plugin templates (synth, effect, analyzer)
├── validators/            # Real-time safety checkers
├── generators/            # Code generation engines
├── tests/                 # Validation suite
└── tools/                 # CLI and utilities
```

### System Design Principles

1. **No Placeholders**: All generated code is production-ready
2. **Real-Time First**: Every suggestion is audio-thread safe
3. **Sample-Accurate**: DSP algorithms are mathematically validated
4. **Host Compatible**: Tested patterns for major DAWs
5. **Cross-Platform**: Windows, macOS, Linux support

### Reference Materials

- Base knowledge: "Code Your Own Synth Plug-Ins With C++ and JUCE" (Hollemans, 2022)
- JUCE Framework documentation
- VST3/AU/AAX SDK specifications
- Real-time DSP literature

## Version

v1.0.0-alpha (Initial Build Phase)
