"""
Agent Role & Boundary Framework (ARBF)
Core Agent Role Definition Schema

Defines the structure for agent roles with explicit boundaries,
authorities, prohibitions, and knowledge constraints.

This module provides the foundational data structures for creating
production-grade multi-agent systems with enforceable boundaries.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Set, Dict, Any, Optional
from datetime import datetime


class Authority(Enum):
    """Authority levels for agent actions."""
    NONE = "none"
    READ_ONLY = "read_only"
    WRITE_LIMITED = "write_limited"
    WRITE_FULL = "write_full"
    EXECUTE = "execute"
    ADMIN = "admin"


class Sensitivity(Enum):
    """Time/cost sensitivity levels."""
    REAL_TIME = "real_time"  # < 100ms
    INTERACTIVE = "interactive"  # < 1s
    BATCH = "batch"  # < 60s
    BACKGROUND = "background"  # > 60s
    COST_SENSITIVE = "cost_sensitive"  # Minimize API calls
    COST_INSENSITIVE = "cost_insensitive"  # Optimize for quality


class ConfidenceThreshold(Enum):
    """Minimum confidence thresholds."""
    VERY_HIGH = 0.95
    HIGH = 0.85
    MEDIUM = 0.70
    LOW = 0.50
    ANY = 0.0


@dataclass(frozen=True)
class ToolPermission:
    """Defines a tool this agent may use."""
    tool_name: str
    authority_level: Authority
    max_calls_per_session: Optional[int] = None
    allowed_parameters: Optional[Set[str]] = None
    forbidden_parameters: Optional[Set[str]] = None
    requires_confirmation: bool = False
    cost_budget: Optional[float] = None  # in dollars
    
    def __post_init__(self):
        """Validate tool permission."""
        if self.allowed_parameters and self.forbidden_parameters:
            overlap = self.allowed_parameters & self.forbidden_parameters
            if overlap:
                raise ValueError(f"Parameter overlap in allowed/forbidden: {overlap}")


@dataclass(frozen=True)
class KnowledgeBoundary:
    """Defines what an agent must acknowledge it does NOT know."""
    domain: str
    explicit_unknowns: List[str]
    assumed_limitations: List[str]
    must_escalate_if: List[str]
    
    def __post_init__(self):
        """Validate knowledge boundary."""
        if not self.explicit_unknowns:
            raise ValueError("Must specify at least one explicit unknown")


@dataclass(frozen=True)
class ScopeOfAuthority:
    """Explicitly allowed actions for an agent."""
    can_read: Set[str]  # Data sources, file patterns, APIs
    can_write: Set[str]  # Destinations, file patterns, databases
    can_execute: Set[str]  # Commands, functions, tools
    can_decide: Set[str]  # Decision types this agent may make autonomously
    requires_approval: Set[str]  # Actions requiring human/supervisor approval
    
    def is_allowed(self, action_type: str, target: str) -> bool:
        """Check if an action is explicitly allowed."""
        if action_type == "read":
            return target in self.can_read
        elif action_type == "write":
            return target in self.can_write
        elif action_type == "execute":
            return target in self.can_execute
        elif action_type == "decide":
            return target in self.can_decide
        return False
    
    def needs_approval(self, action: str) -> bool:
        """Check if action requires approval."""
        return action in self.requires_approval


@dataclass(frozen=True)
class Prohibition:
    """Explicit prohibition on agent behavior."""
    prohibition_id: str
    description: str
    category: str  # "tool", "data", "decision", "behavior"
    forbidden_actions: Set[str]
    rationale: str
    violation_severity: str  # "CRITICAL", "HIGH", "MEDIUM", "LOW"
    
    def __post_init__(self):
        """Validate prohibition."""
        valid_severities = {"CRITICAL", "HIGH", "MEDIUM", "LOW"}
        if self.violation_severity not in valid_severities:
            raise ValueError(f"Invalid severity: {self.violation_severity}")


@dataclass
class RequiredInput:
    """Input required for agent to function."""
    input_name: str
    input_type: str
    validation_rule: str
    optional: bool = False
    default_value: Any = None
    
    def validate(self, value: Any) -> tuple[bool, str]:
        """
        Validate input value.
        
        Returns:
            (is_valid, error_message)
        """
        if value is None:
            if self.optional:
                return True, ""
            return False, f"Required input '{self.input_name}' is missing"
        
        # Type checking (basic)
        expected_type = {
            "str": str,
            "int": int,
            "float": float,
            "bool": bool,
            "list": list,
            "dict": dict
        }.get(self.input_type)
        
        if expected_type and not isinstance(value, expected_type):
            return False, f"Expected {self.input_type}, got {type(value).__name__}"
        
        return True, ""


@dataclass
class AllowedOutput:
    """Output format this agent may produce."""
    output_name: str
    output_schema: Dict[str, Any]
    sanitization_required: bool = True
    max_size_bytes: Optional[int] = None
    forbidden_fields: Set[str] = field(default_factory=set)
    
    def validate_output(self, output: Any) -> tuple[bool, str]:
        """
        Validate output conforms to schema.
        
        Returns:
            (is_valid, error_message)
        """
        if not isinstance(output, dict):
            return False, f"Output must be dict, got {type(output).__name__}"
        
        # Check forbidden fields
        if self.forbidden_fields:
            present_forbidden = set(output.keys()) & self.forbidden_fields
            if present_forbidden:
                return False, f"Output contains forbidden fields: {present_forbidden}"
        
        # Check required schema fields
        for field_name, field_spec in self.output_schema.items():
            if field_spec.get("required", False) and field_name not in output:
                return False, f"Missing required field: {field_name}"
        
        return True, ""


@dataclass
class AgentRole:
    """
    Complete agent role definition with explicit boundaries.
    
    This is the core structure for defining production-grade agents.
    Every field is required unless explicitly marked optional.
    """
    # Identity
    agent_id: str
    role_name: str
    version: str
    
    # Objective
    primary_objective: str  # Single sentence
    success_criteria: List[str]
    
    # Authority & Scope
    scope_of_authority: ScopeOfAuthority
    tool_permissions: List[ToolPermission]
    
    # Boundaries
    explicit_prohibitions: List[Prohibition]
    knowledge_boundaries: List[KnowledgeBoundary]
    
    # I/O
    required_inputs: List[RequiredInput]
    allowed_outputs: List[AllowedOutput]
    
    # Behavior Constraints
    confidence_threshold: ConfidenceThreshold
    time_sensitivity: Sensitivity
    cost_sensitivity: Sensitivity
    
    # Escalation
    must_escalate_when: List[str]
    escalation_target: str  # Agent ID or "HUMAN"
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    created_by: str = "system"
    
    def __post_init__(self):
        """Validate agent role definition."""
        if not self.agent_id:
            raise ValueError("agent_id is required")
        if not self.primary_objective:
            raise ValueError("primary_objective is required")
        if len(self.primary_objective.split()) > 25:
            raise ValueError("primary_objective must be 25 words or less")
        if not self.tool_permissions:
            raise ValueError("Must specify at least one tool permission")
        if not self.explicit_prohibitions:
            raise ValueError("Must specify at least one explicit prohibition")
    
    def can_use_tool(self, tool_name: str) -> bool:
        """Check if agent can use a specific tool."""
        return any(p.tool_name == tool_name for p in self.tool_permissions)
    
    def get_tool_permission(self, tool_name: str) -> Optional[ToolPermission]:
        """Get permission details for a tool."""
        for perm in self.tool_permissions:
            if perm.tool_name == tool_name:
                return perm
        return None
    
    def is_prohibited(self, action: str) -> tuple[bool, Optional[Prohibition]]:
        """
        Check if an action is explicitly prohibited.
        
        Returns:
            (is_prohibited, prohibition_details)
        """
        for prohibition in self.explicit_prohibitions:
            if action in prohibition.forbidden_actions:
                return True, prohibition
        return False, None
    
    def validate_input(self, input_name: str, value: Any) -> tuple[bool, str]:
        """Validate a required input."""
        for req_input in self.required_inputs:
            if req_input.input_name == input_name:
                return req_input.validate(value)
        return False, f"Unknown input: {input_name}"
    
    def validate_output(self, output_name: str, value: Any) -> tuple[bool, str]:
        """Validate an output."""
        for allowed_output in self.allowed_outputs:
            if allowed_output.output_name == output_name:
                return allowed_output.validate_output(value)
        return False, f"Unknown output: {output_name}"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "agent_id": self.agent_id,
            "role_name": self.role_name,
            "version": self.version,
            "primary_objective": self.primary_objective,
            "success_criteria": self.success_criteria,
            "scope_of_authority": {
                "can_read": list(self.scope_of_authority.can_read),
                "can_write": list(self.scope_of_authority.can_write),
                "can_execute": list(self.scope_of_authority.can_execute),
                "can_decide": list(self.scope_of_authority.can_decide),
                "requires_approval": list(self.scope_of_authority.requires_approval),
            },
            "tool_permissions": [
                {
                    "tool_name": p.tool_name,
                    "authority_level": p.authority_level.value,
                    "max_calls_per_session": p.max_calls_per_session,
                    "requires_confirmation": p.requires_confirmation,
                }
                for p in self.tool_permissions
            ],
            "explicit_prohibitions": [
                {
                    "prohibition_id": p.prohibition_id,
                    "description": p.description,
                    "category": p.category,
                    "forbidden_actions": list(p.forbidden_actions),
                    "rationale": p.rationale,
                    "violation_severity": p.violation_severity,
                }
                for p in self.explicit_prohibitions
            ],
            "knowledge_boundaries": [
                {
                    "domain": kb.domain,
                    "explicit_unknowns": kb.explicit_unknowns,
                    "assumed_limitations": kb.assumed_limitations,
                    "must_escalate_if": kb.must_escalate_if,
                }
                for kb in self.knowledge_boundaries
            ],
            "confidence_threshold": self.confidence_threshold.value,
            "time_sensitivity": self.time_sensitivity.value,
            "cost_sensitivity": self.cost_sensitivity.value,
            "must_escalate_when": self.must_escalate_when,
            "escalation_target": self.escalation_target,
            "created_at": self.created_at.isoformat(),
            "created_by": self.created_by,
        }
    
    def generate_role_card(self) -> str:
        """Generate human-readable role card."""
        lines = [
            f"{'=' * 80}",
            f"AGENT ROLE CARD",
            f"{'=' * 80}",
            f"",
            f"Agent ID: {self.agent_id}",
            f"Role: {self.role_name}",
            f"Version: {self.version}",
            f"",
            f"PRIMARY OBJECTIVE:",
            f"  {self.primary_objective}",
            f"",
            f"SUCCESS CRITERIA:",
        ]
        for i, criterion in enumerate(self.success_criteria, 1):
            lines.append(f"  {i}. {criterion}")
        
        lines.extend([
            f"",
            f"SCOPE OF AUTHORITY:",
            f"  Can Read: {', '.join(sorted(self.scope_of_authority.can_read)) or 'NONE'}",
            f"  Can Write: {', '.join(sorted(self.scope_of_authority.can_write)) or 'NONE'}",
            f"  Can Execute: {', '.join(sorted(self.scope_of_authority.can_execute)) or 'NONE'}",
            f"  Can Decide: {', '.join(sorted(self.scope_of_authority.can_decide)) or 'NONE'}",
            f"",
            f"TOOL PERMISSIONS:",
        ])
        for perm in self.tool_permissions:
            lines.append(f"  • {perm.tool_name} ({perm.authority_level.value})")
            if perm.max_calls_per_session:
                lines.append(f"    Max calls: {perm.max_calls_per_session}")
        
        lines.extend([
            f"",
            f"EXPLICIT PROHIBITIONS:",
        ])
        for prohibition in self.explicit_prohibitions:
            lines.append(f"  [{prohibition.violation_severity}] {prohibition.description}")
            lines.append(f"    Forbidden: {', '.join(sorted(prohibition.forbidden_actions))}")
        
        lines.extend([
            f"",
            f"KNOWLEDGE BOUNDARIES:",
        ])
        for kb in self.knowledge_boundaries:
            lines.append(f"  Domain: {kb.domain}")
            lines.append(f"    Does NOT know: {', '.join(kb.explicit_unknowns)}")
        
        lines.extend([
            f"",
            f"ESCALATION:",
            f"  Must escalate when: {', '.join(self.must_escalate_when)}",
            f"  Escalation target: {self.escalation_target}",
            f"",
            f"CONSTRAINTS:",
            f"  Confidence threshold: {self.confidence_threshold.name} ({self.confidence_threshold.value})",
            f"  Time sensitivity: {self.time_sensitivity.value}",
            f"  Cost sensitivity: {self.cost_sensitivity.value}",
            f"",
            f"{'=' * 80}",
        ])
        
        return "\n".join(lines)


class AgentRegistry:
    """
    Registry of all agent roles in the system.
    
    Provides centralized management and validation of agent roles.
    """
    
    def __init__(self):
        self._roles: Dict[str, AgentRole] = {}
        self._version_history: Dict[str, List[AgentRole]] = {}
    
    def register(self, role: AgentRole) -> None:
        """
        Register a new agent role.
        
        Args:
            role: AgentRole to register
            
        Raises:
            ValueError: If agent_id already registered with same version
        """
        if role.agent_id in self._roles:
            existing = self._roles[role.agent_id]
            if existing.version == role.version:
                raise ValueError(
                    f"Agent {role.agent_id} version {role.version} already registered"
                )
        
        # Store current version
        self._roles[role.agent_id] = role
        
        # Track version history
        if role.agent_id not in self._version_history:
            self._version_history[role.agent_id] = []
        self._version_history[role.agent_id].append(role)
    
    def get(self, agent_id: str) -> Optional[AgentRole]:
        """Get current version of agent role."""
        return self._roles.get(agent_id)
    
    def get_version(self, agent_id: str, version: str) -> Optional[AgentRole]:
        """Get specific version of agent role."""
        if agent_id not in self._version_history:
            return None
        
        for role in self._version_history[agent_id]:
            if role.version == version:
                return role
        return None
    
    def list_agents(self) -> List[str]:
        """List all registered agent IDs."""
        return list(self._roles.keys())
    
    def validate_system(self) -> List[str]:
        """
        Validate the entire multi-agent system.
        
        Returns:
            List of validation warnings/errors
        """
        issues = []
        
        # Check for escalation targets
        for agent_id, role in self._roles.items():
            if role.escalation_target != "HUMAN":
                if role.escalation_target not in self._roles:
                    issues.append(
                        f"Agent {agent_id} escalates to unknown agent: "
                        f"{role.escalation_target}"
                    )
        
        # Check for circular escalations
        visited = set()
        for agent_id in self._roles:
            path = []
            current = agent_id
            while current != "HUMAN" and current not in visited:
                if current in path:
                    issues.append(f"Circular escalation detected: {' -> '.join(path + [current])}")
                    break
                path.append(current)
                role = self._roles.get(current)
                if not role:
                    break
                current = role.escalation_target
            visited.update(path)
        
        return issues
    
    def generate_system_map(self) -> str:
        """Generate visualization of agent system."""
        lines = [
            "AGENT SYSTEM MAP",
            "=" * 80,
            "",
            "Agents:",
        ]
        
        for agent_id, role in sorted(self._roles.items()):
            lines.append(f"  {agent_id} ({role.role_name})")
            lines.append(f"    → Escalates to: {role.escalation_target}")
        
        lines.extend(["", "Escalation Hierarchy:"])
        
        # Build tree
        def build_tree(agent_id: str, indent: int = 0) -> List[str]:
            result = []
            role = self._roles.get(agent_id)
            if not role:
                return result
            
            prefix = "  " * indent + "├─ "
            result.append(f"{prefix}{agent_id}")
            
            # Find agents that escalate to this one
            children = [
                aid for aid, r in self._roles.items()
                if r.escalation_target == agent_id
            ]
            for child in sorted(children):
                result.extend(build_tree(child, indent + 1))
            
            return result
        
        # Start from HUMAN
        human_tree = build_tree("HUMAN")
        if human_tree:
            lines.append("  HUMAN")
            lines.extend(human_tree)
        
        # Find orphaned agents
        all_targets = {r.escalation_target for r in self._roles.values()}
        orphaned = [aid for aid in self._roles if aid not in all_targets and aid != "HUMAN"]
        if orphaned:
            lines.extend(["", "Orphaned agents (no one escalates to them):"])
            for agent_id in sorted(orphaned):
                lines.append(f"  • {agent_id}")
        
        return "\n".join(lines)


# Example role definitions for common agents
def create_code_writer_role() -> AgentRole:
    """Create a code writer agent with strict boundaries."""
    return AgentRole(
        agent_id="code_writer_001",
        role_name="Code Writer",
        version="1.0.0",
        primary_objective="Generate code files based on specifications without autonomous decision-making.",
        success_criteria=[
            "Code matches specification exactly",
            "All syntax is valid",
            "No unspecified features added",
        ],
        scope_of_authority=ScopeOfAuthority(
            can_read={"specifications", "templates", "style_guides"},
            can_write={"*.py", "*.js", "*.ts", "*.md"},
            can_execute={"syntax_validator"},
            can_decide=set(),  # No autonomous decisions
            requires_approval={"create_file", "modify_existing_file"},
        ),
        tool_permissions=[
            ToolPermission(
                tool_name="create_file",
                authority_level=Authority.WRITE_FULL,
                requires_confirmation=True,
            ),
            ToolPermission(
                tool_name="read_file",
                authority_level=Authority.READ_ONLY,
            ),
        ],
        explicit_prohibitions=[
            Prohibition(
                prohibition_id="CODEWRITER_001",
                description="May not execute generated code",
                category="tool",
                forbidden_actions={"run_code", "execute", "eval"},
                rationale="Security boundary - code execution requires separate agent",
                violation_severity="CRITICAL",
            ),
            Prohibition(
                prohibition_id="CODEWRITER_002",
                description="May not modify specifications",
                category="data",
                forbidden_actions={"modify_spec", "interpret_ambiguity"},
                rationale="Specification authority belongs to architect agent",
                violation_severity="HIGH",
            ),
        ],
        knowledge_boundaries=[
            KnowledgeBoundary(
                domain="business_logic",
                explicit_unknowns=["user intent", "business rules", "domain constraints"],
                assumed_limitations=["Cannot infer requirements", "Cannot prioritize features"],
                must_escalate_if=["ambiguous specification", "conflicting requirements"],
            ),
        ],
        required_inputs=[
            RequiredInput("specification", "dict", "Must contain 'code', 'filename', 'language'"),
            RequiredInput("style_guide", "str", "Path to style guide", optional=True),
        ],
        allowed_outputs=[
            AllowedOutput(
                output_name="code_file",
                output_schema={
                    "filename": {"type": "str", "required": True},
                    "content": {"type": "str", "required": True},
                    "language": {"type": "str", "required": True},
                },
                sanitization_required=True,
                max_size_bytes=1_000_000,  # 1MB
            ),
        ],
        confidence_threshold=ConfidenceThreshold.HIGH,
        time_sensitivity=Sensitivity.BATCH,
        cost_sensitivity=Sensitivity.COST_SENSITIVE,
        must_escalate_when=[
            "specification is ambiguous",
            "conflicting requirements detected",
            "syntax validation fails",
        ],
        escalation_target="architect_001",
    )


if __name__ == "__main__":
    # Example usage
    role = create_code_writer_role()
    print(role.generate_role_card())
    
    # Test registry
    registry = AgentRegistry()
    registry.register(role)
    
    print("\n")
    print(registry.generate_system_map())
