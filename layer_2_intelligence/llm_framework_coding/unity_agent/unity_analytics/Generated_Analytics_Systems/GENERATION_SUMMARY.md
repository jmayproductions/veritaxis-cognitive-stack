# Unity Analytics Systems - Generation Summary

**Module Number:** 191  
**Generated:** 2026-01-03 22:07:30  
**Total Systems:** 12

## Generated Systems

### Analytics Tracker Systems (3)
1. **AnalyticsManager.cs** - Main analytics manager with singleton pattern
   - Multi-backend support (Unity Analytics, Google Analytics, Custom)
   - Offline event queueing
   - A/B testing integration
   - Privacy-friendly user ID hashing
   - Global properties for all events

2. **EventTracker.cs** - Specialized gameplay event tracking
   - Screen view tracking
   - Level events (start, complete, failed)
   - Item collection and usage
   - Player death tracking
   - Tutorial events
   - Custom timed events

3. **UserPropertyTracker.cs** - User properties and demographics
   - User identity management (hashed for privacy)
   - Player progression properties (level, XP, class)
   - Achievement tracking
   - Preference tracking
   - Demographics (privacy-safe)

### Event Logger Systems (3)
4. **EventLogger.cs** - Event logging and debugging
   - Log to file/console
   - CSV/JSON/TSV export formats
   - Event filtering (whitelist/blacklist)
   - Log rotation
   - Search and query capabilities

5. **AnalyticsEventQueue.cs** - Event batching and retry logic
   - Automatic batching
   - Exponential backoff retry
   - Offline persistence
   - Connection monitoring
   - Queue size management

6. **EventValidator.cs** - Event validation and sanitization
   - Schema validation
   - PII detection and blocking
   - Field length limits
   - Parameter type checking
   - Auto-sanitization

### Metrics Systems (3)
7. **MetricsCollector.cs** - Gameplay metrics and KPIs
   - Custom metric recording
   - Gameplay metrics (damage, resources, distance)
   - Statistical aggregation
   - Automatic reporting
   - Counter increments

8. **PerformanceMetrics.cs** - Performance tracking
   - FPS monitoring and stability
   - Memory usage tracking
   - Load time tracking
   - Device profile reporting
   - Performance issue detection

9. **RevenueTracker.cs** - Monetization tracking
   - IAP purchase tracking
   - Virtual currency tracking
   - Ad revenue tracking
   - Subscription management
   - LTV calculation

### Session Tracker Systems (3)
10. **SessionManager.cs** - Session lifecycle management
    - Session start/end/pause/resume
    - Session timeout handling
    - Session duration tracking
    - Heartbeat monitoring
    - Session history

11. **ProgressionTracker.cs** - Player progression tracking
    - Level progression
    - Achievement tracking
    - Milestone tracking
    - Quest/mission tracking
    - Engagement score calculation

12. **FunnelAnalytics.cs** - Conversion funnel tracking
    - Multi-step funnel tracking
    - Drop-off analysis
    - Conversion rate calculation
    - Predefined funnels (onboarding, purchase, level)
    - Custom funnel definition

## Integration Guide

### Step 1: Basic Setup

Add the AnalyticsManager to your scene:

```csharp
// Create analytics manager (automatic singleton)
var analyticsGO = new GameObject("AnalyticsManager");
analyticsGO.AddComponent<AnalyticsManager>();

// Initialize
AnalyticsManager.Instance.Initialize();
```

### Step 2: Track Events

```csharp
// Simple event
AnalyticsManager.Instance.TrackEvent("button_clicked");

// Event with parameters
AnalyticsManager.Instance.TrackEvent("level_complete", new Dictionary<string, object>
{
    { "level", 5 },
    { "score", 1500 },
    { "time", 120.5f }
});
```

### Step 3: Track User Properties

```csharp
var userTracker = gameObject.AddComponent<UserPropertyTracker>();

// Set player level
userTracker.SetPlayerLevel(10);

// Set player class
userTracker.SetPlayerClass("Warrior");

// Custom properties
userTracker.SetUserProperty("vip_status", "gold");
```

### Step 4: Track Gameplay Metrics

```csharp
var metrics = gameObject.AddComponent<MetricsCollector>();

// Track damage
metrics.RecordDamageDealt(150.5f, "sword", "goblin");

// Track resources
metrics.RecordResourceCollected("gold", 50);

// Track distance
metrics.RecordDistanceTraveled(100.5f, "sprint");
```

### Step 5: Track Sessions

```csharp
var sessionManager = gameObject.AddComponent<SessionManager>();

// Session automatically tracked
// Get session info
string sessionId = sessionManager.GetSessionId();
float duration = sessionManager.GetSessionDuration();
```

### Step 6: Track Progression

```csharp
var progression = gameObject.AddComponent<ProgressionTracker>();

// Track level up
progression.TrackLevelUp(5, 1000);

// Track achievement
progression.TrackAchievementUnlocked("first_boss_defeated", "Boss Slayer");

// Track quest
progression.TrackQuestCompleted("quest_001", "Save the Village", 300f);
```

### Step 7: Track Funnels

```csharp
var funnel = gameObject.AddComponent<FunnelAnalytics>();

// Track onboarding
funnel.TrackOnboarding("tutorial_start");
funnel.TrackOnboarding("tutorial_complete");

// Track purchase funnel
funnel.TrackPurchaseFunnel("store_opened");
funnel.TrackPurchaseFunnel("product_viewed");
```

## Event Schema Best Practices

### 1. Event Naming Convention
- Use lowercase with underscores: `level_complete`, `item_purchased`
- Be descriptive: `boss_defeated` instead of `enemy_killed`
- Use consistent prefixes: `ui_`, `gameplay_`, `system_`

### 2. Parameter Naming
- Use descriptive keys: `level_number` instead of `lvl`
- Be consistent: always use `user_id`, not sometimes `userId`
- Use snake_case for consistency

### 3. Common Events to Track
```csharp
// User lifecycle
"app_installed", "app_opened", "app_closed"
"session_start", "session_end"
"tutorial_started", "tutorial_completed"

// Gameplay
"level_start", "level_complete", "level_failed"
"player_death", "enemy_defeated"
"item_collected", "item_used"

// Economy
"currency_earned", "currency_spent"
"purchase_initiated", "purchase_completed"

// Engagement
"achievement_unlocked", "quest_completed"
"social_share", "friend_invited"
```

## Privacy & GDPR Considerations

### 1. User Consent
```csharp
// Check and respect user opt-out
AnalyticsManager.Instance.SetAnalyticsEnabled(userConsent);
```

### 2. PII Hashing
```csharp
// Automatically hash user IDs
string hashedId = AnalyticsManager.Instance.HashSensitiveData(userId);
```

### 3. Data Deletion
```csharp
// Clear all user data (GDPR right to be forgotten)
var userTracker = GetComponent<UserPropertyTracker>();
userTracker.ClearAllProperties();
```

### 4. PII Detection
```csharp
var validator = GetComponent<EventValidator>();
validator.detectPII = true;
validator.blockPII = true; // Block events with PII
```

## Testing Tips

### 1. Enable Debug Mode
```csharp
AnalyticsManager.Instance.debugMode = true;
```

### 2. Use Event Logger for Testing
```csharp
var logger = gameObject.AddComponent<EventLogger>();
logger.logToConsole = true;
logger.logToFile = true;
```

### 3. Test Offline Queue
```csharp
// Disable network, track events
// Re-enable network, events auto-send
```

### 4. Validate Events
```csharp
var validator = GetComponent<EventValidator>();
var result = validator.ValidateEvent(eventName, parameters);
result.LogResults(eventName);
```

### 5. Export Logs for Analysis
```csharp
var logger = GetComponent<EventLogger>();
string exportPath = logger.ExportLogs();
Debug.Log($"Logs exported to: {exportPath}");
```

## Backend Integration Examples

### Unity Analytics
```csharp
// Automatically integrated with #if UNITY_ANALYTICS
// Enable in AnalyticsManager inspector
```

### Google Analytics
```csharp
// Implement SendToGoogleAnalytics in AnalyticsManager.cs
// Use Google Analytics SDK or REST API
```

### Custom Backend
```csharp
// Implement SendToCustomBackend in AnalyticsManager.cs
private bool SendToCustomBackend(string eventName, Dictionary<string, object> data)
{
    // Your custom API call here
    string json = JsonUtility.ToJson(data);
    // POST to your server
    return true;
}
```

## Performance Considerations

1. **Batching**: Events are automatically batched and sent periodically
2. **Offline Queue**: Events queued when offline, sent when online
3. **Memory**: Queue size limited to prevent memory issues
4. **Threading**: Network calls use coroutines (non-blocking)
5. **Conditional Compilation**: Use `#if UNITY_ANALYTICS` to exclude in builds

## Support

For issues or questions:
- Check debug logs with debugMode = true
- Review GENERATION_SUMMARY.md for usage examples
- Examine EventLogger output for event validation

---

*Generated by Unity Analytics Engine v1.0.0*
*Module #191 - Stack Template System*
