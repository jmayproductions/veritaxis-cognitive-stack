# System Telemetry Standard (STS-001) - Field Requirements

## Required Fields (MUST be present in every STS-compliant telemetry event)

### Core Identity Fields
- **`sts_version`** - Specification version for backward compatibility tracking
- **`timestamp`** - ISO 8601 UTC timestamp for temporal ordering
- **`event_id`** - Unique identifier for event deduplication and correlation

### Mandatory Telemetry Fields  
- **`event_type`** - Event classification for filtering and routing
- **`confidence`** - System confidence level (0.0-1.0) for reliability assessment
- **`decision_path`** - Decision chain for explainability and debugging
- **`latency`** - Performance metrics (at minimum `total_ms`)
- **`error_class`** - Error categorization (use "none" if no error)
- **`user_impact`** - Impact assessment (at minimum `severity` and `affected_users`)

## Optional Fields (MAY be present based on system capabilities and context)

### Contextual Fields
- **`context`** - Linking information for distributed systems
  - `session_id` - User session correlation
  - `user_id` - User identification (privacy-compliant)
  - `trace_id` - Distributed tracing support
  - `span_id` - Trace span identification
  - `parent_event_id` - Event hierarchy support
  - `workflow_id` - Multi-step process tracking
  - `agent_id` - LLM agent identification
  - `environment` - Deployment environment

### System Metadata
- **`metadata`** - System and operational information
  - `source_system` - Originating system identification
  - `source_version` - System version for compatibility
  - `tags` - Custom key-value labels
  - `custom_fields` - System-specific extensions

### Event Data
- **`payload`** - Event-specific data (privacy-compliant)
  - `input` - Sanitized input parameters
  - `output` - Sanitized results or responses
  - `error_details` - Detailed error information when applicable

## Field Population Rules

### Mandatory Population
1. **ALL required fields MUST be populated** in every telemetry event
2. **Empty or null values are NOT allowed** for required fields
3. **Use appropriate default values** when data is unavailable:
   - `confidence: 0.0` if confidence cannot be determined
   - `error_class: "unknown_error"` if error type cannot be classified
   - `user_impact.severity: "unknown"` if impact cannot be assessed
   - `user_impact.affected_users: 0` if count is unknown

### Optional Field Guidelines
1. **Include optional fields when available** and valuable for analysis
2. **Omit optional fields** rather than providing empty/null values
3. **Use consistent field naming** across system implementations
4. **Respect privacy constraints** when populating payload fields

### Field Validation Requirements
1. **All fields MUST conform to JSON schema constraints**
2. **String enums MUST use exact values** from the specification
3. **Numeric ranges MUST be respected** (e.g., confidence 0.0-1.0)
4. **Array minimums MUST be enforced** (e.g., decision_path minimum 1 item)
5. **Pattern validation MUST be applied** where specified

## Implementation Notes

### Backend-Agnostic Compliance
- **Field names and types MUST be identical** across all language implementations
- **Enum values MUST be consistent** regardless of programming language conventions
- **JSON serialization MUST produce identical schema-valid output**
- **Validation logic MUST enforce the same constraints** in all backends

### Privacy and Security
- **Sanitize sensitive data** before including in payload fields
- **Use hashed or tokenized identifiers** for user_id when possible
- **Implement data retention policies** for telemetry storage
- **Consider GDPR/privacy regulations** when designing telemetry collection

### Performance Considerations
- **Required fields should be efficiently computable** in production systems
- **Optional fields MAY be expensive to compute** - include selectively
- **Large payload fields should be truncated or sampled** to prevent bloat
- **Consider async telemetry emission** to minimize application latency impact