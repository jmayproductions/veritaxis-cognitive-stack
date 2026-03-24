using UnityEngine;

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
}