"""
Analytics Tracker Generator
Generates core analytics tracking systems for Unity.
"""

import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class AnalyticsTrackerGenerator:
    """Generates analytics tracking systems."""
    
    def __init__(self):
        self.systems = {
            'AnalyticsManager': self.generate_analytics_manager,
            'EventTracker': self.generate_event_tracker,
            'UserPropertyTracker': self.generate_user_property_tracker
        }
    
    def generate_all(self, output_dir: Path) -> list:
        """Generate all analytics tracker systems."""
        generated = []
        for name, generator_func in self.systems.items():
            content = generator_func()
            file_path = output_dir / f"{name}.cs"
            file_path.write_text(content, encoding='utf-8')
            generated.append(file_path)
        return generated
    
    def generate_analytics_manager(self) -> str:
        """Generate main analytics manager with singleton pattern."""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;
#if UNITY_ANALYTICS
using UnityEngine.Analytics;
#endif

namespace StackTemplate.Analytics
{
    /// <summary>
    /// Main analytics manager - singleton pattern for centralized tracking
    /// Supports multiple backends: Unity Analytics, Google Analytics, Custom
    /// Example events: "level_start", "item_purchased", "boss_defeated"
    /// </summary>
    public class AnalyticsManager : MonoBehaviour
    {
        private static AnalyticsManager _instance;
        public static AnalyticsManager Instance
        {
            get
            {
                if (_instance == null)
                {
                    GameObject go = new GameObject("AnalyticsManager");
                    _instance = go.AddComponent<AnalyticsManager>();
                    DontDestroyOnLoad(go);
                }
                return _instance;
            }
        }

        [Header("Configuration")]
        [SerializeField] private bool enableAnalytics = true;
        [SerializeField] private bool debugMode = false;
        [SerializeField] private bool enableUnityAnalytics = true;
        [SerializeField] private bool enableGoogleAnalytics = false;
        [SerializeField] private bool enableCustomBackend = false;

        [Header("Privacy Settings")]
        [SerializeField] private bool hashUserIds = true;
        [SerializeField] private bool respectDoNotTrack = true;
        [SerializeField] private bool gdprCompliant = true;

        private bool isInitialized = false;
        private Queue<AnalyticsEvent> offlineQueue = new Queue<AnalyticsEvent>();
        private const int MAX_OFFLINE_EVENTS = 1000;

        // A/B Testing support
        private Dictionary<string, string> abTestGroups = new Dictionary<string, string>();
        private Dictionary<string, object> globalProperties = new Dictionary<string, object>();

        private void Awake()
        {
            if (_instance != null && _instance != this)
            {
                Destroy(gameObject);
                return;
            }
            _instance = this;
            DontDestroyOnLoad(gameObject);
            
            Initialize();
        }

        /// <summary>
        /// Initialize analytics system
        /// </summary>
        public void Initialize()
        {
            if (isInitialized) return;

            // Check if user has opted out
            if (respectDoNotTrack && PlayerPrefs.GetInt("Analytics_OptOut", 0) == 1)
            {
                enableAnalytics = false;
                Debug.Log("[Analytics] User has opted out of tracking");
                return;
            }

#if UNITY_ANALYTICS
            if (enableUnityAnalytics)
            {
                Analytics.initializeOnStartup = true;
                Debug.Log("[Analytics] Unity Analytics initialized");
            }
#endif

            // Set global properties
            SetGlobalProperty("platform", Application.platform.ToString());
            SetGlobalProperty("app_version", Application.version);
            SetGlobalProperty("unity_version", Application.unityVersion);

            isInitialized = true;
            Debug.Log("[Analytics] Analytics Manager initialized");

            // Process any queued offline events
            ProcessOfflineQueue();
        }

        /// <summary>
        /// Track a custom event
        /// Example: TrackEvent("level_completed", new Dictionary<string, object> { {"level", 5}, {"time", 120.5f} });
        /// </summary>
        public void TrackEvent(string eventName, Dictionary<string, object> parameters = null)
        {
            if (!enableAnalytics) return;

            try
            {
                // Merge global properties
                var eventData = new Dictionary<string, object>(globalProperties);
                if (parameters != null)
                {
                    foreach (var kvp in parameters)
                    {
                        eventData[kvp.Key] = kvp.Value;
                    }
                }

                // Add A/B test groups
                foreach (var group in abTestGroups)
                {
                    eventData[$"ab_{group.Key}"] = group.Value;
                }

                if (debugMode)
                {
                    Debug.Log($"[Analytics] Event: {eventName}, Data: {string.Join(", ", eventData)}");
                }

                // Try to send to backends
                bool sent = false;

#if UNITY_ANALYTICS
                if (enableUnityAnalytics)
                {
                    sent = SendToUnityAnalytics(eventName, eventData);
                }
#endif

                if (enableGoogleAnalytics)
                {
                    sent = SendToGoogleAnalytics(eventName, eventData) || sent;
                }

                if (enableCustomBackend)
                {
                    sent = SendToCustomBackend(eventName, eventData) || sent;
                }

                // Queue if offline
                if (!sent && offlineQueue.Count < MAX_OFFLINE_EVENTS)
                {
                    offlineQueue.Enqueue(new AnalyticsEvent
                    {
                        eventName = eventName,
                        parameters = eventData,
                        timestamp = DateTime.UtcNow
                    });
                }
            }
            catch (Exception ex)
            {
                Debug.LogError($"[Analytics] Error tracking event {eventName}: {ex.Message}");
            }
        }

        /// <summary>
        /// Set a global property that will be included with all events
        /// </summary>
        public void SetGlobalProperty(string key, object value)
        {
            globalProperties[key] = value;
        }

        /// <summary>
        /// Remove a global property
        /// </summary>
        public void RemoveGlobalProperty(string key)
        {
            globalProperties.Remove(key);
        }

        /// <summary>
        /// Set A/B test group for the user
        /// </summary>
        public void SetABTestGroup(string experimentName, string groupName)
        {
            abTestGroups[experimentName] = groupName;
            if (debugMode)
            {
                Debug.Log($"[Analytics] A/B Test: {experimentName} = {groupName}");
            }
        }

        /// <summary>
        /// Enable or disable analytics tracking
        /// </summary>
        public void SetAnalyticsEnabled(bool enabled)
        {
            enableAnalytics = enabled;
            PlayerPrefs.SetInt("Analytics_OptOut", enabled ? 0 : 1);
            PlayerPrefs.Save();
        }

        /// <summary>
        /// Hash sensitive data (e.g., user IDs) for privacy
        /// </summary>
        public string HashSensitiveData(string data)
        {
            if (!hashUserIds) return data;

            using (var sha256 = System.Security.Cryptography.SHA256.Create())
            {
                byte[] hashBytes = sha256.ComputeHash(System.Text.Encoding.UTF8.GetBytes(data));
                return BitConverter.ToString(hashBytes).Replace("-", "").ToLower();
            }
        }

#if UNITY_ANALYTICS
        private bool SendToUnityAnalytics(string eventName, Dictionary<string, object> data)
        {
            try
            {
                AnalyticsResult result = Analytics.CustomEvent(eventName, data);
                return result == AnalyticsResult.Ok;
            }
            catch (Exception ex)
            {
                Debug.LogError($"[Analytics] Unity Analytics error: {ex.Message}");
                return false;
            }
        }
#endif

        private bool SendToGoogleAnalytics(string eventName, Dictionary<string, object> data)
        {
            // Implement Google Analytics integration
            // This would use a Google Analytics SDK or REST API
            if (debugMode)
            {
                Debug.Log($"[Analytics] Would send to Google Analytics: {eventName}");
            }
            return false;
        }

        private bool SendToCustomBackend(string eventName, Dictionary<string, object> data)
        {
            // Implement custom backend integration
            if (debugMode)
            {
                Debug.Log($"[Analytics] Would send to custom backend: {eventName}");
            }
            return false;
        }

        private void ProcessOfflineQueue()
        {
            if (offlineQueue.Count == 0) return;

            Debug.Log($"[Analytics] Processing {offlineQueue.Count} offline events");
            
            while (offlineQueue.Count > 0)
            {
                var evt = offlineQueue.Dequeue();
                TrackEvent(evt.eventName, evt.parameters);
            }
        }

        private void OnApplicationPause(bool pauseStatus)
        {
            if (pauseStatus)
            {
                TrackEvent("app_paused");
            }
            else
            {
                TrackEvent("app_resumed");
            }
        }

        private void OnApplicationQuit()
        {
            TrackEvent("app_quit");
        }

        [Serializable]
        private class AnalyticsEvent
        {
            public string eventName;
            public Dictionary<string, object> parameters;
            public DateTime timestamp;
        }
    }
}'''

    def generate_event_tracker(self) -> str:
        """Generate event tracking system for gameplay events."""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

namespace StackTemplate.Analytics
{
    /// <summary>
    /// Specialized event tracker for common gameplay events
    /// Tracks: gameplay events, screen views, timing, custom dimensions
    /// Example: TrackLevelStart(5, "forest_dungeon", "normal");
    /// </summary>
    public class EventTracker : MonoBehaviour
    {
        [Header("Configuration")]
        [SerializeField] private bool trackScreenViews = true;
        [SerializeField] private bool trackTiming = true;
        [SerializeField] private bool autoTrackSceneChanges = true;

        private Dictionary<string, DateTime> timingStartTimes = new Dictionary<string, DateTime>();
        private string currentScreen;
        private DateTime screenStartTime;

        private void Start()
        {
            if (autoTrackSceneChanges)
            {
                UnityEngine.SceneManagement.SceneManager.sceneLoaded += OnSceneLoaded;
            }
        }

        private void OnDestroy()
        {
            if (autoTrackSceneChanges)
            {
                UnityEngine.SceneManagement.SceneManager.sceneLoaded -= OnSceneLoaded;
            }
        }

        private void OnSceneLoaded(UnityEngine.SceneManagement.Scene scene, UnityEngine.SceneManagement.LoadSceneMode mode)
        {
            TrackScreenView(scene.name);
        }

        #region Screen Tracking

        /// <summary>
        /// Track when user views a screen/scene
        /// </summary>
        public void TrackScreenView(string screenName)
        {
            if (!trackScreenViews) return;

            // Track time on previous screen
            if (!string.IsNullOrEmpty(currentScreen))
            {
                float timeOnScreen = (float)(DateTime.UtcNow - screenStartTime).TotalSeconds;
                AnalyticsManager.Instance.TrackEvent("screen_exit", new Dictionary<string, object>
                {
                    { "screen_name", currentScreen },
                    { "time_on_screen", timeOnScreen }
                });
            }

            currentScreen = screenName;
            screenStartTime = DateTime.UtcNow;

            AnalyticsManager.Instance.TrackEvent("screen_view", new Dictionary<string, object>
            {
                { "screen_name", screenName }
            });
        }

        #endregion

        #region Gameplay Events

        /// <summary>
        /// Track level start event
        /// Example: TrackLevelStart(5, "forest_dungeon", "hard");
        /// </summary>
        public void TrackLevelStart(int levelNumber, string levelName, string difficulty = "normal")
        {
            StartTiming($"level_{levelNumber}");

            AnalyticsManager.Instance.TrackEvent("level_start", new Dictionary<string, object>
            {
                { "level_number", levelNumber },
                { "level_name", levelName },
                { "difficulty", difficulty }
            });
        }

        /// <summary>
        /// Track level completion
        /// </summary>
        public void TrackLevelComplete(int levelNumber, string levelName, bool success, int score = 0, int attempts = 1)
        {
            float duration = EndTiming($"level_{levelNumber}");

            AnalyticsManager.Instance.TrackEvent("level_complete", new Dictionary<string, object>
            {
                { "level_number", levelNumber },
                { "level_name", levelName },
                { "success", success },
                { "score", score },
                { "attempts", attempts },
                { "duration", duration }
            });
        }

        /// <summary>
        /// Track item/power-up collection
        /// Example: TrackItemCollected("health_potion", "consumable", 1, "chest_drop");
        /// </summary>
        public void TrackItemCollected(string itemId, string itemType, int quantity = 1, string source = "")
        {
            AnalyticsManager.Instance.TrackEvent("item_collected", new Dictionary<string, object>
            {
                { "item_id", itemId },
                { "item_type", itemType },
                { "quantity", quantity },
                { "source", source }
            });
        }

        /// <summary>
        /// Track item usage
        /// </summary>
        public void TrackItemUsed(string itemId, string itemType, string context = "")
        {
            AnalyticsManager.Instance.TrackEvent("item_used", new Dictionary<string, object>
            {
                { "item_id", itemId },
                { "item_type", itemType },
                { "context", context }
            });
        }

        /// <summary>
        /// Track player death/game over
        /// </summary>
        public void TrackPlayerDeath(string cause, Vector3 location, int playerLevel = 1)
        {
            AnalyticsManager.Instance.TrackEvent("player_death", new Dictionary<string, object>
            {
                { "cause", cause },
                { "location_x", Mathf.RoundToInt(location.x) },
                { "location_y", Mathf.RoundToInt(location.y) },
                { "location_z", Mathf.RoundToInt(location.z) },
                { "player_level", playerLevel }
            });
        }

        /// <summary>
        /// Track boss or enemy defeat
        /// </summary>
        public void TrackEnemyDefeated(string enemyId, string enemyType, int playerLevel, float fightDuration)
        {
            AnalyticsManager.Instance.TrackEvent("enemy_defeated", new Dictionary<string, object>
            {
                { "enemy_id", enemyId },
                { "enemy_type", enemyType },
                { "player_level", playerLevel },
                { "fight_duration", fightDuration }
            });
        }

        /// <summary>
        /// Track quest/mission events
        /// </summary>
        public void TrackQuestEvent(string questId, string questName, string eventType)
        {
            // eventType: "started", "completed", "failed", "abandoned"
            AnalyticsManager.Instance.TrackEvent($"quest_{eventType}", new Dictionary<string, object>
            {
                { "quest_id", questId },
                { "quest_name", questName }
            });
        }

        /// <summary>
        /// Track tutorial events
        /// </summary>
        public void TrackTutorialEvent(string tutorialStep, string action)
        {
            // action: "started", "completed", "skipped"
            AnalyticsManager.Instance.TrackEvent($"tutorial_{action}", new Dictionary<string, object>
            {
                { "step", tutorialStep }
            });
        }

        #endregion

        #region Timing

        /// <summary>
        /// Start timing an event
        /// </summary>
        public void StartTiming(string eventId)
        {
            if (!trackTiming) return;
            timingStartTimes[eventId] = DateTime.UtcNow;
        }

        /// <summary>
        /// End timing and return duration in seconds
        /// </summary>
        public float EndTiming(string eventId)
        {
            if (!trackTiming) return 0f;

            if (timingStartTimes.TryGetValue(eventId, out DateTime startTime))
            {
                float duration = (float)(DateTime.UtcNow - startTime).TotalSeconds;
                timingStartTimes.Remove(eventId);
                return duration;
            }

            return 0f;
        }

        /// <summary>
        /// Track a timed event with automatic start/end
        /// </summary>
        public void TrackTimedEvent(string category, string eventId, float duration, Dictionary<string, object> additionalParams = null)
        {
            var parameters = new Dictionary<string, object>
            {
                { "category", category },
                { "duration", duration }
            };

            if (additionalParams != null)
            {
                foreach (var kvp in additionalParams)
                {
                    parameters[kvp.Key] = kvp.Value;
                }
            }

            AnalyticsManager.Instance.TrackEvent("timed_event", parameters);
        }

        #endregion

        #region Custom Events

        /// <summary>
        /// Track button/UI interaction
        /// </summary>
        public void TrackButtonClick(string buttonName, string screenName)
        {
            AnalyticsManager.Instance.TrackEvent("button_click", new Dictionary<string, object>
            {
                { "button_name", buttonName },
                { "screen_name", screenName }
            });
        }

        /// <summary>
        /// Track custom user action
        /// </summary>
        public void TrackCustomAction(string actionName, Dictionary<string, object> parameters = null)
        {
            AnalyticsManager.Instance.TrackEvent($"custom_{actionName}", parameters);
        }

        #endregion
    }
}'''

    def generate_user_property_tracker(self) -> str:
        """Generate user property tracking system."""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;
#if UNITY_ANALYTICS
using UnityEngine.Analytics;
#endif

namespace StackTemplate.Analytics
{
    /// <summary>
    /// Tracks user properties and demographics
    /// Handles: user attributes, progression, preferences, demographics (privacy-safe)
    /// Example: SetUserProperty("player_class", "warrior");
    /// </summary>
    public class UserPropertyTracker : MonoBehaviour
    {
        [Header("Configuration")]
        [SerializeField] private bool trackUserProperties = true;
        [SerializeField] private bool persistProperties = true;
        [SerializeField] private bool hashUserId = true;

        private Dictionary<string, object> userProperties = new Dictionary<string, object>();
        private string userId;
        private const string PREFS_PREFIX = "Analytics_UserProp_";

        private void Start()
        {
            InitializeUserId();
            LoadPersistedProperties();
        }

        #region User Identity

        /// <summary>
        /// Initialize user ID (hashed for privacy)
        /// </summary>
        private void InitializeUserId()
        {
            // Try to get existing user ID
            userId = PlayerPrefs.GetString("Analytics_UserId", "");

            if (string.IsNullOrEmpty(userId))
            {
                // Generate new user ID
                userId = Guid.NewGuid().ToString();
                PlayerPrefs.SetString("Analytics_UserId", userId);
                PlayerPrefs.Save();

                // Track as new user
                AnalyticsManager.Instance.TrackEvent("new_user", new Dictionary<string, object>
                {
                    { "first_launch", DateTime.UtcNow.ToString("o") }
                });
            }

            // Hash the user ID if privacy mode is enabled
            string analyticsUserId = hashUserId ? 
                AnalyticsManager.Instance.HashSensitiveData(userId) : 
                userId;

#if UNITY_ANALYTICS
            Analytics.SetUserId(analyticsUserId);
#endif

            AnalyticsManager.Instance.SetGlobalProperty("user_id", analyticsUserId);
        }

        /// <summary>
        /// Get the current user ID (hashed if privacy enabled)
        /// </summary>
        public string GetUserId()
        {
            return hashUserId ? 
                AnalyticsManager.Instance.HashSensitiveData(userId) : 
                userId;
        }

        #endregion

        #region User Properties

        /// <summary>
        /// Set a user property
        /// Example: SetUserProperty("vip_level", 3);
        /// </summary>
        public void SetUserProperty(string key, object value)
        {
            if (!trackUserProperties) return;

            userProperties[key] = value;

            // Persist if enabled
            if (persistProperties)
            {
                SaveProperty(key, value);
            }

            // Set as global property for all events
            AnalyticsManager.Instance.SetGlobalProperty(key, value);

            // Track property change
            AnalyticsManager.Instance.TrackEvent("user_property_set", new Dictionary<string, object>
            {
                { "property_name", key },
                { "property_value", value.ToString() }
            });
        }

        /// <summary>
        /// Get a user property
        /// </summary>
        public object GetUserProperty(string key)
        {
            return userProperties.ContainsKey(key) ? userProperties[key] : null;
        }

        /// <summary>
        /// Remove a user property
        /// </summary>
        public void RemoveUserProperty(string key)
        {
            userProperties.Remove(key);
            PlayerPrefs.DeleteKey(PREFS_PREFIX + key);
            AnalyticsManager.Instance.RemoveGlobalProperty(key);
        }

        #endregion

        #region Progression Properties

        /// <summary>
        /// Set player level
        /// </summary>
        public void SetPlayerLevel(int level)
        {
            SetUserProperty("player_level", level);
        }

        /// <summary>
        /// Set player experience
        /// </summary>
        public void SetPlayerExperience(int experience)
        {
            SetUserProperty("player_experience", experience);
        }

        /// <summary>
        /// Set player class/character
        /// </summary>
        public void SetPlayerClass(string className)
        {
            SetUserProperty("player_class", className);
        }

        /// <summary>
        /// Set total play time in hours
        /// </summary>
        public void SetTotalPlayTime(float hours)
        {
            SetUserProperty("total_play_time", hours);
        }

        /// <summary>
        /// Set player progression stage
        /// </summary>
        public void SetProgressionStage(string stage)
        {
            // Examples: "tutorial", "early_game", "mid_game", "end_game"
            SetUserProperty("progression_stage", stage);
        }

        #endregion

        #region Game-Specific Properties

        /// <summary>
        /// Set achievement count
        /// </summary>
        public void SetAchievementCount(int count)
        {
            SetUserProperty("achievement_count", count);
        }

        /// <summary>
        /// Set whether player is a paying user
        /// </summary>
        public void SetPayingUser(bool isPaying, float totalSpent = 0f)
        {
            SetUserProperty("is_paying_user", isPaying);
            if (totalSpent > 0)
            {
                SetUserProperty("total_spent", totalSpent);
            }
        }

        /// <summary>
        /// Set player's preferred language
        /// </summary>
        public void SetLanguage(string languageCode)
        {
            SetUserProperty("language", languageCode);
        }

        /// <summary>
        /// Set player's country (for localization, not tracking)
        /// </summary>
        public void SetCountry(string countryCode)
        {
            SetUserProperty("country", countryCode);
        }

        /// <summary>
        /// Set guild/clan membership
        /// </summary>
        public void SetGuildMembership(string guildId, string guildName)
        {
            SetUserProperty("guild_id", guildId);
            SetUserProperty("guild_name", guildName);
        }

        #endregion

        #region Preferences

        /// <summary>
        /// Track user preferences (e.g., graphics quality, difficulty)
        /// </summary>
        public void SetPreference(string preferenceName, string value)
        {
            SetUserProperty($"pref_{preferenceName}", value);
        }

        /// <summary>
        /// Set graphics quality preference
        /// </summary>
        public void SetGraphicsQuality(string quality)
        {
            // Examples: "low", "medium", "high", "ultra"
            SetPreference("graphics_quality", quality);
        }

        /// <summary>
        /// Set audio preferences
        /// </summary>
        public void SetAudioPreferences(float musicVolume, float sfxVolume)
        {
            SetPreference("music_volume", musicVolume.ToString("F2"));
            SetPreference("sfx_volume", sfxVolume.ToString("F2"));
        }

        #endregion

        #region Demographics (Privacy-Safe)

        /// <summary>
        /// Set age range (instead of exact age for privacy)
        /// </summary>
        public void SetAgeRange(string ageRange)
        {
            // Examples: "13-17", "18-24", "25-34", "35-44", "45+"
            SetUserProperty("age_range", ageRange);
        }

        /// <summary>
        /// Set gender (optional, privacy-safe)
        /// </summary>
        public void SetGender(string gender)
        {
            // Examples: "male", "female", "other", "prefer_not_to_say"
            SetUserProperty("gender", gender);
        }

        #endregion

        #region Persistence

        private void SaveProperty(string key, object value)
        {
            string prefKey = PREFS_PREFIX + key;
            
            if (value is int intValue)
            {
                PlayerPrefs.SetInt(prefKey, intValue);
            }
            else if (value is float floatValue)
            {
                PlayerPrefs.SetFloat(prefKey, floatValue);
            }
            else if (value is bool boolValue)
            {
                PlayerPrefs.SetInt(prefKey, boolValue ? 1 : 0);
            }
            else
            {
                PlayerPrefs.SetString(prefKey, value.ToString());
            }

            PlayerPrefs.Save();
        }

        private void LoadPersistedProperties()
        {
            // This would require a more complex system to know what properties were saved
            // For now, this is a placeholder for the persistence system
        }

        #endregion

        #region Utility

        /// <summary>
        /// Export all user properties as dictionary
        /// </summary>
        public Dictionary<string, object> ExportProperties()
        {
            return new Dictionary<string, object>(userProperties);
        }

        /// <summary>
        /// Clear all user properties (GDPR compliance)
        /// </summary>
        public void ClearAllProperties()
        {
            foreach (var key in userProperties.Keys)
            {
                RemoveUserProperty(key);
            }

            userProperties.Clear();
            
            AnalyticsManager.Instance.TrackEvent("user_data_cleared");
        }

        #endregion
    }
}'''
