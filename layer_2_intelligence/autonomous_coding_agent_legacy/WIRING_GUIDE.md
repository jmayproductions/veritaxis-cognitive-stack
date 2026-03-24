# 🔌 Wiring the Agent to an LLM Backend

## Quick Answer

The autonomous agent needs an **LLM function** that takes a text prompt and returns a response. Here's how to connect it:

```python
from autonomous_coding_agent import AutonomousAgent
from advanced_knowledge_base import integrate_advanced_knowledge

# 1. Create your LLM function (example with OpenAI)
from openai import OpenAI
client = OpenAI(api_key="your-key-here")

def llm_func(prompt: str) -> str:
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

# 2. Wire it to the agent
agent = AutonomousAgent(llm_func=llm_func, workspace_path="./workspace")

# 3. Add 100+ book knowledge base
super_agent = integrate_advanced_knowledge(agent)

# 4. Run it!
super_agent.run("Build a REST API with authentication")
```

---

## 🎯 Supported LLM Backends

| Backend | Setup File | API Key | Install |
|---------|-----------|---------|---------|
| **OpenAI GPT-4** ⭐ | `integration_examples.py` | `OPENAI_API_KEY` | `pip install openai` |
| **Claude 3.5 Sonnet** | `integration_examples.py` | `ANTHROPIC_API_KEY` | `pip install anthropic` |
| **Azure OpenAI** | `integration_examples.py` | `AZURE_OPENAI_API_KEY` | `pip install openai` |
| **Local Ollama** 🆓 | `integration_examples.py` | None | [ollama.ai](https://ollama.ai) |

---

## ⚡ Fastest Setup (3 Steps)

### Option 1: OpenAI (Recommended)

```bash
# Step 1: Install
pip install openai

# Step 2: Set API key (Windows PowerShell)
$env:OPENAI_API_KEY = "sk-your-key-here"

# Step 3: Run
python quickstart.py
```

### Option 2: Claude (Alternative)

```bash
# Step 1: Install
pip install anthropic

# Step 2: Set API key (Windows PowerShell)
$env:ANTHROPIC_API_KEY = "sk-ant-your-key-here"

# Step 3: Run
python quickstart.py
```

### Option 3: Local LLM (Free, No API Key)

```bash
# Step 1: Install Ollama from https://ollama.ai

# Step 2: Pull a model
ollama pull llama3.1

# Step 3: Use in code
from integration_examples import create_agent_with_ollama
agent = create_agent_with_ollama()
agent.run("Create a calculator")
```

---

## 📁 Files Created

- **`integration_examples.py`** - Complete integration examples for all LLM backends
- **`quickstart.py`** - Fastest way to get started (auto-detects your API keys)

---

## 💡 How It Works

The agent requires a simple function interface:

```python
def your_llm_function(prompt: str) -> str:
    # Your LLM call here
    return "LLM response"
```

This function is called during the autonomous loop whenever the agent needs to:
- Plan tasks
- Write code
- Debug errors
- Refactor code
- Make decisions

The **advanced knowledge base** wraps this function to automatically inject expert guidance from 100+ technical books before sending prompts to your LLM.

---

## 🔄 What Happens in the Loop

```
User: agent.run("Build a REST API")
  ↓
Agent: PLAN tasks
  → Calls llm_func("Plan tasks for: Build a REST API")
  → KB enhances prompt with architecture books
  → Returns: ["1. Set up FastAPI", "2. Add routes", ...]
  ↓
Agent: WRITE code
  → Calls llm_func("Write code for: Set up FastAPI")
  → KB enhances with FastAPI Cookbook + Clean Code books
  → Returns: Production-quality code
  ↓
Agent: EXECUTE code
  → Runs in sandbox
  ↓
Agent: EVALUATE results
  → Calls llm_func("Did this work?")
  → Returns: Success/failure analysis
  ↓
Agent: DEBUG if needed
  → Calls llm_func("Fix this error: ...")
  → KB enhances with error handling books
  ↓
Agent: REFACTOR
  → Calls llm_func("Improve this code")
  → KB enhances with clean code books
  ↓
Done! ✅
```

---

## 🎓 Complete Examples

See `integration_examples.py` for:
- OpenAI GPT-4 integration
- Anthropic Claude integration
- Azure OpenAI integration
- Local Ollama integration
- Mock LLM for testing

---

## ❓ FAQ

**Q: Can I use GitHub Copilot directly?**  
A: GitHub Copilot doesn't have a public programmatic API yet. Use OpenAI GPT-4 or Claude instead (same underlying tech).

**Q: Which LLM is best?**  
A: OpenAI GPT-4 or Claude 3.5 Sonnet. Both produce excellent code.

**Q: Can I run it for free?**  
A: Yes! Use Ollama with local models like llama3.1. Slower but free.

**Q: Do I need the knowledge base?**  
A: No, but highly recommended. It adds 100+ technical books and dramatically improves code quality.

**Q: What about rate limits?**  
A: The agent has built-in retry logic and respects API limits. Large tasks may take time.

---

## 🚀 Next Steps

1. **Run quickstart**: `python quickstart.py`
2. **Try a simple task**: `agent.run("Create a JSON parser")`
3. **Try a complex task**: `agent.run("Build a REST API with auth")`
4. **Check workspace**: See generated code in `./agent_workspace`
5. **Review history**: Agent saves memory in `.agent_memory`

---

## 💪 What You Get

✅ Fully autonomous coding loop  
✅ 100+ technical books knowledge base  
✅ Multi-language support (Python, JS, Java, C++)  
✅ Intelligent book selection based on task  
✅ Safety rails and sandboxing  
✅ Learning and memory system  
✅ Automatic debugging and refactoring  
✅ Production-quality code generation  

**Your agent is now a senior engineer with 100+ technical references!** 🎉
