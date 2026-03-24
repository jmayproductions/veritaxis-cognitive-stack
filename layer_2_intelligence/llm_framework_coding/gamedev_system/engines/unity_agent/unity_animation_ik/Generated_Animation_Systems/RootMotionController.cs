using UnityEngine;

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
}