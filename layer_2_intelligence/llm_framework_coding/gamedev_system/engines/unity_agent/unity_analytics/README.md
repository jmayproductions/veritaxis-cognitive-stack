# Unity Analytics Module #191

Comprehensive analytics and tracking system for Unity games with support for multiple backends, offline queueing, and privacy-friendly features.

## Overview

This module generates 12 production-ready analytics systems organized into 4 categories:

### 📊 Analytics Tracker (3 systems)
- **AnalyticsManager** - Central analytics hub with multi-backend support
- **EventTracker** - Specialized gameplay event tracking
- **UserPropertyTracker** - User demographics and properties

### 📝 Event Logger (3 systems)
- **EventLogger** - Local event logging with CSV/JSON export
- **AnalyticsEventQueue** - Offline queue with retry logic
- **EventValidator** - Schema validation and PII detection

### 📈 Metrics System (3 systems)
- **MetricsCollector** - Gameplay metrics and KPIs
- **PerformanceMetrics** - FPS, memory, and load time tracking
- **RevenueTracker** - IAP and monetization tracking

### 🎯 Session Tracker (3 systems)
- **SessionManager** - Session lifecycle management
- **ProgressionTracker** - Player progression and achievements
- **FunnelAnalytics** - Conversion funnels and drop-off analysis

## Features

✅ **Multi-Backend Support** - Unity Analytics, Google Analytics, Custom backends  
✅ **Offline Queueing** - Events queued when offline, auto-sent when online  
✅ **Privacy-Friendly** - PII hashing, GDPR compliance, user opt-out  
✅ **A/B Testing** - Built-in experiment tracking  
✅ **Retry Logic** - Exponential backoff for failed sends  
✅ **Event Validation** - Schema validation, sanitization, PII detection  
✅ **Performance Tracking** - FPS, memory, load times  
✅ **Revenue Analytics** - IAP, subscriptions, ad revenue  
✅ **Funnel Analysis** - Multi-step conversion tracking  
✅ **Singleton Patterns** - Easy access throughout codebase  

## Quick Start

### Installation

1. Run the analytics engine:
```bash
python analytics_engine.py
```

2. Copy generated C# files from `Generated_Analytics_Systems/` to your Unity project's `Assets/Scripts/Analytics/` folder

3. Enable Unity Analytics in your project (optional):
   - Window → Package Manager → Unity Analytics
   - Services → Analytics → Enable

### Basic Usage

```csharp
using StackTemplate.Analytics;

public class GameManager : MonoBehaviour
{
    void Start()
    {
        // Analytics Manager auto-initializes as singleton
        AnalyticsManager.Instance.Initialize();
        
        // Track simple event
        AnalyticsManager.Instance.TrackEvent("game_started");
        
        // Track event with parameters
        AnalyticsManager.Instance.TrackEvent("level_complete", new Dictionary<string, object>
        {
            { "level", 5 },
            { "score", 1500 },
            { "time_seconds", 120.5f }
        });
    }
}
```

## Integration Examples

### 1. Track Player Actions

```csharp
public class PlayerController : MonoBehaviour
{
    private EventTracker eventTracker;
    
    void Start()
    {
        eventTracker = gameObject.AddComponent<EventTracker>();
    }
    
    void OnLevelStart(int level)
    {
        eventTracker.TrackLevelStart(level, "forest_dungeon", "normal");
    }
    
    void OnPlayerDeath(string cause)
    {
        eventTracker.TrackPlayerDeath(cause, transform.position, playerLevel);
    }
    
    void OnItemCollected(string itemId)
    {
        eventTracker.TrackItemCollected(itemId, "powerup", 1, "chest");
    }
}
```

### 2. Track User Properties

```csharp
public class PlayerProfile : MonoBehaviour
{
    private UserPropertyTracker userTracker;
    
    void Start()
    {
        userTracker = gameObject.AddComponent<UserPropertyTracker>();
        
        // Set player properties
        userTracker.SetPlayerLevel(10);
        userTracker.SetPlayerClass("Warrior");
        userTracker.SetPreference("graphics_quality", "high");
    }
    
    void OnLevelUp(int newLevel)
    {
        userTracker.SetPlayerLevel(newLevel);
    }
}
```

### 3. Track Performance

```csharp
public class PerformanceMonitor : MonoBehaviour
{
    private PerformanceMetrics perfMetrics;
    
    void Start()
    {
        perfMetrics = gameObject.AddComponent<PerformanceMetrics>();
        
        // Report device profile once per session
        perfMetrics.ReportDeviceProfile();
    }
    
    void OnSceneLoadComplete(string sceneName, float loadTime)
    {
        perfMetrics.TrackSceneLoadTime(sceneName, loadTime);
    }
}
```

### 4. Track Purchases

```csharp
public class IAPManager : MonoBehaviour
{
    private RevenueTracker revenueTracker;
    
    void Start()
    {
        revenueTracker = gameObject.AddComponent<RevenueTracker>();
    }
    
    void OnPurchaseComplete(string productId, float price)
    {
        revenueTracker.TrackPurchase(productId, price, "USD", "shop");
    }
    
    void OnPurchaseFailed(string productId, string reason)
    {
        revenueTracker.TrackPurchaseFailed(productId, reason);
    }
}
```

### 5. Track Progression

```csharp
public class ProgressionSystem : MonoBehaviour
{
    private ProgressionTracker progression;
    
    void Start()
    {
        progression = gameObject.AddComponent<ProgressionTracker>();
    }
    
    void OnLevelComplete(int level)
    {
        progression.TrackLevelProgress(level, 100f, true);
    }
    
    void OnAchievementUnlocked(string achievementId)
    {
        progression.TrackAchievementUnlocked(achievementId, "Achievement Name");
    }
}
```

### 6. Track Funnels

```csharp
public class OnboardingManager : MonoBehaviour
{
    private FunnelAnalytics funnel;
    
    void Start()
    {
        funnel = gameObject.AddComponent<FunnelAnalytics>();
        funnel.TrackOnboarding("game_start");
    }
    
    void OnTutorialStart()
    {
        funnel.TrackOnboarding("tutorial_start");
    }
    
    void OnTutorialComplete()
    {
        funnel.TrackOnboarding("tutorial_complete");
    }
}
```

## Event Schema Best Practices

### Naming Conventions

**Events**: Use lowercase with underscores
```csharp
✅ "level_complete", "item_purchased", "boss_defeated"
❌ "LevelComplete", "itemPurchased", "BossDefeat"
```

**Parameters**: Use snake_case keys
```csharp
✅ "level_number", "item_type", "player_level"
❌ "levelNumber", "ItemType", "playerLvl"
```

### Common Events

```csharp
// Lifecycle
"app_opened", "app_closed", "session_start", "session_end"

// Tutorial
"tutorial_started", "tutorial_step_complete", "tutorial_completed", "tutorial_skipped"

// Gameplay
"level_start", "level_complete", "level_failed"
"player_death", "player_respawn"
"enemy_defeated", "boss_defeated"

// Items & Economy
"item_collected", "item_used", "item_equipped"
"currency_earned", "currency_spent"
"purchase_initiated", "purchase_completed", "purchase_failed"

// Social
"friend_invited", "message_sent", "social_share"

// Engagement
"achievement_unlocked", "quest_completed", "milestone_reached"
```

## Backend Integration

### Unity Analytics (Built-in)

```csharp
// Enable in AnalyticsManager inspector
AnalyticsManager.Instance.enableUnityAnalytics = true;

// Requires Unity Analytics package
// Window → Package Manager → Unity Analytics
```

### Google Analytics

Implement custom backend in `AnalyticsManager.cs`:

```csharp
private bool SendToGoogleAnalytics(string eventName, Dictionary<string, object> data)
{
    // Use Google Analytics SDK or REST API
    string trackingId = "UA-XXXXXXXXX-X";
    
    // Build request
    var gaParams = new Dictionary<string, string>
    {
        { "v", "1" },
        { "tid", trackingId },
        { "cid", GetUserId() },
        { "t", "event" },
        { "ec", "game" },
        { "ea", eventName }
    };
    
    // Send to Google Analytics
    // ... implementation
    
    return true;
}
```

### Custom Backend

```csharp
private bool SendToCustomBackend(string eventName, Dictionary<string, object> data)
{
    // Your custom analytics endpoint
    string apiUrl = "https://your-analytics-api.com/events";
    
    // Build JSON payload
    var payload = new
    {
        event_name = eventName,
        parameters = data,
        timestamp = DateTime.UtcNow.ToString("o"),
        user_id = GetUserId()
    };
    
    // Send via HTTP POST (use UnityWebRequest)
    // ... implementation
    
    return true;
}
```

## Privacy & GDPR Compliance

### User Opt-Out

```csharp
// Respect user privacy choices
public void SetUserConsent(bool hasConsent)
{
    AnalyticsManager.Instance.SetAnalyticsEnabled(hasConsent);
    
    if (!hasConsent)
    {
        // Clear user data
        var userTracker = GetComponent<UserPropertyTracker>();
        userTracker.ClearAllProperties();
    }
}
```

### PII Protection

```csharp
// Automatic PII hashing
AnalyticsManager.Instance.hashUserIds = true;

// PII detection in events
var validator = GetComponent<EventValidator>();
validator.detectPII = true;
validator.blockPII = true; // Block events containing PII
```

### Data Deletion (GDPR Right to Erasure)

```csharp
public void DeleteUserData()
{
    // Clear all stored analytics data
    var userTracker = GetComponent<UserPropertyTracker>();
    userTracker.ClearAllProperties();
    
    var logger = GetComponent<EventLogger>();
    logger.ClearLogs();
    
    // Clear PlayerPrefs analytics data
    PlayerPrefs.DeleteKey("Analytics_UserId");
    PlayerPrefs.DeleteKey("Session_CurrentId");
    // ... delete other analytics keys
    
    PlayerPrefs.Save();
}
```

## Testing & Debugging

### Enable Debug Mode

```csharp
AnalyticsManager.Instance.debugMode = true;
```

### Test Offline Queue

```csharp
// 1. Disable network in Unity Editor (simulate offline)
Application.internetReachability = NetworkReachability.NotReachable;

// 2. Track events (they'll be queued)
AnalyticsManager.Instance.TrackEvent("test_event");

// 3. Re-enable network (events auto-send)
Application.internetReachability = NetworkReachability.ReachableViaLocalAreaNetwork;
```

### Export Event Logs

```csharp
var logger = GetComponent<EventLogger>();
string exportPath = logger.ExportLogs();
Debug.Log($"Events exported to: {exportPath}");

// Open exported file for analysis
System.Diagnostics.Process.Start(exportPath);
```

### Validate Events

```csharp
var validator = GetComponent<EventValidator>();
var result = validator.ValidateEvent("level_complete", parameters);

if (!result.isValid)
{
    Debug.LogError($"Event validation failed: {string.Join(", ", result.errors)}");
}
```

## Performance Considerations

| Feature | Impact | Recommendation |
|---------|--------|----------------|
| **Event Batching** | Low | Enabled by default (10 events/batch) |
| **Offline Queue** | Medium | Limited to 1000 events max |
| **PII Detection** | Medium | Use only in development/testing |
| **Event Validation** | Low | Enable strictMode = false in production |
| **Heartbeat** | Low | 60 second interval (configurable) |
| **FPS Tracking** | Minimal | Samples every 10 seconds |

## Module Structure

```
unity_analytics/
├── __init__.py                      # Module exports
├── analytics_engine.py              # Main generation engine
├── README.md                        # This file
├── BUILD_COMPLETE.py               # Verification script
├── generators/
│   ├── __init__.py                 # Generator exports
│   ├── analytics_tracker.py       # 3 tracking systems
│   ├── event_logger.py            # 3 logging systems
│   ├── metrics_system.py          # 3 metrics systems
│   └── session_tracker.py         # 3 session systems
└── Generated_Analytics_Systems/    # Output directory
    ├── AnalyticsManager.cs
    ├── EventTracker.cs
    ├── UserPropertyTracker.cs
    ├── EventLogger.cs
    ├── AnalyticsEventQueue.cs
    ├── EventValidator.cs
    ├── MetricsCollector.cs
    ├── PerformanceMetrics.cs
    ├── RevenueTracker.cs
    ├── SessionManager.cs
    ├── ProgressionTracker.cs
    ├── FunnelAnalytics.cs
    └── GENERATION_SUMMARY.md
```

## API Reference

### AnalyticsManager

```csharp
// Track event
void TrackEvent(string eventName, Dictionary<string, object> parameters = null)

// Set global property
void SetGlobalProperty(string key, object value)

// Set A/B test group
void SetABTestGroup(string experimentName, string groupName)

// Enable/disable tracking
void SetAnalyticsEnabled(bool enabled)

// Hash sensitive data
string HashSensitiveData(string data)
```

### EventTracker

```csharp
// Screen tracking
void TrackScreenView(string screenName)

// Level events
void TrackLevelStart(int levelNumber, string levelName, string difficulty = "normal")
void TrackLevelComplete(int levelNumber, string levelName, bool success, int score = 0, int attempts = 1)

// Item events
void TrackItemCollected(string itemId, string itemType, int quantity = 1, string source = "")
void TrackItemUsed(string itemId, string itemType, string context = "")

// Combat events
void TrackPlayerDeath(string cause, Vector3 location, int playerLevel = 1)
void TrackEnemyDefeated(string enemyId, string enemyType, int playerLevel, float fightDuration)

// Timing
void StartTiming(string eventId)
float EndTiming(string eventId)
```

### MetricsCollector

```csharp
// Record metrics
void RecordMetric(string metricName, float value, Dictionary<string, object> tags = null)
void IncrementCounter(string counterName, int amount = 1)
void RecordTiming(string timingName, float seconds, Dictionary<string, object> tags = null)

// Get statistics
MetricStatistics GetStatistics(string metricName)
Dictionary<string, MetricStatistics> GetAllStatistics()

// Reporting
void ReportAllMetrics()
void ReportMetric(string metricName)
```

### RevenueTracker

```csharp
// Purchase tracking
void TrackPurchase(string productId, float price, string currency = null, string location = "")
void TrackPurchaseInitiated(string productId, float price, string currency = null)
void TrackPurchaseFailed(string productId, string reason, float price = 0f)

// Virtual currency
void TrackVirtualCurrencyEarned(string currencyType, int amount, string source)
void TrackVirtualCurrencySpent(string currencyType, int amount, string itemId, string itemType)

// Ads
void TrackAdImpression(string adNetwork, string adType, string placement, float revenue = 0f)
void TrackRewardedAdWatched(string adNetwork, string placement, string rewardType, int rewardAmount)

// Analytics
float GetTotalRevenue()
int GetTotalPurchases()
float CalculateLTV(int daysSinceInstall)
bool IsPayingUser()
```

## Troubleshooting

### Events Not Sending

1. Check if analytics is enabled:
   ```csharp
   AnalyticsManager.Instance.enableAnalytics = true;
   ```

2. Enable debug mode to see logs:
   ```csharp
   AnalyticsManager.Instance.debugMode = true;
   ```

3. Check offline queue:
   ```csharp
   var queue = GetComponent<AnalyticsEventQueue>();
   Debug.Log(queue.GetQueueStats());
   ```

### PII Warnings

Configure validator to auto-sanitize:
```csharp
var validator = GetComponent<EventValidator>();
validator.autoSanitize = true;
validator.blockPII = false; // Warn but don't block
```

### High Memory Usage

Reduce queue and history sizes:
```csharp
AnalyticsEventQueue.maxQueueSize = 500; // Default: 1000
MetricsCollector.maxMetricHistory = 500; // Default: 1000
```

## Version History

- **v1.0.0** (2026-01-03) - Initial release
  - 12 analytics systems
  - Multi-backend support
  - Offline queueing
  - Privacy features
  - Full documentation

## License

Part of Stack Template System - Module #191

## Support

For issues, questions, or contributions:
1. Check GENERATION_SUMMARY.md for detailed usage examples
2. Enable debug mode for troubleshooting
3. Review event logs with EventLogger

---

**Module #191** | Unity Analytics | Stack Template System  
*Production-ready analytics for Unity games*
