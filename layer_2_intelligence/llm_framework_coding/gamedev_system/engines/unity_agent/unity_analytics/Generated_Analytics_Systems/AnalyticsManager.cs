using UnityEngine;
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
}