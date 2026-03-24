# Inputs Layer

## Purpose
Handle all inbound data validation, parsing, and transformation from any source.

## Responsibilities
- Parse incoming requests (HTTP, CLI, message queue, file, etc.)
- Validate input schemas and types
- Transform external formats into internal domain models
- Reject malformed or unauthorized inputs early
- Sanitize and normalize data

## Rules
- NO business logic here
- NO database calls
- NO external service calls
- ONLY parsing, validation, and transformation

## Patterns

### Input Validator
```
validate(raw_input) -> validated_data | error
```

### Input Parser
```
parse(external_format) -> internal_model
```

### Input Adapter
```
adapt(source_specific_data) -> normalized_data
```

## Examples
- HTTP request body parser
- CLI argument parser
- CSV/JSON file reader
- Message queue consumer
- API client response mapper
