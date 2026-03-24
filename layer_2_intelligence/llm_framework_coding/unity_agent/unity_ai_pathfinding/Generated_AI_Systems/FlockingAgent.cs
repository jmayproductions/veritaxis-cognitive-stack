using UnityEngine;
using System.Collections.Generic;

namespace Game.AI
{
    /// <summary>
    /// Flocking behavior for groups
    /// </summary>
    public class FlockingAgent : MonoBehaviour
    {
        [Header("Flocking")]
        [SerializeField] private float neighborRadius = 5f;
        [SerializeField] private float separationRadius = 2f;
        [SerializeField] private LayerMask flockMask;
        
        [Header("Weights")]
        [SerializeField] private float separationWeight = 1.5f;
        [SerializeField] private float alignmentWeight = 1f;
        [SerializeField] private float cohesionWeight = 1f;
        
        private SteeringBehaviors steering;
        private List<FlockingAgent> neighbors = new List<FlockingAgent>();
        
        private void Awake()
        {
            steering = GetComponent<SteeringBehaviors>();
            if (steering == null)
                steering = gameObject.AddComponent<SteeringBehaviors>();
        }
        
        private void Update()
        {
            UpdateNeighbors();
            
            Vector3 flocking = CalculateFlocking();
            steering.ApplySteering(flocking, Time.deltaTime);
        }
        
        private void UpdateNeighbors()
        {
            neighbors.Clear();
            
            Collider[] colliders = Physics.OverlapSphere(transform.position, neighborRadius, flockMask);
            
            foreach (var collider in colliders)
            {
                FlockingAgent agent = collider.GetComponent<FlockingAgent>();
                if (agent != null && agent != this)
                {
                    neighbors.Add(agent);
                }
            }
        }
        
        private Vector3 CalculateFlocking()
        {
            Vector3 separation = Separation() * separationWeight;
            Vector3 alignment = Alignment() * alignmentWeight;
            Vector3 cohesion = Cohesion() * cohesionWeight;
            
            return separation + alignment + cohesion;
        }
        
        /// <summary>
        /// Separation - avoid crowding neighbors
        /// </summary>
        private Vector3 Separation()
        {
            Vector3 steer = Vector3.zero;
            int count = 0;
            
            foreach (var neighbor in neighbors)
            {
                float distance = Vector3.Distance(transform.position, neighbor.transform.position);
                
                if (distance < separationRadius && distance > 0f)
                {
                    Vector3 diff = transform.position - neighbor.transform.position;
                    diff.Normalize();
                    diff /= distance; // Weight by distance
                    steer += diff;
                    count++;
                }
            }
            
            if (count > 0)
            {
                steer /= count;
            }
            
            return steer;
        }
        
        /// <summary>
        /// Alignment - steer towards average heading
        /// </summary>
        private Vector3 Alignment()
        {
            Vector3 sum = Vector3.zero;
            int count = 0;
            
            foreach (var neighbor in neighbors)
            {
                sum += neighbor.steering.Velocity;
                count++;
            }
            
            if (count > 0)
            {
                sum /= count;
                sum.Normalize();
                return sum;
            }
            
            return Vector3.zero;
        }
        
        /// <summary>
        /// Cohesion - steer towards center of mass
        /// </summary>
        private Vector3 Cohesion()
        {
            Vector3 sum = Vector3.zero;
            int count = 0;
            
            foreach (var neighbor in neighbors)
            {
                sum += neighbor.transform.position;
                count++;
            }
            
            if (count > 0)
            {
                sum /= count;
                return steering.Seek(sum);
            }
            
            return Vector3.zero;
        }
        
        /// <summary>
        /// Get flock center
        /// </summary>
        public Vector3 GetFlockCenter()
        {
            if (neighbors.Count == 0)
                return transform.position;
            
            Vector3 center = Vector3.zero;
            foreach (var neighbor in neighbors)
            {
                center += neighbor.transform.position;
            }
            center /= neighbors.Count;
            
            return center;
        }
        
        /// <summary>
        /// Get average flock velocity
        /// </summary>
        public Vector3 GetFlockVelocity()
        {
            if (neighbors.Count == 0)
                return steering.Velocity;
            
            Vector3 velocity = Vector3.zero;
            foreach (var neighbor in neighbors)
            {
                velocity += neighbor.steering.Velocity;
            }
            velocity /= neighbors.Count;
            
            return velocity;
        }
        
        private void OnDrawGizmosSelected()
        {
            // Draw neighbor radius
            Gizmos.color = Color.green;
            Gizmos.DrawWireSphere(transform.position, neighborRadius);
            
            // Draw separation radius
            Gizmos.color = Color.red;
            Gizmos.DrawWireSphere(transform.position, separationRadius);
            
            // Draw connections to neighbors
            Gizmos.color = Color.yellow;
            foreach (var neighbor in neighbors)
            {
                if (neighbor != null)
                    Gizmos.DrawLine(transform.position, neighbor.transform.position);
            }
        }
    }
}