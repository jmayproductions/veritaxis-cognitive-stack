using System;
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
