"""
Unit Test Generator
Generates unit test framework, test runners, and mock systems for Unity
"""

class UnitTestGenerator:
    """Generates comprehensive unit testing infrastructure for Unity projects"""
    
    def __init__(self):
        self.namespace = "UnityTesting.Unit"
    
    def generate_test_runner(self) -> str:
        """
        Generates a flexible test runner with setup/teardown and async support
        Uses NUnit and Unity Test Framework
        """
        return '''using System;
using System.Collections;
using System.Collections.Generic;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;

#if UNITY_EDITOR
namespace UnityTesting.Unit
{
    /// <summary>
    /// Base class for unit tests with common setup/teardown and utilities.
    /// Provides lifecycle hooks, assertion helpers, and async test support.
    /// Usage:
    ///   [TestFixture]
    ///   public class MyTests : TestRunner
    ///   {
    ///       [Test] public void MyTest() { Assert.IsTrue(true); }
    ///   }
    /// </summary>
    public abstract class TestRunner
    {
        protected bool setupCalled = false;
        protected bool teardownCalled = false;
        protected List<Action> cleanupActions = new List<Action>();
        
        /// <summary>
        /// Called before each test. Override to add custom setup logic.
        /// </summary>
        [SetUp]
        public virtual void Setup()
        {
            setupCalled = true;
            cleanupActions.Clear();
            Debug.Log($"[TestRunner] Setup: {GetType().Name}");
        }
        
        /// <summary>
        /// Called after each test. Override to add custom cleanup logic.
        /// </summary>
        [TearDown]
        public virtual void Teardown()
        {
            // Execute cleanup actions in reverse order
            for (int i = cleanupActions.Count - 1; i >= 0; i--)
            {
                try
                {
                    cleanupActions[i]?.Invoke();
                }
                catch (Exception ex)
                {
                    Debug.LogError($"[TestRunner] Cleanup error: {ex.Message}");
                }
            }
            
            cleanupActions.Clear();
            teardownCalled = true;
            Debug.Log($"[TestRunner] Teardown: {GetType().Name}");
        }
        
        /// <summary>
        /// Register a cleanup action to be executed during teardown.
        /// </summary>
        protected void RegisterCleanup(Action cleanupAction)
        {
            if (cleanupAction != null)
            {
                cleanupActions.Add(cleanupAction);
            }
        }
        
        /// <summary>
        /// Create a GameObject for testing. Automatically destroyed in teardown.
        /// </summary>
        protected GameObject CreateTestGameObject(string name = "TestObject")
        {
            var obj = new GameObject(name);
            RegisterCleanup(() => {
                if (obj != null)
                {
                    UnityEngine.Object.DestroyImmediate(obj);
                }
            });
            return obj;
        }
        
        /// <summary>
        /// Add a component to a GameObject. Automatically cleaned up.
        /// </summary>
        protected T AddTestComponent<T>(GameObject obj) where T : Component
        {
            return obj.AddComponent<T>();
        }
        
        /// <summary>
        /// Wait for a condition to be true with timeout.
        /// </summary>
        protected IEnumerator WaitForCondition(Func<bool> condition, float timeout = 5f)
        {
            float elapsed = 0f;
            while (!condition() && elapsed < timeout)
            {
                elapsed += Time.deltaTime;
                yield return null;
            }
            
            if (!condition())
            {
                Assert.Fail($"Condition not met within {timeout} seconds");
            }
        }
        
        /// <summary>
        /// Wait for frames.
        /// </summary>
        protected IEnumerator WaitFrames(int frameCount)
        {
            for (int i = 0; i < frameCount; i++)
            {
                yield return null;
            }
        }
        
        /// <summary>
        /// Assert that two floats are approximately equal.
        /// </summary>
        protected void AssertApproximately(float expected, float actual, float tolerance = 0.001f)
        {
            Assert.That(Mathf.Abs(expected - actual), Is.LessThan(tolerance),
                $"Expected {expected}, but was {actual} (tolerance: {tolerance})");
        }
        
        /// <summary>
        /// Assert that a Vector3 is approximately equal.
        /// </summary>
        protected void AssertVector3Approximately(Vector3 expected, Vector3 actual, float tolerance = 0.001f)
        {
            AssertApproximately(expected.x, actual.x, tolerance);
            AssertApproximately(expected.y, actual.y, tolerance);
            AssertApproximately(expected.z, actual.z, tolerance);
        }
        
        /// <summary>
        /// Assert that an action throws an exception of type T.
        /// </summary>
        protected void AssertThrows<T>(Action action) where T : Exception
        {
            Assert.Throws<T>(() => action());
        }
        
        /// <summary>
        /// Assert that an action does not throw.
        /// </summary>
        protected void AssertDoesNotThrow(Action action)
        {
            Assert.DoesNotThrow(() => action());
        }
    }
}
#endif
'''
    
    def generate_mock_factory(self) -> str:
        """
        Generates a mock object factory for dependency injection in tests
        """
        return '''using System;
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
'''
    
    def generate_assertion_helpers(self) -> str:
        """
        Generates custom assertion helpers for common Unity testing scenarios
        """
        return '''using System;
using System.Collections;
using System.Collections.Generic;
using NUnit.Framework;
using UnityEngine;

#if UNITY_EDITOR
namespace UnityTesting.Unit
{
    /// <summary>
    /// Extended assertion helpers for Unity-specific testing.
    /// Provides custom assertions for GameObjects, Components, and Unity types.
    /// Usage:
    ///   AssertionHelpers.AssertComponentExists<Rigidbody>(gameObject);
    ///   AssertionHelpers.AssertLayerEquals(gameObject, LayerMask.NameToLayer("Player"));
    /// </summary>
    public static class AssertionHelpers
    {
        /// <summary>
        /// Assert that a GameObject has a specific component.
        /// </summary>
        public static void AssertComponentExists<T>(GameObject obj) where T : Component
        {
            Assert.IsNotNull(obj, "GameObject is null");
            var component = obj.GetComponent<T>();
            Assert.IsNotNull(component, $"GameObject '{obj.name}' does not have component {typeof(T).Name}");
        }
        
        /// <summary>
        /// Assert that a GameObject does not have a specific component.
        /// </summary>
        public static void AssertComponentDoesNotExist<T>(GameObject obj) where T : Component
        {
            Assert.IsNotNull(obj, "GameObject is null");
            var component = obj.GetComponent<T>();
            Assert.IsNull(component, $"GameObject '{obj.name}' should not have component {typeof(T).Name}");
        }
        
        /// <summary>
        /// Assert that a GameObject is on a specific layer.
        /// </summary>
        public static void AssertLayerEquals(GameObject obj, int expectedLayer)
        {
            Assert.IsNotNull(obj, "GameObject is null");
            Assert.AreEqual(expectedLayer, obj.layer, 
                $"Expected layer {LayerMask.LayerToName(expectedLayer)}, but was {LayerMask.LayerToName(obj.layer)}");
        }
        
        /// <summary>
        /// Assert that a GameObject has a specific tag.
        /// </summary>
        public static void AssertTagEquals(GameObject obj, string expectedTag)
        {
            Assert.IsNotNull(obj, "GameObject is null");
            Assert.AreEqual(expectedTag, obj.tag, 
                $"Expected tag '{expectedTag}', but was '{obj.tag}'");
        }
        
        /// <summary>
        /// Assert that a GameObject is active.
        /// </summary>
        public static void AssertActive(GameObject obj)
        {
            Assert.IsNotNull(obj, "GameObject is null");
            Assert.IsTrue(obj.activeSelf, $"GameObject '{obj.name}' should be active");
        }
        
        /// <summary>
        /// Assert that a GameObject is inactive.
        /// </summary>
        public static void AssertInactive(GameObject obj)
        {
            Assert.IsNotNull(obj, "GameObject is null");
            Assert.IsFalse(obj.activeSelf, $"GameObject '{obj.name}' should be inactive");
        }
        
        /// <summary>
        /// Assert that a Transform is at a specific position.
        /// </summary>
        public static void AssertPositionEquals(Transform transform, Vector3 expectedPosition, float tolerance = 0.001f)
        {
            Assert.IsNotNull(transform, "Transform is null");
            float distance = Vector3.Distance(transform.position, expectedPosition);
            Assert.That(distance, Is.LessThan(tolerance),
                $"Expected position {expectedPosition}, but was {transform.position} (distance: {distance})");
        }
        
        /// <summary>
        /// Assert that a Transform is at a specific rotation.
        /// </summary>
        public static void AssertRotationEquals(Transform transform, Quaternion expectedRotation, float tolerance = 0.001f)
        {
            Assert.IsNotNull(transform, "Transform is null");
            float angle = Quaternion.Angle(transform.rotation, expectedRotation);
            Assert.That(angle, Is.LessThan(tolerance),
                $"Expected rotation {expectedRotation.eulerAngles}, but was {transform.rotation.eulerAngles} (angle diff: {angle})");
        }
        
        /// <summary>
        /// Assert that a Transform is at a specific scale.
        /// </summary>
        public static void AssertScaleEquals(Transform transform, Vector3 expectedScale, float tolerance = 0.001f)
        {
            Assert.IsNotNull(transform, "Transform is null");
            float distance = Vector3.Distance(transform.localScale, expectedScale);
            Assert.That(distance, Is.LessThan(tolerance),
                $"Expected scale {expectedScale}, but was {transform.localScale}");
        }
        
        /// <summary>
        /// Assert that a collection contains an item matching a predicate.
        /// </summary>
        public static void AssertContains<T>(IEnumerable<T> collection, Func<T, bool> predicate, string message = "")
        {
            Assert.IsNotNull(collection, "Collection is null");
            bool found = false;
            foreach (var item in collection)
            {
                if (predicate(item))
                {
                    found = true;
                    break;
                }
            }
            Assert.IsTrue(found, string.IsNullOrEmpty(message) ? "Collection does not contain expected item" : message);
        }
        
        /// <summary>
        /// Assert that a collection does not contain an item matching a predicate.
        /// </summary>
        public static void AssertDoesNotContain<T>(IEnumerable<T> collection, Func<T, bool> predicate, string message = "")
        {
            Assert.IsNotNull(collection, "Collection is null");
            foreach (var item in collection)
            {
                if (predicate(item))
                {
                    Assert.Fail(string.IsNullOrEmpty(message) ? "Collection should not contain item" : message);
                }
            }
        }
        
        /// <summary>
        /// Assert that a Color is approximately equal.
        /// </summary>
        public static void AssertColorEquals(Color expected, Color actual, float tolerance = 0.001f)
        {
            Assert.That(Mathf.Abs(expected.r - actual.r), Is.LessThan(tolerance), $"Red channel mismatch");
            Assert.That(Mathf.Abs(expected.g - actual.g), Is.LessThan(tolerance), $"Green channel mismatch");
            Assert.That(Mathf.Abs(expected.b - actual.b), Is.LessThan(tolerance), $"Blue channel mismatch");
            Assert.That(Mathf.Abs(expected.a - actual.a), Is.LessThan(tolerance), $"Alpha channel mismatch");
        }
        
        /// <summary>
        /// Assert that a Bounds contains a point.
        /// </summary>
        public static void AssertBoundsContains(Bounds bounds, Vector3 point)
        {
            Assert.IsTrue(bounds.Contains(point), 
                $"Bounds {bounds} should contain point {point}");
        }
        
        /// <summary>
        /// Assert that two Bounds intersect.
        /// </summary>
        public static void AssertBoundsIntersect(Bounds bounds1, Bounds bounds2)
        {
            Assert.IsTrue(bounds1.Intersects(bounds2),
                $"Bounds {bounds1} should intersect with {bounds2}");
        }
    }
}
#endif
'''
    
    def generate(self, output_dir: str) -> dict:
        """Generate all unit test systems"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        files = {
            'TestRunner.cs': self.generate_test_runner(),
            'MockFactory.cs': self.generate_mock_factory(),
            'AssertionHelpers.cs': self.generate_assertion_helpers()
        }
        
        for filename, content in files.items():
            filepath = os.path.join(output_dir, filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
        
        return files
