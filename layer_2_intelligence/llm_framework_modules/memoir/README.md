# MEMOIR - Modular Memoir Engine

**Version:** 1.0.0  
**Author:** JMAY  
**License:** MIT

## Overview

MEMOIR is a sophisticated modular memoir generation system that transforms raw memory fragments into polished narrative chapters using five distinct narrative tones. Built for writers, memoirists, and anyone wanting to capture life stories with adjustable voice and style.

## Features

### 🎭 Five Narrative Tones

1. **📰 Journalist** - Observational realism with grit; memoir as reportage
2. **🕵️ Investigator** - Cold-read examination; everything as evidence
3. **🕶 Spook** - Intelligence officer perspective; coded language
4. **🤝 Diplomat** - Emotional intelligence and soft power
5. **⚔️ Authentic** - Unfiltered ethos; earned truth without performance

### 🔧 Core Capabilities

- **Session-Based Chapter Management** - One chapter per session with full context
- **Memory Processing** - Automatic extraction of temporal, sensory, and emotional markers
- **Tone Application** - Sophisticated style rules and voice markers for each tone
- **Reset Capability** - Wipe narrative context while preserving configuration
- **Multi-Format Export** - JSON, Markdown, TXT, HTML
- **Book Compilation** - Combine multiple chapters into complete memoir
- **LLM Integration** - Support for OpenAI, Anthropic, Ollama, and more

## Architecture

```
MEMOIR/
├── core/
│   ├── tone_engine.py          # Tone presets and style application
│   ├── session_manager.py      # Chapter session management
│   ├── memory_processor.py     # Memory analysis and structuring
│   ├── narrative_compiler.py   # Narrative generation and compilation
│   └── llm_integration.py      # LLM provider adapters
├── examples/
│   └── demo.py                 # Comprehensive demos
├── tests/
│   └── (test files)
└── exports/
    └── (generated outputs)
```

## Installation

### Prerequisites

- Python 3.8+
- Optional: OpenAI/Anthropic API keys (for LLM integration)
- Optional: Ollama (for local LLM)

### Setup

```bash
# Clone or navigate to MEMOIR directory
cd "S:\Stack Template\Modules\MEMOIR"

# Install dependencies (if using LLM features)
pip install openai anthropic httpx

# Run demo
python examples/demo.py

# Use CLI
python -m MEMOIR --help
```

## Quick Start

### CLI Usage

```bash
# Start a new session with journalist tone
python -m MEMOIR new --tone journalist

# Add memories
python -m MEMOIR add "Summer 2003, Coney Island. Trevor and I had two broken bikes..."

# Compile narrative
python -m MEMOIR compile

# List all sessions
python -m MEMOIR list

# Export current session
python -m MEMOIR export --format markdown --output chapter1.md

# Compile complete book
python -m MEMOIR book --output memoir.md --format markdown

# Reset session (preserve tone)
python -m MEMOIR reset --preserve-tone

# Show statistics
python -m MEMOIR stats

# List available tones
python -m MEMOIR tones
```

### Python API Usage

```python
from MEMOIR.core.tone_engine import ToneEngine, TonePreset
from MEMOIR.core.session_manager import SessionManager
from MEMOIR.core.narrative_compiler import NarrativeCompiler

# Initialize
manager = SessionManager()
tone_engine = ToneEngine()
compiler = NarrativeCompiler(tone_engine)

# Create session
session = manager.create_session(TonePreset.JOURNALIST)

# Add memories
manager.add_memory("Portland, 2017. Rain and ambition.")
manager.add_memory("The crew clocked in. Steel beams gleamed.")

# Compile
narrative = compiler.compile_session(session)
session.set_narrative(narrative)
session.set_title("The First Day")

# Export
export_text = manager.export_session(session.session_id, format="markdown")
print(export_text)
```

## Tone Presets in Detail

### 📰 Journalist Mode

**Description:** Observational realism with grit; the memoir as reportage.

**Style Rules:**
- Anchor scenes in verifiable detail (time, weather, sound)
- Keep sentences clean and confident
- Let emotion emerge through precision, not sentiment
- Use sensory facts as narrative anchors

**Example:**
> "Portland, 2017. The rain wrote its own captions across the job site. The rebar gleamed like punctuation. Someone yelled about lunch, someone else about safety. I just watched the story build itself, one weld at a time."

### 🕵️ Investigator Mode

**Description:** Examine memories like a cold case; everything's evidence.

**Style Rules:**
- Treat events as evidence and clues
- Build tension through pacing and withheld detail
- Use repetition for emphasis
- Close with a reveal or realization

**Example:**
> "I kept replaying that night — the missing tool, the wrong number, the silence after. None of it added up, but guilt doesn't need math. It only needs time to sit and rot into certainty."

### 🕶 Spook Mode

**Description:** Intelligence officer perspective; truth lives between the lines.

**Style Rules:**
- Use coded language and double meanings
- Keep tone calm, almost detached
- Mix geopolitics with personal metaphors
- Let silence and omission do work

**Example:**
> "Officially, I was just another contractor. Unofficially, I was watching for patterns — the kind that make history stutter. When the lights flickered twice, I knew the message had landed. Some truths aren't whispered. They hum in the wires."

### 🤝 Diplomat Mode

**Description:** Grace under fire; emotional intelligence as soft power.

**Style Rules:**
- Speak in layered politeness masking sharp insight
- Use rhythm like negotiation: concede, then cut
- Favor elegant understatement over bluntness
- End scenes with a moral that lands quietly

**Example:**
> "We shook hands like two men agreeing not to lie too loudly. Every smile was a chess move, every pause a paragraph. Peace, for the moment, was the polite thing to do."

### ⚔️ Authentic Mode

**Description:** The unfiltered ethos — blunt, earned, self-possessed truth.

**Style Rules:**
- Speak like you've earned the mic
- Humor is dry, not mean
- Call things as they are but never punch down
- Blend stoicism, empathy, and swagger
- End with truth that stands on its own

**Example:**
> "Nobody teaches you how to keep showing up when the dream sours. You just do it. Because quitting doesn't pay rent and self-pity's a lousy side hustle."

## LLM Integration

### Supported Providers

- **OpenAI** (GPT-4, GPT-3.5)
- **Anthropic** (Claude 3)
- **Ollama** (Local LLMs)
- **Mock** (Testing)

### Basic Integration

```python
from MEMOIR.core.llm_integration import create_llm_adapter, MemoirLLMIntegration
from MEMOIR.core.narrative_compiler import NarrativeCompiler

# Create adapter (example: OpenAI)
adapter = create_llm_adapter(
    provider="openai",
    api_key="your-api-key",
    model="gpt-4"
)

# Initialize integration
llm_integration = MemoirLLMIntegration(adapter)

# Use with compiler
def llm_callback(prompt):
    return llm_integration.generate_narrative_sync(
        memories=session.raw_memories,
        tone=session.tone,
        tone_prompt=prompt,
        style_rules=[]
    )

narrative = compiler.compile_session(session, llm_callback=llm_callback)
```

### Using Ollama (Local)

```python
# Start Ollama server first: ollama serve

adapter = create_llm_adapter(
    provider="ollama",
    model="llama2",
    host="http://localhost:11434"
)

llm_integration = MemoirLLMIntegration(adapter)
```

## Advanced Features

### Memory Processing

The Memory Processor automatically extracts:

- **Temporal markers** (years, seasons, times)
- **Sensory details** (visual, auditory, olfactory, tactile, gustatory)
- **Emotional markers** (emotions, actions)
- **Characters** (names, people)
- **Locations** (places)

```python
from MEMOIR.core.memory_processor import MemoryProcessor

processor = MemoryProcessor()
fragment = processor.process_memory("Summer 2003, Coney Island...")

print(fragment.temporal_markers)  # ['summer', '2003']
print(fragment.locations)  # ['Coney', 'Island']
```

### Narrative Structure Suggestions

```python
memories = [
    "Memory 1...",
    "Memory 2...",
    "Memory 3..."
]

analysis = processor.analyze_memory_cluster(memories)
structure = processor.suggest_narrative_structure(memories)

print(structure['structure_type'])  # chronological or thematic
print(structure['opening_strategy'])  # Suggested opening
```

### Book Compilation

```python
from pathlib import Path

# Compile all sessions into book
output_path = compiler.compile_book(
    sessions=manager.session_history,
    output_path=Path("my_memoir.md"),
    format="markdown",
    include_metadata=True
)

print(f"Book compiled: {output_path}")
```

## Export Formats

### Markdown
```bash
python -m MEMOIR export --format markdown
```
Produces formatted Markdown with chapter structure, metadata, and narrative.

### Plain Text
```bash
python -m MEMOIR export --format txt
```
Clean text format for reading or further processing.

### JSON
```bash
python -m MEMOIR export --format json
```
Complete session data including all metadata, timestamps, and structure.

### HTML (Book only)
```bash
python -m MEMOIR book --format html --output memoir.html
```
Styled HTML with embedded CSS for web viewing or printing.

## Session Management

### Creating Sessions

```python
session = manager.create_session(TonePreset.JOURNALIST)
# Session automatically saved to memoir_sessions/
```

### Listing Sessions

```python
sessions = manager.list_sessions()
for s in sessions:
    print(f"Chapter {s['chapter']}: {s['title']} ({s['tone']})")
```

### Resetting Sessions

```python
# Reset and preserve tone
manager.reset_session(preserve_tone=True)

# Complete reset
manager.reset_session(preserve_tone=False)
```

### Statistics

```python
stats = manager.get_stats()
print(f"Total chapters: {stats['total_chapters']}")
print(f"Tones used: {stats['tones_used']}")
```

## Testing

Run the demo to see all features:

```bash
python examples/demo.py
```

This will demonstrate:
1. Basic workflow
2. All tone presets
3. Memory processing
4. Session management
5. Book compilation

## Configuration

### Storage Path

Default: `memoir_sessions/` in current directory

Custom:
```python
manager = SessionManager(storage_path=Path("/custom/path"))
```

### LLM Configuration

```python
# OpenAI
adapter = create_llm_adapter(
    provider="openai",
    api_key="sk-...",
    model="gpt-4",
    temperature=0.7,
    max_tokens=500
)

# Anthropic
adapter = create_llm_adapter(
    provider="anthropic",
    api_key="sk-ant-...",
    model="claude-3-sonnet"
)

# Ollama
adapter = create_llm_adapter(
    provider="ollama",
    model="llama2",
    host="http://localhost:11434"
)
```

## Best Practices

### Memory Input

- Be specific with temporal markers (dates, seasons, times)
- Include sensory details (sights, sounds, smells)
- Note characters and locations
- Capture emotional states
- Write in fragments, not full sentences (the engine will weave them)

### Tone Selection

- **Journalist**: For observational, grounded narratives
- **Investigator**: For mysteries, tensions, reveals
- **Spook**: For coded, layered meanings
- **Diplomat**: For complex social dynamics
- **Authentic**: For raw, unfiltered truth

### Compilation Strategy

1. Add 3-5 memory fragments per session
2. Let them be rough and incomplete
3. Compile when you have thematic coherence
4. Add reflection for closing impact
5. Title after reading the compiled narrative

## Troubleshooting

### No active session
```bash
# Create new session first
python -m MEMOIR new --tone journalist
```

### LLM errors
```python
# Use mock adapter for testing
adapter = create_llm_adapter(provider="mock")
```

### Import errors
```bash
# Ensure MEMOIR is in Python path
export PYTHONPATH="${PYTHONPATH}:S:/Stack Template/Modules"
```

## Roadmap

- [ ] Web UI interface
- [ ] Real-time collaboration
- [ ] Voice-to-text integration
- [ ] Image/photo integration
- [ ] Timeline visualization
- [ ] Advanced memory clustering
- [ ] Multi-language support
- [ ] Notion/Google Docs sync

## Contributing

MEMOIR is a modular system designed for extension. To add features:

1. Follow existing module structure
2. Maintain tone preset architecture
3. Add tests for new components
4. Update documentation

## License

MIT License - See LICENSE file

## Support

For issues, questions, or contributions, see the project repository.

---

**Built with love for stories that need to be told.** 🎭📖
