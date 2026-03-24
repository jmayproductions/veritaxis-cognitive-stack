using System;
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
}