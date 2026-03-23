# System Telemetry Standard (STS-001) - Example Events

This document provides comprehensive examples of STS-001 compliant telemetry events across different system types and scenarios.

## API System Examples

### Successful API Request
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T14:23:17.456Z",
  "event_id": "req_8a7b9c2d1e3f4567",
  "event_type": "api.request",
  "confidence": 1.0,
  "decision_path": [
    {
      "step": "authentication",
      "reasoning": "Valid JWT token with appropriate scopes",
      "confidence": 1.0
    },
    {
      "step": "rate_limiting",
      "reasoning": "Request within rate limits (45/100 per minute)",
      "confidence": 1.0
    },
    {
      "step": "input_validation", 
      "reasoning": "All required parameters provided and valid",
      "confidence": 1.0
    }
  ],
  "latency": {
    "total_ms": 89.3,
    "processing_ms": 76.1,
    "wait_ms": 13.2,
    "breakdown": {
      "auth_check": 12.4,
      "validation": 8.7,
      "database_query": 55.0,
      "response_serialization": 13.2
    }
  },
  "error_class": "none",
  "user_impact": {
    "severity": "none",
    "affected_users": 0
  },
  "context": {
    "trace_id": "tr_abc123def456789",
    "user_id": "usr_789xyz123",
    "environment": "production"
  },
  "metadata": {
    "source_system": "user-api-service",
    "source_version": "3.2.1",
    "tags": {
      "endpoint": "/api/v1/users/profile",
      "method": "GET"
    }
  },
  "payload": {
    "input": {
      "user_id": "usr_789xyz123",
      "fields": ["name", "email", "preferences"]
    },
    "output": {
      "status_code": 200,
      "response_size_bytes": 1247
    }
  }
}
```

### API Error Event
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T14:28:42.123Z",
  "event_id": "err_9z8y7x6w5v4u3210",
  "event_type": "api.response",
  "confidence": 0.9,
  "decision_path": [
    {
      "step": "authentication",
      "reasoning": "Valid authentication token provided",
      "confidence": 1.0
    },
    {
      "step": "authorization",
      "reasoning": "User lacks admin privileges for requested resource",
      "confidence": 1.0
    },
    {
      "step": "error_response",
      "reasoning": "Returning 403 Forbidden with error details",
      "confidence": 0.9
    }
  ],
  "latency": {
    "total_ms": 23.7,
    "processing_ms": 23.7,
    "wait_ms": 0
  },
  "error_class": "authorization_error",
  "user_impact": {
    "severity": "low",
    "affected_users": 1,
    "degradation_type": ["functionality"]
  },
  "payload": {
    "error_details": {
      "message": "Insufficient privileges to access admin endpoints",
      "code": "INSUFFICIENT_PRIVILEGES",
      "recovery_suggestions": [
        "Contact administrator to request elevated permissions",
        "Use standard user endpoints instead"
      ]
    }
  }
}
```

## LLM Agent Examples

### Agent Decision Making
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T15:45:33.678Z",
  "event_id": "agnt_1a2b3c4d5e6f7890",
  "event_type": "agent.decision",
  "confidence": 0.82,
  "decision_path": [
    {
      "step": "intent_analysis",
      "reasoning": "User query contains question words and request for information",
      "alternatives": ["command_execution", "casual_conversation"],
      "confidence": 0.91
    },
    {
      "step": "knowledge_retrieval",
      "reasoning": "Found 3 relevant documents in knowledge base",
      "confidence": 0.85
    },
    {
      "step": "answer_synthesis",
      "reasoning": "Combined information from multiple sources with uncertainty acknowledgment",
      "alternatives": ["single_source_answer", "request_clarification"],
      "confidence": 0.72
    }
  ],
  "latency": {
    "total_ms": 2847.5,
    "processing_ms": 2103.2,
    "wait_ms": 744.3,
    "breakdown": {
      "intent_classification": 156.7,
      "knowledge_search": 744.3,
      "llm_inference": 1946.5,
      "response_formatting": 244.1
    }
  },
  "error_class": "none",
  "user_impact": {
    "severity": "none", 
    "affected_users": 1
  },
  "context": {
    "session_id": "chat_user456_20260108",
    "user_id": "usr_456def789",
    "agent_id": "research-assistant-v4",
    "workflow_id": "research_query_001"
  },
  "metadata": {
    "source_system": "ai-research-assistant",
    "source_version": "4.1.2",
    "tags": {
      "query_type": "factual",
      "domain": "technology"
    }
  },
  "payload": {
    "input": {
      "user_query": "What are the latest developments in quantum computing?",
      "context_length": 1247
    },
    "output": {
      "response_type": "informational",
      "confidence_expressed": true,
      "sources_cited": 3
    }
  }
}
```

### Low Confidence Agent Action
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T16:12:45.234Z",
  "event_id": "agnt_low_conf_123456",
  "event_type": "agent.action",
  "confidence": 0.34,
  "decision_path": [
    {
      "step": "request_interpretation",
      "reasoning": "User request is ambiguous - could mean delete or archive",
      "alternatives": ["delete_permanently", "archive_messages", "request_clarification"],
      "confidence": 0.45
    },
    {
      "step": "risk_assessment",
      "reasoning": "Potential data loss if interpretation is wrong",
      "confidence": 0.8
    },
    {
      "step": "escalation_decision",
      "reasoning": "Confidence below threshold (0.5) - escalating to human",
      "confidence": 1.0
    }
  ],
  "latency": {
    "total_ms": 567.2,
    "processing_ms": 432.1,
    "wait_ms": 135.1
  },
  "error_class": "none",
  "user_impact": {
    "severity": "low",
    "affected_users": 1,
    "degradation_type": ["performance"]
  },
  "context": {
    "session_id": "chat_user789_20260108", 
    "user_id": "usr_789ghi012",
    "agent_id": "task-assistant-v2",
    "parent_event_id": "agnt_1a2b3c4d5e6f7890"
  },
  "payload": {
    "input": {
      "user_request": "Remove all those old messages",
      "ambiguity_detected": true
    },
    "output": {
      "action_taken": "escalated_to_human",
      "escalation_reason": "ambiguous_request_below_confidence_threshold"
    }
  }
}
```

## Workflow System Examples

### Workflow Start
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T09:15:22.345Z",
  "event_id": "wf_start_abc123def456",
  "event_type": "workflow.start",
  "confidence": 1.0,
  "decision_path": [
    {
      "step": "trigger_validation",
      "reasoning": "Workflow triggered by valid user action",
      "confidence": 1.0
    },
    {
      "step": "prerequisite_check",
      "reasoning": "All required inputs and permissions verified",
      "confidence": 1.0
    }
  ],
  "latency": {
    "total_ms": 45.2,
    "processing_ms": 45.2,
    "wait_ms": 0
  },
  "error_class": "none",
  "user_impact": {
    "severity": "none",
    "affected_users": 1
  },
  "context": {
    "workflow_id": "document_approval_wf_001",
    "user_id": "usr_submitter_123",
    "environment": "production"
  },
  "metadata": {
    "source_system": "workflow-engine",
    "source_version": "2.5.3",
    "tags": {
      "workflow_type": "document_approval",
      "priority": "normal"
    }
  },
  "payload": {
    "input": {
      "document_id": "doc_789xyz",
      "requested_approvers": ["mgr_alice", "legal_bob"],
      "deadline": "2026-01-15T17:00:00Z"
    }
  }
}
```

### Workflow Step Completion
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T09:47:18.567Z",
  "event_id": "wf_step_def456ghi789",
  "event_type": "workflow.step",
  "confidence": 0.95,
  "decision_path": [
    {
      "step": "approver_notification",
      "reasoning": "Email notification sent successfully to primary approver",
      "confidence": 1.0
    },
    {
      "step": "timeout_scheduling",
      "reasoning": "Scheduled reminder for 48 hours if no response",
      "confidence": 0.95
    }
  ],
  "latency": {
    "total_ms": 1234.8,
    "processing_ms": 234.8,
    "wait_ms": 1000.0,
    "breakdown": {
      "email_send": 1000.0,
      "database_update": 123.4,
      "schedule_reminder": 111.4
    }
  },
  "error_class": "none",
  "user_impact": {
    "severity": "none",
    "affected_users": 2
  },
  "context": {
    "workflow_id": "document_approval_wf_001",
    "parent_event_id": "wf_start_abc123def456",
    "user_id": "usr_submitter_123"
  },
  "payload": {
    "input": {
      "step_name": "manager_approval",
      "approver_id": "mgr_alice"
    },
    "output": {
      "notification_sent": true,
      "reminder_scheduled": "2026-01-10T09:47:18Z"
    }
  }
}
```

## Human-in-the-Loop Examples

### Human Intervention Required
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T11:33:29.123Z",
  "event_id": "human_intervention_789",
  "event_type": "human.intervention",
  "confidence": 0.15,
  "decision_path": [
    {
      "step": "automated_processing",
      "reasoning": "Standard processing rules could not handle edge case",
      "alternatives": ["apply_default_rule", "escalate_immediately"],
      "confidence": 0.15
    },
    {
      "step": "escalation_trigger",
      "reasoning": "Confidence below 0.3 threshold requires human review",
      "confidence": 1.0
    }
  ],
  "latency": {
    "total_ms": 156.7,
    "processing_ms": 156.7,
    "wait_ms": 0
  },
  "error_class": "none",
  "user_impact": {
    "severity": "medium",
    "affected_users": 1,
    "business_impact": "minor",
    "degradation_type": ["performance"]
  },
  "context": {
    "session_id": "claims_processing_456",
    "workflow_id": "insurance_claim_review_001"
  },
  "metadata": {
    "source_system": "claims-processor",
    "source_version": "1.8.4",
    "tags": {
      "case_type": "medical",
      "complexity": "high"
    }
  },
  "payload": {
    "input": {
      "claim_amount": 45000.00,
      "anomaly_detected": "unusual_billing_pattern",
      "automatic_approval_blocked": true
    },
    "output": {
      "escalated_to": "senior_claims_adjuster",
      "estimated_review_time": "24_hours"
    }
  }
}
```

### Human Approval Granted
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T14:22:17.890Z",
  "event_id": "human_approval_456def",
  "event_type": "human.approval",
  "confidence": 1.0,
  "decision_path": [
    {
      "step": "human_review",
      "reasoning": "Senior adjuster completed manual review and approved claim",
      "confidence": 1.0
    }
  ],
  "latency": {
    "total_ms": 187200000,
    "wait_ms": 187200000,
    "processing_ms": 0
  },
  "error_class": "none",
  "user_impact": {
    "severity": "none",
    "affected_users": 1
  },
  "context": {
    "parent_event_id": "human_intervention_789",
    "workflow_id": "insurance_claim_review_001",
    "user_id": "adjuster_senior_alice"
  },
  "payload": {
    "input": {
      "review_duration_hours": 52,
      "additional_documentation_requested": false
    },
    "output": {
      "approval_status": "approved",
      "approved_amount": 42500.00,
      "adjustment_reason": "standard_deductible_applied"
    }
  }
}
```

## System Event Examples

### System Error
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T03:17:44.567Z",
  "event_id": "sys_err_critical_123",
  "event_type": "system.error",
  "confidence": 1.0,
  "decision_path": [
    {
      "step": "error_detection",
      "reasoning": "Database connection pool exhausted",
      "confidence": 1.0
    },
    {
      "step": "immediate_response",
      "reasoning": "Triggered circuit breaker and failover to read replica",
      "confidence": 1.0
    }
  ],
  "latency": {
    "total_ms": 5.2,
    "processing_ms": 5.2,
    "wait_ms": 0
  },
  "error_class": "service_unavailable",
  "user_impact": {
    "severity": "high",
    "affected_users": 1247,
    "business_impact": "major",
    "degradation_type": ["availability", "performance"]
  },
  "metadata": {
    "source_system": "database-proxy",
    "source_version": "5.2.1",
    "tags": {
      "component": "connection_pool",
      "alert_triggered": "true"
    }
  },
  "payload": {
    "error_details": {
      "message": "Connection pool exhausted: 500/500 connections in use",
      "code": "DB_POOL_EXHAUSTED", 
      "stack_trace": "ConnectionPool.getConnection:245\n...",
      "recovery_suggestions": [
        "Scale up database connection pool",
        "Investigate connection leaks",
        "Enable connection monitoring"
      ]
    }
  }
}
```

### System Recovery
```json
{
  "sts_version": "1.0.0",
  "timestamp": "2026-01-08T03:22:15.123Z",
  "event_id": "sys_recovery_456def",
  "event_type": "system.info",
  "confidence": 1.0,
  "decision_path": [
    {
      "step": "automated_recovery",
      "reasoning": "Connection pool scaled from 500 to 750 connections",
      "confidence": 1.0
    },
    {
      "step": "health_verification",
      "reasoning": "All health checks passing for 60 seconds",
      "confidence": 1.0
    }
  ],
  "latency": {
    "total_ms": 275000.0,
    "processing_ms": 15000.0,
    "wait_ms": 260000.0
  },
  "error_class": "none",
  "user_impact": {
    "severity": "none",
    "affected_users": 0
  },
  "context": {
    "parent_event_id": "sys_err_critical_123"
  },
  "payload": {
    "output": {
      "recovery_action": "connection_pool_scaled",
      "new_pool_size": 750,
      "recovery_duration_ms": 275000
    }
  }
}
```