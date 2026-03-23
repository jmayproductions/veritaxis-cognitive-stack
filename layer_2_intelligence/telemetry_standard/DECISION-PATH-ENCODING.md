# System Telemetry Standard (STS-001) - Decision Path Encoding System

## Overview

The Decision Path Encoding System provides a structured, human-readable, and machine-parsable format for capturing the complete reasoning chain of any system decision. It supports deterministic logic, probabilistic AI decisions, branching paths, and sensitive data redaction.

## Design Principles

1. **Dual Readability**: Every path must be interpretable by humans AND parsable by machines
2. **Reconstruction Support**: Partial reasoning can be reconstructed from any subset of steps
3. **Privacy-First**: Sensitive data never enters the path; only references and redaction markers
4. **Causality Preservation**: Step ordering reflects actual decision causality
5. **Uncertainty Transparency**: All sources of uncertainty are explicitly captured

## Decision Path Schema

### Root Structure
```json
{
  "decision_path": {
    "path_id": "string",
    "path_version": "string",
    "execution_mode": "deterministic | probabilistic | hybrid",
    "total_steps": "integer",
    "final_confidence": "number (0.0-1.0)",
    "confidence_trajectory": "array of numbers",
    "branches_taken": "integer",
    "branches_available": "integer",
    "redaction_applied": "boolean",
    "steps": "array of Step objects"
  }
}
```

### Complete Schema Definition
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "$id": "https://standards.telemetry.org/sts/001/decision-path-schema",
  "title": "STS-001 Decision Path Schema",
  "type": "object",
  "required": ["path_id", "execution_mode", "steps"],
  "properties": {
    "path_id": {
      "type": "string",
      "pattern": "^dp_[a-zA-Z0-9]{12,32}$",
      "description": "Unique identifier for this decision path instance"
    },
    "path_version": {
      "type": "string",
      "pattern": "^\\d+\\.\\d+\\.\\d+$",
      "default": "1.0.0",
      "description": "Decision path schema version"
    },
    "execution_mode": {
      "type": "string",
      "enum": ["deterministic", "probabilistic", "hybrid"],
      "description": "Primary decision-making paradigm used"
    },
    "total_steps": {
      "type": "integer",
      "minimum": 1,
      "description": "Total number of steps in the path"
    },
    "final_confidence": {
      "type": "number",
      "minimum": 0.0,
      "maximum": 1.0,
      "description": "Final confidence after all steps"
    },
    "confidence_trajectory": {
      "type": "array",
      "items": {"type": "number", "minimum": 0.0, "maximum": 1.0},
      "description": "Confidence value after each step for trend analysis"
    },
    "branches_taken": {
      "type": "integer",
      "minimum": 0,
      "description": "Number of branching decisions made"
    },
    "branches_available": {
      "type": "integer",
      "minimum": 0,
      "description": "Total branches that were available across all decision points"
    },
    "redaction_applied": {
      "type": "boolean",
      "default": false,
      "description": "Whether any sensitive data was redacted"
    },
    "redaction_summary": {
      "type": "object",
      "properties": {
        "redacted_steps": {"type": "integer"},
        "redaction_categories": {
          "type": "array",
          "items": {"type": "string"}
        }
      },
      "description": "Summary of redactions applied"
    },
    "steps": {
      "type": "array",
      "minItems": 1,
      "items": {"$ref": "#/definitions/Step"},
      "description": "Ordered sequence of decision steps"
    }
  },
  "definitions": {
    "Step": {
      "type": "object",
      "required": ["step_id", "step_type", "reasoning"],
      "properties": {
        "step_id": {
          "type": "string",
          "pattern": "^s[0-9]{3}$",
          "description": "Sequential step identifier (s001, s002, etc.)"
        },
        "step_type": {
          "type": "string",
          "enum": [
            "input_analysis",
            "classification",
            "branching",
            "model_invocation",
            "model_switch",
            "rule_evaluation",
            "rule_override",
            "confidence_adjustment",
            "aggregation",
            "validation",
            "output_generation",
            "fallback_trigger",
            "human_escalation",
            "redacted"
          ],
          "description": "Category of decision step"
        },
        "reasoning": {
          "type": "string",
          "maxLength": 500,
          "description": "Human-readable explanation of this step"
        },
        "input_ref": {
          "$ref": "#/definitions/DataReference",
          "description": "Reference to input data for this step"
        },
        "output_ref": {
          "$ref": "#/definitions/DataReference", 
          "description": "Reference to output data from this step"
        },
        "confidence_before": {
          "type": "number",
          "minimum": 0.0,
          "maximum": 1.0,
          "description": "Confidence level entering this step"
        },
        "confidence_after": {
          "type": "number",
          "minimum": 0.0,
          "maximum": 1.0,
          "description": "Confidence level after this step"
        },
        "confidence_delta": {
          "type": "number",
          "minimum": -1.0,
          "maximum": 1.0,
          "description": "Change in confidence (positive = increased, negative = decreased)"
        },
        "confidence_factors": {
          "type": "array",
          "items": {"$ref": "#/definitions/ConfidenceFactor"},
          "description": "Factors that influenced confidence change"
        },
        "uncertainty": {
          "$ref": "#/definitions/Uncertainty",
          "description": "Explicit uncertainty and ambiguity markers"
        },
        "branching": {
          "$ref": "#/definitions/BranchingInfo",
          "description": "Information about branching decisions"
        },
        "model_info": {
          "$ref": "#/definitions/ModelInfo",
          "description": "Information about model invocation or switching"
        },
        "rule_info": {
          "$ref": "#/definitions/RuleInfo",
          "description": "Information about rule evaluation or override"
        },
        "parent_step": {
          "type": "string",
          "pattern": "^s[0-9]{3}$",
          "description": "ID of parent step (for branched paths)"
        },
        "child_steps": {
          "type": "array",
          "items": {"type": "string", "pattern": "^s[0-9]{3}$"},
          "description": "IDs of child steps (for parallel branches)"
        },
        "duration_ms": {
          "type": "number",
          "minimum": 0,
          "description": "Time spent on this step in milliseconds"
        },
        "redacted": {
          "type": "boolean",
          "default": false,
          "description": "Whether this step contains redacted information"
        },
        "redaction_reason": {
          "type": "string",
          "enum": ["pii", "phi", "financial", "security", "proprietary", "legal"],
          "description": "Category of redaction applied"
        }
      }
    },
    "DataReference": {
      "type": "object",
      "required": ["ref_type"],
      "properties": {
        "ref_type": {
          "type": "string",
          "enum": ["inline", "hash", "pointer", "redacted", "omitted"],
          "description": "Type of data reference"
        },
        "ref_id": {
          "type": "string",
          "description": "Identifier for retrieving referenced data"
        },
        "data_hash": {
          "type": "string",
          "pattern": "^sha256:[a-f0-9]{64}$",
          "description": "SHA-256 hash of the original data for verification"
        },
        "data_type": {
          "type": "string",
          "description": "MIME type or semantic type of the data"
        },
        "data_size": {
          "type": "integer",
          "minimum": 0,
          "description": "Size of original data in bytes"
        },
        "inline_value": {
          "description": "Actual value if ref_type is 'inline' and data is non-sensitive"
        },
        "summary": {
          "type": "string",
          "maxLength": 200,
          "description": "Human-readable summary when full data is not included"
        }
      }
    },
    "ConfidenceFactor": {
      "type": "object",
      "required": ["factor_type", "impact"],
      "properties": {
        "factor_type": {
          "type": "string",
          "enum": [
            "model_score",
            "rule_match",
            "data_quality",
            "historical_accuracy",
            "ensemble_agreement",
            "uncertainty_reduction",
            "ambiguity_detection",
            "validation_result",
            "human_feedback",
            "external_signal"
          ],
          "description": "Type of factor influencing confidence"
        },
        "factor_name": {
          "type": "string",
          "description": "Specific name of the factor"
        },
        "impact": {
          "type": "number",
          "minimum": -1.0,
          "maximum": 1.0,
          "description": "Impact on confidence (-1.0 to +1.0)"
        },
        "weight": {
          "type": "number",
          "minimum": 0.0,
          "maximum": 1.0,
          "description": "Weight of this factor in overall confidence calculation"
        },
        "raw_value": {
          "description": "Raw value from the factor source"
        }
      }
    },
    "Uncertainty": {
      "type": "object",
      "properties": {
        "uncertainty_type": {
          "type": "string",
          "enum": [
            "aleatoric",
            "epistemic", 
            "model_uncertainty",
            "data_uncertainty",
            "ambiguity",
            "out_of_distribution"
          ],
          "description": "Classification of uncertainty type"
        },
        "uncertainty_score": {
          "type": "number",
          "minimum": 0.0,
          "maximum": 1.0,
          "description": "Quantified uncertainty level (0 = certain, 1 = completely uncertain)"
        },
        "ambiguity_markers": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "marker_type": {
                "type": "string",
                "enum": ["multiple_interpretations", "insufficient_data", "conflicting_signals", "novel_input", "edge_case"]
              },
              "description": {"type": "string"},
              "severity": {
                "type": "string", 
                "enum": ["low", "medium", "high"]
              }
            }
          },
          "description": "Specific ambiguity indicators detected"
        },
        "alternatives_considered": {
          "type": "integer",
          "minimum": 0,
          "description": "Number of alternatives that were seriously considered"
        },
        "margin_of_victory": {
          "type": "number",
          "minimum": 0.0,
          "maximum": 1.0,
          "description": "Difference between chosen option and next best alternative"
        },
        "entropy": {
          "type": "number",
          "minimum": 0.0,
          "description": "Shannon entropy of the decision distribution"
        }
      }
    },
    "BranchingInfo": {
      "type": "object",
      "required": ["branch_type", "branches_available"],
      "properties": {
        "branch_type": {
          "type": "string",
          "enum": ["conditional", "probabilistic", "parallel", "fallback"],
          "description": "Type of branching decision"
        },
        "branches_available": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "branch_id": {"type": "string"},
              "branch_name": {"type": "string"},
              "probability": {"type": "number", "minimum": 0.0, "maximum": 1.0},
              "condition": {"type": "string"},
              "selected": {"type": "boolean"}
            }
          },
          "description": "All branches that were available at this decision point"
        },
        "selection_reasoning": {
          "type": "string",
          "description": "Why the selected branch was chosen"
        },
        "selection_method": {
          "type": "string",
          "enum": ["highest_probability", "rule_match", "threshold", "random_sample", "ensemble_vote"],
          "description": "Method used to select the branch"
        }
      }
    },
    "ModelInfo": {
      "type": "object",
      "properties": {
        "model_id": {
          "type": "string",
          "description": "Identifier of the model used"
        },
        "model_version": {
          "type": "string",
          "description": "Version of the model"
        },
        "model_type": {
          "type": "string",
          "enum": ["llm", "classifier", "regressor", "embedding", "ensemble", "rule_engine"],
          "description": "Category of model"
        },
        "invocation_type": {
          "type": "string",
          "enum": ["primary", "fallback", "ensemble_member", "verification"],
          "description": "Role of this model invocation"
        },
        "switch_reason": {
          "type": "string",
          "description": "Reason for switching models (if applicable)"
        },
        "previous_model": {
          "type": "string",
          "description": "Model that was switched from (if applicable)"
        },
        "model_confidence": {
          "type": "number",
          "minimum": 0.0,
          "maximum": 1.0,
          "description": "Confidence score from the model itself"
        },
        "token_usage": {
          "type": "object",
          "properties": {
            "input_tokens": {"type": "integer"},
            "output_tokens": {"type": "integer"},
            "total_tokens": {"type": "integer"}
          },
          "description": "Token usage for LLM invocations"
        }
      }
    },
    "RuleInfo": {
      "type": "object",
      "properties": {
        "rule_id": {
          "type": "string",
          "description": "Identifier of the rule evaluated"
        },
        "rule_name": {
          "type": "string",
          "description": "Human-readable rule name"
        },
        "rule_version": {
          "type": "string",
          "description": "Version of the rule definition"
        },
        "rule_type": {
          "type": "string",
          "enum": ["business_rule", "validation_rule", "security_rule", "compliance_rule", "threshold_rule"],
          "description": "Category of rule"
        },
        "evaluation_result": {
          "type": "string",
          "enum": ["pass", "fail", "partial", "not_applicable"],
          "description": "Result of rule evaluation"
        },
        "override_applied": {
          "type": "boolean",
          "description": "Whether an override was applied to this rule"
        },
        "override_source": {
          "type": "string",
          "enum": ["human", "admin", "emergency", "policy", "model"],
          "description": "Source of the override"
        },
        "override_reason": {
          "type": "string",
          "description": "Explanation for why override was applied"
        },
        "override_authorization": {
          "type": "string",
          "description": "Reference to authorization for the override"
        }
      }
    }
  }
}
```

## Step Format Specification

### Step Identification
| Field | Format | Description |
|-------|--------|-------------|
| `step_id` | `s001`, `s002`, ... | Sequential, zero-padded 3-digit identifier |
| `parent_step` | `s001` or null | Links to parent for branched paths |
| `child_steps` | `["s003", "s004"]` | Links to children for parallel branches |

### Step Types

#### Core Step Types
| Type | Usage | Example |
|------|-------|---------|
| `input_analysis` | Initial input processing | "Parse user query, extract intent signals" |
| `classification` | Categorizing data | "Classify as 'technical_support' with 87% probability" |
| `branching` | Path selection | "Select tool_call branch over clarification branch" |
| `model_invocation` | Calling ML model | "Invoke GPT-4 for response generation" |
| `model_switch` | Changing models | "Switch from GPT-4 to GPT-3.5 due to timeout" |
| `rule_evaluation` | Checking rules | "Evaluate rate_limit rule: 45/100 requests used" |
| `rule_override` | Overriding rules | "Admin override: bypass rate limit for VIP" |
| `confidence_adjustment` | Explicit confidence change | "Reduce confidence due to ambiguous input" |
| `aggregation` | Combining signals | "Aggregate 3 model outputs via weighted voting" |
| `validation` | Verifying constraints | "Validate output format matches JSON schema" |
| `output_generation` | Creating output | "Generate final response from template" |
| `fallback_trigger` | Activating fallback | "Primary model failed, activating fallback" |
| `human_escalation` | Escalating to human | "Confidence below threshold, requesting human review" |
| `redacted` | Sensitive step hidden | "Step details redacted for privacy" |

### Data References

#### Reference Types
| Type | When to Use | Contains |
|------|-------------|----------|
| `inline` | Small, non-sensitive data | Actual value in `inline_value` |
| `hash` | Verification without exposure | SHA-256 hash in `data_hash` |
| `pointer` | Large data stored elsewhere | Reference ID in `ref_id` |
| `redacted` | Sensitive data removed | Redaction reason only |
| `omitted` | Not relevant to include | Optional summary |

### Confidence Delta Calculation

```
confidence_delta = confidence_after - confidence_before
```

**Interpretation**:
- `+0.1 to +0.3`: Minor positive reinforcement
- `+0.3 to +0.6`: Significant confidence boost
- `+0.6 to +1.0`: Strong confirmation
- `-0.1 to -0.3`: Minor doubt introduced
- `-0.3 to -0.6`: Significant confidence reduction
- `-0.6 to -1.0`: Major uncertainty detected

## Uncertainty and Ambiguity Logging

### Uncertainty Types

#### Aleatoric Uncertainty (Inherent Randomness)
```json
{
  "uncertainty": {
    "uncertainty_type": "aleatoric",
    "uncertainty_score": 0.35,
    "ambiguity_markers": [
      {
        "marker_type": "insufficient_data",
        "description": "User query is inherently vague",
        "severity": "medium"
      }
    ]
  }
}
```

#### Epistemic Uncertainty (Knowledge Gaps)
```json
{
  "uncertainty": {
    "uncertainty_type": "epistemic",
    "uncertainty_score": 0.52,
    "ambiguity_markers": [
      {
        "marker_type": "novel_input",
        "description": "Query contains terminology not in training data",
        "severity": "high"
      }
    ]
  }
}
```

#### Model Uncertainty (Model Limitations)
```json
{
  "uncertainty": {
    "uncertainty_type": "model_uncertainty",
    "uncertainty_score": 0.28,
    "alternatives_considered": 3,
    "margin_of_victory": 0.12,
    "entropy": 1.45
  }
}
```

### Ambiguity Markers

| Marker Type | Description | Typical Response |
|-------------|-------------|------------------|
| `multiple_interpretations` | Input has several valid meanings | Request clarification or hedge |
| `insufficient_data` | Not enough information to decide | Request more data or use defaults |
| `conflicting_signals` | Different sources disagree | Use ensemble or escalate |
| `novel_input` | Input unlike training data | Lower confidence, flag for review |
| `edge_case` | Near decision boundary | Extra validation, human check |

### Quantifying Ambiguity

**Margin of Victory**: Difference between top choice and second choice
```json
{
  "branching": {
    "branches_available": [
      {"branch_name": "tool_use", "probability": 0.62, "selected": true},
      {"branch_name": "direct_answer", "probability": 0.50, "selected": false}
    ]
  },
  "uncertainty": {
    "margin_of_victory": 0.12,
    "entropy": 0.94
  }
}
```

**Entropy**: Shannon entropy for multi-way decisions
- Low entropy (< 0.5): Clear preference
- Medium entropy (0.5-1.5): Some ambiguity
- High entropy (> 1.5): High ambiguity

## Redaction Strategy

### Redaction Categories

| Category | Code | Applies To |
|----------|------|------------|
| Personal Identifiable Information | `pii` | Names, emails, addresses, SSN |
| Protected Health Information | `phi` | Medical records, diagnoses |
| Financial Information | `financial` | Credit cards, bank accounts |
| Security Information | `security` | Passwords, API keys, tokens |
| Proprietary Information | `proprietary` | Trade secrets, algorithms |
| Legal Information | `legal` | Privileged communications |

### Redaction Levels

#### Level 1: Reference Redaction
Replace sensitive data with hash references:
```json
{
  "input_ref": {
    "ref_type": "hash",
    "data_hash": "sha256:a4b2c8d9e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8",
    "data_type": "user_query",
    "summary": "User request regarding account [REDACTED]"
  }
}
```

#### Level 2: Step Summarization
Replace detailed step with summary:
```json
{
  "step_id": "s003",
  "step_type": "redacted",
  "reasoning": "[REDACTED: PII processing step - user identity verification]",
  "redacted": true,
  "redaction_reason": "pii",
  "confidence_before": 0.85,
  "confidence_after": 0.92,
  "confidence_delta": 0.07
}
```

#### Level 3: Full Step Omission
Remove step entirely, preserve chain:
```json
{
  "step_id": "s003",
  "step_type": "redacted",
  "reasoning": "[STEP OMITTED: Contains protected health information]",
  "redacted": true,
  "redaction_reason": "phi",
  "parent_step": "s002",
  "child_steps": ["s004"]
}
```

### Redaction Rules

1. **Preserve Causality**: Always maintain `parent_step` and `child_steps` links
2. **Preserve Confidence**: Keep `confidence_before`, `confidence_after`, `confidence_delta`
3. **Preserve Timing**: Keep `duration_ms` for performance analysis
4. **Mark Clearly**: Always set `redacted: true` and `redaction_reason`
5. **Summarize Safely**: Provide non-sensitive summary when possible

### Redaction Validation

Before emission, validate:
- [ ] No raw PII in any `reasoning` field
- [ ] No sensitive data in `inline_value` fields
- [ ] All redacted steps have `redaction_reason`
- [ ] Causality chain is preserved
- [ ] Confidence trajectory is complete

## Reconstruction Guidelines

### Partial Reconstruction Support

Decision paths support reconstruction at multiple levels:

#### Level 1: Outcome Only
```json
{
  "final_confidence": 0.87,
  "execution_mode": "hybrid",
  "branches_taken": 2,
  "total_steps": 7
}
```

#### Level 2: Confidence Trajectory
```json
{
  "confidence_trajectory": [1.0, 0.92, 0.78, 0.82, 0.85, 0.87, 0.87],
  "steps": [
    {"step_id": "s001", "step_type": "input_analysis", "confidence_delta": -0.08},
    {"step_id": "s002", "step_type": "classification", "confidence_delta": -0.14}
  ]
}
```

#### Level 3: Full Path with Redactions
Complete path with sensitive steps redacted but structure preserved.

#### Level 4: Full Path (Internal Only)
Complete path with all details for authorized debugging.

### Reconstruction Queries

**"Why did confidence drop at step 3?"**
```json
{
  "step_id": "s003",
  "step_type": "model_invocation",
  "confidence_delta": -0.14,
  "confidence_factors": [
    {"factor_type": "model_score", "impact": -0.08},
    {"factor_type": "ambiguity_detection", "impact": -0.06}
  ],
  "uncertainty": {
    "uncertainty_type": "model_uncertainty",
    "ambiguity_markers": [
      {"marker_type": "multiple_interpretations", "severity": "medium"}
    ]
  }
}
```

**"What alternatives were considered?"**
```json
{
  "step_id": "s004",
  "step_type": "branching",
  "branching": {
    "branches_available": [
      {"branch_name": "tool_use", "probability": 0.62, "selected": true},
      {"branch_name": "direct_answer", "probability": 0.50, "selected": false},
      {"branch_name": "clarification", "probability": 0.38, "selected": false}
    ],
    "selection_reasoning": "Tool use selected due to explicit data request in query"
  }
}
```