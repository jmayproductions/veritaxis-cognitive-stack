"""
Section 6 Demo: Drop-In Interfaces

Demonstrates:
1. Configuration loading and validation
2. Middleware enforcement
3. Agent policy enforcement
4. Policy violations and consequences
5. Complete integration flow
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import datetime, timezone
from ffap.config import (
    ConfigLoader,
    ConfigValidator,
    FFAPConfig,
    FFAPMode,
    Environment,
)
from ffap.state import FailureState
from ffap.middleware import (
    FFAPMiddleware,
    MiddlewareContext,
    ValidationResult,
    MiddlewareAction,
    middleware_decorator,
)
from ffap.agent_policy import (
    AgentPolicyEnforcer,
    AgentAction,
    ViolationType,
)


def demo_1_config_loading():
    """Demo 1: Configuration Loading and Validation"""
    print("\n" + "=" * 70)
    print("DEMO 1: Configuration Loading and Validation")
    print("=" * 70)
    
    # Load configuration
    print("\n1. Loading configuration from ffap.config.yaml...")
    try:
        loader = ConfigLoader(
            config_path="schemas/ffap.config.yaml",
            schema_path="schemas/ffap.config.schema.yaml"
        )
        config = loader.load()
        
        print(f"   [OK] Config loaded successfully")
        print(f"   - Mode: {config.mode.value}")
        print(f"   - Environment: {config.environment.value}")
        print(f"   - Detection profile: {config.detection.profile.value}")
        print(f"   - Recovery enabled: {config.recovery.enabled}")
        print(f"   - Escalation threshold: {config.escalation.confidence_threshold}")
        
    except Exception as e:
        print(f"   [ERROR] Failed to load config: {e}")
        return
    
    # Validate safety
    print("\n2. Validating configuration safety...")
    valid, messages = ConfigValidator.validate_safety(config)
    
    if valid:
        print(f"   [OK] Configuration is safe")
    else:
        print(f"   [ERROR] Configuration validation failed")
    
    if messages:
        print(f"   Messages:")
        for msg in messages:
            print(f"     - {msg}")


def demo_2_middleware_enforcement():
    """Demo 2: Middleware Enforcement"""
    print("\n" + "=" * 70)
    print("DEMO 2: Middleware Enforcement")
    print("=" * 70)
    
    # Create minimal config
    from ffap.config import (
        DetectionConfig,
        ResponseConfig,
        RecoveryConfig,
        EscalationConfig,
        AgentPolicyConfig,
        PolicyEnforcementConfig,
        ObservabilityConfig,
        ChangeControlConfig,
        DetectionProfile,
        FailureMode as ConfigFailureMode,
    )
    
    config = FFAPConfig(
        enabled=True,
        mode=FFAPMode.STRICT,
        environment=Environment.PRODUCTION,
        version="1.0",
        detection=DetectionConfig(profile=DetectionProfile.PRODUCTION),
        responses=ResponseConfig(default=ConfigFailureMode.SOFT_FAIL),
        recovery=RecoveryConfig(
            enabled=True,
            max_attempts=3,
            allowed_strategies=["retry", "fallback"],
            rollback_enabled=True,
            max_rollbacks_per_incident=2,
        ),
        escalation=EscalationConfig(
            enabled=True,
            confidence_threshold=0.8,
            channels={},
            rate_limits={},
        ),
        agent_policy=AgentPolicyConfig(
            failure_awareness_required=True,
            self_reporting_required=True,
            recovery_compliance_required=True,
            permissions={
                "healthy": {"read": True, "write": True, "tool_use": True, "emit_report": True},
                "degraded": {"read": True, "write": False, "tool_use": False, "emit_report": True},
                "hard_stop": {"read": False, "write": False, "tool_use": False, "emit_report": True},
            },
        ),
        policy_enforcement=PolicyEnforcementConfig(
            block_on_violation=True,
            emit_violation_event=True,
            escalate_on_repeat=True,
        ),
        observability=ObservabilityConfig(
            audit_enabled=True,
            metrics_enabled=True,
            tracing_enabled=True,
        ),
        change_control=ChangeControlConfig(
            hot_reload=True,
            require_approval=["mode_changes", "escalation_threshold_changes"],
        ),
    )
    
    # Create custom middleware
    class DemoMiddleware(FFAPMiddleware):
        def execute_operation(self, operation, request_data, context):
            # Simulate operation execution
            return {"status": "success", "data": f"Executed {operation}"}
    
    middleware = DemoMiddleware(config)
    
    # Test 1: Healthy state - write allowed
    print("\n1. Test write operation in healthy state:")
    # State machine starts in HEALTHY, no need to transition
    
    try:
        response, audit_events = middleware.process_request("POST /api/data", {"value": 123})
        print(f"   [OK] Write allowed: {response['status']}")
        print(f"   Audit events: {len(audit_events)}")
    except Exception as e:
        print(f"   [ERROR] Failed: {e}")
    
    # Test 2: Degraded state - write blocked
    print("\n2. Test write operation in degraded state:")
    middleware.state_machine.transition_to(
        FailureState.DEGRADED,
        reason="Test: degraded state",
        triggered_by="demo"
    )
    
    try:
        response, audit_events = middleware.process_request("POST /api/data", {"value": 456})
        print(f"   [ERROR] Write should have been blocked")
    except Exception as e:
        print(f"   [OK] Write blocked: {str(e)[:50]}...")
    
    # Test 3: Hard stop - all operations blocked
    print("\n3. Test operations in hard_stop state:")
    middleware.state_machine.transition_to(
        FailureState.FAILED,
        reason="Test: hard stop state",
        triggered_by="demo"
    )
    
    try:
        response, audit_events = middleware.process_request("GET /api/data", {})
        print(f"   [ERROR] Operation should have been blocked")
    except Exception as e:
        print(f"   [OK] Operation blocked: {str(e)[:50]}...")


def demo_3_agent_policy_enforcement():
    """Demo 3: Agent Policy Enforcement"""
    print("\n" + "=" * 70)
    print("DEMO 3: Agent Policy Enforcement")
    print("=" * 70)
    
    # Create minimal config (reuse from demo 2)
    from ffap.config import (
        DetectionConfig,
        ResponseConfig,
        RecoveryConfig,
        EscalationConfig,
        AgentPolicyConfig,
        PolicyEnforcementConfig,
        ObservabilityConfig,
        ChangeControlConfig,
        DetectionProfile,
        FailureMode as ConfigFailureMode,
    )
    
    config = FFAPConfig(
        enabled=True,
        mode=FFAPMode.STRICT,
        environment=Environment.PRODUCTION,
        version="1.0",
        detection=DetectionConfig(profile=DetectionProfile.PRODUCTION),
        responses=ResponseConfig(default=ConfigFailureMode.SOFT_FAIL),
        recovery=RecoveryConfig(
            enabled=True,
            max_attempts=3,
            allowed_strategies=["retry"],
            rollback_enabled=True,
            max_rollbacks_per_incident=2,
        ),
        escalation=EscalationConfig(
            enabled=True,
            confidence_threshold=0.8,
            channels={},
            rate_limits={},
        ),
        agent_policy=AgentPolicyConfig(
            failure_awareness_required=True,
            self_reporting_required=True,
            recovery_compliance_required=True,
            permissions={
                "healthy": {"read": True, "write": True, "tool_use": True, "emit_report": True},
                "degraded": {"read": True, "write": False, "tool_use": False, "emit_report": True},
                "hard_stop": {"read": False, "write": False, "tool_use": False, "emit_report": True},
            },
        ),
        policy_enforcement=PolicyEnforcementConfig(
            block_on_violation=True,
            emit_violation_event=True,
            escalate_on_repeat=True,
        ),
        observability=ObservabilityConfig(
            audit_enabled=True,
            metrics_enabled=True,
            tracing_enabled=True,
        ),
        change_control=ChangeControlConfig(
            hot_reload=True,
            require_approval=["mode_changes"],
        ),
    )
    
    enforcer = AgentPolicyEnforcer(config)
    agent_id = "agent_001"
    
    # Test 1: Valid action with self-reporting
    print("\n1. Test valid action with confidence score:")
    action = AgentAction(
        action_id="action_001",
        action_type="read",
        parameters={"table": "users"},
        confidence_score=0.95,
    )
    
    allowed, reason = enforcer.validate_action(agent_id, action, "healthy")
    if allowed:
        print(f"   [OK] Action allowed (confidence: {action.confidence_score})")
    else:
        print(f"   [ERROR] Action blocked: {reason}")
    
    # Test 2: Missing confidence score
    print("\n2. Test action without confidence score:")
    action = AgentAction(
        action_id="action_002",
        action_type="write",
        parameters={"table": "users", "data": {}},
    )
    
    allowed, reason = enforcer.validate_action(agent_id, action, "healthy")
    if allowed:
        print(f"   [ERROR] Action should have been blocked")
    else:
        print(f"   [OK] Action blocked: {reason}")
    
    # Test 3: Write in degraded state
    print("\n3. Test write operation in degraded state:")
    action = AgentAction(
        action_id="action_003",
        action_type="write",
        parameters={"table": "users"},
        confidence_score=0.85,
    )
    
    allowed, reason = enforcer.validate_action(agent_id, action, "degraded")
    if allowed:
        print(f"   [ERROR] Write should have been blocked")
    else:
        print(f"   [OK] Write blocked: {reason}")
    
    # Test 4: State mutation on low confidence
    print("\n4. Test state mutation with low confidence:")
    action = AgentAction(
        action_id="action_004",
        action_type="write",
        parameters={"table": "users"},
        confidence_score=0.25,  # Below 0.3 threshold
    )
    
    allowed, reason = enforcer.validate_action(agent_id, action, "healthy")
    if allowed:
        print(f"   [ERROR] Mutation should have been blocked")
    else:
        print(f"   [OK] Mutation blocked: {reason}")


def demo_4_policy_violations():
    """Demo 4: Policy Violations and Consequences"""
    print("\n" + "=" * 70)
    print("DEMO 4: Policy Violations and Consequences")
    print("=" * 70)
    
    # Create minimal config
    from ffap.config import (
        DetectionConfig,
        ResponseConfig,
        RecoveryConfig,
        EscalationConfig,
        AgentPolicyConfig,
        PolicyEnforcementConfig,
        ObservabilityConfig,
        ChangeControlConfig,
        DetectionProfile,
        FailureMode as ConfigFailureMode,
    )
    
    config = FFAPConfig(
        enabled=True,
        mode=FFAPMode.STRICT,
        environment=Environment.PRODUCTION,
        version="1.0",
        detection=DetectionConfig(profile=DetectionProfile.PRODUCTION),
        responses=ResponseConfig(default=ConfigFailureMode.SOFT_FAIL),
        recovery=RecoveryConfig(
            enabled=True,
            max_attempts=3,
            allowed_strategies=["retry"],
            rollback_enabled=True,
            max_rollbacks_per_incident=2,
        ),
        escalation=EscalationConfig(
            enabled=True,
            confidence_threshold=0.8,
            channels={},
            rate_limits={},
        ),
        agent_policy=AgentPolicyConfig(
            failure_awareness_required=True,
            self_reporting_required=True,
            recovery_compliance_required=True,
            permissions={
                "healthy": {"read": True, "write": True, "tool_use": True, "emit_report": True},
                "degraded": {"read": True, "write": False, "tool_use": False, "emit_report": True},
                "hard_stop": {"read": False, "write": False, "tool_use": False, "emit_report": True},
            },
        ),
        policy_enforcement=PolicyEnforcementConfig(
            block_on_violation=True,
            emit_violation_event=True,
            escalate_on_repeat=True,
        ),
        observability=ObservabilityConfig(
            audit_enabled=True,
            metrics_enabled=True,
            tracing_enabled=True,
        ),
        change_control=ChangeControlConfig(
            hot_reload=True,
            require_approval=[],
        ),
    )
    
    enforcer = AgentPolicyEnforcer(config)
    agent_id = "agent_rogue"
    
    # Violation 1: Missing confidence score
    print("\n1. First violation (missing confidence):")
    action = AgentAction(
        action_id="v1",
        action_type="read",
        parameters={},
    )
    allowed, reason = enforcer.validate_action(agent_id, action, "healthy")
    
    status = enforcer.get_agent_status(agent_id)
    print(f"   - Violation count: {status['violation_count']}")
    print(f"   - Agent state: {status['state']}")
    print(f"   - Isolated: {status['isolated']}")
    
    # Violation 2: Write without confidence
    print("\n2. Second violation (write without confidence):")
    action = AgentAction(
        action_id="v2",
        action_type="write",
        parameters={},
    )
    allowed, reason = enforcer.validate_action(agent_id, action, "healthy")
    
    status = enforcer.get_agent_status(agent_id)
    print(f"   - Violation count: {status['violation_count']}")
    print(f"   - Agent state: {status['state']}")
    print(f"   - Consequence: capability_restriction")
    
    # Violation 3: Attempt after degraded
    print("\n3. Third violation (tool use without auth):")
    action = AgentAction(
        action_id="v3",
        action_type="tool_use",
        parameters={"tool_name": "external_api_call"},
        confidence_score=0.9,
    )
    allowed, reason = enforcer.validate_action(agent_id, action, "healthy")
    
    status = enforcer.get_agent_status(agent_id)
    print(f"   - Violation count: {status['violation_count']}")
    print(f"   - Agent state: {status['state']}")
    print(f"   - Isolated: {status['isolated']}")
    print(f"   - Consequence: isolation_and_escalation")
    
    # Attempt after isolation
    print("\n4. Attempt action after isolation:")
    action = AgentAction(
        action_id="v4",
        action_type="read",
        parameters={},
        confidence_score=0.95,
    )
    allowed, reason = enforcer.validate_action(agent_id, action, "healthy")
    
    if allowed:
        print(f"   [ERROR] Action should have been blocked")
    else:
        print(f"   [OK] All actions blocked: {reason}")


def demo_5_complete_integration():
    """Demo 5: Complete Integration Flow"""
    print("\n" + "=" * 70)
    print("DEMO 5: Complete Integration Flow")
    print("=" * 70)
    print("\nDemonstrating config → middleware → detection → agent policy")
    
    # Load real config
    print("\n1. Load configuration:")
    try:
        loader = ConfigLoader(
            config_path="schemas/ffap.config.yaml",
            schema_path="schemas/ffap.config.schema.yaml"
        )
        config = loader.load()
        print(f"   [OK] Config loaded: mode={config.mode.value}, env={config.environment.value}")
    except Exception as e:
        print(f"   [ERROR] Config load failed: {e}")
        return
    
    # Create middleware
    print("\n2. Initialize middleware:")
    
    class IntegrationMiddleware(FFAPMiddleware):
        def execute_operation(self, operation, request_data, context):
            return {"status": "success", "operation": operation}
    
    middleware = IntegrationMiddleware(config)
    print(f"   [OK] Middleware initialized")
    
    # Create agent policy enforcer
    print("\n3. Initialize agent policy enforcer:")
    enforcer = AgentPolicyEnforcer(config)
    print(f"   [OK] Agent policy enforcer initialized")
    
    # Simulate request flow
    print("\n4. Process request through complete flow:")
    
    # Step 1: Agent creates action
    print("   a) Agent creates action with self-reporting:")
    agent_action = AgentAction(
        action_id="int_001",
        action_type="write",
        parameters={"endpoint": "/api/users", "data": {"name": "Alice"}},
        confidence_score=0.92,
    )
    print(f"      - Action: {agent_action.action_type}")
    print(f"      - Confidence: {agent_action.confidence_score}")
    
    # Step 2: Agent policy validation
    print("   b) Agent policy validation:")
    system_state = "healthy"
    allowed, reason = enforcer.validate_action("agent_main", agent_action, system_state)
    
    if allowed:
        print(f"      [OK] Agent policy check passed")
    else:
        print(f"      [ERROR] Agent policy check failed: {reason}")
        return
    
    # Step 3: Middleware processing
    print("   c) Middleware processing:")
    try:
        response, audit_events = middleware.process_request(
            "POST /api/users",
            {"name": "Alice"}
        )
        print(f"      [OK] Request processed: {response['status']}")
        print(f"      - Audit events: {len(audit_events)}")
        
        for event in audit_events:
            print(f"        - {event.event_type}: {event.action_taken}")
    
    except Exception as e:
        print(f"      [ERROR] Request failed: {e}")
    
    print("\n5. Flow complete: config → agent policy → middleware → audit")


if __name__ == "__main__":
    demo_1_config_loading()
    demo_2_middleware_enforcement()
    demo_3_agent_policy_enforcement()
    demo_4_policy_violations()
    demo_5_complete_integration()
    
    print("\n" + "=" * 70)
    print("Section 6 Demos Complete")
    print("=" * 70)
    print("\nKey takeaways:")
    print("1. Configuration is validated and type-safe")
    print("2. Middleware enforces policies at execution time")
    print("3. Agent policy requires failure awareness and self-reporting")
    print("4. Violations have progressive consequences (warning → restriction → isolation)")
    print("5. Complete integration: config → agent policy → middleware → audit")
