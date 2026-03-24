using System;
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
