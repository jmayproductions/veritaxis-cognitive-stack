# Architecture Documentation

## System: Universal System Scaffold

### Purpose
A language and framework-agnostic template generator that produces consistent, testable system structures for any tech stack.

---

## Core Principles

### 1. Separation of Concerns
Each layer has a single responsibility:
- **Inputs**: Parse and validate
- **Logic**: Execute business rules
- **Outputs**: Format and deliver
- **Failsafes**: Handle failures
- **Telemetry**: Observe system behavior

### 2. Dependency Direction
```
Inputs → Logic → Outputs
         ↓
    Failsafes ← Telemetry
         ↓
       Tests
```

- Logic depends on nothing
- Inputs/Outputs depend on Logic interfaces
- Failsafes wrap Outputs
- Telemetry observes everything
- Tests verify all layers

### 3. Technology Agnostic
The structure applies to:
- Python, JavaScript, TypeScript, Go, Rust, Java, C#, etc.
- REST APIs, GraphQL, CLI tools, batch jobs, message processors
- Monoliths, microservices, serverless functions
- Any framework or no framework

---

## Data Flow

### Inbound Request
```
1. External Input (HTTP/CLI/Message/File)
   ↓
2. Input Layer: Parse & Validate
   ↓
3. Logic Layer: Execute Business Rules
   ↓
4. Output Layer: Format Response
   ↓
5. External Output (Response/Database/File)
```

### Cross-Cutting Concerns
- **Telemetry**: Logs at each step
- **Failsafes**: Wraps external calls in Inputs/Outputs

---

## Implementation Guidelines

### Starting a New System
1. Copy the `/core` folder structure
2. Choose your language/framework
3. Implement templates in each layer
4. Define interfaces between layers
5. Add language-specific tooling (linting, formatting, etc.)

### Adding Features
1. Define input schema in `/inputs`
2. Write business logic in `/logic`
3. Create output formatter in `/outputs`
4. Add failsafes for external calls
5. Instrument with telemetry
6. Write tests for all layers

### Migrating Existing Systems
1. Identify current components
2. Map to scaffold layers
3. Refactor incrementally by layer
4. Start with Logic layer (easiest to isolate)
5. Then Inputs, then Outputs
6. Add Failsafes and Telemetry last

---

## Anti-Patterns to Avoid

### ❌ Business Logic in Inputs/Outputs
**Bad:**
```
def parse_user_request(data):
    user = validate_and_parse(data)
    if user.age < 18:
        raise Error('User too young')  # Business rule!
```

**Good:**
```
def parse_user_request(data):
    return validate_and_parse(data)  # Only parsing

def check_age_requirement(user):
    if user.age < 18:  # Business rule in Logic layer
        return { valid: false, reason: 'Age requirement not met' }
```

### ❌ I/O in Logic Layer
**Bad:**
```
def process_order(order):
    discount = calculate_discount(order)
    db.save(order)  # I/O in logic!
    return order
```

**Good:**
```
def process_order(order):
    discount = calculate_discount(order)
    return { order: order, discount: discount }  # Return data, don't save

# In Output layer:
def save_processed_order(result):
    db.save(result.order)
```

### ❌ Mixed Responsibilities
**Bad:**
```
def handle_request(request):
    data = parse(request.body)
    result = calculate(data)
    response = format(result)
    db.save(result)
    log(result)
    return response  # Doing everything!
```

**Good:**
```
def handle_request(request):
    data = input_validator.parse(request.body)
    result = business_logic.calculate(data)
    output_writer.save(result)
    response = response_formatter.format(result)
    logger.info('Request processed', { request_id: request.id })
    return response
```

---

## Language-Specific Notes

### Python
- Use type hints for interfaces
- Use dataclasses for domain models
- pytest for testing
- pydantic for validation

### JavaScript/TypeScript
- Use TypeScript for type safety
- interfaces for layer boundaries
- Jest for testing
- zod for validation

### Go
- interfaces for dependency injection
- struct for domain models
- table-driven tests
- standard library for most needs

### Rust
- traits for interfaces
- Result<T, E> for error handling
- cargo test for testing
- strong type system enforces boundaries

---

## Observability

### Telemetry Strategy
1. **Logs**: What happened
2. **Metrics**: How much/how fast
3. **Traces**: Full request flow

### Key Metrics to Track
- Request count by endpoint
- Error rate by type
- Response time (p50, p95, p99)
- Failsafe activation rate
- Business metrics (orders, signups, etc.)

---

## Scaling Considerations

### Vertical Scaling
- Logic layer is pure compute (scales easily)
- Cache validated inputs
- Pool output connections

### Horizontal Scaling
- Stateless design enables easy replication
- Share telemetry/failsafe config via environment
- Use message queues for async workflows

### Microservices
- Each service uses this scaffold
- Inputs/Outputs handle inter-service communication
- Shared telemetry for distributed tracing

---

## Questions & Decisions

### When to combine layers?
For tiny systems (< 100 LOC), simplify:
- Combine Inputs + Logic
- Skip separate Failsafes layer
- Still keep logic pure

### How to handle async operations?
- Use language-native async patterns
- Logic layer returns promises/futures
- Outputs handle async execution
- Failsafes wrap async calls

### Where do DTOs/models go?
- Domain models: in Logic layer
- Input DTOs: in Inputs layer
- Output DTOs: in Outputs layer
- Shared models: `/core/models`

---

## Getting Help

This scaffold is a starting point. Adapt it to your needs while preserving the core principles:
1. Separate concerns
2. No I/O in business logic
3. Testable components
4. Observable system behavior
5. Fail gracefully

The structure is more important than the specific files.
