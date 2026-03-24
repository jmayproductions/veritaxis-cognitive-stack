using UnityEngine;

namespace Game.AI
{
    /// <summary>
    /// Steering behaviors for AI movement
    /// </summary>
    public class SteeringBehaviors : MonoBehaviour
    {
        [Header("Settings")]
        [SerializeField] private float maxSpeed = 5f;
        [SerializeField] private float maxForce = 10f;
        [SerializeField] private float slowingRadius = 3f;
        [SerializeField] private float wanderRadius = 2f;
        [SerializeField] private float wanderDistance = 4f;
        [SerializeField] private float wanderJitter = 1f;
        
        private Vector3 velocity;
        private Vector3 wanderTarget;
        
        public Vector3 Velocity => velocity;
        
        private void Start()
        {
            wanderTarget = Random.insideUnitSphere * wanderRadius;
        }
        
        /// <summary>
        /// Seek towards target
        /// </summary>
        public Vector3 Seek(Vector3 targetPosition)
        {
            Vector3 desired = (targetPosition - transform.position).normalized * maxSpeed;
            Vector3 steering = desired - velocity;
            return Vector3.ClampMagnitude(steering, maxForce);
        }
        
        /// <summary>
        /// Flee from target
        /// </summary>
        public Vector3 Flee(Vector3 targetPosition)
        {
            Vector3 desired = (transform.position - targetPosition).normalized * maxSpeed;
            Vector3 steering = desired - velocity;
            return Vector3.ClampMagnitude(steering, maxForce);
        }
        
        /// <summary>
        /// Arrive at target with deceleration
        /// </summary>
        public Vector3 Arrive(Vector3 targetPosition, float slowingDistance = -1f)
        {
            if (slowingDistance < 0f)
                slowingDistance = slowingRadius;
            
            Vector3 toTarget = targetPosition - transform.position;
            float distance = toTarget.magnitude;
            
            if (distance < 0.01f)
                return Vector3.zero;
            
            float speed = maxSpeed;
            if (distance < slowingDistance)
            {
                speed = maxSpeed * (distance / slowingDistance);
            }
            
            Vector3 desired = toTarget.normalized * speed;
            Vector3 steering = desired - velocity;
            return Vector3.ClampMagnitude(steering, maxForce);
        }
        
        /// <summary>
        /// Pursue moving target
        /// </summary>
        public Vector3 Pursue(Transform target, Vector3 targetVelocity)
        {
            Vector3 toTarget = target.position - transform.position;
            float lookAheadTime = toTarget.magnitude / (maxSpeed + targetVelocity.magnitude);
            Vector3 predictedPosition = target.position + targetVelocity * lookAheadTime;
            
            return Seek(predictedPosition);
        }
        
        /// <summary>
        /// Evade moving target
        /// </summary>
        public Vector3 Evade(Transform target, Vector3 targetVelocity)
        {
            Vector3 toTarget = target.position - transform.position;
            float lookAheadTime = toTarget.magnitude / (maxSpeed + targetVelocity.magnitude);
            Vector3 predictedPosition = target.position + targetVelocity * lookAheadTime;
            
            return Flee(predictedPosition);
        }
        
        /// <summary>
        /// Wander randomly
        /// </summary>
        public Vector3 Wander()
        {
            // Add random jitter to wander target
            wanderTarget += new Vector3(
                Random.Range(-1f, 1f) * wanderJitter,
                0f,
                Random.Range(-1f, 1f) * wanderJitter
            );
            
            wanderTarget = wanderTarget.normalized * wanderRadius;
            
            // Project ahead of agent
            Vector3 targetLocal = wanderTarget + Vector3.forward * wanderDistance;
            Vector3 targetWorld = transform.TransformPoint(targetLocal);
            
            return Seek(targetWorld);
        }
        
        /// <summary>
        /// Follow path
        /// </summary>
        public Vector3 FollowPath(Path path, float pathRadius = 1f)
        {
            Vector3 futurePosition = transform.position + velocity.normalized * pathRadius;
            Vector3 targetPosition = path.GetClosestPoint(futurePosition);
            
            return Seek(targetPosition);
        }
        
        /// <summary>
        /// Apply steering force
        /// </summary>
        public void ApplySteering(Vector3 steering, float deltaTime)
        {
            velocity += steering * deltaTime;
            velocity = Vector3.ClampMagnitude(velocity, maxSpeed);
            
            transform.position += velocity * deltaTime;
            
            if (velocity.magnitude > 0.01f)
            {
                transform.forward = velocity.normalized;
            }
        }
        
        /// <summary>
        /// Set velocity directly
        /// </summary>
        public void SetVelocity(Vector3 newVelocity)
        {
            velocity = Vector3.ClampMagnitude(newVelocity, maxSpeed);
        }
    }
    
    /// <summary>
    /// Path for following
    /// </summary>
    public class Path
    {
        public Vector3[] Points { get; private set; }
        public bool Loop { get; set; }
        
        public Path(Vector3[] points, bool loop = false)
        {
            Points = points;
            Loop = loop;
        }
        
        public Vector3 GetClosestPoint(Vector3 position)
        {
            Vector3 closest = Points[0];
            float closestDistance = Vector3.Distance(position, closest);
            
            for (int i = 0; i < Points.Length - 1; i++)
            {
                Vector3 lineStart = Points[i];
                Vector3 lineEnd = Points[i + 1];
                Vector3 pointOnLine = GetClosestPointOnLine(position, lineStart, lineEnd);
                
                float distance = Vector3.Distance(position, pointOnLine);
                if (distance < closestDistance)
                {
                    closestDistance = distance;
                    closest = pointOnLine;
                }
            }
            
            return closest;
        }
        
        private Vector3 GetClosestPointOnLine(Vector3 point, Vector3 lineStart, Vector3 lineEnd)
        {
            Vector3 line = lineEnd - lineStart;
            float length = line.magnitude;
            line.Normalize();
            
            Vector3 v = point - lineStart;
            float d = Vector3.Dot(v, line);
            d = Mathf.Clamp(d, 0f, length);
            
            return lineStart + line * d;
        }
    }
}