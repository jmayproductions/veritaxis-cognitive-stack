# 🧠 Autonomous Coding Agent - Quick Reference

## Installation

```bash
# The agent is self-contained in this directory
# No installation needed - just import and use
```

## Minimal Example

```python
from autonomous_coding_agent import autonomous_loop

def my_llm(prompt: str) -> str:
    # Your LLM integration here
    import openai
    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

result = autonomous_loop(
    goal="Build a calculator",
    llm_func=my_llm
)
```

## Core Components

| Module | Purpose | Key Functions |
|--------|---------|---------------|
| `agent.py` | Main control loop | `AutonomousAgent`, `autonomous_loop()` |
| `planner.py` | Task planning | `plan_tasks()`, `replan_from_failure()` |
| `coder.py` | Code generation | `write_code()`, `improve_code_quality()` |
| `executor.py` | Run code/tests | `run_code()`, `run_tests()` |
| `evaluator.py` | Judge success | `evaluate()`, `evaluate_tests()` |
| `debugger.py` | Fix errors | `debug_code()`, `analyze_error()` |
| `refactor.py` | Improve quality | `refactor_code()`, `optimize_performance()` |
| `memory.py` | Learning & state | `Memory` class |
| `tools.py` | Safety & utils | `Sandbox`, `CommandFilter`, `ResourceMonitor` |

## Safety Configuration

```python
from autonomous_coding_agent.models import SafetyConfig

config = SafetyConfig(
    max_iterations=50,           # Max cycles
    max_consecutive_failures=3,  # Before giving up
    execution_timeout=30,        # Seconds per run
    max_tokens=1_000_000,       # Token budget
    allowed_commands=["python", "pytest", "pip"]
)
```

## Exit Reasons

- `COMPLETED` - All steps done ✅
- `MAX_ITERATIONS` - Hit iteration limit 🔄
- `ERROR_THRESHOLD` - Too many failures ❌
- `CONFIDENCE_THRESHOLD` - High success rate achieved 🎯
- `SAFETY_VIOLATION` - Safety check failed 🛑
- `HUMAN_APPROVAL` - User interrupted 👤

## File Structure

```
autonomous_coding_agent/
├── agent.py              # Main loop
├── models.py             # Data structures
├── planner.py            # Planning
├── coder.py              # Code generation
├── executor.py           # Execution
├── evaluator.py          # Evaluation
├── debugger.py           # Debugging
├── refactor.py           # Refactoring
├── memory.py             # Memory/learning
├── tools.py              # Safety & tools
├── example.py            # Usage examples
├── test_agent.py         # Tests
├── README.md             # Full documentation
└── workspace/            # Generated code
```

## Common Patterns

### Run with custom config
```python
from autonomous_coding_agent import AutonomousAgent
from autonomous_coding_agent.models import SafetyConfig

safety = SafetyConfig(max_iterations=100)
agent = AutonomousAgent(llm_func, safety_config=safety)
state = agent.run("Your goal here")
```

### Access results
```python
summary = state.get_summary()
print(f"Success: {summary['success_rate']:.1%}")
print(f"Steps: {summary['completed_steps']}/{summary['total_steps']}")
```

### Use memory
```python
memory = agent.memory
fix = memory.recall_similar_error("ImportError")
patterns = memory.get_success_patterns("api")
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Infinite loops | Reduce `max_iterations` |
| Timeouts | Increase `execution_timeout` |
| Permission errors | Check `allowed_paths` |
| Token limit | Reduce `max_tokens` |

## See Also

- [README.md](README.md) - Full documentation
- [example.py](example.py) - Complete examples
- [test_agent.py](test_agent.py) - Test with mock LLM
