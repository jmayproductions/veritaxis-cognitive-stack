"""
Unity Animation & IK Intelligence - Rigging & Root Motion Systems
Module #168

Generates Unity C# code for animation rigging:
- Root motion control
- Animation matching
- Ragdoll systems
- Dynamic bones
"""


class RiggingSystemsGenerator:
    """Generate Unity C# code for rigging and root motion"""
    
    def __init__(self):
        self.namespace = "Game.Animation"
    
    def generate_root_motion_controller(self) -> str:
        """
        Generate RootMotionController
        
        Features:
        - Root motion enable/disable
        - Rotation control
        - Position control
        - Warping
        """
        
        return '''using UnityEngine;

namespace Game.Animation
{
    /// <summary>
    /// Control root motion from animations
    /// </summary>
    [RequireComponent(typeof(Animator))]
    public class RootMotionController : MonoBehaviour
    {
        [Header("Root Motion")]
        [SerializeField] private bool applyRootMotion = true;
        [SerializeField] private bool applyRootPosition = true;
        [SerializeField] private bool applyRootRotation = true;
        
        [Header("Position Control")]
        [SerializeField] private bool lockX = false;
        [SerializeField] private bool lockY = false;
        [SerializeField] private bool lockZ = false;
        [SerializeField] private float positionMultiplier = 1f;
        
        [Header("Rotation Control")]
        [SerializeField] private bool lockRotationY = false;
        [SerializeField] private float rotationMultiplier = 1f;
        
        private Animator animator;
        private Vector3 rootPosition;
        private Quaternion rootRotation;
        
        private void Awake()
        {
            animator = GetComponent<Animator>();
            animator.applyRootMotion = applyRootMotion;
        }
        
        private void OnAnimatorMove()
        {
            if (!applyRootMotion)
                return;
            
            // Get root motion deltas
            Vector3 deltaPosition = animator.deltaPosition;
            Quaternion deltaRotation = animator.deltaRotation;
            
            // Apply position
            if (applyRootPosition)
            {
                // Lock axes
                if (lockX) deltaPosition.x = 0f;
                if (lockY) deltaPosition.y = 0f;
                if (lockZ) deltaPosition.z = 0f;
                
                // Apply multiplier
                deltaPosition *= positionMultiplier;
                
                transform.position += deltaPosition;
            }
            
            // Apply rotation
            if (applyRootRotation)
            {
                if (lockRotationY)
                {
                    // Keep Y rotation only
                    Vector3 euler = deltaRotation.eulerAngles;
                    deltaRotation = Quaternion.Euler(0f, euler.y, 0f);
                }
                
                // Apply rotation
                transform.rotation = transform.rotation * Quaternion.Slerp(
                    Quaternion.identity,
                    deltaRotation,
                    rotationMultiplier
                );
            }
        }
        
        /// <summary>
        /// Enable/disable root motion
        /// </summary>
        public void SetRootMotionEnabled(bool enabled)
        {
            applyRootMotion = enabled;
            animator.applyRootMotion = enabled;
        }
        
        /// <summary>
        /// Set position/rotation flags
        /// </summary>
        public void SetRootMotionFlags(bool position, bool rotation)
        {
            applyRootPosition = position;
            applyRootRotation = rotation;
        }
        
        /// <summary>
        /// Set position multiplier
        /// </summary>
        public void SetPositionMultiplier(float multiplier)
        {
            positionMultiplier = multiplier;
        }
        
        /// <summary>
        /// Set rotation multiplier
        /// </summary>
        public void SetRotationMultiplier(float multiplier)
        {
            rotationMultiplier = multiplier;
        }
    }
}'''
    
    def generate_animation_matching(self) -> str:
        """
        Generate AnimationMatching for motion matching
        
        Features:
        - Match target system
        - Position/rotation matching
        - Time matching
        - Blend matching
        """
        
        return '''using UnityEngine;

namespace Game.Animation
{
    /// <summary>
    /// Animation matching for smooth transitions
    /// </summary>
    [RequireComponent(typeof(Animator))]
    public class AnimationMatching : MonoBehaviour
    {
        [System.Serializable]
        public class MatchTarget
        {
            public AvatarTarget avatarTarget;
            public Transform target;
            public Vector3 positionWeight = Vector3.one;
            public float rotationWeight = 1f;
            public float startTime = 0f;
            public float endTime = 1f;
        }
        
        [Header("Match Targets")]
        [SerializeField] private MatchTarget[] matchTargets;
        
        private Animator animator;
        
        private void Awake()
        {
            animator = GetComponent<Animator>();
        }
        
        /// <summary>
        /// Match target during animation
        /// </summary>
        public void MatchTarget(
            AvatarTarget target,
            Vector3 targetPosition,
            Quaternion targetRotation,
            float startTime = 0f,
            float endTime = 1f)
        {
            animator.MatchTarget(
                targetPosition,
                targetRotation,
                target,
                new MatchTargetWeightMask(Vector3.one, 1f),
                startTime,
                endTime
            );
        }
        
        /// <summary>
        /// Match target with custom weights
        /// </summary>
        public void MatchTarget(
            AvatarTarget target,
            Vector3 targetPosition,
            Quaternion targetRotation,
            Vector3 positionWeight,
            float rotationWeight,
            float startTime = 0f,
            float endTime = 1f)
        {
            animator.MatchTarget(
                targetPosition,
                targetRotation,
                target,
                new MatchTargetWeightMask(positionWeight, rotationWeight),
                startTime,
                endTime
            );
        }
        
        /// <summary>
        /// Apply configured match targets
        /// </summary>
        public void ApplyMatchTargets()
        {
            foreach (var match in matchTargets)
            {
                if (match.target != null)
                {
                    MatchTarget(
                        match.avatarTarget,
                        match.target.position,
                        match.target.rotation,
                        match.positionWeight,
                        match.rotationWeight,
                        match.startTime,
                        match.endTime
                    );
                }
            }
        }
        
        /// <summary>
        /// Check if animation is being matched
        /// </summary>
        public bool IsMatchingTarget()
        {
            return animator.isMatchingTarget;
        }
    }
}'''
    
    def generate_ragdoll_controller(self) -> str:
        """
        Generate RagdollController
        
        Features:
        - Ragdoll enable/disable
        - Blend to ragdoll
        - Ragdoll recovery
        - Force application
        """
        
        return '''using UnityEngine;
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
}'''
    
    def generate_all_rigging_systems(self) -> dict:
        """Generate all rigging systems"""
        
        return {
            "RootMotionController.cs": self.generate_root_motion_controller(),
            "AnimationMatching.cs": self.generate_animation_matching(),
            "RagdollController.cs": self.generate_ragdoll_controller()
        }


if __name__ == "__main__":
    generator = RiggingSystemsGenerator()
    
    print("Unity Animation & IK Intelligence - Rigging Systems")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. RootMotionController - Root motion control")
    print("  2. AnimationMatching - Motion matching system")
    print("  3. RagdollController - Ragdoll physics control")
    print("\n" + "=" * 60)
