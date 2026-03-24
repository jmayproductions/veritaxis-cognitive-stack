"""
Extension Points Registry

Official safe places to extend the system:
- Plugin architecture points
- Hook interfaces
- Integration boundaries
- Customization mechanisms
"""

from dataclasses import dataclass, field
from typing import List, Optional, Callable, Any
from enum import Enum
from abc import ABC, abstractmethod


class ExtensionType(Enum):
    """Type of extension point"""
    PLUGIN = "plugin"
    MIDDLEWARE = "middleware"
    HOOK = "hook"
    ADAPTER = "adapter"
    STRATEGY = "strategy"
    DECORATOR = "decorator"
    INTERCEPTOR = "interceptor"


class Difficulty(Enum):
    """Implementation difficulty"""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


@dataclass
class ExtensionPointSpec:
    """Specification for extension point"""
    name: str
    type: ExtensionType
    description: str
    location: str  # Module path or class name
    interface: str  # What to implement
    difficulty: Difficulty
    
    # Details
    input_parameters: List[str] = field(default_factory=list)
    output_type: str = "Any"
    error_handling: str = "Exception"
    
    # Examples
    example_code: Optional[str] = None
    real_world_examples: List[str] = field(default_factory=list)
    
    # Testing
    testing_required: bool = True
    test_template: Optional[str] = None
    
    # Documentation
    documentation_link: Optional[str] = None
    related_points: List[str] = field(default_factory=list)


class ExtensionRegistry:
    """Registry of all extension points"""
    
    def __init__(self):
        """Initialize registry"""
        self.points: dict[str, ExtensionPointSpec] = {}
        self.categories: dict[str, List[str]] = {}
    
    def register_point(self, spec: ExtensionPointSpec) -> None:
        """Register extension point"""
        self.points[spec.name] = spec
        
        # Add to categories
        category = spec.type.value
        if category not in self.categories:
            self.categories[category] = []
        self.categories[category].append(spec.name)
    
    def get_point(self, name: str) -> Optional[ExtensionPointSpec]:
        """Get extension point specification"""
        return self.points.get(name)
    
    def get_by_type(self, ext_type: ExtensionType) -> List[ExtensionPointSpec]:
        """Get all points of a type"""
        return [p for p in self.points.values() if p.type == ext_type]
    
    def get_by_difficulty(self, difficulty: Difficulty) -> List[ExtensionPointSpec]:
        """Get points by difficulty"""
        return [p for p in self.points.values() if p.difficulty == difficulty]
    
    def get_beginner_points(self) -> List[ExtensionPointSpec]:
        """Get extension points for beginners"""
        return self.get_by_difficulty(Difficulty.EASY)
    
    def generate_registry_guide(self) -> str:
        """Generate extension registry guide"""
        lines = [
            "EXTENSION POINTS REGISTRY",
            "═" * 70,
            ""
        ]
        
        # Group by type
        for ext_type in ExtensionType:
            points = self.get_by_type(ext_type)
            if points:
                lines.append(f"\n📌 {ext_type.value.upper()} EXTENSIONS ({len(points)}):\n")
                for point in points:
                    lines.append(f"  • {point.name}")
                    lines.append(f"    Type: {point.type.value}")
                    lines.append(f"    Difficulty: {point.difficulty.value}")
                    lines.append(f"    Location: {point.location}")
                    lines.append("")
        
        return "\n".join(lines)
    
    def generate_beginner_guide(self) -> str:
        """Generate beginner-friendly guide"""
        lines = [
            "EXTENSION POINTS FOR BEGINNERS",
            "═" * 70,
            ""
        ]
        
        easy_points = self.get_beginner_points()
        
        if easy_points:
            for point in easy_points:
                lines.append(f"\n✓ {point.name} (EASY)")
                lines.append(f"  {point.description}")
                lines.append(f"  Location: {point.location}")
                lines.append(f"  Interface: {point.interface}")
        
        return "\n".join(lines)
    
    def generate_detailed_guide(self, point_name: str) -> str:
        """Generate detailed guide for extension point"""
        point = self.get_point(point_name)
        if not point:
            return f"Extension point '{point_name}' not found"
        
        lines = [
            f"EXTENSION POINT: {point.name}",
            "═" * 70,
            ""
        ]
        
        lines.append("OVERVIEW:")
        lines.append(f"  Type: {point.type.value}")
        lines.append(f"  Difficulty: {point.difficulty.value}")
        lines.append(f"  {point.description}")
        lines.append("")
        
        lines.append("LOCATION:")
        lines.append(f"  Module: {point.location}")
        lines.append(f"  Interface: {point.interface}")
        lines.append("")
        
        lines.append("IMPLEMENTATION:")
        lines.append(f"  Input: {', '.join(point.input_parameters) if point.input_parameters else 'None'}")
        lines.append(f"  Output: {point.output_type}")
        lines.append(f"  Error Handling: {point.error_handling}")
        lines.append("")
        
        if point.example_code:
            lines.append("EXAMPLE CODE:")
            lines.append(point.example_code)
            lines.append("")
        
        if point.real_world_examples:
            lines.append("REAL-WORLD EXAMPLES:")
            for example in point.real_world_examples:
                lines.append(f"  • {example}")
            lines.append("")
        
        if point.related_points:
            lines.append("RELATED EXTENSION POINTS:")
            for related in point.related_points:
                lines.append(f"  • {related}")
            lines.append("")
        
        if point.testing_required:
            lines.append("TESTING REQUIREMENTS:")
            lines.append("  • Unit tests required")
            if point.test_template:
                lines.append(f"  • Use template: {point.test_template}")
        
        return "\n".join(lines)


class PluginInterface(ABC):
    """Base interface for plugins"""
    
    @abstractmethod
    def initialize(self, config: dict) -> None:
        """Initialize plugin"""
        pass
    
    @abstractmethod
    def execute(self, data: Any) -> Any:
        """Execute plugin logic"""
        pass
    
    @abstractmethod
    def shutdown(self) -> None:
        """Cleanup plugin"""
        pass


class HookRegistry:
    """Registry for hook points"""
    
    def __init__(self):
        """Initialize hook registry"""
        self.hooks: dict[str, List[Callable]] = {}
    
    def register_hook(self, hook_name: str, callback: Callable) -> None:
        """Register a hook callback"""
        if hook_name not in self.hooks:
            self.hooks[hook_name] = []
        self.hooks[hook_name].append(callback)
    
    def execute_hook(self, hook_name: str, *args, **kwargs) -> List[Any]:
        """Execute all callbacks for a hook"""
        results = []
        if hook_name in self.hooks:
            for callback in self.hooks[hook_name]:
                try:
                    result = callback(*args, **kwargs)
                    results.append(result)
                except Exception as e:
                    print(f"Error in hook {hook_name}: {e}")
        return results
    
    def list_hooks(self) -> dict[str, int]:
        """List all hooks and callback counts"""
        return {
            hook_name: len(callbacks)
            for hook_name, callbacks in self.hooks.items()
        }


class MiddlewareChain:
    """Chain of responsibility for middleware"""
    
    def __init__(self):
        """Initialize middleware chain"""
        self.middlewares: List[Callable] = []
    
    def use(self, middleware: Callable) -> None:
        """Add middleware to chain"""
        self.middlewares.append(middleware)
    
    def execute(self, data: Any) -> Any:
        """Execute middleware chain"""
        result = data
        for middleware in self.middlewares:
            result = middleware(result)
        return result
    
    def list_middlewares(self) -> List[str]:
        """List active middlewares"""
        return [m.__name__ for m in self.middlewares]


# Create registry for Living System Documentation
def create_living_docs_extensions() -> ExtensionRegistry:
    """Create extension registry for Living Docs"""
    registry = ExtensionRegistry()
    
    # Extension Point 1: Custom Analyzer
    registry.register_point(ExtensionPointSpec(
        name="Custom Schema Analyzer",
        type=ExtensionType.PLUGIN,
        description="Implement custom schema analysis logic",
        location="living_docs.schema_analyzer",
        interface="BaseAnalyzer",
        difficulty=Difficulty.MEDIUM,
        input_parameters=["schema", "config"],
        output_type="AnalysisResult",
        example_code="""
class CustomAnalyzer(BaseAnalyzer):
    def analyze(self, schema):
        # Your analysis logic
        return result
""",
        real_world_examples=[
            "Protocol buffer schema analyzer",
            "GraphQL schema analyzer",
            "OpenAPI analyzer",
        ],
        related_points=["Custom Exporter"],
    ))
    
    # Extension Point 2: Custom Exporter
    registry.register_point(ExtensionPointSpec(
        name="Custom Exporter",
        type=ExtensionType.ADAPTER,
        description="Export documentation to custom format",
        location="living_docs.exporters",
        interface="BaseExporter",
        difficulty=Difficulty.EASY,
        input_parameters=["documentation", "config"],
        output_type="ExportResult",
        real_world_examples=[
            "Confluence exporter",
            "Slack message exporter",
            "Email report exporter",
        ],
        related_points=["Custom Schema Analyzer"],
    ))
    
    # Extension Point 3: Processing Hook
    registry.register_point(ExtensionPointSpec(
        name="Pre-Processing Hook",
        type=ExtensionType.HOOK,
        description="Hook to preprocess data before analysis",
        location="living_docs.core.hooks",
        interface="pre_process_data",
        difficulty=Difficulty.EASY,
        input_parameters=["raw_data"],
        output_type="ProcessedData",
        real_world_examples=[
            "Data validation hook",
            "Format conversion hook",
        ],
    ))
    
    # Extension Point 4: Middleware
    registry.register_point(ExtensionPointSpec(
        name="Request Middleware",
        type=ExtensionType.MIDDLEWARE,
        description="Middleware for processing requests/responses",
        location="living_docs.cli_advanced",
        interface="MiddlewareInterface",
        difficulty=Difficulty.MEDIUM,
        real_world_examples=[
            "Authentication middleware",
            "Logging middleware",
            "Rate limiting middleware",
        ],
    ))
    
    # Extension Point 5: Custom Storage
    registry.register_point(ExtensionPointSpec(
        name="Custom Storage Backend",
        type=ExtensionType.STRATEGY,
        description="Implement custom storage mechanism",
        location="living_docs.storage",
        interface="StorageStrategy",
        difficulty=Difficulty.HARD,
        real_world_examples=[
            "Database backend",
            "Cloud storage (S3)",
            "Git-based storage",
        ],
    ))
    
    return registry


if __name__ == "__main__":
    registry = create_living_docs_extensions()
    
    print(registry.generate_registry_guide())
    print("\n\n")
    print(registry.generate_beginner_guide())
    print("\n\n")
    print(registry.generate_detailed_guide("Custom Exporter"))
