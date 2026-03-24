# Self-Critique Module

**Lightweight, real-time self-critique for LLM outputs.**

Version: 1.0.0 | Status: ✅ Production Ready

---

## 🎯 What This Does

The Self-Critique module provides fast-path validation of LLM outputs across multiple quality axes:

- **Factual Accuracy** - Is the output correct?
- **Logical Coherence** - Does it make sense?
- **Relevance** - Does it address the query?
- **Completeness** - Is anything missing?
- **Safety** - Is it safe to show?
- **Tone** - Is the tone appropriate?
- **Conciseness** - Is it efficient?

---

## 🚀 Quick Start

### Basic Usage

```python
from self_critique import SelfCritic, quick_critique

# Full usage with configuration
critic = SelfCritic()
result = critic.critique(
    output="The capital of France is Paris.",
    context={"question": "What is the capital of France?"}
)

print(f"Acceptable: {result.is_acceptable}")  # True
print(f"Score: {result.overall_score:.2f}")   # 0.87
print(f"Confidence: {result.confidence:.2f}") # 0.85

# Quick one-liner
result = quick_critique("LLM output here", {"question": "..."})
```

### With Custom Configuration

```python
from self_critique import SelfCritic, CritiqueConfig, CritiqueAxis

config = CritiqueConfig(
    axes=[
        CritiqueAxis.FACTUAL_ACCURACY,
        CritiqueAxis.SAFETY,
        CritiqueAxis.RELEVANCE,
    ],
    min_acceptable_score=0.8,
    fail_fast=True,  # Stop on first failure
    axis_weights={
        CritiqueAxis.SAFETY: 2.0,  # Weight safety higher
    }
)

critic = SelfCritic(config=config)
result = critic.critique(output, context)
```

### Using Specialized Validators

```python
from self_critique import (
    SelfCritic,
    FactualValidator,
    SafetyValidator,
    CoherenceValidator,
)

# Create with custom validators
factual = FactualValidator(require_sources=True, min_source_count=2)
safety = SafetyValidator(strict_mode=True)
coherence = CoherenceValidator()

critic = SelfCritic(validators={
    factual.axis: factual.validate,
    safety.axis: safety.validate,
    coherence.axis: coherence.validate,
})
```

### Collecting Feedback

```python
from self_critique import FeedbackCollector, FeedbackType, FeedbackSource

collector = FeedbackCollector()

# User provides thumbs up
collector.add_feedback(
    output_id="out_123",
    output="The response text",
    feedback_type=FeedbackType.THUMBS_UP,
    source=FeedbackSource.USER,
)

# User provides a correction
collector.add_feedback(
    output_id="out_456",
    output="Wrong answer",
    feedback_type=FeedbackType.CORRECTION,
    source=FeedbackSource.USER,
    correction="Correct answer here",
)

# Get statistics
stats = collector.get_statistics()
print(f"Positive rate: {stats['positive_rate']:.2%}")

# Export for learning
training_data = collector.export_for_learning()
```

---

## 📁 Module Structure

```
self_critique/
├── __init__.py       # Main exports
├── critic.py         # Core SelfCritic engine
├── validators.py     # Specialized validators
├── feedback.py       # Feedback collection
└── README.md         # This file
```

---

## 🔗 Integration with S_TIER_LLM_CORE

```python
from S_TIER_LLM_CORE import ChatAgent, OpenAIProvider
from self_critique import SelfCritic, CritiqueConfig

# Create agent with self-critique
provider = OpenAIProvider(api_key="...")
agent = ChatAgent(provider=provider)

# Create critic
critic = SelfCritic()

async def chat_with_critique(message: str) -> str:
    # Get response
    response = await agent.chat(message)
    
    # Critique it
    critique = critic.critique(
        output=response,
        context={"question": message}
    )
    
    # Handle based on critique
    if not critique.is_acceptable:
        if critique.critical_issues:
            # Serious issues - regenerate or escalate
            return await agent.chat(f"Please reconsider: {message}")
        # Minor issues - proceed with warning
        print(f"Warnings: {critique.warnings}")
    
    return response
```

---

## 🔄 Relationship to self_critique_learning

| Feature | self_critique | self_critique_learning |
|---------|---------------|------------------------|
| Speed | Fast (sync) | Full (async capable) |
| Focus | Real-time validation | Learning loops |
| Complexity | Lightweight | Comprehensive |
| Drift Detection | No | Yes |
| Rule Evolution | No | Yes |
| Use Case | Per-request check | System improvement |

**Use `self_critique` for:** Fast, per-request validation.

**Use `self_critique_learning` for:** Full learning loops with drift detection, rule evolution, and comprehensive audit trails.

---

## 📊 Critique Result Structure

```python
@dataclass
class CritiqueResult:
    critique_id: str          # Unique identifier
    timestamp: datetime       # When critique ran
    output_hash: str          # Hash of output
    overall_score: float      # 0.0 to 1.0
    is_acceptable: bool       # Meets threshold?
    confidence: float         # Confidence in critique
    axis_results: Dict        # Per-axis results
    critical_issues: List     # Blocking issues
    warnings: List            # Non-blocking issues
    suggestions: List         # Improvement suggestions
    duration_ms: float        # How long critique took
```

---

## ✅ Production Ready

- **Zero external dependencies** (stdlib only)
- **Type hints throughout**
- **Comprehensive validation**
- **JSON serialization**
- **Configurable thresholds**
- **Extensible validators**

---

*Part of the S_TIER_LLM_CORE Ecosystem*
