using System;
using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;

#if UNITY_EDITOR
namespace UnityTesting.Integration
{
    /// <summary>
    /// Framework for testing Unity components in isolation.
    /// Provides utilities for setting up test environments for components.
    /// Usage:
    ///   var tester = new ComponentTester<PlayerController>();
    ///   tester.Setup();
    ///   var component = tester.Component;
    ///   // Test component behavior
    ///   tester.Teardown();
    /// </summary>
    public class ComponentTester<T> where T : Component
    {
        public GameObject TestGameObject { get; private set; }
        public T Component { get; private set; }
        private Action<GameObject> setupCallback;
        private Action teardownCallback;
        
        /// <summary>
        /// Configure setup callback to prepare the test environment.
        /// </summary>
        public ComponentTester<T> WithSetup(Action<GameObject> callback)
        {
            setupCallback = callback;
            return this;
        }
        
        /// <summary>
        /// Configure teardown callback to clean up after tests.
        /// </summary>
        public ComponentTester<T> WithTeardown(Action callback)
        {
            teardownCallback = callback;
            return this;
        }
        
        /// <summary>
        /// Setup the test environment and create the component.
        /// </summary>
        public void Setup()
        {
            TestGameObject = new GameObject($"Test_{typeof(T).Name}");
            Component = TestGameObject.AddComponent<T>();
            
            setupCallback?.Invoke(TestGameObject);
            
            Debug.Log($"[ComponentTester] Setup complete for {typeof(T).Name}");
        }
        
        /// <summary>
        /// Teardown and cleanup the test environment.
        /// </summary>
        public void Teardown()
        {
            teardownCallback?.Invoke();
            
            if (TestGameObject != null)
            {
                UnityEngine.Object.DestroyImmediate(TestGameObject);
            }
            
            Debug.Log($"[ComponentTester] Teardown complete for {typeof(T).Name}");
        }
        
        /// <summary>
        /// Add a required component dependency.
        /// </summary>
        public TDep AddDependency<TDep>() where TDep : Component
        {
            if (TestGameObject == null)
            {
                throw new InvalidOperationException("Must call Setup() first");
            }
            
            return TestGameObject.AddComponent<TDep>();
        }
        
        /// <summary>
        /// Wait for the component to reach a specific state.
        /// </summary>
        public IEnumerator WaitForState(Func<T, bool> statePredicate, float timeout = 5f)
        {
            float elapsed = 0f;
            
            while (!statePredicate(Component) && elapsed < timeout)
            {
                yield return null;
                elapsed += Time.deltaTime;
            }
            
            if (!statePredicate(Component))
            {
                Assert.Fail($"Component did not reach expected state within {timeout} seconds");
            }
        }
        
        /// <summary>
        /// Simulate multiple frames of updates.
        /// </summary>
        public IEnumerator SimulateFrames(int frameCount)
        {
            for (int i = 0; i < frameCount; i++)
            {
                yield return null;
            }
        }
        
        /// <summary>
        /// Assert that the component is in a valid state.
        /// </summary>
        public void AssertValidState(Func<T, bool> validationFunc, string message = "Component is not in valid state")
        {
            Assert.IsTrue(validationFunc(Component), message);
        }
    }
    
    /// <summary>
    /// Static helper for quick component testing scenarios.
    /// </summary>
    public static class ComponentTestHelper
    {
        /// <summary>
        /// Create and test a component in a single frame.
        /// </summary>
        public static void TestComponent<T>(Action<T> testAction) where T : Component
        {
            var tester = new ComponentTester<T>();
            try
            {
                tester.Setup();
                testAction(tester.Component);
            }
            finally
            {
                tester.Teardown();
            }
        }
        
        /// <summary>
        /// Create and test a component over multiple frames.
        /// </summary>
        public static IEnumerator TestComponentAsync<T>(Func<T, IEnumerator> testAction) where T : Component
        {
            var tester = new ComponentTester<T>();
            tester.Setup();
            
            try
            {
                yield return testAction(tester.Component);
            }
            finally
            {
                tester.Teardown();
            }
        }
        
        /// <summary>
        /// Test component with dependencies.
        /// </summary>
        public static void TestComponentWithDependencies<T>(
            Action<GameObject> setupDependencies,
            Action<T> testAction) where T : Component
        {
            var tester = new ComponentTester<T>()
                .WithSetup(setupDependencies);
            
            try
            {
                tester.Setup();
                testAction(tester.Component);
            }
            finally
            {
                tester.Teardown();
            }
        }
    }
}
#endif
