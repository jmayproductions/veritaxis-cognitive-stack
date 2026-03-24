"""
Unity Performance Optimization Intelligence - QUICKSTART
Module #166

Quick examples for generating performance optimization systems.
"""

from engine import UnityOptimizationEngine, OptimizationConfig, PRESETS


def example_1_full_optimization():
    """
    Example 1: Complete Performance Optimization Suite
    
    Generates all 12 optimization systems including profiling, memory,
    graphics, and build optimization tools.
    
    Use case: Production projects requiring comprehensive performance monitoring
    """
    
    print("=" * 70)
    print("EXAMPLE 1: Full Performance Optimization Suite")
    print("=" * 70)
    
    engine = UnityOptimizationEngine()
    
    # Generate all systems
    files = engine.generate_optimization_systems(
        output_path="Output/Example1_Full/Assets/Scripts/Performance",
        preset="full"
    )
    
    # Write to disk
    engine.write_to_disk(files)
    
    print(f"\n✓ Generated {len(files)} optimization systems")
    print(f"\nSystems included:")
    print(engine.get_feature_summary(PRESETS["full"]))
    
    print(f"\nUsage in Unity:")
    print("1. Copy generated files to your Unity project")
    print("2. Add PerformanceMonitor to a GameObject (press F1 to toggle)")
    print("3. Use ObjectPool.GetPool(prefab) for object pooling")
    print("4. Use LODManager for automatic LOD switching")
    print("5. Open Tools > Performance > Build Optimizer for build optimization")


def example_2_runtime_profiling():
    """
    Example 2: Runtime Profiling & Monitoring
    
    Generates runtime performance monitoring systems only (no editor tools).
    
    Use case: Live monitoring in production builds
    """
    
    print("\n" + "=" * 70)
    print("EXAMPLE 2: Runtime Profiling & Monitoring")
    print("=" * 70)
    
    engine = UnityOptimizationEngine()
    
    files = engine.generate_optimization_systems(
        output_path="Output/Example2_Runtime/Assets/Scripts/Performance",
        preset="runtime_only"
    )
    
    engine.write_to_disk(files)
    
    print(f"\n✓ Generated {len(files)} runtime systems")
    print("\nIncluded:")
    print("  • PerformanceMonitor - Real-time FPS/memory overlay")
    print("  • ProfilerIntegration - Deep profiling")
    print("  • PerformanceAnalyzer - Automated analysis")
    print("  • MemoryManager - Memory optimization")
    print("  • ObjectPool - Object pooling")
    print("  • LeakDetector - Memory leak detection")
    print("  • LODManager - Dynamic LOD")
    print("  • BatchOptimizer - Draw call reduction")
    print("  • ShaderOptimizer - Shader warmup")
    print("  • PhysicsOptimizer - Physics optimization")
    print("  • ScriptOptimizer - Script monitoring")


def example_3_editor_tools():
    """
    Example 3: Editor Optimization Tools
    
    Generates editor-only optimization tools for asset and build optimization.
    
    Use case: Development-time optimization
    """
    
    print("\n" + "=" * 70)
    print("EXAMPLE 3: Editor Optimization Tools")
    print("=" * 70)
    
    engine = UnityOptimizationEngine()
    
    files = engine.generate_optimization_systems(
        output_path="Output/Example3_Editor/Assets/Scripts/Performance",
        preset="editor_only"
    )
    
    engine.write_to_disk(files)
    
    print(f"\n✓ Generated {len(files)} editor tool")
    print("\nUsage:")
    print("1. Open Tools > Performance > Build Optimizer")
    print("2. Click 'Optimize Textures' to compress all textures")
    print("3. Click 'Optimize Audio' to compress audio files")
    print("4. Click 'Optimize Models' to optimize 3D models")
    print("5. Click 'Analyze Build Size' for size breakdown")


def example_4_profiling_only():
    """
    Example 4: Profiling & Diagnostics Only
    
    Generates only profiling systems for performance analysis.
    
    Use case: Debugging performance issues
    """
    
    print("\n" + "=" * 70)
    print("EXAMPLE 4: Profiling & Diagnostics Only")
    print("=" * 70)
    
    engine = UnityOptimizationEngine()
    
    files = engine.generate_optimization_systems(
        output_path="Output/Example4_Profiling/Assets/Scripts/Performance",
        preset="profiling_only"
    )
    
    engine.write_to_disk(files)
    
    print(f"\n✓ Generated {len(files)} profiling systems")
    print("\nExample usage:")
    print("""
// Add to scene
GameObject profiler = new GameObject("Profiler");
profiler.AddComponent<PerformanceMonitor>();
profiler.AddComponent<PerformanceAnalyzer>();

// Get performance data
PerformanceData data = PerformanceMonitor.Instance.GetPerformanceData();
Debug.Log($"FPS: {data.FPS}, Memory: {data.TotalMemoryMB} MB");

// Analyze performance
PerformanceAnalyzer.Instance.AnalyzePerformance();
""")


def example_5_memory_optimization():
    """
    Example 5: Memory Optimization Only
    
    Generates only memory management systems.
    
    Use case: Memory-constrained platforms (mobile)
    """
    
    print("\n" + "=" * 70)
    print("EXAMPLE 5: Memory Optimization Only")
    print("=" * 70)
    
    engine = UnityOptimizationEngine()
    
    files = engine.generate_optimization_systems(
        output_path="Output/Example5_Memory/Assets/Scripts/Performance",
        preset="memory_only"
    )
    
    engine.write_to_disk(files)
    
    print(f"\n✓ Generated {len(files)} memory systems")
    print("\nExample usage:")
    print("""
// Memory management
MemoryManager.Instance.ForceGarbageCollection();
MemoryStats stats = MemoryManager.Instance.GetMemoryStats();
Debug.Log($"Memory: {stats.TotalMB} MB");

// Object pooling
ObjectPool pool = ObjectPool.GetPool(enemyPrefab, initialSize: 20);
GameObject enemy = pool.Spawn(spawnPosition);
pool.Despawn(enemy); // Return to pool

// Leak detection
LeakDetector detector = gameObject.AddComponent<LeakDetector>();
detector.DetectLeaks();
""")


def example_6_graphics_optimization():
    """
    Example 6: Graphics Optimization Only
    
    Generates only graphics/rendering optimization systems.
    
    Use case: Graphics-heavy games (3D, VR)
    """
    
    print("\n" + "=" * 70)
    print("EXAMPLE 6: Graphics Optimization Only")
    print("=" * 70)
    
    engine = UnityOptimizationEngine()
    
    files = engine.generate_optimization_systems(
        output_path="Output/Example6_Graphics/Assets/Scripts/Performance",
        preset="graphics_only"
    )
    
    engine.write_to_disk(files)
    
    print(f"\n✓ Generated {len(files)} graphics systems")
    print("\nExample usage:")
    print("""
// LOD management
LODManager.Instance.SetQuality(LODQuality.High);
LODStats stats = LODManager.Instance.GetStats();

// Batch optimization
BatchOptimizer optimizer = gameObject.AddComponent<BatchOptimizer>();
optimizer.OptimizeScene();
OptimizationReport report = optimizer.GetReport();
Debug.Log($"Batches: {report.InitialBatches} → {report.OptimizedBatches}");

// Shader optimization
ShaderOptimizer.Instance.WarmupShaders();
ShaderOptimizer.Instance.AnalyzeShaderUsage();
""")


def example_7_custom_configuration():
    """
    Example 7: Custom Configuration
    
    Shows how to create a custom configuration with specific systems.
    
    Use case: Fine-grained control over which systems to include
    """
    
    print("\n" + "=" * 70)
    print("EXAMPLE 7: Custom Configuration")
    print("=" * 70)
    
    engine = UnityOptimizationEngine()
    
    # Custom config: Profiling + Memory only, selective components
    custom_config = OptimizationConfig(
        # Enable systems
        enable_profiling=True,
        enable_memory=True,
        enable_graphics=False,
        enable_code_build=False,
        
        # Profiling components
        performance_monitor=True,
        profiler_integration=False,
        performance_analyzer=True,
        
        # Memory components
        memory_manager=True,
        object_pool=True,
        leak_detector=True
    )
    
    files = engine.generate_optimization_systems(
        output_path="Output/Example7_Custom/Assets/Scripts/Performance",
        config=custom_config
    )
    
    engine.write_to_disk(files)
    
    print(f"\n✓ Generated {len(files)} custom systems")
    print(f"\nCustom configuration:")
    print(engine.get_feature_summary(custom_config))


def run_all_examples():
    """Run all examples"""
    example_1_full_optimization()
    example_2_runtime_profiling()
    example_3_editor_tools()
    example_4_profiling_only()
    example_5_memory_optimization()
    example_6_graphics_optimization()
    example_7_custom_configuration()
    
    print("\n" + "=" * 70)
    print("All examples completed!")
    print("=" * 70)


if __name__ == "__main__":
    # Run individual example or all
    import sys
    
    if len(sys.argv) > 1:
        example_num = sys.argv[1]
        {
            "1": example_1_full_optimization,
            "2": example_2_runtime_profiling,
            "3": example_3_editor_tools,
            "4": example_4_profiling_only,
            "5": example_5_memory_optimization,
            "6": example_6_graphics_optimization,
            "7": example_7_custom_configuration,
        }.get(example_num, run_all_examples)()
    else:
        run_all_examples()
