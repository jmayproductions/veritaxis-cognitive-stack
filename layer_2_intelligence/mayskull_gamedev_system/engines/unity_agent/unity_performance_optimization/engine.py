"""
Unity Performance Optimization Intelligence - Engine
Module #166

Main engine for generating Unity performance optimization systems.
Orchestrates all optimization generators and provides presets.
"""

from dataclasses import dataclass
from typing import Dict, Optional
import os

from generators.profiling_diagnostics import ProfilingGenerator
from generators.memory_optimization import MemoryOptimizationGenerator
from generators.graphics_optimization import GraphicsOptimizationGenerator
from generators.code_build_optimization import CodeBuildOptimizationGenerator


@dataclass
class OptimizationConfig:
    """Configuration for performance optimization systems"""
    
    # System toggles
    enable_profiling: bool = True
    enable_memory: bool = True
    enable_graphics: bool = True
    enable_code_build: bool = True
    
    # Profiling components
    performance_monitor: bool = True
    profiler_integration: bool = True
    performance_analyzer: bool = True
    
    # Memory components
    memory_manager: bool = True
    object_pool: bool = True
    leak_detector: bool = True
    
    # Graphics components
    lod_manager: bool = True
    batch_optimizer: bool = True
    shader_optimizer: bool = True
    
    # Code/Build components
    physics_optimizer: bool = True
    script_optimizer: bool = True
    build_optimizer: bool = True


# Preset configurations
PRESETS = {
    "runtime_only": OptimizationConfig(
        enable_profiling=True,
        enable_memory=True,
        enable_graphics=True,
        enable_code_build=False,
        build_optimizer=False
    ),
    "editor_only": OptimizationConfig(
        enable_profiling=False,
        enable_memory=False,
        enable_graphics=False,
        enable_code_build=True,
        performance_monitor=False,
        profiler_integration=False,
        performance_analyzer=False,
        memory_manager=False,
        object_pool=False,
        leak_detector=False,
        lod_manager=False,
        batch_optimizer=False,
        shader_optimizer=False,
        physics_optimizer=False,
        script_optimizer=False
    ),
    "profiling_only": OptimizationConfig(
        enable_profiling=True,
        enable_memory=False,
        enable_graphics=False,
        enable_code_build=False
    ),
    "memory_only": OptimizationConfig(
        enable_profiling=False,
        enable_memory=True,
        enable_graphics=False,
        enable_code_build=False
    ),
    "graphics_only": OptimizationConfig(
        enable_profiling=False,
        enable_memory=False,
        enable_graphics=True,
        enable_code_build=False
    ),
    "full": OptimizationConfig()  # All enabled
}


class UnityOptimizationEngine:
    """Main engine for generating performance optimization systems"""
    
    def __init__(self):
        self.profiling_gen = ProfilingGenerator()
        self.memory_gen = MemoryOptimizationGenerator()
        self.graphics_gen = GraphicsOptimizationGenerator()
        self.code_build_gen = CodeBuildOptimizationGenerator()
    
    def generate_optimization_systems(
        self,
        output_path: str,
        config: Optional[OptimizationConfig] = None,
        preset: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Generate performance optimization systems
        
        Args:
            output_path: Base output directory
            config: Custom configuration (overrides preset)
            preset: Preset name ("runtime_only", "editor_only", "full", etc.)
        
        Returns:
            Dictionary mapping file paths to generated C# code
        """
        
        # Use preset if specified
        if preset and preset in PRESETS:
            config = PRESETS[preset]
        elif config is None:
            config = OptimizationConfig()  # Default: all enabled
        
        files = {}
        
        # Generate profiling systems
        if config.enable_profiling:
            files.update(self._generate_profiling(output_path, config))
        
        # Generate memory systems
        if config.enable_memory:
            files.update(self._generate_memory(output_path, config))
        
        # Generate graphics systems
        if config.enable_graphics:
            files.update(self._generate_graphics(output_path, config))
        
        # Generate code/build systems
        if config.enable_code_build:
            files.update(self._generate_code_build(output_path, config))
        
        return files
    
    def _generate_profiling(self, output_path: str, config: OptimizationConfig) -> Dict[str, str]:
        """Generate profiling and diagnostics systems"""
        files = {}
        base_path = os.path.join(output_path, "Profiling")
        
        if config.performance_monitor:
            files[os.path.join(base_path, "PerformanceMonitor.cs")] = \
                self.profiling_gen.generate_performance_monitor()
        
        if config.profiler_integration:
            files[os.path.join(base_path, "ProfilerIntegration.cs")] = \
                self.profiling_gen.generate_profiler_integration()
        
        if config.performance_analyzer:
            files[os.path.join(base_path, "PerformanceAnalyzer.cs")] = \
                self.profiling_gen.generate_performance_analyzer()
        
        return files
    
    def _generate_memory(self, output_path: str, config: OptimizationConfig) -> Dict[str, str]:
        """Generate memory optimization systems"""
        files = {}
        base_path = os.path.join(output_path, "Memory")
        
        if config.memory_manager:
            files[os.path.join(base_path, "MemoryManager.cs")] = \
                self.memory_gen.generate_memory_manager()
        
        if config.object_pool:
            files[os.path.join(base_path, "ObjectPool.cs")] = \
                self.memory_gen.generate_object_pool()
        
        if config.leak_detector:
            files[os.path.join(base_path, "LeakDetector.cs")] = \
                self.memory_gen.generate_leak_detector()
        
        return files
    
    def _generate_graphics(self, output_path: str, config: OptimizationConfig) -> Dict[str, str]:
        """Generate graphics optimization systems"""
        files = {}
        base_path = os.path.join(output_path, "Graphics")
        
        if config.lod_manager:
            files[os.path.join(base_path, "LODManager.cs")] = \
                self.graphics_gen.generate_lod_manager()
        
        if config.batch_optimizer:
            files[os.path.join(base_path, "BatchOptimizer.cs")] = \
                self.graphics_gen.generate_batch_optimizer()
        
        if config.shader_optimizer:
            files[os.path.join(base_path, "ShaderOptimizer.cs")] = \
                self.graphics_gen.generate_shader_optimizer()
        
        return files
    
    def _generate_code_build(self, output_path: str, config: OptimizationConfig) -> Dict[str, str]:
        """Generate code and build optimization systems"""
        files = {}
        base_path = os.path.join(output_path, "Optimization")
        
        if config.physics_optimizer:
            files[os.path.join(base_path, "PhysicsOptimizer.cs")] = \
                self.code_build_gen.generate_physics_optimizer()
        
        if config.script_optimizer:
            files[os.path.join(base_path, "ScriptOptimizer.cs")] = \
                self.code_build_gen.generate_script_optimizer()
        
        if config.build_optimizer:
            files[os.path.join(base_path, "Editor", "BuildOptimizer.cs")] = \
                self.code_build_gen.generate_build_optimizer()
        
        return files
    
    @staticmethod
    def write_to_disk(files: Dict[str, str]) -> None:
        """Write generated files to disk"""
        for file_path, content in files.items():
            # Create directory if needed
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            # Write file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"Generated: {file_path}")
    
    @staticmethod
    def get_feature_summary(config: OptimizationConfig) -> str:
        """Get formatted summary of enabled features"""
        features = []
        
        if config.enable_profiling:
            profiling = []
            if config.performance_monitor: profiling.append("PerformanceMonitor")
            if config.profiler_integration: profiling.append("ProfilerIntegration")
            if config.performance_analyzer: profiling.append("PerformanceAnalyzer")
            features.append(f"Profiling: {', '.join(profiling)}")
        
        if config.enable_memory:
            memory = []
            if config.memory_manager: memory.append("MemoryManager")
            if config.object_pool: memory.append("ObjectPool")
            if config.leak_detector: memory.append("LeakDetector")
            features.append(f"Memory: {', '.join(memory)}")
        
        if config.enable_graphics:
            graphics = []
            if config.lod_manager: graphics.append("LODManager")
            if config.batch_optimizer: graphics.append("BatchOptimizer")
            if config.shader_optimizer: graphics.append("ShaderOptimizer")
            features.append(f"Graphics: {', '.join(graphics)}")
        
        if config.enable_code_build:
            code_build = []
            if config.physics_optimizer: code_build.append("PhysicsOptimizer")
            if config.script_optimizer: code_build.append("ScriptOptimizer")
            if config.build_optimizer: code_build.append("BuildOptimizer")
            features.append(f"Code/Build: {', '.join(code_build)}")
        
        return "\n".join(features)


def main():
    """Example usage"""
    engine = UnityOptimizationEngine()
    
    # Example 1: Full optimization suite
    print("Example 1: Full Optimization Suite")
    print("=" * 60)
    
    files = engine.generate_optimization_systems(
        output_path="Output/Example1_Full/Assets/Scripts/Performance",
        preset="full"
    )
    
    print(f"\nGenerated {len(files)} files")
    print(f"\nFeatures:")
    print(engine.get_feature_summary(PRESETS["full"]))
    
    # Example 2: Runtime only (no editor tools)
    print("\n\nExample 2: Runtime Only")
    print("=" * 60)
    
    files = engine.generate_optimization_systems(
        output_path="Output/Example2_Runtime/Assets/Scripts/Performance",
        preset="runtime_only"
    )
    
    print(f"\nGenerated {len(files)} files")
    
    # Example 3: Custom configuration
    print("\n\nExample 3: Custom Configuration")
    print("=" * 60)
    
    custom_config = OptimizationConfig(
        enable_profiling=True,
        enable_memory=True,
        enable_graphics=False,
        enable_code_build=False,
        performance_monitor=True,
        profiler_integration=False,
        performance_analyzer=True,
        memory_manager=True,
        object_pool=True,
        leak_detector=False
    )
    
    files = engine.generate_optimization_systems(
        output_path="Output/Example3_Custom/Assets/Scripts/Performance",
        config=custom_config
    )
    
    print(f"\nGenerated {len(files)} files")
    print(f"\nFeatures:")
    print(engine.get_feature_summary(custom_config))


if __name__ == "__main__":
    main()
