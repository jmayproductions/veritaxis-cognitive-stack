using UnityEngine;
using System.Collections.Generic;

namespace Game.Animation
{
    /// <summary>
    /// Control ragdoll physics
    /// </summary>
    public class RagdollController : MonoBehaviour
    {
        [Header("Components")]
        [SerializeField] private Animator animator;
        [SerializeField] private Rigidbody[] ragdollRigidbodies;
        [SerializeField] private Collider[] ragdollColliders;
        
        [Header("Settings")]
        [SerializeField] private float blendTime = 0.5f;
        [SerializeField] private float getUpDelay = 2f;
        
        private bool isRagdoll = false;
        private Dictionary<Rigidbody, Vector3> savedVelocities = new Dictionary<Rigidbody, Vector3>();
        
        private void Start()
        {
            if (animator == null)
                animator = GetComponent<Animator>();
            
            if (ragdollRigidbodies == null || ragdollRigidbodies.Length == 0)
            {
                ragdollRigidbodies = GetComponentsInChildren<Rigidbody>();
            }
            
            if (ragdollColliders == null || ragdollColliders.Length == 0)
            {
                ragdollColliders = GetComponentsInChildren<Collider>();
            }
            
            DisableRagdoll();
        }
        
        /// <summary>
        /// Enable ragdoll physics
        /// </summary>
        public void EnableRagdoll()
        {
            if (isRagdoll)
                return;
            
            isRagdoll = true;
            
            // Disable animator
            if (animator != null)
                animator.enabled = false;
            
            // Enable ragdoll rigidbodies
            foreach (var rb in ragdollRigidbodies)
            {
                if (rb != null)
                {
                    rb.isKinematic = false;
                    rb.detectCollisions = true;
                }
            }
            
            // Enable colliders
            foreach (var col in ragdollColliders)
            {
                if (col != null)
                    col.enabled = true;
            }
        }
        
        /// <summary>
        /// Disable ragdoll physics
        /// </summary>
        public void DisableRagdoll()
        {
            if (!isRagdoll && animator != null && !animator.enabled)
                return;
            
            isRagdoll = false;
            
            // Enable animator
            if (animator != null)
                animator.enabled = true;
            
            // Disable ragdoll rigidbodies
            foreach (var rb in ragdollRigidbodies)
            {
                if (rb != null)
                {
                    rb.isKinematic = true;
                    rb.detectCollisions = false;
                }
            }
            
            // Disable colliders (except main)
            foreach (var col in ragdollColliders)
            {
                if (col != null && col.gameObject != gameObject)
                    col.enabled = false;
            }
        }
        
        /// <summary>
        /// Apply force to ragdoll
        /// </summary>
        public void ApplyForce(Vector3 force, Vector3 position)
        {
            if (!isRagdoll)
                EnableRagdoll();
            
            // Find closest rigidbody to position
            Rigidbody closest = null;
            float closestDistance = float.MaxValue;
            
            foreach (var rb in ragdollRigidbodies)
            {
                if (rb != null)
                {
                    float distance = Vector3.Distance(rb.position, position);
                    if (distance < closestDistance)
                    {
                        closestDistance = distance;
                        closest = rb;
                    }
                }
            }
            
            if (closest != null)
            {
                closest.AddForceAtPosition(force, position, ForceMode.Impulse);
            }
        }
        
        /// <summary>
        /// Apply explosion force
        /// </summary>
        public void ApplyExplosion(Vector3 explosionPosition, float explosionForce, float explosionRadius)
        {
            if (!isRagdoll)
                EnableRagdoll();
            
            foreach (var rb in ragdollRigidbodies)
            {
                if (rb != null)
                {
                    rb.AddExplosionForce(explosionForce, explosionPosition, explosionRadius);
                }
            }
        }
        
        /// <summary>
        /// Get up from ragdoll
        /// </summary>
        public void GetUp()
        {
            Invoke(nameof(DisableRagdoll), getUpDelay);
        }
        
        /// <summary>
        /// Check if ragdoll is active
        /// </summary>
        public bool IsRagdoll()
        {
            return isRagdoll;
        }
        
        /// <summary>
        /// Set ragdoll state
        /// </summary>
        public void SetRagdoll(bool enabled)
        {
            if (enabled)
                EnableRagdoll();
            else
                DisableRagdoll();
        }
    }
}