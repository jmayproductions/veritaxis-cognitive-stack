using System;
using System.Collections.Generic;
using UnityEngine;

namespace CoreInfrastructure.Services
{
    /// <summary>
    /// Service Locator pattern implementation for Unity.
    /// Provides centralized service registration and resolution.
    /// Supports both singleton and transient service lifetimes.
    /// 
    /// Usage:
    ///   ServiceLocator.Register<IMyService>(new MyService());
    ///   var service = ServiceLocator.Resolve<IMyService>();
    ///   ServiceLocator.RegisterFactory<IMyService>(() => new MyService());
    /// </summary>
    public static class ServiceLocator
    {
        private class ServiceRegistration
        {
            public object Instance;
            public Func<object> Factory;
            public bool IsSingleton;
            public Type ServiceType;
            public Type ImplementationType;
        }
        
        private static readonly Dictionary<Type, ServiceRegistration> services = new Dictionary<Type, ServiceRegistration>();
        private static readonly object lockObject = new object();
        private static bool isInitialized = false;
        
        /// <summary>
        /// Initialize the service locator. Called automatically on first use.
        /// </summary>
        public static void Initialize()
        {
            if (isInitialized) return;
            
            lock (lockObject)
            {
                if (isInitialized) return;
                
                Debug.Log("[ServiceLocator] Initialized");
                isInitialized = true;
            }
        }
        
        /// <summary>
        /// Register a singleton service instance.
        /// </summary>
        /// <typeparam name="TService">Service interface or base type</typeparam>
        /// <param name="instance">Service instance</param>
        public static void Register<TService>(TService instance) where TService : class
        {
            Register(typeof(TService), instance);
        }
        
        /// <summary>
        /// Register a singleton service instance by type.
        /// </summary>
        public static void Register(Type serviceType, object instance)
        {
            if (serviceType == null)
            {
                Debug.LogError("[ServiceLocator] Cannot register null service type");
                return;
            }
            
            if (instance == null)
            {
                Debug.LogError($"[ServiceLocator] Cannot register null instance for {serviceType.Name}");
                return;
            }
            
            Initialize();
            
            lock (lockObject)
            {
                var registration = new ServiceRegistration
                {
                    Instance = instance,
                    IsSingleton = true,
                    ServiceType = serviceType,
                    ImplementationType = instance.GetType()
                };
                
                services[serviceType] = registration;
                Debug.Log($"[ServiceLocator] Registered singleton: {serviceType.Name} -> {instance.GetType().Name}");
            }
        }
        
        /// <summary>
        /// Register a service factory for creating instances.
        /// </summary>
        /// <typeparam name="TService">Service interface or base type</typeparam>
        /// <param name="factory">Factory function</param>
        /// <param name="singleton">If true, factory is called once and result is cached</param>
        public static void RegisterFactory<TService>(Func<TService> factory, bool singleton = false) where TService : class
        {
            if (factory == null)
            {
                Debug.LogError($"[ServiceLocator] Cannot register null factory for {typeof(TService).Name}");
                return;
            }
            
            Initialize();
            
            lock (lockObject)
            {
                var registration = new ServiceRegistration
                {
                    Factory = () => factory(),
                    IsSingleton = singleton,
                    ServiceType = typeof(TService),
                    ImplementationType = null
                };
                
                services[typeof(TService)] = registration;
                Debug.Log($"[ServiceLocator] Registered {(singleton ? "singleton" : "transient")} factory: {typeof(TService).Name}");
            }
        }
        
        /// <summary>
        /// Resolve a service instance.
        /// </summary>
        /// <typeparam name="TService">Service type to resolve</typeparam>
        /// <returns>Service instance or null if not registered</returns>
        public static TService Resolve<TService>() where TService : class
        {
            return Resolve(typeof(TService)) as TService;
        }
        
        /// <summary>
        /// Resolve a service instance by type.
        /// </summary>
        public static object Resolve(Type serviceType)
        {
            Initialize();
            
            lock (lockObject)
            {
                if (!services.TryGetValue(serviceType, out var registration))
                {
                    Debug.LogWarning($"[ServiceLocator] Service not registered: {serviceType.Name}");
                    return null;
                }
                
                // Return cached singleton
                if (registration.IsSingleton && registration.Instance != null)
                {
                    return registration.Instance;
                }
                
                // Create from factory
                if (registration.Factory != null)
                {
                    try
                    {
                        var instance = registration.Factory();
                        
                        // Cache singleton
                        if (registration.IsSingleton)
                        {
                            registration.Instance = instance;
                        }
                        
                        return instance;
                    }
                    catch (Exception ex)
                    {
                        Debug.LogError($"[ServiceLocator] Exception creating service {serviceType.Name}: {ex.Message}\n{ex.StackTrace}");
                        return null;
                    }
                }
                
                return registration.Instance;
            }
        }
        
        /// <summary>
        /// Try to resolve a service, returns false if not registered.
        /// </summary>
        public static bool TryResolve<TService>(out TService service) where TService : class
        {
            service = Resolve<TService>();
            return service != null;
        }
        
        /// <summary>
        /// Check if a service is registered.
        /// </summary>
        public static bool IsRegistered<TService>()
        {
            return IsRegistered(typeof(TService));
        }
        
        /// <summary>
        /// Check if a service is registered by type.
        /// </summary>
        public static bool IsRegistered(Type serviceType)
        {
            lock (lockObject)
            {
                return services.ContainsKey(serviceType);
            }
        }
        
        /// <summary>
        /// Unregister a service.
        /// </summary>
        public static void Unregister<TService>()
        {
            Unregister(typeof(TService));
        }
        
        /// <summary>
        /// Unregister a service by type.
        /// </summary>
        public static void Unregister(Type serviceType)
        {
            lock (lockObject)
            {
                if (services.Remove(serviceType))
                {
                    Debug.Log($"[ServiceLocator] Unregistered: {serviceType.Name}");
                }
            }
        }
        
        /// <summary>
        /// Clear all registered services.
        /// </summary>
        public static void Clear()
        {
            lock (lockObject)
            {
                int count = services.Count;
                services.Clear();
                Debug.LogWarning($"[ServiceLocator] Cleared {count} services");
            }
        }
        
        /// <summary>
        /// Get all registered service types.
        /// </summary>
        public static Type[] GetRegisteredServices()
        {
            lock (lockObject)
            {
                var types = new Type[services.Count];
                services.Keys.CopyTo(types, 0);
                return types;
            }
        }
    }
}