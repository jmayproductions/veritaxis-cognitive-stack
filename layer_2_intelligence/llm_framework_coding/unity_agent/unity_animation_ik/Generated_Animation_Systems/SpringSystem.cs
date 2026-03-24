using UnityEngine;

namespace Game.Animation
{
    /// <summary>
    /// Spring system for physics-based animation
    /// </summary>
    [System.Serializable]
    public class Spring
    {
        [Header("Spring Properties")]
        public float stiffness = 100f;
        public float damping = 10f;
        public float mass = 1f;
        
        private Vector3 velocity;
        private Vector3 force;
        
        /// <summary>
        /// Update spring simulation
        /// </summary>
        public Vector3 Update(Vector3 current, Vector3 target, float deltaTime)
        {
            // Calculate spring force
            force = (target - current) * stiffness;
            
            // Apply damping
            force -= velocity * damping;
            
            // Calculate acceleration (F = ma)
            Vector3 acceleration = force / mass;
            
            // Update velocity
            velocity += acceleration * deltaTime;
            
            // Update position
            current += velocity * deltaTime;
            
            return current;
        }
        
        /// <summary>
        /// Reset spring
        /// </summary>
        public void Reset()
        {
            velocity = Vector3.zero;
            force = Vector3.zero;
        }
        
        /// <summary>
        /// Add impulse force
        /// </summary>
        public void AddImpulse(Vector3 impulse)
        {
            velocity += impulse / mass;
        }
    }
    
    /// <summary>
    /// Rotation spring for smooth rotations
    /// </summary>
    [System.Serializable]
    public class RotationSpring
    {
        [Header("Spring Properties")]
        public float stiffness = 100f;
        public float damping = 10f;
        
        private Vector3 angularVelocity;
        
        /// <summary>
        /// Update rotation spring
        /// </summary>
        public Quaternion Update(Quaternion current, Quaternion target, float deltaTime)
        {
            // Get rotation difference
            Quaternion delta = target * Quaternion.Inverse(current);
            delta.ToAngleAxis(out float angle, out Vector3 axis);
            
            // Normalize angle to -180 to 180
            if (angle > 180f)
                angle -= 360f;
            
            // Calculate spring torque
            Vector3 torque = axis * angle * stiffness;
            
            // Apply damping
            torque -= angularVelocity * damping;
            
            // Update angular velocity
            angularVelocity += torque * deltaTime;
            
            // Apply rotation
            Quaternion deltaRotation = Quaternion.AngleAxis(
                angularVelocity.magnitude * Mathf.Rad2Deg * deltaTime,
                angularVelocity.normalized
            );
            
            current = deltaRotation * current;
            
            return current;
        }
        
        /// <summary>
        /// Reset spring
        /// </summary>
        public void Reset()
        {
            angularVelocity = Vector3.zero;
        }
    }
    
    /// <summary>
    /// Component for spring-based animation
    /// </summary>
    public class SpringAnimator : MonoBehaviour
    {
        [Header("Position Spring")]
        [SerializeField] private bool animatePosition = true;
        [SerializeField] private Spring positionSpring = new Spring();
        [SerializeField] private Transform positionTarget;
        
        [Header("Rotation Spring")]
        [SerializeField] private bool animateRotation = true;
        [SerializeField] private RotationSpring rotationSpring = new RotationSpring();
        [SerializeField] private Transform rotationTarget;
        
        private Vector3 currentPosition;
        private Quaternion currentRotation;
        
        private void Start()
        {
            currentPosition = transform.position;
            currentRotation = transform.rotation;
        }
        
        private void Update()
        {
            if (animatePosition && positionTarget != null)
            {
                currentPosition = positionSpring.Update(currentPosition, positionTarget.position, Time.deltaTime);
                transform.position = currentPosition;
            }
            
            if (animateRotation && rotationTarget != null)
            {
                currentRotation = rotationSpring.Update(currentRotation, rotationTarget.rotation, Time.deltaTime);
                transform.rotation = currentRotation;
            }
        }
        
        /// <summary>
        /// Apply impulse to position spring
        /// </summary>
        public void ApplyImpulse(Vector3 impulse)
        {
            positionSpring.AddImpulse(impulse);
        }
        
        /// <summary>
        /// Set targets
        /// </summary>
        public void SetTargets(Transform posTarget, Transform rotTarget)
        {
            positionTarget = posTarget;
            rotationTarget = rotTarget;
        }
        
        /// <summary>
        /// Reset springs
        /// </summary>
        public void ResetSprings()
        {
            positionSpring.Reset();
            rotationSpring.Reset();
            currentPosition = transform.position;
            currentRotation = transform.rotation;
        }
    }
}