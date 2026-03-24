"""
Pipeline Registry

Centralized pipeline and workflow template management.
Provides reusable pipeline configurations for common LLM workflows.

Key Features:
- Pipeline template definitions
- Stage composition and ordering
- Parameter schemas
- Execution strategies
- Reusable workflow patterns
"""

from typing import Dict, List, Any, Optional, Set, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
import yaml
from threading import RLock

from .base import Registry, RegistryEntry


class PipelineType(Enum):
    """Types of pipelines."""
    SEQUENTIAL = "sequential"  # Steps execute in order
    PARALLEL = "parallel"  # Steps execute concurrently
    CONDITIONAL = "conditional"  # Steps execute based on conditions
    ITERATIVE = "iterative"  # Steps repeat until condition
    DAG = "dag"  # Directed acyclic graph


class StageType(Enum):
    """Types of pipeline stages."""
    PREPROCESSING = "preprocessing"  # Data preparation
    REASONING = "reasoning"  # LLM reasoning
    VALIDATION = "validation"  # Output validation
    TRANSFORMATION = "transformation"  # Data transformation
    AGGREGATION = "aggregation"  # Result aggregation
    POSTPROCESSING = "postprocessing"  # Final cleanup


class ExecutionStrategy(Enum):
    """Pipeline execution strategies."""
    FAIL_FAST = "fail_fast"  # Stop on first error
    CONTINUE_ON_ERROR = "continue_on_error"  # Skip failed stages
    RETRY_ON_ERROR = "retry_on_error"  # Retry failed stages
    FALLBACK = "fallback"  # Use fallback on failure


@dataclass
class StageParameter:
    """Parameter definition for a pipeline stage."""
    name: str
    description: str
    type: str = "string"
    required: bool = True
    default: Any = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "StageParameter":
        """Create from dictionary."""
        return cls(
            name=data["name"],
            description=data["description"],
            type=data.get("type", "string"),
            required=data.get("required", True),
            default=data.get("default")
        )


@dataclass
class StageInfo:
    """Information about a pipeline stage."""
    stage_id: str
    type: StageType
    name: str
    description: str
    handler: Optional[str] = None  # Handler function/class
    parameters: List[StageParameter] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)  # Stage IDs
    timeout_seconds: Optional[int] = None
    retry_count: int = 0
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "StageInfo":
        """Create from dictionary."""
        stage_type = data["type"]
        if isinstance(stage_type, str):
            stage_type = StageType(stage_type)
        
        parameters = [
            StageParameter.from_dict(p) if isinstance(p, dict) else p
            for p in data.get("parameters", [])
        ]
        
        return cls(
            stage_id=data["stage_id"],
            type=stage_type,
            name=data["name"],
            description=data["description"],
            handler=data.get("handler"),
            parameters=parameters,
            dependencies=data.get("dependencies", []),
            timeout_seconds=data.get("timeout_seconds"),
            retry_count=data.get("retry_count", 0)
        )


@dataclass
class PipelineInfo:
    """Information about a pipeline template."""
    pipeline_id: str
    type: PipelineType
    name: str
    description: str
    version: str = "1.0.0"
    stages: List[StageInfo] = field(default_factory=list)
    execution_strategy: ExecutionStrategy = ExecutionStrategy.FAIL_FAST
    parameters: List[StageParameter] = field(default_factory=list)
    tags: Set[str] = field(default_factory=set)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PipelineInfo":
        """Create from dictionary."""
        pipeline_type = data["type"]
        if isinstance(pipeline_type, str):
            pipeline_type = PipelineType(pipeline_type)
        
        execution_strategy = data.get("execution_strategy", "fail_fast")
        if isinstance(execution_strategy, str):
            execution_strategy = ExecutionStrategy(execution_strategy)
        
        stages = [
            StageInfo.from_dict(s) if isinstance(s, dict) else s
            for s in data.get("stages", [])
        ]
        
        parameters = [
            StageParameter.from_dict(p) if isinstance(p, dict) else p
            for p in data.get("parameters", [])
        ]
        
        return cls(
            pipeline_id=data["pipeline_id"],
            type=pipeline_type,
            name=data["name"],
            description=data["description"],
            version=data.get("version", "1.0.0"),
            stages=stages,
            execution_strategy=execution_strategy,
            parameters=parameters,
            tags=set(data.get("tags", [])),
            metadata=data.get("metadata", {})
        )
    
    def get_stage(self, stage_id: str) -> Optional[StageInfo]:
        """Get stage by ID."""
        for stage in self.stages:
            if stage.stage_id == stage_id:
                return stage
        return None
    
    def get_stage_order(self) -> List[str]:
        """
        Get execution order of stages (topological sort for DAG).
        For sequential, returns stages in order.
        For parallel, all stages have same priority.
        For DAG, performs topological sort.
        """
        if self.type == PipelineType.SEQUENTIAL:
            return [s.stage_id for s in self.stages]
        
        elif self.type == PipelineType.PARALLEL:
            return [s.stage_id for s in self.stages]
        
        elif self.type == PipelineType.DAG:
            # Topological sort
            visited = set()
            order = []
            
            def visit(stage_id: str):
                if stage_id in visited:
                    return
                visited.add(stage_id)
                
                stage = self.get_stage(stage_id)
                if stage:
                    for dep in stage.dependencies:
                        visit(dep)
                    order.append(stage_id)
            
            for stage in self.stages:
                visit(stage.stage_id)
            
            return order
        
        else:
            return [s.stage_id for s in self.stages]


class PipelineRegistry:
    """
    Registry for managing pipeline templates.
    
    Features:
    - Pipeline template storage
    - Stage composition
    - Execution strategy configuration
    - Parameter validation
    
    Example:
        >>> registry = PipelineRegistry()
        >>> registry.load_from_yaml("pipeline_registry.yaml")
        >>> 
        >>> # Get a pipeline
        >>> pipeline = registry.get_pipeline("rag_pipeline")
        >>> print(f"Stages: {len(pipeline.stages)}")
        >>> 
        >>> # Get execution order
        >>> order = pipeline.get_stage_order()
    """
    
    def __init__(self):
        """Initialize the pipeline registry."""
        self._registry: Registry[PipelineInfo] = Registry[PipelineInfo](name="pipelines")
        self._lock = RLock()
    
    def register_pipeline(
        self,
        pipeline_id: str,
        type: PipelineType,
        name: str,
        description: str,
        stages: List[StageInfo],
        version: str = "1.0.0",
        execution_strategy: ExecutionStrategy = ExecutionStrategy.FAIL_FAST,
        parameters: Optional[List[StageParameter]] = None,
        tags: Optional[Set[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        overwrite: bool = False
    ) -> PipelineInfo:
        """
        Register a new pipeline template.
        
        Args:
            pipeline_id: Unique identifier
            type: Pipeline type
            name: Human-readable name
            description: Pipeline description
            stages: List of stages
            version: Semantic version
            execution_strategy: How to handle errors
            parameters: Pipeline-level parameters
            tags: Optional tags
            metadata: Additional metadata
            overwrite: Whether to overwrite existing
            
        Returns:
            Created PipelineInfo
        """
        with self._lock:
            pipeline_info = PipelineInfo(
                pipeline_id=pipeline_id,
                type=type,
                name=name,
                description=description,
                version=version,
                stages=stages,
                execution_strategy=execution_strategy,
                parameters=parameters or [],
                tags=tags or set(),
                metadata=metadata or {}
            )
            
            self._registry.register(
                key=pipeline_id,
                value=pipeline_info,
                metadata={"type": type.value, "version": version},
                overwrite=overwrite,
                tags=list(tags) if tags else []
            )
            
            return pipeline_info
    
    def get_pipeline(self, pipeline_id: str) -> PipelineInfo:
        """Get pipeline by ID."""
        return self._registry.require(pipeline_id)
    
    def list_pipelines(
        self,
        type: Optional[PipelineType] = None,
        tags: Optional[List[str]] = None
    ) -> List[str]:
        """
        List pipeline IDs, optionally filtered.
        
        Args:
            type: Filter by type
            tags: Filter by tags
            
        Returns:
            List of pipeline IDs
        """
        if type is None and tags is None:
            return self._registry.list()
        
        # Filter
        results = []
        for pipeline_id in self._registry.list():
            pipeline = self._registry.get(pipeline_id)
            if pipeline is None:
                continue
            
            # Type filter
            if type is not None and pipeline.type != type:
                continue
            
            # Tags filter
            if tags is not None and not any(tag in pipeline.tags for tag in tags):
                continue
            
            results.append(pipeline_id)
        
        return results
    
    def find_by_type(self, type: PipelineType) -> List[PipelineInfo]:
        """Find all pipelines of a specific type."""
        pipeline_ids = self.list_pipelines(type=type)
        return [self._registry.require(pid) for pid in pipeline_ids]
    
    def find_by_tag(self, tag: str) -> List[PipelineInfo]:
        """Find all pipelines with a specific tag."""
        pipeline_ids = self.list_pipelines(tags=[tag])
        return [self._registry.require(pid) for pid in pipeline_ids]
    
    def get_stage_types(self, pipeline_id: str) -> List[StageType]:
        """Get all stage types used in a pipeline."""
        pipeline = self.get_pipeline(pipeline_id)
        return [stage.type for stage in pipeline.stages]
    
    def validate_pipeline(self, pipeline_id: str) -> tuple[bool, List[str]]:
        """
        Validate a pipeline configuration.
        
        Checks:
        - All stage dependencies exist
        - No circular dependencies
        - Required parameters defined
        
        Returns:
            (is_valid, error_messages)
        """
        pipeline = self.get_pipeline(pipeline_id)
        errors = []
        
        # Check stage dependencies exist
        stage_ids = {s.stage_id for s in pipeline.stages}
        for stage in pipeline.stages:
            for dep in stage.dependencies:
                if dep not in stage_ids:
                    errors.append(f"Stage '{stage.stage_id}' depends on unknown stage '{dep}'")
        
        # Check for circular dependencies (for DAG)
        if pipeline.type == PipelineType.DAG:
            visited = set()
            rec_stack = set()
            
            def has_cycle(stage_id: str) -> bool:
                visited.add(stage_id)
                rec_stack.add(stage_id)
                
                stage = pipeline.get_stage(stage_id)
                if stage:
                    for dep in stage.dependencies:
                        if dep not in visited:
                            if has_cycle(dep):
                                return True
                        elif dep in rec_stack:
                            return True
                
                rec_stack.remove(stage_id)
                return False
            
            for stage in pipeline.stages:
                if stage.stage_id not in visited:
                    if has_cycle(stage.stage_id):
                        errors.append(f"Circular dependency detected in pipeline '{pipeline_id}'")
                        break
        
        return len(errors) == 0, errors
    
    def load_from_yaml(self, yaml_path: str) -> None:
        """
        Load pipelines from YAML configuration.
        
        Expected format:
        ```yaml
        pipelines:
          - pipeline_id: rag_pipeline
            type: sequential
            name: RAG Pipeline
            description: Retrieval-augmented generation
            stages:
              - stage_id: retrieve
                type: preprocessing
                name: Retrieve Documents
                handler: retrieve_documents
              - stage_id: generate
                type: reasoning
                name: Generate Response
                handler: llm_generate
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
        
        # Load pipelines
        for pipeline_data in data.get("pipelines", []):
            pipeline_info = PipelineInfo.from_dict(pipeline_data)
            self._registry.register(
                key=pipeline_info.pipeline_id,
                value=pipeline_info,
                metadata={"type": pipeline_info.type.value, "version": pipeline_info.version},
                tags=list(pipeline_info.tags)
            )
    
    def export_to_dict(self) -> Dict[str, Any]:
        """Export all pipelines to dictionary format."""
        pipelines = []
        for pipeline_id in self._registry.list():
            pipeline = self._registry.require(pipeline_id)
            
            pipeline_dict = {
                "pipeline_id": pipeline.pipeline_id,
                "type": pipeline.type.value,
                "name": pipeline.name,
                "description": pipeline.description,
                "version": pipeline.version,
                "execution_strategy": pipeline.execution_strategy.value,
                "tags": list(pipeline.tags),
                "metadata": pipeline.metadata,
                "stages": [
                    {
                        "stage_id": stage.stage_id,
                        "type": stage.type.value,
                        "name": stage.name,
                        "description": stage.description,
                        "handler": stage.handler,
                        "dependencies": stage.dependencies,
                        "timeout_seconds": stage.timeout_seconds,
                        "retry_count": stage.retry_count,
                        "parameters": [
                            {
                                "name": p.name,
                                "description": p.description,
                                "type": p.type,
                                "required": p.required,
                                "default": p.default
                            }
                            for p in stage.parameters
                        ]
                    }
                    for stage in pipeline.stages
                ],
                "parameters": [
                    {
                        "name": p.name,
                        "description": p.description,
                        "type": p.type,
                        "required": p.required,
                        "default": p.default
                    }
                    for p in pipeline.parameters
                ]
            }
            
            pipelines.append(pipeline_dict)
        
        return {"pipelines": pipelines}


# Singleton instance
_pipeline_registry_instance: Optional[PipelineRegistry] = None
_instance_lock = RLock()


def get_pipeline_registry() -> PipelineRegistry:
    """
    Get the singleton PipelineRegistry instance.
    
    Returns:
        Shared PipelineRegistry instance
    """
    global _pipeline_registry_instance
    
    if _pipeline_registry_instance is None:
        with _instance_lock:
            if _pipeline_registry_instance is None:
                _pipeline_registry_instance = PipelineRegistry()
                
                # Try to load default YAML
                yaml_path = Path(__file__).parent / "pipeline_registry.yaml"
                if yaml_path.exists():
                    _pipeline_registry_instance.load_from_yaml(str(yaml_path))
    
    return _pipeline_registry_instance


def reset_pipeline_registry() -> None:
    """Reset the singleton instance (useful for testing)."""
    global _pipeline_registry_instance
    with _instance_lock:
        _pipeline_registry_instance = None
