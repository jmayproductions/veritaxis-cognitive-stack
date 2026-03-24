# Unity Core Infrastructure Module

**Module #193 - Foundation for All Unity Modules**  
**Version:** 1.0.0  
**Author:** AI Assistant  
**Date:** January 3, 2026

## Overview

The Unity Core Infrastructure module provides the foundational systems that all other Unity modules depend on. This is the most critical module in the entire stack, providing:

- **Event System**: Type-safe event bus, queuing, and logging
- **Service Container**: Dependency injection and service lifecycle management
- **Shared Interfaces**: Common contracts used across all modules
- **Configuration**: Centralized config, feature flags, and module registry

## Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Event System](#event-system)
- [Service Container](#service-container)
- [Shared Interfaces](#shared-interfaces)
- [Configuration System](#configuration-system)
- [Integration Patterns](#integration-patterns)
- [Performance Guidelines](#performance-guidelines)
- [API Reference](#api-reference)

## Installation

### Step 1: Generate the Infrastructure

```bash
cd unity_core_infrastructure
python infrastructure_engine.py
```

This generates all C# files in `Generated_Infrastructure_Systems/`.

### Step 2: Copy to Unity Project

Copy the generated folders to your Unity project:

```
Assets/
└── Scripts/
    └── CoreInfrastructure/
        ├── Events/
        │   ├── EventBus.cs
        │   ├── EventQueue.cs
        │   └── EventLogger.cs
        ├── Services/
        │   ├── ServiceLocator.cs
        │   ├── DependencyInjector.cs
        │   └── ServiceLifecycle.cs
        ├── Interfaces/
        │   ├── CoreInterfaces.cs
        │   ├── SaveInterfaces.cs
        │   └── NetworkInterfaces.cs
        └── Configuration/
            ├── ConfigManager.cs
            ├── FeatureFlags.cs
            └── ModuleRegistry.cs
```

### Step 3: Bootstrap

Create a bootstrap script to initialize core systems:

```csharp
using UnityEngine;
using CoreInfrastructure.Events;
using CoreInfrastructure.Services;
using CoreInfrastructure.Configuration;

public class Bootstrap : MonoBehaviour
{
    private void Awake()
    {
        DontDestroyOnLoad(gameObject);
        
        // Initialize service locator
        ServiceLocator.Initialize();
        
        // Initialize lifecycle manager
        var lifecycle = ServiceLifecycle.Instance;
        
        // Initialize config manager
        var configManager = ConfigManager.Instance;
        
        // Initialize feature flags
        var featureFlags = FeatureFlags.Instance;
        
        // Initialize module registry
        var moduleRegistry = ModuleRegistry.Instance;
        
        Debug.Log("Core Infrastructure initialized");
    }
}
```

## Quick Start

### Event System Example

```csharp
using CoreInfrastructure.Events;
using UnityEngine;

// 1. Define an event
public class PlayerDiedEvent : BaseEvent
{
    public GameObject Player { get; }
    public string DeathCause { get; }
    
    public PlayerDiedEvent(GameObject player, string cause)
    {
        Player = player;
        DeathCause = cause;
    }
}

// 2. Subscribe to events
public class GameManager : MonoBehaviour
{
    private void OnEnable()
    {
        EventBus<PlayerDiedEvent>.Subscribe(OnPlayerDied);
    }
    
    private void OnDisable()
    {
        EventBus<PlayerDiedEvent>.Unsubscribe(OnPlayerDied);
    }
    
    private void OnPlayerDied(PlayerDiedEvent evt)
    {
        Debug.Log($"Player died: {evt.DeathCause}");
        // Handle player death
    }
}

// 3. Publish events
public class Player : MonoBehaviour
{
    public void Die(string cause)
    {
        EventBus<PlayerDiedEvent>.Publish(new PlayerDiedEvent(gameObject, cause));
    }
}
```

### Service Container Example

```csharp
using CoreInfrastructure.Services;
using UnityEngine;

// 1. Define service interface
public interface IAudioService
{
    void PlaySound(string soundName);
    void PlayMusic(string musicName);
}

// 2. Implement service
public class AudioService : BaseService, IAudioService
{
    public override string ServiceName => "AudioService";
    
    protected override void OnInitialize()
    {
        Debug.Log("Audio Service initialized");
    }
    
    protected override void OnShutdown()
    {
        Debug.Log("Audio Service shutdown");
    }
    
    public void PlaySound(string soundName)
    {
        // Play sound implementation
    }
    
    public void PlayMusic(string musicName)
    {
        // Play music implementation
    }
}

// 3. Register service
public class Startup : MonoBehaviour
{
    private void Awake()
    {
        var audioService = new AudioService();
        ServiceLocator.Register<IAudioService>(audioService);
        ServiceLifecycle.Instance.RegisterService(audioService);
    }
}

// 4. Use service with dependency injection
public class Player : InjectedMonoBehaviour
{
    [DependencyInjector.Inject]
    public IAudioService AudioService { get; set; }
    
    private void Start()
    {
        AudioService.PlaySound("player_spawn");
    }
}

// 5. Or resolve manually
public class Enemy : MonoBehaviour
{
    private void Start()
    {
        var audioService = ServiceLocator.Resolve<IAudioService>();
        audioService.PlaySound("enemy_spawn");
    }
}
```

## Event System

### EventBus - Global Event Bus

Type-safe publish/subscribe messaging system.

**Features:**
- Type-safe event publishing
- Thread-safe operations
- Automatic error handling
- Subscriber counting

**Usage:**

```csharp
// Subscribe
EventBus<HealthChangedEvent>.Subscribe(OnHealthChanged);

// Publish
EventBus<HealthChangedEvent>.Publish(new HealthChangedEvent(player, oldHealth, newHealth, maxHealth));

// Unsubscribe
EventBus<HealthChangedEvent>.Unsubscribe(OnHealthChanged);

// Get subscriber count
int count = EventBus<HealthChangedEvent>.SubscriberCount;

// Clear all subscribers (use with caution)
EventBus<HealthChangedEvent>.Clear();
```

**Best Practices:**
- Always unsubscribe in `OnDisable()` or `OnDestroy()`
- Keep event handlers lightweight
- Use specific event types instead of generic events
- Event payloads should be immutable

### EventQueue - Queued Event Processing

Process events in batches with priority and delays.

**Features:**
- Batch processing (limit events per frame)
- Priority ordering (higher priority first)
- Delayed events (execute after time)
- Frame-skipping support

**Usage:**

```csharp
// Enqueue with priority
EventQueue.Instance.Enqueue(myEvent, HandleEvent, priority: 10);

// Enqueue with delay
EventQueue.Instance.Enqueue(myEvent, HandleEvent, delay: 2f);

// Enqueue typed event (auto-publishes to EventBus)
EventQueue.Instance.Enqueue<PlayerDiedEvent>(evt, priority: 5);

// Configure processing
EventQueue.Instance.maxEventsPerFrame = 10;
EventQueue.Instance.processEveryNFrames = 1;

// Get statistics
var (queued, processed, dropped) = EventQueue.Instance.GetStatistics();
```

**When to Use:**
- Performance-critical scenarios (AI, physics)
- Rate-limiting event processing
- Scheduled/delayed events
- Batch processing for efficiency

### EventLogger - Event Debugging

Record, filter, and replay events for debugging.

**Features:**
- Automatic event recording
- Time and frame tracking
- Filtering (whitelist/blacklist)
- Event replay capability
- JSON export

**Usage:**

```csharp
// Auto-record event type
EventLogger.Instance.RecordEventType<PlayerDiedEvent>();

// Manual recording
EventLogger.Instance.RecordEvent(myEvent);

// Get all events
var allEvents = EventLogger.Instance.GetEvents();

// Filter events
var deathEvents = EventLogger.Instance.GetEventsByType("PlayerDiedEvent");
var recentEvents = EventLogger.Instance.GetEventsByTimeRange(0f, 10f);
var frameEvents = EventLogger.Instance.GetEventsByFrameRange(100, 200);

// Export to JSON
string json = EventLogger.Instance.ExportToJson();

// Print history
EventLogger.Instance.PrintHistory(maxEvents: 50);

// Configure filtering
EventLogger.Instance.AddToFilter("PlayerDiedEvent");
EventLogger.Instance.RemoveFromFilter("PlayerDiedEvent");
```

**Best Practices:**
- Enable only in development builds
- Use filtering to reduce memory usage
- Set max recorded events to prevent memory leaks
- Export logs for post-mortem debugging

## Service Container

### ServiceLocator - Service Registry

Centralized service registration and resolution.

**Features:**
- Singleton and transient services
- Factory-based registration
- Type-safe resolution
- Automatic lifetime management

**Usage:**

```csharp
// Register singleton instance
ServiceLocator.Register<IAudioService>(new AudioService());

// Register factory (singleton)
ServiceLocator.RegisterFactory<IGameManager>(() => new GameManager(), singleton: true);

// Register factory (transient - new instance each time)
ServiceLocator.RegisterFactory<IEnemy>(() => new Enemy(), singleton: false);

// Resolve service
var audioService = ServiceLocator.Resolve<IAudioService>();

// Try resolve (returns false if not found)
if (ServiceLocator.TryResolve<IAudioService>(out var service))
{
    service.PlaySound("test");
}

// Check if registered
bool isRegistered = ServiceLocator.IsRegistered<IAudioService>();

// Unregister
ServiceLocator.Unregister<IAudioService>();

// Get all registered services
Type[] services = ServiceLocator.GetRegisteredServices();
```

### DependencyInjector - Automatic Injection

Automatic dependency resolution via attributes.

**Features:**
- Property injection
- Field injection
- Method injection
- Constructor injection
- Circular dependency detection

**Usage:**

```csharp
// Property injection
public class Player : MonoBehaviour
{
    [DependencyInjector.Inject]
    public IAudioService AudioService { get; set; }
    
    [DependencyInjector.Inject(Required = false)]
    public IAnalyticsService Analytics { get; set; } // Optional
    
    private void Awake()
    {
        DependencyInjector.Inject(this);
    }
}

// Automatic injection via base class
public class Enemy : InjectedMonoBehaviour
{
    [DependencyInjector.Inject]
    public IAudioService AudioService { get; set; }
    
    // Automatically injected in Awake()
}

// Method injection
public class GameManager : MonoBehaviour
{
    [DependencyInjector.Inject]
    public void Initialize(IAudioService audio, ISaveService save)
    {
        // Called automatically with resolved dependencies
    }
    
    private void Awake()
    {
        DependencyInjector.Inject(this);
    }
}

// Constructor injection
var enemy = DependencyInjector.CreateInstance<Enemy>();
```

**Best Practices:**
- Use property injection for MonoBehaviours
- Use constructor injection for POCOs
- Mark optional dependencies with `Required = false`
- Inject in Awake(), use in Start()

### ServiceLifecycle - Lifecycle Management

Manage service initialization, updates, and shutdown.

**Features:**
- Initialize/Shutdown hooks
- Update loop management
- Automatic cleanup on quit
- Lifecycle ordering

**Usage:**

```csharp
// Create service with lifecycle
public class MyService : BaseService, IUpdatableService
{
    public override string ServiceName => "MyService";
    public int UpdatePriority => 0;
    
    protected override void OnInitialize()
    {
        // Setup service
    }
    
    protected override void OnShutdown()
    {
        // Cleanup service
    }
    
    public void Update()
    {
        // Called every frame
    }
}

// Register with lifecycle manager
var service = new MyService();
ServiceLifecycle.Instance.RegisterService(service);

// Initialize all services
ServiceLifecycle.Instance.InitializeAll();

// Shutdown all services
ServiceLifecycle.Instance.ShutdownAll();

// Get all services
IService[] services = ServiceLifecycle.Instance.GetServices();
```

## Shared Interfaces

### Core Interfaces

**IDamageable** - Entities that can take damage

```csharp
public class Enemy : MonoBehaviour, IDamageable
{
    public float Health { get; private set; } = 100f;
    public float MaxHealth => 100f;
    public bool IsAlive => Health > 0f;
    
    public void TakeDamage(float damage, GameObject source = null, string damageType = "Physical")
    {
        Health -= damage;
        if (Health <= 0f) Kill();
    }
    
    public void Heal(float amount)
    {
        Health = Mathf.Min(Health + amount, MaxHealth);
    }
    
    public void Kill()
    {
        // Death logic
        Destroy(gameObject);
    }
}
```

**IInteractable** - Objects that can be interacted with

```csharp
public class Door : MonoBehaviour, IInteractable
{
    public bool CanInteract => !isLocked;
    public string InteractionPrompt => "Press E to open";
    public float InteractionRange => 2f;
    
    private bool isLocked = false;
    
    public bool Interact(GameObject interactor)
    {
        if (!CanInteract) return false;
        
        // Open door logic
        return true;
    }
    
    public void OnInteractionHighlight()
    {
        // Show highlight effect
    }
    
    public void OnInteractionUnhighlight()
    {
        // Hide highlight effect
    }
}
```

**IPoolable** - Objects for object pooling

```csharp
public class Bullet : MonoBehaviour, IPoolable
{
    public bool IsPooled { get; set; }
    
    public void OnSpawnFromPool()
    {
        // Reset state
        gameObject.SetActive(true);
    }
    
    public void OnReturnToPool()
    {
        // Cleanup
        gameObject.SetActive(false);
    }
}
```

**IUpdatable** - Custom update management

```csharp
public class AIController : MonoBehaviour, IUpdatable
{
    public bool IsActive => enabled;
    public int UpdatePriority => 10; // Higher = earlier
    
    public void OnUpdate(float deltaTime)
    {
        // AI logic
    }
}
```

### Save Interfaces

**ISaveable** - Saveable game state

```csharp
public class Player : MonoBehaviour, ISaveable
{
    public string SaveId => "player";
    public int SaveVersion => 1;
    
    public string Save()
    {
        var data = new PlayerSaveData { health = health, position = transform.position };
        return JsonUtility.ToJson(data);
    }
    
    public void Load(string data, int version)
    {
        var saveData = JsonUtility.FromJson<PlayerSaveData>(data);
        health = saveData.health;
        transform.position = saveData.position;
    }
}
```

### Network Interfaces

**INetworkSyncable** - Network state synchronization

```csharp
public class NetworkPlayer : MonoBehaviour, INetworkSyncable
{
    public uint NetworkId { get; private set; }
    public bool IsSyncing { get; private set; }
    
    public byte[] SerializeState()
    {
        // Serialize player state
        return stateData;
    }
    
    public void DeserializeState(byte[] data)
    {
        // Apply received state
    }
    
    public void OnSyncStart() { IsSyncing = true; }
    public void OnSyncStop() { IsSyncing = false; }
}
```

## Configuration System

### ConfigManager - Centralized Configuration

**Features:**
- JSON and ScriptableObject support
- Hot reload (editor only)
- Automatic validation
- Type-safe access

**Usage:**

```csharp
// Define config class
[Serializable]
public class GameConfig
{
    public string GameVersion = "1.0.0";
    public int TargetFrameRate = 60;
    public float MasterVolume = 1.0f;
}

// Load configuration
var gameConfig = ConfigManager.Instance.Load<GameConfig>("game_config");

// Get loaded config
var config = ConfigManager.Instance.Get<GameConfig>();

// Set config value
ConfigManager.Instance.Set<GameConfig>("TargetFrameRate", 120);

// Save config
ConfigManager.Instance.Save("game_config", gameConfig);

// Load ScriptableObject
var graphicsConfig = ConfigManager.Instance.LoadScriptableObject<GraphicsConfig>("Configs/Graphics");

// Reload from disk
ConfigManager.Instance.Reload<GameConfig>("game_config");
```

### FeatureFlags - Feature Toggles

**Features:**
- A/B testing support
- Gradual rollout (percentage-based)
- User whitelisting
- Runtime toggle

**Usage:**

```csharp
// Register flags
FeatureFlags.Register("new_ui", false, "New UI system");
FeatureFlags.Register("beta_feature", false, "Beta feature");

// Check if enabled
if (FeatureFlags.IsEnabled("new_ui"))
{
    // Use new UI
}

// Enable/disable
FeatureFlags.Enable("new_ui");
FeatureFlags.Disable("new_ui");

// Gradual rollout (10% of users)
FeatureFlags.EnableForPercentage("beta_feature", 10f);

// Enable for specific users
FeatureFlags.EnableForUsers("beta_feature", "user1", "user2", "user3");

// Get all flags
var flags = FeatureFlags.GetAllFlags();

// Reset to default
FeatureFlags.Reset("new_ui");
FeatureFlags.ResetAll();
```

### ModuleRegistry - Module Management

**Features:**
- Dependency resolution
- Topological sorting
- Version checking
- Initialization ordering

**Usage:**

```csharp
// Define module
public class CombatModule : IModule
{
    public ModuleInfo Info { get; } = new ModuleInfo
    {
        Name = "Combat",
        Version = "1.0.0",
        ModuleNumber = 189,
        Dependencies = new List<string> { "CoreInfrastructure" }
    };
    
    public void Initialize()
    {
        Debug.Log("Combat module initialized");
    }
    
    public void Shutdown()
    {
        Debug.Log("Combat module shutdown");
    }
}

// Register module
var combatModule = new CombatModule();
ModuleRegistry.Register(combatModule);

// Initialize all modules (dependency order)
ModuleRegistry.InitializeAll();

// Get module
var combat = ModuleRegistry.GetModule<CombatModule>("Combat");

// Check status
bool isRegistered = ModuleRegistry.IsRegistered("Combat");
bool isInitialized = ModuleRegistry.IsInitialized("Combat");

// Shutdown all modules
ModuleRegistry.ShutdownAll();
```

## Integration Patterns

### Pattern 1: Event-Driven Architecture

```csharp
// Producer
public class Player : MonoBehaviour
{
    public void TakeDamage(float damage)
    {
        health -= damage;
        EventBus<HealthChangedEvent>.Publish(new HealthChangedEvent(gameObject, oldHealth, health, maxHealth));
    }
}

// Consumer
public class HealthUI : MonoBehaviour
{
    private void OnEnable()
    {
        EventBus<HealthChangedEvent>.Subscribe(OnHealthChanged);
    }
    
    private void OnHealthChanged(HealthChangedEvent evt)
    {
        UpdateHealthBar(evt.NewHealth, evt.MaxHealth);
    }
}
```

### Pattern 2: Service-Based Architecture

```csharp
// Define service
public interface IInventoryService
{
    void AddItem(Item item);
    void RemoveItem(Item item);
    Item[] GetItems();
}

// Implement service
public class InventoryService : BaseService, IInventoryService
{
    private List<Item> items = new List<Item>();
    
    public override string ServiceName => "Inventory";
    
    protected override void OnInitialize() { }
    protected override void OnShutdown() { items.Clear(); }
    
    public void AddItem(Item item) => items.Add(item);
    public void RemoveItem(Item item) => items.Remove(item);
    public Item[] GetItems() => items.ToArray();
}

// Use service
public class Player : InjectedMonoBehaviour
{
    [DependencyInjector.Inject]
    public IInventoryService Inventory { get; set; }
    
    private void CollectItem(Item item)
    {
        Inventory.AddItem(item);
    }
}
```

### Pattern 3: Configuration-Driven Design

```csharp
// Define config
[Serializable]
public class EnemyConfig
{
    public float Health = 100f;
    public float Speed = 5f;
    public float Damage = 10f;
}

// Use config
public class Enemy : MonoBehaviour
{
    private EnemyConfig config;
    
    private void Start()
    {
        config = ConfigManager.Instance.Get<EnemyConfig>();
        ApplyConfig();
    }
    
    private void ApplyConfig()
    {
        health = config.Health;
        speed = config.Speed;
        damage = config.Damage;
    }
}
```

## Performance Guidelines

### Event System Performance

- **EventBus**: O(n) publish time where n = subscribers. Thread-safe with locks.
- **EventQueue**: O(n log n) sort time per frame. Use for batch processing.
- **EventLogger**: O(1) record, O(n) filter. Disable in production builds.

**Optimization Tips:**
- Unsubscribe unused handlers
- Use EventQueue for high-frequency events
- Keep event payloads small (< 1KB)
- Avoid boxing value types in events

### Service Container Performance

- **ServiceLocator**: O(1) resolution for singletons (cached)
- **DependencyInjector**: Uses reflection (inject once, not per-frame)
- **ServiceLifecycle**: O(n) update per frame

**Optimization Tips:**
- Cache resolved services when possible
- Use singleton services for frequently accessed services
- Inject dependencies in Awake(), not every frame
- Minimize service dependency chains

### Memory Management

- **EventBus**: ~24 bytes per subscriber
- **EventQueue**: ~64 bytes per queued event
- **EventLogger**: ~200 bytes per logged event (configure max size)
- **ServiceLocator**: ~48 bytes per registered service

## API Reference

### Event System

```csharp
// EventBus<T>
static void Subscribe(Action<T> handler)
static void Unsubscribe(Action<T> handler)
static void Publish(T evt)
static void Clear()
static int SubscriberCount { get; }

// EventQueue
void Enqueue(IEvent evt, Action<IEvent> handler, int priority = 0, float delay = 0f)
void Enqueue<T>(T evt, int priority = 0, float delay = 0f)
void Clear()
(int queued, int processed, int dropped) GetStatistics()

// EventLogger
void RecordEvent<T>(T evt)
void RecordEventType<T>()
List<EventRecord> GetEvents(Func<EventRecord, bool> filter = null)
List<EventRecord> GetEventsByType(string eventType)
string ExportToJson()
void Clear()
```

### Service Container

```csharp
// ServiceLocator
static void Register<TService>(TService instance)
static void RegisterFactory<TService>(Func<TService> factory, bool singleton = false)
static TService Resolve<TService>()
static bool TryResolve<TService>(out TService service)
static bool IsRegistered<TService>()
static void Unregister<TService>()

// DependencyInjector
static void Inject(object target)
static T CreateInstance<T>()

// ServiceLifecycle
void RegisterService(IService service)
void UnregisterService(IService service)
void InitializeAll()
void ShutdownAll()
IService[] GetServices()
```

### Configuration

```csharp
// ConfigManager
T Load<T>(string configName)
T LoadScriptableObject<T>(string resourcePath)
void Save<T>(string configName, T config)
T Get<T>()
bool Set<T>(string path, object value)
void Reload<T>(string configName)

// FeatureFlags
static void Register(string flagName, bool defaultValue, string description = "")
static bool IsEnabled(string flagName)
static void Enable(string flagName)
static void Disable(string flagName)
static void EnableForPercentage(string flagName, float percentage)

// ModuleRegistry
static void Register(IModule module)
static void InitializeAll()
static void ShutdownAll()
static T GetModule<T>(string moduleName)
static bool IsRegistered(string moduleName)
```

## Troubleshooting

### Common Issues

**Issue**: Events not received
- Check subscription is active
- Verify event type matches exactly
- Ensure Subscribe() called before Publish()

**Issue**: Service not resolved
- Verify service is registered
- Check registration type matches resolution type
- Ensure ServiceLocator.Initialize() was called

**Issue**: Dependency injection not working
- Verify [Inject] attribute is present
- Check DependencyInjector.Inject() is called
- Ensure service is registered before injection

**Issue**: Config not loading
- Check file path is correct
- Verify JSON format is valid
- Ensure config class is [Serializable]

## Dependencies

- **Unity Version**: 2020.3 or later
- **External Packages**: None (pure C#)
- **Platform Support**: All Unity platforms

## License

Part of the Ultimate Autonomous Creative Income System.  
Module #193 - Core Infrastructure

---

*For questions or issues, refer to the module documentation or contact the module maintainer.*
