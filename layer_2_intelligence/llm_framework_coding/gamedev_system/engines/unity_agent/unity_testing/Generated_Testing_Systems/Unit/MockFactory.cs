using System;
using System.Collections.Generic;
using UnityEngine;

#if UNITY_EDITOR
namespace UnityTesting.Unit
{
    /// <summary>
    /// Factory for creating mock objects and stubs for testing.
    /// Provides fluent API for configuring mock behavior.
    /// Usage:
    ///   var mockPlayer = MockFactory.CreateMock<IPlayer>()
    ///       .Setup(p => p.Health, 100)
    ///       .Setup(p => p.TakeDamage(It.IsAny<int>()), () => Debug.Log("Hit!"))
    ///       .Build();
    /// </summary>
    public static class MockFactory
    {
        private static Dictionary<Type, object> mockRegistry = new Dictionary<Type, object>();
        
        /// <summary>
        /// Create a mock builder for type T.
        /// </summary>
        public static MockBuilder<T> CreateMock<T>() where T : class
        {
            return new MockBuilder<T>();
        }
        
        /// <summary>
        /// Register a mock instance globally for dependency injection.
        /// </summary>
        public static void RegisterMock<T>(T mockInstance) where T : class
        {
            mockRegistry[typeof(T)] = mockInstance;
            Debug.Log($"[MockFactory] Registered mock: {typeof(T).Name}");
        }
        
        /// <summary>
        /// Get a registered mock instance.
        /// </summary>
        public static T GetMock<T>() where T : class
        {
            if (mockRegistry.TryGetValue(typeof(T), out var mock))
            {
                return mock as T;
            }
            
            Debug.LogWarning($"[MockFactory] No mock registered for {typeof(T).Name}");
            return null;
        }
        
        /// <summary>
        /// Clear all registered mocks.
        /// </summary>
        public static void ClearMocks()
        {
            mockRegistry.Clear();
            Debug.Log("[MockFactory] All mocks cleared");
        }
        
        /// <summary>
        /// Verify that a mock was called as expected.
        /// </summary>
        public static void Verify<T>(T mock, Action<T> verification) where T : class
        {
            try
            {
                verification(mock);
                Debug.Log($"[MockFactory] Verification passed for {typeof(T).Name}");
            }
            catch (Exception ex)
            {
                Debug.LogError($"[MockFactory] Verification failed: {ex.Message}");
                throw;
            }
        }
    }
    
    /// <summary>
    /// Builder for configuring mock objects.
    /// </summary>
    public class MockBuilder<T> where T : class
    {
        private Dictionary<string, object> propertyValues = new Dictionary<string, object>();
        private Dictionary<string, Action> methodCallbacks = new Dictionary<string, Action>();
        private T mockInstance;
        
        /// <summary>
        /// Setup a property value.
        /// </summary>
        public MockBuilder<T> SetupProperty<TValue>(string propertyName, TValue value)
        {
            propertyValues[propertyName] = value;
            return this;
        }
        
        /// <summary>
        /// Setup a method callback.
        /// </summary>
        public MockBuilder<T> SetupMethod(string methodName, Action callback)
        {
            methodCallbacks[methodName] = callback;
            return this;
        }
        
        /// <summary>
        /// Build the mock instance.
        /// Note: For interfaces, you'll need to manually create a stub class.
        /// This is a simplified version for demonstration.
        /// </summary>
        public T Build()
        {
            // In a real implementation, this would use Reflection.Emit or Castle.DynamicProxy
            // For Unity tests, it's often better to create manual stub classes
            Debug.Log($"[MockBuilder] Mock built for {typeof(T).Name} with {propertyValues.Count} properties, {methodCallbacks.Count} methods");
            return mockInstance;
        }
        
        /// <summary>
        /// Set the mock instance directly (for manual stubs).
        /// </summary>
        public MockBuilder<T> WithInstance(T instance)
        {
            mockInstance = instance;
            return this;
        }
    }
    
    /// <summary>
    /// Argument matchers for flexible mock verification.
    /// </summary>
    public static class It
    {
        public static T IsAny<T>() => default(T);
        public static T Is<T>(Func<T, bool> predicate) => default(T);
        public static string IsNotNull<T>() => null;
    }
}
#endif
