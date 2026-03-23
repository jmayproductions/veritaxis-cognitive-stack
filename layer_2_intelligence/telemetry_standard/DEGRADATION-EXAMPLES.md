# STS-001 Degradation and Error Examples

## Overview

This document provides complete, real-world examples of telemetry events demonstrating degradation and error semantics in action.

---

## Example 1: Model Timeout with Fallback to Simpler Model

### Scenario
Production LLM agent times out calling GPT-4, automatically falls back to local lightweight model.

### Telemetry Event
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T16:45:23.456Z",
  "event_id": "evt_model_fallback_001",
  "event_type": "failure.soft",
  "confidence": 0.72,
  "decision_path": {
    "path_id": "dp_agent_query_001",
    "execution_mode": "probabilistic",
    "steps": [
      {
        "step_id": "s001",
        "step_type": "input_analysis",
        "reasoning": "User query classified as complex reasoning task",
        "confidence_before": 1.0,
        "confidence_after": 0.95
      },
      {
        "step_id": "s002",
        "step_type": "model_invocation",
        "reasoning": "Attempting GPT-4 inference for complex query",
        "confidence_before": 0.95,
        "confidence_after": 0.95,
        "model_info": {
          "model_name": "gpt-4-turbo",
          "model_version": "0125",
          "provider": "openai"
        }
      },
      {
        "step_id": "s003",
        "step_type": "fallback_trigger",
        "reasoning": "GPT-4 timeout after 30 seconds, triggering fallback to local model",
        "confidence_before": 0.95,
        "confidence_after": 0.72,
        "confidence_delta": -0.23,
        "confidence_factors": [
          {"factor": "timeout_triggered", "weight": -0.15},
          {"factor": "fallback_model_lower_quality", "weight": -0.08}
        ]
      },
      {
        "step_id": "s004",
        "step_type": "model_switch",
        "reasoning": "Switched to local Llama-3-8B model",
        "confidence_before": 0.72,
        "confidence_after": 0.72,
        "model_info": {
          "model_name": "llama-3-8b-instruct",
          "model_version": "v1",
          "provider": "local",
          "context_length": 8192
        }
      },
      {
        "step_id": "s005",
        "step_type": "output_generation",
        "reasoning": "Generated response using fallback model",
        "confidence_before": 0.72,
        "confidence_after": 0.72
      }
    ]
  },
  "latency": {
    "total_ms": 32567.8,
    "processing_ms": 2234.5,
    "wait_ms": 30333.3,
    "breakdown": {
      "gpt4_timeout": 30000.0,
      "fallback_model_inference": 2234.5,
      "overhead": 333.3
    },
    "components": [
      {
        "component_id": "gpt4_attempt",
        "component_name": "GPT-4 API Call",
        "duration_ms": 30000.0,
        "type": "network",
        "start_offset_ms": 0,
        "end_offset_ms": 30000.0,
        "status": "timeout",
        "notes": "Timeout after 30s waiting for API response"
      },
      {
        "component_id": "fallback_llama",
        "component_name": "Local Llama-3-8B Inference",
        "duration_ms": 2234.5,
        "type": "compute",
        "start_offset_ms": 30000.0,
        "end_offset_ms": 32234.5,
        "status": "success",
        "blocked_by": ["gpt4_attempt"],
        "resource_metrics": {
          "cpu_percent": 87.3,
          "memory_mb": 8456.2
        }
      },
      {
        "component_id": "result_formatting",
        "component_name": "Format and Return Response",
        "duration_ms": 333.3,
        "type": "compute",
        "start_offset_ms": 32234.5,
        "end_offset_ms": 32567.8,
        "status": "success",
        "blocked_by": ["fallback_llama"]
      }
    ]
  },
  "error_class": "model.inference_timeout.soft_failure",
  "degradation_state": {
    "current_state": "degraded_functional",
    "previous_state": "operational",
    "transition_time": "2026-01-08T16:45:23.456Z",
    "recovery_possible": true,
    "fallback_active": true,
    "fallback_mechanism": "local_llama_3_8b_model",
    "degradation_trigger": "api_timeout_30s",
    "degradation_actions": [
      "timeout_gpt4_after_30s",
      "activated_fallback_llama_3_8b",
      "reduced_confidence_from_0.95_to_0.72"
    ],
    "core_functionality_preserved": true,
    "quality_metrics": {
      "expected_accuracy": 0.95,
      "actual_accuracy": 0.72,
      "degradation_percent": 24.2
    }
  },
  "retry_tracking": {
    "retry_count": 0,
    "max_retries": 0,
    "retry_strategy": "immediate",
    "final_outcome": "exhausted",
    "retry_outcomes": [
      {
        "attempt": 0,
        "outcome": "timeout",
        "duration_ms": 30000.0,
        "error_class": "model.inference_timeout"
      }
    ],
    "notes": "No retries attempted. Fallback activated immediately after timeout."
  },
  "user_impact": {
    "severity": "low",
    "severity_level": 1,
    "affected_users": 1,
    "business_impact": "minor",
    "degradation_type": ["performance", "data_quality"]
  },
  "context": {
    "session_id": "sess_user789_20260108",
    "user_id": "user_789",
    "agent_id": "support_agent_v3",
    "environment": "production"
  },
  "metadata": {
    "source_system": "ai-agent-service",
    "source_version": "3.2.1",
    "tags": {
      "model_fallback": "true",
      "primary_model": "gpt-4-turbo",
      "fallback_model": "llama-3-8b"
    }
  }
}
```

### Key Observations
- **Soft failure**: Primary model failed, but system continued with fallback
- **Confidence degradation**: 0.95 → 0.72 (24% reduction)
- **Latency impact**: 32.5 seconds total (30s timeout + 2.2s fallback inference)
- **User impact**: Single user affected, response quality reduced but functional
- **No retry**: System immediately fell back instead of retrying slow API

---

## Example 2: Feature Disabled to Preserve Uptime (Graceful Degradation)

### Scenario
System under high load proactively disables expensive real-time analytics feature to preserve core order processing functionality.

### Telemetry Event
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T18:22:15.123Z",
  "event_id": "evt_graceful_degradation_001",
  "event_type": "workflow.degradation",
  "confidence": 0.89,
  "decision_path": {
    "path_id": "dp_load_shedding_001",
    "execution_mode": "deterministic",
    "steps": [
      {
        "step_id": "s001",
        "step_type": "validation",
        "reasoning": "Resource monitor detected CPU threshold exceeded",
        "confidence_before": 1.0,
        "confidence_after": 1.0
      },
      {
        "step_id": "s002",
        "step_type": "branching",
        "reasoning": "Evaluated load shedding strategies based on CPU pressure",
        "alternatives": ["disable_analytics", "throttle_background_jobs", "reduce_cache_ttl"],
        "branching_info": {
          "selected_branch": "disable_analytics",
          "branch_probabilities": {
            "disable_analytics": 0.89,
            "throttle_background_jobs": 0.06,
            "reduce_cache_ttl": 0.05
          }
        },
        "confidence_before": 1.0,
        "confidence_after": 0.89
      },
      {
        "step_id": "s003",
        "step_type": "rule_evaluation",
        "reasoning": "Applied graceful degradation rule: Disable non-essential features when CPU > 85% for 3 minutes",
        "rule_info": {
          "rule_id": "rule_cpu_load_shedding_001",
          "rule_name": "CPU Overload Load Shedding",
          "rule_priority": 1,
          "rule_outcome": "disable_real_time_analytics"
        },
        "confidence_before": 0.89,
        "confidence_after": 0.89
      },
      {
        "step_id": "s004",
        "step_type": "output_generation",
        "reasoning": "Disabled real-time analytics feature, preserved core order processing",
        "confidence_before": 0.89,
        "confidence_after": 0.89
      }
    ]
  },
  "latency": {
    "total_ms": 345.2,
    "processing_ms": 234.1,
    "wait_ms": 111.1,
    "breakdown": {
      "resource_monitoring": 45.3,
      "decision_evaluation": 123.4,
      "feature_flag_update": 65.4,
      "notification_broadcast": 111.1
    }
  },
  "error_class": "system.cpu_saturation.degradation",
  "degradation_state": {
    "current_state": "degraded_functional",
    "previous_state": "operational",
    "transition_time": "2026-01-08T18:22:15.123Z",
    "recovery_possible": true,
    "fallback_active": false,
    "degradation_trigger": "cpu_threshold_exceeded_85_percent_for_3_minutes",
    "degradation_actions": [
      "disabled_real_time_analytics_feature",
      "maintained_core_order_processing",
      "maintained_payment_processing",
      "maintained_user_authentication",
      "disabled_dashboard_live_updates",
      "disabled_activity_feed_real_time_sync"
    ],
    "core_functionality_preserved": true,
    "quality_metrics": {
      "performance_baseline_ms": 234.5,
      "performance_actual_ms": 156.2,
      "cpu_before_percent": 92.4,
      "cpu_after_percent": 67.8,
      "cpu_reduction_percent": 26.6
    }
  },
  "recovery_tracking": {
    "recovery_initiated": "2026-01-08T18:22:15.123Z",
    "recovery_strategy": "graceful_degradation_load_shedding",
    "recovery_actions": [
      "monitored_cpu_usage_continuously",
      "disabled_real_time_analytics",
      "set_auto_recovery_trigger_when_cpu_lt_70_percent_for_10_minutes"
    ],
    "recovery_trigger": "automatic",
    "pre_recovery_state": "operational",
    "post_recovery_state": "degraded_functional",
    "recovery_confidence": 0.89
  },
  "user_impact": {
    "severity": "low",
    "severity_level": 1,
    "affected_users": 0,
    "business_impact": "minor",
    "degradation_type": ["functionality"],
    "notes": "Analytics dashboards show delayed data (5-10 min lag) instead of real-time. Core order processing unaffected."
  },
  "context": {
    "environment": "production",
    "cluster_id": "prod-cluster-us-east-1",
    "node_count": 12
  },
  "metadata": {
    "source_system": "infrastructure-manager",
    "source_version": "4.1.0",
    "tags": {
      "degradation_type": "graceful",
      "load_shedding": "true",
      "cpu_pressure": "high",
      "disabled_features": "real_time_analytics,dashboard_live_updates"
    }
  }
}
```

### Key Observations
- **Graceful degradation**: Proactive decision to reduce functionality
- **Core preserved**: Order processing, payments, auth still operational
- **Non-essential disabled**: Real-time analytics sacrificed for stability
- **Automatic recovery planned**: Will re-enable when CPU < 70% for 10 minutes
- **Zero user impact**: Analytics delay invisible to most users
- **Performance improvement**: CPU dropped from 92% to 68% (26% reduction)

---

## Example 3: Silent Degradation - Stale Cache Serving

### Scenario
Cache update service silently fails, system continues serving stale data for 2 hours before monitoring detects the issue.

### Telemetry Event
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T14:30:45.678Z",
  "event_id": "evt_silent_degradation_001",
  "event_type": "validation.quality_degradation",
  "confidence": 0.58,
  "decision_path": {
    "path_id": "dp_cache_staleness_001",
    "execution_mode": "deterministic",
    "steps": [
      {
        "step_id": "s001",
        "step_type": "input_analysis",
        "reasoning": "Anomaly detection system analyzed cache access patterns",
        "confidence_before": 1.0,
        "confidence_after": 0.92
      },
      {
        "step_id": "s002",
        "step_type": "validation",
        "reasoning": "Detected cache staleness: Last update 2 hours ago, expected < 5 minutes",
        "validation_result": "failed",
        "confidence_before": 0.92,
        "confidence_after": 0.58,
        "confidence_delta": -0.34,
        "confidence_factors": [
          {"factor": "data_staleness_detected", "weight": -0.25},
          {"factor": "quality_degradation", "weight": -0.09}
        ]
      },
      {
        "step_id": "s003",
        "step_type": "classification",
        "reasoning": "Classified as silent degradation: No errors thrown, but data quality compromised",
        "confidence_before": 0.58,
        "confidence_after": 0.58
      }
    ]
  },
  "latency": {
    "total_ms": 123.4,
    "processing_ms": 89.2,
    "wait_ms": 34.2,
    "breakdown": {
      "pattern_analysis": 67.8,
      "staleness_check": 21.4,
      "alert_generation": 34.2
    }
  },
  "error_class": "data.staleness.silent_degradation",
  "degradation_state": {
    "current_state": "degraded_silent",
    "previous_state": "operational",
    "transition_time": "2026-01-08T12:30:45.678Z",
    "detection_time": "2026-01-08T14:30:45.678Z",
    "detection_lag_ms": 7200000,
    "recovery_possible": true,
    "fallback_active": false,
    "degradation_trigger": "cache_update_service_silent_failure",
    "degradation_actions": [
      "continued_serving_stale_cache_data",
      "no_errors_thrown_to_users",
      "silently_degraded_data_freshness"
    ],
    "core_functionality_preserved": true,
    "quality_metrics": {
      "expected_data_age_minutes": 5,
      "actual_data_age_minutes": 120,
      "degradation_percent": 95.8,
      "affected_cache_keys": 12456,
      "total_cache_keys": 15000,
      "staleness_percentage": 83.0
    }
  },
  "user_impact": {
    "severity": "medium",
    "severity_level": 3,
    "affected_users": 5000,
    "business_impact": "moderate",
    "degradation_type": ["data_quality"],
    "notes": "Users seeing product prices, inventory levels, and promotions from 2 hours ago. No errors shown, but actions based on stale data (e.g., ordering out-of-stock items)."
  },
  "context": {
    "environment": "production",
    "cache_service": "redis-cluster-01",
    "affected_cache_namespace": "product_catalog"
  },
  "metadata": {
    "source_system": "cache-monitor-service",
    "source_version": "2.4.1",
    "tags": {
      "degradation_type": "silent",
      "detection_method": "anomaly_monitoring",
      "cache_staleness_hours": "2.0",
      "root_cause": "cache_update_worker_crashed_silently"
    }
  }
}
```

### Key Observations
- **Silent degradation**: No explicit errors, system appeared operational
- **Long detection lag**: 2 hours between failure and detection
- **Quality impact**: 96% degradation in data freshness (5min → 120min)
- **User confusion**: 5,000 users saw stale data without knowing
- **Business impact**: Orders placed for out-of-stock items, pricing errors
- **Low confidence**: 0.58 reflects uncertainty about full impact

---

## Example 4: Self-Healing with Circuit Breaker Recovery

### Scenario
System detects payment gateway failures, opens circuit breaker, queues payments, waits for service recovery, then processes queued payments.

### Telemetry Event
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T19:05:30.234Z",
  "event_id": "evt_self_healing_001",
  "event_type": "workflow.self_healing",
  "confidence": 0.94,
  "decision_path": {
    "path_id": "dp_circuit_breaker_recovery_001",
    "execution_mode": "deterministic",
    "steps": [
      {
        "step_id": "s001",
        "step_type": "validation",
        "reasoning": "Detected 5 consecutive payment gateway timeouts",
        "confidence_before": 1.0,
        "confidence_after": 0.85
      },
      {
        "step_id": "s002",
        "step_type": "rule_evaluation",
        "reasoning": "Circuit breaker rule triggered: Open circuit after 5 failures in 60s",
        "rule_info": {
          "rule_id": "rule_circuit_breaker_payment_001",
          "rule_name": "Payment Gateway Circuit Breaker",
          "rule_outcome": "open_circuit"
        },
        "confidence_before": 0.85,
        "confidence_after": 0.85
      },
      {
        "step_id": "s003",
        "step_type": "fallback_trigger",
        "reasoning": "Fallback to payment queue: All new payments queued for later processing",
        "confidence_before": 0.85,
        "confidence_after": 0.85
      },
      {
        "step_id": "s004",
        "step_type": "validation",
        "reasoning": "Health check passed after 45 seconds, gateway recovered",
        "confidence_before": 0.85,
        "confidence_after": 0.94
      },
      {
        "step_id": "s005",
        "step_type": "output_generation",
        "reasoning": "Circuit breaker closed, processed 23 queued payments successfully",
        "confidence_before": 0.94,
        "confidence_after": 0.94
      }
    ]
  },
  "latency": {
    "total_ms": 47823.4,
    "processing_ms": 2156.7,
    "wait_ms": 45666.7,
    "breakdown": {
      "failure_detection": 5123.4,
      "circuit_breaker_open_wait": 45000.0,
      "health_check": 234.5,
      "queued_payments_processing": 2465.5
    },
    "components": [
      {
        "component_id": "failure_detection",
        "component_name": "Detect 5 Consecutive Failures",
        "duration_ms": 5123.4,
        "type": "compute",
        "start_offset_ms": 0,
        "end_offset_ms": 5123.4,
        "status": "success"
      },
      {
        "component_id": "circuit_breaker_wait",
        "component_name": "Wait for Service Recovery",
        "duration_ms": 45000.0,
        "type": "wait",
        "start_offset_ms": 5123.4,
        "end_offset_ms": 50123.4,
        "status": "success",
        "notes": "Circuit breaker open, failing fast"
      },
      {
        "component_id": "health_check",
        "component_name": "Test Service Health",
        "duration_ms": 234.5,
        "type": "network",
        "start_offset_ms": 50123.4,
        "end_offset_ms": 50357.9,
        "status": "success",
        "blocked_by": ["circuit_breaker_wait"]
      },
      {
        "component_id": "process_queue",
        "component_name": "Process 23 Queued Payments",
        "duration_ms": 2465.5,
        "type": "io",
        "start_offset_ms": 50357.9,
        "end_offset_ms": 52823.4,
        "status": "success",
        "blocked_by": ["health_check"]
      }
    ]
  },
  "error_class": "infrastructure.api_timeout.soft_failure",
  "degradation_state": {
    "current_state": "operational",
    "previous_state": "degraded_functional",
    "transition_time": "2026-01-08T19:05:30.234Z",
    "recovery_possible": true,
    "fallback_active": false
  },
  "retry_tracking": {
    "retry_count": 0,
    "max_retries": 0,
    "retry_strategy": "immediate",
    "final_outcome": "circuit_breaker_open",
    "retry_outcomes": [
      {
        "attempt": 0,
        "outcome": "timeout",
        "duration_ms": 5000.0,
        "error_class": "infrastructure.api_timeout"
      },
      {
        "attempt": 1,
        "outcome": "timeout",
        "duration_ms": 5000.0,
        "error_class": "infrastructure.api_timeout"
      },
      {
        "attempt": 2,
        "outcome": "timeout",
        "duration_ms": 5000.0,
        "error_class": "infrastructure.api_timeout"
      },
      {
        "attempt": 3,
        "outcome": "timeout",
        "duration_ms": 5000.0,
        "error_class": "infrastructure.api_timeout"
      },
      {
        "attempt": 4,
        "outcome": "timeout",
        "duration_ms": 5000.0,
        "error_class": "infrastructure.api_timeout"
      }
    ],
    "notes": "After 5 failures, circuit breaker opened. No further retry attempts."
  },
  "recovery_tracking": {
    "recovery_initiated": "2026-01-08T19:04:45.234Z",
    "recovery_completed": "2026-01-08T19:05:30.234Z",
    "recovery_duration_ms": 45000,
    "recovery_strategy": "circuit_breaker_pattern_with_queue",
    "recovery_actions": [
      "detected_5_consecutive_failures",
      "opened_circuit_breaker",
      "queued_incoming_payments",
      "waited_45_seconds",
      "health_check_passed",
      "closed_circuit_breaker",
      "processed_23_queued_payments"
    ],
    "recovery_outcome": "full_recovery",
    "recovery_trigger": "automatic",
    "pre_recovery_state": "degraded_functional",
    "post_recovery_state": "operational",
    "recovery_confidence": 0.94
  },
  "self_healing_metadata": {
    "problem_detected": {
      "detection_method": "error_threshold",
      "detection_time": "2026-01-08T19:04:45.234Z",
      "problem_type": "service_unresponsive"
    },
    "healing_actions": [
      {
        "action": "circuit_breaker_opened",
        "time": "2026-01-08T19:04:45.334Z",
        "duration_ms": 100,
        "details": "After 5 consecutive timeouts"
      },
      {
        "action": "payments_queued",
        "time": "2026-01-08T19:04:45.434Z",
        "duration_ms": 50,
        "details": "23 payments queued for later processing"
      },
      {
        "action": "fast_fail_requests",
        "time": "2026-01-08T19:04:45.484Z",
        "duration_ms": 45000,
        "details": "Failed requests immediately while circuit open"
      },
      {
        "action": "health_check_passed",
        "time": "2026-01-08T19:05:30.484Z",
        "duration_ms": 234.5
      },
      {
        "action": "circuit_breaker_closed",
        "time": "2026-01-08T19:05:30.719Z",
        "duration_ms": 50
      },
      {
        "action": "queued_payments_processed",
        "time": "2026-01-08T19:05:30.769Z",
        "duration_ms": 2465.5,
        "details": "Successfully processed all 23 queued payments"
      }
    ],
    "healing_outcome": "success",
    "time_to_detection_ms": 5000,
    "time_to_mitigation_ms": 100,
    "time_to_recovery_ms": 45000,
    "user_impact_prevented": {
      "estimated_affected_users_without_healing": 500,
      "actual_affected_users": 23,
      "prevented_severity": "high",
      "actual_severity": "low"
    }
  },
  "user_impact": {
    "severity": "low",
    "severity_level": 1,
    "affected_users": 23,
    "business_impact": "minor",
    "degradation_type": ["performance"],
    "notes": "23 users experienced 45-second payment delay. Payments queued and processed successfully after gateway recovered. No failed transactions."
  },
  "context": {
    "environment": "production",
    "payment_gateway": "stripe-api",
    "circuit_breaker_id": "cb_payment_001"
  },
  "metadata": {
    "source_system": "payment-service",
    "source_version": "5.3.2",
    "tags": {
      "self_healing": "true",
      "circuit_breaker": "true",
      "recovery_type": "automatic",
      "queued_payments": "23"
    }
  }
}
```

### Key Observations
- **Self-healing**: System detected problem and recovered automatically
- **Circuit breaker pattern**: Opened after 5 failures, closed after health check
- **User impact minimized**: 500 potential failures → 23 delayed payments
- **Queue mechanism**: Payments queued during outage, processed after recovery
- **Time to detection**: 5 seconds (immediate)
- **Time to mitigation**: 100ms (circuit opened quickly)
- **Time to recovery**: 45 seconds (full service restoration)

---

## Example 5: Hard Failure with Manual Intervention Required

### Scenario
Database cluster completely fails with no replica available. System cannot recover automatically.

### Telemetry Event
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T20:15:42.567Z",
  "event_id": "evt_hard_failure_001",
  "event_type": "failure.hard",
  "confidence": 0.12,
  "decision_path": {
    "path_id": "dp_db_failure_001",
    "execution_mode": "deterministic",
    "steps": [
      {
        "step_id": "s001",
        "step_type": "validation",
        "reasoning": "Primary database connection failed",
        "confidence_before": 1.0,
        "confidence_after": 0.5
      },
      {
        "step_id": "s002",
        "step_type": "fallback_trigger",
        "reasoning": "Attempting connection to read replica",
        "confidence_before": 0.5,
        "confidence_after": 0.5
      },
      {
        "step_id": "s003",
        "step_type": "validation",
        "reasoning": "Read replica also unavailable",
        "confidence_before": 0.5,
        "confidence_after": 0.12,
        "confidence_delta": -0.38
      },
      {
        "step_id": "s004",
        "step_type": "classification",
        "reasoning": "Classified as hard failure: No recovery path available",
        "confidence_before": 0.12,
        "confidence_after": 0.12
      }
    ]
  },
  "latency": {
    "total_ms": 35234.5,
    "processing_ms": 123.4,
    "wait_ms": 35111.1,
    "breakdown": {
      "primary_db_timeout": 30000.0,
      "replica_db_timeout": 5000.0,
      "error_handling": 234.5
    },
    "components": [
      {
        "component_id": "primary_db",
        "component_name": "Primary Database Connection",
        "duration_ms": 30000.0,
        "type": "network",
        "start_offset_ms": 0,
        "end_offset_ms": 30000.0,
        "status": "timeout"
      },
      {
        "component_id": "replica_db",
        "component_name": "Read Replica Connection",
        "duration_ms": 5000.0,
        "type": "network",
        "start_offset_ms": 30000.0,
        "end_offset_ms": 35000.0,
        "status": "timeout",
        "blocked_by": ["primary_db"]
      },
      {
        "component_id": "error_response",
        "component_name": "Generate Error Response",
        "duration_ms": 234.5,
        "type": "compute",
        "start_offset_ms": 35000.0,
        "end_offset_ms": 35234.5,
        "status": "success",
        "blocked_by": ["replica_db"]
      }
    ]
  },
  "error_class": "infrastructure.database_unavailable.hard_failure",
  "degradation_state": {
    "current_state": "failed",
    "previous_state": "operational",
    "transition_time": "2026-01-08T20:15:42.567Z",
    "recovery_possible": false,
    "fallback_active": false,
    "degradation_trigger": "database_cluster_total_failure",
    "degradation_actions": [
      "attempted_primary_database_connection_failed",
      "attempted_read_replica_connection_failed",
      "no_fallback_mechanism_available",
      "returned_503_service_unavailable_to_all_users"
    ],
    "core_functionality_preserved": false
  },
  "retry_tracking": {
    "retry_count": 2,
    "max_retries": 3,
    "retry_strategy": "exponential_backoff",
    "retry_delays_ms": [1000, 2000],
    "total_retry_time_ms": 38234.5,
    "retry_outcomes": [
      {
        "attempt": 0,
        "outcome": "timeout",
        "duration_ms": 30000.0,
        "error_class": "infrastructure.database_unavailable"
      },
      {
        "attempt": 1,
        "outcome": "timeout",
        "duration_ms": 5000.0,
        "error_class": "infrastructure.database_unavailable"
      },
      {
        "attempt": 2,
        "outcome": "failure",
        "duration_ms": 234.5,
        "error_class": "infrastructure.database_unavailable"
      }
    ],
    "final_outcome": "exhausted"
  },
  "recovery_tracking": {
    "recovery_initiated": "2026-01-08T20:15:42.567Z",
    "recovery_strategy": "manual_intervention_required",
    "recovery_actions": [
      "attempted_primary_connection",
      "attempted_replica_connection",
      "escalated_to_oncall_engineer",
      "generated_critical_alert"
    ],
    "recovery_outcome": "manual_intervention_required",
    "recovery_trigger": "automatic",
    "pre_recovery_state": "operational",
    "post_recovery_state": "failed",
    "recovery_confidence": 0.0
  },
  "user_impact": {
    "severity": "critical",
    "severity_level": 5,
    "affected_users": 10000,
    "business_impact": "severe",
    "degradation_type": ["availability"],
    "notes": "Complete service outage. All users receiving 503 Service Unavailable. No data operations possible."
  },
  "context": {
    "environment": "production",
    "database_cluster": "prod-postgres-cluster-01",
    "affected_services": "all"
  },
  "metadata": {
    "source_system": "api-gateway",
    "source_version": "6.1.0",
    "tags": {
      "severity": "critical",
      "outage": "true",
      "manual_intervention": "required",
      "oncall_paged": "true"
    }
  }
}
```

### Key Observations
- **Hard failure**: No recovery path available
- **Total outage**: All 10,000 users affected
- **No fallback**: Both primary and replica databases unavailable
- **Very low confidence**: 0.12 reflects complete system failure
- **Manual intervention required**: On-call engineer paged
- **Business impact**: Severe - complete service unavailability

---

## Example 6: Retry Success After Multiple Attempts

### Scenario
Payment processing fails twice due to network issues, succeeds on third attempt with exponential backoff.

### Telemetry Event
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T21:30:15.789Z",
  "event_id": "evt_retry_success_001",
  "event_type": "workflow.recovery",
  "confidence": 0.91,
  "decision_path": {
    "path_id": "dp_payment_retry_001",
    "execution_mode": "deterministic",
    "steps": [
      {
        "step_id": "s001",
        "step_type": "validation",
        "reasoning": "Initial payment attempt failed with network error",
        "confidence_before": 1.0,
        "confidence_after": 0.6
      },
      {
        "step_id": "s002",
        "step_type": "rule_evaluation",
        "reasoning": "Retry policy: 3 attempts with exponential backoff",
        "confidence_before": 0.6,
        "confidence_after": 0.6
      },
      {
        "step_id": "s003",
        "step_type": "validation",
        "reasoning": "Second attempt failed with timeout",
        "confidence_before": 0.6,
        "confidence_after": 0.4
      },
      {
        "step_id": "s004",
        "step_type": "validation",
        "reasoning": "Third attempt succeeded",
        "confidence_before": 0.4,
        "confidence_after": 0.91,
        "confidence_delta": 0.51,
        "confidence_factors": [
          {"factor": "payment_confirmed", "weight": 0.45},
          {"factor": "transaction_id_received", "weight": 0.06}
        ]
      }
    ]
  },
  "latency": {
    "total_ms": 9234.5,
    "processing_ms": 789.2,
    "wait_ms": 8445.3,
    "breakdown": {
      "attempt_1": 3000.0,
      "retry_delay_1": 1000.0,
      "attempt_2": 3000.0,
      "retry_delay_2": 2000.0,
      "attempt_3": 234.5
    },
    "components": [
      {
        "component_id": "payment_attempt_1",
        "component_name": "Payment Attempt 1",
        "duration_ms": 3000.0,
        "type": "network",
        "start_offset_ms": 0,
        "end_offset_ms": 3000.0,
        "status": "failed",
        "notes": "Network error: Connection reset"
      },
      {
        "component_id": "retry_delay_1",
        "component_name": "Exponential Backoff Wait (1s)",
        "duration_ms": 1000.0,
        "type": "wait",
        "start_offset_ms": 3000.0,
        "end_offset_ms": 4000.0,
        "status": "success"
      },
      {
        "component_id": "payment_attempt_2",
        "component_name": "Payment Attempt 2",
        "duration_ms": 3000.0,
        "type": "network",
        "start_offset_ms": 4000.0,
        "end_offset_ms": 7000.0,
        "status": "timeout",
        "blocked_by": ["retry_delay_1"],
        "notes": "Timeout after 3s"
      },
      {
        "component_id": "retry_delay_2",
        "component_name": "Exponential Backoff Wait (2s)",
        "duration_ms": 2000.0,
        "type": "wait",
        "start_offset_ms": 7000.0,
        "end_offset_ms": 9000.0,
        "status": "success"
      },
      {
        "component_id": "payment_attempt_3",
        "component_name": "Payment Attempt 3",
        "duration_ms": 234.5,
        "type": "network",
        "start_offset_ms": 9000.0,
        "end_offset_ms": 9234.5,
        "status": "success",
        "blocked_by": ["retry_delay_2"],
        "notes": "Payment successful, transaction ID: txn_abc123"
      }
    ]
  },
  "error_class": "infrastructure.network_error.transient",
  "degradation_state": {
    "current_state": "operational",
    "previous_state": "degraded_functional",
    "transition_time": "2026-01-08T21:30:15.789Z",
    "recovery_possible": true,
    "fallback_active": false
  },
  "retry_tracking": {
    "retry_count": 2,
    "max_retries": 3,
    "retry_strategy": "exponential_backoff",
    "retry_delays_ms": [1000, 2000],
    "total_retry_time_ms": 9234.5,
    "retry_outcomes": [
      {
        "attempt": 0,
        "outcome": "failure",
        "duration_ms": 3000.0,
        "error_class": "infrastructure.network_error"
      },
      {
        "attempt": 1,
        "outcome": "timeout",
        "duration_ms": 3000.0,
        "error_class": "infrastructure.network_timeout"
      },
      {
        "attempt": 2,
        "outcome": "success",
        "duration_ms": 234.5
      }
    ],
    "final_outcome": "success"
  },
  "recovery_tracking": {
    "recovery_initiated": "2026-01-08T21:30:06.789Z",
    "recovery_completed": "2026-01-08T21:30:15.789Z",
    "recovery_duration_ms": 9000,
    "recovery_strategy": "exponential_backoff_retry",
    "recovery_actions": [
      "attempted_payment_1_failed_network_error",
      "waited_1000ms",
      "attempted_payment_2_failed_timeout",
      "waited_2000ms",
      "attempted_payment_3_succeeded"
    ],
    "recovery_outcome": "full_recovery",
    "recovery_trigger": "automatic",
    "pre_recovery_state": "degraded_functional",
    "post_recovery_state": "operational",
    "recovery_confidence": 0.91
  },
  "user_impact": {
    "severity": "low",
    "severity_level": 1,
    "affected_users": 1,
    "business_impact": "none",
    "degradation_type": ["performance"],
    "notes": "User experienced 9-second payment processing delay. Payment ultimately successful."
  },
  "context": {
    "environment": "production",
    "payment_gateway": "stripe-api",
    "transaction_id": "txn_abc123"
  },
  "metadata": {
    "source_system": "payment-service",
    "source_version": "5.3.2",
    "tags": {
      "retry_success": "true",
      "transient_failure": "true",
      "retry_attempts": "2"
    }
  }
}
```

### Key Observations
- **Transient failure**: Network issues resolved after retries
- **Exponential backoff**: 1s → 2s delays between attempts
- **Retry success**: Third attempt succeeded
- **Confidence recovery**: 0.4 → 0.91 after success
- **User experience**: 9-second delay, but payment completed successfully
- **Total latency**: 9.2 seconds (6s failures + 3s waits + 0.2s success)

---

## Summary of Examples

| Example | Type | Recovery | User Impact | Key Learning |
|---------|------|----------|-------------|--------------|
| 1. Model Timeout | Soft Failure | Automatic Fallback | Low (1 user) | Fallback preserved functionality with 24% quality reduction |
| 2. Feature Disabled | Graceful Degradation | Automatic (pending) | Very Low (0 users) | Proactive load shedding saved core services, 26% CPU reduction |
| 3. Stale Cache | Silent Degradation | Manual | Medium (5000 users) | 2-hour detection lag, 96% quality degradation unnoticed |
| 4. Circuit Breaker | Self-Healing | Automatic | Low (23 users) | Prevented 500 failures by queuing, 45s recovery time |
| 5. Database Failure | Hard Failure | Manual Required | Critical (10000 users) | Complete outage, no fallback available |
| 6. Network Retry | Transient Failure | Automatic Retry | Low (1 user) | Exponential backoff succeeded after 2 retries, 9s total |

These examples demonstrate the full spectrum of degradation and recovery patterns in production systems.