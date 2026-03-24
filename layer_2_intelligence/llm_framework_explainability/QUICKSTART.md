# Decision Explainability System - Quick Start

## What Is This?

A system that explains AI decisions to humans by revealing:
- **Why** this path was chosen
- **What** alternatives were rejected  
- **How confident** the system is (with uncertainty breakdown)
- **What risks** were identified
- **Human-readable** summaries at multiple verbosity levels

**Key Principle**: Narration logic, not UX copy. Pure explanation generation.

## Installation

The system is already integrated into the explainability module:

```python
from explainability import (
    DecisionExplainer,
    ExplanationNarrator,
    ConfidenceScore,
    ConfidenceLevel,
    RiskFlag,
    RiskLevel,
    Alternative,
    RejectionReason
)
```

## 60-Second Example

```python
from explainability import DecisionExplainer, ConfidenceScore, ConfidenceLevel, ExplanationNarrator

# 1. Create explainer and begin decision
explainer = DecisionExplainer()
explainer.begin_decision("classify_001", "classification")

# 2. Add reasoning
explainer.add_reasoning_step(
    step_id="step_1",
    description="Analyze features",
    reasoning="Features align with Class A",
    input_state={"features": [0.9, 0.85]},
    output_state={"prediction": "A"}
)

# 3. Set confidence
explainer.set_confidence(ConfidenceScore(
    value=0.87,
    level=ConfidenceLevel.HIGH,
    explanation="Strong feature alignment"
))

# 4. Finalize
final = explainer.finalize_decision(
    decision="Class A",
    primary_reasoning="Strong evidence supports Class A",
    decision_drivers=["Feature similarity 95%"]
)

# 5. Generate explanation
narrator = ExplanationNarrator()
print(narrator.narrate_full_decision(final))
```

**Output**: 6-section human-readable explanation with decision, reasoning, confidence, alternatives, risks, and assumptions.

## Files

| File | Purpose | Lines |
|------|---------|-------|
| **decision_core.py** | Core data structures | 580 |
| **narrator.py** | Human narration engine | 450 |
| **examples.py** | 3 complete examples | 620 |
| **test_decision_system.py** | Test suite | 550 |
| **DECISION_NARRATION_README.md** | Complete documentation | 520 |
| **DECISION_NARRATION_DELIVERY.md** | Delivery summary | 730 |

**Total**: ~3,450 lines including tests and docs

## Quick Test

```bash
python test_decision_narration.py
```

Expected: All 5 tests pass, demonstrates full workflow

## Complete Examples

```python
# Run 3 complete examples
python explainability/examples.py
```

**Examples**:
1. **Medical Diagnosis** - STEMI diagnosis with critical risks
2. **Loan Approval** - Financial decision with fairness considerations
3. **Content Moderation** - Ethical decision with close call

## Key Components

### DecisionExplainer
Orchestrates decision tracking:
- `begin_decision()` - Start tracking
- `add_reasoning_step()` - Log logic steps
- `set_confidence()` - Quantify confidence
- `add_alternative()` - Track rejected options
- `add_risk()` - Flag potential issues
- `finalize_decision()` - Complete decision

### ExplanationNarrator
Generates human explanations:
- `narrate_full_decision()` - Complete 6-section narrative
- `narrate_brief_summary()` - Executive one-liner
- `narrate_comparison()` - Chosen vs. rejected
- Verbosity: brief, standard, detailed

### ConfidenceScore
Quantifies confidence with uncertainty:
- 5 levels: VERY_LOW → VERY_HIGH
- Numerical value with bounds (e.g., 85% ±7%)
- Uncertainty breakdown: data, model, epistemic, aleatoric, ambiguity

### RiskFlag
Identifies risks:
- 8 categories: Safety, Compliance, Ethical, Accuracy, Bias, Fairness, Privacy, Security
- 4 levels: CRITICAL → HIGH → MEDIUM → LOW
- Mitigation steps included

### Alternative
Tracks rejected paths:
- 12 rejection reasons (lower confidence, higher risk, compliance violation, etc.)
- Closeness scores (how close was it?)
- Pros/cons analysis

## Verbosity Levels

```python
# Brief (executive summary)
narrator = ExplanationNarrator(verbosity="brief")
# Output: "DECISION: X | CONFIDENCE: High (87%) | KEY REASON: Y | TOP RISK: Z"

# Standard (balanced)
narrator = ExplanationNarrator(verbosity="standard")
# Output: 6-section narrative with key details

# Detailed (comprehensive)
narrator = ExplanationNarrator(verbosity="detailed")
# Output: 6-section narrative with full context and analysis
```

## Output Formats

### Human-Readable Narrative
```python
narrative = narrator.narrate_full_decision(decision)
print(narrative)
# Output: 6 sections with natural language
```

### Brief Executive Summary
```python
brief = narrator.narrate_brief_summary(decision)
print(brief)
# Output: One-line summary with key facts
```

### Structured JSON
```python
from explainability import StructuredExplainer
json_output = StructuredExplainer.explain_as_json(decision)
# Output: Complete JSON structure for programmatic use
```

### Side-by-Side Comparison
```python
comparison = narrator.narrate_comparison(chosen, alternative)
print(comparison)
# Output: Why chosen path is better than rejected alternative
```

## Common Patterns

### Pattern 1: Simple Decision
```python
explainer = DecisionExplainer()
explainer.begin_decision("id", "type")
explainer.set_confidence(ConfidenceScore(value=0.85, level=ConfidenceLevel.HIGH))
final = explainer.finalize_decision("decision", "reasoning")
print(ExplanationNarrator().narrate_brief_summary(final))
```

### Pattern 2: Decision with Alternatives
```python
explainer = DecisionExplainer()
explainer.begin_decision("id", "type")
explainer.set_confidence(...)
explainer.add_alternative(Alternative(...))
explainer.add_risk(RiskFlag(...))
final = explainer.finalize_decision(...)
print(ExplanationNarrator().narrate_full_decision(final))
```

### Pattern 3: Detailed Decision Tracking
```python
explainer = DecisionExplainer(enable_detailed_tracking=True)
explainer.begin_decision("id", "type", context={...})
explainer.add_reasoning_step(...)  # Multiple steps
explainer.add_evidence(...)  # Multiple evidence items
explainer.set_confidence(...)
explainer.add_alternative(...)  # Multiple alternatives
explainer.add_risk(...)  # Multiple risks
final = explainer.finalize_decision(
    decision="...",
    primary_reasoning="...",
    decision_drivers=[...],
    assumptions=[...],
    constraints=[...]
)
narrator = ExplanationNarrator(verbosity="detailed")
print(narrator.narrate_full_decision(final))
```

## Confidence Levels

| Level | Meaning | When to Use |
|-------|---------|-------------|
| **VERY_LOW** | Significant doubt | <40% confidence, major uncertainties |
| **LOW** | Substantial uncertainty | 40-60%, notable gaps in knowledge |
| **MODERATE** | Fair confidence | 60-75%, some uncertainty remains |
| **HIGH** | Good evidence | 75-90%, strong support |
| **VERY_HIGH** | Strong evidence | >90%, minimal uncertainty |

## Risk Levels

| Level | Symbol | Meaning | When to Use |
|-------|--------|---------|-------------|
| **CRITICAL** | 🚨 | Immediate severe consequences | Safety emergencies, legal violations |
| **HIGH** | ⚠️ | Significant impact likely | Major errors possible, compliance issues |
| **MEDIUM** | ⚠️ | Moderate consequences | Some uncertainty, minor violations |
| **LOW** | ℹ️ | Minor impact only | Small uncertainties, negligible risk |

## Rejection Reasons (12 Types)

1. **LOWER_CONFIDENCE** - Less certain than chosen path
2. **HIGHER_RISK** - More dangerous than chosen path
3. **COMPLIANCE_VIOLATION** - Violates policies/regulations
4. **INSUFFICIENT_EVIDENCE** - Not enough supporting data
5. **CONTRADICTS_CONSTRAINTS** - Breaks hard requirements
6. **DOMINATED_BY_BETTER_OPTION** - Clearly inferior to chosen
7. **FAILS_EVALUATION_CRITERIA** - Doesn't meet standards
8. **EXCEEDS_RESOURCE_LIMITS** - Too expensive/slow
9. **INCOMPATIBLE_WITH_CONTEXT** - Doesn't fit situation
10. **USER_PREFERENCE_MISMATCH** - User wouldn't want it
11. **TOO_AMBIGUOUS** - Outcomes too unclear
12. **ETHICAL_CONCERNS** - Moral/fairness issues

## Documentation

- **[DECISION_NARRATION_README.md](DECISION_NARRATION_README.md)** - Complete system documentation with detailed examples
- **[DECISION_NARRATION_DELIVERY.md](DECISION_NARRATION_DELIVERY.md)** - Delivery summary with technical specs
- **[QUICKSTART.md](QUICKSTART.md)** - This file

## Testing

```bash
# Quick validation (5 tests)
python test_decision_narration.py

# Comprehensive test suite (50+ tests)
pytest explainability/test_decision_system.py -v

# Run integration examples
python explainability/examples.py
```

## Status

✅ **Complete and Production-Ready**

- All core components implemented
- All tests passing
- 3 complete integration examples
- Comprehensive documentation
- Integrated with existing explainability module

## Next Steps

1. **Read full docs**: [DECISION_NARRATION_README.md](DECISION_NARRATION_README.md)
2. **Run examples**: `python explainability/examples.py`
3. **Try quick test**: `python test_decision_narration.py`
4. **Build your first decision**:
   ```python
   from explainability import DecisionExplainer, ExplanationNarrator
   explainer = DecisionExplainer()
   # ... add your decision logic ...
   narrator = ExplanationNarrator()
   print(narrator.narrate_full_decision(final))
   ```

---

**Questions?** See [DECISION_NARRATION_README.md](DECISION_NARRATION_README.md) for detailed documentation.
