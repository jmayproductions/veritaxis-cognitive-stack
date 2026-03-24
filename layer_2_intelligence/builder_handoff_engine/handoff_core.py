"""
Builder Handoff Pack Framework

Perfect for agencies & consultants handing off projects:
- Complete architecture documentation
- Risk inventory & mitigation
- Safe extension points
- Protected system boundaries
- Knowledge transfer package

Enables smooth handoffs with confidence.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Optional, Set, Any
from enum import Enum
import json
from pathlib import Path


class ComponentType(Enum):
    """Types of system components"""
    CORE_ENGINE = "core_engine"
    INTEGRATION = "integration"
    API = "api"
    DATABASE = "database"
    SERVICE = "service"
    UTILITY = "utility"
    CONFIG = "config"


class RiskLevel(Enum):
    """Risk severity levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    MINIMAL = "minimal"


class SafetyLevel(Enum):
    """Safety classification for modifications"""
    SAFE = "safe"  # OK to modify
    CAUTION = "caution"  # Requires testing
    DANGER = "danger"  # Complex, risky changes
    LOCKED = "locked"  # Do not modify without expert review


@dataclass
class Dependency:
    """System dependency"""
    name: str
    version: str
    purpose: str
    critical: bool = False
    vendor: Optional[str] = None


@dataclass
class Component:
    """System component"""
    name: str
    type: ComponentType
    description: str
    file_path: str
    dependencies: List[Dependency] = field(default_factory=list)
    lines_of_code: int = 0
    last_modified: datetime = field(default_factory=datetime.now)
    owner: Optional[str] = None
    status: str = "stable"


@dataclass
class ArchitectureLayer:
    """Architecture layer in system"""
    name: str
    description: str
    components: List[Component] = field(default_factory=list)
    interfaces: List[str] = field(default_factory=list)
    data_flow: str = ""


@dataclass
class RiskItem:
    """Identified risk in system"""
    id: str
    title: str
    description: str
    level: RiskLevel
    area: str
    likelihood_percent: int  # 0-100
    impact_severity: str
    mitigation: str
    owner: Optional[str] = None
    tracked_since: datetime = field(default_factory=datetime.now)
    status: str = "active"


@dataclass
class ExtensionPoint:
    """Safe place to extend system"""
    name: str
    description: str
    location: str  # File path or module
    interface: str  # What to implement
    examples: List[str] = field(default_factory=list)
    difficulty: str = "medium"  # easy, medium, hard
    testing_required: bool = True


@dataclass
class SafetyBoundary:
    """System boundary - do not cross"""
    name: str
    description: str
    affected_components: List[str]
    reason: str  # Why this boundary exists
    violation_impact: str
    safety_level: SafetyLevel
    override_requires: str = "CTO approval + code review"


@dataclass
class ArchitectureMap:
    """Complete architecture documentation"""
    system_name: str
    version: str
    created_date: datetime
    framework_owner: str
    
    # Structure
    layers: List[ArchitectureLayer] = field(default_factory=list)
    components: List[Component] = field(default_factory=list)
    dependencies: List[Dependency] = field(default_factory=list)
    
    # Guardrails
    risks: List[RiskItem] = field(default_factory=list)
    extension_points: List[ExtensionPoint] = field(default_factory=list)
    safety_boundaries: List[SafetyBoundary] = field(default_factory=list)
    
    # Metadata
    total_lines_of_code: int = 0
    complexity_score: float = 0.0  # 1-10
    maintainability_index: float = 0.0  # 1-100
    documentation_completeness: float = 0.0  # 0-100


class ArchitectureBuilder:
    """Build architecture maps"""
    
    def __init__(self, system_name: str, version: str, owner: str):
        """Initialize builder"""
        self.map = ArchitectureMap(
            system_name=system_name,
            version=version,
            created_date=datetime.now(),
            framework_owner=owner
        )
    
    def add_layer(self, name: str, description: str) -> ArchitectureLayer:
        """Add architecture layer"""
        layer = ArchitectureLayer(
            name=name,
            description=description
        )
        self.map.layers.append(layer)
        return layer
    
    def add_component(self, component: Component) -> None:
        """Add system component"""
        self.map.components.append(component)
    
    def add_dependency(self, dep: Dependency) -> None:
        """Add external dependency"""
        self.map.dependencies.append(dep)
    
    def add_risk(self, risk: RiskItem) -> None:
        """Add identified risk"""
        self.map.risks.append(risk)
    
    def add_extension_point(self, point: ExtensionPoint) -> None:
        """Add safe extension point"""
        self.map.extension_points.append(point)
    
    def add_safety_boundary(self, boundary: SafetyBoundary) -> None:
        """Add safety boundary"""
        self.map.safety_boundaries.append(boundary)
    
    def calculate_metrics(self) -> None:
        """Calculate system metrics"""
        # Calculate total LOC
        self.map.total_lines_of_code = sum(
            c.lines_of_code for c in self.map.components
        )
        
        # Calculate complexity (simplified)
        if self.map.components:
            avg_deps = sum(
                len(c.dependencies) for c in self.map.components
            ) / len(self.map.components)
            self.map.complexity_score = min(10.0, avg_deps + 2)
        
        # Calculate maintainability
        if self.map.total_lines_of_code > 0:
            lines = self.map.total_lines_of_code
            if lines < 1000:
                self.map.maintainability_index = 90.0
            elif lines < 5000:
                self.map.maintainability_index = 75.0
            elif lines < 10000:
                self.map.maintainability_index = 60.0
            else:
                self.map.maintainability_index = 40.0
    
    def build(self) -> ArchitectureMap:
        """Build and return map"""
        self.calculate_metrics()
        return self.map


class HandoffPackage:
    """Complete handoff package for agencies/consultants"""
    
    def __init__(self, architecture_map: ArchitectureMap):
        """Initialize with architecture"""
        self.map = architecture_map
        self.created_at = datetime.now()
    
    def get_architecture_summary(self) -> str:
        """Get architecture overview"""
        lines = [
            f"=== {self.map.system_name} v{self.map.version} ===",
            f"Created: {self.map.created_date.strftime('%Y-%m-%d')}",
            f"Owner: {self.map.framework_owner}",
            "",
            "ARCHITECTURE LAYERS:",
        ]
        
        for layer in self.map.layers:
            lines.append(f"  • {layer.name}: {layer.description}")
            lines.append(f"    Components: {len(layer.components)}")
        
        return "\n".join(lines)
    
    def get_components_map(self) -> str:
        """Get component inventory"""
        lines = [
            "SYSTEM COMPONENTS:",
            "─" * 60,
        ]
        
        for component in self.map.components:
            lines.append(f"\n📦 {component.name}")
            lines.append(f"   Type: {component.type.value}")
            lines.append(f"   Path: {component.file_path}")
            lines.append(f"   LOC: {component.lines_of_code}")
            lines.append(f"   Status: {component.status}")
            if component.dependencies:
                lines.append(f"   Dependencies: {len(component.dependencies)}")
        
        return "\n".join(lines)
    
    def get_risk_inventory(self) -> str:
        """Get risk summary"""
        lines = [
            "RISK INVENTORY:",
            "─" * 60,
        ]
        
        # Group by level
        by_level = {}
        for risk in self.map.risks:
            level = risk.level.value
            if level not in by_level:
                by_level[level] = []
            by_level[level].append(risk)
        
        for level in ["critical", "high", "medium", "low", "minimal"]:
            if level in by_level:
                lines.append(f"\n⚠️  {level.upper()} ({len(by_level[level])})")
                for risk in by_level[level]:
                    lines.append(f"   • {risk.title} ({risk.id})")
                    lines.append(f"     {risk.description}")
                    lines.append(f"     Mitigation: {risk.mitigation}")
        
        return "\n".join(lines)
    
    def get_extension_guide(self) -> str:
        """Get extension points guide"""
        lines = [
            "SAFE EXTENSION POINTS:",
            "─" * 60,
        ]
        
        for point in self.map.extension_points:
            lines.append(f"\n✓ {point.name}")
            lines.append(f"   Location: {point.location}")
            lines.append(f"   Interface: {point.interface}")
            lines.append(f"   Difficulty: {point.difficulty}")
            lines.append(f"   Testing: {'Yes' if point.testing_required else 'No'}")
            if point.examples:
                lines.append(f"   Examples: {', '.join(point.examples)}")
        
        return "\n".join(lines)
    
    def get_safety_guardrails(self) -> str:
        """Get do-not-touch boundaries"""
        lines = [
            "⛔ DO NOT MODIFY WITHOUT APPROVAL:",
            "─" * 60,
        ]
        
        locked = [b for b in self.map.safety_boundaries if b.safety_level == SafetyLevel.LOCKED]
        
        for boundary in locked:
            lines.append(f"\n🔒 {boundary.name}")
            lines.append(f"   Reason: {boundary.reason}")
            lines.append(f"   Impact if modified: {boundary.violation_impact}")
            lines.append(f"   Override requires: {boundary.override_requires}")
            lines.append(f"   Affects: {', '.join(boundary.affected_components)}")
        
        return "\n".join(lines)
    
    def generate_full_report(self) -> str:
        """Generate complete handoff report"""
        sections = [
            "╔════════════════════════════════════════════════════════╗",
            "║      BUILDER HANDOFF PACKAGE - COMPLETE REPORT         ║",
            "╚════════════════════════════════════════════════════════╝",
            "",
            self.get_architecture_summary(),
            "",
            self.get_components_map(),
            "",
            self.get_extension_guide(),
            "",
            self.get_risk_inventory(),
            "",
            self.get_safety_guardrails(),
            "",
            "╔════════════════════════════════════════════════════════╗",
            "║                    METRICS                             ║",
            "╚════════════════════════════════════════════════════════╝",
            f"Total Components: {len(self.map.components)}",
            f"Total Lines of Code: {self.map.total_lines_of_code:,}",
            f"Complexity Score: {self.map.complexity_score:.1f}/10",
            f"Maintainability Index: {self.map.maintainability_index:.0f}/100",
            f"Identified Risks: {len(self.map.risks)}",
            f"Extension Points: {len(self.map.extension_points)}",
            f"Safety Boundaries: {len(self.map.safety_boundaries)}",
        ]
        
        return "\n".join(sections)
    
    def export_to_json(self, filepath: Path) -> None:
        """Export handoff package as JSON"""
        data = {
            "system": self.map.system_name,
            "version": self.map.version,
            "owner": self.map.framework_owner,
            "created": self.map.created_date.isoformat(),
            "components": [
                {
                    "name": c.name,
                    "type": c.type.value,
                    "path": c.file_path,
                    "loc": c.lines_of_code,
                    "status": c.status
                }
                for c in self.map.components
            ],
            "risks": [
                {
                    "id": r.id,
                    "title": r.title,
                    "level": r.level.value,
                    "mitigation": r.mitigation
                }
                for r in self.map.risks
            ],
            "extension_points": len(self.map.extension_points),
            "safety_boundaries": len(self.map.safety_boundaries),
        }
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    
    def print_summary(self) -> None:
        """Print handoff summary"""
        print(self.generate_full_report())


# Quick handoff checklist
class HandoffChecklist:
    """Handoff verification checklist"""
    
    HANDOFF_ITEMS = [
        "Architecture map created and reviewed",
        "All components documented",
        "Dependencies inventory complete",
        "Risks identified and mitigation planned",
        "Extension points marked and documented",
        "Safety boundaries clearly defined",
        "Do-not-modify list approved",
        "Code comments updated",
        "Runbooks created",
        "Contact list prepared",
        "Access credentials transferred",
        "Testing procedures documented",
        "Deployment procedures documented",
        "Monitoring setup confirmed",
        "Escalation procedures defined",
        "Knowledge transfer sessions completed",
        "Video walkthroughs recorded",
        "Written documentation approved",
        "Source code well-commented",
        "Handoff sign-off obtained",
    ]
    
    @classmethod
    def print_checklist(cls) -> str:
        """Print handoff checklist"""
        lines = [
            "AGENCY/CONSULTANT HANDOFF CHECKLIST",
            "═" * 50,
            ""
        ]
        
        for i, item in enumerate(cls.HANDOFF_ITEMS, 1):
            lines.append(f"[ ] {i:2d}. {item}")
        
        lines.extend([
            "",
            "═" * 50,
            "Sign-off:",
            "  Developer: ____________  Date: _______",
            "  Agency:    ____________  Date: _______",
            "  Client:    ____________  Date: _______",
        ])
        
        return "\n".join(lines)


if __name__ == "__main__":
    # Example usage
    builder = ArchitectureBuilder("Sample API Service", "1.0.0", "Original Developer")
    
    # Add layers
    api_layer = builder.add_layer("API Layer", "REST API endpoints")
    service_layer = builder.add_layer("Service Layer", "Business logic")
    data_layer = builder.add_layer("Data Layer", "Database & persistence")
    
    # Add components
    builder.add_component(Component(
        name="APIRouter",
        type=ComponentType.API,
        description="Main API router",
        file_path="src/api/router.py",
        lines_of_code=450
    ))
    
    # Add risks
    builder.add_risk(RiskItem(
        id="RISK-001",
        title="Database connection pooling",
        description="Current implementation lacks proper connection pooling",
        level=RiskLevel.HIGH,
        area="data_layer",
        likelihood_percent=75,
        impact_severity="High - system slowdown under load",
        mitigation="Implement SQLAlchemy connection pool, add monitoring"
    ))
    
    # Add extension point
    builder.add_extension_point(ExtensionPoint(
        name="Custom Middleware",
        description="Add custom request/response middleware",
        location="src/middleware/",
        interface="BaseMiddleware",
        difficulty="easy"
    ))
    
    # Add safety boundary
    builder.add_safety_boundary(SafetyBoundary(
        name="Core Database Schema",
        description="Do not modify without migration plan",
        affected_components=["DatabaseLayer", "ORM"],
        reason="Data integrity - production data at risk",
        violation_impact="Data loss, system downtime, migration issues",
        safety_level=SafetyLevel.LOCKED
    ))
    
    # Generate handoff
    handoff = HandoffPackage(builder.build())
    handoff.print_summary()
    
    print("\n\n")
    print(HandoffChecklist.print_checklist())
