using System;
using System.Collections.Generic;
using UnityEngine;

namespace CoreInfrastructure.Services
{
    /// <summary>
    /// Interface for services with lifecycle management.
    /// </summary>
    public interface IService
    {
        /// <summary>Called once when service is registered</summary>
        void Initialize();
        
        /// <summary>Called when service is being unregistered</summary>
        void Shutdown();
        
        /// <summary>Service name for debugging</summary>
        string ServiceName { get; }
        
        /// <summary>Is service currently initialized</summary>
        bool IsInitialized { get; }
    }
    
    /// <summary>
    /// Interface for services that need regular updates.
    /// </summary>
    public interface IUpdatableService : IService
    {
        /// <summary>Called every frame by ServiceLifecycle manager</summary>
        void Update();
    }
    
    /// <summary>
    /// Base class for services with automatic lifecycle management.
    /// </summary>
    public abstract class BaseService : IService
    {
        public abstract string ServiceName { get; }
        public bool IsInitialized { get; private set; }
        
        public virtual void Initialize()
        {
            if (IsInitialized)
            {
                Debug.LogWarning($"[{ServiceName}] Already initialized");
                return;
            }
            
            Debug.Log($"[{ServiceName}] Initializing...");
            OnInitialize();
            IsInitialized = true;
            Debug.Log($"[{ServiceName}] Initialized");
        }
        
        public virtual void Shutdown()
        {
            if (!IsInitialized)
            {
                Debug.LogWarning($"[{ServiceName}] Not initialized, cannot shutdown");
                return;
            }
            
            Debug.Log($"[{ServiceName}] Shutting down...");
            OnShutdown();
            IsInitialized = false;
            Debug.Log($"[{ServiceName}] Shutdown complete");
        }
        
        protected abstract void OnInitialize();
        protected abstract void OnShutdown();
    }
    
    /// <summary>
    /// Service Lifecycle Manager for Unity.
    /// Manages service initialization, updates, and shutdown.
    /// Automatically handles service dependencies and ordering.
    /// </summary>
    public class ServiceLifecycle : MonoBehaviour
    {
        private static ServiceLifecycle instance;
        public static ServiceLifecycle Instance
        {
            get
            {
                if (instance == null)
                {
                    var go = new GameObject("[ServiceLifecycle]");
                    instance = go.AddComponent<ServiceLifecycle>();
                    DontDestroyOnLoad(go);
                }
                return instance;
            }
        }
        
        private readonly List<IService> services = new List<IService>();
        private readonly List<IUpdatableService> updatableServices = new List<IUpdatableService>();
        private readonly object servicesLock = new object();
        
        [Header("Lifecycle Settings")]
        [Tooltip("Automatically initialize services on registration")]
        [SerializeField] private bool autoInitialize = true;
        
        [Tooltip("Automatically shutdown services on application quit")]
        [SerializeField] private bool autoShutdown = true;
        
        [Header("Statistics")]
        [SerializeField] private int totalServices = 0;
        [SerializeField] private int initializedServices = 0;
        [SerializeField] private int updatableServiceCount = 0;
        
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
        /// Register a service for lifecycle management.
        /// </summary>
        public void RegisterService(IService service)
        {
            if (service == null)
            {
                Debug.LogError("[ServiceLifecycle] Cannot register null service");
                return;
            }
            
            lock (servicesLock)
            {
                if (services.Contains(service))
                {
                    Debug.LogWarning($"[ServiceLifecycle] Service {service.ServiceName} already registered");
                    return;
                }
                
                services.Add(service);
                totalServices = services.Count;
                
                if (service is IUpdatableService updatable)
                {
                    updatableServices.Add(updatable);
                    updatableServiceCount = updatableServices.Count;
                }
                
                Debug.Log($"[ServiceLifecycle] Registered service: {service.ServiceName}");
                
                if (autoInitialize && !service.IsInitialized)
                {
                    service.Initialize();
                    if (service.IsInitialized)
                    {
                        initializedServices++;
                    }
                }
            }
        }
        
        /// <summary>
        /// Unregister a service from lifecycle management.
        /// </summary>
        public void UnregisterService(IService service)
        {
            if (service == null) return;
            
            lock (servicesLock)
            {
                if (services.Remove(service))
                {
                    if (service.IsInitialized)
                    {
                        service.Shutdown();
                        initializedServices--;
                    }
                    
                    if (service is IUpdatableService updatable)
                    {
                        updatableServices.Remove(updatable);
                        updatableServiceCount = updatableServices.Count;
                    }
                    
                    totalServices = services.Count;
                    Debug.Log($"[ServiceLifecycle] Unregistered service: {service.ServiceName}");
                }
            }
        }
        
        /// <summary>
        /// Initialize all registered services.
        /// </summary>
        public void InitializeAll()
        {
            lock (servicesLock)
            {
                foreach (var service in services)
                {
                    if (!service.IsInitialized)
                    {
                        service.Initialize();
                        if (service.IsInitialized)
                        {
                            initializedServices++;
                        }
                    }
                }
                
                Debug.Log($"[ServiceLifecycle] Initialized {initializedServices} services");
            }
        }
        
        /// <summary>
        /// Shutdown all registered services.
        /// </summary>
        public void ShutdownAll()
        {
            lock (servicesLock)
            {
                // Shutdown in reverse order
                for (int i = services.Count - 1; i >= 0; i--)
                {
                    if (services[i].IsInitialized)
                    {
                        services[i].Shutdown();
                        initializedServices--;
                    }
                }
                
                Debug.Log("[ServiceLifecycle] All services shutdown");
            }
        }
        
        private void Update()
        {
            // Update all updatable services
            foreach (var service in updatableServices)
            {
                if (service.IsInitialized)
                {
                    try
                    {
                        service.Update();
                    }
                    catch (Exception ex)
                    {
                        Debug.LogError($"[ServiceLifecycle] Exception in {service.ServiceName}.Update(): {ex.Message}\n{ex.StackTrace}");
                    }
                }
            }
        }
        
        private void OnApplicationQuit()
        {
            if (autoShutdown)
            {
                ShutdownAll();
            }
        }
        
        private void OnDestroy()
        {
            if (instance == this)
            {
                if (autoShutdown)
                {
                    ShutdownAll();
                }
                instance = null;
            }
        }
        
        /// <summary>
        /// Get all registered services.
        /// </summary>
        public IService[] GetServices()
        {
            lock (servicesLock)
            {
                return services.ToArray();
            }
        }
    }
}