# System Telemetry Standard (STS-001) - Taxonomy Usage Guidelines

## Event Type Selection Rules

### When to Use `decision` Events
✅ **USE WHEN**:
- System autonomously chooses between 2+ alternatives
- Choice affects downstream behavior or user experience
- Decision logic can be explained with reasoning steps
- Confidence can be meaningfully calculated

**Examples**:
- AI agent choosing response strategy
- Load balancer selecting target server
- Fraud detection system approving/rejecting transaction
- Auto-scaling system adding/removing instances

❌ **AVOID WHEN**:
- Following deterministic code paths (use `api` or `workflow` instead)
- Simple data retrieval operations
- Configuration-driven behavior without choice
- Preprocessing steps that don't involve decisions

### When to Use `inference` Events  
✅ **USE WHEN**:
- ML model generates predictions or classifications
- AI system produces new content or insights
- Probabilistic reasoning occurs
- Model confidence scores are available

**Examples**:
- LLM generating text response
- Image classification model predicting categories
- Recommendation engine suggesting items
- Sentiment analysis scoring text

❌ **AVOID WHEN**:
- Simple rule-based classification (use `decision.classification`)
- Data transformation without ML (use `data.transformation`)
- Template-based generation (use `decision.generation`)
- Lookup operations (use `data.retrieval`)

### When to Use `validation` Events
✅ **USE WHEN**:
- Checking data against schemas or rules
- Verifying business constraints
- Security validation occurs
- Quality assurance checks run

**Examples**:
- API input parameter validation
- Database constraint checking
- User permission verification  
- Data quality assessment

❌ **AVOID WHEN**:
- Simple existence checks (use `data.retrieval`)
- Authorization after authentication (use `decision.authorization`)
- Performance monitoring (use appropriate category with info severity)
- Logging successful operations (use target category)

### When to Use `fallback` Events
✅ **USE WHEN**:
- System switches to alternative approach due to constraints
- Graceful degradation occurs
- Backup systems activate
- Quality/performance is intentionally reduced

**Examples**:
- Circuit breaker triggering backup service
- Using cached data when real-time unavailable
- Simplified algorithm when resources constrained
- Default response when personalization fails

❌ **AVOID WHEN**:
- Primary system fails completely (use `failure`)
- No degradation occurs (use primary event type)
- Manual override occurs (use `override`)
- Configuration switches behavior (use appropriate category)

### When to Use `failure` Events
✅ **USE WHEN**:
- Operation cannot complete successfully
- Errors prevent normal functionality
- Resources are exhausted
- Dependencies are unavailable

**Examples**:
- Database connection timeouts
- Out of memory errors
- External API returning 500 errors
- Authentication token validation failures

❌ **AVOID WHEN**:
- User input validation fails (use `validation`)
- System gracefully degrades (use `fallback`)
- Expected business logic outcomes (use appropriate category)
- Warnings that don't prevent operation (use warning severity)

### When to Use `override` Events
✅ **USE WHEN**:
- Automated decision is manually superseded
- Emergency procedures are activated
- Administrative intervention occurs
- Policy-based exceptions are made

**Examples**:
- Human approving AI-rejected loan application
- Admin bypassing rate limits for VIP user
- Emergency maintenance mode activation
- Manual failover during incident

❌ **AVOID WHEN**:
- Normal escalation workflows (use `workflow.step`)
- User choosing different option in UI (use `decision`)
- Automated fallback mechanisms (use `fallback`)
- Configuration changes (use appropriate category)

## Severity Level Assignment Rules

### `info` (Level 0) Assignment
✅ **USE FOR**:
- Normal successful operations
- Performance within acceptable ranges
- Routine maintenance activities
- Expected system behavior

**Thresholds**:
- Response time < 95th percentile
- Error rate < 0.1%
- All dependencies healthy
- No user complaints

### `degraded` (Level 1) Assignment
✅ **USE FOR**:
- Performance 10-50% slower than baseline
- Non-critical features disabled
- Fallback mechanisms active
- Quality reduction but functionality preserved

**Thresholds**:
- Response time 95th-99th percentile
- Error rate 0.1-1%
- Some dependencies degraded
- Minimal user complaints

### `warning` (Level 2) Assignment
✅ **USE FOR**:
- Performance 50-100% slower than baseline
- Resource usage approaching limits
- Error rates trending upward
- Potential for user impact

**Thresholds**:
- Response time > 99th percentile
- Error rate 1-5%
- Critical dependencies degraded
- Moderate user complaints

### `critical` (Level 3) Assignment
✅ **USE FOR**:
- User-visible service disruption
- Data integrity at risk
- Security incidents
- Complete feature unavailability

**Thresholds**:
- Response time > 2x baseline
- Error rate > 5%
- Critical dependencies failed
- High volume user complaints

## Error Classification Guidelines

### System vs Infrastructure Distinction
**`system` errors**: Internal to your application/service
**`infrastructure` errors**: External dependencies you don't control

**Examples**:
- Database query timeout in your cluster → `system.database`
- AWS RDS unavailable → `infrastructure.database`
- Your service out of memory → `system.memory`
- Cloud provider instance failure → `infrastructure.cloud`

### Model vs Data Error Distinction
**`model` errors**: AI/ML model-specific issues
**`data` errors**: Data quality/format problems that could affect any system

**Examples**:
- Model inference crash → `model.inference`
- Invalid JSON in model input → `data.format`
- Model accuracy degradation → `model.performance`
- Missing required data fields → `data.missing`

### User vs Validation Error Distinction
**`user` errors**: User's fault or limitation
**`validation` errors**: System's data checking process

**Examples**:
- User provides invalid email format → `user.input`
- Email validation rule fails to catch edge case → `validation.business_rules`
- User exceeds rate limit → `user.rate_limit`
- Rate limiting logic misconfigured → `system.configuration`

## User Impact Scale Guidelines

### Affected User Count Calculation
**Count Rules**:
- Count actual users experiencing degradation
- Include users who would be affected if they tried to use the service
- Exclude users not using affected functionality
- Use estimates for large populations (round to nearest order of magnitude)

**Examples**:
- API endpoint down used by 5,000 daily users → 5,000 affected
- Optional feature disabled used by 10% of users → 10% of daily active users
- Background job failure not visible to users → 0 affected
- Database slow affecting all operations → All daily active users

### Business Impact Assessment
**Revenue Impact Factors**:
- Direct revenue loss (e-commerce, subscriptions)
- Customer satisfaction degradation
- SLA violation penalties
- Reputation damage potential

**Operational Impact Factors**:
- Support ticket volume increase
- Engineering time required for resolution
- Compliance or legal implications
- Data loss or corruption risk

## Anti-Patterns to Avoid

### Overlogging Anti-Patterns

❌ **INFO events for every function call**
```json
// DON'T: Log every routine operation
{"event_type": "decision.routing", "severity": "info", "reasoning": "Called getUserProfile()"}
```
✅ **Log meaningful decisions only**
```json
// DO: Log when actual decisions are made
{"event_type": "decision.routing", "severity": "info", "reasoning": "Selected premium user flow based on subscription tier"}
```

❌ **SUCCESS events for expected outcomes**
```json
// DON'T: Log when everything works as designed
{"event_type": "validation.input", "error_class": "none", "user_impact": {"severity": "none"}}
```
✅ **Log validation failures and edge cases**
```json
// DO: Log when validation catches issues
{"event_type": "validation.input", "error_class": "user.input", "user_impact": {"severity": "low"}}
```

### Fake Confidence Anti-Patterns

❌ **Hardcoded confidence values**
```json
// DON'T: Use fixed confidence regardless of actual certainty
{"confidence": 0.95, "decision_path": [{"reasoning": "Default response"}]}
```
✅ **Calculate confidence based on real factors**
```json
// DO: Base confidence on actual model scores or rule certainty
{"confidence": 0.73, "decision_path": [{"reasoning": "Model prediction score: 0.73, training data coverage: good"}]}
```

❌ **Binary confidence (0.0 or 1.0 only)**
```json
// DON'T: Only use extremes
{"confidence": 1.0, "decision_path": [{"reasoning": "Rule matched"}]}
```
✅ **Use nuanced confidence scoring**
```json
// DO: Reflect actual uncertainty
{"confidence": 0.87, "decision_path": [{"reasoning": "Rule matched with 87% historical accuracy"}]}
```

### Incorrect Categorization Anti-Patterns

❌ **Using 'decision' for deterministic operations**
```json
// DON'T: Call database lookups decisions
{"event_type": "decision.data_retrieval", "confidence": 1.0}
```
✅ **Use appropriate data category**
```json
// DO: Use data category for data operations
{"event_type": "data.retrieval", "confidence": 1.0}
```

❌ **Using 'critical' severity for minor issues**
```json
// DON'T: Over-escalate severity
{"severity": "critical", "user_impact": {"affected_users": 1}}
```
✅ **Match severity to actual impact**
```json
// DO: Use proportional severity
{"severity": "degraded", "user_impact": {"affected_users": 1}}
```

### Inconsistent Taxonomy Usage Anti-Patterns

❌ **Mixing taxonomy versions**
```json
// DON'T: Use old and new categories inconsistently
{"event_type": "api.request"}  // Old style
{"event_type": "inference.generation"}  // New taxonomy style
```
✅ **Consistent taxonomy application**
```json
// DO: Use consistent taxonomy throughout system
{"event_type": "api.request"}  // Consistently old
// OR
{"event_type": "api.request"}  // Consistently new
```

❌ **Vague error classification**
```json
// DON'T: Use 'unknown' as default
{"error_class": "unknown", "payload": {"error_details": {"message": "Database timeout"}}}
```
✅ **Specific error classification**
```json
// DO: Use specific categories when information is available
{"error_class": "infrastructure.database", "payload": {"error_details": {"message": "Database timeout"}}}
```

## Validation and Quality Assurance

### Automated Checks
**Implement validation rules**:
- Event type matches allowed taxonomy
- Severity aligns with user impact scale
- Error class is specific, not 'unknown' when details available
- Confidence values are meaningful (not always 0.0 or 1.0)
- Affected user counts match severity levels

### Human Review Triggers
**Flag events for review when**:
- Critical severity with < 100 affected users
- High confidence (> 0.9) with complex decision paths
- 'unknown' error class with detailed error messages
- Inconsistent severity and impact classifications

### Taxonomy Compliance Monitoring
**Track metrics**:
- Percentage of events using formal taxonomy
- Distribution of event types and severities
- Frequency of 'unknown' classifications
- Confidence score distributions by event type