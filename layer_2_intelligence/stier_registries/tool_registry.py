"""
Tool Registry - Centralized Tool Catalog
=========================================

Programmatic registry for tool definitions, schemas, and execution policies.

Features:
- Load from tool_registry.yaml
- Runtime tool registration
- Category-based discovery
- Parameter validation schemas
- Execution policies
- Safety and sandbox configuration

Usage:
    from S_TIER_LLM_CORE.registries import ToolRegistry, get_tool_registry
    
    # Get singleton registry
    registry = get_tool_registry()
    
    # Find tools by category
    web_tools = registry.find_by_category("web")
    
    # Get tool definition
    tool = registry.get_tool("calculator")
    
    # Validate parameters
    is_valid = registry.validate_parameters("calculator", {"expression": "2+2"})
"""

from typing import Dict, List, Any, Optional, Set, Callable
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
import yaml
import logging

from S_TIER_LLM_CORE.registries.base import Registry

logger = logging.getLogger(__name__)


class ToolCategory(Enum):
    """Tool categories"""
    CORE = "core"              # Essential tools
    FILESYSTEM = "filesystem"  # File operations
    WEB = "web"               # Web/network
    CODE = "code"             # Code execution
    SYSTEM = "system"         # System operations
    EXTERNAL = "external"     # External services


class RiskLevel(Enum):
    """Tool risk level"""
    LOW = "low"          # Safe operations
    MEDIUM = "medium"    # Moderate risk
    HIGH = "high"       # Requires caution
    CRITICAL = "critical"  # Dangerous operations


@dataclass
class ParameterSchema:
    """Tool parameter definition"""
    name: str
    type: str  # string, integer, boolean, number, array, object
    description: str
    required: bool = False
    default: Any = None
    enum: Optional[List[Any]] = None
    minimum: Optional[float] = None
    maximum: Optional[float] = None
    items: Optional[Dict[str, Any]] = None  # For array types
    properties: Optional[Dict[str, Any]] = None  # For object types


@dataclass
class ReturnSchema:
    """Tool return value definition"""
    type: str
    description: str
    properties: Optional[Dict[str, Any]] = None  # For object types
    items: Optional[Dict[str, Any]] = None  # For array types


@dataclass
class ToolExample:
    """Tool usage example"""
    input: Dict[str, Any]
    output: Any
    description: Optional[str] = None


@dataclass
class ToolConstraints:
    """Tool execution constraints"""
    max_file_size_mb: Optional[int] = None
    timeout_seconds: Optional[int] = None
    max_size_mb: Optional[int] = None


@dataclass
class ToolInfo:
    """Comprehensive tool information"""
    tool_id: str
    category: ToolCategory
    description: str
    handler: str  # Module path to handler function
    parameters: Dict[str, ParameterSchema]
    returns: ReturnSchema
    examples: List[ToolExample] = field(default_factory=list)
    constraints: Optional[ToolConstraints] = None
    requires_confirmation: bool = False
    sandbox: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def validate_parameters(self, params: Dict[str, Any]) -> tuple[bool, List[str]]:
        """
        Validate parameters against schema.
        
        Returns:
            (is_valid, error_messages)
        """
        errors = []
        
        # Check required parameters
        for param_name, param_schema in self.parameters.items():
            if param_schema.required and param_name not in params:
                errors.append(f"Missing required parameter: {param_name}")
        
        # Validate provided parameters
        for param_name, param_value in params.items():
            if param_name not in self.parameters:
                errors.append(f"Unknown parameter: {param_name}")
                continue
            
            param_schema = self.parameters[param_name]
            
            # Type validation (basic)
            if param_schema.type == "string" and not isinstance(param_value, str):
                errors.append(f"Parameter {param_name} must be string")
            elif param_schema.type == "integer" and not isinstance(param_value, int):
                errors.append(f"Parameter {param_name} must be integer")
            elif param_schema.type == "boolean" and not isinstance(param_value, bool):
                errors.append(f"Parameter {param_name} must be boolean")
            elif param_schema.type == "number" and not isinstance(param_value, (int, float)):
                errors.append(f"Parameter {param_name} must be number")
            
            # Enum validation
            if param_schema.enum and param_value not in param_schema.enum:
                errors.append(f"Parameter {param_name} must be one of {param_schema.enum}")
            
            # Range validation
            if param_schema.minimum is not None and param_value < param_schema.minimum:
                errors.append(f"Parameter {param_name} must be >= {param_schema.minimum}")
            if param_schema.maximum is not None and param_value > param_schema.maximum:
                errors.append(f"Parameter {param_name} must be <= {param_schema.maximum}")
        
        return len(errors) == 0, errors
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "tool_id": self.tool_id,
            "category": self.category.value,
            "description": self.description,
            "handler": self.handler,
            "parameters": {
                name: {
                    "type": schema.type,
                    "description": schema.description,
                    "required": schema.required,
                    "default": schema.default,
                    "enum": schema.enum
                }
                for name, schema in self.parameters.items()
            },
            "returns": {
                "type": self.returns.type,
                "description": self.returns.description
            },
            "requires_confirmation": self.requires_confirmation,
            "sandbox": self.sandbox
        }


@dataclass
class CategoryInfo:
    """Tool category definition"""
    category_id: str
    description: str
    risk_level: RiskLevel


@dataclass
class ExecutionPolicies:
    """Tool execution policies"""
    default_timeout: int = 30
    max_concurrent: int = 5
    retry_on_failure: bool = True
    max_retries: int = 3


@dataclass
class ConfirmationPolicies:
    """Tool confirmation policies"""
    require_for_categories: List[str] = field(default_factory=list)
    require_for_risk_levels: List[str] = field(default_factory=list)
    skip_for_trusted_agents: bool = False


@dataclass
class SandboxPolicies:
    """Tool sandbox policies"""
    enabled: bool = True
    network_access: str = "restricted"  # full, restricted, none
    filesystem_access: str = "restricted"
    memory_limit_mb: int = 512
    cpu_limit_percent: int = 50


@dataclass
class AuditPolicies:
    """Tool audit policies"""
    log_all_executions: bool = True
    log_parameters: bool = True
    log_results: bool = True
    redact_sensitive: bool = True


@dataclass
class ToolPolicies:
    """Complete tool policy configuration"""
    execution: ExecutionPolicies
    confirmation: ConfirmationPolicies
    sandbox: SandboxPolicies
    audit: AuditPolicies


class ToolRegistry:
    """
    Centralized registry of all available tools.
    
    Provides:
    - Tool discovery and search
    - Category-based filtering
    - Parameter validation
    - Policy management
    - Safety controls
    """
    
    def __init__(self, yaml_path: Optional[Path] = None):
        """
        Initialize tool registry.
        
        Args:
            yaml_path: Optional path to tool_registry.yaml (auto-detected if None)
        """
        self._tools: Registry[ToolInfo] = Registry(
            name="tools",
            factory=self._tool_from_dict
        )
        self._categories: Dict[str, CategoryInfo] = {}
        self._policies: Optional[ToolPolicies] = None
        
        # Load from YAML
        if yaml_path is None:
            yaml_path = Path(__file__).parent / "tool_registry.yaml"
        
        if yaml_path.exists():
            self.load_from_yaml(yaml_path)
        else:
            logger.warning(f"Tool registry YAML not found: {yaml_path}")
    
    def _tool_from_dict(self, data: Dict[str, Any]) -> ToolInfo:
        """Factory function to create ToolInfo from dict/YAML"""
        # Parse category
        category_str = data.get("category", "core")
        try:
            category = ToolCategory(category_str)
        except ValueError:
            category = ToolCategory.CORE
            logger.warning(f"Unknown category '{category_str}', using CORE")
        
        # Parse parameters
        parameters = {}
        params_data = data.get("parameters", {})
        for param_name, param_def in params_data.items():
            parameters[param_name] = ParameterSchema(
                name=param_name,
                type=param_def.get("type", "string"),
                description=param_def.get("description", ""),
                required=param_def.get("required", False),
                default=param_def.get("default"),
                enum=param_def.get("enum"),
                minimum=param_def.get("minimum"),
                maximum=param_def.get("maximum"),
                items=param_def.get("items"),
                properties=param_def.get("properties")
            )
        
        # Parse returns
        returns_data = data.get("returns", {})
        returns = ReturnSchema(
            type=returns_data.get("type", "string"),
            description=returns_data.get("description", ""),
            properties=returns_data.get("properties"),
            items=returns_data.get("items")
        )
        
        # Parse examples
        examples = []
        for example_data in data.get("examples", []):
            examples.append(ToolExample(
                input=example_data.get("input", {}),
                output=example_data.get("output"),
                description=example_data.get("description")
            ))
        
        # Parse constraints
        constraints_data = data.get("constraints", {})
        constraints = None
        if constraints_data:
            constraints = ToolConstraints(
                max_file_size_mb=constraints_data.get("max_file_size_mb"),
                timeout_seconds=constraints_data.get("timeout_seconds"),
                max_size_mb=constraints_data.get("max_size_mb")
            )
        
        return ToolInfo(
            tool_id=data.get("name", data.get("tool_id", "unknown")),
            category=category,
            description=data.get("description", ""),
            handler=data.get("handler", ""),
            parameters=parameters,
            returns=returns,
            examples=examples,
            constraints=constraints,
            requires_confirmation=data.get("requires_confirmation", False),
            sandbox=data.get("sandbox", False),
            metadata=data.get("metadata", {})
        )
    
    def load_from_yaml(self, yaml_path: Path) -> int:
        """Load tools, categories, policies from YAML file"""
        with open(yaml_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        
        loaded = 0
        
        # Load categories
        categories = data.get("categories", {})
        for category_id, category_data in categories.items():
            risk_str = category_data.get("risk_level", "low")
            try:
                risk = RiskLevel(risk_str)
            except ValueError:
                risk = RiskLevel.LOW
            
            self._categories[category_id] = CategoryInfo(
                category_id=category_id,
                description=category_data.get("description", ""),
                risk_level=risk
            )
        
        # Load tools
        tools = data.get("tools", {})
        for tool_id, tool_data in tools.items():
            tool_data["name"] = tool_id  # Ensure tool_id is set
            try:
                tool_info = self._tool_from_dict(tool_data)
                # Tag with category
                tags = [tool_info.category.value]
                self._tools.register(tool_id, tool_info, overwrite=True, tags=tags)
                loaded += 1
            except Exception as e:
                logger.error(f"Failed to load tool '{tool_id}': {e}")
        
        # Load policies
        policies_data = data.get("policies", {})
        if policies_data:
            execution_data = policies_data.get("execution", {})
            confirmation_data = policies_data.get("confirmation", {})
            sandbox_data = policies_data.get("sandbox", {})
            audit_data = policies_data.get("audit", {})
            
            self._policies = ToolPolicies(
                execution=ExecutionPolicies(
                    default_timeout=execution_data.get("default_timeout", 30),
                    max_concurrent=execution_data.get("max_concurrent", 5),
                    retry_on_failure=execution_data.get("retry_on_failure", True),
                    max_retries=execution_data.get("max_retries", 3)
                ),
                confirmation=ConfirmationPolicies(
                    require_for_categories=confirmation_data.get("require_for_categories", []),
                    require_for_risk_levels=confirmation_data.get("require_for_risk_levels", []),
                    skip_for_trusted_agents=confirmation_data.get("skip_for_trusted_agents", False)
                ),
                sandbox=SandboxPolicies(
                    enabled=sandbox_data.get("enabled", True),
                    network_access=sandbox_data.get("network_access", "restricted"),
                    filesystem_access=sandbox_data.get("filesystem_access", "restricted"),
                    memory_limit_mb=sandbox_data.get("memory_limit_mb", 512),
                    cpu_limit_percent=sandbox_data.get("cpu_limit_percent", 50)
                ),
                audit=AuditPolicies(
                    log_all_executions=audit_data.get("log_all_executions", True),
                    log_parameters=audit_data.get("log_parameters", True),
                    log_results=audit_data.get("log_results", True),
                    redact_sensitive=audit_data.get("redact_sensitive", True)
                )
            )
        
        logger.info(f"Loaded {loaded} tools from {yaml_path}")
        return loaded
    
    def register_tool(
        self,
        tool_info: ToolInfo,
        overwrite: bool = False
    ) -> None:
        """
        Register a tool at runtime.
        
        Args:
            tool_info: ToolInfo instance
            overwrite: If True, allows overwriting existing tool
        """
        tags = [tool_info.category.value]
        self._tools.register(
            tool_info.tool_id,
            tool_info,
            overwrite=overwrite,
            tags=tags
        )
    
    def get_tool(self, tool_id: str) -> Optional[ToolInfo]:
        """Get tool by ID"""
        return self._tools.get(tool_id)
    
    def list_tools(
        self,
        category: Optional[ToolCategory] = None
    ) -> List[str]:
        """
        List all tool IDs, optionally filtered by category.
        
        Args:
            category: Optional category filter
        
        Returns:
            List of tool IDs
        """
        tags = [category.value] if category else None
        return self._tools.list(tags=tags)
    
    def find_by_category(self, category: ToolCategory) -> List[ToolInfo]:
        """Find all tools in a category"""
        return [
            tool for tool_id, tool in self._tools.items()
            if tool.category == category
        ]
    
    def find_by_handler(self, handler_prefix: str) -> List[ToolInfo]:
        """Find tools by handler module prefix"""
        return [
            tool for tool_id, tool in self._tools.items()
            if tool.handler.startswith(handler_prefix)
        ]
    
    def find_requiring_confirmation(self) -> List[ToolInfo]:
        """Find all tools that require confirmation"""
        return [
            tool for tool_id, tool in self._tools.items()
            if tool.requires_confirmation
        ]
    
    def find_sandboxed(self) -> List[ToolInfo]:
        """Find all sandboxed tools"""
        return [
            tool for tool_id, tool in self._tools.items()
            if tool.sandbox
        ]
    
    def validate_parameters(
        self,
        tool_id: str,
        params: Dict[str, Any]
    ) -> tuple[bool, List[str]]:
        """
        Validate parameters for a tool.
        
        Args:
            tool_id: Tool ID
            params: Parameters to validate
        
        Returns:
            (is_valid, error_messages)
        """
        tool = self.get_tool(tool_id)
        if not tool:
            return False, [f"Tool not found: {tool_id}"]
        
        return tool.validate_parameters(params)
    
    def get_category_info(self, category_id: str) -> Optional[CategoryInfo]:
        """Get category definition"""
        return self._categories.get(category_id)
    
    def list_categories(self) -> List[str]:
        """List all category IDs"""
        return list(self._categories.keys())
    
    def get_policies(self) -> Optional[ToolPolicies]:
        """Get tool execution policies"""
        return self._policies
    
    def export_summary(self) -> Dict[str, Any]:
        """Export registry summary"""
        return {
            "total_tools": len(self._tools),
            "total_categories": len(self._categories),
            "categories": {
                category.value: len(self.list_tools(category=category))
                for category in ToolCategory
            },
            "requires_confirmation": len(self.find_requiring_confirmation()),
            "sandboxed": len(self.find_sandboxed()),
            "policies_configured": self._policies is not None
        }


# Singleton accessor
_tool_registry_instance: Optional[ToolRegistry] = None


def get_tool_registry(yaml_path: Optional[Path] = None) -> ToolRegistry:
    """
    Get the singleton ToolRegistry instance.
    
    Args:
        yaml_path: Optional path to tool_registry.yaml (only used on first call)
    
    Returns:
        ToolRegistry singleton
    """
    global _tool_registry_instance
    if _tool_registry_instance is None:
        _tool_registry_instance = ToolRegistry(yaml_path=yaml_path)
    return _tool_registry_instance


def reset_tool_registry() -> None:
    """Reset singleton instance (for testing)"""
    global _tool_registry_instance
    _tool_registry_instance = None
