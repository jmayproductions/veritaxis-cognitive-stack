"""
Prompt Management Adapter Plugin
=================================

Centralized prompt template management with versioning and A/B testing.

Features:
- Template library with variables
- Version control and history
- A/B testing framework
- Performance analytics
- Template optimization suggestions
- Multi-language support
- Variable validation
- Template inheritance

Requirements:
- jinja2>=3.1.0
- pyyaml>=6.0.0

Author: LLM Framework Team
License: Apache-2.0
"""

import logging
from typing import Optional, Dict, Any, List, Union
from dataclasses import dataclass, field, asdict
from enum import Enum
from pathlib import Path
import json
import yaml
from datetime import datetime
import hashlib

from plugins.plugin_manager import Plugin, PluginMetadata, PluginTier, PluginCategory

logger = logging.getLogger(__name__)


class TemplateFormat(Enum):
    """Template format types."""
    JINJA2 = "jinja2"
    FSTRING = "fstring"
    PLAIN = "plain"


class TemplateStatus(Enum):
    """Template lifecycle status."""
    DRAFT = "draft"
    ACTIVE = "active"
    DEPRECATED = "deprecated"
    ARCHIVED = "archived"


@dataclass
class PromptVariable:
    """Prompt template variable definition."""
    name: str
    type: str  # string, number, boolean, array, object
    description: str
    required: bool = True
    default: Optional[Any] = None
    validation: Optional[Dict[str, Any]] = None


@dataclass
class PromptTemplate:
    """Prompt template with metadata."""
    id: str
    name: str
    description: str
    content: str
    format: TemplateFormat = TemplateFormat.JINJA2
    variables: List[PromptVariable] = field(default_factory=list)
    version: str = "1.0.0"
    status: TemplateStatus = TemplateStatus.ACTIVE
    tags: List[str] = field(default_factory=list)
    author: str = "unknown"
    created_at: str = ""
    updated_at: str = ""
    parent_id: Optional[str] = None
    usage_count: int = 0
    avg_tokens: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ABTest:
    """A/B test configuration."""
    id: str
    name: str
    variant_a_id: str
    variant_b_id: str
    traffic_split: float = 0.5  # % of traffic to variant B
    start_date: str = ""
    end_date: Optional[str] = None
    metrics: Dict[str, List[float]] = field(default_factory=dict)
    status: str = "running"


@dataclass
class TemplatePerformance:
    """Template performance metrics."""
    template_id: str
    total_uses: int
    avg_tokens: int
    avg_latency_ms: float
    success_rate: float
    avg_quality_score: float
    cost_per_use: float


class PromptManagementAdapter(Plugin):
    """
    Centralized prompt template management system.
    
    Supports:
    - Template library with versioning
    - Variable substitution and validation
    - A/B testing framework
    - Performance tracking
    - Template optimization
    """
    
    metadata = PluginMetadata(
        id="prompt_manager",
        name="Prompt Manager",
        version="1.0.0",
        description="Centralized prompt template management with versioning and A/B testing",
        category=PluginCategory.CORE,
        tier=PluginTier.STARTER,
        author="LLM Framework Team",
        license="Apache-2.0",
        dependencies=["core_llm"],
        tags=["prompts", "templates", "versioning", "ab-testing", "optimization"],
        documentation_url="https://docs.llm-framework.io/adapters/prompt-manager",
        homepage="https://github.com/llm-framework/llm-framework"
    )
    
    def __init__(self):
        """Initialize prompt management adapter."""
        super().__init__()
        self._loaded = False
        self._templates: Dict[str, PromptTemplate] = {}
        self._ab_tests: Dict[str, ABTest] = {}
        self._performance: Dict[str, TemplatePerformance] = {}
        self._template_engine: Optional[Any] = None
        self._storage_path: Optional[Path] = None
    
    def load(self) -> None:
        """Load prompt management libraries."""
        if self._loaded:
            logger.info("Prompt Management Adapter already loaded")
            return
        
        logger.info("Loading Prompt Management Adapter...")
        
        try:
            from jinja2 import Environment, TemplateSyntaxError
            import yaml
            
            self._template_engine = Environment()
            logger.info("Template engine loaded (Jinja2)")
            
            self._loaded = True
            logger.info("✓ Prompt Management Adapter loaded")
            
        except ImportError as e:
            logger.error(f"Failed to import libraries: {e}")
            raise RuntimeError(
                "Prompt management libraries not installed. "
                "Run: pip install jinja2 pyyaml"
            )
    
    def unload(self) -> None:
        """Unload prompt management adapter."""
        if not self._loaded:
            return
        
        logger.info("Unloading Prompt Management Adapter...")
        self._templates.clear()
        self._ab_tests.clear()
        self._loaded = False
        logger.info("✓ Prompt Management Adapter unloaded")
    
    def health_check(self) -> bool:
        """Check if adapter is healthy."""
        return self._loaded
    
    def configure_storage(self, storage_path: str) -> None:
        """Configure persistent storage for templates."""
        self._storage_path = Path(storage_path)
        self._storage_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"✓ Storage configured: {storage_path}")
    
    # ========================================================================
    # TEMPLATE MANAGEMENT
    # ========================================================================
    
    def create_template(
        self,
        name: str,
        content: str,
        description: str = "",
        variables: Optional[List[Dict[str, Any]]] = None,
        format: TemplateFormat = TemplateFormat.JINJA2,
        tags: Optional[List[str]] = None,
        author: str = "unknown"
    ) -> str:
        """
        Create a new prompt template.
        
        Args:
            name: Template name
            content: Template content with placeholders
            description: Template description
            variables: Variable definitions
            format: Template format
            tags: Template tags
            author: Template author
        
        Returns:
            Template ID
        
        Example:
            >>> pm = PromptManagementAdapter()
            >>> template_id = pm.create_template(
            ...     name="customer_email",
            ...     content="Dear {{customer_name}}, {{message}}",
            ...     variables=[
            ...         {"name": "customer_name", "type": "string", "required": True},
            ...         {"name": "message", "type": "string", "required": True}
            ...     ]
            ... )
        """
        if not self._loaded:
            raise RuntimeError("Prompt Management Adapter not loaded")
        
        # Generate template ID
        template_id = self._generate_id(name)
        
        # Parse variables
        var_objects = []
        if variables:
            for var_dict in variables:
                var_objects.append(PromptVariable(**var_dict))
        
        # Create template
        now = datetime.now().isoformat()
        template = PromptTemplate(
            id=template_id,
            name=name,
            description=description,
            content=content,
            format=format,
            variables=var_objects,
            tags=tags or [],
            author=author,
            created_at=now,
            updated_at=now
        )
        
        # Validate template syntax
        if format == TemplateFormat.JINJA2:
            try:
                self._template_engine.from_string(content)
            except Exception as e:
                raise ValueError(f"Invalid Jinja2 template: {e}")
        
        self._templates[template_id] = template
        logger.info(f"✓ Template created: {name} ({template_id})")
        
        # Save if storage configured
        if self._storage_path:
            self._save_template(template)
        
        return template_id
    
    def get_template(self, template_id: str) -> Optional[PromptTemplate]:
        """Get template by ID."""
        return self._templates.get(template_id)
    
    def list_templates(
        self,
        tags: Optional[List[str]] = None,
        status: Optional[TemplateStatus] = None
    ) -> List[PromptTemplate]:
        """
        List templates with optional filters.
        
        Args:
            tags: Filter by tags
            status: Filter by status
        
        Returns:
            List of templates
        """
        templates = list(self._templates.values())
        
        if tags:
            templates = [t for t in templates if any(tag in t.tags for tag in tags)]
        
        if status:
            templates = [t for t in templates if t.status == status]
        
        return templates
    
    def update_template(
        self,
        template_id: str,
        content: Optional[str] = None,
        description: Optional[str] = None,
        status: Optional[TemplateStatus] = None
    ) -> bool:
        """Update template properties."""
        template = self._templates.get(template_id)
        if not template:
            return False
        
        if content:
            template.content = content
        if description:
            template.description = description
        if status:
            template.status = status
        
        template.updated_at = datetime.now().isoformat()
        
        if self._storage_path:
            self._save_template(template)
        
        logger.info(f"✓ Template updated: {template_id}")
        return True
    
    def delete_template(self, template_id: str) -> bool:
        """Delete template."""
        if template_id in self._templates:
            del self._templates[template_id]
            logger.info(f"✓ Template deleted: {template_id}")
            return True
        return False
    
    # ========================================================================
    # TEMPLATE RENDERING
    # ========================================================================
    
    def render(
        self,
        template_id: str,
        variables: Dict[str, Any],
        validate: bool = True
    ) -> str:
        """
        Render template with variables.
        
        Args:
            template_id: Template ID
            variables: Variable values
            validate: Validate variables before rendering
        
        Returns:
            Rendered prompt
        
        Example:
            >>> prompt = pm.render(
            ...     "customer_email",
            ...     {
            ...         "customer_name": "John Doe",
            ...         "message": "Thank you for your order!"
            ...     }
            ... )
        """
        template = self._templates.get(template_id)
        if not template:
            raise ValueError(f"Template not found: {template_id}")
        
        # Validate variables
        if validate:
            self._validate_variables(template, variables)
        
        # Render based on format
        if template.format == TemplateFormat.JINJA2:
            jinja_template = self._template_engine.from_string(template.content)
            rendered = jinja_template.render(**variables)
        
        elif template.format == TemplateFormat.FSTRING:
            rendered = template.content.format(**variables)
        
        else:  # PLAIN
            rendered = template.content
        
        # Track usage
        template.usage_count += 1
        
        logger.debug(f"Rendered template: {template_id}")
        return rendered
    
    def _validate_variables(
        self,
        template: PromptTemplate,
        variables: Dict[str, Any]
    ) -> None:
        """Validate provided variables against template definition."""
        for var in template.variables:
            # Check required variables
            if var.required and var.name not in variables:
                raise ValueError(f"Missing required variable: {var.name}")
            
            # Type checking
            if var.name in variables:
                value = variables[var.name]
                expected_type = var.type
                
                if expected_type == "string" and not isinstance(value, str):
                    raise TypeError(f"Variable '{var.name}' must be string")
                elif expected_type == "number" and not isinstance(value, (int, float)):
                    raise TypeError(f"Variable '{var.name}' must be number")
                elif expected_type == "boolean" and not isinstance(value, bool):
                    raise TypeError(f"Variable '{var.name}' must be boolean")
                elif expected_type == "array" and not isinstance(value, list):
                    raise TypeError(f"Variable '{var.name}' must be array")
                elif expected_type == "object" and not isinstance(value, dict):
                    raise TypeError(f"Variable '{var.name}' must be object")
    
    # ========================================================================
    # VERSIONING
    # ========================================================================
    
    def create_version(
        self,
        template_id: str,
        content: str,
        description: str = ""
    ) -> str:
        """
        Create new version of template.
        
        Args:
            template_id: Parent template ID
            content: New template content
            description: Version description
        
        Returns:
            New version template ID
        """
        parent = self._templates.get(template_id)
        if not parent:
            raise ValueError(f"Parent template not found: {template_id}")
        
        # Parse version and increment
        major, minor, patch = map(int, parent.version.split('.'))
        new_version = f"{major}.{minor}.{patch + 1}"
        
        # Create new template as child
        new_id = f"{template_id}_v{new_version.replace('.', '_')}"
        
        template = PromptTemplate(
            id=new_id,
            name=f"{parent.name} v{new_version}",
            description=description or f"Version {new_version}",
            content=content,
            format=parent.format,
            variables=parent.variables.copy(),
            version=new_version,
            tags=parent.tags.copy(),
            author=parent.author,
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat(),
            parent_id=template_id
        )
        
        self._templates[new_id] = template
        logger.info(f"✓ Version created: {new_version} ({new_id})")
        
        return new_id
    
    def get_versions(self, template_id: str) -> List[PromptTemplate]:
        """Get all versions of a template."""
        return [
            t for t in self._templates.values()
            if t.parent_id == template_id or t.id == template_id
        ]
    
    # ========================================================================
    # A/B TESTING
    # ========================================================================
    
    def create_ab_test(
        self,
        name: str,
        variant_a_id: str,
        variant_b_id: str,
        traffic_split: float = 0.5
    ) -> str:
        """
        Create A/B test between two templates.
        
        Args:
            name: Test name
            variant_a_id: Template ID for variant A (control)
            variant_b_id: Template ID for variant B (test)
            traffic_split: Percentage of traffic to variant B (0-1)
        
        Returns:
            Test ID
        
        Example:
            >>> test_id = pm.create_ab_test(
            ...     "Email subject test",
            ...     "subject_v1",
            ...     "subject_v2",
            ...     traffic_split=0.5
            ... )
        """
        if variant_a_id not in self._templates:
            raise ValueError(f"Variant A not found: {variant_a_id}")
        if variant_b_id not in self._templates:
            raise ValueError(f"Variant B not found: {variant_b_id}")
        
        test_id = self._generate_id(name)
        
        test = ABTest(
            id=test_id,
            name=name,
            variant_a_id=variant_a_id,
            variant_b_id=variant_b_id,
            traffic_split=traffic_split,
            start_date=datetime.now().isoformat(),
            metrics={
                "variant_a": [],
                "variant_b": []
            }
        )
        
        self._ab_tests[test_id] = test
        logger.info(f"✓ A/B test created: {name} ({test_id})")
        
        return test_id
    
    def select_variant(self, test_id: str) -> str:
        """Select variant based on traffic split."""
        import random
        
        test = self._ab_tests.get(test_id)
        if not test:
            raise ValueError(f"A/B test not found: {test_id}")
        
        return (
            test.variant_b_id
            if random.random() < test.traffic_split
            else test.variant_a_id
        )
    
    def record_result(
        self,
        test_id: str,
        variant_id: str,
        metric_value: float
    ) -> None:
        """Record metric for A/B test variant."""
        test = self._ab_tests.get(test_id)
        if not test:
            return
        
        if variant_id == test.variant_a_id:
            test.metrics["variant_a"].append(metric_value)
        elif variant_id == test.variant_b_id:
            test.metrics["variant_b"].append(metric_value)
    
    def get_ab_results(self, test_id: str) -> Dict[str, Any]:
        """Get A/B test results."""
        test = self._ab_tests.get(test_id)
        if not test:
            return {}
        
        def calc_avg(values):
            return sum(values) / len(values) if values else 0.0
        
        a_avg = calc_avg(test.metrics["variant_a"])
        b_avg = calc_avg(test.metrics["variant_b"])
        
        return {
            "test_id": test_id,
            "name": test.name,
            "variant_a": {
                "template_id": test.variant_a_id,
                "samples": len(test.metrics["variant_a"]),
                "avg_metric": a_avg
            },
            "variant_b": {
                "template_id": test.variant_b_id,
                "samples": len(test.metrics["variant_b"]),
                "avg_metric": b_avg
            },
            "improvement": ((b_avg - a_avg) / a_avg * 100) if a_avg > 0 else 0.0
        }
    
    # ========================================================================
    # PERFORMANCE TRACKING
    # ========================================================================
    
    def track_performance(
        self,
        template_id: str,
        tokens: int,
        latency_ms: float,
        success: bool,
        quality_score: float = 0.0,
        cost: float = 0.0
    ) -> None:
        """Track template performance metrics."""
        if template_id not in self._performance:
            self._performance[template_id] = TemplatePerformance(
                template_id=template_id,
                total_uses=0,
                avg_tokens=0,
                avg_latency_ms=0.0,
                success_rate=0.0,
                avg_quality_score=0.0,
                cost_per_use=0.0
            )
        
        perf = self._performance[template_id]
        n = perf.total_uses
        
        # Update running averages
        perf.total_uses += 1
        perf.avg_tokens = (perf.avg_tokens * n + tokens) / (n + 1)
        perf.avg_latency_ms = (perf.avg_latency_ms * n + latency_ms) / (n + 1)
        perf.success_rate = (perf.success_rate * n + (1 if success else 0)) / (n + 1)
        perf.avg_quality_score = (perf.avg_quality_score * n + quality_score) / (n + 1)
        perf.cost_per_use = (perf.cost_per_use * n + cost) / (n + 1)
    
    def get_performance(self, template_id: str) -> Optional[TemplatePerformance]:
        """Get performance metrics for template."""
        return self._performance.get(template_id)
    
    def get_top_performers(self, limit: int = 10) -> List[TemplatePerformance]:
        """Get top performing templates by success rate."""
        performances = sorted(
            self._performance.values(),
            key=lambda p: p.success_rate,
            reverse=True
        )
        return performances[:limit]
    
    # ========================================================================
    # STORAGE
    # ========================================================================
    
    def _save_template(self, template: PromptTemplate) -> None:
        """Save template to disk."""
        if not self._storage_path:
            return
        
        file_path = self._storage_path / f"{template.id}.json"
        with open(file_path, 'w') as f:
            json.dump(asdict(template), f, indent=2, default=str)
    
    def load_from_disk(self) -> int:
        """Load all templates from disk."""
        if not self._storage_path or not self._storage_path.exists():
            return 0
        
        count = 0
        for file_path in self._storage_path.glob("*.json"):
            try:
                with open(file_path, 'r') as f:
                    data = json.load(f)
                    # Reconstruct template
                    template = PromptTemplate(**data)
                    self._templates[template.id] = template
                    count += 1
            except Exception as e:
                logger.error(f"Failed to load {file_path}: {e}")
        
        logger.info(f"✓ Loaded {count} templates from disk")
        return count
    
    def export_templates(self, output_path: str, format: str = "json") -> None:
        """Export all templates to file."""
        templates_data = [asdict(t) for t in self._templates.values()]
        
        output_file = Path(output_path)
        
        if format == "json":
            with open(output_file, 'w') as f:
                json.dump(templates_data, f, indent=2, default=str)
        elif format == "yaml":
            with open(output_file, 'w') as f:
                yaml.dump(templates_data, f, default_flow_style=False)
        
        logger.info(f"✓ Exported {len(templates_data)} templates to {output_path}")
    
    # ========================================================================
    # UTILITIES
    # ========================================================================
    
    def _generate_id(self, name: str) -> str:
        """Generate unique ID from name."""
        timestamp = datetime.now().isoformat()
        hash_input = f"{name}{timestamp}".encode()
        return hashlib.md5(hash_input).hexdigest()[:16]
    
    def __repr__(self) -> str:
        """String representation."""
        status = "loaded" if self._loaded else "not loaded"
        template_count = len(self._templates)
        test_count = len(self._ab_tests)
        return f"<PromptManagementAdapter {status}, {template_count} templates, {test_count} A/B tests>"
