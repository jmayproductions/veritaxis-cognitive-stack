using UnityEngine;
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
}