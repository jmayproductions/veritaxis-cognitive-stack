# Decision Narration System

## Overview

The Decision Narration System provides transparent, human-readable explanations for AI decisions. This system reveals **why decisions were made**, **what alternatives existed**, **how confident the system is**, and **what risks were identified**.

**Key Principle**: Narration logic, not UX copy. This is the pure logic layer that generates explanations - presentation is separate.

## Architecture

### Core Components

#### 1. **decision_core.py** (~580 lines)
Core data structures for decision tracking:

- **`DecisionPath`**: The chosen decision with complete reasoning
  - Primary reasoning and decision drivers
  - Reasoning steps (step-by-step logic)
  - Evidence supporting the decision  
  - Confidence scores with uncertainty breakdown
  - Risk flags with mitigation strategies
  - Alternatives considered and rejected
  - Assumptions and constraints

- **`ConfidenceScore`**: Quantified confidence with uncertainty analysis
  - Confidence level (VERY_LOW → VERY_HIGH)
  - Numerical value with bounds
  - Uncertainty breakdown by type:
    - Data uncertainty (noisy/insufficient data)
    - Model uncertainty (AI limitations)
    - Epistemic uncertainty (knowledge gaps)
    - Aleatoric uncertainty (inherent randomness)
    - Ambiguity (multiple valid interpretations)
  - Factors influencing confidence

- **`RiskFlag`**: Identified risks with severity levels
  - Risk categories: Safety, Compliance, Ethical, Accuracy, Bias, Fairness, Privacy, Security
  - Risk levels: CRITICAL → LOW
  - Likelihood and severity scores
  - Mitigation steps (if available)
  - Requires human review flag

- **`Alternative`**: Rejected decision paths
  - Rejection reasons (12 types including: lower confidence, higher risk, compliance violation, insufficient evidence, dominated by better option, etc.)
  - Closeness score (how close the decision was)
  - Pros and cons analysis
  - Initial appeal vs. rejection explanation

- **`DecisionExplainer`**: Orchestration class
  - `begin_decision()`: Start tracking a new decision
  - `add_reasoning_step()`: Log reasoning steps
  - `add_evidence()`: Register supporting evidence
  - `set_confidence()`: Set confidence with uncertainty
  - `add_alternative()`: Add rejected alternatives
  - `add_risk()`: Flag potential risks
  - `finalize_decision()`: Complete the decision with final reasoning

#### 2. **narrator.py** (~450 lines)
Human-readable narration engine:

- **`ExplanationNarrator`**: Natural language generation
  - `narrate_full_decision()`: Complete narrative with 6 sections:
    1. **Decision**: What was decided
    2. **Why This Path**: Primary reasoning and decision drivers
    3. **Confidence & Uncertainty**: How confident and why
    4. **Alternatives Rejected**: What else was considered
    5. **Risk Flags**: What could go wrong
    6. **Assumptions**: What we're assuming is true
  
  - `narrate_brief_summary()`: Executive one-liner format
  - `narrate_comparison()`: Side-by-side chosen vs. rejected
  - Verbosity levels: brief, standard, detailed

- **`StructuredExplainer`**: JSON output for programmatic use
  - `explain_as_json()`: Complete structured explanation
  - `explain_confidence()`: Confidence breakdown
  - `explain_risks()`: Risk analysis
  - `explain_alternatives()`: Rejected options

## Usage Examples

### Basic Classification Decision

```python
from explainability import DecisionExplainer, ConfidenceScore, ConfidenceLevel, UncertaintyType, ExplanationNarrator

# Create explainer
explainer = DecisionExplainer(enable_detailed_tracking=True)

# Begin decision
decision = explainer.begin_decision(
    decision_id="classify_001",
    decision_type="classification",
    context={"input": "user_data"}
)

# Add reasoning
explainer.add_reasoning_step(
    step_id="step_1",
    description="Feature analysis",
    reasoning="Features align with Class A pattern",
    input_state={"features": [0.9, 0.85]},
    output_state={"prediction": "A"}
)

# Set confidence
explainer.set_confidence(ConfidenceScore(
    value=0.87,
    level=ConfidenceLevel.HIGH,
    uncertainties={
        UncertaintyType.DATA: 0.08,
        UncertaintyType.MODEL: 0.05
    },
    explanation="High confidence based on strong feature alignment"
))

# Add alternative
explainer.add_alternative(Alternative(
    alternative_id="alt_001",
    description="Class B",
    rejection_reason=RejectionReason.LOWER_CONFIDENCE,
    rejection_explanation="Feature alignment weaker",
    closeness_score=0.35
))

# Finalize
final = explainer.finalize_decision(
    decision="Class A",
    primary_reasoning="Strong feature alignment indicates Class A",
    decision_drivers=["Feature similarity 95%", "Historical pattern match"]
)

# Generate narrative
narrator = ExplanationNarrator(verbosity="standard")
narrative = narrator.narrate_full_decision(final)
print(narrative)
```

**Output**:
```
=== DECISION ===
Class A

=== WHY THIS PATH WAS CHOSEN ===
Strong feature alignment indicates Class A

Key factors that drove this decision:
1. Feature similarity 95%
2. Historical pattern match

=== CONFIDENCE & UNCERTAINTY ===
Confidence Level: High - Good evidence supports this decision (87.0%)
High confidence based on strong feature alignment

Sources of Uncertainty:
  • Data quality/quantity: 62% of total uncertainty
  • Model uncertainty: 38% of total uncertainty

=== ALTERNATIVES CONSIDERED & REJECTED ===
1 alternative(s) were evaluated but not chosen.

Alternative 1: Class B
Rejected because: Lower confidence than chosen alternative
Explanation: Feature alignment weaker

...
```

### Brief Summary

```python
brief = narrator.narrate_brief_summary(final)
print(brief)
```

**Output**:
```
DECISION: Class A | CONFIDENCE: High - Good evidence supports this decision (87.0%) | KEY REASON: Feature similarity 95% | TOP RISK: None | ALTERNATIVES CONSIDERED: 1
```

### Structured JSON

```python
from explainability import StructuredExplainer
import json

structured = StructuredExplainer.explain_as_json(final)
print(json.dumps(structured, indent=2))
```

**Output**:
```json
{
  "decision": {
    "id": "classify_001",
    "type": "classification",
    "decision": "Class A",
    "timestamp": "2026-01-10T08:09:52.137023"
  },
  "reasoning": {
    "primary": "Strong feature alignment indicates Class A",
    "decision_drivers": [
      "Feature similarity 95%",
      "Historical pattern match"
    ],
    ...
  },
  "confidence": {
    "value": 0.87,
    "level": "HIGH",
    "uncertainty": {
      "total": 0.13,
      "breakdown": {
        "data": 0.08,
        "model": 0.05
      }
    }
  },
  ...
}
```

## Complete Examples

See [examples.py](./examples.py) for three complete scenarios:

1. **Medical Diagnosis** - Critical healthcare decision with time-sensitive risks
2. **Loan Approval** - Financial decision with fairness and compliance considerations
3. **Content Moderation** - Ethical decision balancing free speech vs. safety

## Integration with Existing Explainability Module

This Decision Narration System **complements** the existing explainability components:

- **Existing**: `ReasoningTrace`, `DecisionSummary`, `ConfidenceExplainer`, `SensitivityAnalysis`, `CounterfactualExplainer`, `DisagreementView`, `EscalationReport`, `TrustPolicy`, `DataProvenance`

- **New**: `DecisionCore` (decision tracking), `Narrator` (human narration)

The narration system focuses specifically on **generating transparent explanations** for decisions, while existing components handle trust management, provenance tracking, sensitivity analysis, and counterfactuals.

## Key Features

### ✓ Why Path Was Chosen
- Primary reasoning clearly stated
- Key decision drivers listed
- Reasoning steps logged
- Evidence tracked with relevance/reliability scores

### ✓ What Alternatives Were Rejected
- All alternatives considered
- Rejection reasons categorized (12 types)
- Closeness scores (how close was it?)
- Pros and cons for each alternative

### ✓ Confidence & Uncertainty Language
- 5 confidence levels (VERY_LOW → VERY_HIGH)
- Numerical confidence with bounds
- 5 uncertainty types with breakdowns
- Factors influencing confidence

### ✓ Risk Flags
- 8 risk categories
- 4 severity levels
- Likelihood × Severity scores
- Mitigation steps when available
- Human review flags

### ✓ Human-Readable Summaries
- Full narratives (6 sections)
- Brief executive summaries
- Detailed comparisons
- 3 verbosity levels

### ✓ Narration Logic (Not UX Copy)
- Pure logic layer for explanation generation
- Structured data → Natural language
- JSON output for programmatic use
- Separation of narration from presentation

## Testing

### Quick Test
```bash
python test_decision_narration.py
```

Validates:
- [x] Imports work correctly
- [x] Decision creation and tracking
- [x] Confidence and uncertainty quantification
- [x] Alternative rejection logic
- [x] Risk flagging
- [x] Human-readable narrative generation
- [x] Structured JSON output
- [x] Decision comparisons

### Comprehensive Test Suite
```bash
pytest explainability/test_decision_system.py -v
```

Includes:
- Unit tests for all classes
- Integration tests for complete workflows
- Edge case testing
- Validation of all enums and constants

## Enums & Constants

### ConfidenceLevel
- `VERY_LOW` - Significant doubt exists
- `LOW` - Substantial uncertainty
- `MODERATE` - Fair confidence with notable uncertainty
- `HIGH` - Good evidence supports this
- `VERY_HIGH` - Strong evidence, minimal uncertainty

### UncertaintyType
- `DATA` - Data quality/quantity issues
- `MODEL` - AI model limitations
- `EPISTEMIC` - Knowledge gaps
- `ALEATORIC` - Inherent randomness
- `AMBIGUITY` - Multiple valid interpretations

### RiskLevel
- `CRITICAL` - Immediate severe consequences
- `HIGH` - Significant impact likely
- `MEDIUM` - Moderate consequences possible
- `LOW` - Minor impact only

### RiskCategory
- `SAFETY` - Physical/psychological harm
- `COMPLIANCE` - Regulatory violations
- `ETHICAL` - Moral/fairness concerns
- `ACCURACY` - Correctness doubts
- `BIAS` - Unfair discrimination
- `FAIRNESS` - Equitable treatment
- `PRIVACY` - Data protection
- `SECURITY` - System integrity

### RejectionReason (12 types)
- `LOWER_CONFIDENCE` - Less confident than chosen
- `HIGHER_RISK` - More risky than chosen
- `COMPLIANCE_VIOLATION` - Violates policies
- `INSUFFICIENT_EVIDENCE` - Not enough data
- `CONTRADICTS_CONSTRAINTS` - Breaks requirements
- `DOMINATED_BY_BETTER_OPTION` - Clearly inferior
- `FAILS_EVALUATION_CRITERIA` - Doesn't meet standards
- `EXCEEDS_RESOURCE_LIMITS` - Too expensive/slow
- `INCOMPATIBLE_WITH_CONTEXT` - Doesn't fit situation
- `USER_PREFERENCE_MISMATCH` - User wouldn't want it
- `TOO_AMBIGUOUS` - Unclear outcomes
- `ETHICAL_CONCERNS` - Moral issues

## Files Created

1. **explainability/decision_core.py** (580 lines) - Core data structures
2. **explainability/narrator.py** (450 lines) - Narration engine
3. **explainability/examples.py** (620 lines) - 3 complete integration examples
4. **explainability/test_decision_system.py** (550 lines) - Comprehensive test suite
5. **test_decision_narration.py** (220 lines) - Quick validation test
6. **explainability/DECISION_NARRATION_README.md** (this file)

## System Validation

✅ **All tests passed** - System is fully operational

The Decision Narration System successfully:
- Tracks decision-making processes
- Captures alternatives and rejection reasons
- Quantifies confidence and uncertainty
- Flags risks with mitigation steps
- Generates human-readable explanations
- Produces structured JSON output
- Compares chosen vs rejected options

## JMAY Constitution Compliance

- ✅ **Layered builds**: Core → Narrator → Examples → Tests
- ✅ **No placeholders**: All functions fully implemented
- ✅ **Graceful error handling**: Validation and error messages throughout
- ✅ **Comprehensive logging**: Structured logging in examples
- ✅ **Type safety**: Full type hints on all functions
- ✅ **Production standards**: Dataclasses, enums, validation

## Next Steps (Optional Enhancements)

1. **Visual Narratives**: Generate diagrams showing decision trees
2. **Interactive Exploration**: Web UI for exploring decisions
3. **Narrative Templates**: Domain-specific narrative formats
4. **Multi-Language Support**: Translations for narratives
5. **Audit Trail Integration**: Link to compliance systems
6. **Real-Time Narration**: Stream explanations as decisions unfold

---

**Status**: ✅ Complete and Production-Ready

The Decision Narration System is fully implemented, tested, and integrated with the existing explainability module. It provides transparent, human-readable explanations for AI decisions with confidence quantification, risk flagging, and alternative analysis.
