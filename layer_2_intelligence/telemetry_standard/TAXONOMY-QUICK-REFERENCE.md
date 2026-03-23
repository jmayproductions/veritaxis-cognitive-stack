# System Telemetry Standard (STS-001) - Taxonomy Quick Reference

## Event Type Quick Lookup

| Category | Sub-type | Use When | Example |
|----------|----------|----------|---------|
| **decision** | classification | Categorizing data/inputs | "Classify customer support ticket as 'billing'" |
| | routing | Choosing paths/destinations | "Route user to premium support agent" |
| | approval | Automated approve/reject | "Auto-approve loan under $5,000" |
| | escalation | Deciding to escalate | "Escalate complex case to human" |
| | resource_allocation | CPU/memory/bandwidth choices | "Allocate 2GB RAM to high-priority process" |
| **inference** | generation | AI content creation | "Generate email response using LLM" |
| | prediction | Forecasting/probability | "Predict 85% chance of customer churn" |
| | classification | ML categorization | "Classify image as 'cat' with 94% confidence" |
| | embedding | Vector representation | "Generate 512-dim embedding for search" |
| | reasoning | Multi-step logic | "Chain reasoning: premise → conclusion" |
| **validation** | input | User input checking | "Validate email format in form submission" |
| | schema | Data structure verification | "Check JSON against API schema" |
| | business_rules | Domain logic verification | "Verify user age >= 18 for account type" |
| | security | Security constraint check | "Verify HTTPS requirement for payment API" |
| | data_quality | Completeness/accuracy | "Check required fields 95% populated" |
| **fallback** | service | Switch to backup | "Use backup payment processor" |
| | algorithm | Simpler/faster method | "Use linear search when tree unavailable" |
| | data_source | Alternative data | "Use cached weather when API down" |
| | cache | Serve stale data | "Return 2-hour old cache during peak load" |
| | default | Default behavior | "Show default avatar when image fails" |
| **failure** | timeout | Time limit exceeded | "Database query timeout after 30s" |
| | resource | Resource exhaustion | "Out of memory during image processing" |
| | dependency | External service down | "Payment API returning 503 errors" |
| | validation | Critical validation fail | "Credit card validation service unreachable" |
| | authentication | Identity verification fail | "JWT token expired or invalid" |
| | authorization | Permission denied | "User lacks admin role for operation" |
| **override** | human | Manual intervention | "Human approves AI-rejected application" |
| | admin | Administrative action | "Admin bypasses rate limit for VIP" |
| | emergency | Emergency procedure | "Emergency maintenance mode activated" |
| | policy | Policy-based exception | "GDPR deletion overrides retention policy" |
| | escalation | Escalation-triggered | "Manager override after customer complaint" |

## Severity Level Quick Lookup

| Level | Name | Affected Users | Performance Impact | Business Impact | Action Required |
|-------|------|----------------|-------------------|-----------------|-----------------|
| **0** | info | 0 | None | None | Monitor |
| **1** | degraded | 1-10 | <25% slower | Negligible | Investigate |
| **2** | warning | 10-1,000 | 25-50% slower | Minor | Plan fix |
| **3** | critical | 1,000+ | >50% slower or unavailable | Major | Immediate action |

## Error Class Quick Lookup

| Primary | Sub-class | When to Use | Example |
|---------|-----------|-------------|---------|
| **system** | hardware | Physical component issues | "SSD failure causing read errors" |
| | os | Operating system problems | "Linux kernel panic during boot" |
| | network | Connectivity issues | "Network interface down" |
| | storage | Disk/filesystem problems | "Disk full, cannot write logs" |
| | memory | RAM allocation issues | "malloc() failed, out of memory" |
| | cpu | Processing capacity limits | "CPU throttling due to overheating" |
| **model** | inference | AI model prediction fails | "BERT model segfault during inference" |
| | training | Model training errors | "Training job failed: NaN loss detected" |
| | loading | Model initialization fails | "Cannot load 24GB model: insufficient VRAM" |
| | version | Model compatibility issues | "Model trained on v2.1, runtime is v2.0" |
| | performance | Model quality degradation | "Model accuracy dropped from 95% to 78%" |
| **data** | format | Structure/format problems | "Invalid JSON: missing closing brace" |
| | validation | Data quality check fails | "Email field contains phone number" |
| | corruption | Data integrity issues | "Checksum mismatch in user profile" |
| | missing | Required data unavailable | "Required 'user_id' field not provided" |
| | consistency | Data relationship violations | "User exists but profile missing" |
| **user** | input | Invalid user-provided data | "Password must be 8+ characters" |
| | authentication | Login/identity problems | "Username/password combination invalid" |
| | authorization | Permission denied | "User role 'viewer' cannot delete records" |
| | rate_limit | Usage quota exceeded | "100 API calls per hour exceeded" |
| | behavior | Unexpected user actions | "Rapid-fire requests detected (likely bot)" |
| **infrastructure** | service | External service failures | "Stripe API returning HTTP 500" |
| | api | Third-party API problems | "Google Maps API quota exceeded" |
| | cloud | Cloud provider issues | "AWS EC2 instance terminated unexpectedly" |
| | database | DB connectivity/query issues | "PostgreSQL connection timeout" |
| | cache | Caching layer problems | "Redis cluster unreachable" |
| **unknown** | transient | Temporary unexplained issues | "Request failed, retry succeeded" |
| | configuration | Suspected config problems | "Service works in dev, fails in prod" |
| | race_condition | Suspected concurrency issues | "Intermittent deadlock detected" |
| | external | Unknown external factors | "Periodic failures correlate with unknown event" |

## User Impact Scale (0-5)

| Level | Name | Users | Performance | Business | Examples |
|-------|------|-------|-------------|----------|----------|
| **0** | No Impact | 0 | Normal | None | Background jobs, internal optimizations |
| **1** | Minimal | 1-10 | <10% degradation | Negligible | Single user profile load slow |
| **2** | Low | 10-100 | 10-25% degradation | Minor | Search feature slightly slower |
| **3** | Medium | 100-1,000 | 25-50% degradation | Moderate | Shopping cart intermittently slow |
| **4** | High | 1,000-10,000 | 50-75% degradation | Significant | Payment processing very slow |
| **5** | Critical | 10,000+ | >75% or unavailable | Severe | Complete service outage |

## Common Anti-Pattern Quick Check

❌ **AVOID**:
- `event_type: "api.request"` for AI decisions → Use `decision.*` or `inference.*`
- `confidence: 1.0` for all successful operations → Use realistic confidence
- `error_class: "unknown"` when error message has details → Be specific
- `severity: "critical"` for single-user issues → Use proportional severity
- Logging every function call → Log meaningful decisions only
- `user_impact.affected_users: 0` for user-facing features → Count actual impact

✅ **DO**:
- Match event_type to actual system behavior
- Calculate confidence based on real uncertainty factors  
- Use specific error classes when information is available
- Align severity with actual user and business impact
- Focus on decision points and system state changes
- Count users who experience degradation

## Schema Validation Checklist

Before emitting telemetry:
- [ ] `event_type` matches formal taxonomy
- [ ] `confidence` reflects real uncertainty (not hardcoded)
- [ ] `error_class` is specific when details available 
- [ ] `severity` aligns with `affected_users` count
- [ ] `decision_path` explains reasoning steps
- [ ] `user_impact.affected_users` counts actual impact
- [ ] Optional `taxonomy_version` included if using extensions