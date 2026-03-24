# ITT++ Engine
**If-This-Then-That Plus Plus**  
Production-Grade Conditional Reasoning Engine

## Overview

ITT++ is a deterministic, auditable, composable decision engine for:
- AI agents
- Moderation systems  
- Pricing logic
- Recommendation engines
- Policy enforcement
- Multi-signal inference systems

## Installation

```bash
pip install -e .
```

## Quick Start

```python
from itt_engine import (
    ITTPlusPlus,
    Signal,
    Condition,
    ConditionSet,
    Rule,
    SignalType,
    ConditionOperator,
    PriorityGroup,
)

# Define a rule
rule = Rule(
    id="approve_trusted_user",
    name="Approve Trusted User",
    priority=100,
    priority_group=PriorityGroup.UX,
    condition_set=ConditionSet(
        conditions=[
            Condition(
                signal_name="user.reputation",
                operator=ConditionOperator.GREATER_THAN_OR_EQUAL,
                threshold=0.9,
            )
        ],
        logic="AND"
    ),
    decision_template={
        "type": "allow",
        "action": "approve",
    },
)

# Create engine
engine = ITTPlusPlus(rules=[rule])

# Provide signals
signals = {
    "user.reputation": Signal(
        name="user.reputation",
        value=0.95,
        signal_type=SignalType.NUMBER,
        confidence=1.0,
    )
}

# Evaluate
result = engine.evaluate(signals=signals)
print(result.to_dict())
```

## Examples

See `examples/basic_usage.py` for comprehensive examples:

```bash
python examples/basic_usage.py
```

## Architecture

See [ITT++_CORE_ARCHITECTURE.md](ITT++_CORE_ARCHITECTURE.md) for the complete design specification.

### Key Concepts

- **Signal**: Typed input data with confidence scoring
- **Condition**: Testable assertion about a signal
- **Rule**: Priority-tagged logic unit that proposes decisions
- **Conflict Resolution**: Multiple strategies for handling competing rules
- **Override**: Manual/system/emergency decision forcing
- **Audit Trail**: Complete provenance for all decisions

### Evaluation Lifecycle

1. Signal Extraction (caller provides)
2. Condition Evaluation
3. Rule Activation
4. Conflict Detection
5. Priority + Confidence Stacking
6. Conflict Resolution
7. Override Application
8. Decision Synthesis
9. Output Generation

## Features

✅ **Deterministic** - Same input = same output  
✅ **Auditable** - Full decision provenance  
✅ **Composable** - Boolean logic + priority stacking  
✅ **Conflict-Aware** - Multiple resolution strategies  
✅ **Override-Capable** - Human + system intervention  
✅ **Production-Ready** - Type-safe, tested, documented  

## Testing

```bash
pytest tests/ -v --cov=itt_engine
```

## License

MIT
