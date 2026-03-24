using UnityEngine;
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
}