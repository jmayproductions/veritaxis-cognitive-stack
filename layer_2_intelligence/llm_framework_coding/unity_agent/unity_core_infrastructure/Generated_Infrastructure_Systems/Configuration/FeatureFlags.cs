using System;
using System.Collections.Generic;
using UnityEngine;

namespace CoreInfrastructure.Configuration
{
    /// <summary>
    /// Feature flag system for A/B testing and gradual feature rollout.
    /// Allows enabling/disabling features at runtime without code changes.
    /// 
    /// Usage:
    ///   FeatureFlags.Register("new_ui", false);
    ///   if (FeatureFlags.IsEnabled("new_ui")) { ... }
    ///   FeatureFlags.EnableForPercentage("beta_feature", 10f);
    /// </summary>
    public class FeatureFlags : MonoBehaviour
    {
        [Serializable]
        public class FeatureFlag
        {
            public string Name;
            public bool DefaultValue;
            public bool CurrentValue;
            public float RolloutPercentage = 100f; // 0-100
            public DateTime EnabledDate;
            public string Description;
            public List<string> EnabledForUsers = new List<string>();
        }
        
        private static FeatureFlags instance;
        public static FeatureFlags Instance
        {
            get
            {
                if (instance == null)
                {
                    var go = new GameObject("[FeatureFlags]");
                    instance = go.AddComponent<FeatureFlags>();
                    DontDestroyOnLoad(go);
                }
                return instance;
            }
        }
        
        [SerializeField] private List<FeatureFlag> flags = new List<FeatureFlag>();
        private readonly Dictionary<string, FeatureFlag> flagDict = new Dictionary<string, FeatureFlag>();
        private readonly object flagLock = new object();
        
        [Header("Settings")]
        [Tooltip("User ID for percentage-based rollouts")]
        [SerializeField] private string userId = "";
        
        [Tooltip("Auto-save flag changes")]
        [SerializeField] private bool autoSave = true;
        
        private void Awake()
        {
            if (instance != null && instance != this)
            {
                Destroy(gameObject);
                return;
            }
            instance = this;
            DontDestroyOnLoad(gameObject);
            
            // Generate user ID if not set
            if (string.IsNullOrEmpty(userId))
            {
                userId = SystemInfo.deviceUniqueIdentifier;
            }
            
            LoadFlags();
            RebuildFlagDictionary();
        }
        
        /// <summary>
        /// Register a new feature flag.
        /// </summary>
        public static void Register(string flagName, bool defaultValue, string description = "")
        {
            lock (Instance.flagLock)
            {
                if (Instance.flagDict.ContainsKey(flagName))
                {
                    Debug.LogWarning($"[FeatureFlags] Flag already registered: {flagName}");
                    return;
                }
                
                var flag = new FeatureFlag
                {
                    Name = flagName,
                    DefaultValue = defaultValue,
                    CurrentValue = defaultValue,
                    EnabledDate = DateTime.Now,
                    Description = description
                };
                
                Instance.flags.Add(flag);
                Instance.flagDict[flagName] = flag;
                
                if (Instance.autoSave)
                {
                    Instance.SaveFlags();
                }
                
                Debug.Log($"[FeatureFlags] Registered: {flagName} = {defaultValue}");
            }
        }
        
        /// <summary>
        /// Check if a feature is enabled.
        /// </summary>
        public static bool IsEnabled(string flagName)
        {
            lock (Instance.flagLock)
            {
                if (Instance.flagDict.TryGetValue(flagName, out var flag))
                {
                    // Check rollout percentage
                    if (flag.RolloutPercentage < 100f)
                    {
                        return flag.CurrentValue && IsUserInRollout(Instance.userId, flag.RolloutPercentage);
                    }
                    
                    // Check user whitelist
                    if (flag.EnabledForUsers.Count > 0)
                    {
                        return flag.CurrentValue && flag.EnabledForUsers.Contains(Instance.userId);
                    }
                    
                    return flag.CurrentValue;
                }
                
                Debug.LogWarning($"[FeatureFlags] Unknown flag: {flagName}");
                return false;
            }
        }
        
        /// <summary>
        /// Enable a feature flag.
        /// </summary>
        public static void Enable(string flagName)
        {
            SetFlag(flagName, true);
        }
        
        /// <summary>
        /// Disable a feature flag.
        /// </summary>
        public static void Disable(string flagName)
        {
            SetFlag(flagName, false);
        }
        
        /// <summary>
        /// Set a feature flag value.
        /// </summary>
        public static void SetFlag(string flagName, bool value)
        {
            lock (Instance.flagLock)
            {
                if (Instance.flagDict.TryGetValue(flagName, out var flag))
                {
                    flag.CurrentValue = value;
                    
                    if (Instance.autoSave)
                    {
                        Instance.SaveFlags();
                    }
                    
                    Debug.Log($"[FeatureFlags] Set {flagName} = {value}");
                }
                else
                {
                    Debug.LogWarning($"[FeatureFlags] Cannot set unknown flag: {flagName}");
                }
            }
        }
        
        /// <summary>
        /// Enable feature for a percentage of users (gradual rollout).
        /// </summary>
        public static void EnableForPercentage(string flagName, float percentage)
        {
            lock (Instance.flagLock)
            {
                if (Instance.flagDict.TryGetValue(flagName, out var flag))
                {
                    flag.RolloutPercentage = Mathf.Clamp(percentage, 0f, 100f);
                    flag.CurrentValue = true;
                    
                    if (Instance.autoSave)
                    {
                        Instance.SaveFlags();
                    }
                    
                    Debug.Log($"[FeatureFlags] {flagName} enabled for {percentage}% of users");
                }
            }
        }
        
        /// <summary>
        /// Enable feature for specific users.
        /// </summary>
        public static void EnableForUsers(string flagName, params string[] userIds)
        {
            lock (Instance.flagLock)
            {
                if (Instance.flagDict.TryGetValue(flagName, out var flag))
                {
                    flag.EnabledForUsers.Clear();
                    flag.EnabledForUsers.AddRange(userIds);
                    flag.CurrentValue = true;
                    
                    if (Instance.autoSave)
                    {
                        Instance.SaveFlags();
                    }
                    
                    Debug.Log($"[FeatureFlags] {flagName} enabled for {userIds.Length} users");
                }
            }
        }
        
        /// <summary>
        /// Determine if user is in rollout percentage using consistent hashing.
        /// </summary>
        private static bool IsUserInRollout(string userId, float percentage)
        {
            if (percentage >= 100f) return true;
            if (percentage <= 0f) return false;
            
            // Use consistent hashing to determine if user is in rollout
            int hash = userId.GetHashCode();
            int bucket = Math.Abs(hash % 100);
            return bucket < percentage;
        }
        
        /// <summary>
        /// Get all registered flags.
        /// </summary>
        public static FeatureFlag[] GetAllFlags()
        {
            lock (Instance.flagLock)
            {
                return Instance.flags.ToArray();
            }
        }
        
        /// <summary>
        /// Reset flag to default value.
        /// </summary>
        public static void Reset(string flagName)
        {
            lock (Instance.flagLock)
            {
                if (Instance.flagDict.TryGetValue(flagName, out var flag))
                {
                    flag.CurrentValue = flag.DefaultValue;
                    flag.RolloutPercentage = 100f;
                    flag.EnabledForUsers.Clear();
                    
                    if (Instance.autoSave)
                    {
                        Instance.SaveFlags();
                    }
                    
                    Debug.Log($"[FeatureFlags] Reset {flagName} to {flag.DefaultValue}");
                }
            }
        }
        
        /// <summary>
        /// Reset all flags to default values.
        /// </summary>
        public static void ResetAll()
        {
            lock (Instance.flagLock)
            {
                foreach (var flag in Instance.flags)
                {
                    flag.CurrentValue = flag.DefaultValue;
                    flag.RolloutPercentage = 100f;
                    flag.EnabledForUsers.Clear();
                }
                
                if (Instance.autoSave)
                {
                    Instance.SaveFlags();
                }
                
                Debug.Log("[FeatureFlags] Reset all flags");
            }
        }
        
        /// <summary>
        /// Save flags to PlayerPrefs.
        /// </summary>
        private void SaveFlags()
        {
            string json = JsonUtility.ToJson(new { flags = this.flags }, false);
            PlayerPrefs.SetString("FeatureFlags", json);
            PlayerPrefs.Save();
        }
        
        /// <summary>
        /// Load flags from PlayerPrefs.
        /// </summary>
        private void LoadFlags()
        {
            if (PlayerPrefs.HasKey("FeatureFlags"))
            {
                try
                {
                    string json = PlayerPrefs.GetString("FeatureFlags");
                    var data = JsonUtility.FromJson<FlagContainer>(json);
                    flags = data.flags;
                    Debug.Log($"[FeatureFlags] Loaded {flags.Count} flags");
                }
                catch (Exception ex)
                {
                    Debug.LogError($"[FeatureFlags] Failed to load flags: {ex.Message}");
                }
            }
        }
        
        /// <summary>
        /// Rebuild flag dictionary from list.
        /// </summary>
        private void RebuildFlagDictionary()
        {
            lock (flagLock)
            {
                flagDict.Clear();
                foreach (var flag in flags)
                {
                    flagDict[flag.Name] = flag;
                }
            }
        }
        
        [Serializable]
        private class FlagContainer
        {
            public List<FeatureFlag> flags = new List<FeatureFlag>();
        }
        
        private void OnDestroy()
        {
            if (instance == this)
            {
                if (autoSave)
                {
                    SaveFlags();
                }
                instance = null;
            }
        }
    }
}