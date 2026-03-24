# 🧠 Autonomous Python Coding Agent

**A self-directed coding agent that operates in continuous cycles:**

```
GOAL → PLAN → WRITE → EXECUTE → EVALUATE → DEBUG → REFACTOR → DECIDE
```

This is software engineering as a control system.

---

## 🎯 What This Is

An **AutoGPT-class** autonomous coding agent that:

- **Plans** development tasks from high-level goals
- **Writes** production-quality Python code
- **Executes** code and runs tests
- **Evaluates** if tasks succeeded
- **Debugs** failures automatically
- **Refactors** code for quality
- **Learns** from mistakes and patterns
- **Operates safely** with comprehensive guardrails

**Think:** Devin + AutoGPT + Copilot, but owned by you.

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install openai  # or anthropic, or your LLM provider
```

### 2. Basic Usage

```python
from autonomous_coding_agent import autonomous_loop

def my_llm_function(prompt: str) -> str:
    """Your LLM interface - OpenAI, Anthropic, local model, etc."""
    import openai
    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

# Run the autonomous loop
result = autonomous_loop(
    goal="Build a REST API for a todo list with FastAPI",
    llm_func=my_llm_function,
    workspace_path="./my_project"
)

print(f"Success Rate: {result.success_rate:.1%}")
print(f"Completed: {result.step_index}/{len(result.plan)} steps")
```

### 3. Advanced Usage

```python
from autonomous_coding_agent import AutonomousAgent
from autonomous_coding_agent.models import SafetyConfig

# Custom safety configuration
safety = SafetyConfig(
    max_iterations=100,
    max_consecutive_failures=5,
    execution_timeout=60,
    max_tokens=2_000_000
)

# Create agent
agent = AutonomousAgent(
    llm_func=my_llm_function,
    workspace_path="./workspace",
    safety_config=safety,
    verbose=True
)

# Run
state = agent.run("Create a chess game with AI opponent")

# Get detailed results
summary = state.get_summary()
print(f"Iterations: {summary['total_iterations']}")
print(f"Duration: {summary['duration_seconds']:.1f}s")
```

---

## 📁 Project Structure

```
autonomous_coding_agent/
├── __init__.py          # Package exports
├── agent.py             # 🔁 Main autonomous loop
├── models.py            # Data models and state
├── planner.py           # 🗺️  Task planning
├── coder.py             # ✍️  Code generation
├── executor.py          # ▶️  Code execution
├── evaluator.py         # 🔍 Success evaluation
├── debugger.py          # 🐛 Error fixing
├── refactor.py          # 🧹 Code quality
├── memory.py            # 🧠 State & learning
├── tools.py             # 🔐 Safety & utilities
└── workspace/           # Generated code lives here
```

---

## 🔁 The Control Loop

The agent operates in **autonomous cycles**:

```python
while not done:
    # 1. PLAN
    step = plan[current_index]
    
    # 2. WRITE CODE
    code = generate_code(step, context)
    workspace.write(code)
    
    # 3. EXECUTE
    result = run_code(timeout=30)
    
    # 4. EVALUATE
    success = evaluate(step, result)
    
    if success:
        # 5. REFACTOR
        code = refactor(code)
        workspace.write(code)
        current_index += 1
    else:
        # 6. DEBUG
        fixed = debug(code, error)
        workspace.write(fixed)
    
    # 7. DECIDE
    if should_stop():
        done = True
```

---

## 🔐 Safety Features (Non-Optional)

### File System Sandboxing

```python
from autonomous_coding_agent.tools import Sandbox

sandbox = Sandbox(
    workspace_root="./workspace",
    allowed_paths=["./workspace", "./temp"]
)

# Only writes to allowed paths
sandbox.safe_write("code.py", "print('hello')")  # ✅ OK
sandbox.safe_write("/etc/passwd", "...")         # ❌ Raises SafetyViolation
```

### Command Filtering

```python
from autonomous_coding_agent.tools import CommandFilter

filter = CommandFilter(allowed_commands=[
    "python", "pytest", "pip", "git"
])

filter.validate_command(["python", "main.py"])  # ✅ OK
filter.validate_command(["rm", "-rf", "/"])     # ❌ Raises SafetyViolation
```

### Resource Limits

```python
from autonomous_coding_agent.tools import ResourceMonitor

monitor = ResourceMonitor(
    max_iterations=50,
    max_tokens=1_000_000,
    max_time_seconds=3600  # 1 hour
)

monitor.start()
monitor.check_all(tokens_used=1500)  # Raises if limits exceeded
```

### Execution Timeouts

```python
from autonomous_coding_agent.executor import run_code

result = run_code(
    entry_point="main.py",
    timeout=30  # 30 seconds max
)

if result.timed_out:
    print("Execution timed out safely")
```

---

## 🎯 Exit Conditions

The agent **stops automatically** when:

1. ✅ **All steps completed** - Goal achieved
2. 🔄 **Max iterations reached** - Prevents infinite loops
3. ❌ **Too many consecutive failures** - Needs human intervention
4. 💰 **Token budget exhausted** - Cost control
5. 🎯 **Confidence threshold met** - High success rate achieved
6. 👤 **Human approval requested** - User interrupt

```python
# Check exit conditions
should_stop, reason = state.should_stop()

if should_stop:
    print(f"Stopped: {reason.value}")
```

---

## 🧠 Learning & Memory

The agent **remembers**:

- ✅ **Successful patterns** - Reuses working code
- ❌ **Error patterns** - Avoids repeating mistakes
- 🔧 **Fixes** - Recalls solutions to similar errors
- 📊 **Statistics** - Tracks success rates by task type

```python
from autonomous_coding_agent.memory import Memory

memory = Memory("./workspace/.agent_memory")

# Remember a successful fix
memory.remember_fix(
    error="ImportError: No module named 'requests'",
    fix="pip install requests"
)

# Recall similar error
fix = memory.recall_similar_error("ImportError: No module named 'pandas'")
# Returns remembered fix for similar import errors

# Get execution summary
summary = memory.get_execution_summary()
print(f"Learned {summary['learned_fixes']} fixes")
```

---

## 📊 Monitoring & Observability

### Execution Summary

```python
state = agent.run(goal)
summary = state.get_summary()

{
    "goal": "Build a REST API...",
    "total_steps": 8,
    "completed_steps": 8,
    "success_rate": 0.875,  # 87.5%
    "total_iterations": 15,
    "duration_seconds": 142.3,
    "exit_reason": "completed",
    "history": [
        {
            "step": "Create FastAPI app structure",
            "status": "success",
            "attempts": 1,
            "duration": 8.5
        },
        # ...
    ]
}
```

### Step-by-Step Progress

```python
agent = AutonomousAgent(llm_func, verbose=True)
state = agent.run(goal)

# Output:
# 🎯 GOAL: Build a REST API for a todo list
# 📋 Planning tasks...
# ✓ Created 8 steps
#
# ======================================================================
# 🔄 ITERATION 1 | STEP 1/8
# ======================================================================
# 📝 Task: Set up FastAPI project structure
# 🔨 Attempt 1/3
#   ✏️  Writing code...
#   📄 Writing main.py
#   ▶️  Executing code...
#   📤 Output: FastAPI initialized
#   🔍 Evaluating...
#   ✅ SUCCESS: Project structure created correctly
#   🧹 Refactoring...
```

---

## 🛠️ Advanced Features

### Custom Planning

```python
from autonomous_coding_agent.planner import plan_tasks

plan = plan_tasks(
    goal="Build a chess engine",
    llm_func=my_llm
)

for i, step in enumerate(plan, 1):
    print(f"{i}. {step}")

# Output:
# 1. Set up project structure with chess board representation
# 2. Implement piece movement rules
# 3. Add move validation logic
# 4. Implement check/checkmate detection
# 5. Add AI opponent using minimax algorithm
# 6. Create game loop and UI
# 7. Write comprehensive tests
# 8. Optimize performance
```

### Code Quality Tools

```python
from autonomous_coding_agent.refactor import (
    refactor_code,
    optimize_performance,
    make_pythonic,
    add_type_hints
)

# Refactor for readability
code = refactor_code(messy_code, llm_func, focus="readability")

# Optimize performance
code = optimize_performance(slow_code, llm_func)

# Make more Pythonic
code = make_pythonic(code, llm_func)

# Add type hints
code = add_type_hints(code, llm_func)
```

### Testing Integration

```python
from autonomous_coding_agent.executor import run_tests
from autonomous_coding_agent.evaluator import evaluate_tests

# Run pytest
result = run_tests(
    workspace_path="./workspace",
    test_pattern="test_*.py"
)

# Evaluate results
success, explanation, metrics = evaluate_tests(
    result,
    min_pass_rate=0.95  # Require 95% pass rate
)

print(f"Passed: {metrics['passed']}/{metrics['total']}")
print(f"Pass Rate: {metrics['pass_rate']:.1%}")
```

### Debugging Support

```python
from autonomous_coding_agent.debugger import (
    debug_code,
    analyze_error,
    suggest_fixes,
    add_error_handling
)

# Auto-debug failing code
fixed = debug_code(
    step="Parse JSON data",
    error="JSONDecodeError: Expecting value",
    code=failing_code,
    llm_func=my_llm
)

# Analyze error in detail
analysis = analyze_error(error_msg, my_llm)
print(f"Root Cause: {analysis['root_cause']}")
print(f"Severity: {analysis['severity']}")
print(f"Fix Strategy: {analysis['fix_strategy']}")

# Get multiple fix suggestions
fixes = suggest_fixes(code, error, my_llm, num_suggestions=3)
for i, fix in enumerate(fixes, 1):
    print(f"\nOption {i}: {fix['description']}")
    print(f"Pros: {fix['pros']}")
    print(f"Cons: {fix['cons']}")
```

---

## 🎓 Example: Complete Workflow

```python
from autonomous_coding_agent import AutonomousAgent
from autonomous_coding_agent.models import SafetyConfig

# Configure LLM
def llm(prompt: str) -> str:
    import anthropic
    client = anthropic.Anthropic()
    message = client.messages.create(
        model="claude-sonnet-4",
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}]
    )
    return message.content[0].text

# Safety configuration
safety = SafetyConfig(
    max_iterations=75,
    execution_timeout=45,
    allowed_commands=["python", "pytest", "pip", "git"]
)

# Create agent
agent = AutonomousAgent(
    llm_func=llm,
    workspace_path="./my_project",
    safety_config=safety,
    verbose=True
)

# Run autonomous development
goal = """
Create a command-line todo application with:
- Add, remove, list tasks
- Mark tasks as complete
- Save to JSON file
- Full test coverage
- Clean, documented code
"""

state = agent.run(goal)

# Results
print(f"\n{'='*70}")
print(f"✅ Project completed!")
print(f"Success Rate: {state.success_rate:.1%}")
print(f"Steps: {state.step_index}/{len(state.plan)}")
print(f"Iterations: {state.iteration_count}")
print(f"Time: {(state.end_time - state.start_time).total_seconds():.1f}s")
print(f"{'='*70}")
```

---

## 🔧 Configuration

### SafetyConfig Options

```python
from autonomous_coding_agent.models import SafetyConfig

config = SafetyConfig(
    # Iteration limits
    max_iterations=50,              # Max total cycles
    max_consecutive_failures=3,      # Max failures before stopping
    
    # Execution
    execution_timeout=30,            # Seconds per execution
    
    # Resources
    max_tokens=1_000_000,            # Token budget
    max_file_size_mb=10,             # Max file size
    max_workspace_size_mb=100,       # Max workspace size
    
    # Security
    workspace_root="./workspace",
    allowed_paths=["./workspace"],
    allowed_commands=["python", "pytest", "pip"]
)
```

---

## 📈 Performance Tips

1. **Use streaming LLMs** for faster responses
2. **Cache common patterns** in memory
3. **Start with smaller goals** to validate setup
4. **Use specific goals** for better planning
5. **Monitor token usage** to control costs

---

## 🐛 Troubleshooting

### Agent loops forever

- Reduce `max_iterations` in SafetyConfig
- Make goal more specific
- Check if tasks are actually completable

### Code execution fails

- Verify Python environment
- Check `allowed_commands` includes necessary tools
- Increase `execution_timeout`

### Out of tokens

- Reduce `max_tokens` budget
- Use cheaper LLM for planning/refactoring
- Enable memory to reuse solutions

### Permission errors

- Verify `workspace_root` is writable
- Check `allowed_paths` configuration
- Run with appropriate permissions

---

## 🎯 What You Now Have

This is:

- ✅ **AutoGPT-class logic** - Autonomous goal pursuit
- ✅ **Devin-style execution** - Real code development
- ✅ **Copilot-level quality** - Production-ready code
- ✅ **CI/CD-ready structure** - Professional organization
- ✅ **Comprehensive safety** - Production-safe guardrails

**But owned by you.**

---

## 📜 License

See LICENSE file for details.

---

## 🙏 Credits

Inspired by: AutoGPT, Devin, GitHub Copilot, and the autonomous agent community.

Built with: Python 3.11+, modern AI safety practices, and control systems theory.

---

**Now go build something autonomous.** 🚀
