# Unity Core Infrastructure - Quick Reference Card

## Module #193 - Essential APIs

---

## Event System

### EventBus<T>
```csharp
// Subscribe
EventBus<MyEvent>.Subscribe(OnMyEvent);

// Publish
EventBus<MyEvent>.Publish(new MyEvent(data));

// Unsubscribe
EventBus<MyEvent>.Unsubscribe(OnMyEvent);

// Clear all
EventBus<MyEvent>.Clear();

// Get count
int count = EventBus<MyEvent>.SubscriberCount;
```

### EventQueue
```csharp
// Enqueue with priority
EventQueue.Instance.Enqueue(evt, handler, priority: 10);

// Enqueue with delay
EventQueue.Instance.Enqueue(evt, handler, delay: 2f);

// Configure
EventQueue.Instance.maxEventsPerFrame = 10;
EventQueue.Instance.processEveryNFrames = 1;
```

### EventLogger
```csharp
// Record event type
EventLogger.Instance.RecordEventType<MyEvent>();

// Get events
var events = EventLogger.Instance.GetEvents();
var filtered = EventLogger.Instance.GetEventsByType("MyEvent");

// Export
string json = EventLogger.Instance.ExportToJson();
```

---

## Service Container

### ServiceLocator
```csharp
// Register singleton
ServiceLocator.Register<IService>(new MyService());

// Register factory
ServiceLocator.RegisterFactory<IService>(() => new MyService(), singleton: true);

// Resolve
var service = ServiceLocator.Resolve<IService>();

// Try resolve
if (ServiceLocator.TryResolve<IService>(out var svc)) { }

// Check registered
bool exists = ServiceLocator.IsRegistered<IService>();
```

### DependencyInjector
```csharp
// Property injection
public class MyClass : MonoBehaviour
{
    [DependencyInjector.Inject]
    public IService Service { get; set; }
    
    void Awake() => DependencyInjector.Inject(this);
}

// Auto injection
public class MyClass : InjectedMonoBehaviour
{
    [DependencyInjector.Inject]
    public IService Service { get; set; }
    // Auto-injected in Awake
}

// Create with injection
var instance = DependencyInjector.CreateInstance<MyClass>();
```

### ServiceLifecycle
```csharp
// Register service
var service = new MyService();
ServiceLifecycle.Instance.RegisterService(service);

// Initialize all
ServiceLifecycle.Instance.InitializeAll();

// Shutdown all
ServiceLifecycle.Instance.ShutdownAll();
```

---

## Interfaces

### IDamageable
```csharp
public class Enemy : MonoBehaviour, IDamageable
{
    public float Health { get; private set; }
    public float MaxHealth => 100f;
    public bool IsAlive => Health > 0f;
    
    public void TakeDamage(float damage, GameObject source = null, string damageType = "Physical") { }
    public void Heal(float amount) { }
    public void Kill() { }
}
```

### IInteractable
```csharp
public class Door : MonoBehaviour, IInteractable
{
    public bool CanInteract => true;
    public string InteractionPrompt => "Press E";
    public float InteractionRange => 2f;
    
    public bool Interact(GameObject interactor) { return true; }
    public void OnInteractionHighlight() { }
    public void OnInteractionUnhighlight() { }
}
```

### ISaveable
```csharp
public class Player : MonoBehaviour, ISaveable
{
    public string SaveId => "player";
    public int SaveVersion => 1;
    
    public string Save() { return JsonUtility.ToJson(data); }
    public void Load(string data, int version) { }
}
```

---

## Configuration

### ConfigManager
```csharp
// Load config
var config = ConfigManager.Instance.Load<GameConfig>("game_config");

// Get config
var config = ConfigManager.Instance.Get<GameConfig>();

// Set value
ConfigManager.Instance.Set<GameConfig>("Volume", 0.8f);

// Save
ConfigManager.Instance.Save("game_config", config);

// Reload
ConfigManager.Instance.Reload<GameConfig>("game_config");
```

### FeatureFlags
```csharp
// Register
FeatureFlags.Register("new_ui", false, "New UI system");

// Check enabled
if (FeatureFlags.IsEnabled("new_ui")) { }

// Enable/Disable
FeatureFlags.Enable("new_ui");
FeatureFlags.Disable("new_ui");

// Gradual rollout (10%)
FeatureFlags.EnableForPercentage("beta", 10f);

// User whitelist
FeatureFlags.EnableForUsers("beta", "user1", "user2");
```

### ModuleRegistry
```csharp
// Define module
public class MyModule : IModule
{
    public ModuleInfo Info { get; } = new ModuleInfo
    {
        Name = "MyModule",
        Version = "1.0.0",
        Dependencies = new List<string> { "CoreInfrastructure" }
    };
    
    public void Initialize() { }
    public void Shutdown() { }
}

// Register
ModuleRegistry.Register(new MyModule());

// Initialize all
ModuleRegistry.InitializeAll();

// Get module
var module = ModuleRegistry.GetModule<MyModule>("MyModule");
```

---

## Common Patterns

### Bootstrap Pattern
```csharp
public class Bootstrap : MonoBehaviour
{
    void Awake()
    {
        DontDestroyOnLoad(gameObject);
        InitializeInfrastructure();
    }
    
    void InitializeInfrastructure()
    {
        ServiceLocator.Initialize();
        var config = ConfigManager.Instance.Load<GameConfig>("game");
        FeatureFlags.Register("new_features", false);
        ModuleRegistry.InitializeAll();
    }
}
```

### Event Pattern
```csharp
// Define event
public class DamageEvent : BaseEvent
{
    public GameObject Target { get; }
    public float Damage { get; }
    public DamageEvent(GameObject target, float damage)
    {
        Target = target;
        Damage = damage;
    }
}

// Publisher
public class Weapon : MonoBehaviour
{
    void DealDamage(GameObject target, float damage)
    {
        EventBus<DamageEvent>.Publish(new DamageEvent(target, damage));
    }
}

// Subscriber
public class DamageIndicator : MonoBehaviour
{
    void OnEnable() => EventBus<DamageEvent>.Subscribe(OnDamage);
    void OnDisable() => EventBus<DamageEvent>.Unsubscribe(OnDamage);
    void OnDamage(DamageEvent evt) { /* Show damage */ }
}
```

### Service Pattern
```csharp
// Define interface
public interface IAudioService
{
    void PlaySound(string name);
    void PlayMusic(string name);
}

// Implement
public class AudioService : BaseService, IAudioService
{
    public override string ServiceName => "Audio";
    protected override void OnInitialize() { }
    protected override void OnShutdown() { }
    
    public void PlaySound(string name) { /* Play */ }
    public void PlayMusic(string name) { /* Play */ }
}

// Register
var audio = new AudioService();
ServiceLocator.Register<IAudioService>(audio);
ServiceLifecycle.Instance.RegisterService(audio);

// Use
public class Player : InjectedMonoBehaviour
{
    [DependencyInjector.Inject]
    public IAudioService Audio { get; set; }
    
    void Jump() => Audio.PlaySound("jump");
}
```

---

## Performance Tips

1. **EventBus**: Unsubscribe when done, avoid excessive subscribers
2. **ServiceLocator**: Cache resolved services, don't resolve every frame
3. **DependencyInjector**: Inject once in Awake, not repeatedly
4. **EventQueue**: Use for batch processing, configure limits
5. **EventLogger**: Disable in production builds
6. **ConfigManager**: Load configs at startup, not during gameplay

---

## Common Mistakes to Avoid

❌ **Don't**: Subscribe to events without unsubscribing
✅ **Do**: Always unsubscribe in OnDisable/OnDestroy

❌ **Don't**: Resolve services in Update()
✅ **Do**: Cache resolved services in Awake/Start

❌ **Don't**: Create new event instances repeatedly
✅ **Do**: Use object pooling for frequently published events

❌ **Don't**: Publish events in tight loops
✅ **Do**: Use EventQueue for batch processing

❌ **Don't**: Register services after first use
✅ **Do**: Register all services at application startup

---

## Debugging Tips

### Enable Debug Logging
All systems have built-in Debug.Log calls. Check console for:
- `[EventBus]` - Event subscriptions and publications
- `[ServiceLocator]` - Service registrations and resolutions
- `[ConfigManager]` - Config loads and hot reloads
- `[FeatureFlags]` - Flag state changes
- `[ModuleRegistry]` - Module initialization order

### EventLogger for Event Debugging
```csharp
// Enable recording
EventLogger.Instance.recordEvents = true;
EventLogger.Instance.logToConsole = true;

// Print history
EventLogger.Instance.PrintHistory(50);

// Filter events
EventLogger.Instance.AddToFilter("MyEvent");
```

### Service Lifecycle Inspection
```csharp
// Check service status
var services = ServiceLifecycle.Instance.GetServices();
foreach (var service in services)
{
    Debug.Log($"{service.ServiceName}: {service.IsInitialized}");
}
```

---

## File Locations in Unity

After copying generated files to Unity:

```
Assets/Scripts/CoreInfrastructure/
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

---

## Namespaces

- `CoreInfrastructure.Events` - Event system
- `CoreInfrastructure.Services` - Service container
- `CoreInfrastructure.Interfaces` - Shared interfaces
- `CoreInfrastructure.Configuration` - Configuration management

---

## Support

- **Full Documentation**: README.md
- **Generation Summary**: GENERATION_SUMMARY.md
- **Build Summary**: BUILD_SUMMARY.md
- **This Reference**: QUICK_REFERENCE.md

---

**Module #193 - Unity Core Infrastructure**  
*Foundation for all Unity modules*
