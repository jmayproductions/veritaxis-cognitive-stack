"""
Prompt Registry

Centralized prompt template management with versioning and variable substitution.
Provides a structured approach to storing, versioning, and rendering prompt templates.

Key Features:
- Template storage with metadata
- Variable substitution with validation
- Template versioning
- Category-based organization
- Template inheritance
- Usage tracking
"""

from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
import yaml
import re
from threading import RLock

from .base import Registry, RegistryEntry


class PromptCategory(Enum):
    """Categories of prompts."""
    SYSTEM = "system"  # System-level instructions
    TASK = "task"  # Task-specific prompts
    REASONING = "reasoning"  # Reasoning and analysis
    CONVERSATION = "conversation"  # Conversational prompts
    CODE = "code"  # Code generation
    ANALYSIS = "analysis"  # Data/text analysis
    CREATIVE = "creative"  # Creative writing
    SAFETY = "safety"  # Safety and moderation
    META = "meta"  # Meta-prompting
    CUSTOM = "custom"  # Custom prompts


class TemplateFormat(Enum):
    """Template formatting styles."""
    MUSTACHE = "mustache"  # {{variable}}
    JINJA2 = "jinja2"  # {{ variable }}
    F_STRING = "f_string"  # {variable}
    PYTHON = "python"  # %(variable)s


@dataclass
class VariableSpec:
    """Specification for a template variable."""
    name: str
    description: str
    type: str = "string"  # string, integer, boolean, array, object
    required: bool = True
    default: Any = None
    example: Any = None
    
    def validate(self, value: Any) -> tuple[bool, Optional[str]]:
        """
        Validate a value against this variable spec.
        
        Returns:
            (is_valid, error_message)
        """
        # Required check
        if value is None:
            if self.required:
                return False, f"Required variable '{self.name}' is missing"
            return True, None
        
        # Type validation
        if self.type == "string" and not isinstance(value, str):
            return False, f"Variable '{self.name}' must be string, got {type(value).__name__}"
        elif self.type == "integer" and not isinstance(value, int):
            return False, f"Variable '{self.name}' must be integer, got {type(value).__name__}"
        elif self.type == "boolean" and not isinstance(value, bool):
            return False, f"Variable '{self.name}' must be boolean, got {type(value).__name__}"
        elif self.type == "array" and not isinstance(value, (list, tuple)):
            return False, f"Variable '{self.name}' must be array, got {type(value).__name__}"
        elif self.type == "object" and not isinstance(value, dict):
            return False, f"Variable '{self.name}' must be object, got {type(value).__name__}"
        
        return True, None


@dataclass
class PromptVersion:
    """Version information for a prompt template."""
    version: str  # Semantic version (e.g., "1.0.0")
    template: str
    variables: List[VariableSpec]
    created_at: datetime
    changelog: Optional[str] = None
    deprecated: bool = False
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PromptVersion":
        """Create PromptVersion from dictionary."""
        variables = [
            VariableSpec(**var) if isinstance(var, dict) else var
            for var in data.get("variables", [])
        ]
        
        return cls(
            version=data["version"],
            template=data["template"],
            variables=variables,
            created_at=datetime.fromisoformat(data["created_at"]) if isinstance(data.get("created_at"), str) else data.get("created_at", datetime.now()),
            changelog=data.get("changelog"),
            deprecated=data.get("deprecated", False)
        )


@dataclass
class PromptInfo:
    """Information about a prompt template."""
    prompt_id: str
    category: PromptCategory
    name: str
    description: str
    format: TemplateFormat = TemplateFormat.MUSTACHE
    current_version: str = "1.0.0"
    versions: Dict[str, PromptVersion] = field(default_factory=dict)
    tags: Set[str] = field(default_factory=set)
    parent_id: Optional[str] = None  # For template inheritance
    metadata: Dict[str, Any] = field(default_factory=dict)
    usage_count: int = 0
    last_used: Optional[datetime] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PromptInfo":
        """Create PromptInfo from dictionary."""
        # Parse category
        category = data["category"]
        if isinstance(category, str):
            category = PromptCategory(category)
        
        # Parse format
        format = data.get("format", "mustache")
        if isinstance(format, str):
            format = TemplateFormat(format)
        
        # Parse versions
        versions = {}
        for version_id, version_data in data.get("versions", {}).items():
            versions[version_id] = PromptVersion.from_dict(version_data)
        
        # Parse timestamps
        last_used = data.get("last_used")
        if isinstance(last_used, str):
            last_used = datetime.fromisoformat(last_used)
        
        return cls(
            prompt_id=data["prompt_id"],
            category=category,
            name=data["name"],
            description=data["description"],
            format=format,
            current_version=data.get("current_version", "1.0.0"),
            versions=versions,
            tags=set(data.get("tags", [])),
            parent_id=data.get("parent_id"),
            metadata=data.get("metadata", {}),
            usage_count=data.get("usage_count", 0),
            last_used=last_used
        )
    
    def get_template(self, version: Optional[str] = None) -> str:
        """Get template for specified version (or current)."""
        version = version or self.current_version
        if version not in self.versions:
            raise ValueError(f"Version {version} not found for prompt {self.prompt_id}")
        return self.versions[version].template
    
    def get_variables(self, version: Optional[str] = None) -> List[VariableSpec]:
        """Get variable specs for specified version (or current)."""
        version = version or self.current_version
        if version not in self.versions:
            raise ValueError(f"Version {version} not found for prompt {self.prompt_id}")
        return self.versions[version].variables
    
    def validate_variables(self, variables: Dict[str, Any], version: Optional[str] = None) -> tuple[bool, List[str]]:
        """
        Validate variables against template requirements.
        
        Returns:
            (is_valid, error_messages)
        """
        specs = self.get_variables(version)
        errors = []
        
        for spec in specs:
            value = variables.get(spec.name, spec.default)
            is_valid, error_msg = spec.validate(value)
            if not is_valid:
                errors.append(error_msg)
        
        return len(errors) == 0, errors
    
    def render(self, variables: Dict[str, Any], version: Optional[str] = None) -> str:
        """
        Render template with provided variables.
        
        Args:
            variables: Dictionary of variable values
            version: Template version to use (defaults to current)
            
        Returns:
            Rendered template string
            
        Raises:
            ValueError: If variables fail validation
        """
        # Validate variables
        is_valid, errors = self.validate_variables(variables, version)
        if not is_valid:
            raise ValueError(f"Invalid variables for prompt {self.prompt_id}: " + ", ".join(errors))
        
        # Get template
        template = self.get_template(version)
        
        # Apply defaults for missing variables
        specs = self.get_variables(version)
        final_vars = {}
        for spec in specs:
            if spec.name in variables:
                final_vars[spec.name] = variables[spec.name]
            elif spec.default is not None:
                final_vars[spec.name] = spec.default
        
        # Render based on format
        if self.format == TemplateFormat.MUSTACHE:
            # Simple mustache-style replacement: {{variable}}
            result = template
            for key, value in final_vars.items():
                result = result.replace("{{" + key + "}}", str(value))
            return result
        
        elif self.format == TemplateFormat.F_STRING:
            # Python f-string style: {variable}
            return template.format(**final_vars)
        
        elif self.format == TemplateFormat.PYTHON:
            # Python % style: %(variable)s
            return template % final_vars
        
        elif self.format == TemplateFormat.JINJA2:
            # Jinja2 style (requires jinja2 library)
            try:
                from jinja2 import Template
                jinja_template = Template(template)
                return jinja_template.render(**final_vars)
            except ImportError:
                raise ImportError("jinja2 library required for JINJA2 template format")
        
        else:
            raise ValueError(f"Unsupported template format: {self.format}")


class PromptRegistry:
    """
    Registry for managing prompt templates.
    
    Features:
    - Template storage and retrieval
    - Variable validation
    - Version management
    - Template inheritance
    - Usage tracking
    
    Example:
        >>> registry = PromptRegistry()
        >>> registry.load_from_yaml("prompt_registry.yaml")
        >>> prompt = registry.get_prompt("code_review")
        >>> result = prompt.render({"code": "def hello(): pass", "language": "python"})
    """
    
    def __init__(self):
        """Initialize the prompt registry."""
        self._registry: Registry[PromptInfo] = Registry[PromptInfo](name="prompts")
        self._lock = RLock()
    
    def register_prompt(
        self,
        prompt_id: str,
        category: PromptCategory,
        name: str,
        description: str,
        template: str,
        variables: List[VariableSpec],
        format: TemplateFormat = TemplateFormat.MUSTACHE,
        version: str = "1.0.0",
        tags: Optional[Set[str]] = None,
        parent_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        overwrite: bool = False
    ) -> PromptInfo:
        """
        Register a new prompt template.
        
        Args:
            prompt_id: Unique identifier
            category: Prompt category
            name: Human-readable name
            description: Prompt description
            template: Template string
            variables: Variable specifications
            format: Template format (default: mustache)
            version: Initial version (default: "1.0.0")
            tags: Optional tags
            parent_id: Optional parent template ID
            metadata: Additional metadata
            overwrite: Whether to overwrite existing
            
        Returns:
            Created PromptInfo
        """
        with self._lock:
            # Create version
            prompt_version = PromptVersion(
                version=version,
                template=template,
                variables=variables,
                created_at=datetime.now()
            )
            
            # Create prompt info
            prompt_info = PromptInfo(
                prompt_id=prompt_id,
                category=category,
                name=name,
                description=description,
                format=format,
                current_version=version,
                versions={version: prompt_version},
                tags=tags or set(),
                parent_id=parent_id,
                metadata=metadata or {}
            )
            
            # Register
            self._registry.register(
                key=prompt_id,
                value=prompt_info,
                metadata={"category": category.value},
                overwrite=overwrite,
                tags=list(tags) if tags else []
            )
            
            return prompt_info
    
    def get_prompt(self, prompt_id: str) -> PromptInfo:
        """Get prompt by ID."""
        return self._registry.require(prompt_id)
    
    def list_prompts(self, category: Optional[PromptCategory] = None, tags: Optional[List[str]] = None) -> List[str]:
        """
        List prompt IDs, optionally filtered by category and tags.
        
        Args:
            category: Filter by category
            tags: Filter by tags
            
        Returns:
            List of prompt IDs
        """
        if category is None and tags is None:
            return self._registry.list()
        
        # Filter by category and tags
        results = []
        for prompt_id in self._registry.list():
            prompt = self._registry.get(prompt_id)
            if prompt is None:
                continue
            
            # Category filter
            if category is not None and prompt.category != category:
                continue
            
            # Tags filter
            if tags is not None and not any(tag in prompt.tags for tag in tags):
                continue
            
            results.append(prompt_id)
        
        return results
    
    def find_by_category(self, category: PromptCategory) -> List[PromptInfo]:
        """Find all prompts in a category."""
        prompt_ids = self.list_prompts(category=category)
        return [self._registry.require(pid) for pid in prompt_ids]
    
    def find_by_tag(self, tag: str) -> List[PromptInfo]:
        """Find all prompts with a specific tag."""
        prompt_ids = self.list_prompts(tags=[tag])
        return [self._registry.require(pid) for pid in prompt_ids]
    
    def add_version(
        self,
        prompt_id: str,
        version: str,
        template: str,
        variables: List[VariableSpec],
        changelog: Optional[str] = None,
        set_as_current: bool = False
    ) -> None:
        """
        Add a new version to an existing prompt.
        
        Args:
            prompt_id: Prompt to update
            version: New version identifier
            template: New template string
            variables: New variable specs
            changelog: Optional changelog
            set_as_current: Whether to set as current version
        """
        with self._lock:
            prompt = self.get_prompt(prompt_id)
            
            # Create new version
            prompt_version = PromptVersion(
                version=version,
                template=template,
                variables=variables,
                created_at=datetime.now(),
                changelog=changelog
            )
            
            # Add version
            prompt.versions[version] = prompt_version
            
            # Update current if requested
            if set_as_current:
                prompt.current_version = version
    
    def deprecate_version(self, prompt_id: str, version: str) -> None:
        """Mark a prompt version as deprecated."""
        with self._lock:
            prompt = self.get_prompt(prompt_id)
            if version not in prompt.versions:
                raise ValueError(f"Version {version} not found for prompt {prompt_id}")
            prompt.versions[version].deprecated = True
    
    def track_usage(self, prompt_id: str) -> None:
        """Track usage of a prompt."""
        with self._lock:
            prompt = self.get_prompt(prompt_id)
            prompt.usage_count += 1
            prompt.last_used = datetime.now()
    
    def render(self, prompt_id: str, variables: Dict[str, Any], version: Optional[str] = None) -> str:
        """
        Render a prompt template with variables.
        
        Args:
            prompt_id: Prompt to render
            variables: Variable values
            version: Optional version (defaults to current)
            
        Returns:
            Rendered template
        """
        prompt = self.get_prompt(prompt_id)
        result = prompt.render(variables, version)
        
        # Track usage
        self.track_usage(prompt_id)
        
        return result
    
    def load_from_yaml(self, yaml_path: str) -> None:
        """
        Load prompts from YAML configuration.
        
        Expected format:
        ```yaml
        prompts:
          - prompt_id: code_review
            category: code
            name: Code Review
            description: Review code for quality
            format: mustache
            current_version: "1.0.0"
            versions:
              "1.0.0":
                version: "1.0.0"
                template: "Review this {{language}} code: {{code}}"
                variables:
                  - name: code
                    description: Code to review
                    type: string
                    required: true
                  - name: language
                    description: Programming language
                    type: string
                    default: "python"
                created_at: "2024-01-01T00:00:00"
            tags: ["code", "review"]
        ```
        """
        path = Path(yaml_path)
        if not path.exists():
            # Try relative to this file
            path = Path(__file__).parent / yaml_path
            if not path.exists():
                raise FileNotFoundError(f"YAML file not found: {yaml_path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        
        # Load prompts
        for prompt_data in data.get("prompts", []):
            prompt_info = PromptInfo.from_dict(prompt_data)
            self._registry.register(
                key=prompt_info.prompt_id,
                value=prompt_info,
                metadata={"category": prompt_info.category.value},
                tags=list(prompt_info.tags)
            )
    
    def export_to_dict(self) -> Dict[str, Any]:
        """Export all prompts to dictionary format."""
        prompts = []
        for prompt_id in self._registry.list():
            prompt = self._registry.require(prompt_id)
            prompts.append({
                "prompt_id": prompt.prompt_id,
                "category": prompt.category.value,
                "name": prompt.name,
                "description": prompt.description,
                "format": prompt.format.value,
                "current_version": prompt.current_version,
                "versions": {
                    ver_id: {
                        "version": ver.version,
                        "template": ver.template,
                        "variables": [
                            {
                                "name": v.name,
                                "description": v.description,
                                "type": v.type,
                                "required": v.required,
                                "default": v.default,
                                "example": v.example
                            }
                            for v in ver.variables
                        ],
                        "created_at": ver.created_at.isoformat(),
                        "changelog": ver.changelog,
                        "deprecated": ver.deprecated
                    }
                    for ver_id, ver in prompt.versions.items()
                },
                "tags": list(prompt.tags),
                "parent_id": prompt.parent_id,
                "metadata": prompt.metadata,
                "usage_count": prompt.usage_count,
                "last_used": prompt.last_used.isoformat() if prompt.last_used else None
            })
        
        return {"prompts": prompts}


# Singleton instance
_prompt_registry_instance: Optional[PromptRegistry] = None
_instance_lock = RLock()


def get_prompt_registry() -> PromptRegistry:
    """
    Get the singleton PromptRegistry instance.
    
    Returns:
        Shared PromptRegistry instance
    """
    global _prompt_registry_instance
    
    if _prompt_registry_instance is None:
        with _instance_lock:
            if _prompt_registry_instance is None:
                _prompt_registry_instance = PromptRegistry()
                
                # Try to load default YAML
                yaml_path = Path(__file__).parent / "prompt_registry.yaml"
                if yaml_path.exists():
                    _prompt_registry_instance.load_from_yaml(str(yaml_path))
    
    return _prompt_registry_instance


def reset_prompt_registry() -> None:
    """Reset the singleton instance (useful for testing)."""
    global _prompt_registry_instance
    with _instance_lock:
        _prompt_registry_instance = None
