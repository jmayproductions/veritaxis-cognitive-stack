"""
Architecture Mapping System

Provides:
- System architecture visualization
- Component relationship mapping
- Data flow documentation
- Dependency graphs
- Layer diagrams
"""

from dataclasses import dataclass, field
from typing import List, Dict, Set, Optional, Tuple
from enum import Enum


class DataFlowDirection(Enum):
    """Data flow direction"""
    UNIDIRECTIONAL = "→"
    BIDIRECTIONAL = "↔"
    ASYNC = "⇒"
    WEBHOOK = "⤵"


@dataclass
class ComponentRelationship:
    """Relationship between components"""
    source: str
    target: str
    type: str  # "calls", "depends_on", "reads", "writes"
    direction: DataFlowDirection = DataFlowDirection.UNIDIRECTIONAL
    critical: bool = False
    async_operation: bool = False


@dataclass
class DataFlowPath:
    """Data flow between components"""
    name: str
    description: str
    steps: List[Tuple[str, str]]  # (source, target) pairs
    volume_description: str  # "Low", "Medium", "High"
    latency_ms: Optional[int] = None
    failure_impact: str = "Low"


class ArchitectureVisualizer:
    """Generate architecture diagrams and maps"""
    
    def __init__(self):
        """Initialize visualizer"""
        self.relationships: List[ComponentRelationship] = []
        self.data_flows: List[DataFlowPath] = []
        self.components: Set[str] = set()
    
    def add_relationship(self, relationship: ComponentRelationship) -> None:
        """Add component relationship"""
        self.relationships.append(relationship)
        self.components.add(relationship.source)
        self.components.add(relationship.target)
    
    def add_data_flow(self, flow: DataFlowPath) -> None:
        """Add data flow path"""
        self.data_flows.append(flow)
        for src, tgt in flow.steps:
            self.components.add(src)
            self.components.add(tgt)
    
    def generate_text_diagram(self) -> str:
        """Generate ASCII architecture diagram"""
        lines = [
            "ARCHITECTURE DIAGRAM",
            "═" * 60,
            ""
        ]
        
        # Group by relationship type
        by_type = {}
        for rel in self.relationships:
            if rel.type not in by_type:
                by_type[rel.type] = []
            by_type[rel.type].append(rel)
        
        for rel_type in sorted(by_type.keys()):
            lines.append(f"\n{rel_type.upper()}:")
            for rel in by_type[rel_type]:
                critical_marker = "⚠️  CRITICAL" if rel.critical else ""
                async_marker = "(async)" if rel.async_operation else ""
                arrow = rel.direction.value
                lines.append(f"  {rel.source} {arrow} {rel.target} {critical_marker} {async_marker}")
        
        return "\n".join(lines)
    
    def generate_data_flow_diagram(self) -> str:
        """Generate data flow visualization"""
        lines = [
            "DATA FLOW PATHS",
            "═" * 60,
            ""
        ]
        
        for flow in self.data_flows:
            lines.append(f"\n📊 {flow.name}")
            lines.append(f"   {flow.description}")
            lines.append(f"   Volume: {flow.volume_description}")
            lines.append(f"   Impact: {flow.failure_impact}")
            if flow.latency_ms:
                lines.append(f"   Latency: {flow.latency_ms}ms")
            
            # Draw flow
            flow_str = " → ".join([src for src, _ in flow.steps] + [flow.steps[-1][1]])
            lines.append(f"   {flow_str}")
        
        return "\n".join(lines)
    
    def generate_dependency_matrix(self) -> str:
        """Generate component dependency matrix"""
        lines = [
            "COMPONENT DEPENDENCY MATRIX",
            "═" * 60,
            ""
        ]
        
        sorted_components = sorted(self.components)
        
        # Header
        lines.append("     " + "".join(f"{c[:3]:>4}" for c in sorted_components))
        lines.append("     " + "─" * (len(sorted_components) * 4))
        
        # Matrix
        for source in sorted_components:
            row = f"{source[:3]:>3} │"
            for target in sorted_components:
                has_rel = any(
                    r.source == source and r.target == target
                    for r in self.relationships
                )
                row += " ✓ " if has_rel else " · "
            lines.append(row)
        
        return "\n".join(lines)
    
    def generate_critical_path_analysis(self) -> str:
        """Analyze and show critical paths"""
        lines = [
            "CRITICAL PATH ANALYSIS",
            "═" * 60,
            ""
        ]
        
        # Find critical relationships
        critical = [r for r in self.relationships if r.critical]
        
        if critical:
            lines.append(f"Critical Components ({len(critical)} relationships):\n")
            for rel in critical:
                lines.append(f"  ⚠️  {rel.source} → {rel.target}")
                lines.append(f"      Type: {rel.type}")
        else:
            lines.append("No critical dependencies found.")
        
        return "\n".join(lines)
    
    def generate_layer_diagram(self, layers: Dict[str, List[str]]) -> str:
        """Generate layered architecture diagram"""
        lines = [
            "LAYERED ARCHITECTURE",
            "═" * 60,
            ""
        ]
        
        for layer_name, components in layers.items():
            lines.append(f"\n┌─ {layer_name.upper()} ─────────────────┐")
            for component in components:
                lines.append(f"│  • {component:<40} │")
            lines.append(f"└────────────────────────────────────┘")
        
        return "\n".join(lines)
    
    def generate_deployment_map(self, deployments: Dict[str, List[str]]) -> str:
        """Generate deployment architecture"""
        lines = [
            "DEPLOYMENT ARCHITECTURE",
            "═" * 60,
            ""
        ]
        
        for env_name, services in deployments.items():
            lines.append(f"\n🖥️  {env_name.upper()}")
            for service in services:
                lines.append(f"   ├─ {service}")
        
        return "\n".join(lines)
    
    def generate_integration_map(self, integrations: Dict[str, Dict[str, str]]) -> str:
        """Generate external integrations map"""
        lines = [
            "EXTERNAL INTEGRATIONS",
            "═" * 60,
            ""
        ]
        
        for service_name, details in integrations.items():
            lines.append(f"\n🔗 {service_name}")
            lines.append(f"   Type: {details.get('type', 'Unknown')}")
            lines.append(f"   Purpose: {details.get('purpose', 'Unknown')}")
            lines.append(f"   Critical: {'Yes' if details.get('critical') else 'No'}")
        
        return "\n".join(lines)


class ArchitectureDocumenter:
    """Document architecture decisions and patterns"""
    
    def __init__(self):
        """Initialize documenter"""
        self.patterns: Dict[str, str] = {}
        self.decisions: Dict[str, str] = {}
        self.rationales: Dict[str, str] = {}
    
    def add_pattern(self, name: str, description: str) -> None:
        """Add design pattern"""
        self.patterns[name] = description
    
    def add_decision(self, name: str, rationale: str) -> None:
        """Add architecture decision"""
        self.decisions[name] = rationale
    
    def add_rationale(self, component: str, why: str) -> None:
        """Add design rationale"""
        self.rationales[component] = why
    
    def generate_pattern_guide(self) -> str:
        """Generate design patterns guide"""
        lines = [
            "ARCHITECTURE PATTERNS USED",
            "═" * 60,
            ""
        ]
        
        for name, description in self.patterns.items():
            lines.append(f"\n📐 {name}")
            lines.append(f"   {description}")
        
        return "\n".join(lines)
    
    def generate_decision_guide(self) -> str:
        """Generate architecture decisions guide"""
        lines = [
            "KEY ARCHITECTURE DECISIONS",
            "═" * 60,
            ""
        ]
        
        for name, rationale in self.decisions.items():
            lines.append(f"\n✓ {name}")
            lines.append(f"   {rationale}")
        
        return "\n".join(lines)
    
    def generate_design_rationale(self) -> str:
        """Generate design rationale document"""
        lines = [
            "DESIGN RATIONALE",
            "═" * 60,
            ""
        ]
        
        for component, why in self.rationales.items():
            lines.append(f"\n{component}:")
            lines.append(f"  {why}")
        
        return "\n".join(lines)


class ArchitectureAuditor:
    """Audit architecture for issues"""
    
    def __init__(self, visualizer: ArchitectureVisualizer):
        """Initialize auditor"""
        self.visualizer = visualizer
        self.issues: List[str] = []
        self.warnings: List[str] = []
        self.info: List[str] = []
    
    def audit_circular_dependencies(self) -> None:
        """Check for circular dependencies"""
        # Build graph
        graph: Dict[str, Set[str]] = {}
        for rel in self.visualizer.relationships:
            if rel.source not in graph:
                graph[rel.source] = set()
            graph[rel.source].add(rel.target)
        
        # Check for cycles (simplified)
        for component in graph:
            if self._has_cycle(component, graph):
                self.warnings.append(
                    f"⚠️  Potential circular dependency detected at {component}"
                )
    
    def _has_cycle(self, node: str, graph: Dict[str, Set[str]], visited=None) -> bool:
        """Check if cycle exists from node"""
        if visited is None:
            visited = set()
        
        if node in visited:
            return True
        
        visited.add(node)
        for neighbor in graph.get(node, set()):
            if self._has_cycle(neighbor, graph, visited.copy()):
                return True
        
        return False
    
    def audit_single_points_of_failure(self) -> None:
        """Identify single points of failure"""
        # Count incoming dependencies
        in_degree: Dict[str, int] = {}
        for rel in self.visualizer.relationships:
            in_degree[rel.target] = in_degree.get(rel.target, 0) + 1
        
        # Find components with high dependence
        for component, count in in_degree.items():
            if count > 5 and count < 10:
                self.warnings.append(
                    f"⚠️  {component} has {count} critical dependencies"
                )
            elif count >= 10:
                self.issues.append(
                    f"❌ {component} is a critical bottleneck ({count} dependencies)"
                )
    
    def audit_external_dependencies(self) -> None:
        """Check external dependency usage"""
        self.info.append("✓ External dependency audit needed - review vendor lock-in")
    
    def generate_audit_report(self) -> str:
        """Generate full audit report"""
        self.audit_circular_dependencies()
        self.audit_single_points_of_failure()
        self.audit_external_dependencies()
        
        lines = [
            "ARCHITECTURE AUDIT REPORT",
            "═" * 60,
            ""
        ]
        
        if self.issues:
            lines.append(f"❌ CRITICAL ISSUES ({len(self.issues)}):")
            for issue in self.issues:
                lines.append(f"   {issue}")
            lines.append("")
        
        if self.warnings:
            lines.append(f"⚠️  WARNINGS ({len(self.warnings)}):")
            for warning in self.warnings:
                lines.append(f"   {warning}")
            lines.append("")
        
        if self.info:
            lines.append(f"ℹ️  INFO ({len(self.info)}):")
            for info in self.info:
                lines.append(f"   {info}")
        
        return "\n".join(lines)


if __name__ == "__main__":
    # Example usage
    viz = ArchitectureVisualizer()
    
    # Add relationships
    viz.add_relationship(ComponentRelationship(
        source="API", target="ServiceLayer", type="calls", critical=True
    ))
    viz.add_relationship(ComponentRelationship(
        source="ServiceLayer", target="Database", type="writes", critical=True
    ))
    viz.add_relationship(ComponentRelationship(
        source="Cache", target="Database", type="reads", critical=False
    ))
    
    # Add data flows
    viz.add_data_flow(DataFlowPath(
        name="Request Processing",
        description="HTTP request flows through API to database",
        steps=[("Client", "API"), ("API", "Service"), ("Service", "Database")],
        volume_description="High",
        latency_ms=500
    ))
    
    # Generate output
    print(viz.generate_text_diagram())
    print("\n")
    print(viz.generate_data_flow_diagram())
    print("\n")
    print(viz.generate_dependency_matrix())
    
    # Audit
    auditor = ArchitectureAuditor(viz)
    print("\n")
    print(auditor.generate_audit_report())
