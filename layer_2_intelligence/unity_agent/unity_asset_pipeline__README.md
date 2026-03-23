# Unity Asset Pipeline Intelligence
## Module #165 - Advanced Asset Management

Complete Unity asset pipeline systems for modern asset management, including Addressables, AssetBundles, and advanced loading strategies.

---

## 🎯 Overview

This module generates comprehensive Unity C# asset management systems:

- **Addressables Integration** - Modern asset management with remote content delivery
- **AssetBundle Management** - Traditional bundle loading with dependency resolution  
- **Resource Loading** - Smart loading strategies with priority queues and LOD streaming

---

## 📦 Systems Generated (9 Total)

### 1. Addressables System (3 Components)

#### **AddressableLoader**
Centralized async loader with handle management
- Async/await asset loading
- Automatic handle management and reference counting
- Progress tracking and error handling
- Memory usage monitoring
- Batch loading support

#### **ContentCatalogManager**
Remote content updates and catalog management
- Check for catalog updates
- Calculate download sizes
- Download and apply updates
- Preload content by label
- Cache management

#### **AddressablePool**
Object pooling for Addressable assets
- Async pool initialization
- Auto-expanding pools
- Memory-efficient recycling
- Pool statistics tracking

---

### 2. AssetBundle System (3 Components)

#### **BundleLoader**
AssetBundle loader with dependency management
- Load bundles from disk or web
- Automatic dependency resolution
- Caching support with versioning
- Reference counting
- Memory tracking

#### **BundleBuilder** (Editor Tool)
Build AssetBundles for multiple platforms
- Multi-platform builds (Windows, Mac, Linux, Android, iOS, WebGL)
- Compression options
- Build reports with sizes
- Force rebuild and dry run modes

#### **BundleCacheManager**
Cache management and cleanup
- Automatic cache cleanup
- Size limits and monitoring
- Clear cached bundles
- Cache statistics

---

### 3. Resource Loading System (3 Components)

#### **SmartResourceLoader**
Priority-based resource loading with memory awareness
- Priority queue system (Critical, High, Normal, Low, Background)
- Memory-aware loading
- Concurrent load limiting
- Time-sliced loading
- Preloading support

#### **LODStreamingSystem**
Dynamic LOD streaming based on distance
- Distance-based LOD levels (High, Medium, Low, VeryLow)
- Automatic LOD switching
- Streaming LOD assets
- Memory optimization

#### **BackgroundLoader**
Non-blocking background asset loading
- Queue-based loading
- Progress tracking
- Scene preloading
- Batch operations

---

## 🚀 Quick Start

### Installation

```python
from unity_asset_pipeline.engine import UnityAssetPipelineEngine

# Create engine
engine = UnityAssetPipelineEngine()

# Generate full pipeline
files = engine.generate_asset_pipeline(
    output_path="MyUnityProject/Assets/Scripts/AssetPipeline",
    preset="full"
)

# Write to disk
engine.write_to_disk(files)
```

### Presets

#### **addressables_only**
Modern Addressables system
```python
files = engine.generate_asset_pipeline(
    output_path="Assets/Scripts/AssetPipeline",
    preset="addressables_only"
)
```

#### **bundles_only**
Traditional AssetBundle system
```python
files = engine.generate_asset_pipeline(
    output_path="Assets/Scripts/AssetPipeline",
    preset="bundles_only"
)
```

#### **streaming**
Dynamic LOD and background loading
```python
files = engine.generate_asset_pipeline(
    output_path="Assets/Scripts/AssetPipeline",
    preset="streaming"
)
```

#### **hybrid**
Addressables + advanced loading
```python
files = engine.generate_asset_pipeline(
    output_path="Assets/Scripts/AssetPipeline",
    preset="hybrid"
)
```

#### **full**
All systems enabled
```python
files = engine.generate_asset_pipeline(
    output_path="Assets/Scripts/AssetPipeline",
    preset="full"
)
```

---

## 📖 Usage Examples

### Example 1: Addressables Loading

```csharp
using Game.AssetPipeline;

// Load single asset
var sprite = await AddressableLoader.Instance.LoadAssetAsync<Sprite>("UI/Icons/Star");

// Load with progress tracking
var texture = await AddressableLoader.Instance.LoadAssetAsync<Texture2D>(
    "Textures/Background",
    progress => Debug.Log($"Loading: {progress * 100}%")
);

// Instantiate prefab
var player = await AddressableLoader.Instance.InstantiateAsync("Characters/Player");

// Load multiple assets
List<AudioClip> clips = await AddressableLoader.Instance.LoadAssetsAsync<AudioClip>(
    new List<string> { "Audio/Music1", "Audio/Music2", "Audio/Music3" }
);

// Release when done
AddressableLoader.Instance.ReleaseAsset("UI/Icons/Star");
AddressableLoader.Instance.ReleaseInstance(player);
```

### Example 2: Content Updates

```csharp
// Check for updates
ContentCatalogManager catalog = GetComponent<ContentCatalogManager>();
catalog.CheckForCatalogUpdates();

// Listen for events
catalog.OnDownloadSizeCalculated += (size) => {
    Debug.Log($"Update size: {size / 1024 / 1024} MB");
};

catalog.OnDownloadProgress += (progress) => {
    UpdateProgressBar(progress);
};

catalog.OnUpdateComplete += () => {
    Debug.Log("Content updated!");
};

// Manual download
await catalog.DownloadCatalogUpdates();

// Preload content by label
await catalog.PreloadContentByLabel("Level1Assets");
```

### Example 3: Object Pooling

```csharp
// Setup pool
AddressablePool bulletPool = gameObject.AddComponent<AddressablePool>();
await bulletPool.Initialize();

// Spawn from pool
GameObject bullet = bulletPool.Spawn(firePoint.position, firePoint.rotation);

// Return to pool
bulletPool.Despawn(bullet);

// Auto-despawn after delay
bulletPool.DespawnAfterDelay(bullet, 3f);

// Get statistics
PoolStats stats = bulletPool.GetStats();
Debug.Log($"Pool: {stats.ActiveCount}/{stats.TotalCount}");
```

### Example 4: AssetBundle Loading

```csharp
// Load manifest
await BundleLoader.Instance.LoadManifest("StandaloneWindows64");

// Load bundle with dependencies
AssetBundle bundle = await BundleLoader.Instance.LoadBundleAsync("characters");

// Load asset from bundle
GameObject prefab = await BundleLoader.Instance.LoadAssetAsync<GameObject>(
    "characters",
    "Player"
);

// Load all assets from bundle
Texture2D[] textures = await BundleLoader.Instance.LoadAllAssetsAsync<Texture2D>("textures");

// Unload when done
BundleLoader.Instance.UnloadBundle("characters");
```

### Example 5: Priority Loading

```csharp
using SmartResourceLoader.LoadPriority;

// Critical priority (UI, player)
await SmartResourceLoader.Instance.LoadAsync<Sprite>(
    "UI/HealthBar",
    LoadPriority.Critical
);

// High priority (nearby enemies)
await SmartResourceLoader.Instance.LoadAsync<GameObject>(
    "Enemies/Zombie",
    LoadPriority.High
);

// Normal priority (standard objects)
await SmartResourceLoader.Instance.LoadAsync<Material>(
    "Materials/Ground",
    LoadPriority.Normal
);

// Background preloading
SmartResourceLoader.Instance.PreloadAssets(new List<string> {
    "Prefabs/Tree1",
    "Prefabs/Tree2",
    "Prefabs/Rock1"
});

// Get statistics
LoaderStats stats = SmartResourceLoader.Instance.GetStats();
Debug.Log($"Queue: {stats.QueuedLoads}, Active: {stats.ActiveLoads}");
```

### Example 6: LOD Streaming

```csharp
// Add LODStreamingSystem to scene
LODStreamingSystem lodSystem = gameObject.AddComponent<LODStreamingSystem>();

// On each object with LOD
StreamableLOD lod = gameObject.AddComponent<StreamableLOD>();

// Configure LOD paths (in inspector or code)
// High LOD: "Models/Building_High"
// Medium LOD: "Models/Building_Medium"
// Low LOD: "Models/Building_Low"
// Very Low LOD: "Models/Building_VeryLow"

// System automatically switches LOD based on camera distance
// High: < 50m
// Medium: 50-100m
// Low: 100-200m
// Very Low: > 200m
```

### Example 7: Background Loading

```csharp
// Queue assets for background loading
BackgroundLoader.Instance.QueueAsset<Texture2D>("Textures/Sky", (texture) => {
    skybox.material.mainTexture = texture;
});

BackgroundLoader.Instance.QueueAsset<AudioClip>("Music/Theme", (clip) => {
    audioSource.clip = clip;
    audioSource.Play();
});

// Queue scene
BackgroundLoader.Instance.QueueScene("Level2", LoadSceneMode.Additive, () => {
    Debug.Log("Level 2 loaded!");
});

// Start loading
BackgroundLoader.Instance.StartLoading();

// Track progress
BackgroundLoader.Instance.OnProgressChanged += (progress) => {
    loadingBar.value = progress;
};

BackgroundLoader.Instance.OnLoadingComplete += () => {
    HideLoadingScreen();
};
```

---

## 🎨 Architecture Comparison

### When to Use Each System

**Addressables:**
- ✅ Modern Unity projects
- ✅ Remote content delivery
- ✅ Mobile games with DLC
- ✅ Live service games
- ✅ Easy content updates

**AssetBundles:**
- ✅ Full control over loading
- ✅ Custom CDN integration
- ✅ Legacy project migration
- ✅ Console platforms
- ✅ Precise memory management

**Resource Loading:**
- ✅ Open world games
- ✅ Large environments
- ✅ Memory-constrained platforms
- ✅ Dynamic LOD systems
- ✅ Priority-based loading

### Hybrid Approach (Recommended)

Combine systems for maximum flexibility:
- **Addressables** for DLC and remote content
- **Smart Loading** for priority management
- **LOD Streaming** for memory optimization

---

## 📊 Performance Characteristics

### Addressables

| Metric | Performance |
|--------|-------------|
| Load Time | Fast (async) |
| Memory | Efficient (ref counting) |
| Network | Built-in CDN support |
| Overhead | Low |
| Update Cost | Minimal (catalog-based) |

### AssetBundles

| Metric | Performance |
|--------|-------------|
| Load Time | Fast (with caching) |
| Memory | Manual control |
| Network | Custom implementation |
| Overhead | Minimal |
| Update Cost | Full rebuild required |

### Resource Loading

| Metric | Performance |
|--------|-------------|
| Load Time | Configurable (priority-based) |
| Memory | Intelligent (memory-aware) |
| Streaming | Dynamic LOD |
| Overhead | Low |
| Scalability | Excellent |

---

## 🔧 Configuration

### AddressableLoader Config

```csharp
// In AddressableLoader.cs, configure:
private int maxConcurrentLoads = 3;           // Max parallel loads
private long maxMemoryUsage = 1024 * 1024 * 1024;  // 1 GB limit
```

### ContentCatalogManager Config

```csharp
[SerializeField] private bool checkForUpdatesOnStartup = true;
[SerializeField] private float updateCheckInterval = 300f;  // 5 min
```

### SmartResourceLoader Config

```csharp
[SerializeField] private int maxConcurrentLoads = 3;
[SerializeField] private long maxMemoryUsage = 1024 * 1024 * 1024;
[SerializeField] private float loadTimeSlice = 0.016f;  // 16ms
```

### LODStreamingSystem Config

```csharp
[SerializeField] private float updateInterval = 0.5f;
[SerializeField] private float highLODDistance = 50f;
[SerializeField] private float mediumLODDistance = 100f;
[SerializeField] private float lowLODDistance = 200f;
[SerializeField] private int maxStreamingObjects = 50;
```

---

## 📋 Requirements

- **Unity Version:** 2020.3 LTS or newer
- **Addressables:** 1.19.0+ (for Addressables features)
- **.NET:** 4.x or .NET Standard 2.1
- **Platform:** All platforms supported

---

## 🎓 Best Practices

### Memory Management

```csharp
// Always release assets when done
AddressableLoader.Instance.ReleaseAsset(address);

// Periodic cleanup
if (Time.time - lastCleanup > 60f) {
    SmartResourceLoader.Instance.UnloadUnusedAssets();
    lastCleanup = Time.time;
}

// Monitor memory
long memory = AddressableLoader.Instance.GetMemoryUsage();
Debug.Log($"Asset memory: {memory / 1024 / 1024} MB");
```

### Loading Priorities

```csharp
// Use appropriate priorities
LoadPriority.Critical   // Player character, UI
LoadPriority.High       // Nearby enemies, important objects
LoadPriority.Normal     // Standard gameplay objects
LoadPriority.Low        // Background objects, effects
LoadPriority.Background // Preloading, optional content
```

### Error Handling

```csharp
try {
    var asset = await AddressableLoader.Instance.LoadAssetAsync<Sprite>(address);
    
    if (asset == null) {
        Debug.LogError($"Failed to load: {address}");
        // Use fallback asset
        asset = defaultSprite;
    }
} catch (Exception ex) {
    Debug.LogError($"Exception: {ex.Message}");
}
```

---

## 📊 Module Stats

- **Total Systems:** 9 asset pipeline components
- **Generated Code:** ~6,500 lines C# (full preset)
- **File Count:** 9 C# files (full preset)
- **Python Code:** ~2,800 lines

### Per-System Stats

| System | Components | Lines C# | Files |
|--------|-----------|----------|-------|
| Addressables | 3 | ~2,300 | 3 |
| AssetBundles | 3 | ~2,100 | 3 |
| Resource Loading | 3 | ~2,100 | 3 |

---

## 🐛 Troubleshooting

### Issue: Addressables not loading

**Solution:** Ensure Addressables package is installed and assets are marked as Addressable in Unity.

### Issue: Bundle load fails

**Solution:** Check bundle path and ensure manifest is loaded first with `LoadManifest()`.

### Issue: Memory warnings

**Solution:** Reduce `maxMemoryUsage` or increase release frequency. Monitor with `GetMemoryUsage()`.

### Issue: LOD not switching

**Solution:** Verify camera reference is set and distances are configured correctly.

---

## 📚 See Also

- **Module #158:** Unity Implementation Intelligence
- **Module #164:** Unity Editor Tools Intelligence  
- **Module #165:** Unity Asset Pipeline Intelligence (this module)

---

**Module #165: Unity Asset Pipeline Intelligence**
*Modern asset management. Optimized loading. Scalable delivery.*
