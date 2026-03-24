"""
Service Container Generator
Generates service locator, dependency injection, and lifecycle management systems
"""

class ServiceContainerGenerator:
    """Generates service container infrastructure for dependency injection and management"""
    
    def __init__(self):
        self.namespace = "CoreInfrastructure.Services"
    
    def generate_service_locator(self) -> str:
        """
        Generates service registry pattern with singleton and transient services
        """
        return '''using System;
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
                        Debug.LogError($"[ServiceLocator] Exception creating service {serviceType.Name}: {ex.Message}\\n{ex.StackTrace}");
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
}'''
    
    def generate_dependency_injector(self) -> str:
        """
        Generates dependency injection system with auto-resolution and circular detection
        """
        return '''using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using UnityEngine;

namespace CoreInfrastructure.Services
{
    /// <summary>
    /// Dependency Injection system for Unity.
    /// Supports constructor injection, property injection, and method injection.
    /// Automatically resolves dependencies from ServiceLocator.
    /// Detects circular dependencies to prevent infinite loops.
    /// 
    /// Usage:
    ///   [Inject] public IMyService MyService { get; set; }
    ///   DependencyInjector.Inject(this);
    /// </summary>
    public static class DependencyInjector
    {
        /// <summary>
        /// Attribute to mark properties/fields for injection.
        /// </summary>
        [AttributeUsage(AttributeTargets.Property | AttributeTargets.Field | AttributeTargets.Method)]
        public class InjectAttribute : Attribute
        {
            public bool Required { get; set; } = true;
        }
        
        private static readonly HashSet<Type> resolutionStack = new HashSet<Type>();
        private static readonly object lockObject = new object();
        
        /// <summary>
        /// Inject dependencies into an object's properties and fields.
        /// </summary>
        /// <param name="target">Object to inject dependencies into</param>
        public static void Inject(object target)
        {
            if (target == null)
            {
                Debug.LogError("[DependencyInjector] Cannot inject into null target");
                return;
            }
            
            Type targetType = target.GetType();
            
            lock (lockObject)
            {
                // Check for circular dependencies
                if (resolutionStack.Contains(targetType))
                {
                    Debug.LogError($"[DependencyInjector] Circular dependency detected for {targetType.Name}");
                    return;
                }
                
                resolutionStack.Add(targetType);
                
                try
                {
                    InjectProperties(target, targetType);
                    InjectFields(target, targetType);
                    InjectMethods(target, targetType);
                }
                finally
                {
                    resolutionStack.Remove(targetType);
                }
            }
        }
        
        /// <summary>
        /// Inject dependencies into properties marked with [Inject].
        /// </summary>
        private static void InjectProperties(object target, Type targetType)
        {
            var properties = targetType.GetProperties(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)
                .Where(p => p.GetCustomAttribute<InjectAttribute>() != null);
            
            foreach (var property in properties)
            {
                if (!property.CanWrite)
                {
                    Debug.LogWarning($"[DependencyInjector] Property {targetType.Name}.{property.Name} has [Inject] but is not writable");
                    continue;
                }
                
                var attribute = property.GetCustomAttribute<InjectAttribute>();
                var service = ServiceLocator.Resolve(property.PropertyType);
                
                if (service != null)
                {
                    property.SetValue(target, service);
                    Debug.Log($"[DependencyInjector] Injected {property.PropertyType.Name} into {targetType.Name}.{property.Name}");
                }
                else if (attribute.Required)
                {
                    Debug.LogError($"[DependencyInjector] Required dependency {property.PropertyType.Name} not found for {targetType.Name}.{property.Name}");
                }
            }
        }
        
        /// <summary>
        /// Inject dependencies into fields marked with [Inject].
        /// </summary>
        private static void InjectFields(object target, Type targetType)
        {
            var fields = targetType.GetFields(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)
                .Where(f => f.GetCustomAttribute<InjectAttribute>() != null);
            
            foreach (var field in fields)
            {
                var attribute = field.GetCustomAttribute<InjectAttribute>();
                var service = ServiceLocator.Resolve(field.FieldType);
                
                if (service != null)
                {
                    field.SetValue(target, service);
                    Debug.Log($"[DependencyInjector] Injected {field.FieldType.Name} into {targetType.Name}.{field.Name}");
                }
                else if (attribute.Required)
                {
                    Debug.LogError($"[DependencyInjector] Required dependency {field.FieldType.Name} not found for {targetType.Name}.{field.Name}");
                }
            }
        }
        
        /// <summary>
        /// Inject dependencies into methods marked with [Inject].
        /// </summary>
        private static void InjectMethods(object target, Type targetType)
        {
            var methods = targetType.GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)
                .Where(m => m.GetCustomAttribute<InjectAttribute>() != null);
            
            foreach (var method in methods)
            {
                var parameters = method.GetParameters();
                var args = new object[parameters.Length];
                bool canInvoke = true;
                
                for (int i = 0; i < parameters.Length; i++)
                {
                    var service = ServiceLocator.Resolve(parameters[i].ParameterType);
                    
                    if (service != null)
                    {
                        args[i] = service;
                    }
                    else if (!parameters[i].IsOptional)
                    {
                        Debug.LogError($"[DependencyInjector] Cannot resolve required parameter {parameters[i].ParameterType.Name} for method {targetType.Name}.{method.Name}");
                        canInvoke = false;
                        break;
                    }
                    else
                    {
                        args[i] = parameters[i].DefaultValue;
                    }
                }
                
                if (canInvoke)
                {
                    try
                    {
                        method.Invoke(target, args);
                        Debug.Log($"[DependencyInjector] Invoked injection method {targetType.Name}.{method.Name}");
                    }
                    catch (Exception ex)
                    {
                        Debug.LogError($"[DependencyInjector] Exception invoking {targetType.Name}.{method.Name}: {ex.Message}\\n{ex.StackTrace}");
                    }
                }
            }
        }
        
        /// <summary>
        /// Create an instance with constructor injection.
        /// </summary>
        public static T CreateInstance<T>() where T : class
        {
            return CreateInstance(typeof(T)) as T;
        }
        
        /// <summary>
        /// Create an instance with constructor injection by type.
        /// </summary>
        public static object CreateInstance(Type type)
        {
            var constructors = type.GetConstructors();
            
            // Try to find constructor with most parameters that can be resolved
            var constructor = constructors.OrderByDescending(c => c.GetParameters().Length).FirstOrDefault();
            
            if (constructor == null)
            {
                Debug.LogError($"[DependencyInjector] No public constructor found for {type.Name}");
                return null;
            }
            
            var parameters = constructor.GetParameters();
            var args = new object[parameters.Length];
            
            for (int i = 0; i < parameters.Length; i++)
            {
                var service = ServiceLocator.Resolve(parameters[i].ParameterType);
                
                if (service != null)
                {
                    args[i] = service;
                }
                else if (parameters[i].IsOptional)
                {
                    args[i] = parameters[i].DefaultValue;
                }
                else
                {
                    Debug.LogError($"[DependencyInjector] Cannot resolve required parameter {parameters[i].ParameterType.Name} for {type.Name} constructor");
                    return null;
                }
            }
            
            try
            {
                var instance = constructor.Invoke(args);
                
                // Also inject properties/fields
                Inject(instance);
                
                return instance;
            }
            catch (Exception ex)
            {
                Debug.LogError($"[DependencyInjector] Exception creating {type.Name}: {ex.Message}\\n{ex.StackTrace}");
                return null;
            }
        }
    }
    
    /// <summary>
    /// MonoBehaviour that automatically injects dependencies on Awake.
    /// Inherit from this to get automatic dependency injection.
    /// </summary>
    public abstract class InjectedMonoBehaviour : MonoBehaviour
    {
        protected virtual void Awake()
        {
            DependencyInjector.Inject(this);
        }
    }
}'''
    
    def generate_service_lifecycle(self) -> str:
        """
        Generates service lifecycle management with Initialize/Update/Shutdown hooks
        """
        return '''using System;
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
                        Debug.LogError($"[ServiceLifecycle] Exception in {service.ServiceName}.Update(): {ex.Message}\\n{ex.StackTrace}");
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
}'''
    
    def generate(self, output_dir: str) -> dict:
        """Generate all service container files"""
        import os
        
        results = {
            'ServiceLocator': os.path.join(output_dir, 'ServiceLocator.cs'),
            'DependencyInjector': os.path.join(output_dir, 'DependencyInjector.cs'),
            'ServiceLifecycle': os.path.join(output_dir, 'ServiceLifecycle.cs')
        }
        
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate ServiceLocator
        with open(results['ServiceLocator'], 'w', encoding='utf-8') as f:
            f.write(self.generate_service_locator())
        
        # Generate DependencyInjector
        with open(results['DependencyInjector'], 'w', encoding='utf-8') as f:
            f.write(self.generate_dependency_injector())
        
        # Generate ServiceLifecycle
        with open(results['ServiceLifecycle'], 'w', encoding='utf-8') as f:
            f.write(self.generate_service_lifecycle())
        
        return results
