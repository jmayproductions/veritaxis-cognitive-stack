using System;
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
                        Debug.LogError($"[DependencyInjector] Exception invoking {targetType.Name}.{method.Name}: {ex.Message}\n{ex.StackTrace}");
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
                Debug.LogError($"[DependencyInjector] Exception creating {type.Name}: {ex.Message}\n{ex.StackTrace}");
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
}