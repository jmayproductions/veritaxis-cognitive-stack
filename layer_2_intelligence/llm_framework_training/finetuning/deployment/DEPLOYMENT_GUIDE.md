# Deployment Strategies Implementation

Complete implementation of production-safe deployment mechanisms for fine-tuned LLMs.

## 📦 Components

### 1. Shadow Deployment (`shadow.py`)
**Zero-risk model testing without affecting users**

```python
from training.finetuning.deployment import ShadowDeployment, ShadowConfig, ShadowMode

# Configure shadow deployment
config = ShadowConfig(
    production_model_id="gpt-4-ft-v1",
    shadow_model_id="gpt-4-ft-v2",
    sample_rate=0.20,  # Test on 20% of traffic
    duration_minutes=30,
    mode=ShadowMode.PARALLEL,  # Run both models simultaneously
    
    # Health thresholds
    max_latency_increase=0.20,  # 20%
    max_error_rate_increase=0.05,  # 5%
    max_output_divergence=0.30  # 30%
)

# Start shadow deployment
deployment = ShadowDeployment(config)
await deployment.start()

# Monitor for 30 minutes...
# Only production model responses are returned to users
# Shadow model runs in background for comparison

# Analyze results
result = deployment.get_analysis_result()
if result.passed:
    print("✅ Shadow test passed! Safe to promote.")
else:
    print(f"❌ Shadow test failed: {result.failure_reasons}")
```

**Features:**
- **Three modes:**
  - `PARALLEL`: Execute both models simultaneously
  - `REPLAY`: Log requests, replay later against shadow
  - `SAMPLING`: Test on subset of traffic (controlled by `sample_rate`)
- **Automatic comparison:**
  - Latency delta tracking (P50/P90/P99)
  - Error rate comparison
  - Output similarity (Jaccard index)
- **Zero user impact:** Only production responses returned
- **Divergence detection:** Callback triggers on significant differences

---

### 2. Traffic Router (`traffic.py`)
**Intelligent request routing between model versions**

```python
from training.finetuning.deployment import (
    TrafficRouter, TrafficSplit, RoutingStrategy
)

# Create router
router = TrafficRouter(
    strategy=RoutingStrategy.PERCENTAGE,
    enable_health_checks=True
)

# Configure traffic splits
router.configure_splits([
    TrafficSplit(model_id="gpt-4-ft-v1", percentage=0.80, enabled=True),
    TrafficSplit(model_id="gpt-4-ft-v2", percentage=0.20, enabled=True)
])

# Route request
decision = router.route_request(
    request_id="req_123",
    user_id="user_456"  # For sticky sessions
)
print(f"Routed to: {decision.model_id}")

# Record metrics
router.record_latency("gpt-4-ft-v2", latency_ms=450)
router.record_success("gpt-4-ft-v2")

# Get traffic distribution
distribution = router.get_traffic_distribution()
# {'gpt-4-ft-v1': 0.79, 'gpt-4-ft-v2': 0.21}
```

**Routing Strategies:**
1. **Percentage-based:** Deterministic hash-based routing
2. **Sticky session:** User affinity (same user → same model)
3. **Header-based:** Explicit model selection via `X-Model-Version` header
4. **Least latency:** Route to fastest model based on P50 latency

**Health-Aware Routing:**
- Automatically disables models after 5 consecutive failures
- Restores health on successful requests
- Skip unhealthy models in routing decisions

**Gradual Ramp Controller:**
```python
from training.finetuning.deployment import GradualRampController

ramp = GradualRampController(
    router=router,
    canary_model_id="gpt-4-ft-v2",
    baseline_model_id="gpt-4-ft-v1",
    phases=[0.05, 0.10, 0.25, 0.50, 1.0]  # Traffic percentages
)

# Advance to next phase
await ramp.advance_phase()
# Now at 10% canary traffic

# Get current state
phase_info = ramp.get_current_phase()
# {'phase': 2, 'canary_percentage': 0.10, 'is_final': False}
```

---

### 3. Canary Deployment (`canary.py`)
**Progressive traffic ramping with automatic health checks**

```python
from training.finetuning.deployment import (
    CanaryDeployment, CanaryConfig, CanaryPhase
)

# Configure canary rollout
config = CanaryConfig(
    canary_model_id="gpt-4-ft-v2",
    baseline_model_id="gpt-4-ft-v1",
    
    # Define phases
    phases=[
        CanaryPhase(1, traffic_percentage=0.05, duration_minutes=5),   # 5% for 5min
        CanaryPhase(2, traffic_percentage=0.10, duration_minutes=10),  # 10% for 10min
        CanaryPhase(3, traffic_percentage=0.25, duration_minutes=15),  # 25% for 15min
        CanaryPhase(4, traffic_percentage=0.50, duration_minutes=20),  # 50% for 20min
        CanaryPhase(5, traffic_percentage=1.00, duration_minutes=30),  # 100% for 30min
    ],
    
    # Monitoring
    health_check_interval_seconds=30,
    auto_advance=True,
    auto_rollback=True,
    consecutive_failures_for_rollback=3
)

# Start canary
deployment = CanaryDeployment(config)
await deployment.start(traffic_router=router)

# Monitors automatically:
# - Every 30s checks: error rate, latency, request count
# - Advances to next phase if healthy
# - Rolls back if 3 consecutive health check failures
```

**Health Checks:**
- **Sufficient data:** Minimum 100 requests per phase
- **Error rate:** Delta vs baseline ≤ 5%
- **Latency:** Increase vs baseline ≤ 20%

**Automatic Rollback Triggers:**
- Error rate spike above threshold
- Latency degradation
- 3 consecutive health check failures

**Phase Status Tracking:**
```python
status = deployment.get_status()
# {
#   'is_running': True,
#   'current_phase': {
#     'number': 2,
#     'status': 'monitoring',
#     'traffic_percentage': 0.10,
#     'health_checks_passed': 12,
#     'health_checks_failed': 0
#   },
#   'metrics': {
#     'canary': {'error_rate': 0.02, 'avg_latency_ms': 450},
#     'baseline': {'error_rate': 0.015, 'avg_latency_ms': 420},
#     'comparison': {'error_rate_delta': 0.005, 'latency_increase_pct': 0.071}
#   }
# }
```

---

### 4. Automatic Rollback (`rollback.py`)
**Health monitoring with triggered rollback**

```python
from training.finetuning.deployment import (
    RollbackController, AutoRollbackMonitor, RollbackTrigger
)

# Setup rollback controller
controller = RollbackController()
controller.register_version("gpt-4-ft-v1")  # Baseline
controller.register_version("gpt-4-ft-v2")  # New version (now current)

# Configure rollback trigger
trigger = RollbackTrigger(
    name="production_safety",
    error_rate_threshold=0.10,  # 10%
    error_rate_spike_multiplier=3.0,  # 3x baseline
    latency_p99_threshold_ms=5000,  # 5s
    latency_increase_threshold=0.50,  # 50%
    cost_per_request_threshold=1.0,  # $1
    cost_spike_multiplier=2.0,  # 2x baseline
    consecutive_failures_for_rollback=3
)

# Start monitoring
monitor = AutoRollbackMonitor(controller, trigger)
await monitor.start_monitoring(
    traffic_router=router,
    check_interval_seconds=60  # Check every minute
)

# Monitoring runs continuously:
# - Captures health snapshots
# - Compares to baseline
# - Triggers rollback if 3 consecutive failures
```

**Rollback Triggers:**
1. **Error rate spike:** >10% AND >3x baseline
2. **Latency degradation:** P99 >5s AND >50% increase
3. **Cost spike:** >$1/request AND >2x baseline
4. **Manual trigger:** Explicit rollback call

**Rollback Execution:**
```python
# Manual rollback
success = await controller.execute_rollback(
    reason=RollbackReason.LATENCY_DEGRADATION,
    trigger_name="manual",
    traffic_router=router,
    details="P99 latency at 8.5s"
)

# Check rollback history
history = controller.get_rollback_history()
# [
#   {
#     'timestamp': 1704067200.0,
#     'reason': 'latency_degradation',
#     'failed_model': 'gpt-4-ft-v2',
#     'rollback_to': 'gpt-4-ft-v1',
#     'latency_p99': 8500,
#     'details': 'P99 latency at 8.5s'
#   }
# ]
```

---

### 5. Human Approval (`approval.py`)
**Manual gates for critical deployment decisions**

```python
from training.finetuning.deployment import (
    ApprovalController, ApprovalPolicy, ApprovalDecisionType,
    DeploymentGateIntegration
)

# Configure approval policy
policy = ApprovalPolicy(
    name="production_deployment",
    require_for_canary_advance=True,
    require_for_full_rollout=True,
    require_for_rollback=False,  # Auto-rollback is urgent
    require_for_safety_override=True,
    default_required_approvals=1,
    high_risk_required_approvals=2,  # Emergency deploys
    default_timeout_minutes=60
)

# Create approval controller
approval = ApprovalController(policy)

# Add notification callback
def notify_slack(request):
    print(f"📋 New approval request: {request.summary}")

approval.add_notification_callback(notify_slack)

# Request approval
request = await approval.request_approval(
    request_id="deploy_v2_full",
    decision_type=ApprovalDecisionType.FULL_ROLLOUT,
    model_id="gpt-4-ft-v2",
    summary="Deploy v2 to 100% production traffic",
    details={
        'canary_success_rate': 0.99,
        'avg_latency_improvement': -50,  # 50ms faster
        'estimated_cost_increase': 0.15  # 15% more expensive
    }
)

# In another process/terminal:
approval.approve(
    request_id="deploy_v2_full",
    approver_id="engineer@example.com",
    comment="Canary metrics look good. Approved."
)

# Original request unblocks
if request.status == ApprovalStatus.APPROVED:
    print("✅ Deployment approved!")
```

**Deployment Gate Integration:**
```python
gate = DeploymentGateIntegration(approval)

# Gate canary phase advancement
approved = await gate.gate_canary_phase_advance(
    canary_model_id="gpt-4-ft-v2",
    current_phase=3,
    next_phase=4,
    health_metrics={'error_rate': 0.02, 'latency_p99': 450}
)

if approved:
    await ramp.advance_phase()
```

**CLI Handler:**
```python
cli = create_approval_cli_handler(approval)

# List pending approvals
cli.list_pending()

# Approve request
cli.approve("deploy_v2_full", "engineer@example.com", "LGTM")

# Check status
cli.status("deploy_v2_full")
```

---

## 🔄 Complete Deployment Workflow

### Scenario: Deploy Fine-tuned GPT-4 with Full Safety

```python
import asyncio
from training.finetuning.deployment import *

async def safe_deployment():
    # 1. Setup infrastructure
    router = TrafficRouter(strategy=RoutingStrategy.PERCENTAGE)
    rollback_controller = RollbackController()
    rollback_controller.register_version("gpt-4-ft-v1")  # Current production
    rollback_controller.register_version("gpt-4-ft-v2")  # New candidate
    
    approval_policy = ApprovalPolicy(name="prod")
    approval_controller = ApprovalController(approval_policy)
    gate = DeploymentGateIntegration(approval_controller)
    
    # 2. Shadow deployment (0% traffic, monitoring only)
    print("Phase 1: Shadow Deployment")
    shadow_config = ShadowConfig(
        production_model_id="gpt-4-ft-v1",
        shadow_model_id="gpt-4-ft-v2",
        sample_rate=0.20,
        duration_minutes=30
    )
    shadow = ShadowDeployment(shadow_config)
    await shadow.start()
    
    result = shadow.get_analysis_result()
    if not result.passed:
        print(f"❌ Shadow failed: {result.failure_reasons}")
        return
    
    print("✅ Shadow passed")
    
    # 3. Canary rollout (5% → 100% with approval gates)
    print("\nPhase 2: Canary Rollout")
    canary_config = CanaryConfig(
        canary_model_id="gpt-4-ft-v2",
        baseline_model_id="gpt-4-ft-v1",
        auto_rollback=True
    )
    canary = CanaryDeployment(canary_config)
    
    # Setup auto-rollback monitoring
    monitor = await setup_auto_rollback(
        traffic_router=router,
        rollback_controller=rollback_controller,
        error_rate_threshold=0.10,
        latency_threshold_ms=5000
    )
    
    # Start canary with traffic router
    await canary.start(traffic_router=router)
    
    if canary.is_rolled_back:
        print("❌ Canary rolled back due to health issues")
        return
    
    # 4. Request approval for full rollout
    print("\nPhase 3: Approval for Full Rollout")
    canary_metrics = canary.get_status()['metrics']
    
    approved = await gate.gate_full_rollout(
        model_id="gpt-4-ft-v2",
        canary_metrics=canary_metrics,
        cost_estimate={'monthly_increase': 500}
    )
    
    if not approved:
        print("❌ Full rollout not approved")
        return
    
    # 5. Full rollout (100% traffic)
    print("\nPhase 4: Full Rollout")
    router.configure_splits([
        TrafficSplit(model_id="gpt-4-ft-v2", percentage=1.0, enabled=True)
    ])
    
    print("✅ Deployment complete! gpt-4-ft-v2 now serving 100% traffic")
    print("🔍 Auto-rollback monitoring active")

# Run deployment
asyncio.run(safe_deployment())
```

---

## 🎯 Key Safety Features

### Defense-in-Depth
1. **Shadow deployment:** Zero-risk validation
2. **Canary phases:** Progressive exposure
3. **Health monitoring:** Continuous validation
4. **Automatic rollback:** Fast failure recovery
5. **Human approval:** Critical decision gates

### Zero Vendor Lock-in
- All deployment logic is **provider-agnostic**
- Works with OpenAI, Anthropic, open-source models
- Routing and health checks independent of LLM provider
- Traffic control at application layer (no vendor APIs)

### Production-Ready
- **Statistical significance:** Minimum sample requirements
- **Baseline comparison:** Always compare to production
- **Multi-metric evaluation:** Error rate + latency + cost
- **Rollback safety:** Maintains version history
- **Audit trail:** Complete history of deployments and rollbacks

---

## 📊 Metrics & Monitoring

### Traffic Router Metrics
```python
summary = router.get_metrics_summary()
# {
#   'total_requests': 10000,
#   'traffic_distribution': {'v1': 0.80, 'v2': 0.20},
#   'error_rates': {'v1': 0.01, 'v2': 0.015},
#   'models': {
#     'v1': {
#       'latency_p50': 400, 'latency_p90': 650, 'latency_p99': 1200,
#       'requests': 8000, 'errors': 80, 'error_rate': 0.01
#     },
#     'v2': {
#       'latency_p50': 420, 'latency_p90': 680, 'latency_p99': 1350,
#       'requests': 2000, 'errors': 30, 'error_rate': 0.015
#     }
#   }
# }
```

### Canary Health Tracking
```python
status = canary.get_status()
# {
#   'current_phase': {
#     'number': 3,
#     'status': 'monitoring',
#     'health_checks_passed': 15,
#     'health_checks_failed': 1
#   },
#   'metrics': {
#     'comparison': {
#       'error_rate_delta': 0.005,  # +0.5%
#       'latency_increase_pct': 0.05  # +5%
#     }
#   }
# }
```

### Rollback Monitoring
```python
status = monitor.get_monitoring_status()
# {
#   'is_monitoring': True,
#   'consecutive_failures': 1,
#   'failure_threshold': 3,
#   'current_health': {
#     'error_rate': 0.025,
#     'latency_p99': 1450,
#     'cost_per_request': 0.15
#   }
# }
```

---

## 🚀 Quick Start Examples

### Minimal Shadow Test
```python
from training.finetuning.deployment import run_shadow_deployment

result = await run_shadow_deployment(
    production_model_id="gpt-4-ft-v1",
    shadow_model_id="gpt-4-ft-v2",
    duration_minutes=15
)

if result.passed:
    print("✅ Safe to promote")
```

### Minimal Canary Rollout
```python
from training.finetuning.deployment import run_canary_deployment

deployment = await run_canary_deployment(
    canary_model_id="gpt-4-ft-v2",
    baseline_model_id="gpt-4-ft-v1",
    traffic_router=router
)

if deployment.is_completed:
    print("✅ Canary successful")
```

### Minimal Auto-Rollback
```python
from training.finetuning.deployment import setup_auto_rollback

monitor = await setup_auto_rollback(
    traffic_router=router,
    rollback_controller=controller,
    error_rate_threshold=0.10
)
# Monitoring runs in background
```

---

## 📁 File Structure

```
deployment/
├── __init__.py          # Module exports
├── shadow.py            # Shadow deployment (400 lines)
├── traffic.py           # Traffic routing (500 lines)
├── canary.py            # Canary rollout (550 lines)
├── rollback.py          # Automatic rollback (450 lines)
├── approval.py          # Human approval gates (500 lines)
└── DEPLOYMENT_GUIDE.md  # This file
```

**Total:** 2,400+ lines of production-ready deployment infrastructure

---

## ✅ Success Criteria

### Shadow Deployment
- ✅ Latency increase <20%
- ✅ Error rate increase <5%
- ✅ Output divergence <30%
- ✅ No user-facing impact

### Canary Rollout
- ✅ All phases pass health checks
- ✅ Error rate delta ≤5%
- ✅ Latency increase ≤20%
- ✅ Minimum 100 requests per phase

### Automatic Rollback
- ✅ Detects error rate spikes (>3x baseline)
- ✅ Detects latency degradation (>50%)
- ✅ Rolls back within 3 minutes
- ✅ Restores 100% traffic to stable version

### Human Approval
- ✅ Blocks critical decisions
- ✅ Multi-approver support
- ✅ Timeout handling (default 60min)
- ✅ Complete audit trail
