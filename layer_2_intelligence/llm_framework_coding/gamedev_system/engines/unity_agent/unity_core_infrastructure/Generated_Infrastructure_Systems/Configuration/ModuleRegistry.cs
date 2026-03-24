using System;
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
                            Debug.LogError($"[ModuleRegistry] Failed to initialize {moduleName}: {ex.Message}\n{ex.StackTrace}");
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
}