"""
Builder Handoff Pack - Framework Initialization

A comprehensive framework for smooth project handoffs.
Perfect for agencies and consultants.

Key capabilities:
- Architecture documentation
- Risk inventory
- Safe extension points
- Safety guardrails
- Knowledge transfer
"""

from .handoff_core import (
    # Enums
    ComponentType,
    RiskLevel,
    SafetyLevel,
    ApprovalLevel,
    
    # Data classes
    Dependency,
    Component,
    ArchitectureLayer,
    RiskItem,
    ExtensionPoint,
    SafetyBoundary,
    ArchitectureMap,
    
    # Main classes
    ArchitectureBuilder,
    HandoffPackage,
    HandoffChecklist,
)

from .architecture_mapper import (
    DataFlowDirection,
    ComponentRelationship,
    DataFlowPath,
    ArchitectureVisualizer,
    ArchitectureDocumenter,
    ArchitectureAuditor,
)

from .safety_guardrails import (
    ModificationImpact,
    GuardedComponent,
    SafeModificationPath,
    SafetyGuardrail,
    SafeModificationGuide,
    ComponentLockdown,
    create_living_docs_guardrails,
)

from .extension_registry import (
    ExtensionType,
    Difficulty,
    ExtensionPointSpec,
    ExtensionRegistry,
    PluginInterface,
    HookRegistry,
    MiddlewareChain,
    create_living_docs_extensions,
)

__version__ = "1.0.0"
__author__ = "Builder Handoff Pack Team"
__description__ = "Complete framework for project handoffs"

__all__ = [
    # Core
    "ArchitectureBuilder",
    "HandoffPackage",
    "HandoffChecklist",
    
    # Mapper
    "ArchitectureVisualizer",
    "ArchitectureDocumenter",
    "ArchitectureAuditor",
    
    # Safety
    "SafetyGuardrail",
    "SafeModificationGuide",
    "ComponentLockdown",
    
    # Extensions
    "ExtensionRegistry",
    "HookRegistry",
    "MiddlewareChain",
    "PluginInterface",
    
    # Types & Enums
    "ComponentType",
    "RiskLevel",
    "SafetyLevel",
    "ApprovalLevel",
    "ExtensionType",
    "Difficulty",
    "ModificationImpact",
    "DataFlowDirection",
    
    # Data classes
    "Component",
    "RiskItem",
    "ExtensionPoint",
    "SafetyBoundary",
    "Dependency",
    "ArchitectureMap",
    "ArchitectureLayer",
    "ComponentRelationship",
    "DataFlowPath",
    "ExtensionPointSpec",
    "GuardedComponent",
    "SafeModificationPath",
]


def create_handoff_package(
    system_name: str,
    version: str,
    owner: str
) -> tuple[ArchitectureBuilder, HandoffPackage]:
    """Create a complete handoff package
    
    Usage:
        builder, package = create_handoff_package("MySystem", "1.0.0", "Me")
        # ... add components, risks, etc ...
        package.print_summary()
    """
    builder = ArchitectureBuilder(system_name, version, owner)
    handoff = builder.build()
    return builder, HandoffPackage(handoff)


def quick_handoff(
    system_name: str,
    components: list[Component],
    risks: list[RiskItem],
    version: str = "1.0.0",
    owner: str = "Developer"
) -> HandoffPackage:
    """Quick handoff generation
    
    Usage:
        package = quick_handoff(
            "API",
            components=[...],
            risks=[...],
        )
        package.print_summary()
    """
    builder = ArchitectureBuilder(system_name, version, owner)
    
    for component in components:
        builder.add_component(component)
    
    for risk in risks:
        builder.add_risk(risk)
    
    handoff = builder.build()
    return HandoffPackage(handoff)


if __name__ == "__main__":
    print(f"Builder Handoff Pack v{__version__}")
    print(f"{__description__}")
    print("")
    print("Usage:")
    print("  from builder_handoff import ArchitectureBuilder, HandoffPackage")
    print("  builder = ArchitectureBuilder('System', '1.0.0', 'Developer')")
    print("  # ... add components, risks, extensions ...")
    print("  package = HandoffPackage(builder.build())")
    print("  package.print_summary()")
