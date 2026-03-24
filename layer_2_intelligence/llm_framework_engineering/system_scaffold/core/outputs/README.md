# Outputs Layer

## Purpose
Manages all outbound operations including API responses, file writes, and external calls.

## Responsibilities
- Format responses for external consumers
- Write to databases
- Call external APIs
- Generate files or reports
- Send notifications
- Transform internal models to external formats

## Rules
- NO business logic here
- ONLY output formatting and delivery
- Handle output-specific errors (network, serialization)
- Use failsafes for external calls
- Log all output operations via telemetry

## Patterns

### Response Formatter
```
format(domain_result) -> external_format
```

### Output Writer
```
write(data, destination) -> success | error
```

### External API Client
```
send(data, endpoint) -> response | error
```

## Examples
- HTTP response serializer
- Database writer
- File generator
- Email sender
- Message queue publisher
- Third-party API client

## Integration
Outputs should use:
- Failsafes for retry logic
- Telemetry for tracking
- Standardized error handling
