"""
Agent Role & Boundary Framework (ARBF)
Boundary Enforcement Engine

Enforces agent boundaries through pre-action validation,
tool invocation guards, and cross-agent permission checks.

All boundary violations are logged and blocked.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Callable
from datetime import datetime
import json

from .agent_role_schema import (
    AgentRole,
    Authority,
    ToolPermission,
    Prohibition,
)


class ViolationType(Enum):
    """Types of boundary violations."""
    TOOL_UNAUTHORIZED = "tool_unauthorized"
    SCOPE_EXCEEDED = "scope_exceeded"
    PROHIBITION_VIOLATED = "prohibition_violated"
    PERMISSION_DENIED = "permission_denied"
    CONFIDENCE_TOO_LOW = "confidence_too_low"
    BUDGET_EXCEEDED = "budget_exceeded"
    CALL_LIMIT_EXCEEDED = "call_limit_exceeded"
    OUTPUT_INVALID = "output_invalid"
    INPUT_INVALID = "input_invalid"


class EnforcementAction(Enum):
    """Actions taken when boundary violated."""
    BLOCK = "block"  # Prevent action
    WARN = "warn"  # Log warning but allow
    ESCALATE = "escalate"  # Force escalation
    HALT = "halt"  # Stop agent completely
    AUDIT = "audit"  # Log for review


@dataclass
class BoundaryViolation:
    """Record of a boundary violation."""
    violation_id: str
    agent_id: str
    violation_type: ViolationType
    attempted_action: str
    context: Dict[str, Any]
    timestamp: datetime
    severity: str  # "CRITICAL", "HIGH", "MEDIUM", "LOW"
    enforcement_action: EnforcementAction
    message: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "violation_id": self.violation_id,
            "agent_id": self.agent_id,
            "violation_type": self.violation_type.value,
            "attempted_action": self.attempted_action,
            "context": self.context,
            "timestamp": self.timestamp.isoformat(),
            "severity": self.severity,
            "enforcement_action": self.enforcement_action.value,
            "message": self.message,
        }


@dataclass
class ValidationResult:
    """Result of boundary validation."""
    is_valid: bool
    violations: List[BoundaryViolation] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    
    @property
    def should_block(self) -> bool:
        """Check if action should be blocked."""
        return any(
            v.enforcement_action in {EnforcementAction.BLOCK, EnforcementAction.HALT}
            for v in self.violations
        )
    
    @property
    def requires_escalation(self) -> bool:
        """Check if escalation is required."""
        return any(
            v.enforcement_action == EnforcementAction.ESCALATE
            for v in self.violations
        )


class BoundaryEnforcer:
    """
    Enforces agent boundaries through validation rules.
    
    This is the core enforcement engine that validates all agent
    actions before they are executed.
    """
    
    def __init__(self):
        self._violation_counter = 0
        self._session_stats: Dict[str, Dict[str, int]] = {}  # agent_id -> tool -> count
        self._session_costs: Dict[str, float] = {}  # agent_id -> total_cost
        self._violation_log: List[BoundaryViolation] = []
        self._custom_validators: Dict[str, Callable] = {}
    
    def register_custom_validator(
        self,
        validator_name: str,
        validator_func: Callable[[AgentRole, str, Dict[str, Any]], ValidationResult]
    ) -> None:
        """
        Register a custom validation function.
        
        Args:
            validator_name: Name of validator
            validator_func: Function that takes (role, action, context) and returns ValidationResult
        """
        self._custom_validators[validator_name] = validator_func
    
    def validate_action(
        self,
        role: AgentRole,
        action: str,
        context: Dict[str, Any]
    ) -> ValidationResult:
        """
        Validate an action before execution.
        
        Args:
            role: AgentRole attempting the action
            action: Action being attempted
            context: Additional context (tool_name, parameters, etc.)
            
        Returns:
            ValidationResult with violations and warnings
        """
        result = ValidationResult(is_valid=True)
        
        # 1. Check prohibitions
        is_prohibited, prohibition = role.is_prohibited(action)
        if is_prohibited:
            result.is_valid = False
            result.violations.append(self._create_violation(
                role.agent_id,
                ViolationType.PROHIBITION_VIOLATED,
                action,
                context,
                prohibition.violation_severity,
                EnforcementAction.BLOCK,
                f"Action prohibited: {prohibition.description}"
            ))
        
        # 2. Check tool permissions
        tool_name = context.get("tool_name")
        if tool_name:
            tool_result = self._validate_tool_usage(role, tool_name, context)
            result.violations.extend(tool_result.violations)
            result.warnings.extend(tool_result.warnings)
            if not tool_result.is_valid:
                result.is_valid = False
        
        # 3. Check scope of authority
        action_type = context.get("action_type")  # "read", "write", "execute", "decide"
        target = context.get("target")
        if action_type and target:
            if not role.scope_of_authority.is_allowed(action_type, target):
                result.is_valid = False
                result.violations.append(self._create_violation(
                    role.agent_id,
                    ViolationType.SCOPE_EXCEEDED,
                    action,
                    context,
                    "HIGH",
                    EnforcementAction.BLOCK,
                    f"Action '{action_type}' on '{target}' not in scope of authority"
                ))
        
        # 4. Check if approval required
        if role.scope_of_authority.needs_approval(action):
            if not context.get("approval_granted", False):
                result.is_valid = False
                result.violations.append(self._create_violation(
                    role.agent_id,
                    ViolationType.PERMISSION_DENIED,
                    action,
                    context,
                    "HIGH",
                    EnforcementAction.ESCALATE,
                    f"Action '{action}' requires approval"
                ))
        
        # 5. Check confidence threshold
        confidence = context.get("confidence")
        if confidence is not None:
            if confidence < role.confidence_threshold.value:
                result.is_valid = False
                result.violations.append(self._create_violation(
                    role.agent_id,
                    ViolationType.CONFIDENCE_TOO_LOW,
                    action,
                    context,
                    "MEDIUM",
                    EnforcementAction.ESCALATE,
                    f"Confidence {confidence} below threshold {role.confidence_threshold.value}"
                ))
        
        # 6. Run custom validators
        for validator_name, validator_func in self._custom_validators.items():
            custom_result = validator_func(role, action, context)
            result.violations.extend(custom_result.violations)
            result.warnings.extend(custom_result.warnings)
            if not custom_result.is_valid:
                result.is_valid = False
        
        # Log violations
        for violation in result.violations:
            self._violation_log.append(violation)
        
        return result
    
    def _validate_tool_usage(
        self,
        role: AgentRole,
        tool_name: str,
        context: Dict[str, Any]
    ) -> ValidationResult:
        """Validate tool usage against permissions."""
        result = ValidationResult(is_valid=True)
        
        # Check if tool is allowed
        permission = role.get_tool_permission(tool_name)
        if not permission:
            result.is_valid = False
            result.violations.append(self._create_violation(
                role.agent_id,
                ViolationType.TOOL_UNAUTHORIZED,
                f"use_tool:{tool_name}",
                context,
                "CRITICAL",
                EnforcementAction.BLOCK,
                f"Tool '{tool_name}' not in permitted tools"
            ))
            return result
        
        # Check call limits
        if permission.max_calls_per_session:
            calls = self._get_session_tool_calls(role.agent_id, tool_name)
            if calls >= permission.max_calls_per_session:
                result.is_valid = False
                result.violations.append(self._create_violation(
                    role.agent_id,
                    ViolationType.CALL_LIMIT_EXCEEDED,
                    f"use_tool:{tool_name}",
                    context,
                    "HIGH",
                    EnforcementAction.BLOCK,
                    f"Tool '{tool_name}' call limit exceeded: {calls}/{permission.max_calls_per_session}"
                ))
        
        # Check cost budget
        if permission.cost_budget:
            current_cost = self._session_costs.get(role.agent_id, 0.0)
            estimated_cost = context.get("estimated_cost", 0.0)
            if current_cost + estimated_cost > permission.cost_budget:
                result.is_valid = False
                result.violations.append(self._create_violation(
                    role.agent_id,
                    ViolationType.BUDGET_EXCEEDED,
                    f"use_tool:{tool_name}",
                    context,
                    "HIGH",
                    EnforcementAction.BLOCK,
                    f"Cost budget exceeded: ${current_cost + estimated_cost:.2f} > ${permission.cost_budget:.2f}"
                ))
        
        # Check parameter restrictions
        parameters = context.get("parameters", {})
        if permission.allowed_parameters:
            invalid_params = set(parameters.keys()) - permission.allowed_parameters
            if invalid_params:
                result.is_valid = False
                result.violations.append(self._create_violation(
                    role.agent_id,
                    ViolationType.PERMISSION_DENIED,
                    f"use_tool:{tool_name}",
                    context,
                    "MEDIUM",
                    EnforcementAction.BLOCK,
                    f"Invalid parameters: {invalid_params}"
                ))
        
        if permission.forbidden_parameters:
            forbidden_used = set(parameters.keys()) & permission.forbidden_parameters
            if forbidden_used:
                result.is_valid = False
                result.violations.append(self._create_violation(
                    role.agent_id,
                    ViolationType.PERMISSION_DENIED,
                    f"use_tool:{tool_name}",
                    context,
                    "HIGH",
                    EnforcementAction.BLOCK,
                    f"Forbidden parameters used: {forbidden_used}"
                ))
        
        # Confirmation check
        if permission.requires_confirmation and not context.get("confirmed", False):
            result.warnings.append(f"Tool '{tool_name}' requires user confirmation")
        
        return result
    
    def record_tool_call(
        self,
        agent_id: str,
        tool_name: str,
        cost: float = 0.0
    ) -> None:
        """Record a successful tool call."""
        if agent_id not in self._session_stats:
            self._session_stats[agent_id] = {}
        
        if tool_name not in self._session_stats[agent_id]:
            self._session_stats[agent_id][tool_name] = 0
        
        self._session_stats[agent_id][tool_name] += 1
        
        if cost > 0:
            if agent_id not in self._session_costs:
                self._session_costs[agent_id] = 0.0
            self._session_costs[agent_id] += cost
    
    def _get_session_tool_calls(self, agent_id: str, tool_name: str) -> int:
        """Get number of times tool has been called this session."""
        return self._session_stats.get(agent_id, {}).get(tool_name, 0)
    
    def _create_violation(
        self,
        agent_id: str,
        violation_type: ViolationType,
        action: str,
        context: Dict[str, Any],
        severity: str,
        enforcement_action: EnforcementAction,
        message: str
    ) -> BoundaryViolation:
        """Create a boundary violation record."""
        self._violation_counter += 1
        return BoundaryViolation(
            violation_id=f"VIOLATION_{self._violation_counter:06d}",
            agent_id=agent_id,
            violation_type=violation_type,
            attempted_action=action,
            context=context.copy(),
            timestamp=datetime.now(),
            severity=severity,
            enforcement_action=enforcement_action,
            message=message,
        )
    
    def get_violations(
        self,
        agent_id: Optional[str] = None,
        severity: Optional[str] = None
    ) -> List[BoundaryViolation]:
        """Get violation history."""
        violations = self._violation_log
        
        if agent_id:
            violations = [v for v in violations if v.agent_id == agent_id]
        
        if severity:
            violations = [v for v in violations if v.severity == severity]
        
        return violations
    
    def generate_violation_report(self, agent_id: Optional[str] = None) -> str:
        """Generate violation report."""
        violations = self.get_violations(agent_id)
        
        if not violations:
            return "No boundary violations recorded."
        
        lines = [
            "BOUNDARY VIOLATION REPORT",
            "=" * 80,
            f"Total Violations: {len(violations)}",
            "",
        ]
        
        # Group by agent
        by_agent: Dict[str, List[BoundaryViolation]] = {}
        for v in violations:
            if v.agent_id not in by_agent:
                by_agent[v.agent_id] = []
            by_agent[v.agent_id].append(v)
        
        for agent_id, agent_violations in sorted(by_agent.items()):
            lines.extend([
                f"Agent: {agent_id}",
                f"Violations: {len(agent_violations)}",
                "",
            ])
            
            for v in agent_violations:
                lines.extend([
                    f"  [{v.severity}] {v.violation_id}",
                    f"  Type: {v.violation_type.value}",
                    f"  Action: {v.attempted_action}",
                    f"  Message: {v.message}",
                    f"  Enforcement: {v.enforcement_action.value}",
                    f"  Time: {v.timestamp.isoformat()}",
                    "",
                ])
        
        return "\n".join(lines)
    
    def reset_session(self) -> None:
        """Reset session statistics."""
        self._session_stats.clear()
        self._session_costs.clear()


class OutputSanitizer:
    """
    Sanitizes agent outputs before they are returned.
    
    Ensures outputs conform to allowed schemas and removes
    sensitive or forbidden fields.
    """
    
    def __init__(self):
        self._sanitization_log: List[Dict[str, Any]] = []
    
    def sanitize(
        self,
        role: AgentRole,
        output_name: str,
        output: Any
    ) -> tuple[bool, Any, List[str]]:
        """
        Sanitize output.
        
        Args:
            role: AgentRole producing output
            output_name: Name of output
            output: Output value
            
        Returns:
            (is_valid, sanitized_output, warnings)
        """
        warnings = []
        
        # Validate output is allowed
        is_valid, error = role.validate_output(output_name, output)
        if not is_valid:
            return False, None, [error]
        
        # Get output spec
        allowed_output = None
        for ao in role.allowed_outputs:
            if ao.output_name == output_name:
                allowed_output = ao
                break
        
        if not allowed_output:
            return False, None, [f"Unknown output: {output_name}"]
        
        sanitized = output
        
        # Remove forbidden fields
        if isinstance(output, dict) and allowed_output.forbidden_fields:
            sanitized = {
                k: v for k, v in output.items()
                if k not in allowed_output.forbidden_fields
            }
            removed = set(output.keys()) - set(sanitized.keys())
            if removed:
                warnings.append(f"Removed forbidden fields: {removed}")
        
        # Check size limits
        if allowed_output.max_size_bytes:
            size = len(json.dumps(sanitized).encode('utf-8'))
            if size > allowed_output.max_size_bytes:
                return False, None, [
                    f"Output exceeds size limit: {size} > {allowed_output.max_size_bytes} bytes"
                ]
        
        # Log sanitization
        self._sanitization_log.append({
            "agent_id": role.agent_id,
            "output_name": output_name,
            "timestamp": datetime.now().isoformat(),
            "warnings": warnings,
        })
        
        return True, sanitized, warnings


class CrossAgentGuard:
    """
    Guards cross-agent interactions.
    
    Ensures agents can only interact with each other in
    permitted ways.
    """
    
    def __init__(self):
        self._interaction_log: List[Dict[str, Any]] = []
    
    def validate_interaction(
        self,
        source_role: AgentRole,
        target_agent_id: str,
        interaction_type: str,
        context: Dict[str, Any]
    ) -> ValidationResult:
        """
        Validate cross-agent interaction.
        
        Args:
            source_role: Agent initiating interaction
            target_agent_id: Target agent ID
            interaction_type: Type of interaction ("escalate", "request", "notify")
            context: Additional context
            
        Returns:
            ValidationResult
        """
        result = ValidationResult(is_valid=True)
        
        # Check if escalation is valid
        if interaction_type == "escalate":
            if source_role.escalation_target != target_agent_id:
                result.is_valid = False
                result.violations.append(BoundaryViolation(
                    violation_id=f"XAGENT_{len(self._interaction_log):06d}",
                    agent_id=source_role.agent_id,
                    violation_type=ViolationType.PERMISSION_DENIED,
                    attempted_action=f"escalate_to:{target_agent_id}",
                    context=context,
                    timestamp=datetime.now(),
                    severity="HIGH",
                    enforcement_action=EnforcementAction.BLOCK,
                    message=f"Cannot escalate to {target_agent_id}, must use {source_role.escalation_target}"
                ))
        
        # Log interaction
        self._interaction_log.append({
            "source": source_role.agent_id,
            "target": target_agent_id,
            "type": interaction_type,
            "timestamp": datetime.now().isoformat(),
            "valid": result.is_valid,
        })
        
        return result
    
    def get_interaction_history(
        self,
        agent_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get interaction history."""
        if agent_id:
            return [
                i for i in self._interaction_log
                if i["source"] == agent_id or i["target"] == agent_id
            ]
        return self._interaction_log.copy()


if __name__ == "__main__":
    from .agent_role_schema import create_code_writer_role
    
    # Example usage
    role = create_code_writer_role()
    enforcer = BoundaryEnforcer()
    
    # Test valid action
    result = enforcer.validate_action(
        role,
        "create_file",
        {
            "tool_name": "create_file",
            "action_type": "write",
            "target": "test.py",
            "approval_granted": True,
        }
    )
    print("Valid action:", result.is_valid)
    
    # Test invalid action
    result = enforcer.validate_action(
        role,
        "execute_code",
        {
            "tool_name": "execute",
        }
    )
    print("Invalid action:", result.is_valid)
    print("Violations:", len(result.violations))
    
    # Generate report
    print("\n" + enforcer.generate_violation_report())
