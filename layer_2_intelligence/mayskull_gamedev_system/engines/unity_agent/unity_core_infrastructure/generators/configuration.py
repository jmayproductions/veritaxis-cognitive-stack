"""
Configuration Generator
Generates configuration management, feature flags, and module registry systems
"""

class ConfigurationGenerator:
    """Generates configuration and module management infrastructure"""
    
    def __init__(self):
        self.namespace = "CoreInfrastructure.Configuration"
    
    def generate_config_manager(self) -> str:
        """
        Generates centralized configuration manager with hot reload and validation
        """
        return '''using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace CoreInfrastructure.Configuration
{
    /// <summary>
    /// Centralized configuration management system.
    /// Supports JSON and ScriptableObject configs with hot reload and validation.
    /// 
    /// Usage:
    ///   ConfigManager.Load<GameConfig>("game_config");
    ///   var config = ConfigManager.Get<GameConfig>();
    ///   ConfigManager.Set("difficulty", 2);
    /// </summary>
    public class ConfigManager : MonoBehaviour
    {
        [Serializable]
        public class ConfigEntry
        {
            public string Key;
            public string JsonData;
            public Type ConfigType;
            public object ConfigObject;
            public DateTime LastModified;
        }
        
        private static ConfigManager instance;
        public static ConfigManager Instance
        {
            get
            {
                if (instance == null)
                {
                    var go = new GameObject("[ConfigManager]");
                    instance = go.AddComponent<ConfigManager>();
                    DontDestroyOnLoad(go);
                }
                return instance;
            }
        }
        
        private readonly Dictionary<string, ConfigEntry> configs = new Dictionary<string, ConfigEntry>();
        private readonly Dictionary<Type, string> typeToKey = new Dictionary<Type, string>();
        private readonly object configLock = new object();
        
        [Header("Settings")]
        [Tooltip("Config files directory relative to StreamingAssets")]
        [SerializeField] private string configDirectory = "Configs";
        
        [Tooltip("Enable hot reload (editor only)")]
        [SerializeField] private bool enableHotReload = true;
        
        [Tooltip("Hot reload check interval in seconds")]
        [SerializeField] private float hotReloadInterval = 2f;
        
        [Header("Statistics")]
        [SerializeField] private int loadedConfigs = 0;
        [SerializeField] private int failedLoads = 0;
        
        private float nextHotReloadCheck = 0f;
        
        private void Awake()
        {
            if (instance != null && instance != this)
            {
                Destroy(gameObject);
                return;
            }
            instance = this;
            DontDestroyOnLoad(gameObject);
        }
        
        private void Update()
        {
            #if UNITY_EDITOR
            if (enableHotReload && Time.time >= nextHotReloadCheck)
            {
                nextHotReloadCheck = Time.time + hotReloadInterval;
                CheckForConfigChanges();
            }
            #endif
        }
        
        /// <summary>
        /// Load configuration from JSON file.
        /// </summary>
        public T Load<T>(string configName) where T : class, new()
        {
            string path = GetConfigPath(configName);
            
            if (!File.Exists(path))
            {
                Debug.LogWarning($"[ConfigManager] Config file not found: {path}. Creating default.");
                T defaultConfig = new T();
                Save(configName, defaultConfig);
                return defaultConfig;
            }
            
            try
            {
                string json = File.ReadAllText(path);
                T config = JsonUtility.FromJson<T>(json);
                
                lock (configLock)
                {
                    var entry = new ConfigEntry
                    {
                        Key = configName,
                        JsonData = json,
                        ConfigType = typeof(T),
                        ConfigObject = config,
                        LastModified = File.GetLastWriteTime(path)
                    };
                    
                    configs[configName] = entry;
                    typeToKey[typeof(T)] = configName;
                    loadedConfigs = configs.Count;
                }
                
                Debug.Log($"[ConfigManager] Loaded config: {configName}");
                return config;
            }
            catch (Exception ex)
            {
                Debug.LogError($"[ConfigManager] Failed to load {configName}: {ex.Message}");
                failedLoads++;
                return new T();
            }
        }
        
        /// <summary>
        /// Load configuration from ScriptableObject.
        /// </summary>
        public T LoadScriptableObject<T>(string resourcePath) where T : ScriptableObject
        {
            T config = Resources.Load<T>(resourcePath);
            
            if (config == null)
            {
                Debug.LogError($"[ConfigManager] ScriptableObject not found: {resourcePath}");
                failedLoads++;
                return null;
            }
            
            lock (configLock)
            {
                var entry = new ConfigEntry
                {
                    Key = resourcePath,
                    ConfigType = typeof(T),
                    ConfigObject = config,
                    LastModified = DateTime.Now
                };
                
                configs[resourcePath] = entry;
                typeToKey[typeof(T)] = resourcePath;
                loadedConfigs = configs.Count;
            }
            
            Debug.Log($"[ConfigManager] Loaded ScriptableObject: {resourcePath}");
            return config;
        }
        
        /// <summary>
        /// Save configuration to JSON file.
        /// </summary>
        public void Save<T>(string configName, T config) where T : class
        {
            try
            {
                string json = JsonUtility.ToJson(config, true);
                string path = GetConfigPath(configName);
                
                // Ensure directory exists
                string directory = Path.GetDirectoryName(path);
                if (!Directory.Exists(directory))
                {
                    Directory.CreateDirectory(directory);
                }
                
                File.WriteAllText(path, json);
                
                lock (configLock)
                {
                    if (configs.TryGetValue(configName, out var entry))
                    {
                        entry.JsonData = json;
                        entry.ConfigObject = config;
                        entry.LastModified = DateTime.Now;
                    }
                }
                
                Debug.Log($"[ConfigManager] Saved config: {configName}");
            }
            catch (Exception ex)
            {
                Debug.LogError($"[ConfigManager] Failed to save {configName}: {ex.Message}");
            }
        }
        
        /// <summary>
        /// Get loaded configuration by type.
        /// </summary>
        public T Get<T>() where T : class
        {
            lock (configLock)
            {
                if (typeToKey.TryGetValue(typeof(T), out string key))
                {
                    if (configs.TryGetValue(key, out var entry))
                    {
                        return entry.ConfigObject as T;
                    }
                }
            }
            
            Debug.LogWarning($"[ConfigManager] Config not loaded: {typeof(T).Name}");
            return null;
        }
        
        /// <summary>
        /// Get loaded configuration by name.
        /// </summary>
        public T Get<T>(string configName) where T : class
        {
            lock (configLock)
            {
                if (configs.TryGetValue(configName, out var entry))
                {
                    return entry.ConfigObject as T;
                }
            }
            
            Debug.LogWarning($"[ConfigManager] Config not found: {configName}");
            return null;
        }
        
        /// <summary>
        /// Set a configuration value by path (dot notation).
        /// </summary>
        public bool Set<T>(string path, object value) where T : class
        {
            T config = Get<T>();
            if (config == null) return false;
            
            try
            {
                var type = typeof(T);
                var property = type.GetProperty(path);
                
                if (property != null && property.CanWrite)
                {
                    property.SetValue(config, value);
                    
                    // Auto-save if from JSON
                    if (typeToKey.TryGetValue(typeof(T), out string key))
                    {
                        Save(key, config);
                    }
                    
                    return true;
                }
                
                Debug.LogError($"[ConfigManager] Property not found or not writable: {path}");
                return false;
            }
            catch (Exception ex)
            {
                Debug.LogError($"[ConfigManager] Failed to set {path}: {ex.Message}");
                return false;
            }
        }
        
        /// <summary>
        /// Check for config file changes and reload if modified.
        /// </summary>
        private void CheckForConfigChanges()
        {
            lock (configLock)
            {
                foreach (var entry in configs.Values)
                {
                    // Only check JSON configs
                    if (string.IsNullOrEmpty(entry.JsonData)) continue;
                    
                    string path = GetConfigPath(entry.Key);
                    if (!File.Exists(path)) continue;
                    
                    DateTime lastModified = File.GetLastWriteTime(path);
                    if (lastModified > entry.LastModified)
                    {
                        Debug.Log($"[ConfigManager] Hot reloading config: {entry.Key}");
                        
                        try
                        {
                            string json = File.ReadAllText(path);
                            JsonUtility.FromJsonOverwrite(json, entry.ConfigObject);
                            entry.JsonData = json;
                            entry.LastModified = lastModified;
                        }
                        catch (Exception ex)
                        {
                            Debug.LogError($"[ConfigManager] Hot reload failed for {entry.Key}: {ex.Message}");
                        }
                    }
                }
            }
        }
        
        /// <summary>
        /// Get full path to config file.
        /// </summary>
        private string GetConfigPath(string configName)
        {
            string streamingAssetsPath = Application.streamingAssetsPath;
            return Path.Combine(streamingAssetsPath, configDirectory, configName + ".json");
        }
        
        /// <summary>
        /// Reload a specific config from disk.
        /// </summary>
        public void Reload<T>(string configName) where T : class, new()
        {
            Load<T>(configName);
        }
        
        /// <summary>
        /// Unload a configuration.
        /// </summary>
        public void Unload(string configName)
        {
            lock (configLock)
            {
                if (configs.TryGetValue(configName, out var entry))
                {
                    typeToKey.Remove(entry.ConfigType);
                    configs.Remove(configName);
                    loadedConfigs = configs.Count;
                    Debug.Log($"[ConfigManager] Unloaded config: {configName}");
                }
            }
        }
        
        private void OnDestroy()
        {
            if (instance == this)
            {
                instance = null;
            }
        }
    }
    
    // Example configuration classes
    
    /// <summary>
    /// Example game configuration.
    /// </summary>
    [Serializable]
    public class GameConfig
    {
        public string GameVersion = "1.0.0";
        public int TargetFrameRate = 60;
        public bool EnableVSync = true;
        public float MasterVolume = 1.0f;
        public int DifficultyLevel = 1;
    }
    
    /// <summary>
    /// Example graphics configuration.
    /// </summary>
    [Serializable]
    public class GraphicsConfig
    {
        public int QualityLevel = 2;
        public int ResolutionWidth = 1920;
        public int ResolutionHeight = 1080;
        public bool Fullscreen = true;
        public int AntiAliasing = 4;
        public float RenderScale = 1.0f;
    }
}'''
    
    def generate_feature_flags(self) -> str:
        """
        Generates feature toggle system with A/B testing and gradual rollout
        """
        return '''using System;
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
}'''
    
    def generate_module_registry(self) -> str:
        """
        Generates module discovery and initialization system with dependency ordering
        """
        return '''using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace CoreInfrastructure.Configuration
{
    /// <summary>
    /// Module information.
    /// </summary>
    [Serializable]
    public class ModuleInfo
    {
        public string Name;
        public string Version;
        public int ModuleNumber;
        public List<string> Dependencies = new List<string>();
        public bool IsInitialized;
        public DateTime LoadedTime;
        public string Description;
    }
    
    /// <summary>
    /// Interface for loadable modules.
    /// </summary>
    public interface IModule
    {
        /// <summary>Module information</summary>
        ModuleInfo Info { get; }
        
        /// <summary>Initialize the module</summary>
        void Initialize();
        
        /// <summary>Shutdown the module</summary>
        void Shutdown();
    }
    
    /// <summary>
    /// Module Registry for managing and initializing game modules.
    /// Handles dependency resolution and initialization ordering.
    /// 
    /// Usage:
    ///   ModuleRegistry.Register(myModule);
    ///   ModuleRegistry.InitializeAll();
    /// </summary>
    public class ModuleRegistry : MonoBehaviour
    {
        private static ModuleRegistry instance;
        public static ModuleRegistry Instance
        {
            get
            {
                if (instance == null)
                {
                    var go = new GameObject("[ModuleRegistry]");
                    instance = go.AddComponent<ModuleRegistry>();
                    DontDestroyOnLoad(go);
                }
                return instance;
            }
        }
        
        [SerializeField] private List<ModuleInfo> registeredModules = new List<ModuleInfo>();
        private readonly Dictionary<string, IModule> modules = new Dictionary<string, IModule>();
        private readonly object moduleLock = new object();
        
        [Header("Settings")]
        [Tooltip("Validate module versions on registration")]
        [SerializeField] private bool validateVersions = true;
        
        [Tooltip("Require all dependencies to be satisfied")]
        [SerializeField] private bool strictDependencies = true;
        
        [Header("Statistics")]
        [SerializeField] private int totalModules = 0;
        [SerializeField] private int initializedModules = 0;
        [SerializeField] private int failedModules = 0;
        
        private void Awake()
        {
            if (instance != null && instance != this)
            {
                Destroy(gameObject);
                return;
            }
            instance = this;
            DontDestroyOnLoad(gameObject);
        }
        
        /// <summary>
        /// Register a module.
        /// </summary>
        public static void Register(IModule module)
        {
            if (module == null)
            {
                Debug.LogError("[ModuleRegistry] Cannot register null module");
                return;
            }
            
            lock (Instance.moduleLock)
            {
                string moduleName = module.Info.Name;
                
                if (Instance.modules.ContainsKey(moduleName))
                {
                    Debug.LogWarning($"[ModuleRegistry] Module already registered: {moduleName}");
                    return;
                }
                
                // Validate version if enabled
                if (Instance.validateVersions && !IsValidVersion(module.Info.Version))
                {
                    Debug.LogError($"[ModuleRegistry] Invalid version format for {moduleName}: {module.Info.Version}");
                    Instance.failedModules++;
                    return;
                }
                
                Instance.modules[moduleName] = module;
                Instance.registeredModules.Add(module.Info);
                Instance.totalModules = Instance.modules.Count;
                
                module.Info.LoadedTime = DateTime.Now;
                
                Debug.Log($"[ModuleRegistry] Registered module: {moduleName} v{module.Info.Version}");
            }
        }
        
        /// <summary>
        /// Initialize all registered modules in dependency order.
        /// </summary>
        public static void InitializeAll()
        {
            lock (Instance.moduleLock)
            {
                Debug.Log("[ModuleRegistry] Initializing all modules...");
                
                // Get initialization order based on dependencies
                var orderedModules = GetInitializationOrder();
                
                if (orderedModules == null)
                {
                    Debug.LogError("[ModuleRegistry] Failed to resolve module dependencies");
                    return;
                }
                
                // Initialize in order
                foreach (var moduleName in orderedModules)
                {
                    if (Instance.modules.TryGetValue(moduleName, out var module))
                    {
                        try
                        {
                            if (!module.Info.IsInitialized)
                            {
                                Debug.Log($"[ModuleRegistry] Initializing {moduleName}...");
                                module.Initialize();
                                module.Info.IsInitialized = true;
                                Instance.initializedModules++;
                            }
                        }
                        catch (Exception ex)
                        {
                            Debug.LogError($"[ModuleRegistry] Failed to initialize {moduleName}: {ex.Message}\\n{ex.StackTrace}");
                            Instance.failedModules++;
                        }
                    }
                }
                
                Debug.Log($"[ModuleRegistry] Initialization complete: {Instance.initializedModules} succeeded, {Instance.failedModules} failed");
            }
        }
        
        /// <summary>
        /// Get module initialization order based on dependencies (topological sort).
        /// </summary>
        private static List<string> GetInitializationOrder()
        {
            var result = new List<string>();
            var visited = new HashSet<string>();
            var visiting = new HashSet<string>();
            
            bool Visit(string moduleName)
            {
                if (visited.Contains(moduleName)) return true;
                
                if (visiting.Contains(moduleName))
                {
                    Debug.LogError($"[ModuleRegistry] Circular dependency detected involving {moduleName}");
                    return false;
                }
                
                if (!Instance.modules.ContainsKey(moduleName))
                {
                    if (Instance.strictDependencies)
                    {
                        Debug.LogError($"[ModuleRegistry] Missing dependency: {moduleName}");
                        return false;
                    }
                    else
                    {
                        Debug.LogWarning($"[ModuleRegistry] Missing optional dependency: {moduleName}");
                        return true;
                    }
                }
                
                visiting.Add(moduleName);
                
                var module = Instance.modules[moduleName];
                foreach (var dependency in module.Info.Dependencies)
                {
                    if (!Visit(dependency))
                    {
                        return false;
                    }
                }
                
                visiting.Remove(moduleName);
                visited.Add(moduleName);
                result.Add(moduleName);
                
                return true;
            }
            
            // Visit all modules
            foreach (var moduleName in Instance.modules.Keys)
            {
                if (!Visit(moduleName))
                {
                    return null; // Failed to resolve dependencies
                }
            }
            
            return result;
        }
        
        /// <summary>
        /// Get a registered module by name.
        /// </summary>
        public static T GetModule<T>(string moduleName) where T : class, IModule
        {
            lock (Instance.moduleLock)
            {
                if (Instance.modules.TryGetValue(moduleName, out var module))
                {
                    return module as T;
                }
                
                Debug.LogWarning($"[ModuleRegistry] Module not found: {moduleName}");
                return null;
            }
        }
        
        /// <summary>
        /// Check if a module is registered.
        /// </summary>
        public static bool IsRegistered(string moduleName)
        {
            lock (Instance.moduleLock)
            {
                return Instance.modules.ContainsKey(moduleName);
            }
        }
        
        /// <summary>
        /// Check if a module is initialized.
        /// </summary>
        public static bool IsInitialized(string moduleName)
        {
            lock (Instance.moduleLock)
            {
                if (Instance.modules.TryGetValue(moduleName, out var module))
                {
                    return module.Info.IsInitialized;
                }
                return false;
            }
        }
        
        /// <summary>
        /// Shutdown all modules in reverse order.
        /// </summary>
        public static void ShutdownAll()
        {
            lock (Instance.moduleLock)
            {
                Debug.Log("[ModuleRegistry] Shutting down all modules...");
                
                var orderedModules = GetInitializationOrder();
                if (orderedModules != null)
                {
                    orderedModules.Reverse();
                    
                    foreach (var moduleName in orderedModules)
                    {
                        if (Instance.modules.TryGetValue(moduleName, out var module))
                        {
                            if (module.Info.IsInitialized)
                            {
                                try
                                {
                                    Debug.Log($"[ModuleRegistry] Shutting down {moduleName}...");
                                    module.Shutdown();
                                    module.Info.IsInitialized = false;
                                    Instance.initializedModules--;
                                }
                                catch (Exception ex)
                                {
                                    Debug.LogError($"[ModuleRegistry] Failed to shutdown {moduleName}: {ex.Message}");
                                }
                            }
                        }
                    }
                }
                
                Debug.Log("[ModuleRegistry] Shutdown complete");
            }
        }
        
        /// <summary>
        /// Validate version string format (e.g., "1.0.0").
        /// </summary>
        private static bool IsValidVersion(string version)
        {
            if (string.IsNullOrEmpty(version)) return false;
            
            var parts = version.Split('.');
            if (parts.Length != 3) return false;
            
            return parts.All(p => int.TryParse(p, out _));
        }
        
        /// <summary>
        /// Get all registered module information.
        /// </summary>
        public static ModuleInfo[] GetAllModules()
        {
            lock (Instance.moduleLock)
            {
                return Instance.registeredModules.ToArray();
            }
        }
        
        private void OnDestroy()
        {
            if (instance == this)
            {
                ShutdownAll();
                instance = null;
            }
        }
    }
}'''
    
    def generate(self, output_dir: str) -> dict:
        """Generate all configuration files"""
        import os
        
        results = {
            'ConfigManager': os.path.join(output_dir, 'ConfigManager.cs'),
            'FeatureFlags': os.path.join(output_dir, 'FeatureFlags.cs'),
            'ModuleRegistry': os.path.join(output_dir, 'ModuleRegistry.cs')
        }
        
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate ConfigManager
        with open(results['ConfigManager'], 'w', encoding='utf-8') as f:
            f.write(self.generate_config_manager())
        
        # Generate FeatureFlags
        with open(results['FeatureFlags'], 'w', encoding='utf-8') as f:
            f.write(self.generate_feature_flags())
        
        # Generate ModuleRegistry
        with open(results['ModuleRegistry'], 'w', encoding='utf-8') as f:
            f.write(self.generate_module_registry())
        
        return results
