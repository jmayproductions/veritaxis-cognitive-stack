# STS-001 Degradation and Error Semantics

## Overview

This document defines explicit degradation and error semantics for STS-001, enabling systems to distinguish between different failure modes, track recovery operations, and log self-healing behaviors. These semantics integrate with the existing `error_class` field while adding new structured fields for degradation state and recovery tracking.

---

## 1. Failure and Degradation Types

### 1.1 Hard Failure

**Definition**: Complete system failure with no fallback or recovery possible. Operation cannot proceed.

**Characteristics**:
- No alternative execution path available
- User-visible impact (error message, service unavailable)
- Requires external intervention to resolve
- System cannot continue processing

**Examples**:
- Database unavailable with no replica
- Critical dependency crashed
- Authentication service down (no cached tokens)
- Out of memory with no recovery mechanism

**Telemetry Representation**:
```json
{
  "event_type": "failure.hard",
  "error_class": "infrastructure.service_unavailable",
  "user_impact": {
    "severity": "critical",
    "affected_users": 10000
  },
  "degradation_state": {
    "current_state": "failed",
    "previous_state": "operational",
    "transition_time": "2026-01-08T14:32:15.678Z",
    "recovery_possible": false
  }
}
```

---

### 1.2 Soft Failure

**Definition**: Operation failed, but system has fallback mechanisms and can continue with reduced functionality.

**Characteristics**:
- Alternative execution path available
- May have user-visible impact (warning, reduced features)
- System continues operating
- Automatic recovery attempted

**Examples**:
- Primary cache miss → fallback to database
- LLM API timeout → use local model
- Image service down → serve placeholder images
- Payment gateway error → queue for retry

**Telemetry Representation**:
```json
{
  "event_type": "failure.soft",
  "error_class": "infrastructure.api_timeout",
  "user_impact": {
    "severity": "low",
    "affected_users": 1
  },
  "degradation_state": {
    "current_state": "degraded_functional",
    "previous_state": "operational",
    "transition_time": "2026-01-08T14:32:15.678Z",
    "recovery_possible": true,
    "fallback_active": true,
    "fallback_mechanism": "local_model_inference"
  }
}
```

---

### 1.3 Graceful Degradation

**Definition**: System proactively reduces functionality to maintain core operations under stress or partial failure.

**Characteristics**:
- Planned reduction in functionality
- Core features remain operational
- Often invisible to users (performance degradation may be noticed)
- Automatic load shedding or feature disabling

**Examples**:
- Disable expensive analytics under high load
- Reduce cache TTL to conserve memory
- Serve static content instead of dynamic
- Throttle non-critical background jobs

**Telemetry Representation**:
```json
{
  "event_type": "workflow.degradation",
  "error_class": "system.resource_exhaustion",
  "user_impact": {
    "severity": "low",
    "affected_users": 0,
    "degradation_type": ["performance"]
  },
  "degradation_state": {
    "current_state": "degraded_functional",
    "previous_state": "operational",
    "transition_time": "2026-01-08T14:32:15.678Z",
    "recovery_possible": true,
    "degradation_trigger": "cpu_threshold_exceeded",
    "degradation_actions": [
      "disabled_real_time_analytics",
      "reduced_cache_ttl_from_3600s_to_300s",
      "throttled_background_jobs_to_10_percent"
    ],
    "core_functionality_preserved": true
  }
}
```

---

### 1.4 Silent Degradation

**Definition**: System operates with reduced quality or accuracy without explicit failure signals. Often undetected until monitoring reveals anomalies.

**Characteristics**:
- No explicit errors thrown
- Reduced quality/accuracy/performance
- Users may not immediately notice
- Requires active monitoring to detect

**Examples**:
- Model serving stale predictions (cache not updating)
- Slow database queries (no timeout, just slow)
- Partial data loss (some records missing)
- Accuracy drift in ML models

**Telemetry Representation**:
```json
{
  "event_type": "validation.quality_degradation",
  "error_class": "data.staleness",
  "confidence": 0.62,
  "user_impact": {
    "severity": "medium",
    "affected_users": 5000,
    "degradation_type": ["quality"]
  },
  "degradation_state": {
    "current_state": "degraded_silent",
    "previous_state": "operational",
    "transition_time": "2026-01-08T12:00:00.000Z",
    "detection_time": "2026-01-08T14:32:15.678Z",
    "detection_lag_ms": 9135678,
    "recovery_possible": true,
    "quality_metrics": {
      "expected_accuracy": 0.95,
      "actual_accuracy": 0.62,
      "degradation_percent": 34.7
    }
  }
}
```

---

## 2. Degradation State Model

### 2.1 Schema Definition

```json
{
  "degradation_state": {
    "type": "object",
    "required": ["current_state", "previous_state"],
    "properties": {
      "current_state": {
        "type": "string",
        "enum": [
          "operational",
          "degraded_functional",
          "degraded_silent",
          "degraded_critical",
          "failed",
          "recovering",
          "recovered"
        ],
        "description": "Current operational state of the system"
      },
      "previous_state": {
        "type": "string",
        "enum": [
          "operational",
          "degraded_functional",
          "degraded_silent",
          "degraded_critical",
          "failed",
          "recovering",
          "recovered"
        ],
        "description": "State before current transition"
      },
      "transition_time": {
        "type": "string",
        "format": "date-time",
        "description": "ISO 8601 timestamp when state transition occurred"
      },
      "detection_time": {
        "type": "string",
        "format": "date-time",
        "description": "When degradation was detected (may differ from transition_time for silent degradation)"
      },
      "detection_lag_ms": {
        "type": "number",
        "description": "Milliseconds between transition and detection (detection_time - transition_time)"
      },
      "recovery_possible": {
        "type": "boolean",
        "description": "Whether automatic recovery is possible"
      },
      "fallback_active": {
        "type": "boolean",
        "description": "Whether a fallback mechanism is currently active"
      },
      "fallback_mechanism": {
        "type": "string",
        "description": "Name/description of active fallback (e.g., 'local_model', 'cached_response', 'static_content')"
      },
      "degradation_trigger": {
        "type": "string",
        "description": "What caused the degradation (e.g., 'timeout', 'high_load', 'resource_exhaustion')"
      },
      "degradation_actions": {
        "type": "array",
        "items": {"type": "string"},
        "description": "List of actions taken to handle degradation"
      },
      "core_functionality_preserved": {
        "type": "boolean",
        "description": "Whether core business functionality remains operational"
      },
      "quality_metrics": {
        "type": "object",
        "description": "Quality/performance metrics showing degradation severity",
        "properties": {
          "expected_accuracy": {"type": "number"},
          "actual_accuracy": {"type": "number"},
          "degradation_percent": {"type": "number"},
          "performance_baseline_ms": {"type": "number"},
          "performance_actual_ms": {"type": "number"}
        }
      }
    }
  }
}
```

### 2.2 State Definitions

| State | Description | Recovery | User Impact |
|-------|-------------|----------|-------------|
| **operational** | System functioning normally | N/A | None |
| **degraded_functional** | Reduced functionality but core operations work | Automatic | Low to Medium |
| **degraded_silent** | Quality/performance reduced without explicit failure | Automatic | Low (often unnoticed) |
| **degraded_critical** | Severe degradation, core functionality at risk | Manual or Automatic | High |
| **failed** | Complete failure, no operations possible | Manual | Critical |
| **recovering** | System attempting recovery from degraded/failed state | In Progress | Medium |
| **recovered** | Successfully returned to operational state | Complete | None (transitional state) |

### 2.3 State Transition Rules

```
operational → degraded_functional (soft failure, graceful degradation)
operational → degraded_silent (undetected quality loss)
operational → degraded_critical (severe resource exhaustion)
operational → failed (hard failure)

degraded_functional → operational (recovery successful)
degraded_functional → degraded_critical (degradation worsens)
degraded_functional → failed (fallback also fails)
degraded_functional → recovering (recovery initiated)

degraded_silent → operational (issue resolved)
degraded_silent → degraded_functional (detected and fallback activated)
degraded_silent → degraded_critical (quality loss severe)

degraded_critical → failed (critical degradation becomes failure)
degraded_critical → recovering (emergency recovery initiated)
degraded_critical → degraded_functional (partial recovery)

failed → recovering (recovery initiated)
failed → operational (immediate recovery, rare)

recovering → operational (recovery successful)
recovering → degraded_functional (partial recovery)
recovering → failed (recovery failed)

recovered → operational (post-recovery stabilization)
```

---

## 3. Error Class Expansion

### 3.1 Enhanced Error Class Hierarchy

Building on the existing error_class taxonomy, we add **failure mode qualifiers**:

```json
{
  "error_class": "infrastructure.api_timeout.soft_failure",
  "error_class_hierarchy": {
    "category": "infrastructure",
    "sub_category": "api_timeout",
    "failure_mode": "soft_failure"
  }
}
```

### 3.2 Failure Mode Qualifiers

| Qualifier | Usage | Example |
|-----------|-------|---------|
| `.hard_failure` | Complete failure, no recovery | `infrastructure.database_unavailable.hard_failure` |
| `.soft_failure` | Failure with fallback available | `model.inference_timeout.soft_failure` |
| `.degradation` | Proactive quality/performance reduction | `system.memory_pressure.degradation` |
| `.silent_degradation` | Undetected quality loss | `data.staleness.silent_degradation` |
| `.transient` | Temporary failure, likely to resolve | `network.connection_reset.transient` |

### 3.3 Extended Error Classes

#### Infrastructure Errors
- `infrastructure.service_unavailable.hard_failure` - Critical service down, no fallback
- `infrastructure.service_unavailable.soft_failure` - Service down, fallback active
- `infrastructure.api_timeout.soft_failure` - API timeout, retry or fallback
- `infrastructure.rate_limit_exceeded.degradation` - Rate limited, reduced throughput

#### Model Errors
- `model.inference_timeout.soft_failure` - Model timeout, fallback to simpler model
- `model.inference_timeout.hard_failure` - Model timeout, no alternative
- `model.accuracy_degradation.silent_degradation` - Model quality drift
- `model.loading_failure.hard_failure` - Model failed to load

#### Data Errors
- `data.staleness.silent_degradation` - Serving stale data unknowingly
- `data.corruption.hard_failure` - Data corrupted, cannot proceed
- `data.validation_failure.soft_failure` - Validation failed, using defaults

#### System Errors
- `system.memory_exhaustion.degradation` - Low memory, shedding load
- `system.cpu_saturation.degradation` - High CPU, throttling non-critical
- `system.disk_full.hard_failure` - Disk full, cannot write

---

## 4. Retry and Recovery Tracking

### 4.1 Retry Tracking Schema

```json
{
  "retry_tracking": {
    "type": "object",
    "properties": {
      "retry_count": {
        "type": "integer",
        "description": "Number of retry attempts (0 = first attempt, 1 = first retry)"
      },
      "max_retries": {
        "type": "integer",
        "description": "Maximum retry attempts configured"
      },
      "retry_strategy": {
        "type": "string",
        "enum": ["immediate", "fixed_delay", "exponential_backoff", "jittered_backoff"],
        "description": "Retry strategy being used"
      },
      "retry_delays_ms": {
        "type": "array",
        "items": {"type": "number"},
        "description": "Actual delay before each retry attempt"
      },
      "total_retry_time_ms": {
        "type": "number",
        "description": "Total time spent on retries (sum of delays + attempt durations)"
      },
      "retry_outcomes": {
        "type": "array",
        "items": {
          "type": "object",
          "properties": {
            "attempt": {"type": "integer"},
            "outcome": {"type": "string", "enum": ["success", "failure", "timeout", "rate_limited"]},
            "duration_ms": {"type": "number"},
            "error_class": {"type": "string"}
          }
        },
        "description": "Outcome of each retry attempt"
      },
      "final_outcome": {
        "type": "string",
        "enum": ["success", "exhausted", "circuit_breaker_open", "timeout"],
        "description": "Final result after all retries"
      }
    }
  }
}
```

### 4.2 Recovery Tracking Schema

```json
{
  "recovery_tracking": {
    "type": "object",
    "properties": {
      "recovery_initiated": {
        "type": "string",
        "format": "date-time",
        "description": "When recovery process started"
      },
      "recovery_completed": {
        "type": "string",
        "format": "date-time",
        "description": "When recovery process finished (success or failure)"
      },
      "recovery_duration_ms": {
        "type": "number",
        "description": "Total time taken for recovery"
      },
      "recovery_strategy": {
        "type": "string",
        "description": "Strategy used for recovery (e.g., 'circuit_breaker_reset', 'service_restart', 'cache_warm')"
      },
      "recovery_actions": {
        "type": "array",
        "items": {"type": "string"},
        "description": "Ordered list of recovery actions taken"
      },
      "recovery_outcome": {
        "type": "string",
        "enum": ["full_recovery", "partial_recovery", "failed", "manual_intervention_required"],
        "description": "Final recovery outcome"
      },
      "recovery_trigger": {
        "type": "string",
        "enum": ["automatic", "manual", "scheduled", "health_check"],
        "description": "What initiated recovery"
      },
      "pre_recovery_state": {
        "type": "string",
        "description": "degradation_state.current_state before recovery"
      },
      "post_recovery_state": {
        "type": "string",
        "description": "degradation_state.current_state after recovery"
      },
      "recovery_confidence": {
        "type": "number",
        "minimum": 0.0,
        "maximum": 1.0,
        "description": "Confidence that recovery was successful (0.0-1.0)"
      }
    }
  }
}
```

### 4.3 Combined Retry + Recovery Example

```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T14:35:22.456Z",
  "event_id": "evt_recovery_001",
  "event_type": "workflow.recovery",
  "confidence": 0.91,
  "error_class": "infrastructure.api_timeout.soft_failure",
  "retry_tracking": {
    "retry_count": 2,
    "max_retries": 3,
    "retry_strategy": "exponential_backoff",
    "retry_delays_ms": [1000, 2000],
    "total_retry_time_ms": 7234,
    "retry_outcomes": [
      {
        "attempt": 0,
        "outcome": "timeout",
        "duration_ms": 2000,
        "error_class": "infrastructure.api_timeout"
      },
      {
        "attempt": 1,
        "outcome": "timeout",
        "duration_ms": 2000,
        "error_class": "infrastructure.api_timeout"
      },
      {
        "attempt": 2,
        "outcome": "success",
        "duration_ms": 234
      }
    ],
    "final_outcome": "success"
  },
  "recovery_tracking": {
    "recovery_initiated": "2026-01-08T14:35:18.456Z",
    "recovery_completed": "2026-01-08T14:35:22.456Z",
    "recovery_duration_ms": 4000,
    "recovery_strategy": "exponential_backoff_with_fallback",
    "recovery_actions": [
      "retry_with_1s_delay",
      "retry_with_2s_delay",
      "service_responded_successfully"
    ],
    "recovery_outcome": "full_recovery",
    "recovery_trigger": "automatic",
    "pre_recovery_state": "degraded_functional",
    "post_recovery_state": "operational",
    "recovery_confidence": 0.95
  },
  "degradation_state": {
    "current_state": "operational",
    "previous_state": "degraded_functional",
    "transition_time": "2026-01-08T14:35:22.456Z",
    "recovery_possible": true,
    "fallback_active": false
  },
  "user_impact": {
    "severity": "low",
    "affected_users": 1
  }
}
```

---

## 5. Self-Healing System Telemetry

### 5.1 "System Saved Itself" Pattern

When a system detects and recovers from issues without external intervention, emit events with:
- `event_type: "workflow.self_healing"`
- `recovery_tracking.recovery_trigger: "automatic"`
- `degradation_state` showing operational → degraded → recovering → operational

### 5.2 Self-Healing Event Schema

```json
{
  "event_type": "workflow.self_healing",
  "self_healing_metadata": {
    "problem_detected": {
      "detection_method": "health_check | anomaly_detection | error_threshold | resource_monitor",
      "detection_time": "2026-01-08T14:30:00.000Z",
      "problem_type": "service_unresponsive | resource_exhaustion | quality_degradation | performance_degradation"
    },
    "healing_actions": [
      {
        "action": "circuit_breaker_opened",
        "time": "2026-01-08T14:30:01.000Z",
        "duration_ms": 100
      },
      {
        "action": "fallback_activated",
        "time": "2026-01-08T14:30:01.100Z",
        "duration_ms": 50,
        "fallback_target": "local_cache"
      },
      {
        "action": "service_health_restored",
        "time": "2026-01-08T14:35:00.000Z",
        "duration_ms": 200
      },
      {
        "action": "circuit_breaker_closed",
        "time": "2026-01-08T14:35:00.200Z",
        "duration_ms": 50
      }
    ],
    "healing_outcome": "success | partial_success | failed",
    "time_to_detection_ms": 2000,
    "time_to_mitigation_ms": 1100,
    "time_to_recovery_ms": 300000,
    "user_impact_prevented": {
      "estimated_affected_users_without_healing": 5000,
      "actual_affected_users": 12,
      "prevented_severity": "critical",
      "actual_severity": "low"
    }
  }
}
```

### 5.3 Self-Healing Patterns

#### Pattern A: Circuit Breaker Recovery
```json
{
  "event_type": "workflow.self_healing",
  "error_class": "infrastructure.api_timeout.soft_failure",
  "self_healing_metadata": {
    "problem_detected": {
      "detection_method": "error_threshold",
      "detection_time": "2026-01-08T14:30:00.000Z",
      "problem_type": "service_unresponsive"
    },
    "healing_actions": [
      {
        "action": "circuit_breaker_opened",
        "time": "2026-01-08T14:30:00.500Z",
        "duration_ms": 100,
        "details": "After 5 consecutive timeouts"
      },
      {
        "action": "requests_failed_fast",
        "time": "2026-01-08T14:30:00.600Z",
        "duration_ms": 30000,
        "details": "Failed requests immediately for 30s"
      },
      {
        "action": "health_check_passed",
        "time": "2026-01-08T14:30:30.600Z",
        "duration_ms": 150
      },
      {
        "action": "circuit_breaker_half_open",
        "time": "2026-01-08T14:30:30.750Z",
        "duration_ms": 50
      },
      {
        "action": "test_request_succeeded",
        "time": "2026-01-08T14:30:30.800Z",
        "duration_ms": 234
      },
      {
        "action": "circuit_breaker_closed",
        "time": "2026-01-08T14:30:31.034Z",
        "duration_ms": 50
      }
    ],
    "healing_outcome": "success",
    "time_to_detection_ms": 5000,
    "time_to_mitigation_ms": 500,
    "time_to_recovery_ms": 31034
  },
  "recovery_tracking": {
    "recovery_strategy": "circuit_breaker_pattern",
    "recovery_outcome": "full_recovery",
    "recovery_confidence": 0.98
  },
  "degradation_state": {
    "current_state": "operational",
    "previous_state": "degraded_functional"
  }
}
```

#### Pattern B: Automatic Scaling
```json
{
  "event_type": "workflow.self_healing",
  "error_class": "system.cpu_saturation.degradation",
  "self_healing_metadata": {
    "problem_detected": {
      "detection_method": "resource_monitor",
      "detection_time": "2026-01-08T14:30:00.000Z",
      "problem_type": "resource_exhaustion"
    },
    "healing_actions": [
      {
        "action": "cpu_threshold_exceeded",
        "time": "2026-01-08T14:30:00.000Z",
        "details": "CPU usage: 92% for 2 minutes"
      },
      {
        "action": "autoscaler_triggered",
        "time": "2026-01-08T14:30:05.000Z",
        "duration_ms": 5000
      },
      {
        "action": "new_instances_launched",
        "time": "2026-01-08T14:30:45.000Z",
        "duration_ms": 40000,
        "details": "Scaled from 4 to 6 instances"
      },
      {
        "action": "load_redistributed",
        "time": "2026-01-08T14:30:50.000Z",
        "duration_ms": 5000
      },
      {
        "action": "cpu_normalized",
        "time": "2026-01-08T14:31:00.000Z",
        "details": "CPU usage: 68%"
      }
    ],
    "healing_outcome": "success",
    "time_to_detection_ms": 120000,
    "time_to_mitigation_ms": 5000,
    "time_to_recovery_ms": 60000,
    "user_impact_prevented": {
      "estimated_affected_users_without_healing": 1000,
      "actual_affected_users": 0,
      "prevented_severity": "medium",
      "actual_severity": "none"
    }
  }
}
```

#### Pattern C: Cache Rebuild After Eviction
```json
{
  "event_type": "workflow.self_healing",
  "error_class": "data.cache_miss.soft_failure",
  "self_healing_metadata": {
    "problem_detected": {
      "detection_method": "anomaly_detection",
      "detection_time": "2026-01-08T14:30:00.000Z",
      "problem_type": "performance_degradation"
    },
    "healing_actions": [
      {
        "action": "cache_miss_rate_spike_detected",
        "time": "2026-01-08T14:30:00.000Z",
        "details": "Cache miss rate: 87% (baseline: 5%)"
      },
      {
        "action": "memory_pressure_identified",
        "time": "2026-01-08T14:30:01.000Z",
        "details": "Memory usage: 94%, evictions in last 5m: 45,000"
      },
      {
        "action": "prioritized_cache_warming_initiated",
        "time": "2026-01-08T14:30:02.000Z",
        "duration_ms": 15000,
        "details": "Loaded top 1000 hot keys"
      },
      {
        "action": "cache_hit_rate_restored",
        "time": "2026-01-08T14:30:17.000Z",
        "details": "Cache hit rate: 89%"
      },
      {
        "action": "background_cache_warming_completed",
        "time": "2026-01-08T14:32:00.000Z",
        "duration_ms": 120000,
        "details": "Full cache rebuild complete"
      }
    ],
    "healing_outcome": "success",
    "time_to_detection_ms": 30000,
    "time_to_mitigation_ms": 17000,
    "time_to_recovery_ms": 137000
  }
}
```

---

## 6. Integration Guidelines

### 6.1 When to Include degradation_state

Include `degradation_state` when:
- System is not operating in fully operational mode
- A failure occurred (hard or soft)
- System is actively degrading performance/quality
- Recovery is in progress
- System just recovered (transitional event)

**Do NOT include** for:
- Normal operational events with no degradation
- Informational events
- Successful operations with no fallback

### 6.2 When to Include retry_tracking

Include `retry_tracking` when:
- Any retry was attempted (even 1 retry)
- Final outcome depended on retry logic
- Understanding retry behavior is important for debugging

### 6.3 When to Include recovery_tracking

Include `recovery_tracking` when:
- System initiated recovery process (automatic or manual)
- State transition involved recovery actions
- Circuit breaker state changed
- Fallback mechanism activated/deactivated

### 6.4 When to Include self_healing_metadata

Include `self_healing_metadata` when:
- System detected problem autonomously
- System took corrective action without human intervention
- Want to track effectiveness of self-healing mechanisms
- Need to measure time-to-detection and time-to-mitigation

### 6.5 Event Type Selection

| Degradation Type | Recommended event_type | Required Fields |
|------------------|------------------------|-----------------|
| Hard Failure | `failure.hard` | error_class, degradation_state, user_impact |
| Soft Failure | `failure.soft` | error_class, degradation_state, fallback details |
| Graceful Degradation | `workflow.degradation` | degradation_state, degradation_actions |
| Silent Degradation | `validation.quality_degradation` | degradation_state, quality_metrics, detection_lag |
| Self-Healing | `workflow.self_healing` | self_healing_metadata, recovery_tracking |
| Recovery Complete | `workflow.recovery` | recovery_tracking, degradation_state (transition) |

---

## 7. Validation Rules

### 7.1 Degradation State Validation

1. **State Consistency**:
   - `current_state` must differ from `previous_state` (or event is informational only)
   - State transitions must follow allowed patterns (see section 2.3)

2. **Temporal Consistency**:
   - `transition_time` ≤ event `timestamp`
   - `detection_time` ≥ `transition_time` (for silent degradation)
   - `detection_lag_ms` = `detection_time` - `transition_time`

3. **Field Requirements**:
   - If `fallback_active: true`, must include `fallback_mechanism`
   - If `current_state: "degraded_silent"`, should include `detection_lag_ms`
   - If `core_functionality_preserved: false`, `user_impact.severity` should be ≥ "warning"

### 7.2 Retry Tracking Validation

1. **Retry Count Consistency**:
   - `retry_outcomes.length` = `retry_count` + 1 (initial attempt + retries)
   - `retry_delays_ms.length` = `retry_count` (delays before retries, not before first attempt)

2. **Timing Consistency**:
   - `total_retry_time_ms` ≥ sum(`retry_outcomes[*].duration_ms`) + sum(`retry_delays_ms`)
   - If `final_outcome: "success"`, last `retry_outcomes` entry must have `outcome: "success"`

3. **Retry Strategy**:
   - For `exponential_backoff`: each delay should be ≥ previous delay (within jitter tolerance)
   - For `fixed_delay`: all delays should be approximately equal

### 7.3 Recovery Tracking Validation

1. **Temporal Consistency**:
   - `recovery_completed` ≥ `recovery_initiated`
   - `recovery_duration_ms` = `recovery_completed` - `recovery_initiated`

2. **State Consistency**:
   - `pre_recovery_state` must be degraded or failed state
   - If `recovery_outcome: "full_recovery"`, `post_recovery_state` should be "operational"
   - If `recovery_outcome: "partial_recovery"`, `post_recovery_state` should be "degraded_functional"

3. **Confidence Consistency**:
   - If `recovery_outcome: "full_recovery"`, `recovery_confidence` should be ≥ 0.8
   - If `recovery_outcome: "failed"`, `recovery_confidence` should be ≤ 0.3

### 7.4 Self-Healing Validation

1. **Timing Consistency**:
   - `time_to_detection_ms` = time between problem start and `problem_detected.detection_time`
   - `time_to_mitigation_ms` = time between detection and first healing action
   - `time_to_recovery_ms` = time between detection and final healing action

2. **Action Ordering**:
   - `healing_actions` must be in chronological order
   - Each action's `time` must be ≥ previous action's `time`

3. **Outcome Consistency**:
   - If `healing_outcome: "success"`, final degradation_state should be "operational" or "degraded_functional"
   - If `healing_outcome: "failed"`, final degradation_state should be "degraded_critical" or "failed"

---

## 8. Query Patterns for Analysis

### 8.1 Self-Healing Effectiveness

```sql
-- Calculate self-healing success rate
SELECT 
  error_class,
  COUNT(*) as total_healing_attempts,
  SUM(CASE WHEN self_healing_metadata.healing_outcome = 'success' THEN 1 ELSE 0 END) as successful_healings,
  AVG(self_healing_metadata.time_to_recovery_ms) as avg_recovery_time_ms,
  AVG(self_healing_metadata.user_impact_prevented.estimated_affected_users_without_healing 
      - self_healing_metadata.user_impact_prevented.actual_affected_users) as avg_users_saved
FROM sts_events
WHERE event_type = 'workflow.self_healing'
GROUP BY error_class
ORDER BY total_healing_attempts DESC;
```

### 8.2 Silent Degradation Detection Lag

```sql
-- Find silent degradations with longest detection delays
SELECT 
  event_id,
  timestamp,
  error_class,
  degradation_state.detection_lag_ms / 1000.0 / 60.0 as detection_lag_minutes,
  degradation_state.quality_metrics.degradation_percent,
  user_impact.affected_users
FROM sts_events
WHERE degradation_state.current_state = 'degraded_silent'
  AND degradation_state.detection_lag_ms > 300000  -- > 5 minutes
ORDER BY degradation_state.detection_lag_ms DESC
LIMIT 20;
```

### 8.3 Retry Effectiveness by Strategy

```sql
-- Compare retry strategies
SELECT 
  retry_tracking.retry_strategy,
  COUNT(*) as total_retries,
  AVG(retry_tracking.retry_count) as avg_retry_attempts,
  SUM(CASE WHEN retry_tracking.final_outcome = 'success' THEN 1 ELSE 0 END) as success_count,
  AVG(retry_tracking.total_retry_time_ms) as avg_retry_time_ms,
  AVG(retry_tracking.retry_count) * 100.0 / COUNT(*) as retry_efficiency
FROM sts_events
WHERE retry_tracking IS NOT NULL
GROUP BY retry_tracking.retry_strategy
ORDER BY success_count DESC;
```

### 8.4 Degradation State Transitions

```sql
-- Track state transitions over time
SELECT 
  DATE_TRUNC('hour', timestamp) as hour,
  degradation_state.previous_state,
  degradation_state.current_state,
  COUNT(*) as transition_count,
  AVG(EXTRACT(EPOCH FROM timestamp - degradation_state.transition_time)) as avg_reporting_delay_seconds
FROM sts_events
WHERE degradation_state IS NOT NULL
GROUP BY hour, degradation_state.previous_state, degradation_state.current_state
ORDER BY hour DESC, transition_count DESC;
```

### 8.5 Fallback Mechanism Effectiveness

```sql
-- Evaluate fallback mechanisms
SELECT 
  degradation_state.fallback_mechanism,
  COUNT(*) as usage_count,
  AVG(confidence) as avg_confidence_with_fallback,
  AVG(latency.total_ms) as avg_latency_ms,
  SUM(CASE WHEN user_impact.severity IN ('critical', 'high') THEN 1 ELSE 0 END) as high_impact_count
FROM sts_events
WHERE degradation_state.fallback_active = true
GROUP BY degradation_state.fallback_mechanism
ORDER BY usage_count DESC;
```

---

## 9. Best Practices

### 9.1 Emit Events at Key Moments

1. **Degradation Detection**: Emit immediately when degradation detected
2. **Recovery Initiation**: Emit when recovery process starts
3. **Recovery Completion**: Emit when recovery finishes (success or failure)
4. **State Transitions**: Emit for every significant state change

### 9.2 Capture Sufficient Context

- Include what triggered degradation/failure
- Document all recovery actions taken
- Record timing information accurately
- Capture quality/performance metrics before and after

### 9.3 Balance Detail vs Overhead

- Full retry tracking for critical paths
- Sampled retry tracking for high-volume operations
- Always track final outcome even if omitting intermediate retries
- Self-healing metadata for autonomous recovery only

### 9.4 Use Appropriate Confidence Values

- Lower confidence during degradation (0.3-0.7)
- Increase confidence after successful recovery (0.8-0.95)
- Very low confidence for failed recovery (0.1-0.3)
- Recovery confidence separate from operation confidence

### 9.5 Integrate with Existing Monitoring

- Use degradation_state for automated alerting
- Track recovery_tracking for SLA compliance
- Monitor self_healing_metadata for system health trends
- Correlate with traditional metrics (CPU, memory, latency)

---

## 10. Summary

This extension provides:

✅ **Four distinct failure modes**: Hard, soft, graceful, silent  
✅ **Seven-state degradation model**: Operational → Degraded → Failed → Recovering → Recovered  
✅ **Retry tracking**: Strategy, attempts, delays, outcomes  
✅ **Recovery tracking**: Actions, timing, confidence, outcome  
✅ **Self-healing telemetry**: Detection, mitigation, recovery with impact analysis  
✅ **Expanded error classes**: With failure mode qualifiers  
✅ **Validation rules**: 15+ consistency checks  
✅ **Query patterns**: 5 common analysis queries  

Integration points:
- `error_class` extended with `.soft_failure`, `.hard_failure`, `.degradation`, `.silent_degradation` qualifiers
- `degradation_state` added as optional root field
- `retry_tracking` added as optional root field
- `recovery_tracking` added as optional root field
- `self_healing_metadata` added for autonomous recovery events
- `event_type` extended with `workflow.self_healing`, `workflow.recovery`, `workflow.degradation`

This enables comprehensive tracking of system resilience, recovery effectiveness, and self-healing capabilities.