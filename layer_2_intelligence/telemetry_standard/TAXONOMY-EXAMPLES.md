# System Telemetry Standard (STS-001) - Taxonomy Examples

## Successful Decision Events

### AI Agent Route Selection
```json
{
  "sts_version": "1.0.0",
  "taxonomy_version": "STS-TAX-1.0.0",
  "timestamp": "2026-01-08T14:15:30.123Z",
  "event_id": "decision_route_abc123",
  "event_type": "decision.routing",
  "confidence": 0.91,
  "decision_path": [
    {
      "step": "intent_classification",
      "reasoning": "User query classified as 'technical_support' with 89% model confidence",
      "alternatives": ["billing_inquiry", "general_question"],
      "confidence": 0.89
    },
    {
      "step": "agent_selection",
      "reasoning": "Technical support agent available with relevant expertise",
      "alternatives": ["queue_for_specialist", "escalate_immediately"],
      "confidence": 0.95
    },
    {
      "step": "routing_decision",
      "reasoning": "Route to available agent based on workload and expertise match", 
      "confidence": 0.91
    }
  ],
  "latency": {
    "total_ms": 245.7,
    "processing_ms": 198.3,
    "wait_ms": 47.4,
    "breakdown": {
      "intent_classification": 156.2,
      "agent_availability_check": 42.1,
      "routing_logic": 47.4
    }
  },
  "error_class": "none",
  "user_impact": {
    "severity": "none",
    "affected_users": 1,
    "business_impact": "none"
  },
  "context": {
    "session_id": "support_session_789",
    "user_id": "usr_456def",
    "agent_id": "routing-ai-v3"
  },
  "metadata": {
    "source_system": "customer-support-router",
    "source_version": "3.1.2",
    "tags": {
      "channel": "web_chat",
      "user_tier": "premium"
    }
  },
  "payload": {
    "input": {
      "user_message": "My API is returning 500 errors intermittently",
      "user_context": {"account_type": "developer", "api_usage": "high"}
    },
    "output": {
      "selected_agent": "tech_support_alice",
      "queue_position": 0,
      "estimated_wait_minutes": 0
    }
  }
}
```

### Model Inference with High Confidence
```json
{
  "sts_version": "1.0.0", 
  "taxonomy_version": "STS-TAX-1.0.0",
  "timestamp": "2026-01-08T16:42:18.567Z",
  "event_id": "inference_classify_def456",
  "event_type": "inference.classification",
  "confidence": 0.97,
  "decision_path": [
    {
      "step": "feature_extraction",
      "reasoning": "Extracted 512 features from input text with standard preprocessing",
      "confidence": 1.0
    },
    {
      "step": "model_inference",
      "reasoning": "Classification model returned 'positive_sentiment' with 97% probability",
      "alternatives": ["negative_sentiment", "neutral_sentiment"],
      "confidence": 0.97
    }
  ],
  "latency": {
    "total_ms": 89.4,
    "processing_ms": 89.4,
    "wait_ms": 0,
    "breakdown": {
      "preprocessing": 23.1,
      "model_forward_pass": 51.2,
      "postprocessing": 15.1
    }
  },
  "error_class": "none",
  "user_impact": {
    "severity": "none", 
    "affected_users": 0,
    "business_impact": "none"
  },
  "context": {
    "workflow_id": "sentiment_analysis_batch_001",
    "trace_id": "trace_xyz789"
  },
  "metadata": {
    "source_system": "sentiment-analysis-service",
    "source_version": "2.3.1",
    "tags": {
      "model_version": "bert-sentiment-v2.1",
      "batch_size": 32
    }
  },
  "payload": {
    "input": {
      "text_length": 156,
      "language": "en",
      "domain": "product_review"
    },
    "output": {
      "predicted_class": "positive_sentiment",
      "class_probabilities": {
        "positive": 0.97,
        "negative": 0.02,
        "neutral": 0.01
      }
    }
  }
}
```

## Model Fallback Events

### LLM Fallback to Simpler Model
```json
{
  "sts_version": "1.0.0",
  "taxonomy_version": "STS-TAX-1.0.0", 
  "timestamp": "2026-01-08T11:28:45.890Z",
  "event_id": "fallback_model_ghi789",
  "event_type": "fallback.algorithm",
  "confidence": 0.65,
  "decision_path": [
    {
      "step": "primary_model_attempt",
      "reasoning": "GPT-4 model request timed out after 15 seconds",
      "confidence": 1.0
    },
    {
      "step": "fallback_trigger", 
      "reasoning": "Timeout threshold exceeded, activating fallback chain",
      "confidence": 1.0
    },
    {
      "step": "fallback_model_selection",
      "reasoning": "Selected GPT-3.5-turbo as fallback with 65% expected quality retention",
      "alternatives": ["cached_response", "templated_response"],
      "confidence": 0.65
    }
  ],
  "latency": {
    "total_ms": 16789.3,
    "processing_ms": 1234.5,
    "wait_ms": 15554.8,
    "breakdown": {
      "primary_model_timeout": 15000.0,
      "fallback_decision": 123.4,
      "fallback_model_inference": 1111.1,
      "response_formatting": 554.8
    }
  },
  "error_class": "infrastructure.service",
  "user_impact": {
    "severity": "degraded",
    "affected_users": 1,
    "business_impact": "minor",
    "degradation_type": ["performance", "functionality"]
  },
  "context": {
    "session_id": "chat_user_123_session",
    "user_id": "usr_123abc",
    "agent_id": "writing-assistant-v5"
  },
  "metadata": {
    "source_system": "ai-writing-assistant",
    "source_version": "5.2.1",
    "tags": {
      "primary_model": "gpt-4",
      "fallback_model": "gpt-3.5-turbo",
      "fallback_reason": "timeout"
    }
  },
  "payload": {
    "input": {
      "prompt_length": 2456,
      "complexity": "high",
      "requested_format": "technical_documentation"
    },
    "output": {
      "response_source": "fallback_model",
      "quality_estimate": 0.65,
      "fallback_triggered": true
    },
    "error_details": {
      "message": "Primary model timeout, used fallback",
      "code": "MODEL_TIMEOUT_FALLBACK",
      "recovery_suggestions": [
        "Retry request with primary model",
        "Use shorter prompts to reduce latency",
        "Consider upgrading to higher tier for priority access"
      ]
    }
  }
}
```

### Circuit Breaker Activation
```json
{
  "sts_version": "1.0.0",
  "taxonomy_version": "STS-TAX-1.0.0",
  "timestamp": "2026-01-08T09:33:27.234Z", 
  "event_id": "fallback_circuit_jkl012",
  "event_type": "fallback.service",
  "confidence": 1.0,
  "decision_path": [
    {
      "step": "error_rate_monitoring",
      "reasoning": "External API error rate exceeded 50% threshold (73% in last 60 seconds)",
      "confidence": 1.0
    },
    {
      "step": "circuit_breaker_trigger",
      "reasoning": "Circuit breaker opened due to sustained high error rate",
      "confidence": 1.0
    },
    {
      "step": "fallback_activation",
      "reasoning": "Switched to cached data service with 24-hour staleness tolerance",
      "alternatives": ["fail_fast", "queue_requests"],
      "confidence": 1.0
    }
  ],
  "latency": {
    "total_ms": 15.7,
    "processing_ms": 15.7,
    "wait_ms": 0
  },
  "error_class": "infrastructure.api",
  "user_impact": {
    "severity": "degraded",
    "affected_users": 245,
    "business_impact": "minor",
    "degradation_type": ["data_quality"]
  },
  "metadata": {
    "source_system": "data-aggregation-service",
    "source_version": "4.1.3",
    "tags": {
      "circuit_breaker": "external_weather_api",
      "fallback_type": "cached_data"
    }
  },
  "payload": {
    "input": {
      "failed_requests_last_60s": 43,
      "total_requests_last_60s": 59,
      "error_rate_percentage": 73
    },
    "output": {
      "circuit_breaker_state": "open",
      "fallback_data_age_hours": 18,
      "estimated_recovery_minutes": 5
    }
  }
}
```

## Silent Degradation Events

### Cache Serving Stale Data
```json
{
  "sts_version": "1.0.0",
  "taxonomy_version": "STS-TAX-1.0.0",
  "timestamp": "2026-01-08T13:17:52.345Z",
  "event_id": "degraded_cache_mno345",
  "event_type": "fallback.cache",
  "confidence": 0.78,
  "decision_path": [
    {
      "step": "cache_age_check",
      "reasoning": "Cache data is 4 hours old, exceeds 2-hour freshness preference",
      "confidence": 1.0
    },
    {
      "step": "refresh_attempt",
      "reasoning": "Database refresh failed due to read replica lag",
      "confidence": 1.0
    },
    {
      "step": "stale_data_decision",
      "reasoning": "Serving 4-hour-old data acceptable for non-critical user dashboard",
      "alternatives": ["return_error", "wait_for_database"],
      "confidence": 0.78
    }
  ],
  "latency": {
    "total_ms": 1456.2,
    "processing_ms": 234.5,
    "wait_ms": 1221.7,
    "breakdown": {
      "cache_lookup": 12.3,
      "database_refresh_attempt": 1221.7,
      "fallback_decision": 222.2
    }
  },
  "error_class": "infrastructure.database",
  "user_impact": {
    "severity": "degraded",
    "affected_users": 1,
    "business_impact": "none", 
    "degradation_type": ["data_quality"]
  },
  "context": {
    "user_id": "usr_789xyz",
    "session_id": "dashboard_session_456"
  },
  "metadata": {
    "source_system": "user-dashboard-api",
    "source_version": "3.4.2",
    "tags": {
      "cache_type": "user_analytics",
      "data_staleness_hours": 4
    }
  },
  "payload": {
    "input": {
      "requested_data": "user_analytics_summary",
      "max_acceptable_staleness_hours": 6
    },
    "output": {
      "data_source": "stale_cache",
      "data_age_hours": 4,
      "freshness_warning": true
    },
    "error_details": {
      "message": "Database refresh failed, serving stale cached data",
      "code": "STALE_DATA_SERVED",
      "recovery_suggestions": [
        "Refresh page in 10 minutes for updated data",
        "Use real-time dashboard for critical decisions"
      ]
    }
  }
}
```

### Reduced Algorithm Quality
```json
{
  "sts_version": "1.0.0",
  "taxonomy_version": "STS-TAX-1.0.0",
  "timestamp": "2026-01-08T20:45:13.678Z",
  "event_id": "degraded_algo_pqr678",
  "event_type": "fallback.algorithm",
  "confidence": 0.61,
  "decision_path": [
    {
      "step": "load_assessment", 
      "reasoning": "System CPU usage at 89%, memory at 92% - approaching capacity limits",
      "confidence": 1.0
    },
    {
      "step": "algorithm_downgrade",
      "reasoning": "Switched to O(n log n) sorting instead of O(n²) complex algorithm",
      "alternatives": ["queue_requests", "reject_requests"],
      "confidence": 0.85
    },
    {
      "step": "quality_estimation",
      "reasoning": "Simplified algorithm provides 61% of full algorithm quality",
      "confidence": 0.61
    }
  ],
  "latency": {
    "total_ms": 234.5,
    "processing_ms": 234.5,
    "wait_ms": 0,
    "breakdown": {
      "load_check": 12.1,
      "algorithm_selection": 8.7,
      "simplified_computation": 213.7
    }
  },
  "error_class": "system.cpu",
  "user_impact": {
    "severity": "degraded",
    "affected_users": 1,
    "business_impact": "minor",
    "degradation_type": ["functionality"]
  },
  "context": {
    "trace_id": "recommendation_trace_123"
  },
  "metadata": {
    "source_system": "recommendation-engine",
    "source_version": "6.1.4",
    "tags": {
      "algorithm_variant": "simplified",
      "load_shedding": "active"
    }
  },
  "payload": {
    "input": {
      "system_cpu_percent": 89,
      "system_memory_percent": 92,
      "request_complexity": "medium"
    },
    "output": {
      "algorithm_used": "simplified_collaborative_filtering",
      "quality_degradation_percent": 39,
      "recommendations_count": 10
    }
  }
}
```

## User-Visible Failure Events

### Authentication Service Outage
```json
{
  "sts_version": "1.0.0",
  "taxonomy_version": "STS-TAX-1.0.0",
  "timestamp": "2026-01-08T15:22:41.789Z",
  "event_id": "failure_auth_stu901",
  "event_type": "failure.authentication",
  "confidence": 1.0,
  "decision_path": [
    {
      "step": "authentication_attempt",
      "reasoning": "JWT token validation request to auth service",
      "confidence": 1.0
    },
    {
      "step": "service_timeout",
      "reasoning": "Auth service unresponsive after 10 second timeout",
      "confidence": 1.0
    },
    {
      "step": "failure_response",
      "reasoning": "Unable to verify user authentication, rejecting request",
      "confidence": 1.0
    }
  ],
  "latency": {
    "total_ms": 10045.2,
    "processing_ms": 45.2,
    "wait_ms": 10000.0,
    "breakdown": {
      "auth_service_timeout": 10000.0,
      "error_response_generation": 45.2
    }
  },
  "error_class": "infrastructure.service",
  "user_impact": {
    "severity": "critical",
    "affected_users": 2847,
    "business_impact": "major",
    "degradation_type": ["availability"]
  },
  "context": {
    "trace_id": "api_request_trace_789"
  },
  "metadata": {
    "source_system": "api-gateway",
    "source_version": "8.2.1",
    "tags": {
      "dependency": "auth-service",
      "alert_triggered": "true"
    }
  },
  "payload": {
    "input": {
      "endpoint": "/api/v1/user/profile",
      "user_agent": "MobileApp/2.1.0"
    },
    "output": {
      "http_status": 503,
      "error_message": "Authentication service unavailable"
    },
    "error_details": {
      "message": "Authentication service timeout after 10 seconds",
      "code": "AUTH_SERVICE_TIMEOUT",
      "stack_trace": "AuthClient.validate:127\nGateway.authenticate:89",
      "recovery_suggestions": [
        "Try again in a few minutes",
        "Contact support if problem persists",
        "Use cached authentication if available"
      ]
    }
  }
}
```

### Data Corruption Detected
```json
{
  "sts_version": "1.0.0",
  "taxonomy_version": "STS-TAX-1.0.0",
  "timestamp": "2026-01-08T07:18:33.456Z",
  "event_id": "failure_data_vwx234",
  "event_type": "failure.validation",
  "confidence": 0.95,
  "decision_path": [
    {
      "step": "data_integrity_check",
      "reasoning": "Checksum validation failed for user profile data",
      "confidence": 1.0
    },
    {
      "step": "corruption_assessment",
      "reasoning": "3 out of 15 data fields have invalid checksums indicating corruption",
      "confidence": 0.95
    },
    {
      "step": "safety_response",
      "reasoning": "Blocking data access to prevent serving corrupted information",
      "confidence": 1.0
    }
  ],
  "latency": {
    "total_ms": 456.7,
    "processing_ms": 456.7,
    "wait_ms": 0,
    "breakdown": {
      "checksum_validation": 234.5,
      "corruption_analysis": 123.4,
      "safety_response": 98.8
    }
  },
  "error_class": "data.corruption",
  "user_impact": {
    "severity": "critical",
    "affected_users": 1,
    "business_impact": "moderate",
    "degradation_type": ["data_quality", "availability"]
  },
  "context": {
    "user_id": "usr_corrupted_data_456",
    "trace_id": "data_access_trace_123"
  },
  "metadata": {
    "source_system": "user-data-service",
    "source_version": "4.3.2",
    "tags": {
      "data_type": "user_profile", 
      "corruption_severity": "high",
      "alert_triggered": "true"
    }
  },
  "payload": {
    "input": {
      "user_profile_id": "profile_456def",
      "requested_fields": ["name", "email", "preferences", "billing_info"]
    },
    "output": {
      "access_denied": true,
      "corrupted_fields": ["email", "billing_info", "preferences"],
      "intact_fields": ["name"]
    },
    "error_details": {
      "message": "Data corruption detected in user profile",
      "code": "DATA_INTEGRITY_VIOLATION",
      "recovery_suggestions": [
        "Restore from backup data",
        "Contact support for data recovery",
        "Update profile information manually"
      ]
    }
  }
}
```

### Model Inference Complete Failure
```json
{
  "sts_version": "1.0.0",
  "taxonomy_version": "STS-TAX-1.0.0",
  "timestamp": "2026-01-08T19:07:29.123Z",
  "event_id": "failure_model_yzab567",
  "event_type": "failure.resource",
  "confidence": 1.0,
  "decision_path": [
    {
      "step": "model_loading",
      "reasoning": "Attempted to load GPT-4 model for text generation",
      "confidence": 1.0
    },
    {
      "step": "gpu_memory_check",
      "reasoning": "Insufficient GPU memory: required 24GB, available 2.1GB",
      "confidence": 1.0
    },
    {
      "step": "failure_decision",
      "reasoning": "Cannot proceed with inference due to resource constraints",
      "confidence": 1.0
    }
  ],
  "latency": {
    "total_ms": 2345.6,
    "processing_ms": 2345.6,
    "wait_ms": 0,
    "breakdown": {
      "model_loading_attempt": 2123.4,
      "memory_allocation_failure": 222.2
    }
  },
  "error_class": "system.memory",
  "user_impact": {
    "severity": "critical",
    "affected_users": 1,
    "business_impact": "moderate",
    "degradation_type": ["availability"]
  },
  "context": {
    "session_id": "ai_generation_session_789",
    "user_id": "usr_premium_123",
    "agent_id": "text-generator-v3"
  },
  "metadata": {
    "source_system": "ai-text-generation-service",
    "source_version": "3.2.5",
    "tags": {
      "model_size": "large",
      "gpu_type": "A100",
      "memory_issue": "true"
    }
  },
  "payload": {
    "input": {
      "requested_model": "gpt-4-32k",
      "prompt_length": 15678,
      "max_tokens": 4000
    },
    "output": {
      "service_available": false,
      "alternative_models": ["gpt-3.5-turbo", "claude-instant"]
    },
    "error_details": {
      "message": "Insufficient GPU memory to load requested model",
      "code": "GPU_MEMORY_EXHAUSTED",
      "recovery_suggestions": [
        "Try smaller model variant (gpt-3.5-turbo)",
        "Reduce prompt length or max_tokens",
        "Retry request later when resources available",
        "Consider upgrading to higher tier with dedicated resources"
      ]
    }
  }
}
```