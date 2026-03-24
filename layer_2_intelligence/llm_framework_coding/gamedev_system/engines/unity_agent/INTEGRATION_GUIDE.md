# Unity Complete Suite - Integration Guide

## 🎯 Overview

This guide shows how to integrate multiple modules together for a complete game.

---

## 📋 Prerequisites

1. Unity 2021.3 LTS or newer
2. Python 3.8+ (for code generation)
3. .NET Standard 2.1
4. Required Unity packages:
   - TextMeshPro
   - Input System (optional)
   - Cinemachine (optional for cinematics)
   - XR Interaction Toolkit (optional for AR/VR)

---

## 🚀 Step-by-Step Integration

### Phase 1: Core Infrastructure (Day 1)

**1. Install Core Infrastructure**

```bash
cd unity_core_infrastructure
python BUILD_COMPLETE.py
```

Copy generated C# files to `Assets/Scripts/Core/`

**2. Create Bootstrap Scene**

```csharp
// GameBootstrap.cs
using UnityEngine;

public class GameBootstrap : MonoBehaviour
{
    void Awake()
    {
        // Initialize Event Bus
        EventBus.Instance.Initialize();
        
        // Initialize Service Container
        ServiceContainer.Initialize();
        
        // Load Configuration
        ConfigManager.LoadConfig("game_config.json");
        
        Debug.Log("Core Infrastructure Initialized");
    }
}
```

**3. Register Core Services**

```csharp
// ServiceRegistration.cs
public class ServiceRegistration : MonoBehaviour
{
    void Awake()
    {
        // Register shared interfaces
        ServiceContainer.Register<IEventBus>(EventBus.Instance);
        ServiceContainer.Register<IConfigManager>(ConfigManager.Instance);
        
        Debug.Log("Core Services Registered");
    }
}
```

---

### Phase 2: Gameplay Systems (Week 1)

**Install Gameplay Modules:**
- unity_inventory
- unity_combat
- unity_quest
- unity_save

**Integration Example:**

```csharp
// GameplayManager.cs
public class GameplayManager : MonoBehaviour
{
    void Awake()
    {
        // Register gameplay services
        ServiceContainer.Register<IInventory>(InventorySystem.Instance);
        ServiceContainer.Register<ICombat>(CombatSystem.Instance);
        ServiceContainer.Register<IQuestSystem>(QuestManager.Instance);
        ServiceContainer.Register<ISaveSystem>(SaveManager.Instance);
        
        // Subscribe to events
        EventBus.Subscribe<ItemPickedUpEvent>(OnItemPickedUp);
        EventBus.Subscribe<EnemyKilledEvent>(OnEnemyKilled);
        EventBus.Subscribe<QuestCompletedEvent>(OnQuestCompleted);
    }
    
    void OnItemPickedUp(ItemPickedUpEvent evt)
    {
        // Track in analytics
        AnalyticsManager.TrackEvent("item_pickup", new { 
            item = evt.itemId 
        });
        
        // Update quest progress
        QuestManager.UpdateObjective("collect_items", 1);
    }
    
    void OnEnemyKilled(EnemyKilledEvent evt)
    {
        // Track in analytics
        AnalyticsManager.TrackEvent("enemy_killed", new { 
            enemy = evt.enemyType 
        });
        
        // Update quest progress
        QuestManager.UpdateObjective("kill_enemies", 1);
        
        // Auto-save
        SaveManager.AutoSave();
    }
    
    void OnQuestCompleted(QuestCompletedEvent evt)
    {
        // Track progression
        ProgressionTracker.TrackQuestComplete(evt.questId);
        
        // Save game
        SaveManager.SaveGame(SaveManager.CurrentSlot);
    }
}
```

---

### Phase 3: Analytics & Cloud (Week 2)

**Install:**
- unity_analytics
- unity_cloud_services

**Integration:**

```csharp
// AnalyticsIntegration.cs
public class AnalyticsIntegration : MonoBehaviour
{
    void Awake()
    {
        // Register analytics service
        ServiceContainer.Register<IAnalytics>(AnalyticsManager.Instance);
        
        // Subscribe to all gameplay events
        SubscribeToEvents();
    }
    
    void SubscribeToEvents()
    {
        EventBus.Subscribe<PlayerDiedEvent>(e => 
            AnalyticsManager.TrackEvent("player_death", new { 
                level = e.level,
                cause = e.causeOfDeath
            })
        );
        
        EventBus.Subscribe<LevelCompleteEvent>(e => 
            AnalyticsManager.TrackEvent("level_complete", new { 
                level = e.level,
                time = e.completionTime,
                score = e.score
            })
        );
        
        EventBus.Subscribe<ItemPurchasedEvent>(e => 
            RevenueTracker.TrackPurchase(e.itemId, e.price, e.currency)
        );
    }
}
```

**Cloud Save Integration:**

```csharp
// CloudIntegration.cs
public class CloudIntegration : MonoBehaviour
{
    async void Start()
    {
        // Authenticate
        await AuthManager.LoginWithOAuth2("google");
        
        // Sync save data
        if (AuthManager.IsAuthenticated)
        {
            await SyncSaveData();
        }
    }
    
    async Task SyncSaveData()
    {
        // Load from cloud
        var cloudData = await CloudSaveSync.LoadFromCloud();
        
        if (cloudData != null)
        {
            // Merge with local save
            SaveManager.LoadFromString(cloudData);
        }
        
        // Subscribe to save events
        EventBus.Subscribe<GameSavedEvent>(async e => {
            await CloudSaveSync.SaveToCloud(e.saveData);
        });
    }
}
```

---

### Phase 4: UI & Localization (Week 2)

**Install:**
- unity_ui
- unity_localization

**Integration:**

```csharp
// UIIntegration.cs
public class UIIntegration : MonoBehaviour
{
    void Awake()
    {
        // Register UI service
        ServiceContainer.Register<IUIManager>(UIManager.Instance);
        
        // Set initial language
        LanguageManager.SetLanguage(PlayerPrefs.GetString("Language", "en"));
        
        // Subscribe to UI events
        EventBus.Subscribe<InventoryChangedEvent>(OnInventoryChanged);
        EventBus.Subscribe<HealthChangedEvent>(OnHealthChanged);
    }
    
    void OnInventoryChanged(InventoryChangedEvent evt)
    {
        // Update inventory UI
        UIManager.GetPanel<InventoryPanel>().Refresh();
    }
    
    void OnHealthChanged(HealthChangedEvent evt)
    {
        // Update health bar
        UIManager.GetPanel<HUDPanel>().UpdateHealth(evt.current, evt.max);
    }
}
```

---

### Phase 5: Multiplayer (Week 3)

**Install:**
- unity_multiplayer_intelligence
- unity_security

**Integration:**

```csharp
// MultiplayerIntegration.cs
public class MultiplayerIntegration : MonoBehaviour
{
    void Awake()
    {
        // Register networking services
        ServiceContainer.Register<INetworkManager>(NetworkManager.Instance);
        ServiceContainer.Register<IMatchmaking>(MatchmakingService.Instance);
        
        // Setup security
        NetworkSecurity.Initialize();
        InputValidator.EnableValidation();
    }
    
    public async void JoinMatch()
    {
        // Join matchmaking queue
        await MatchmakingService.JoinQueue("ranked-2v2");
        
        // Track analytics
        AnalyticsManager.TrackEvent("matchmaking_started", new { 
            mode = "ranked-2v2" 
        });
    }
    
    void OnPlayerJoined(PlayerJoinedEvent evt)
    {
        // Sync player data
        NetworkSync.SyncPlayer(evt.playerId);
        
        // Track analytics
        AnalyticsManager.TrackEvent("player_joined", new { 
            playerId = evt.playerId 
        });
    }
}
```

---

### Phase 6: Mobile Optimization (Week 3)

**Install:**
- unity_mobile

**Integration:**

```csharp
// MobileOptimization.cs
public class MobileOptimization : MonoBehaviour
{
    void Awake()
    {
        #if UNITY_ANDROID || UNITY_IOS
        // Enable mobile optimizations
        MobileOptimizer.EnableOptimizations();
        
        // Setup touch input
        TouchInput.Initialize();
        
        // Adjust quality settings
        QualitySettings.SetQualityLevel(MobileOptimizer.GetOptimalQualityLevel());
        
        // Enable battery optimization
        MobileOptimizer.EnableBatterySaver();
        #endif
    }
}
```

---

### Phase 7: Testing (Week 4)

**Install:**
- unity_testing

**Create Tests:**

```csharp
// GameplayTests.cs
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using System.Collections;

public class GameplayTests
{
    [Test]
    public void InventoryCanAddItem()
    {
        var inventory = new InventorySystem();
        var item = new Item { id = "sword", name = "Sword" };
        
        bool added = inventory.AddItem(item, 1);
        
        Assert.IsTrue(added);
        Assert.AreEqual(1, inventory.GetItemCount(item.id));
    }
    
    [UnityTest]
    public IEnumerator CombatDealsCorrectDamage()
    {
        // Setup
        var target = new GameObject().AddComponent<HealthComponent>();
        target.maxHealth = 100f;
        target.currentHealth = 100f;
        
        var combatSystem = new CombatSystem();
        
        // Execute
        combatSystem.ApplyDamage(target, 30f, DamageType.Physical);
        
        yield return null;
        
        // Assert
        Assert.AreEqual(70f, target.currentHealth);
    }
}
```

---

## 🔄 Event Flow Example

```
Player picks up item
    ↓
Combat System → Publishes ItemPickedUpEvent
    ↓
├─→ Inventory System: AddItem()
├─→ Quest System: UpdateObjective()
├─→ Analytics: TrackEvent()
├─→ UI System: UpdateInventoryUI()
└─→ Save System: AutoSave()
```

---

## 📊 Data Flow Example

```
Player Data
    ↓
Save System → Serializes
    ↓
Cloud Service → Uploads
    ↓
Backend API → Stores
    ↓
Analytics → Tracks
```

---

## 🎯 Common Integration Patterns

### 1. Event-Driven Architecture

```csharp
// Publisher
EventBus.Publish(new CustomEvent { data = value });

// Subscriber
EventBus.Subscribe<CustomEvent>(OnCustomEvent);

void OnCustomEvent(CustomEvent evt)
{
    // Handle event
}
```

### 2. Service Locator Pattern

```csharp
// Register once
ServiceContainer.Register<IMyService>(new MyService());

// Resolve anywhere
var service = ServiceContainer.Resolve<IMyService>();
service.DoSomething();
```

### 3. Observer Pattern

```csharp
public class HealthComponent : MonoBehaviour, IObservable
{
    private List<IObserver> observers = new List<IObserver>();
    
    public void Attach(IObserver observer) => observers.Add(observer);
    public void Detach(IObserver observer) => observers.Remove(observer);
    
    void TakeDamage(float amount)
    {
        health -= amount;
        NotifyObservers();
    }
    
    void NotifyObservers()
    {
        foreach (var observer in observers)
        {
            observer.OnNotify(this);
        }
    }
}
```

---

## ✅ Integration Checklist

### Core
- [ ] Event Bus initialized
- [ ] Service Container configured
- [ ] Config Manager loaded

### Gameplay
- [ ] Inventory system integrated
- [ ] Combat system integrated
- [ ] Quest system integrated
- [ ] Save system integrated

### Online
- [ ] Analytics tracking
- [ ] Cloud saves working
- [ ] Authentication functional
- [ ] Matchmaking operational

### UI
- [ ] Localization active
- [ ] UI updates on events
- [ ] Menus functional

### Testing
- [ ] Unit tests passing
- [ ] Integration tests passing
- [ ] Performance benchmarks met

---

## 🚀 Launch Checklist

- [ ] All systems integrated
- [ ] All tests passing
- [ ] Analytics implemented
- [ ] Cloud saves tested
- [ ] Localization complete
- [ ] Security measures active
- [ ] Performance optimized
- [ ] Platform builds successful
- [ ] Multiplayer tested
- [ ] Documentation complete

---

## 📞 Support

If you encounter integration issues:

1. Check module README files
2. Review GENERATION_SUMMARY.md
3. Check event subscriptions
4. Verify service registrations
5. Run validation: `python unity_suite_hardening.py`
