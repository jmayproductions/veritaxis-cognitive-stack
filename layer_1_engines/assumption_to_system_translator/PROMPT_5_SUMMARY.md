# PROMPT 5: Telemetry, Signals & Early-Warning Design - Complete Implementation

## Overview

PROMPT 5 is the fifth and final stage of the AST Framework. It transforms system logic, failures, and degradation strategies into **minimum viable observability**: signals, events, metrics, and alerts that detect failures early rather than explaining them later.

## Key Philosophy

**"Failures detected early, not explained later."**

The goal is not comprehensive logging. The goal is **high signal-to-noise telemetry** that maps directly to failure modes, triggers alerts before users complain, and provides confidence indicators for degradation.

## Implementation Files

### 1. `telemetry.py` - Data Models

**Core Classes:**
- `TelemetryDomain`: Represents one observability domain (Inputs, Logic, Outputs, Performance, Safety, Business)
- `Signal`: Measurable indicator with normal range and failure threshold
- `LogEvent`: Discrete occurrence to log with trigger condition and severity
- `Metric`: Aggregated measurement with alert threshold
- `ConfidenceIndicator`: Signal that triggers degradation when uncertain
- `RetentionRequirement`: Audit/compliance retention policy

**Key Features:**
- Signal-to-noise ratio calculation (total observability points / covered failures)
- Critical logging detection (ERROR/CRITICAL events)
- Long retention detection (>365 days)
- Export to markdown specification

**Data Structure:**
```python
TelemetryDomain(
    telemetry_id="TEL001",
    domain_name="Database Performance",
    covers_failure_ids=["F1", "F5", "F12"],
    signals=[
        Signal(
            signal_name="write_latency_ms",
            data_type="float",
            normal_range="10-50",
            failure_threshold=">5000",
            associated_failure_ids=["F1"]
        )
    ],
    events=[
        LogEvent(
            event_name="database_connection_failed",
            trigger_condition="connection timeout",
            severity_level="ERROR"
        )
    ],
    metrics=[
        Metric(
            metric_name="avg_query_latency_ms",
            aggregation_method="P95",
            alert_threshold=">1000ms"
        )
    ]
)
```

### 2. `telemetry_designer.py` - Claude-Powered Telemetry Design

**Purpose:** Uses Claude Sonnet 4.5 to design structured observability from logic, failures, and degradation strategies.

**System Prompt:**
> "You are a systems observability engineer. You design telemetry so failures are detected early, not explained later."

**Design Process:**
1. Takes `SystemLogic`, `FailureTaxonomy`, and `DegradationStrategy` objects
2. Builds context for Claude:
   - All system inputs/conditions/outputs from logic
   - All failure classes, detection methods, blast radius
   - All degraded modes and exit criteria (which need observable signals)
3. Claude generates telemetry domains organized by:
   - Inputs (user input validation, rate limiting)
   - Logic (business rule execution, decision correctness)
   - Outputs (API responses, database writes)
   - Performance (latency, throughput, resource usage)
   - Safety (security, data integrity, harm prevention)
   - Business (revenue, compliance, legal obligations)
4. Parses Claude response into structured `TelemetryDomain` objects

**Validation:**
- Every signal has a failure threshold (not just "monitor this")
- Signals are linked to specific failure IDs
- Signal-to-noise ratio < 10 (realistic logging volume)
- Confidence indicators exist for degradation triggers

### 3. `telemetry_ledger.py` - Storage & Coverage Analysis

**Purpose:** Persistent JSON storage with advanced querying for telemetry coverage.

**Key Methods:**

**Storage:**
- `add_domain(domain)`: Add single telemetry domain
- `add_domains_batch(domains)`: Bulk add
- `get_domain(telemetry_id)`: Retrieve by ID
- `get_all()`: Get all domains
- `save()` / `load()`: Persist to `telemetry_ledger.json`

**Analysis:**
- `coverage_analysis()`: Returns:
  - Total domains
  - Failures covered (distinct failure IDs across all domains)
  - Total signals, events, metrics
  - Average signal-to-noise ratio
  - Count of domains with critical logging
  - Count of domains with long retention (>365 days)
  - Count of domains with high audit importance

- `silent_failures(all_failure_ids)`: **CRITICAL ANALYSIS**
  - Takes list of all failure IDs from PROMPT 3
  - Returns failure IDs with NO telemetry coverage
  - These are "silent failures" that will surprise operators

- `observability_complexity()`: Returns complexity level and score
  - "Low" (score <5): Focused, high signal-to-noise
  - "Medium" (5-10): Reasonable logging volume
  - "High" (10-20): Risk of alert fatigue
  - "Very High" (>20): Logging explosion, needs refinement

- `retention_summary()`: Aggregates all retention requirements

**Specialized Queries:**
- `get_covering_failure(failure_id)`: Find telemetry domain covering specific failure
- `get_critical_logging()`: Domains with ERROR/CRITICAL events
- `get_long_retention()`: Domains requiring >365 day retention
- `get_high_audit()`: Domains with HIGH audit importance

### 4. `telemetry_exporter.py` - Export Artifacts

**Purpose:** Generate production-ready specifications from telemetry ledger.

**Components:**

**TelemetryExporter:**
- `to_json(domains)`: Structured JSON export
- `to_spec_format(domains)`: Human-readable markdown specification
- `export_ledger(ledger, output_dir)`: Export all formats to directory

**AlertRulesGenerator:**
- `generate_alert_rules(ledger)`: Creates alert specification from:
  - **Signal Alerts**: Trigger when signal exceeds failure threshold
  - **Metric Alerts**: Trigger when metric exceeds alert threshold
  - **Event Alerts**: Trigger on ERROR/CRITICAL log events
- Output: Markdown document with alert name, condition, severity, action
- `save_alert_rules(ledger, output_path)`: Write to file

**DashboardGenerator:**
- `generate_dashboard_spec(ledger)`: Creates monitoring dashboard layout:
  - **Overview Panel**: System-wide health metrics
  - **Domain Panels**: One panel per telemetry domain (Inputs, Logic, Outputs, etc.)
  - Each panel shows: signals, key metrics, recent events
- Output: Markdown specification for dashboard implementation
- `save_dashboard_spec(ledger, output_path)`: Write to file

**CoverageReport:**
- `generate_coverage_report(ledger, all_failure_ids)`: Comprehensive coverage analysis:
  - **Covered Failures**: Which failures have telemetry (with domain mapping)
  - **Silent Failures**: **CRITICAL** - failures with NO telemetry
  - **Coverage Rate**: Percentage of failures with observability
  - **Quality Metrics**: Signal-to-noise, complexity level
- Output: Markdown report highlighting gaps
- `save_coverage_report(ledger, all_failure_ids, output_path)`: Write to file

**LoggingSpecification:**
- `generate_logging_spec(ledger)`: Application logging requirements:
  - **Retention Policy**: Aggregated from all domains
  - **Events by Severity**: What to log at DEBUG/INFO/WARNING/ERROR/CRITICAL
  - Per domain: What events to emit, with what fields
- Output: Implementation guide for developers
- `save_logging_spec(ledger, output_path)`: Write to file

### 5. `telemetry_cli.py` - Command-Line Interface

**Commands:**

**Design Telemetry:**
```bash
python -m assumption_to_system_translator.telemetry_cli design \
  -l logic_ledger.json \
  -f failure_ledger.json \
  -d degradation_ledger.json \
  -o telemetry_ledger.json
```
- Loads logic, failures, and strategies
- Designs telemetry domains using Claude
- Analyzes coverage and identifies silent failures
- Saves to `telemetry_ledger.json`

**List Domains:**
```bash
python -m assumption_to_system_translator.telemetry_cli list -l telemetry_ledger.json
```
- Shows all telemetry domains with counts

**Show Domain Details:**
```bash
python -m assumption_to_system_translator.telemetry_cli show TEL001 -l telemetry_ledger.json
```
- Displays full specification for one domain
- Includes validation warnings if quality issues detected

**Coverage Analysis:**
```bash
python -m assumption_to_system_translator.telemetry_cli coverage \
  -l telemetry_ledger.json \
  -f failure_ledger.json
```
- Shows observability coverage rate
- Lists silent failures (NO TELEMETRY)
- Shows quality metrics (signal-to-noise, complexity)

**Generate Alert Rules:**
```bash
python -m assumption_to_system_translator.telemetry_cli alerts \
  -l telemetry_ledger.json \
  -o alert_rules.md
```
- Generates production alert specification
- Maps alerts to failure modes

**Generate Dashboard:**
```bash
python -m assumption_to_system_translator.telemetry_cli dashboard \
  -l telemetry_ledger.json \
  -o dashboard_spec.md
```
- Creates monitoring dashboard layout
- Organized by telemetry domain

**Generate Logging Spec:**
```bash
python -m assumption_to_system_translator.telemetry_cli logging \
  -l telemetry_ledger.json \
  -o logging_spec.md
```
- Application logging requirements
- Retention policies, event specifications

**Generate Coverage Report:**
```bash
python -m assumption_to_system_translator.telemetry_cli coverage-report \
  -l telemetry_ledger.json \
  -f failure_ledger.json \
  -o coverage_report.md
```
- Identifies silent failures
- Shows coverage gaps
- Risk assessment

**Export All:**
```bash
python -m assumption_to_system_translator.telemetry_cli export \
  -l telemetry_ledger.json \
  -f all \
  -o ./exports
```

## Quality Standards

### ✅ Good Telemetry Design

1. **Every critical failure has at least one signal**
   - No "we'll figure it out when it happens"
   - Detection before user complaints

2. **Signals have concrete thresholds**
   - NOT "seems slow" or "high error rate"
   - YES "write_latency_ms > 5000" or "error_rate > 0.01"

3. **Signal-to-noise ratio < 10**
   - Avoid logging everything "just in case"
   - Focus on failure-relevant signals

4. **Coverage analysis identifies gaps**
   - Explicitly acknowledge which failures are silent
   - Prioritize instrumentation work

5. **Alert rules map to failure modes**
   - Every alert has a runbook action
   - No alerts for "interesting but harmless" events

6. **Dashboards organized by domain**
   - Inputs (user validation, rate limits)
   - Logic (business rules, decision correctness)
   - Outputs (API responses, database writes)
   - Performance (latency, throughput)
   - Safety (security, harm prevention)
   - Business (revenue, compliance)

7. **Retention matches audit requirements**
   - Financial transactions: 7 years
   - Healthcare: Per regulation
   - General logs: 30-90 days

### 🚫 Bad Telemetry Design

1. **All failures covered with telemetry**
   - Unrealistic
   - Shows lack of prioritization
   - Silent failures are normal, acknowledge them

2. **Signal-to-noise > 20**
   - Logging explosion
   - Alert fatigue guaranteed
   - Refine to critical signals only

3. **No confidence indicators**
   - Can't trigger degradation automatically
   - Defeats purpose of PROMPT 4 strategies

4. **Retention = 7 days for everything**
   - Ignores legal/audit requirements
   - Can't investigate incidents from last month

5. **Vague thresholds**
   - "Monitor for slowness"
   - "Check if errors increase"
   - Not actionable for automation

## Integration with Previous Prompts

### PROMPT 2 (Logic) → Signals
- Logic inputs → Input validation signals
- Logic conditions → Condition evaluation events
- Logic outputs → Output delivery metrics

### PROMPT 3 (Failures) → Coverage
- Every failure should ideally have telemetry
- Detection method from PROMPT 3 maps to Signal in PROMPT 5
- Time-to-detection validated by observable signals

### PROMPT 4 (Degradation) → Confidence Indicators
- Exit criteria from PROMPT 4 require observable signals
- Confidence indicators trigger degradation entry
- Exit criteria signals trigger recovery

## Example Output

### Telemetry Domain: Database Performance

```markdown
Telemetry ID: TEL001
Domain: Database Performance
Covers Failures: F1 (Data Integrity Corruption), F5 (Dependency Failure)

Signals:
1. write_latency_ms
   - Type: float
   - Normal Range: 10-50ms
   - Failure Threshold: >5000ms
   - Triggers: F1 (database slow write corruption)

2. connection_pool_exhausted
   - Type: boolean
   - Normal: false
   - Failure Threshold: true
   - Triggers: F5 (database unavailable)

Events to Log:
1. database_connection_failed
   - Trigger: Connection timeout after 30s
   - Severity: ERROR
   - Required Fields: [connection_string, error_message, retry_count]

2. query_timeout
   - Trigger: Query execution > 30s
   - Severity: WARNING
   - Required Fields: [query_id, duration_ms, table_name]

Metrics:
1. avg_query_latency_ms
   - Aggregation: P95 (95th percentile)
   - Alert Threshold: >1000ms
   - Meaning: User-facing query slowness

2. failed_queries_per_minute
   - Aggregation: Count
   - Alert Threshold: >10
   - Meaning: System-wide database health

Confidence Indicators:
1. replication_lag_seconds
   - Degrade When: >10
   - Meaning: Read replicas are stale, data consistency at risk

Retention Requirements:
- Query performance logs: 90 days (audit: MEDIUM)
- Error events: 365 days (audit: HIGH)
- Connection failures: 180 days (audit: HIGH)

Signal-to-Noise Ratio: 7.0 (Low complexity, focused signals)
```

### Alert Rules Generated

```markdown
# Alert Rules Specification

## Signal Alerts

### Alert: DatabaseWriteLatencyHigh
- **Condition**: write_latency_ms > 5000 for 30 seconds
- **Severity**: CRITICAL
- **Action**: 
  1. Check database_connection_failed events in last 5 minutes
  2. If present, escalate to on-call DBA
  3. Trigger degradation strategy D1 (read-only mode)
  4. Page on-call if persists > 5 minutes

### Alert: ConnectionPoolExhausted
- **Condition**: connection_pool_exhausted == true
- **Severity**: CRITICAL
- **Action**:
  1. Scale up connection pool if autoscaling available
  2. Check for connection leaks in application logs
  3. Trigger degradation strategy D1 if recovery fails in 2 minutes

## Metric Alerts

### Alert: QueryLatencyP95High
- **Condition**: avg_query_latency_ms (P95) > 1000ms
- **Severity**: WARNING
- **Action**:
  1. Review slow query log
  2. Check for missing indexes
  3. Alert developer channel, not page

### Alert: FailedQueriesSpike
- **Condition**: failed_queries_per_minute > 10
- **Severity**: ERROR
- **Action**:
  1. Check database_connection_failed events
  2. Verify database availability
  3. Page on-call if rate > 50/min for 2 minutes

## Event Alerts

### Alert: DatabaseConnectionFailures
- **Condition**: database_connection_failed event count > 5 in 1 minute
- **Severity**: CRITICAL
- **Action**:
  1. Verify database is up
  2. Check network connectivity
  3. Page on-call DBA immediately
```

### Coverage Report

```markdown
# Telemetry Coverage Report

## Summary
- **Total Failures**: 42
- **Failures with Telemetry**: 35
- **Silent Failures**: 7
- **Coverage Rate**: 83.3%

## Covered Failures

### F1: Data Integrity Corruption (CRITICAL)
- **Domain**: Database Performance (TEL001)
- **Signals**: write_latency_ms
- **Events**: database_connection_failed
- **Metrics**: avg_query_latency_ms

### F5: Dependency Failure (HIGH)
- **Domain**: Database Performance (TEL001)
- **Signals**: connection_pool_exhausted
- **Events**: database_connection_failed

... (35 total)

## ⚠️ SILENT FAILURES (NO TELEMETRY)

### F23: Logic Error in Discount Calculation (MEDIUM)
- **Why Silent**: Business logic errors require transaction-level validation
- **Risk**: Users charged wrong amounts, refunds required
- **Recommendation**: Add discount_calculation_mismatch event when expected != actual

### F28: Third-Party API Rate Limit (LOW)
- **Why Silent**: External dependency, no control over their limits
- **Risk**: Feature degradation without notification
- **Recommendation**: Add api_rate_limit_hit signal, track 429 responses

### F31: Timezone Conversion Bug (LOW)
- **Why Silent**: Logic bug, not infrastructure failure
- **Risk**: Users see wrong times, confusion but not harm
- **Recommendation**: Add timezone_mismatch event in critical flows (appointments)

... (7 total)

## Quality Metrics
- **Signal-to-Noise Ratio**: 6.8 (LOW - good)
- **Observability Complexity**: MEDIUM
- **Critical Logging Domains**: 8
- **Long Retention Domains**: 5
- **High Audit Domains**: 3
```

## Benefits

### 1. Failure Detection vs Explanation
- **Old way**: Failure happens → users complain → investigate logs → "what happened?"
- **New way**: Signal fires → alert triggers → runbook executes → failure prevented or minimized

### 2. No Silent Failures
- Coverage report explicitly lists failures with no telemetry
- Forces conscious decision: "We accept this will be silent" or "Add instrumentation"

### 3. Degradation Automation
- Confidence indicators enable automatic degradation
- Exit criteria use observable signals, not human judgment
- PROMPT 4 strategies become executable, not theoretical

### 4. Alert Fatigue Prevention
- Signal-to-noise ratio forces prioritization
- Only alerts that map to failure modes and runbook actions
- No "interesting but useless" monitoring

### 5. Production-Ready Specifications
- Alert rules map to monitoring system config
- Dashboard specs guide implementation
- Logging specs tell developers exactly what to emit

## Common Patterns

### Pattern 1: Input Validation Domain
```python
TelemetryDomain(
    domain_name="Input Validation",
    signals=[
        Signal("malformed_request_rate", ">0.01", ["F2"]),  # 1% error rate
        Signal("rate_limit_breaches", ">10", ["F4"])
    ],
    events=[
        LogEvent("input_validation_failed", "Invalid JSON", "WARNING"),
        LogEvent("sql_injection_attempt", "Suspicious input pattern", "CRITICAL")
    ]
)
```

### Pattern 2: Business Logic Domain
```python
TelemetryDomain(
    domain_name="Business Logic Correctness",
    events=[
        LogEvent("discount_mismatch", "Calculated != Expected", "ERROR"),
        LogEvent("inventory_underflow", "Sold more than available", "CRITICAL")
    ],
    metrics=[
        Metric("transaction_failures_per_hour", "Count", ">50")
    ]
)
```

### Pattern 3: Safety Domain
```python
TelemetryDomain(
    domain_name="User Safety",
    events=[
        LogEvent("harmful_content_detected", "AI flagged content", "CRITICAL"),
        LogEvent("unauthorized_access_attempt", "Auth bypass", "CRITICAL")
    ],
    confidence_indicators=[
        ConfidenceIndicator("ai_confidence_score", "<0.6", "Content moderation uncertain")
    ]
)
```

## Files Generated

- `telemetry_ledger.json`: Persistent storage of all telemetry domains
- `alert_rules.md`: Production alert configuration
- `dashboard_spec.md`: Monitoring dashboard layout
- `coverage_report.md`: Silent failure analysis
- `logging_spec.md`: Application logging requirements

## Next Steps After PROMPT 5

1. **Implement Instrumentation**
   - Add signal collection to codebase
   - Emit log events at critical points
   - Collect metrics with appropriate aggregation

2. **Configure Monitoring System**
   - Import alert rules into Datadog/New Relic/CloudWatch
   - Build dashboards per specification
   - Set up retention policies

3. **Validate Coverage**
   - Chaos engineering: Trigger each failure mode
   - Verify telemetry fires correctly
   - Validate alert routing and runbook execution

4. **Address Silent Failures**
   - Review coverage report
   - Prioritize instrumentation for critical silent failures
   - Accept risk for low-severity silent failures

5. **Connect to PROMPT 4 Degradation**
   - Ensure exit criteria signals are implemented
   - Verify confidence indicators trigger degradation correctly
   - Test degradation entry and recovery

## Success Criteria

✅ Coverage rate >70% (some silent failures expected)
✅ Signal-to-noise ratio <10 (focused, not exhaustive)
✅ Every PROMPT 4 exit criteria has corresponding signal
✅ Alert rules map 1:1 to failure modes from PROMPT 3
✅ Dashboard organized by domain, not by technology
✅ Retention policies match audit/legal requirements
✅ Silent failures explicitly acknowledged with risk assessment

## Conclusion

PROMPT 5 completes the AST framework by ensuring failures are **detected early, not explained later**. Combined with PROMPT 4 degradation, this enables systems that:

1. **Detect** failures via telemetry
2. **Degrade** gracefully via feature flags
3. **Recover** automatically via exit criteria signals
4. **Alert** operators with runbook actions

The result: professional failure behavior that preserves user trust and business continuity.
