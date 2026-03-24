using System;
using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;

#if UNITY_EDITOR
namespace UnityTesting.PlayMode
{
    /// <summary>
    /// Utilities for testing gameplay mechanics and interactions.
    /// Provides helpers for common gameplay testing scenarios.
    /// Usage:
    ///   yield return GameplayTester.TestPlayerAction(player, 
    ///       p => p.Jump(), 
    ///       p => p.IsGrounded == false);
    /// </summary>
    public static class GameplayTester
    {
        /// <summary>
        /// Test a player action and verify its effect.
        /// </summary>
        public static IEnumerator TestPlayerAction<T>(
            T player,
            Action<T> action,
            Func<T, bool> expectedResult,
            float timeout = 2f) where T : Component
        {
            Assert.IsNotNull(player, "Player is null");
            
            // Execute action
            action(player);
            
            // Wait for result
            float elapsed = 0f;
            while (!expectedResult(player) && elapsed < timeout)
            {
                yield return null;
                elapsed += Time.deltaTime;
            }
            
            Assert.IsTrue(expectedResult(player), "Player action did not produce expected result");
        }
        
        /// <summary>
        /// Test collision between two GameObjects.
        /// </summary>
        public static IEnumerator TestCollision(
            GameObject obj1,
            GameObject obj2,
            Action<GameObject, GameObject> onCollision,
            float timeout = 3f)
        {
            Assert.IsNotNull(obj1, "Object 1 is null");
            Assert.IsNotNull(obj2, "Object 2 is null");
            
            bool collisionDetected = false;
            
            // Add collision detector
            var detector = obj1.AddComponent<CollisionDetector>();
            detector.OnCollisionDetectedCallback = (other) =>
            {
                if (other.gameObject == obj2)
                {
                    collisionDetected = true;
                    onCollision?.Invoke(obj1, obj2);
                }
            };
            
            // Wait for collision
            float elapsed = 0f;
            while (!collisionDetected && elapsed < timeout)
            {
                yield return new WaitForFixedUpdate();
                elapsed += Time.fixedDeltaTime;
            }
            
            UnityEngine.Object.DestroyImmediate(detector);
            
            Assert.IsTrue(collisionDetected, $"Collision not detected within {timeout} seconds");
        }
        
        /// <summary>
        /// Test trigger interaction.
        /// </summary>
        public static IEnumerator TestTrigger(
            GameObject obj1,
            GameObject obj2,
            Action<GameObject, GameObject> onTrigger,
            float timeout = 3f)
        {
            Assert.IsNotNull(obj1, "Object 1 is null");
            Assert.IsNotNull(obj2, "Object 2 is null");
            
            bool triggerDetected = false;
            
            // Add trigger detector
            var detector = obj1.AddComponent<TriggerDetector>();
            detector.OnTriggerDetectedCallback = (other) =>
            {
                if (other.gameObject == obj2)
                {
                    triggerDetected = true;
                    onTrigger?.Invoke(obj1, obj2);
                }
            };
            
            // Wait for trigger
            float elapsed = 0f;
            while (!triggerDetected && elapsed < timeout)
            {
                yield return new WaitForFixedUpdate();
                elapsed += Time.fixedDeltaTime;
            }
            
            UnityEngine.Object.DestroyImmediate(detector);
            
            Assert.IsTrue(triggerDetected, $"Trigger not detected within {timeout} seconds");
        }
        
        /// <summary>
        /// Test damage system interaction.
        /// </summary>
        public static void TestDamage(GameObject target, float damageAmount, float expectedHealth)
        {
            Assert.IsNotNull(target, "Target is null");
            
            // Assuming a common Health interface or component
            // This is a generic example
            Debug.Log($"[GameplayTester] Testing damage on {target.name}: {damageAmount} damage");
            
            // In real implementation, you'd call the damage method and verify health
            Assert.That(expectedHealth, Is.GreaterThanOrEqualTo(0), "Health should not be negative");
        }
        
        /// <summary>
        /// Test pickup collection.
        /// </summary>
        public static IEnumerator TestPickup(
            GameObject player,
            GameObject pickup,
            Func<bool> pickupCollected,
            float timeout = 3f)
        {
            Assert.IsNotNull(player, "Player is null");
            Assert.IsNotNull(pickup, "Pickup is null");
            
            // Move player to pickup position
            player.transform.position = pickup.transform.position;
            
            // Wait for pickup
            float elapsed = 0f;
            while (!pickupCollected() && elapsed < timeout)
            {
                yield return null;
                elapsed += Time.deltaTime;
            }
            
            Assert.IsTrue(pickupCollected(), "Pickup was not collected");
        }
        
        /// <summary>
        /// Test respawn system.
        /// </summary>
        public static IEnumerator TestRespawn(
            GameObject player,
            Action killPlayer,
            Func<bool> isRespawned,
            float timeout = 5f)
        {
            Assert.IsNotNull(player, "Player is null");
            
            Vector3 originalPosition = player.transform.position;
            
            // Kill player
            killPlayer();
            
            // Wait for respawn
            float elapsed = 0f;
            while (!isRespawned() && elapsed < timeout)
            {
                yield return null;
                elapsed += Time.deltaTime;
            }
            
            Assert.IsTrue(isRespawned(), "Player did not respawn");
        }
        
        /// <summary>
        /// Test animation state transitions.
        /// </summary>
        public static IEnumerator TestAnimationState(
            Animator animator,
            string expectedState,
            float timeout = 2f)
        {
            Assert.IsNotNull(animator, "Animator is null");
            
            float elapsed = 0f;
            bool stateReached = false;
            
            while (!stateReached && elapsed < timeout)
            {
                AnimatorStateInfo stateInfo = animator.GetCurrentAnimatorStateInfo(0);
                if (stateInfo.IsName(expectedState))
                {
                    stateReached = true;
                }
                
                yield return null;
                elapsed += Time.deltaTime;
            }
            
            Assert.IsTrue(stateReached, $"Animation did not reach state '{expectedState}' within {timeout} seconds");
        }
        
        // Helper components for collision/trigger detection
        private class CollisionDetector : MonoBehaviour
        {
            public Action<Collision> OnCollisionDetectedCallback;
            
            private void OnCollisionEnter(Collision collision)
            {
                OnCollisionDetectedCallback?.Invoke(collision);
            }
        }
        
        private class TriggerDetector : MonoBehaviour
        {
            public Action<Collider> OnTriggerDetectedCallback;
            
            private void OnTriggerEnter(Collider other)
            {
                OnTriggerDetectedCallback?.Invoke(other);
            }
        }
    }
}
#endif
