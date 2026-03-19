# MEMOIR Quick Reference

One-page reference for the MEMOIR engine.

## Quick Start

```bash
# CLI
python -m MEMOIR new --tone journalist
python -m MEMOIR add "Your memory..."
python -m MEMOIR compile
python -m MEMOIR export --format markdown

# Python
from MEMOIR.core import SessionManager, NarrativeCompiler, TonePreset

manager = SessionManager()
session = manager.create_session(TonePreset.JOURNALIST)
manager.add_memory("Memory text...")

compiler = NarrativeCompiler()
narrative = compiler.compile_session(session)
```

---

## Five Tones

| Icon | Mode | Description |
|------|------|-------------|
| 📰 | **Journalist** | Observational realism, grounded |
| 🕵️ | **Investigator** | Case-file examination, tension |
| 🕶 | **Spook** | Intelligence perspective, coded |
| 🤝 | **Diplomat** | Emotional intelligence, restraint |
| ⚔️ | **Authentic** | Unfiltered truth, earned voice |

---

## CLI Commands

```bash
memoir new --tone [tone]              # Create session
memoir add "memory"                   # Add memory
memoir compile                        # Generate narrative
memoir list                           # List all sessions
memoir export --format markdown       # Export current
memoir book --output file.md          # Compile book
memoir reset --preserve-tone          # Reset session
memoir stats                          # Statistics
memoir tones                          # List tones
```

---

## Python API

### Initialize
```python
from MEMOIR.core import SessionManager, NarrativeCompiler, TonePreset

manager = SessionManager()
compiler = NarrativeCompiler()
```

### Create Session
```python
session = manager.create_session(TonePreset.JOURNALIST)
```

### Add Memories
```python
manager.add_memory("Memory fragment...")
```

### Compile
```python
narrative = compiler.compile_session(session)
session.set_narrative(narrative)
session.set_title("Chapter Title")
```

### Export
```python
# Single session
export = manager.export_session(session.session_id, format="markdown")

# Complete book
from pathlib import Path
compiler.compile_book(
    sessions=manager.session_history,
    output_path=Path("memoir.md"),
    format="markdown"
)
```

---

## LLM Integration

### Setup
```python
from MEMOIR.core.llm_integration import create_llm_adapter, MemoirLLMIntegration

# Create adapter
adapter = create_llm_adapter(
    provider="openai",  # or "anthropic", "ollama", "mock"
    api_key="your-key",
    model="gpt-4"
)

# Initialize integration
llm = MemoirLLMIntegration(adapter)
```

### Use with Compiler
```python
def llm_callback(prompt):
    return llm.generate_narrative_sync(
        memories=session.raw_memories,
        tone=session.tone,
        tone_prompt=prompt,
        style_rules=[]
    )

narrative = compiler.compile_session(session, llm_callback=llm_callback)
```

---

## Memory Processing

```python
from MEMOIR.core.memory_processor import MemoryProcessor

processor = MemoryProcessor()

# Analyze single memory
fragment = processor.process_memory("Memory text...")
print(fragment.temporal_markers)  # ['2003', 'summer']
print(fragment.locations)          # ['Portland']
print(fragment.characters)         # ['Marcus', 'Sarah']

# Analyze cluster
analysis = processor.analyze_memory_cluster(memories)
structure = processor.suggest_narrative_structure(memories)
```

---

## Session Management

```python
# List sessions
sessions = manager.list_sessions()

# Get session
session = manager.get_session_by_id("session-id")
session = manager.get_session_by_chapter(1)

# Reset
manager.reset_session(preserve_tone=True)

# Statistics
stats = manager.get_stats()
```

---

## Export Formats

| Format | Extension | Use Case |
|--------|-----------|----------|
| JSON | `.json` | Structured data, backups |
| Markdown | `.md` | Reading, publishing |
| Plain Text | `.txt` | Simple format |
| HTML | `.html` | Web viewing (book only) |

---

## Tone Style Rules

### Journalist
- Clean, confident sentences
- Sensory anchors (time, place)
- Precision over sentiment
- Reportage rhythm

### Investigator
- Evidence-based framing
- Tension through pacing
- Repetition for emphasis
- Reveals and realizations

### Spook
- Coded language
- Calm detachment
- Implication over exposition
- Double meanings

### Diplomat
- Layered politeness
- Negotiation rhythm
- Elegant understatement
- Quiet morals

### Authentic
- Plain, earned language
- Dry humor
- Blunt honesty
- Self-possessed truth

---

## Common Patterns

### Basic Workflow
```python
# 1. Create
session = manager.create_session(TonePreset.JOURNALIST)

# 2. Add
manager.add_memory("Memory 1...")
manager.add_memory("Memory 2...")

# 3. Compile
narrative = compiler.compile_session(session)
session.set_narrative(narrative)

# 4. Export
output = manager.export_session(session.session_id, "markdown")
```

### With LLM
```python
adapter = create_llm_adapter("openai", api_key="...")
llm = MemoirLLMIntegration(adapter)

narrative = compiler.compile_session(session, llm_callback)
title = llm.generate_title_sync(narrative, session.tone)
```

### Batch Processing
```python
memories = Path("memories.txt").read_text().split('\n\n')

for memory in memories:
    manager.add_memory(memory)

narrative = compiler.compile_session(session)
```

---

## Configuration

### Environment Variables
```bash
export MEMOIR_STORAGE=/path/to/storage
export LLM_PROVIDER=openai
export LLM_API_KEY=sk-...
export LLM_MODEL=gpt-4
export DEFAULT_TONE=journalist
```

### Custom Storage
```python
from pathlib import Path
manager = SessionManager(storage_path=Path("/custom/path"))
```

---

## Troubleshooting

### Import Error
```bash
export PYTHONPATH="${PYTHONPATH}:S:/Stack Template/Modules"
```

### No Active Session
```python
session = manager.create_session(TonePreset.JOURNALIST)
```

### LLM Timeout
```python
adapter = create_llm_adapter(
    provider="openai",
    timeout=60  # Increase timeout
)
```

---

## File Locations

```
MEMOIR/
├── core/               # Core modules
├── examples/           # Demos
├── README.md          # Full docs
├── API_REFERENCE.md   # API docs
└── INTEGRATION_GUIDE.md  # Integration examples
```

---

## Key Concepts

- **Session** = One chapter
- **Memory** = Raw fragment
- **Narrative** = Compiled story
- **Tone** = Voice/style preset
- **Compilation** = Memories → Narrative

---

## Next Steps

1. Run demo: `python examples/demo.py`
2. Try quickstart: `python examples/quickstart.py`
3. Read [README.md](README.md) for full guide
4. Check [API_REFERENCE.md](API_REFERENCE.md) for details
5. See [INTEGRATION_GUIDE.md](INTEGRATION_GUIDE.md) for examples

---

**Version:** 1.0.0 | **Status:** Production Ready | **Author:** JMAY
