# STS-001 Latency Examples - Multi-Agent Pipeline

## Example 1: Sequential Multi-Agent Research Pipeline

### Scenario
A research automation pipeline with 4 agents working sequentially:
1. **Research Agent**: Searches knowledge base (I/O bound)
2. **Analysis Agent**: Analyzes search results (compute bound)
3. **Synthesis Agent**: Combines findings into report (compute bound)
4. **Review Agent**: Final review and validation (mixed)

### Telemetry Event
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T14:32:15.678Z",
  "event_id": "evt_research_pipeline_001",
  "event_type": "workflow.step",
  "confidence": 0.92,
  "decision_path": {
    "path_id": "dp_research_pipeline_001",
    "execution_mode": "deterministic",
    "steps": [
      {
        "step_id": "s001",
        "step_type": "output_generation",
        "reasoning": "Pipeline initialized with research parameters"
      }
    ]
  },
  "latency": {
    "total_ms": 8942.3,
    "processing_ms": 4123.7,
    "wait_ms": 4818.6,
    "breakdown": {
      "research_agent": 2345.2,
      "analysis_agent": 1234.5,
      "synthesis_agent": 2987.3,
      "review_agent": 1375.3
    },
    "components": [
      {
        "component_id": "agent_research",
        "component_name": "Research Agent - Knowledge Base Search",
        "duration_ms": 2345.2,
        "type": "io",
        "start_offset_ms": 0,
        "end_offset_ms": 2345.2,
        "status": "success",
        "resource_metrics": {
          "io_reads": 47,
          "io_writes": 0,
          "memory_mb": 156.4
        }
      },
      {
        "component_id": "agent_analysis",
        "component_name": "Analysis Agent - Result Evaluation",
        "duration_ms": 1234.5,
        "type": "compute",
        "start_offset_ms": 2345.2,
        "end_offset_ms": 3579.7,
        "status": "success",
        "blocked_by": ["agent_research"],
        "resource_metrics": {
          "cpu_percent": 89.2,
          "memory_mb": 234.7,
          "memory_peak_mb": 312.1
        }
      },
      {
        "component_id": "agent_synthesis",
        "component_name": "Synthesis Agent - Report Generation",
        "duration_ms": 2987.3,
        "type": "compute",
        "start_offset_ms": 3579.7,
        "end_offset_ms": 6567.0,
        "status": "success",
        "blocked_by": ["agent_analysis"],
        "resource_metrics": {
          "cpu_percent": 76.4,
          "memory_mb": 289.3,
          "memory_peak_mb": 445.2
        }
      },
      {
        "component_id": "agent_review",
        "component_name": "Review Agent - Validation & Format",
        "duration_ms": 1375.3,
        "type": "compute",
        "start_offset_ms": 6567.0,
        "end_offset_ms": 7942.3,
        "status": "success",
        "blocked_by": ["agent_synthesis"],
        "resource_metrics": {
          "cpu_percent": 65.1,
          "memory_mb": 198.5,
          "memory_peak_mb": 267.8
        }
      },
      {
        "component_id": "final_io",
        "component_name": "Output Persistence",
        "duration_ms": 1000.0,
        "type": "io",
        "start_offset_ms": 7942.3,
        "end_offset_ms": 8942.3,
        "status": "success",
        "blocked_by": ["agent_review"],
        "resource_metrics": {
          "io_writes": 3
        }
      }
    ],
    "precision": "millisecond",
    "measurement_method": "wall_clock",
    "estimated": false,
    "confidence": 0.99,
    "notes": "All agents completed successfully with no retries. Sequential execution as designed."
  },
  "error_class": "none",
  "user_impact": {
    "severity": "none",
    "affected_users": 0
  },
  "context": {
    "workflow_id": "research_pipeline_batch_001",
    "environment": "production"
  },
  "metadata": {
    "source_system": "research-automation-service",
    "source_version": "2.3.1",
    "tags": {
      "pipeline_type": "sequential_agents",
      "agent_count": 4,
      "total_agents": 4
    }
  }
}
```

### Analysis
- **Total latency**: 8.94 seconds
- **Processing**: 4.12 seconds (compute agents)
- **Wait**: 4.82 seconds (I/O operations)
- **Bottleneck**: Synthesis agent (2.99s) - longest compute phase
- **I/O overhead**: 53.9% of total time
- **Sequential dependency**: Each agent waits for previous to complete

---

## Example 2: Parallel Multi-Agent Data Processing Pipeline

### Scenario
Data processing pipeline with parallel agents:
- **Main coordinator**: Orchestrates parallel work
- **Agent A**: Text normalization (parallel)
- **Agent B**: Tokenization (parallel)
- **Agent C**: Feature extraction (parallel)
- **Aggregator**: Combines all results (sequential)

### Telemetry Event
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T15:47:22.234Z",
  "event_id": "evt_parallel_pipeline_002",
  "event_type": "workflow.step",
  "confidence": 0.95,
  "latency": {
    "total_ms": 2456.7,
    "processing_ms": 3421.2,
    "wait_ms": 1234.5,
    "breakdown": {
      "dispatch_overhead": 12.3,
      "agent_a_normalization": 2134.5,
      "agent_b_tokenization": 1876.2,
      "agent_c_feature_extraction": 3421.2,
      "aggregation": 456.7,
      "result_serialization": 234.5
    },
    "components": [
      {
        "component_id": "dispatch",
        "component_name": "Dispatch Work to Agents",
        "duration_ms": 12.3,
        "type": "compute",
        "start_offset_ms": 0,
        "end_offset_ms": 12.3,
        "status": "success"
      },
      {
        "component_id": "agent_a",
        "component_name": "Agent A - Text Normalization",
        "duration_ms": 2134.5,
        "type": "compute",
        "start_offset_ms": 12.3,
        "end_offset_ms": 2146.8,
        "parallel_with": ["agent_b", "agent_c"],
        "status": "success",
        "resource_metrics": {
          "cpu_percent": 92.1,
          "memory_mb": 234.5,
          "memory_peak_mb": 312.3
        }
      },
      {
        "component_id": "agent_b",
        "component_name": "Agent B - Tokenization",
        "duration_ms": 1876.2,
        "type": "compute",
        "start_offset_ms": 12.3,
        "end_offset_ms": 1888.5,
        "parallel_with": ["agent_a", "agent_c"],
        "status": "success",
        "resource_metrics": {
          "cpu_percent": 87.6,
          "memory_mb": 189.2,
          "memory_peak_mb": 267.8
        }
      },
      {
        "component_id": "agent_c",
        "component_name": "Agent C - Feature Extraction",
        "duration_ms": 3421.2,
        "type": "compute",
        "start_offset_ms": 12.3,
        "end_offset_ms": 3433.5,
        "parallel_with": ["agent_a", "agent_b"],
        "status": "success",
        "resource_metrics": {
          "cpu_percent": 94.3,
          "memory_mb": 567.8,
          "memory_peak_mb": 734.1
        }
      },
      {
        "component_id": "synchronization_barrier",
        "component_name": "Wait for All Agents - Synchronization",
        "duration_ms": 1567.8,
        "type": "wait",
        "start_offset_ms": 3433.5,
        "end_offset_ms": 5001.3,
        "notes": "Waiting for slowest agent (C) to complete all chunks. Agents A and B idle."
      },
      {
        "component_id": "aggregator",
        "component_name": "Aggregator - Combine Results",
        "duration_ms": 456.7,
        "type": "compute",
        "start_offset_ms": 5001.3,
        "end_offset_ms": 5458.0,
        "blocked_by": ["agent_a", "agent_b", "agent_c"],
        "status": "success",
        "resource_metrics": {
          "cpu_percent": 67.2,
          "memory_mb": 823.4,
          "memory_peak_mb": 1024.1
        }
      },
      {
        "component_id": "serialization",
        "component_name": "Serialize Results",
        "duration_ms": 234.5,
        "type": "compute",
        "start_offset_ms": 5458.0,
        "end_offset_ms": 5692.5,
        "blocked_by": ["aggregator"],
        "status": "success"
      },
      {
        "component_id": "storage_write",
        "component_name": "Write to Storage",
        "duration_ms": 1234.5,
        "type": "io",
        "start_offset_ms": 5692.5,
        "end_offset_ms": 6927.0,
        "blocked_by": ["serialization"],
        "status": "success",
        "resource_metrics": {
          "io_writes": 12
        }
      }
    ],
    "async_summary": {
      "max_component_duration_ms": 3421.2,
      "parallelism_factor": 1.39,
      "sequential_equivalent_ms": 3421.2,
      "parallelization_efficiency": 0.46,
      "analysis": "Feature extraction (Agent C) is the critical path. Other agents complete much faster. Parallelization efficiency of 0.46 indicates room for better load balancing."
    },
    "precision": "millisecond",
    "measurement_method": "wall_clock",
    "estimated": false,
    "confidence": 0.98,
    "notes": "Parallel phase took 3.43s (agent C critical path). Serialization and storage I/O added 1.47s. Consider rebalancing work between agents A and C."
  },
  "error_class": "none",
  "user_impact": {
    "severity": "none",
    "affected_users": 0
  },
  "context": {
    "workflow_id": "parallel_batch_processing_001"
  },
  "metadata": {
    "source_system": "parallel-data-processor",
    "source_version": "3.1.2",
    "tags": {
      "pipeline_type": "parallel_agents",
      "agent_count": 3,
      "parallelism_factor": "1.39"
    }
  }
}
```

### Key Metrics
- **Total latency**: 2.46 seconds
- **Sequential equivalent**: 3.42 seconds (if no parallelism)
- **Parallelism factor**: 1.39x speedup
- **Efficiency**: 46% (room for improvement)
- **Critical path**: Agent C (3.42s)
- **Idle time**: 1.57s synchronization wait

---

## Example 3: Multi-Agent Pipeline with Retries and Partial Failure

### Scenario
An e-commerce order processing pipeline with:
- **Validation Agent**: Check order correctness
- **Inventory Agent**: Check stock availability (with retry)
- **Payment Agent**: Process payment (fails initially, then succeeds)
- **Fulfillment Agent**: Prepare shipment

### Telemetry Event
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T16:15:42.456Z",
  "event_id": "evt_order_pipeline_retry_003",
  "event_type": "workflow.step",
  "confidence": 0.88,
  "latency": {
    "total_ms": 12847.3,
    "processing_ms": 567.2,
    "wait_ms": 12280.1,
    "breakdown": {
      "validation": 234.5,
      "inventory_check": 3456.2,
      "payment_processing": 6234.1,
      "fulfillment": 2922.5
    },
    "components": [
      {
        "component_id": "validate_order",
        "component_name": "Validation Agent - Order Check",
        "duration_ms": 234.5,
        "type": "compute",
        "start_offset_ms": 0,
        "end_offset_ms": 234.5,
        "status": "success",
        "resource_metrics": {
          "cpu_percent": 45.2,
          "memory_mb": 123.4
        }
      },
      {
        "component_id": "inventory_check",
        "component_name": "Inventory Agent - Stock Verification",
        "duration_ms": 3456.2,
        "type": "io",
        "start_offset_ms": 234.5,
        "end_offset_ms": 3690.7,
        "status": "success",
        "blocked_by": ["validate_order"],
        "retry_count": 1,
        "notes": "First attempt failed due to temporary service unavailability. Retried successfully after 1.5s backoff.",
        "resource_metrics": {
          "io_reads": 23
        }
      },
      {
        "component_id": "payment_processing",
        "component_name": "Payment Agent - Transaction",
        "duration_ms": 6234.1,
        "type": "io",
        "start_offset_ms": 3690.7,
        "end_offset_ms": 9924.8,
        "status": "success",
        "blocked_by": ["inventory_check"],
        "retry_count": 1,
        "notes": "Initial payment attempt was declined due to fraud check. Resubmitted with additional verification data. Second attempt successful.",
        "resource_metrics": {
          "io_reads": 3,
          "io_writes": 2
        }
      },
      {
        "component_id": "fulfillment_prep",
        "component_name": "Fulfillment Agent - Shipment Preparation",
        "duration_ms": 2922.5,
        "type": "io",
        "start_offset_ms": 9924.8,
        "end_offset_ms": 12847.3,
        "status": "success",
        "blocked_by": ["payment_processing"],
        "resource_metrics": {
          "io_writes": 5
        }
      }
    ],
    "precision": "millisecond",
    "measurement_method": "wall_clock",
    "estimated": false,
    "confidence": 0.94,
    "notes": "Order processing completed successfully despite retries. Inventory service had temporary issues. Payment fraud check added significant latency (2x normal processing time)."
  },
  "error_class": "none",
  "user_impact": {
    "severity": "low",
    "affected_users": 1,
    "business_impact": "minor"
  },
  "context": {
    "workflow_id": "order_processing_20260108_abc123"
  },
  "metadata": {
    "source_system": "order-processing-service",
    "source_version": "4.2.1",
    "tags": {
      "pipeline_type": "order_fulfillment",
      "retry_count": 2,
      "order_value_tier": "high"
    }
  }
}
```

### Analysis
- **Total latency**: 12.85 seconds (much higher than normal)
- **Processing**: 0.57 seconds (minimal compute)
- **Wait**: 12.28 seconds (I/O and external service delays)
- **Payment bottleneck**: 6.23 seconds (fraud check delay)
- **Inventory retry**: 1.5s extra due to retry
- **Normal latency**: ~6 seconds without retries
- **Latency inflation**: +114% due to failure handling

---

## Example 4: Streaming Multi-Agent Pipeline (Partial Completion)

### Scenario
A real-time data stream processing pipeline that was interrupted mid-processing:
- **Ingest Agent**: Reading from stream (continuous)
- **Transform Agent**: Applying transformations (continuous)
- **Enrich Agent**: Adding metadata (interrupted)
- **Output Agent**: Writing results (not started)

### Telemetry Event
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T17:03:18.789Z",
  "event_id": "evt_stream_pipeline_interrupted_004",
  "event_type": "workflow.step",
  "confidence": 0.78,
  "latency": {
    "total_ms": 45832.1,
    "processing_ms": 12345.6,
    "wait_ms": 33486.5,
    "breakdown": {
      "ingest": 45832.1,
      "transform": 32456.7,
      "enrich": 8932.2,
      "output": 0
    },
    "components": [
      {
        "component_id": "ingest_agent",
        "component_name": "Ingest Agent - Stream Reading",
        "duration_ms": 45832.1,
        "type": "io",
        "start_offset_ms": 0,
        "end_offset_ms": 45832.1,
        "status": "partial",
        "notes": "Pipeline interrupted by administrator. Processed 1,234,567 records before interruption."
      },
      {
        "component_id": "transform_agent",
        "component_name": "Transform Agent - Data Processing",
        "duration_ms": 32456.7,
        "type": "compute",
        "start_offset_ms": 0,
        "end_offset_ms": 32456.7,
        "parallel_with": ["ingest_agent"],
        "status": "partial",
        "notes": "Processed same records as ingest due to streaming pipeline. Lag: ~13s"
      },
      {
        "component_id": "enrich_agent",
        "component_name": "Enrich Agent - Metadata Addition",
        "duration_ms": 8932.2,
        "type": "io",
        "start_offset_ms": 0,
        "end_offset_ms": 8932.2,
        "parallel_with": ["ingest_agent", "transform_agent"],
        "status": "partial",
        "notes": "Enrichment pipeline lagged behind transforms. Final lag: ~36s before interruption."
      },
      {
        "component_id": "output_agent",
        "component_name": "Output Agent - Result Writing",
        "duration_ms": 0,
        "type": "io",
        "start_offset_ms": 45832.1,
        "end_offset_ms": 45832.1,
        "status": "aborted",
        "notes": "Output agent never started. Records waiting in buffer."
      }
    ],
    "async_summary": {
      "max_component_duration_ms": 45832.1,
      "parallelism_factor": 1.0,
      "sequential_equivalent_ms": 45832.1,
      "parallelization_efficiency": 0.0,
      "notes": "Pipeline operates in streaming mode with continuous input. Parallelism factor not applicable."
    },
    "precision": "millisecond",
    "measurement_method": "wall_clock",
    "estimated": false,
    "confidence": 0.85,
    "notes": "Pipeline interrupted by administrator at T+45.8s. 1,234,567 records processed before interruption. ~300,000 records in flight and buffered when stopped. Enrich agent lagged significantly behind ingest agent."
  },
  "error_class": "none",
  "user_impact": {
    "severity": "medium",
    "affected_users": 1,
    "business_impact": "moderate",
    "degradation_type": ["availability"]
  },
  "context": {
    "workflow_id": "stream_processing_session_20260108",
    "workflow_type": "continuous_streaming"
  },
  "metadata": {
    "source_system": "stream-processor",
    "source_version": "5.1.0",
    "tags": {
      "pipeline_type": "streaming_continuous",
      "interrupt_reason": "administrator_requested",
      "records_processed": 1234567,
      "records_in_flight": 300000
    }
  }
}
```

### Key Observations
- **Total runtime**: 45.8 seconds before interruption
- **Streaming pipeline**: Continuous operation, not discrete steps
- **Processing lag**: Enrich agent had 36s lag behind ingest agent
- **Partial completion**: Some agents completed work, others interrupted
- **Buffers**: ~300k records waiting in buffers
- **Recovery**: Stateless agents can restart; buffered records may require reprocessing

---

## Example 5: High-Parallelism Multi-Agent with Resource Contention

### Scenario
Multi-agent system with 8 parallel agents competing for CPU resources:
- All agents CPU-bound (no I/O)
- Limited to 4 CPU cores
- Resource contention visible in timing

### Telemetry Event
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T18:22:55.123Z",
  "event_id": "evt_cpu_bound_pipeline_005",
  "event_type": "workflow.step",
  "confidence": 0.91,
  "latency": {
    "total_ms": 4234.5,
    "processing_ms": 8567.8,
    "wait_ms": 0,
    "breakdown": {
      "agent_1": 4234.5,
      "agent_2": 4189.3,
      "agent_3": 4267.2,
      "agent_4": 4201.6,
      "agent_5": 4256.7,
      "agent_6": 4195.4,
      "agent_7": 4223.8,
      "agent_8": 4189.1
    },
    "components": [
      {
        "component_id": "agent_1",
        "component_name": "Parallel Agent 1 - Compute Task",
        "duration_ms": 4234.5,
        "type": "compute",
        "start_offset_ms": 0,
        "end_offset_ms": 4234.5,
        "parallel_with": ["agent_2", "agent_3", "agent_4", "agent_5", "agent_6", "agent_7", "agent_8"],
        "status": "success",
        "resource_metrics": {
          "cpu_percent": 48.2,
          "memory_mb": 156.3,
          "memory_peak_mb": 189.1
        }
      },
      {
        "component_id": "agent_2",
        "component_name": "Parallel Agent 2 - Compute Task",
        "duration_ms": 4189.3,
        "type": "compute",
        "start_offset_ms": 0,
        "end_offset_ms": 4189.3,
        "parallel_with": ["agent_1", "agent_3", "agent_4", "agent_5", "agent_6", "agent_7", "agent_8"],
        "status": "success",
        "resource_metrics": {
          "cpu_percent": 49.1,
          "memory_mb": 143.2,
          "memory_peak_mb": 176.5
        }
      },
      {
        "component_id": "agent_3",
        "component_name": "Parallel Agent 3 - Compute Task",
        "duration_ms": 4267.2,
        "type": "compute",
        "start_offset_ms": 0,
        "end_offset_ms": 4267.2,
        "parallel_with": ["agent_1", "agent_2", "agent_4", "agent_5", "agent_6", "agent_7", "agent_8"],
        "status": "success",
        "resource_metrics": {
          "cpu_percent": 47.3,
          "memory_mb": 167.8,
          "memory_peak_mb": 203.4
        }
      },
      {
        "component_id": "agent_4",
        "component_name": "Parallel Agent 4 - Compute Task",
        "duration_ms": 4201.6,
        "type": "compute",
        "start_offset_ms": 0,
        "end_offset_ms": 4201.6,
        "parallel_with": ["agent_1", "agent_2", "agent_3", "agent_5", "agent_6", "agent_7", "agent_8"],
        "status": "success",
        "resource_metrics": {
          "cpu_percent": 48.7,
          "memory_mb": 152.1,
          "memory_peak_mb": 194.6
        }
      },
      {
        "component_id": "agent_5",
        "component_name": "Parallel Agent 5 - Compute Task",
        "duration_ms": 4256.7,
        "type": "compute",
        "start_offset_ms": 0,
        "end_offset_ms": 4256.7,
        "parallel_with": ["agent_1", "agent_2", "agent_3", "agent_4", "agent_6", "agent_7", "agent_8"],
        "status": "success",
        "resource_metrics": {
          "cpu_percent": 47.8,
          "memory_mb": 159.6,
          "memory_peak_mb": 198.2
        }
      },
      {
        "component_id": "agent_6",
        "component_name": "Parallel Agent 6 - Compute Task",
        "duration_ms": 4195.4,
        "type": "compute",
        "start_offset_ms": 0,
        "end_offset_ms": 4195.4,
        "parallel_with": ["agent_1", "agent_2", "agent_3", "agent_4", "agent_5", "agent_7", "agent_8"],
        "status": "success",
        "resource_metrics": {
          "cpu_percent": 49.4,
          "memory_mb": 145.7,
          "memory_peak_mb": 181.3
        }
      },
      {
        "component_id": "agent_7",
        "component_name": "Parallel Agent 7 - Compute Task",
        "duration_ms": 4223.8,
        "type": "compute",
        "start_offset_ms": 0,
        "end_offset_ms": 4223.8,
        "parallel_with": ["agent_1", "agent_2", "agent_3", "agent_4", "agent_5", "agent_6", "agent_8"],
        "status": "success",
        "resource_metrics": {
          "cpu_percent": 48.3,
          "memory_mb": 161.2,
          "memory_peak_mb": 200.5
        }
      },
      {
        "component_id": "agent_8",
        "component_name": "Parallel Agent 8 - Compute Task",
        "duration_ms": 4189.1,
        "type": "compute",
        "start_offset_ms": 0,
        "end_offset_ms": 4189.1,
        "parallel_with": ["agent_1", "agent_2", "agent_3", "agent_4", "agent_5", "agent_6", "agent_7"],
        "status": "success",
        "resource_metrics": {
          "cpu_percent": 49.2,
          "memory_mb": 148.4,
          "memory_peak_mb": 187.9
        }
      },
      {
        "component_id": "aggregation",
        "component_name": "Aggregation and Finalization",
        "duration_ms": 45.2,
        "type": "compute",
        "start_offset_ms": 4267.2,
        "end_offset_ms": 4312.4,
        "blocked_by": ["agent_1", "agent_2", "agent_3", "agent_4", "agent_5", "agent_6", "agent_7", "agent_8"],
        "status": "success"
      }
    ],
    "async_summary": {
      "max_component_duration_ms": 4267.2,
      "parallelism_factor": 2.02,
      "sequential_equivalent_ms": 8567.8,
      "parallelization_efficiency": 0.25,
      "analysis": "Only 4 CPU cores available for 8 agents results in 2x slowdown. Each agent runs at ~50% CPU utilization due to context switching overhead. Parallelization efficiency is low (0.25) due to CPU resource contention."
    },
    "precision": "millisecond",
    "measurement_method": "wall_clock",
    "estimated": false,
    "confidence": 0.96,
    "notes": "8 parallel agents on 4-core system. Each agent spending ~50% time on CPU and ~50% time waiting for CPU access due to scheduler contention. Consider reducing agent count or increasing cores."
  },
  "error_class": "none",
  "user_impact": {
    "severity": "none",
    "affected_users": 0
  },
  "context": {
    "workflow_id": "cpu_contention_test_001"
  },
  "metadata": {
    "source_system": "multi-agent-system",
    "source_version": "1.5.0",
    "tags": {
      "pipeline_type": "parallel_compute",
      "agent_count": 8,
      "cpu_cores_available": 4,
      "cpu_oversubscription": "2.0x"
    }
  }
}
```

### Performance Insights
- **Parallelism factor**: 2.02x (8 agents, 4 cores = theoretical 2x slowdown)
- **Efficiency**: 25% (room for major improvement)
- **CPU utilization**: ~48-49% per agent (scheduler sharing)
- **Total compute work**: 8.57 seconds
- **Actual runtime**: 4.27 seconds
- **Scheduling overhead**: ~10-15% per agent due to context switching