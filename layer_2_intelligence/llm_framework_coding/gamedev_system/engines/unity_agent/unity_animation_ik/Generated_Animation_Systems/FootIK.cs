using UnityEngine;

namespace Game.Animation
{
    /// <summary>
    /// Foot IK for ground adaptation
    /// </summary>
    [RequireComponent(typeof(Animator))]
    public class FootIK : MonoBehaviour
    {
        [Header("Foot Bones")]
        [SerializeField] private Transform leftFootTarget;
        [SerializeField] private Transform rightFootTarget;
        
        [Header("Settings")]
        [SerializeField] private float ikWeight = 1f;
        [SerializeField] private float footOffset = 0.1f;
        [SerializeField] private float raycastDistance = 1.5f;
        [SerializeField] private LayerMask groundMask;
        
        [Header("Smoothing")]
        [SerializeField] private float smoothTime = 0.2f;
        
        private Animator animator;
        private Vector3 leftFootPosition;
        private Vector3 rightFootPosition;
        private Quaternion leftFootRotation;
        private Quaternion rightFootRotation;
        private float leftFootWeight;
        private float rightFootWeight;
        
        private void Awake()
        {
            animator = GetComponent<Animator>();
        }
        
        private void OnAnimatorIK(int layerIndex)
        {
            if (animator == null || ikWeight <= 0f)
                return;
            
            // Left foot
            UpdateFootIK(
                AvatarIKGoal.LeftFoot,
                ref leftFootPosition,
                ref leftFootRotation,
                ref leftFootWeight
            );
            
            // Right foot
            UpdateFootIK(
                AvatarIKGoal.RightFoot,
                ref rightFootPosition,
                ref rightFootRotation,
                ref rightFootWeight
            );
        }
        
        private void UpdateFootIK(
            AvatarIKGoal foot,
            ref Vector3 footPosition,
            ref Quaternion footRotation,
            ref float footWeight)
        {
            // Get foot position from animator
            Vector3 footPos = animator.GetIKPosition(foot);
            Ray ray = new Ray(footPos + Vector3.up, Vector3.down);
            
            if (Physics.Raycast(ray, out RaycastHit hit, raycastDistance, groundMask))
            {
                // Calculate target position
                Vector3 targetPosition = hit.point + Vector3.up * footOffset;
                footPosition = Vector3.Lerp(footPosition, targetPosition, smoothTime);
                
                // Calculate target rotation (match ground normal)
                Quaternion targetRotation = Quaternion.FromToRotation(Vector3.up, hit.normal) * transform.rotation;
                footRotation = Quaternion.Slerp(footRotation, targetRotation, smoothTime);
                
                // Increase weight
                footWeight = Mathf.Lerp(footWeight, ikWeight, smoothTime);
            }
            else
            {
                // Decrease weight (no ground detected)
                footWeight = Mathf.Lerp(footWeight, 0f, smoothTime);
            }
            
            // Apply IK
            animator.SetIKPositionWeight(foot, footWeight);
            animator.SetIKRotationWeight(foot, footWeight);
            animator.SetIKPosition(foot, footPosition);
            animator.SetIKRotation(foot, footRotation);
        }
        
        /// <summary>
        /// Set IK weight
        /// </summary>
        public void SetWeight(float weight)
        {
            ikWeight = Mathf.Clamp01(weight);
        }
        
        /// <summary>
        /// Enable/disable foot IK
        /// </summary>
        public void SetEnabled(bool enabled)
        {
            this.enabled = enabled;
        }
        
        private void OnDrawGizmosSelected()
        {
            if (!Application.isPlaying || animator == null)
                return;
            
            // Draw foot positions
            Gizmos.color = Color.green;
            Gizmos.DrawWireSphere(leftFootPosition, 0.05f);
            Gizmos.DrawWireSphere(rightFootPosition, 0.05f);
            
            // Draw raycasts
            Vector3 leftPos = animator.GetIKPosition(AvatarIKGoal.LeftFoot);
            Vector3 rightPos = animator.GetIKPosition(AvatarIKGoal.RightFoot);
            
            Gizmos.color = Color.yellow;
            Gizmos.DrawRay(leftPos + Vector3.up, Vector3.down * raycastDistance);
            Gizmos.DrawRay(rightPos + Vector3.up, Vector3.down * raycastDistance);
        }
    }
}