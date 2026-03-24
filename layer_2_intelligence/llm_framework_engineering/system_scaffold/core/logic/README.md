# Logic Layer

## Purpose
Contains pure business rules and domain operations with no I/O dependencies.

## Responsibilities
- Execute business rules
- Perform calculations and transformations
- Enforce domain constraints
- Orchestrate workflows
- Return results or errors

## Rules
- NO direct I/O (file, network, database)
- NO framework dependencies
- NO side effects (logging via telemetry interface only)
- ONLY pure functions and domain logic
- Accept dependencies via injection

## Patterns

### Business Rule
```
execute_rule(domain_data, context) -> result | error
```

### Domain Service
```
process(validated_input) -> domain_output
```

### Workflow Orchestrator
```
orchestrate(steps[], data) -> final_result
```

## Examples
- Calculate pricing based on rules
- Validate business constraints
- Transform domain entities
- Execute multi-step workflows
- Apply algorithms

## Testing
This layer should have 100% unit test coverage since it has no external dependencies.
