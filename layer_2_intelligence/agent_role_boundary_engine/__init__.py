"""
Agent Role & Boundary Framework (ARBF)

Production-grade multi-agent system with enforceable boundaries,
audit trails, and deterministic behavior.

Version: 1.0.0
"""

__version__ = "1.0.0"
__author__ = "ARBF Contributors"
__license__ = "MIT"

# Core Role Schema
from .agent_role_schema import (
    # Role Definition
    AgentRole,
    AgentRegistry,
    
    # Authority & Scope
    Authority,
    ScopeOfAuthority,
    ToolPermission,
    Prohibition,
    KnowledgeBoundary,
    
    # I/O
    RequiredInput,
    AllowedOutput,
    
    # Configuration
    Sensitivity,
    ConfidenceThreshold,
    
    # Example Roles
    create_code_writer_role,
)

# Boundary Enforcement
from .boundary_enforcement import (
    # Enforcement
    BoundaryEnforcer,
    OutputSanitizer,
    CrossAgentGuard,
    
    # Validation
    ValidationResult,
    BoundaryViolation,
    ViolationType,
    EnforcementAction,
)

# Disagreement Protocol
from .disagreement_protocol import (
    # Protocol
    DisagreementProtocol,
    
    # Disagreement
    Disagreement,
    DisagreementPosition,
    DisagreementState,
    DisagreementCategory,
    
    # Rules & Resolution
    DisagreementRules,
    ResolutionPathway,
    ResolutionPathwayRegistry,
)

# Escalation Framework
from .escalation_framework import (
    # Framework
    EscalationFramework,
    EscalationMonitor,
    
    # Escalation
    EscalationPayload,
    EscalationRule,
    EscalationTrigger,
    EscalationType,
    EscalationTarget,
)

# Failure Handling
from .failure_handling import (
    # Detection & Handling
    MisbehaviorDetector,
    FailureHandler,
    
    # Incidents & Restrictions
    MisbehaviorIncident,
    AgentRestriction,
    MisbehaviorType,
    Severity,
    RecoveryAction,
)

# Audit Logging
from .audit_logger import (
    # Logger
    AuditLogger,
    
    # Log Entry
    AuditLogEntry,
    
    # Classification
    LogLevel,
    AuditSeverity,
    EventCategory,
)

# Public API
__all__ = [
    # Version
    "__version__",
    
    # Role Schema
    "AgentRole",
    "AgentRegistry",
    "Authority",
    "ScopeOfAuthority",
    "ToolPermission",
    "Prohibition",
    "KnowledgeBoundary",
    "RequiredInput",
    "AllowedOutput",
    "Sensitivity",
    "ConfidenceThreshold",
    "create_code_writer_role",
    
    # Enforcement
    "BoundaryEnforcer",
    "OutputSanitizer",
    "CrossAgentGuard",
    "ValidationResult",
    "BoundaryViolation",
    "ViolationType",
    "EnforcementAction",
    
    # Disagreement
    "DisagreementProtocol",
    "Disagreement",
    "DisagreementPosition",
    "DisagreementState",
    "DisagreementCategory",
    "DisagreementRules",
    "ResolutionPathway",
    "ResolutionPathwayRegistry",
    
    # Escalation
    "EscalationFramework",
    "EscalationMonitor",
    "EscalationPayload",
    "EscalationRule",
    "EscalationTrigger",
    "EscalationType",
    "EscalationTarget",
    
    # Failure Handling
    "MisbehaviorDetector",
    "FailureHandler",
    "MisbehaviorIncident",
    "AgentRestriction",
    "MisbehaviorType",
    "Severity",
    "RecoveryAction",
    
    # Audit
    "AuditLogger",
    "AuditLogEntry",
    "LogLevel",
    "AuditSeverity",
    "EventCategory",
]


def create_production_system(
    roles: list[AgentRole],
    log_directory: str = "./logs"
) -> dict:
    """
    Create a production-ready multi-agent system.
    
    Args:
        roles: List of agent roles
        log_directory: Directory for audit logs
        
    Returns:
        Dictionary with all system components
    """
    from pathlib import Path
    
    # Create registry
    registry = AgentRegistry()
    for role in roles:
        registry.register(role)
    
    # Validate system
    issues = registry.validate_system()
    if issues:
        raise ValueError(f"System validation failed: {issues}")
    
    # Create components
    enforcer = BoundaryEnforcer()
    logger = AuditLogger(log_directory=Path(log_directory))
    protocol = DisagreementProtocol()
    escalation = EscalationFramework()
    detector = MisbehaviorDetector()
    handler = FailureHandler()
    
    return {
        "registry": registry,
        "enforcer": enforcer,
        "logger": logger,
        "protocol": protocol,
        "escalation": escalation,
        "detector": detector,
        "handler": handler,
    }


def validate_agent_action(
    system: dict,
    role: AgentRole,
    action: str,
    context: dict
) -> ValidationResult:
    """
    Validate an agent action using the full system.
    
    Args:
        system: System created with create_production_system()
        role: Agent role
        action: Action to validate
        context: Action context
        
    Returns:
        ValidationResult
    """
    enforcer = system["enforcer"]
    logger = system["logger"]
    
    # Validate
    result = enforcer.validate_action(role, action, context)
    
    # Log boundary check
    logger.log_boundary_check(
        agent_id=role.agent_id,
        action=action,
        is_allowed=result.is_valid,
        violations=[str(v.message) for v in result.violations],
        context=context,
    )
    
    return result


def quick_setup() -> dict:
    """
    Quick setup with default code writer role.
    
    Returns:
        Production system with code writer role
    """
    role = create_code_writer_role()
    return create_production_system([role])


# Convenience functions
def create_simple_role(
    agent_id: str,
    role_name: str,
    objective: str,
    can_read: set,
    can_write: set,
    can_execute: set,
    prohibited_actions: set,
) -> AgentRole:
    """
    Create a simple agent role with basic configuration.
    
    Args:
        agent_id: Agent identifier
        role_name: Role name
        objective: Primary objective
        can_read: Resources agent can read
        can_write: Resources agent can write
        can_execute: Tools agent can execute
        prohibited_actions: Actions that are forbidden
        
    Returns:
        AgentRole
    """
    return AgentRole(
        agent_id=agent_id,
        role_name=role_name,
        version="1.0.0",
        primary_objective=objective,
        success_criteria=["Objective achieved"],
        scope_of_authority=ScopeOfAuthority(
            can_read=can_read,
            can_write=can_write,
            can_execute=can_execute,
            can_decide=set(),
            requires_approval=set(),
        ),
        tool_permissions=[
            ToolPermission(tool, Authority.EXECUTE)
            for tool in can_execute
        ],
        explicit_prohibitions=[
            Prohibition(
                prohibition_id=f"PROHIB_{i:03d}",
                description=f"Prohibited action: {action}",
                category="general",
                forbidden_actions={action},
                rationale="Explicit prohibition",
                violation_severity="HIGH",
            )
            for i, action in enumerate(prohibited_actions, 1)
        ],
        knowledge_boundaries=[
            KnowledgeBoundary(
                domain="general",
                explicit_unknowns=["User intent", "Business rules"],
                assumed_limitations=["Cannot infer requirements"],
                must_escalate_if=["Ambiguous input", "Conflicting requirements"],
            ),
        ],
        required_inputs=[],
        allowed_outputs=[],
        confidence_threshold=ConfidenceThreshold.HIGH,
        time_sensitivity=Sensitivity.BATCH,
        cost_sensitivity=Sensitivity.COST_SENSITIVE,
        must_escalate_when=["Low confidence", "Missing input"],
        escalation_target="HUMAN",
    )
