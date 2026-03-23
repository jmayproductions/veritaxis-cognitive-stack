# System Telemetry Standard (STS-001) - Latency and Performance Measurement

## Overview

The STS-001 latency schema provides standardized, low-overhead performance measurement for all event types, supporting single-step operations, multi-step workflows, and async/parallel execution patterns.

## Design Principles

1. **Hierarchical Granularity**: Optional detailed breakdown for performance debugging
2. **Automatic Aggregation**: Parent latencies auto-calculated from children
3. **Async-Aware**: Support for concurrent and parallel operations
4. **Low Overhead**: Millisecond precision without expensive clock calls
5. **Graceful Degradation**: Partial data acceptable; estimated values clearly marked

## Latency Field Schema

### Complete Latency Structure
```json
{
  "latency": {
    "total_ms": 1247.3,
    "processing_ms": 892.1,
    "wait_ms": 355.2,
    "breakdown": {
      "phase_name": 234.5,
      "service_call": 612.6
    },
    "components": [
      {
        "component_id": "comp_001",
        "component_name": "database_query",
        "duration_ms": 612.6,
        "type": "io",
        "start_offset_ms": 45.2,
        "parallel_with": ["comp_002"],
        "blocked_by": ["comp_001"]
      }
    ],
    "async_summary": {
      "max_component_duration_ms": 612.6,
      "parallelism_factor": 1.2,
      "sequential_equivalent_ms": 1523.1,
      "parallelization_efficiency": 0.82
    },
    "precision": "millisecond",
    "measurement_method": "wall_clock",
    "estimated": false,
    "confidence": 0.98
  }
}
```

### Root Latency Object

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["total_ms"],
  "properties": {
    "total_ms": {
      "type": "number",
      "minimum": 0,
      "description": "Total wall-clock time from start to completion in milliseconds"
    },
    "processing_ms": {
      "type": "number",
      "minimum": 0,
      "description": "Time spent in active computation/processing (excludes I/O and wait)"
    },
    "wait_ms": {
      "type": "number",
      "minimum": 0,
      "description": "Time spent waiting for external resources, I/O completion, queues, human input, or other operations. Includes both I/O and queue time."
    },
    "breakdown": {
      "type": "object",
      "patternProperties": {
        "^[a-zA-Z0-9_\\-\\.]+$": {
          "type": "number",
          "minimum": 0
        }
      },
      "description": "Named phase-level breakdown of total_ms. Keys are semantic phase names. Sum may not equal total_ms if phases overlap."
    },
    "components": {
      "type": "array",
      "items": {"$ref": "#/definitions/Component"},
      "description": "Detailed component-level measurements for multi-step workflows"
    },
    "async_summary": {
      "type": "object",
      "properties": {
        "max_component_duration_ms": {
          "type": "number",
          "minimum": 0,
          "description": "Duration of longest-running component"
        },
        "parallelism_factor": {
          "type": "number",
          "minimum": 0.0,
          "description": "Ratio of sequential_equivalent to total_ms (indicates parallelization)"
        },
        "sequential_equivalent_ms": {
          "type": "number",
          "minimum": 0,
          "description": "Total time if all components ran sequentially"
        },
        "parallelization_efficiency": {
          "type": "number",
          "minimum": 0.0,
          "maximum": 1.0,
          "description": "Actual speedup / theoretical maximum (parallelism_factor / num_parallel_components)"
        }
      },
      "description": "Summary metrics for parallel/async operations"
    },
    "precision": {
      "type": "string",
      "enum": ["millisecond", "microsecond", "nanosecond"],
      "default": "millisecond",
      "description": "Precision of time measurements"
    },
    "measurement_method": {
      "type": "string",
      "enum": ["wall_clock", "cpu_time", "hybrid"],
      "default": "wall_clock",
      "description": "How time was measured"
    },
    "estimated": {
      "type": "boolean",
      "default": false,
      "description": "Whether latency values are estimated due to missing instrumentation"
    },
    "confidence": {
      "type": "number",
      "minimum": 0.0,
      "maximum": 1.0,
      "description": "Confidence in latency accuracy (1.0 = measured directly, <1.0 = inferred or estimated)"
    },
    "notes": {
      "type": "string",
      "maxLength": 500,
      "description": "Additional notes about latency measurement or anomalies"
    }
  },
  "definitions": {
    "Component": {
      "type": "object",
      "required": ["component_id", "duration_ms"],
      "properties": {
        "component_id": {
          "type": "string",
          "pattern": "^[a-zA-Z0-9_\\-]{1,64}$",
          "description": "Unique identifier for this component within the event"
        },
        "component_name": {
          "type": "string",
          "description": "Human-readable component name"
        },
        "duration_ms": {
          "type": "number",
          "minimum": 0,
          "description": "Time spent in this component"
        },
        "type": {
          "type": "string",
          "enum": ["compute", "io", "wait", "queue", "network", "human", "unknown"],
          "description": "Classification of component time"
        },
        "start_offset_ms": {
          "type": "number",
          "minimum": 0,
          "description": "Milliseconds after event start when this component began"
        },
        "end_offset_ms": {
          "type": "number",
          "minimum": 0,
          "description": "Milliseconds after event start when this component ended"
        },
        "parallel_with": {
          "type": "array",
          "items": {"type": "string", "pattern": "^[a-zA-Z0-9_\\-]{1,64}$"},
          "description": "IDs of components that ran in parallel with this one"
        },
        "blocked_by": {
          "type": "array",
          "items": {"type": "string", "pattern": "^[a-zA-Z0-9_\\-]{1,64}$"},
          "description": "IDs of components that blocked this one (dependencies)"
        },
        "retry_count": {
          "type": "integer",
          "minimum": 0,
          "description": "Number of retries for this component"
        },
        "resource_metrics": {
          "type": "object",
          "properties": {
            "cpu_percent": {"type": "number", "minimum": 0, "maximum": 100},
            "memory_mb": {"type": "number", "minimum": 0},
            "memory_peak_mb": {"type": "number", "minimum": 0},
            "io_reads": {"type": "integer", "minimum": 0},
            "io_writes": {"type": "integer", "minimum": 0}
          },
          "description": "Optional resource utilization during component execution"
        },
        "status": {
          "type": "string",
          "enum": ["success", "partial", "timeout", "aborted", "failed"],
          "description": "Completion status of this component"
        }
      }
    }
  }
}
```

## Latency Classification

### Time Categories

#### `compute` - Active CPU Processing
**Definition**: CPU cycles spent on computational work
**Examples**:
- Algorithm execution (sorting, hashing, encryption)
- Model inference (excluding I/O)
- Data transformation and manipulation
- JSON serialization/deserialization

**Measurement**: CPU time or wall-clock for single-threaded operations

#### `io` - Input/Output Operations
**Definition**: Time spent reading/writing data to storage or network
**Includes**:
- Database queries (network round-trip + execution)
- File I/O (disk reads/writes)
- Network requests (HTTP, RPC calls)
- Cache lookups

**Measurement**: Wall-clock from request initiation to response completion

#### `wait` - Idle Time Waiting for Resources
**Definition**: Time spent waiting for external operations to complete
**Includes**:
- Queue waits (job scheduler, thread pool)
- Lock contention waits
- Rate limiter delays
- Human response timeouts
- Upstream service backpressure

**Measurement**: Wall-clock from wait start to resumption

#### `queue` - Explicit Queue Time
**Definition**: Time spent in a queue before processing begins
**Examples**:
- Job queue before processing
- API rate limiter queue
- Scheduler queue before execution

**Measurement**: Wall-clock from entry to start of actual work

#### `network` - Network Round-Trip Time
**Definition**: Time for network transmission (included in `io` but can be separately tracked)
**Examples**:
- RTT for API calls
- Data transfer time
- Network latency

**Measurement**: Wall-clock from transmission to response receipt

#### `human` - Human Decision/Input Time
**Definition**: Time waiting for human interaction
**Examples**:
- Approval workflows
- Manual escalation handling
- User input timeouts

**Measurement**: Wall-clock from request to response

#### `unknown` - Unclassified Wait Time
**Definition**: Time that cannot be classified into other categories
**Usage**: When instrumentation is insufficient to categorize

## Latency Calculation Rules

### Total Latency Calculation

#### Sequential Operations
```
total_ms = sum(all_component_durations)
```

#### Parallel Operations
```
total_ms = max(all_component_durations)
sequential_equivalent = sum(all_component_durations)
parallelism_factor = sequential_equivalent / total_ms
```

### Processing vs Wait Calculation

#### Perfect Attribution
```
processing_ms = sum(compute components)
wait_ms = sum(io, queue, wait, network, human components)
total_ms = processing_ms + max(parallel_wait_durations)
```

#### Simplified Attribution (When Details Unavailable)
```
processing_ms = total_ms - wait_ms
```

### Aggregation Rules

#### Multi-Step Workflow Aggregation
1. **Component Duration**: Sum of all component durations
   ```
   component_total = sum(each component's duration)
   ```

2. **Parallel Adjustment**: Use maximum of parallel groups
   ```
   if components are parallel:
       parallel_duration = max(duration of components in group)
   else:
       sequential_duration = sum(duration of components in group)
   ```

3. **Total Calculation**:
   ```
   total_ms = sum of:
     - sequential_duration for each sequential group
     - parallel_duration for each parallel group
   ```

#### Async Operation Handling
```
For async components that don't block:
- Include in sequential_equivalent for accounting
- Exclude from critical path (total_ms)
- Mark explicitly with fire_and_forget: true
```

### Timing Precision Standards

| Precision | Use Case | Min Overhead |
|-----------|----------|--------------|
| **millisecond** | APIs, workflows, user-facing systems | ✅ Recommended |
| **microsecond** | Low-latency systems, RPC layers | ⚠️ Higher overhead |
| **nanosecond** | CPU-level profiling only | ❌ Very high overhead |

**Default**: Millisecond precision with confidence indicators

## Handling Partial and Aborted Workflows

### Partial Completion

#### Scenario: Some Steps Completed, Others Skipped
```json
{
  "latency": {
    "total_ms": 345.2,
    "processing_ms": 120.5,
    "wait_ms": 224.7,
    "components": [
      {
        "component_id": "step_001",
        "component_name": "validation",
        "duration_ms": 12.3,
        "status": "success"
      },
      {
        "component_id": "step_002",
        "component_name": "processing",
        "duration_ms": 108.2,
        "status": "success"
      },
      {
        "component_id": "step_003",
        "component_name": "enrichment",
        "duration_ms": 224.7,
        "status": "timeout",
        "notes": "Aborted after timeout threshold"
      }
    ],
    "notes": "Workflow aborted at step 3 due to timeout. Total reflects actual execution time."
  }
}
```

### Aborted Workflows

#### Rules for Aborted Operations
1. **Include actual execution time** up to abort point
2. **Mark status** as `timeout`, `aborted`, or `failed`
3. **Document abort reason** in component notes
4. **Calculate partial processing/wait** for completed components only

#### Example: Timeout During I/O
```json
{
  "latency": {
    "total_ms": 30012.1,
    "processing_ms": 45.3,
    "wait_ms": 29966.8,
    "components": [
      {
        "component_id": "compute_phase",
        "component_name": "data_preparation",
        "duration_ms": 45.3,
        "type": "compute",
        "status": "success"
      },
      {
        "component_id": "io_phase",
        "component_name": "remote_api_call",
        "duration_ms": 30012.1,
        "type": "io",
        "start_offset_ms": 45.3,
        "status": "timeout",
        "notes": "Aborted after 30s timeout threshold"
      }
    ],
    "notes": "Operation timed out during I/O phase. Latency includes full timeout duration."
  }
}
```

### Retry Scenarios

#### Retried Component Latency
```json
{
  "component_id": "flaky_api_call",
  "component_name": "external_api",
  "duration_ms": 5234.2,
  "type": "io",
  "retry_count": 2,
  "notes": "First attempt failed after 2s, second attempt failed after 1.5s, third attempt succeeded after 1.7s"
}
```

**Calculation Rule**: `duration_ms` includes all retry attempts
- Sum of all attempts (including failures)
- Not just the successful attempt

## Low-Overhead Implementation Guidelines

### Minimal Instrumentation (Required)
```
1. Record event start timestamp (1 clock read)
2. Record event end timestamp (1 clock read)
3. Calculate total_ms = end - start

Cost: ~2 microseconds overhead, negligible for most operations
```

### Standard Instrumentation (Recommended)
```
1. Event start timestamp
2. For each major phase:
   - Phase start/end timestamp
3. Event end timestamp
4. Calculate phase durations and sum

Cost: ~5-10 microseconds overhead depending on phase count
```

### Detailed Instrumentation (Optional, For Debugging)
```
1. Standard instrumentation above, plus
2. For each component:
   - Component start/end timestamp
   - Resource metrics (CPU%, memory, I/O count)
3. Dependency tracking

Cost: ~50-100 microseconds overhead
```

### Sampling Strategy for High-Frequency Events
```
1. Always record total_ms
2. Detailed breakdown only for:
   - Slow events (>500ms)
   - Random sampling (1/1000)
   - On-demand via configuration

Recommendation: Always sample based on event_type and severity
```

## Aggregation Across Events

### Workflow-Level Aggregation
When combining latencies from multiple events in a workflow:

```json
{
  "workflow_latency": {
    "total_ms": 5234.1,
    "events": [
      {
        "event_id": "evt_001",
        "event_type": "validation",
        "duration_ms": 234.5,
        "start_offset_ms": 0
      },
      {
        "event_id": "evt_002",
        "event_type": "processing",
        "duration_ms": 4567.3,
        "start_offset_ms": 234.5,
        "blocked_by": ["evt_001"]
      },
      {
        "event_id": "evt_003",
        "event_type": "output_generation",
        "duration_ms": 432.3,
        "start_offset_ms": 4801.8,
        "blocked_by": ["evt_002"]
      }
    ],
    "calculation": "sequential"
  }
}
```

### Parallel Event Aggregation
```json
{
  "parallel_workflow": {
    "total_ms": 4567.3,
    "events": [
      {
        "event_id": "evt_001",
        "event_type": "parallel_task_a",
        "duration_ms": 2345.2,
        "start_offset_ms": 0
      },
      {
        "event_id": "evt_002",
        "event_type": "parallel_task_b",
        "duration_ms": 4567.3,
        "start_offset_ms": 0
      }
    ],
    "calculation": "parallel",
    "parallelism_factor": 1.51
  }
}
```

## Performance Analysis Queries

### Query Examples

#### "What's the P95 latency for database queries?"
```
SELECT percentile(latency.wait_ms, 95) 
FROM events 
WHERE event_type = 'database_query'
```

#### "Which component is the bottleneck?"
```
SELECT component_name, AVG(duration_ms) as avg_duration
FROM events, event.latency.components
WHERE event_type = 'workflow'
GROUP BY component_name
ORDER BY avg_duration DESC
```

#### "What's the parallelization efficiency?"
```
SELECT 
  AVG(async_summary.parallelization_efficiency) as efficiency
FROM events
WHERE async_summary.parallelism_factor > 1.0
```

#### "How much time is wasted on I/O?"
```
SELECT 
  SUM(wait_ms) / SUM(total_ms) * 100 as io_percentage
FROM events
WHERE event_type = 'api_request'
```

## Validation Rules

Before emitting telemetry:

- [ ] `total_ms` ≥ 0
- [ ] If `processing_ms` and `wait_ms` both present: `processing_ms + wait_ms` ≤ `total_ms` × 1.05 (allow 5% margin for measurement error)
- [ ] For sequential components: `sum(durations)` ≤ `total_ms` × 1.05
- [ ] For parallel components: `max(durations)` ≤ `total_ms` × 1.05
- [ ] All `start_offset_ms` < `end_offset_ms`
- [ ] All component durations > 0
- [ ] `parallelism_factor` ≥ 1.0 (can't do better than sequential)
- [ ] `parallelization_efficiency` ≤ 1.0
- [ ] If `estimated: true`, `confidence` < 1.0
- [ ] `blocked_by` references point to actual components
- [ ] No circular dependencies in `blocked_by` chains