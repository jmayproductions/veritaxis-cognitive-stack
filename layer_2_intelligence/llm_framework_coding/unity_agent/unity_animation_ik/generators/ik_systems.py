"""
Unity Animation & IK Intelligence - Inverse Kinematics Systems
Module #168

Generates Unity C# code for IK systems:
- Look-at IK
- Foot placement IK
- Hand/reach IK
- Full-body IK
"""


class IKSystemsGenerator:
    """Generate Unity C# code for inverse kinematics"""
    
    def __init__(self):
        self.namespace = "Game.Animation"
    
    def generate_look_at_ik(self) -> str:
        """
        Generate LookAtIK for head/eye tracking
        
        Features:
        - Smooth look-at
        - Eye tracking
        - Head rotation limits
        - Weight control
        """
        
        return '''using UnityEngine;

namespace Game.Animation
{
    /// <summary>
    /// Look-at IK for head and eyes
    /// </summary>
    [RequireComponent(typeof(Animator))]
    public class LookAtIK : MonoBehaviour
    {
        [Header("Targets")]
        [SerializeField] private Transform lookAtTarget;
        [SerializeField] private bool autoFindTarget = true;
        [SerializeField] private LayerMask targetMask;
        
        [Header("Settings")]
        [SerializeField] private float lookAtWeight = 1f;
        [SerializeField] private float bodyWeight = 0.3f;
        [SerializeField] private float headWeight = 1f;
        [SerializeField] private float eyesWeight = 1f;
        [SerializeField] private float clampWeight = 0.5f;
        
        [Header("Smoothing")]
        [SerializeField] private float lookSpeed = 2f;
        [SerializeField] private float maxAngle = 90f;
        
        [Header("Detection")]
        [SerializeField] private float detectionRange = 10f;
        [SerializeField] private float detectionAngle = 60f;
        
        private Animator animator;
        private Vector3 lookAtPosition;
        private float currentWeight;
        
        private void Awake()
        {
            animator = GetComponent<Animator>();
        }
        
        private void Update()
        {
            if (autoFindTarget && lookAtTarget == null)
            {
                FindLookAtTarget();
            }
            
            UpdateLookAtPosition();
        }
        
        private void FindLookAtTarget()
        {
            Collider[] colliders = Physics.OverlapSphere(transform.position, detectionRange, targetMask);
            
            foreach (var collider in colliders)
            {
                Vector3 direction = collider.transform.position - transform.position;
                float angle = Vector3.Angle(transform.forward, direction);
                
                if (angle < detectionAngle)
                {
                    lookAtTarget = collider.transform;
                    break;
                }
            }
        }
        
        private void UpdateLookAtPosition()
        {
            if (lookAtTarget != null)
            {
                // Smooth interpolation to target
                Vector3 targetPos = lookAtTarget.position;
                lookAtPosition = Vector3.Lerp(lookAtPosition, targetPos, Time.deltaTime * lookSpeed);
                
                // Check if target is in view angle
                Vector3 direction = lookAtPosition - transform.position;
                float angle = Vector3.Angle(transform.forward, direction);
                
                if (angle < maxAngle)
                {
                    currentWeight = Mathf.Lerp(currentWeight, lookAtWeight, Time.deltaTime * lookSpeed);
                }
                else
                {
                    currentWeight = Mathf.Lerp(currentWeight, 0f, Time.deltaTime * lookSpeed);
                }
            }
            else
            {
                // Smoothly reduce weight when no target
                currentWeight = Mathf.Lerp(currentWeight, 0f, Time.deltaTime * lookSpeed);
            }
        }
        
        private void OnAnimatorIK(int layerIndex)
        {
            if (animator == null)
                return;
            
            if (lookAtTarget != null && currentWeight > 0.01f)
            {
                // Set look-at position
                animator.SetLookAtPosition(lookAtPosition);
                
                // Set weights
                animator.SetLookAtWeight(
                    currentWeight,
                    bodyWeight,
                    headWeight,
                    eyesWeight,
                    clampWeight
                );
            }
            else
            {
                // Disable look-at
                animator.SetLookAtWeight(0f);
            }
        }
        
        /// <summary>
        /// Set look-at target
        /// </summary>
        public void SetTarget(Transform target)
        {
            lookAtTarget = target;
            autoFindTarget = false;
        }
        
        /// <summary>
        /// Clear target
        /// </summary>
        public void ClearTarget()
        {
            lookAtTarget = null;
        }
        
        /// <summary>
        /// Set look-at weight
        /// </summary>
        public void SetWeight(float weight)
        {
            lookAtWeight = Mathf.Clamp01(weight);
        }
        
        /// <summary>
        /// Enable/disable look-at
        /// </summary>
        public void SetEnabled(bool enabled)
        {
            this.enabled = enabled;
            if (!enabled)
            {
                currentWeight = 0f;
            }
        }
        
        private void OnDrawGizmosSelected()
        {
            if (lookAtTarget != null)
            {
                Gizmos.color = Color.yellow;
                Gizmos.DrawLine(transform.position, lookAtTarget.position);
                Gizmos.DrawWireSphere(lookAtTarget.position, 0.2f);
            }
            
            if (autoFindTarget)
            {
                Gizmos.color = Color.cyan;
                Gizmos.DrawWireSphere(transform.position, detectionRange);
            }
        }
    }
}'''
    
    def generate_foot_ik(self) -> str:
        """
        Generate FootIK for ground adaptation
        
        Features:
        - Automatic foot placement
        - Ground detection
        - Slope adaptation
        - Smooth transitions
        """
        
        return '''using UnityEngine;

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
}'''
    
    def generate_hand_ik(self) -> str:
        """
        Generate HandIK for object interaction
        
        Features:
        - Hand positioning
        - Grab/reach
        - Two-handed objects
        - Smooth transitions
        """
        
        return '''using UnityEngine;

namespace Game.Animation
{
    /// <summary>
    /// Hand IK for object interaction
    /// </summary>
    [RequireComponent(typeof(Animator))]
    public class HandIK : MonoBehaviour
    {
        [Header("Targets")]
        [SerializeField] private Transform leftHandTarget;
        [SerializeField] private Transform rightHandTarget;
        [SerializeField] private Transform leftHandHint;
        [SerializeField] private Transform rightHandHint;
        
        [Header("Settings")]
        [SerializeField] private float leftHandWeight = 0f;
        [SerializeField] private float rightHandWeight = 0f;
        [SerializeField] private float transitionSpeed = 5f;
        
        private Animator animator;
        private float currentLeftWeight;
        private float currentRightWeight;
        
        private void Awake()
        {
            animator = GetComponent<Animator>();
        }
        
        private void Update()
        {
            // Smooth weight transitions
            currentLeftWeight = Mathf.Lerp(currentLeftWeight, leftHandWeight, Time.deltaTime * transitionSpeed);
            currentRightWeight = Mathf.Lerp(currentRightWeight, rightHandWeight, Time.deltaTime * transitionSpeed);
        }
        
        private void OnAnimatorIK(int layerIndex)
        {
            if (animator == null)
                return;
            
            // Left hand
            if (leftHandTarget != null && currentLeftWeight > 0.01f)
            {
                animator.SetIKPositionWeight(AvatarIKGoal.LeftHand, currentLeftWeight);
                animator.SetIKRotationWeight(AvatarIKGoal.LeftHand, currentLeftWeight);
                animator.SetIKPosition(AvatarIKGoal.LeftHand, leftHandTarget.position);
                animator.SetIKRotation(AvatarIKGoal.LeftHand, leftHandTarget.rotation);
                
                // Elbow hint
                if (leftHandHint != null)
                {
                    animator.SetIKHintPositionWeight(AvatarIKHint.LeftElbow, currentLeftWeight);
                    animator.SetIKHintPosition(AvatarIKHint.LeftElbow, leftHandHint.position);
                }
            }
            
            // Right hand
            if (rightHandTarget != null && currentRightWeight > 0.01f)
            {
                animator.SetIKPositionWeight(AvatarIKGoal.RightHand, currentRightWeight);
                animator.SetIKRotationWeight(AvatarIKGoal.RightHand, currentRightWeight);
                animator.SetIKPosition(AvatarIKGoal.RightHand, rightHandTarget.position);
                animator.SetIKRotation(AvatarIKGoal.RightHand, rightHandTarget.rotation);
                
                // Elbow hint
                if (rightHandHint != null)
                {
                    animator.SetIKHintPositionWeight(AvatarIKHint.RightElbow, currentRightWeight);
                    animator.SetIKHintPosition(AvatarIKHint.RightElbow, rightHandHint.position);
                }
            }
        }
        
        /// <summary>
        /// Set left hand target
        /// </summary>
        public void SetLeftHandTarget(Transform target, float weight = 1f)
        {
            leftHandTarget = target;
            leftHandWeight = weight;
        }
        
        /// <summary>
        /// Set right hand target
        /// </summary>
        public void SetRightHandTarget(Transform target, float weight = 1f)
        {
            rightHandTarget = target;
            rightHandWeight = weight;
        }
        
        /// <summary>
        /// Set both hands target (two-handed object)
        /// </summary>
        public void SetBothHandsTarget(Transform target, float weight = 1f)
        {
            leftHandTarget = target;
            rightHandTarget = target;
            leftHandWeight = weight;
            rightHandWeight = weight;
        }
        
        /// <summary>
        /// Release left hand
        /// </summary>
        public void ReleaseLeftHand()
        {
            leftHandWeight = 0f;
        }
        
        /// <summary>
        /// Release right hand
        /// </summary>
        public void ReleaseRightHand()
        {
            rightHandWeight = 0f;
        }
        
        /// <summary>
        /// Release both hands
        /// </summary>
        public void ReleaseBothHands()
        {
            leftHandWeight = 0f;
            rightHandWeight = 0f;
        }
        
        /// <summary>
        /// Set hand weights directly
        /// </summary>
        public void SetHandWeights(float left, float right)
        {
            leftHandWeight = Mathf.Clamp01(left);
            rightHandWeight = Mathf.Clamp01(right);
        }
        
        private void OnDrawGizmosSelected()
        {
            // Draw left hand target
            if (leftHandTarget != null)
            {
                Gizmos.color = Color.red;
                Gizmos.DrawWireSphere(leftHandTarget.position, 0.05f);
                Gizmos.DrawLine(transform.position, leftHandTarget.position);
            }
            
            // Draw right hand target
            if (rightHandTarget != null)
            {
                Gizmos.color = Color.blue;
                Gizmos.DrawWireSphere(rightHandTarget.position, 0.05f);
                Gizmos.DrawLine(transform.position, rightHandTarget.position);
            }
        }
    }
}'''
    
    def generate_all_ik_systems(self) -> dict:
        """Generate all IK systems"""
        
        return {
            "LookAtIK.cs": self.generate_look_at_ik(),
            "FootIK.cs": self.generate_foot_ik(),
            "HandIK.cs": self.generate_hand_ik()
        }


if __name__ == "__main__":
    generator = IKSystemsGenerator()
    
    print("Unity Animation & IK Intelligence - IK Systems")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. LookAtIK - Head and eye tracking")
    print("  2. FootIK - Ground adaptation and foot placement")
    print("  3. HandIK - Object interaction and reaching")
    print("\n" + "=" * 60)
