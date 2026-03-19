# Quickstart — Veritaxis Cognitive Stack

Three ways to use the stack. Pick your tier.

---

## Tier 0 — Pure MD (zero install, any LLM)

Paste `STACK.md` as your system prompt in any chat interface.

```
ChatGPT / Claude.ai / Gemini:
  New chat → paste contents of STACK.md → start talking
```

The LLM immediately operates as the Veritaxis cognitive stack — 8-stage pipeline,
12 thinking modes, routing table, confidence calibration. No code. No install.

**Load additional modules on demand:**
```
# Paste any of these into the conversation to activate that capability:
thinking_cards/critical.md     ← critical thinking behavioral spec
thinking_cards/forensic.md     ← forensic / causal chain reasoning
thinking_cards/ethical.md      ← multi-framework ethical analysis
```

---

## Tier 1 — Python + CLI (pip install, all providers)

### Install

```bash
# Clone or download the repo, then:
cd thinking_types

# Core + your LLM provider (install only what you need):
pip install numpy pyyaml                 # core only
pip install anthropic                    # + Claude
pip install openai                       # + GPT
pip install requests                     # + Ollama (local)

# Or everything at once:
pip install -r requirements.txt
```

### Set your API key

```bash
# Copy the example and fill in your key
cp .env.example .env

# Windows
set ANTHROPIC_API_KEY=sk-ant-...

# Linux / Mac
export ANTHROPIC_API_KEY=sk-ant-...
```

### Verify it works (no API key needed)

```bash
py -3.11 smoke_test.py
# Expected: 11 passed, 0 failed
```

### Run your first agent

```bash
# Dry-run — inspect the prompt without spending tokens
py -3.11 agent_runner.py --agent critical_reasoning --input "Coffee prevents cancer — evaluate this claim." --dry-run

# Against Claude
py -3.11 agent_runner.py --agent critical_reasoning --input "..." --provider claude

# Against GPT
py -3.11 agent_runner.py --agent critical_reasoning --input "..." --provider gpt

# Against local Ollama (must have Ollama running: ollama serve)
py -3.11 agent_runner.py --agent critical_reasoning --input "..." --provider ollama
```

### Chain agents (output → input)

```bash
# Route → Reason → Calibrate
py -3.11 agent_runner.py \
  --chain "capability_router,critical_reasoning,confidence_calibration" \
  --input "Is this geopolitical analysis correct: X threatens Y because..." \
  --provider claude
```

### List all 164 agents

```bash
py -3.11 agent_runner.py --list
```

### Change model tier

```bash
# fast (cheap, quick routing tasks)
py -3.11 agent_runner.py --agent capability_router --input "..." --tier fast

# reasoning (deepest analysis, highest cost)
py -3.11 agent_runner.py --agent critical_reasoning --input "..." --tier reasoning
```

### JSON output

```bash
py -3.11 agent_runner.py --agent critical_reasoning --input "..." --json > result.json
```

---

## Tier 2 — MCP Server (Claude Code native integration)

Registers the stack as callable tools inside Claude Code. After setup, Claude can
invoke `veritaxis_run_agent`, `veritaxis_route_query`, etc. directly in any project.

### Install

```bash
pip install mcp anthropic   # or: pip install -r requirements.txt
```

### Register with Claude Code

Add to your Claude Code MCP settings (`~/.claude/settings.json` or project `.claude/settings.json`):

```json
{
  "mcpServers": {
    "veritaxis": {
      "command": "py",
      "args": ["-3.11", "C:/path/to/thinking_types/mcp_server.py"],
      "env": {
        "ANTHROPIC_API_KEY": "sk-ant-...",
        "VERITAXIS_DEFAULT_PROVIDER": "claude",
        "VERITAXIS_DEFAULT_TIER": "standard"
      }
    }
  }
}
```

Replace `C:/path/to/thinking_types/` with your actual path.

### Verify (in Claude Code)

After registering, ask Claude:
```
What tools does veritaxis provide?
```

Or call directly:
```
Use veritaxis_stack_status to check the stack is loaded.
```

### Available MCP tools

| Tool | What it does |
|---|---|
| `veritaxis_run_agent` | Run any of 164 agent specs against LLM |
| `veritaxis_run_chain` | Run a sequence of agents, chaining output→input |
| `veritaxis_route_query` | Get routing recommendations for a query |
| `veritaxis_list_agents` | List/filter agents by category or capability |
| `veritaxis_thinking_card` | Load a thinking mode behavioral spec |
| `veritaxis_apply_thinking` | Apply a thinking mode to content via LLM |
| `veritaxis_stack_status` | Verify stack is loaded and operational |

---

## Provider Reference

| Provider | Key needed | Best for |
|---|---|---|
| `claude` | `ANTHROPIC_API_KEY` | Deepest reasoning, extended thinking |
| `gpt` | `OPENAI_API_KEY` | Fast, cost-effective |
| `ollama` | none (local) | Offline, zero cost, privacy |

### Ollama setup

```bash
# Install: https://ollama.com
ollama pull qwen2.5:14b        # standard tier (recommended)
ollama pull qwen2.5:7b         # fast tier
ollama serve                   # start server on localhost:11434
```

---

## Troubleshooting

**"ModuleNotFoundError: No module named X"**
```bash
pip install anthropic openai requests pyyaml numpy
```

**"Agent not found in registry"**
```bash
py -3.11 agent_runner.py --list   # see all valid agent IDs
```

**"Ollama connection refused"**
```bash
ollama serve   # start the local server first
```

**"smoke_test.py: X failed"**
Read the error message — each check identifies the exact broken component.

**MCP server not appearing in Claude Code**
Restart Claude Code after editing settings. Check the path is absolute and correct.
