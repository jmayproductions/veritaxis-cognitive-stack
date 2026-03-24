using UnityEngine;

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
}