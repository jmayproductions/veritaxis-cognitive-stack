# TELEMETRY IMPLEMENTATION GUIDE
# How to instrument your system with this schema

# =============================================================================
# QUICK START
# =============================================================================

## 1. Choose Your Instrumentation Library

RECOMMENDED_LIBRARIES:
  Python:
    - structlog (structured logging)
    - prometheus_client (metrics)
    - opentelemetry (tracing)
  
  JavaScript/TypeScript:
    - winston (structured logging)
    - prom-client (metrics)
    - @opentelemetry/api (tracing)
  
  Go:
    - zap (structured logging)
    - prometheus/client_golang (metrics)
    - opentelemetry-go (tracing)
  
  Rust:
    - tracing (logging + spans)
    - prometheus (metrics)
    - opentelemetry-rust (tracing)

## 2. Initialize Logger with Schema

EXAMPLE_PYTHON:
  ```python
  import structlog
  
  logger = structlog.get_logger()
  
  # On request start
  logger.info(
      "request.started",
      correlation_id=generate_uuid(),
      request_id=request.id,
      endpoint=request.path,
      method=request.method
  )
  
  # On validation
  logger.info(
      "input.validation.started",
      correlation_id=ctx.correlation_id,
      layer="inputs",
      operation=validator_name,
      input_size_bytes=len(request.body)
  )
  ```

EXAMPLE_JAVASCRIPT:
  ```javascript
  const winston = require('winston');
  
  const logger = winston.createLogger({
    format: winston.format.json(),
    transports: [new winston.transports.Console()]
  });
  
  // On request start
  logger.info({
    event: 'request.started',
    correlation_id: generateUuid(),
    request_id: req.id,
    endpoint: req.path,
    method: req.method
  });
  ```

## 3. Emit Metrics

EXAMPLE_PYTHON:
  ```python
  from prometheus_client import Counter, Histogram
  
  requests_total = Counter(
      'requests_total',
      'Total requests',
      ['endpoint', 'method', 'status_code']
  )
  
  request_duration = Histogram(
      'requests_duration_ms',
      'Request duration',
      ['endpoint', 'layer']
  )
  
  # Usage
  requests_total.labels(
      endpoint='/api/users',
      method='GET',
      status_code=200
  ).inc()
  
  with request_duration.labels(endpoint='/api/users', layer='logic').time():
      result = execute_business_logic()
  ```

# =============================================================================
# LAYERED INSTRUMENTATION
# =============================================================================

## Input Layer Instrumentation

PATTERN:
  ```
  function validate_input(input, rules):
      # Start event
      log("input.validation.started", {
          operation: rules.name,
          input_size_bytes: sizeof(input)
      })
      
      start_time = now()
      
      try:
          result = apply_validation(input, rules)
          
          # Success event
          log("input.validation.success", {
              duration_ms: elapsed(start_time),
              rules_passed: len(rules)
          })
          
          # Metric
          metric.histogram("inputs.validation.duration_ms",
              elapsed(start_time),
              tags={validation_rule: rules.name, success: true}
          )
          
          return result
          
      except ValidationError as error:
          # Failure event
          log("input.validation.failure", {
              duration_ms: elapsed(start_time),
              failed_rules: error.rules,
              error_class: "ValidationError"
          })
          
          # Metric
          metric.counter("inputs.validation.failures",
              tags={rule_name: error.rule, error_type: error.type}
          )
          
          raise
  ```

## Logic Layer Instrumentation

PATTERN:
  ```
  function execute_business_rule(rule, context):
      # Start event
      log("logic.execution.started", {
          business_rule: rule.name,
          operation_type: rule.type
      })
      
      start_time = now()
      
      try:
          decision = evaluate_rule(rule, context)
          
          # Success event with confidence
          log("logic.execution.success", {
              duration_ms: elapsed(start_time),
              decision_outcome: decision.outcome,
              confidence_score: decision.confidence,
              branch_taken: decision.branch
          })
          
          # Metrics
          metric.histogram("logic.execution.duration_ms",
              elapsed(start_time),
              tags={business_rule: rule.name}
          )
          
          metric.counter("logic.decision.outcomes",
              tags={
                  business_rule: rule.name,
                  outcome: decision.outcome,
                  branch: decision.branch
              }
          )
          
          return decision
          
      except Exception as error:
          # Failure event
          log("logic.execution.failure", {
              duration_ms: elapsed(start_time),
              error_class: error.class,
              error_message: error.message
          })
          
          raise
  ```

## Output Layer Instrumentation

PATTERN:
  ```
  function format_output(data, format):
      # Start event
      log("output.format.started", {
          formatter: format.name,
          output_type: format.type,
          data_size: sizeof(data)
      })
      
      start_time = now()
      
      try:
          result = serialize(data, format)
          
          # Success event
          log("output.format.success", {
              duration_ms: elapsed(start_time),
              output_size_bytes: sizeof(result)
          })
          
          return result
          
      except SerializationError as error:
          # Failure event
          log("output.format.failure", {
              error_class: "SerializationError",
              serialization_error: error.message
          })
          
          raise
  ```

## Failsafe Layer Instrumentation

PATTERN:
  ```
  function retry_with_backoff(operation, config):
      attempt = 0
      
      while attempt < config.max_attempts:
          attempt += 1
          
          # Log retry attempt
          log("failsafe.retry.attempt", {
              operation: operation.name,
              attempt_number: attempt,
              max_attempts: config.max_attempts,
              idempotent: operation.idempotent
          })
          
          # Metric
          metric.counter("failsafe.retries.attempted",
              tags={operation: operation.name, attempt_number: attempt}
          )
          
          try:
              result = operation.execute()
              return result
              
          except RetryableError as error:
              if attempt >= config.max_attempts:
                  # Exhausted
                  log("failsafe.retry.exhausted", {
                      operation: operation.name,
                      total_attempts: attempt,
                      final_error: error.message
                  })
                  
                  metric.counter("failsafe.retries.exhausted",
                      tags={operation: operation.name, error_class: error.class}
                  )
                  
                  raise
              
              # Backoff
              sleep(calculate_backoff(attempt))
  ```

# =============================================================================
# ERROR CLASSIFICATION HELPER
# =============================================================================

CLASSIFICATION_FUNCTION:
  ```
  function classify_error(error):
      # Terminal errors - never retry
      if error in [OutOfMemoryError, DiskFullError, SecurityBreach]:
          return {
              class: "TerminalError",
              severity: "FATAL",
              recoverable: false,
              retry_safe: false,
              category: determine_terminal_category(error)
          }
      
      # Transient errors - safe to retry
      if error in [TimeoutError, RateLimitError, ServiceUnavailable]:
          return {
              class: "TransientError",
              severity: "WARN",
              recoverable: true,
              retry_safe: true
          }
      
      # Validation errors - user error, don't retry
      if error in [ValidationError, InvalidInput]:
          return {
              class: "ValidationError",
              severity: "WARN",
              recoverable: true,  # User can fix input
              retry_safe: false   # Same input will fail again
          }
      
      # Business rule violations
      if error in [InsufficientFunds, ConflictDetected]:
          return {
              class: "BusinessRuleViolation",
              severity: "ERROR",
              recoverable: false,
              retry_safe: false
          }
      
      # Default: unknown error
      return {
          class: "UnknownError",
          severity: "ERROR",
          recoverable: false,
          retry_safe: false
      }
  ```

# =============================================================================
# CONFIDENCE SCORE HELPERS
# =============================================================================

CONFIDENCE_CALCULATION:
  ```
  function calculate_confidence(data_source, freshness, validation_status):
      base_confidence = 1.0
      
      # Reduce based on data source
      if data_source == "cache":
          base_confidence *= 0.9
      elif data_source == "fallback":
          base_confidence *= 0.7
      elif data_source == "static":
          base_confidence *= 0.5
      
      # Reduce based on freshness
      age_seconds = now() - data.timestamp
      if age_seconds > 3600:        # > 1 hour
          base_confidence *= 0.6
      elif age_seconds > 300:       # > 5 minutes
          base_confidence *= 0.8
      elif age_seconds > 60:        # > 1 minute
          base_confidence *= 0.95
      
      # Reduce if validation failed
      if validation_status == "partial":
          base_confidence *= 0.9
      elif validation_status == "failed":
          base_confidence *= 0.5
      
      return base_confidence
  ```

# =============================================================================
# SAMPLING STRATEGIES
# =============================================================================

## When to Sample

SAMPLE_WHEN:
  - High throughput (>1000 req/s)
  - Verbose debug logging
  - Large payload logging
  - Telemetry overhead > 10%

## Sampling Patterns

CONSISTENT_SAMPLING:
  ```
  # Same request always sampled together
  should_sample = hash(correlation_id) % 100 < sample_rate_percent
  ```

ADAPTIVE_SAMPLING:
  ```
  # Adjust rate based on load
  if throughput > 1000:
      sample_rate = 10  # 10%
  elif throughput > 100:
      sample_rate = 50  # 50%
  else:
      sample_rate = 100 # 100%
  ```

PRIORITY_SAMPLING:
  ```
  # Always log errors, sample success
  if event.level in ["ERROR", "FATAL"]:
      should_log = true
  else:
      should_log = should_sample(correlation_id)
  ```

# =============================================================================
# COST OPTIMIZATION
# =============================================================================

OPTIMIZATION_CHECKLIST:
  - [ ] Use async logging (non-blocking)
  - [ ] Sample high-volume events
  - [ ] Set appropriate log retention (7-30 days)
  - [ ] Use log levels effectively (WARN+ in prod)
  - [ ] Aggregate metrics before sending
  - [ ] Compress log payloads
  - [ ] Truncate large fields
  - [ ] Remove PII to avoid compliance costs
  - [ ] Use local aggregation before cloud export

COST_FORMULA:
  ```
  daily_cost = (
      (log_volume_gb * ingestion_cost_per_gb) +
      (log_volume_gb * storage_cost_per_gb_per_day) +
      (query_count * query_cost_per_million)
  )
  
  # Optimize when: daily_cost > compute_cost * 0.1
  ```
