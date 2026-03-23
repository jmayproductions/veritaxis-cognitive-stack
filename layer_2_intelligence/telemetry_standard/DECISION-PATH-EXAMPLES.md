# STS-001 Decision Path Examples

## Example 1: LLM Choosing Between Two Tools

### Scenario
An AI assistant receives a user query that could be answered either by:
- **Tool A**: Database query tool (for factual data retrieval)
- **Tool B**: Calculator tool (for mathematical computation)

The LLM must decide which tool to invoke based on query analysis.

### Complete Decision Path
```json
{
  "decision_path": {
    "path_id": "dp_llm_tool_choice_7a8b9c",
    "path_version": "1.0.0",
    "execution_mode": "probabilistic",
    "total_steps": 6,
    "final_confidence": 0.84,
    "confidence_trajectory": [1.0, 0.88, 0.72, 0.78, 0.84, 0.84],
    "branches_taken": 1,
    "branches_available": 3,
    "redaction_applied": true,
    "redaction_summary": {
      "redacted_steps": 1,
      "redaction_categories": ["pii"]
    },
    "steps": [
      {
        "step_id": "s001",
        "step_type": "input_analysis",
        "reasoning": "Parse user query to extract intent signals and entity references",
        "input_ref": {
          "ref_type": "hash",
          "data_hash": "sha256:b2c4d6e8f0a2b4c6d8e0f2a4b6c8d0e2f4a6b8c0d2e4f6a8b0c2d4e6f8a0b2c4",
          "data_type": "text/plain",
          "data_size": 87,
          "summary": "User query about sales figures for Q3 2025"
        },
        "output_ref": {
          "ref_type": "inline",
          "inline_value": {
            "detected_intent": "data_retrieval",
            "entities": ["sales", "Q3", "2025"],
            "query_type": "factual",
            "mathematical_operators": false
          }
        },
        "confidence_before": 1.0,
        "confidence_after": 0.88,
        "confidence_delta": -0.12,
        "confidence_factors": [
          {
            "factor_type": "data_quality",
            "factor_name": "query_clarity",
            "impact": -0.08,
            "weight": 0.6,
            "raw_value": "moderate"
          },
          {
            "factor_type": "ambiguity_detection",
            "factor_name": "intent_overlap",
            "impact": -0.04,
            "weight": 0.4,
            "raw_value": 0.15
          }
        ],
        "uncertainty": {
          "uncertainty_type": "aleatoric",
          "uncertainty_score": 0.22,
          "ambiguity_markers": [
            {
              "marker_type": "multiple_interpretations",
              "description": "Query could request raw data or computed summary",
              "severity": "low"
            }
          ]
        },
        "duration_ms": 45.2
      },
      {
        "step_id": "s002",
        "step_type": "model_invocation",
        "reasoning": "Invoke LLM to classify query intent and determine appropriate tool",
        "model_info": {
          "model_id": "gpt-4-turbo",
          "model_version": "2025-01-01",
          "model_type": "llm",
          "invocation_type": "primary",
          "model_confidence": 0.76,
          "token_usage": {
            "input_tokens": 156,
            "output_tokens": 89,
            "total_tokens": 245
          }
        },
        "input_ref": {
          "ref_type": "pointer",
          "ref_id": "prompt_template_tool_selection_v2",
          "summary": "Tool selection prompt with query and tool descriptions"
        },
        "output_ref": {
          "ref_type": "inline",
          "inline_value": {
            "recommended_tool": "database_query",
            "tool_confidence": 0.76,
            "reasoning_snippet": "User is requesting historical sales data which requires database access"
          }
        },
        "confidence_before": 0.88,
        "confidence_after": 0.72,
        "confidence_delta": -0.16,
        "confidence_factors": [
          {
            "factor_type": "model_score",
            "factor_name": "llm_tool_selection_confidence",
            "impact": -0.10,
            "weight": 0.7,
            "raw_value": 0.76
          },
          {
            "factor_type": "uncertainty_reduction",
            "factor_name": "intent_clarification",
            "impact": -0.06,
            "weight": 0.3,
            "raw_value": "partial"
          }
        ],
        "uncertainty": {
          "uncertainty_type": "model_uncertainty",
          "uncertainty_score": 0.34,
          "alternatives_considered": 2,
          "margin_of_victory": 0.26,
          "entropy": 0.89
        },
        "duration_ms": 892.4
      },
      {
        "step_id": "s003",
        "step_type": "redacted",
        "reasoning": "[REDACTED: User context enrichment - contains account information]",
        "redacted": true,
        "redaction_reason": "pii",
        "confidence_before": 0.72,
        "confidence_after": 0.75,
        "confidence_delta": 0.03,
        "parent_step": "s002",
        "child_steps": ["s004"],
        "duration_ms": 23.1
      },
      {
        "step_id": "s004",
        "step_type": "branching",
        "reasoning": "Select between available tools based on LLM recommendation and context",
        "parent_step": "s003",
        "branching": {
          "branch_type": "probabilistic",
          "branches_available": [
            {
              "branch_id": "b001",
              "branch_name": "database_query_tool",
              "probability": 0.76,
              "condition": "intent == 'data_retrieval' AND mathematical_operators == false",
              "selected": true
            },
            {
              "branch_id": "b002",
              "branch_name": "calculator_tool",
              "probability": 0.50,
              "condition": "intent == 'computation' OR mathematical_operators == true",
              "selected": false
            },
            {
              "branch_id": "b003",
              "branch_name": "clarification_request",
              "probability": 0.24,
              "condition": "confidence < 0.5 OR ambiguity_score > 0.6",
              "selected": false
            }
          ],
          "selection_reasoning": "Database query tool selected: user explicitly mentioned 'sales figures' indicating data retrieval, no mathematical operators detected, LLM confidence (0.76) exceeds threshold (0.5)",
          "selection_method": "highest_probability"
        },
        "confidence_before": 0.75,
        "confidence_after": 0.78,
        "confidence_delta": 0.03,
        "confidence_factors": [
          {
            "factor_type": "rule_match",
            "factor_name": "tool_selection_criteria",
            "impact": 0.03,
            "weight": 1.0,
            "raw_value": "strong_match"
          }
        ],
        "uncertainty": {
          "uncertainty_type": "epistemic",
          "uncertainty_score": 0.24,
          "margin_of_victory": 0.26,
          "entropy": 0.89,
          "ambiguity_markers": [
            {
              "marker_type": "edge_case",
              "description": "User might want computed summary of raw data",
              "severity": "low"
            }
          ]
        },
        "duration_ms": 12.8
      },
      {
        "step_id": "s005",
        "step_type": "validation",
        "reasoning": "Validate tool selection against safety and permission rules",
        "rule_info": {
          "rule_id": "rule_tool_access_001",
          "rule_name": "Tool Access Control",
          "rule_version": "2.1.0",
          "rule_type": "security_rule",
          "evaluation_result": "pass",
          "override_applied": false
        },
        "input_ref": {
          "ref_type": "inline",
          "inline_value": {
            "selected_tool": "database_query_tool",
            "user_permissions": ["data_read", "tool_execute"],
            "tool_requirements": ["data_read"]
          }
        },
        "output_ref": {
          "ref_type": "inline",
          "inline_value": {
            "validation_result": "approved",
            "permission_check": "pass",
            "safety_check": "pass"
          }
        },
        "confidence_before": 0.78,
        "confidence_after": 0.84,
        "confidence_delta": 0.06,
        "confidence_factors": [
          {
            "factor_type": "validation_result",
            "factor_name": "security_clearance",
            "impact": 0.06,
            "weight": 1.0,
            "raw_value": "approved"
          }
        ],
        "duration_ms": 8.3
      },
      {
        "step_id": "s006",
        "step_type": "output_generation",
        "reasoning": "Generate tool invocation with appropriate parameters",
        "output_ref": {
          "ref_type": "inline",
          "inline_value": {
            "tool_name": "database_query_tool",
            "tool_action": "execute_query",
            "parameters": {
              "query_type": "sales_summary",
              "time_range": "Q3_2025",
              "aggregation": "by_region"
            }
          }
        },
        "confidence_before": 0.84,
        "confidence_after": 0.84,
        "confidence_delta": 0.0,
        "duration_ms": 15.7
      }
    ]
  }
}
```

### Key Observations
- **Confidence dropped** from 1.0 → 0.72 during analysis due to ambiguity
- **Margin of victory** (0.26) shows reasonable separation between tool choices
- **Redacted step** preserves causality while hiding PII
- **Entropy** (0.89) indicates moderate uncertainty in the decision

---

## Example 2: Rule-Based System with Override

### Scenario
A loan approval system uses deterministic rules but an administrator applies an override to approve a loan that was initially rejected due to credit score threshold.

### Complete Decision Path
```json
{
  "decision_path": {
    "path_id": "dp_loan_override_3x4y5z",
    "path_version": "1.0.0",
    "execution_mode": "deterministic",
    "total_steps": 8,
    "final_confidence": 0.95,
    "confidence_trajectory": [1.0, 1.0, 0.95, 0.45, 0.45, 0.92, 0.95, 0.95],
    "branches_taken": 2,
    "branches_available": 4,
    "redaction_applied": true,
    "redaction_summary": {
      "redacted_steps": 2,
      "redaction_categories": ["financial", "pii"]
    },
    "steps": [
      {
        "step_id": "s001",
        "step_type": "input_analysis",
        "reasoning": "Parse loan application and extract decision-relevant fields",
        "input_ref": {
          "ref_type": "hash",
          "data_hash": "sha256:c3d5e7f9a1b3c5d7e9f1a3b5c7d9e1f3a5b7c9d1e3f5a7b9c1d3e5f7a9b1c3d5",
          "data_type": "application/json",
          "data_size": 2847,
          "summary": "Loan application for $45,000 personal loan"
        },
        "output_ref": {
          "ref_type": "inline",
          "inline_value": {
            "loan_amount": 45000,
            "loan_type": "personal",
            "term_months": 60,
            "applicant_type": "existing_customer"
          }
        },
        "confidence_before": 1.0,
        "confidence_after": 1.0,
        "confidence_delta": 0.0,
        "duration_ms": 12.4
      },
      {
        "step_id": "s002",
        "step_type": "redacted",
        "reasoning": "[REDACTED: Credit score retrieval and income verification - contains financial PII]",
        "redacted": true,
        "redaction_reason": "financial",
        "confidence_before": 1.0,
        "confidence_after": 1.0,
        "confidence_delta": 0.0,
        "parent_step": "s001",
        "child_steps": ["s003"],
        "duration_ms": 234.5
      },
      {
        "step_id": "s003",
        "step_type": "rule_evaluation",
        "reasoning": "Evaluate debt-to-income ratio against lending policy threshold",
        "parent_step": "s002",
        "rule_info": {
          "rule_id": "rule_dti_001",
          "rule_name": "Debt-to-Income Ratio Check",
          "rule_version": "3.2.1",
          "rule_type": "business_rule",
          "evaluation_result": "pass",
          "override_applied": false
        },
        "input_ref": {
          "ref_type": "redacted",
          "summary": "DTI ratio calculation inputs"
        },
        "output_ref": {
          "ref_type": "inline",
          "inline_value": {
            "dti_ratio": 0.32,
            "dti_threshold": 0.43,
            "dti_result": "pass"
          }
        },
        "confidence_before": 1.0,
        "confidence_after": 0.95,
        "confidence_delta": -0.05,
        "confidence_factors": [
          {
            "factor_type": "rule_match",
            "factor_name": "dti_compliance",
            "impact": -0.05,
            "weight": 1.0,
            "raw_value": "marginal_pass"
          }
        ],
        "duration_ms": 8.7
      },
      {
        "step_id": "s004",
        "step_type": "rule_evaluation",
        "reasoning": "Evaluate credit score against minimum threshold for loan type",
        "rule_info": {
          "rule_id": "rule_credit_score_001",
          "rule_name": "Minimum Credit Score Check",
          "rule_version": "3.2.1",
          "rule_type": "business_rule",
          "evaluation_result": "fail",
          "override_applied": false
        },
        "input_ref": {
          "ref_type": "redacted",
          "summary": "Credit score from bureau"
        },
        "output_ref": {
          "ref_type": "inline",
          "inline_value": {
            "credit_score_range": "620-649",
            "minimum_required": 650,
            "credit_result": "fail",
            "deficit_points": 1
          }
        },
        "confidence_before": 0.95,
        "confidence_after": 0.45,
        "confidence_delta": -0.50,
        "confidence_factors": [
          {
            "factor_type": "rule_match",
            "factor_name": "credit_score_compliance",
            "impact": -0.50,
            "weight": 1.0,
            "raw_value": "fail"
          }
        ],
        "uncertainty": {
          "uncertainty_type": "epistemic",
          "uncertainty_score": 0.15,
          "ambiguity_markers": [
            {
              "marker_type": "edge_case",
              "description": "Credit score within 30 points of threshold - borderline case",
              "severity": "medium"
            }
          ]
        },
        "duration_ms": 5.2
      },
      {
        "step_id": "s005",
        "step_type": "branching",
        "reasoning": "Determine next action based on rule evaluation results",
        "branching": {
          "branch_type": "conditional",
          "branches_available": [
            {
              "branch_id": "b001",
              "branch_name": "auto_approve",
              "probability": 0.0,
              "condition": "all_rules_pass == true",
              "selected": false
            },
            {
              "branch_id": "b002",
              "branch_name": "auto_reject",
              "probability": 0.85,
              "condition": "critical_rule_fail == true AND override_eligible == false",
              "selected": false
            },
            {
              "branch_id": "b003",
              "branch_name": "human_review",
              "probability": 0.15,
              "condition": "borderline_case == true OR override_eligible == true",
              "selected": true
            }
          ],
          "selection_reasoning": "Credit score failure within 30 points of threshold qualifies for human review under policy exception LOAN-EXC-001",
          "selection_method": "rule_match"
        },
        "confidence_before": 0.45,
        "confidence_after": 0.45,
        "confidence_delta": 0.0,
        "duration_ms": 3.1
      },
      {
        "step_id": "s006",
        "step_type": "human_escalation",
        "reasoning": "Escalate borderline case to loan officer for manual review",
        "input_ref": {
          "ref_type": "inline",
          "inline_value": {
            "escalation_reason": "credit_score_borderline",
            "escalation_priority": "normal",
            "assigned_reviewer": "loan_officer_team"
          }
        },
        "output_ref": {
          "ref_type": "inline",
          "inline_value": {
            "review_id": "review_789xyz",
            "review_status": "pending",
            "estimated_wait_hours": 4
          }
        },
        "confidence_before": 0.45,
        "confidence_after": 0.45,
        "confidence_delta": 0.0,
        "duration_ms": 45.6
      },
      {
        "step_id": "s007",
        "step_type": "rule_override",
        "reasoning": "Senior loan officer approves override based on strong payment history and long customer relationship",
        "rule_info": {
          "rule_id": "rule_credit_score_001",
          "rule_name": "Minimum Credit Score Check",
          "rule_version": "3.2.1",
          "rule_type": "business_rule",
          "evaluation_result": "fail",
          "override_applied": true,
          "override_source": "human",
          "override_reason": "Existing customer with 8-year relationship, perfect payment history on 3 previous loans, temporary credit score impact from medical collections now resolved",
          "override_authorization": "auth_senior_loan_officer_j_smith_20260108"
        },
        "input_ref": {
          "ref_type": "redacted",
          "summary": "Customer relationship history and payment records"
        },
        "output_ref": {
          "ref_type": "inline",
          "inline_value": {
            "override_decision": "approved",
            "override_conditions": [
              "Reduced loan amount to $40,000",
              "Required autopay enrollment",
              "6-month review checkpoint"
            ],
            "override_documentation": "doc_override_20260108_js_001"
          }
        },
        "confidence_before": 0.45,
        "confidence_after": 0.92,
        "confidence_delta": 0.47,
        "confidence_factors": [
          {
            "factor_type": "human_feedback",
            "factor_name": "senior_officer_approval",
            "impact": 0.40,
            "weight": 0.8,
            "raw_value": "approved_with_conditions"
          },
          {
            "factor_type": "historical_accuracy",
            "factor_name": "customer_payment_history",
            "impact": 0.07,
            "weight": 0.2,
            "raw_value": "perfect"
          }
        ],
        "uncertainty": {
          "uncertainty_type": "epistemic",
          "uncertainty_score": 0.08,
          "ambiguity_markers": []
        },
        "duration_ms": 14400000
      },
      {
        "step_id": "s008",
        "step_type": "output_generation",
        "reasoning": "Generate final loan approval with override conditions",
        "output_ref": {
          "ref_type": "inline",
          "inline_value": {
            "decision": "approved",
            "decision_type": "override_approval",
            "approved_amount": 40000,
            "approved_term_months": 60,
            "conditions_applied": 3,
            "override_reference": "auth_senior_loan_officer_j_smith_20260108"
          }
        },
        "confidence_before": 0.92,
        "confidence_after": 0.95,
        "confidence_delta": 0.03,
        "confidence_factors": [
          {
            "factor_type": "validation_result",
            "factor_name": "final_approval_check",
            "impact": 0.03,
            "weight": 1.0,
            "raw_value": "approved"
          }
        ],
        "duration_ms": 23.4
      }
    ]
  }
}
```

### Key Observations
- **Deterministic execution** with clear rule evaluations
- **Confidence dropped sharply** (0.95 → 0.45) when credit rule failed
- **Human override restored confidence** (0.45 → 0.92) with documented justification
- **Full audit trail** preserves override authorization and reasoning
- **Redacted financial data** while maintaining decision transparency
- **Conditions attached** to override demonstrate risk mitigation

---

## Comparison Summary

| Aspect | LLM Tool Choice | Rule-Based Override |
|--------|-----------------|---------------------|
| **Execution Mode** | Probabilistic | Deterministic |
| **Uncertainty Source** | Model ambiguity | Edge case detection |
| **Branching Type** | Probabilistic (highest score) | Conditional (rule-based) |
| **Confidence Pattern** | Gradual degradation | Sharp drop, recovery via override |
| **Human Involvement** | None | Override approval |
| **Redaction Focus** | PII (user context) | Financial data |
| **Final Confidence** | 0.84 (moderate certainty) | 0.95 (high certainty post-override) |

Both examples demonstrate:
- Complete causality chain preservation
- Explicit uncertainty quantification
- Privacy-preserving redaction
- Reconstructible decision reasoning
- Machine-parsable structure with human-readable explanations