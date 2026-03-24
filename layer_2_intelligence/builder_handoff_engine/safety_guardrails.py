"""
Safety Guardrails & "Don't Touch This" System

Protects critical system areas from risky modifications:
- Identifies locked components
- Documents modification risks
- Requires approval for changes
- Provides safe alternatives
"""

from dataclasses import dataclass, field
from typing import List, Optional, Callable
from enum import Enum
from datetime import datetime


class ModificationImpact(Enum):
    """Impact level of modification"""
    NONE = 0
    MINOR = 1
    MODERATE = 2
    MAJOR = 3
    CRITICAL = 4
    SYSTEM_FAILURE = 5


class ApprovalLevel(Enum):
    """Approval required"""
    NONE = "none"
    PEER_REVIEW = "peer_review"
    TECH_LEAD = "tech_lead"
    CTO = "cto"
    LEGAL = "legal"


@dataclass
class GuardedComponent:
    """Component protected by safety guardrail"""
    name: str
    description: str
    reason: str
    components_affected: List[str]
    impact_level: ModificationImpact
    approval_required: ApprovalLevel
    
    # Safe alternatives
    safe_extension_points: List[str] = field(default_factory=list)
    workarounds: List[str] = field(default_factory=list)
    
    # Override info
    last_override: Optional[datetime] = None
    override_count: int = 0
    override_audits: List[str] = field(default_factory=list)


@dataclass
class SafeModificationPath:
    """Recommended safe way to make changes"""
    name: str
    description: str
    original_component: str
    steps: List[str] = field(default_factory=list)
    testing_requirements: List[str] = field(default_factory=list)
    rollback_procedure: Optional[str] = None


class SafetyGuardrail:
    """System for protecting critical components"""
    
    def __init__(self):
        """Initialize guardrails"""
        self.guarded_components: dict[str, GuardedComponent] = {}
        self.safe_paths: dict[str, SafeModificationPath] = {}
        self.override_log: List[dict] = []
    
    def guard_component(self, component: GuardedComponent) -> None:
        """Guard a system component"""
        self.guarded_components[component.name] = component
    
    def add_safe_path(self, path: SafeModificationPath) -> None:
        """Add recommended safe modification path"""
        self.safe_paths[path.name] = path
    
    def is_guarded(self, component_name: str) -> bool:
        """Check if component is guarded"""
        return component_name in self.guarded_components
    
    def get_approval_required(self, component_name: str) -> Optional[ApprovalLevel]:
        """Get approval level required for modification"""
        if component_name in self.guarded_components:
            return self.guarded_components[component_name].approval_required
        return None
    
    def get_impact_assessment(self, component_name: str) -> Optional[ModificationImpact]:
        """Get impact level of modification"""
        if component_name in self.guarded_components:
            return self.guarded_components[component_name].impact_level
        return None
    
    def get_safe_alternatives(self, component_name: str) -> List[str]:
        """Get safe ways to achieve goals"""
        if component_name in self.guarded_components:
            gc = self.guarded_components[component_name]
            return gc.safe_extension_points + gc.workarounds
        return []
    
    def generate_protection_map(self) -> str:
        """Generate protection summary"""
        lines = [
            "🔒 SAFETY GUARDRAILS - DO NOT MODIFY",
            "═" * 70,
            ""
        ]
        
        by_level = {}
        for component in self.guarded_components.values():
            level = component.approval_required.value
            if level not in by_level:
                by_level[level] = []
            by_level[level].append(component)
        
        # Sort by approval level
        levels = ["none", "peer_review", "tech_lead", "cto", "legal"]
        for level in levels:
            if level in by_level:
                components = by_level[level]
                lines.append(f"\n🚨 {level.upper()} APPROVAL REQUIRED:")
                for comp in components:
                    lines.append(f"\n   🔒 {comp.name}")
                    lines.append(f"      {comp.description}")
                    lines.append(f"      Reason: {comp.reason}")
                    lines.append(f"      Impact: {comp.impact_level.name}")
                    
                    if comp.safe_extension_points:
                        lines.append(f"      ✓ Safe alternatives:")
                        for alt in comp.safe_extension_points:
                            lines.append(f"        • {alt}")
        
        return "\n".join(lines)
    
    def generate_override_audit_trail(self) -> str:
        """Generate audit trail of overrides"""
        lines = [
            "OVERRIDE AUDIT TRAIL",
            "═" * 70,
            ""
        ]
        
        if not self.override_log:
            lines.append("No overrides recorded.")
        else:
            for entry in self.override_log:
                lines.append(f"\n⚠️  {entry['timestamp']}")
                lines.append(f"   Component: {entry['component']}")
                lines.append(f"   Approver: {entry['approver']}")
                lines.append(f"   Reason: {entry['reason']}")
        
        return "\n".join(lines)


class SafeModificationGuide:
    """Guide for safely modifying protected areas"""
    
    def __init__(self, guardrail: SafetyGuardrail):
        """Initialize guide"""
        self.guardrail = guardrail
    
    def check_modification_safety(self, component_name: str) -> dict:
        """Check if modification is safe"""
        return {
            "is_guarded": self.guardrail.is_guarded(component_name),
            "approval_required": self.guardrail.get_approval_required(component_name),
            "impact_level": self.guardrail.get_impact_assessment(component_name),
            "safe_alternatives": self.guardrail.get_safe_alternatives(component_name),
        }
    
    def generate_modification_checklist(self, component_name: str) -> str:
        """Generate pre-modification checklist"""
        lines = [
            f"PRE-MODIFICATION CHECKLIST: {component_name}",
            "═" * 50,
            ""
        ]
        
        safety = self.check_modification_safety(component_name)
        
        if not safety["is_guarded"]:
            lines.append("✓ Component is NOT guarded")
            lines.append("✓ Safe to modify")
        else:
            lines.append(f"❌ Component IS GUARDED")
            lines.append(f"   Approval level: {safety['approval_required'].value}")
            lines.append(f"   Impact: {safety['impact_level'].name}")
            lines.append("")
            lines.append("Before modifying:")
            lines.append("  [ ] Review reason for guardrail")
            lines.append("  [ ] Identify safe alternative approach")
            lines.append("  [ ] Plan thorough testing")
            lines.append("  [ ] Prepare rollback procedure")
            lines.append("  [ ] Get approval from required parties")
            lines.append("  [ ] Document changes in audit log")
            lines.append("")
            lines.append("Safe alternatives:")
            for alt in safety["safe_alternatives"]:
                lines.append(f"  • {alt}")
        
        return "\n".join(lines)
    
    def generate_modification_plan(self, component_name: str) -> str:
        """Generate detailed modification plan"""
        lines = [
            f"MODIFICATION PLAN: {component_name}",
            "═" * 50,
            ""
        ]
        
        lines.append("1. ANALYSIS PHASE")
        lines.append("   [ ] Review guardrail reason")
        lines.append("   [ ] Understand dependencies")
        lines.append("   [ ] Identify affected systems")
        lines.append("")
        
        lines.append("2. DESIGN PHASE")
        lines.append("   [ ] Design minimal change")
        lines.append("   [ ] Review against guardrails")
        lines.append("   [ ] Plan testing strategy")
        lines.append("   [ ] Plan rollback procedure")
        lines.append("")
        
        lines.append("3. APPROVAL PHASE")
        lines.append("   [ ] Create change request")
        lines.append("   [ ] Get required approvals")
        lines.append("   [ ] Document justification")
        lines.append("")
        
        lines.append("4. TESTING PHASE")
        lines.append("   [ ] Unit tests")
        lines.append("   [ ] Integration tests")
        lines.append("   [ ] Regression tests")
        lines.append("   [ ] Smoke tests")
        lines.append("")
        
        lines.append("5. DEPLOYMENT PHASE")
        lines.append("   [ ] Staging deployment")
        lines.append("   [ ] Production deployment")
        lines.append("   [ ] Monitoring")
        lines.append("")
        
        lines.append("6. VERIFICATION PHASE")
        lines.append("   [ ] Verify no issues")
        lines.append("   [ ] Get stakeholder sign-off")
        lines.append("   [ ] Document outcome")
        
        return "\n".join(lines)


class ComponentLockdown:
    """Lock components from modification"""
    
    def __init__(self):
        """Initialize lockdown"""
        self.locked_components: dict[str, str] = {}  # component: reason
    
    def lock_component(self, component_name: str, reason: str) -> None:
        """Lock component from modification"""
        self.locked_components[component_name] = reason
    
    def unlock_component(self, component_name: str, approval: str) -> None:
        """Unlock component with approval"""
        if component_name in self.locked_components:
            del self.locked_components[component_name]
    
    def is_locked(self, component_name: str) -> bool:
        """Check if component is locked"""
        return component_name in self.locked_components
    
    def get_lock_reason(self, component_name: str) -> Optional[str]:
        """Get reason for lock"""
        return self.locked_components.get(component_name)
    
    def generate_lockdown_status(self) -> str:
        """Generate lockdown status report"""
        lines = [
            "COMPONENT LOCKDOWN STATUS",
            "═" * 50,
            ""
        ]
        
        if not self.locked_components:
            lines.append("No components currently locked.")
        else:
            lines.append(f"Locked components: {len(self.locked_components)}\n")
            for component, reason in self.locked_components.items():
                lines.append(f"🔐 {component}")
                lines.append(f"   Reason: {reason}")
                lines.append("")
        
        return "\n".join(lines)


# Example guardrails for Living System Documentation
def create_living_docs_guardrails() -> SafetyGuardrail:
    """Create guardrails for Living System Documentation"""
    guardrail = SafetyGuardrail()
    
    # Guardrail 1: Core parser
    guardrail.guard_component(GuardedComponent(
        name="Core Parser (schema_analyzer.py)",
        description="Main schema parsing engine",
        reason="Changes risk breaking all schema analysis",
        components_affected=["all_analysis_features"],
        impact_level=ModificationImpact.SYSTEM_FAILURE,
        approval_required=ApprovalLevel.CTO,
        safe_extension_points=[
            "Create custom_analyzers/ with subclass",
            "Extend via plugin interface",
        ],
        workarounds=[
            "Add pre-processing hooks",
            "Use middleware pattern",
        ]
    ))
    
    # Guardrail 2: Data serialization
    guardrail.guard_component(GuardedComponent(
        name="Serialization Format",
        description="Core output format definitions",
        reason="Breaking changes affect all consumers",
        components_affected=["output_generation", "api_clients"],
        impact_level=ModificationImpact.CRITICAL,
        approval_required=ApprovalLevel.TECH_LEAD,
        safe_extension_points=[
            "Add new format via exporter_plugins/",
            "Create v2 format in parallel",
        ]
    ))
    
    # Guardrail 3: Configuration system
    guardrail.guard_component(GuardedComponent(
        name="Configuration Validation",
        description="Config input validation & defaults",
        reason="Invalid configs break entire system",
        components_affected=["config", "initialization"],
        impact_level=ModificationImpact.CRITICAL,
        approval_required=ApprovalLevel.TECH_LEAD,
        safe_extension_points=[
            "Add custom validators via validator_plugins/",
            "Extend config schema with additive fields",
        ]
    ))
    
    return guardrail


if __name__ == "__main__":
    # Example usage
    guardrail = create_living_docs_guardrails()
    print(guardrail.generate_protection_map())
    
    print("\n\n")
    guide = SafeModificationGuide(guardrail)
    print(guide.generate_modification_checklist("Core Parser (schema_analyzer.py)"))
    
    print("\n\n")
    print(guide.generate_modification_plan("Core Parser (schema_analyzer.py)"))
