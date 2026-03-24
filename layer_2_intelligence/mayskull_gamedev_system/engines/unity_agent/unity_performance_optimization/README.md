# Unity Performance Optimization Intelligence

**Module #166** - Comprehensive performance optimization and profiling systems for Unity games.

## Overview

This module generates complete performance optimization systems for Unity projects, including real-time profiling, memory management, graphics optimization, and build size reduction tools. Perfect for shipping production-ready games with optimal performance across all platforms.

## Systems Generated

### 1. Profiling & Diagnostics (3 systems)
- **PerformanceMonitor** - Real-time FPS counter, frame time analysis, memory tracking with visual overlay
- **ProfilerIntegration** - Deep profiling with Unity Profiler API, custom samplers, performance logging
- **PerformanceAnalyzer** - Automated bottleneck detection, performance recommendations, report generation

### 2. Memory Optimization (3 systems)
- **MemoryManager** - Memory monitoring, garbage collection control, automatic cleanup
- **ObjectPool** - Generic object pooling system with prewarming and auto-expansion
- **LeakDetector** - Memory leak detection, object tracking, automated reporting

### 3. Graphics & Rendering (3 systems)
- **LODManager** - Dynamic Level of Detail management with quality presets
- **BatchOptimizer** - Draw call reduction through batching, mesh combining, material sharing
- **ShaderOptimizer** - Shader variant preloading, warmup, usage analysis

### 4. Code & Build Optimization (3 systems)
- **PhysicsOptimizer** - Physics timestep optimization, collider management
- **ScriptOptimizer** - Script performance monitoring, Update() call tracking
- **BuildOptimizer** (Editor) - Asset compression, build size analysis, import settings optimization

**Total: 12 optimization systems** generating ~7,500 lines of production-ready C# code.

## Quick Start

### Installation

```python
from engine import UnityOptimizationEngine

engine = UnityOptimizationEngine()

# Generate full optimization suite
files = engine.generate_optimization_systems(
    output_path="Assets/Scripts/Performance",
    preset="full"
)

# Write to disk
engine.write_to_disk(files)
```

### Presets

- **`full`** - All 12 systems (recommended for production)
- **`runtime_only`** - Runtime systems only (no editor tools)
- **`editor_only`** - Editor tools only (build optimization)
- **`profiling_only`** - Profiling systems only (3 systems)
- **`memory_only`** - Memory systems only (3 systems)
- **`graphics_only`** - Graphics systems only (3 systems)

## Usage Examples

### Example 1: Real-Time Performance Monitoring

```csharp
using Game.Performance;

// Add to scene
public class GameManager : MonoBehaviour
{
    void Start()
    {
        // Add performance monitor (press F1 to toggle overlay)
        gameObject.AddComponent<PerformanceMonitor>();
        
        // Add analyzer for automated recommendations
        gameObject.AddComponent<PerformanceAnalyzer>();
    }
}

// Get performance data
PerformanceData data = PerformanceMonitor.Instance.GetPerformanceData();
Debug.Log($"FPS: {data.FPS:F1}, Memory: {data.TotalMemoryMB} MB");

// Performance monitor shows:
// - Current/Avg/Min/Max FPS
// - Frame time (ms)
// - Total/Mono/GFX memory usage
// - Draw calls and batches
// - System info (GPU, VRAM, resolution)
```

### Example 2: Memory Management

```csharp
using Game.Performance;

// Memory monitoring
MemoryManager.Instance.OnMemoryWarning += (level) =>
{
    if (level == MemoryWarningLevel.Critical)
    {
        // Emergency cleanup
        MemoryManager.Instance.ForceCleanup();
    }
};

// Get memory stats
MemoryStats stats = MemoryManager.Instance.GetMemoryStats();
Debug.Log($"Memory: {stats.TotalMB} MB / {stats.PeakMemory / 1024 / 1024} MB peak");

// Force garbage collection when needed
MemoryManager.Instance.ForceGarbageCollection();

// Unload unused assets
MemoryManager.Instance.UnloadUnusedAssets();
```

### Example 3: Object Pooling

```csharp
using Game.Performance;

// Create pool
ObjectPool pool = ObjectPool.GetPool(bulletPrefab, initialSize: 50);

// Spawn from pool
GameObject bullet = pool.Spawn(spawnPosition, spawnRotation);

// Return to pool
pool.Despawn(bullet);

// Or return after delay
pool.DespawnAfter(bullet, 3f);

// Get pool stats
PoolStats stats = pool.GetStats();
Debug.Log($"{stats.PrefabName}: {stats.Active}/{stats.Total} active");
```

### Example 4: LOD Management

```csharp
using Game.Performance;

// Set LOD quality
LODManager.Instance.SetQuality(LODQuality.High);

// Custom distance thresholds
LODManager.Instance.SetDistances(
    high: 50f,
    medium: 100f,
    low: 200f,
    cull: 500f
);

// Get LOD stats
LODStats stats = LODManager.Instance.GetStats();
Debug.Log($"LOD: {stats.HighLOD} high, {stats.MediumLOD} med, {stats.Culled} culled");

// Add ManagedLODObject to game objects
public class Tree : MonoBehaviour
{
    void Start()
    {
        ManagedLODObject lod = gameObject.AddComponent<ManagedLODObject>();
        // Assign LOD meshes in inspector
    }
}
```

### Example 5: Batch Optimization

```csharp
using Game.Performance;

// Optimize scene
BatchOptimizer optimizer = new GameObject("BatchOptimizer").AddComponent<BatchOptimizer>();
optimizer.OptimizeScene();

// Get report
OptimizationReport report = optimizer.GetReport();
Debug.Log($"Draw calls: {report.InitialBatches} → {report.OptimizedBatches}");
Debug.Log($"Improvement: {report.ImprovementPercent:F1}%");

// Optimizations performed:
// - Static batching
// - Mesh combining
// - Material sharing
// - GPU instancing
```

### Example 6: Physics Optimization

```csharp
using Game.Performance;

// Optimize physics
PhysicsOptimizer optimizer = new GameObject("PhysicsOptimizer").AddComponent<PhysicsOptimizer>();

// Get physics stats
PhysicsStats stats = optimizer.GetStats();
Debug.Log($"Physics: {stats.ActiveRigidbodies} RBs, {stats.PhysicsTime:F2}ms");

// Check budget
if (optimizer.IsPhysicsBudgetExceeded())
{
    Debug.LogWarning("Physics budget exceeded!");
}
```

### Example 7: Memory Leak Detection

```csharp
using Game.Performance;

// Add leak detector
LeakDetector detector = gameObject.AddComponent<LeakDetector>();

// Listen for leaks
detector.OnLeaksDetected += (leaks) =>
{
    foreach (var leak in leaks)
    {
        Debug.LogWarning($"Leak: {leak.Type} +{leak.Delta} objects");
    }
};

// Manual detection
detector.DetectLeaks();
List<LeakReport> leaks = detector.GetLeaks();
```

### Example 8: Profiler Integration

```csharp
using Game.Performance;

// Custom profiler samples
ProfilerIntegration.BeginSample("MyExpensiveOperation");
// ... expensive code ...
ProfilerIntegration.EndSample();

// Get profiler snapshot
ProfilerIntegration profiler = GetComponent<ProfilerIntegration>();
ProfilerSnapshot snapshot = profiler.GetSnapshot();
Debug.Log($"CPU: {snapshot.CPUTime}ms, GPU: {snapshot.GPUTime}ms");

// Profile duration
List<ProfilerSnapshot> snapshots = profiler.ProfileDuration(10f);
```

### Example 9: Performance Analysis

```csharp
using Game.Performance;

// Automated analysis
PerformanceAnalyzer analyzer = GetComponent<PerformanceAnalyzer>();

analyzer.OnAnalysisComplete += (issues) =>
{
    foreach (var issue in issues)
    {
        Debug.LogWarning($"[{issue.Severity}] {issue.Description}");
        Debug.Log($"  → {issue.Recommendation}");
    }
};

// Analyze detects:
// - Low FPS (< 30, < 45)
// - High CPU time (> 16ms)
// - High GPU time (> 16ms)
// - High memory usage (> 512 MB)
// - Memory leaks
// - Excessive draw calls (> 1000, > 2000)
```

### Example 10: Build Optimization (Editor)

```csharp
// In Unity Editor:
// 1. Open Tools > Performance > Build Optimizer
// 2. Click "Optimize Textures"
//    - Enables compression
//    - Limits max size to 2048
//    - Disables read/write
//    - Enables mipmaps
// 3. Click "Optimize Audio"
//    - Compresses to Vorbis
//    - Streams music
//    - Loads SFX in memory
// 4. Click "Optimize Models"
//    - Disables read/write
//    - Optimizes mesh
//    - Strips unused features
// 5. Click "Analyze Build Size"
//    - Shows size breakdown
//    - Provides recommendations
```

## Performance Characteristics

### Profiling Systems

| System | CPU Impact | Memory | Features |
|--------|-----------|--------|----------|
| PerformanceMonitor | < 0.5ms | ~1 MB | FPS counter, memory tracking, visual overlay |
| ProfilerIntegration | < 0.1ms | < 1 MB | Custom samplers, profiler stats, logging |
| PerformanceAnalyzer | < 1ms | ~2 MB | Automated analysis, recommendations |

### Memory Systems

| System | Memory Overhead | GC Impact | Benefits |
|--------|----------------|-----------|----------|
| MemoryManager | ~1 MB | Reduces GC | Auto-GC, asset unloading, monitoring |
| ObjectPool | ~100 KB/pool | Eliminates GC | 10-100x faster spawning |
| LeakDetector | ~2 MB | None | Early leak detection |

### Graphics Systems

| System | Draw Call Reduction | CPU Impact | Use Case |
|--------|-------------------|-----------|----------|
| LODManager | N/A | < 0.5ms | Distant objects |
| BatchOptimizer | 30-70% | One-time | Static scenes |
| ShaderOptimizer | N/A | One-time | Startup hitches |

## Configuration

### OptimizationConfig

```python
from engine import OptimizationConfig

config = OptimizationConfig(
    # System toggles
    enable_profiling=True,
    enable_memory=True,
    enable_graphics=True,
    enable_code_build=True,
    
    # Individual components
    performance_monitor=True,
    profiler_integration=True,
    performance_analyzer=True,
    memory_manager=True,
    object_pool=True,
    leak_detector=True,
    lod_manager=True,
    batch_optimizer=True,
    shader_optimizer=True,
    physics_optimizer=True,
    script_optimizer=True,
    build_optimizer=True
)
```

## Requirements

- **Unity Version**: 2020.3 or later
- **Scripting Backend**: Mono or IL2CPP
- **.NET**: .NET Standard 2.1
- **Packages**: None required (uses Unity core APIs)

## Best Practices

### 1. Performance Monitoring
- Enable PerformanceMonitor in development builds
- Use F1 key to toggle overlay
- Monitor FPS drops during gameplay
- Check memory usage trends

### 2. Memory Optimization
- Use ObjectPool for frequently spawned objects (bullets, effects)
- Set memory warning thresholds based on target platform
- Run LeakDetector before major releases
- Force GC during scene transitions

### 3. Graphics Optimization
- Use LODManager for open world games
- Run BatchOptimizer on static scenes
- Warm up shaders at startup
- Enable GPU instancing on materials

### 4. Physics Optimization
- Set fixed timestep to 0.02 (50 Hz) or 0.016 (60 Hz)
- Use primitive colliders instead of MeshColliders
- Put distant Rigidbodies to sleep
- Disable colliders on inactive objects

### 5. Build Optimization
- Run BuildOptimizer before each release
- Compress textures (target < 50% of build size)
- Stream music files
- Optimize models (disable read/write)

## Module Statistics

- **Generated C# Code**: ~7,500 lines
- **Python Generator Code**: ~3,200 lines
- **Systems**: 12 complete optimization systems
- **Presets**: 6 configuration presets
- **Examples**: 10 usage examples
- **File Count**: 12 C# files + 5 Python files

## Platform Compatibility

| Platform | Runtime Systems | Editor Tools | Notes |
|----------|----------------|--------------|-------|
| Windows | ✅ | ✅ | Full support |
| Mac | ✅ | ✅ | Full support |
| Linux | ✅ | ✅ | Full support |
| Android | ✅ | N/A | Mobile optimizations |
| iOS | ✅ | N/A | Mobile optimizations |
| WebGL | ✅ | N/A | Limited profiling |
| Consoles | ✅ | N/A | Platform-specific |

## Integration with Other Modules

- **Module #158** (Unity Implementation) - Core Unity systems
- **Module #160** (Unity Multiplayer) - Network performance
- **Module #162** (Unity Advanced Mechanics) - Gameplay systems
- **Module #165** (Unity Asset Pipeline) - Asset loading optimization

## Troubleshooting

### High CPU Usage
- Check Update() call count with ScriptOptimizer
- Reduce physics timestep frequency
- Lower LOD quality settings
- Profile with ProfilerIntegration

### High Memory Usage
- Enable MemoryManager auto-GC
- Use ObjectPool for spawned objects
- Run LeakDetector to find leaks
- Unload unused assets

### Low FPS
- Check PerformanceAnalyzer recommendations
- Enable LODManager for distance culling
- Run BatchOptimizer to reduce draw calls
- Lower quality settings

### Shader Hitches
- Use ShaderOptimizer.WarmupShaders() at startup
- Create ShaderVariantCollection for current scene
- Preload shaders during loading screens

## License

Generated code is free to use in commercial and non-commercial projects.

---

**Module #166: Unity Performance Optimization Intelligence**  
*Generated systems for optimal Unity game performance*
