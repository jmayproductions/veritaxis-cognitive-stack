using UnityEngine;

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
}