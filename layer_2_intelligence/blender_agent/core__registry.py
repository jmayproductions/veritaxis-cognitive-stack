"""
ModuleRegistry - Pluggable Module System
=========================================

Manages all Blender automation modules with a unified interface.

Each module must define:
- Inputs (required parameters)
- Outputs (what it produces)
- Preconditions (what must be true before execution)
- Failure modes (known ways it can fail)
- Recovery actions (how to recover from failures)
"""

import importlib
import inspect
from typing import Dict, List, Optional, Any, Type
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum


class ModuleCategory(Enum):
    """Module capability categories"""
    SCENE = "scene"
    GEOMETRY = "geometry"
    MATERIAL = "material"
    RIGGING = "rigging"
    ANIMATION = "animation"
    CAMERA = "camera"
    RENDER = "render"
    EXPORT = "export"
    DATA_EXPORT = "data_export"  # For ground truth and dataset export
    DATASET = "dataset"
    VALIDATION = "validation"
    UTILITY = "utility"


@dataclass
class CommandSpec:
    """Specification for a module command"""
    name: str
    description: str
    inputs: Dict[str, Any]  # param_name -> type/schema
    outputs: Dict[str, Any]  # output_name -> type/schema
    preconditions: List[str]
    failure_modes: List[str]
    recovery_actions: List[str]
    examples: List[Dict] = field(default_factory=list)


@dataclass
class ModuleSpec:
    """Complete specification for a module"""
    name: str
    version: str
    category: ModuleCategory
    description: str
    commands: Dict[str, CommandSpec]
    dependencies: List[str] = field(default_factory=list)


class BaseModule(ABC):
    """
    Abstract base class for all Blender modules.
    
    Every module must implement:
    - get_spec(): Returns ModuleSpec defining capabilities
    - execute(): Execute a command with given context
    - check_preconditions(): Verify prerequisites
    - recover(): Attempt recovery from failures
    """
    
    def __init__(self, agent):
        """
        Initialize module with agent reference.
        
        Args:
            agent: Parent BlenderAgent instance
        """
        self.agent = agent
        self._spec = None
    
    @property
    def spec(self) -> ModuleSpec:
        """Get module specification (cached)"""
        if self._spec is None:
            self._spec = self.get_spec()
        return self._spec
    
    @abstractmethod
    def get_spec(self) -> ModuleSpec:
        """
        Return the module specification.
        
        Returns:
            ModuleSpec defining all capabilities
        """
        pass
    
    @abstractmethod
    def execute(self, command: str, context) -> Dict[str, Any]:
        """
        Execute a command with the given context.
        
        Args:
            command: Command name to execute
            context: ExecutionContext with parameters
            
        Returns:
            Dict with execution results
        """
        pass
    
    def supports_command(self, command: str) -> bool:
        """Check if module supports a given command"""
        return command in self.spec.commands
    
    def check_preconditions(self, command: str, context) -> Dict[str, Any]:
        """
        Check if preconditions are satisfied for a command.
        
        Args:
            command: Command to check
            context: Execution context
            
        Returns:
            Dict with 'satisfied' bool and optional 'reason' string
        """
        # Default implementation - override in subclasses for specific checks
        if command not in self.spec.commands:
            return {"satisfied": False, "reason": f"Unknown command: {command}"}
            
        cmd_spec = self.spec.commands[command]
        
        # Check required inputs
        for param, param_spec in cmd_spec.inputs.items():
            if param_spec.get("required", True):
                if param not in context.parameters:
                    return {"satisfied": False, "reason": f"Missing required parameter: {param}"}
        
        return {"satisfied": True}
    
    def recover(self, context, error: Exception) -> bool:
        """
        Attempt to recover from an execution failure.
        
        Args:
            context: ExecutionContext that failed
            error: The exception that was raised
            
        Returns:
            True if recovery was successful
        """
        # Default: no recovery implemented
        return False
    
    def generate_blender_script(self, command: str, params: Dict) -> str:
        """
        Generate Blender Python script for a command.
        
        Args:
            command: Command name
            params: Command parameters
            
        Returns:
            Python script string for Blender execution
        """
        raise NotImplementedError("Subclass must implement generate_blender_script")


class ModuleRegistry:
    """
    Central registry for all Blender automation modules.
    
    Responsibilities:
    - Module discovery and loading
    - Command routing
    - Dependency resolution
    - Module lifecycle management
    """
    
    # Built-in module mapping
    BUILTIN_MODULES = {
        "scene": "blender_agent.modules.scene_module.SceneModule",
        "asset_import": "blender_agent.modules.asset_import_module.AssetImportModule",
        "geometry_nodes": "blender_agent.modules.geometry_nodes_module.GeometryNodesModule",
        "material": "blender_agent.modules.material_module.MaterialModule",
        "rigging": "blender_agent.modules.rigging_module.RiggingModule",
        "animation": "blender_agent.modules.animation_module.AnimationModule",
        "camera_array": "blender_agent.modules.camera_array_module.CameraArrayModule",
        "pixel_shader": "blender_agent.modules.pixel_shader_module.PixelShaderModule",
        "lighting": "blender_agent.modules.lighting_module.LightingModule",
        "render": "blender_agent.modules.render_module.RenderModule",
        "post_process": "blender_agent.modules.post_process_module.PostProcessModule",
        "export": "blender_agent.modules.export_module.ExportModule",
        "dataset_capture": "blender_agent.modules.dataset_capture_module.DatasetCaptureModule",
        "validation": "blender_agent.modules.validation_module.ValidationModule",
        "recovery": "blender_agent.modules.recovery_module.RecoveryModule",
        "mesh_utils": "blender_agent.modules.mesh_utils_module.MeshUtilsModule",
        "unreal_export": "blender_agent.modules.unreal_export_module.UnrealExportModule",
        "gis_terrain": "blender_agent.modules.gis_terrain_module.GISTerrainModule",
        "asset_qa_lint": "blender_agent.modules.asset_qa_lint_module.AssetQALintModule",
        "pixel_synth_capture": "blender_agent.modules.pixel_synth_capture_module.PixelSynthCaptureModule",
    }
    
    def __init__(self, agent):
        """
        Initialize the registry.
        
        Args:
            agent: Parent BlenderAgent instance
        """
        self.agent = agent
        self.modules: Dict[str, BaseModule] = {}
        self._load_order: List[str] = []
    
    def load_all_modules(self, strict: bool = False):
        """
        Load all built-in modules.
        
        Args:
            strict: If True, fail on any missing module (production).
                   If False, skip missing modules and continue (testing/dev).
        """
        errors = []
        loaded_count = 0
        
        for name, module_path in self.BUILTIN_MODULES.items():
            try:
                self.load_module(name, module_path)
                loaded_count += 1
            except Exception as e:
                if strict:
                    errors.append(f"'{name}': {e}")
                else:
                    # For non-strict mode, just track but don't fail
                    self.modules[name] = None  # Mark as intentionally failed
        
        if strict and errors:
            raise RuntimeError(
                f"Registry loading failed in STRICT mode. {len(errors)}/{len(self.BUILTIN_MODULES)} "
                f"modules failed:\n" +
                "\n".join(f"  - {err}" for err in errors)
            )
        
        return loaded_count
    
    def load_module(self, name: str, module_path: str) -> bool:
        """
        Load a module by its path.
        
        Args:
            name: Registry name for the module
            module_path: Full Python path to module class
            
        Returns:
            True if loaded successfully
        """
        try:
            # Parse module path
            parts = module_path.rsplit('.', 1)
            if len(parts) != 2:
                raise ValueError(f"Invalid module path: {module_path}")
                
            module_name, class_name = parts
            
            # Import module
            module = importlib.import_module(module_name)
            module_class = getattr(module, class_name)
            
            # Validate it's a BaseModule subclass
            if not issubclass(module_class, BaseModule):
                raise TypeError(f"{class_name} is not a BaseModule subclass")
            
            # Instantiate and register
            instance = module_class(self.agent)
            self.modules[name] = instance
            self._load_order.append(name)
            
            return True
            
        except (ImportError, AttributeError) as e:
            # STRICT MODE: Hard error instead of silent None placeholder
            # This ensures we catch missing modules immediately
            raise RuntimeError(
                f"Failed to load module '{name}' from path '{module_path}': {e}\n"
                f"This is a registry error and must be fixed before execution."
            )
    
    def get_module(self, name: str) -> Optional[BaseModule]:
        """
        Get a loaded module by name.
        
        Args:
            name: Module registry name
            
        Returns:
            Module instance or None
        """
        return self.modules.get(name)
    
    def get_module_strict(self, name: str) -> BaseModule:
        """
        Get a module by name, raising hard error if not found.
        
        PRODUCTION MODE: Use this in DAG executor for guaranteed correctness.
        
        Args:
            name: Module registry name
            
        Returns:
            Module instance (guaranteed non-None)
            
        Raises:
            ValueError: If module not found or None
        """
        module = self.modules.get(name)
        if module is None:
            available = [m for m in self.modules.keys() if self.modules[m] is not None]
            raise ValueError(
                f"Module '{name}' not found or not loaded in registry.\n"
                f"Available modules: {available}"
            )
        return module
    
    def get_all_specs(self) -> Dict[str, ModuleSpec]:
        """Get specifications for all loaded modules"""
        specs = {}
        for name, module in self.modules.items():
            if module is not None:
                specs[name] = module.spec
        return specs
    
    def find_module_for_command(self, command: str) -> Optional[str]:
        """
        Find which module handles a given command.
        
        Args:
            command: Command name
            
        Returns:
            Module name or None
        """
        for name, module in self.modules.items():
            if module and module.supports_command(command):
                return name
        return None
    
    def get_capability_report(self) -> Dict:
        """Generate a report of all module capabilities"""
        report = {
            "modules": {},
            "total_commands": 0,
            "categories": {}
        }
        
        for name, module in self.modules.items():
            if module is None:
                report["modules"][name] = {"status": "not_implemented"}
                continue
                
            spec = module.spec
            report["modules"][name] = {
                "status": "loaded",
                "version": spec.version,
                "category": spec.category.value,
                "commands": list(spec.commands.keys()),
                "command_count": len(spec.commands)
            }
            report["total_commands"] += len(spec.commands)
            
            # Category aggregation
            cat = spec.category.value
            if cat not in report["categories"]:
                report["categories"][cat] = []
            report["categories"][cat].append(name)
        
        return report


# Export for type hints
__all__ = [
    'ModuleCategory',
    'CommandSpec',
    'ModuleSpec',
    'BaseModule',
    'ModuleRegistry'
]
