using UnityEngine;
using System.Collections.Generic;

namespace Game.AI
{
    /// <summary>
    /// Dynamic obstacle avoidance using ray casting
    /// </summary>
    public class ObstacleAvoidance : MonoBehaviour
    {
        [Header("Detection")]
        [SerializeField] private float detectionDistance = 5f;
        [SerializeField] private float detectionRadius = 1f;
        [SerializeField] private int rayCount = 8;
        [SerializeField] private LayerMask obstacleMask;
        
        [Header("Avoidance")]
        [SerializeField] private float avoidanceForce = 5f;
        [SerializeField] private float minDistance = 2f;
        
        private List<Vector3> avoidanceDirections = new List<Vector3>();
        
        /// <summary>
        /// Calculate avoidance velocity
        /// </summary>
        public Vector3 CalculateAvoidance(Vector3 currentVelocity)
        {
            Vector3 avoidanceVelocity = Vector3.zero;
            avoidanceDirections.Clear();
            
            // Cast rays in all directions
            float angleStep = 360f / rayCount;
            
            for (int i = 0; i < rayCount; i++)
            {
                float angle = i * angleStep;
                Vector3 direction = Quaternion.Euler(0, angle, 0) * transform.forward;
                
                if (Physics.SphereCast(transform.position, detectionRadius, direction, out RaycastHit hit, detectionDistance, obstacleMask))
                {
                    // Calculate avoidance direction
                    Vector3 avoidDir = (transform.position - hit.point).normalized;
                    float weight = 1f - (hit.distance / detectionDistance);
                    avoidanceVelocity += avoidDir * weight * avoidanceForce;
                    
                    avoidanceDirections.Add(avoidDir);
                }
            }
            
            return avoidanceVelocity;
        }
        
        /// <summary>
        /// Get best movement direction avoiding obstacles
        /// </summary>
        public Vector3 GetBestDirection(Vector3 desiredDirection)
        {
            // Check if desired direction is clear
            if (!Physics.SphereCast(transform.position, detectionRadius, desiredDirection, out RaycastHit hit, detectionDistance, obstacleMask))
            {
                return desiredDirection;
            }
            
            // Find best alternative direction
            float bestScore = float.MinValue;
            Vector3 bestDirection = desiredDirection;
            float angleStep = 360f / rayCount;
            
            for (int i = 0; i < rayCount; i++)
            {
                float angle = i * angleStep;
                Vector3 direction = Quaternion.Euler(0, angle, 0) * transform.forward;
                
                // Calculate score based on closeness to desired direction and clearance
                float alignment = Vector3.Dot(direction, desiredDirection);
                bool isClear = !Physics.SphereCast(transform.position, detectionRadius, direction, out RaycastHit checkHit, detectionDistance, obstacleMask);
                float clearance = isClear ? 1f : (checkHit.distance / detectionDistance);
                
                float score = alignment * 0.5f + clearance * 0.5f;
                
                if (score > bestScore)
                {
                    bestScore = score;
                    bestDirection = direction;
                }
            }
            
            return bestDirection;
        }
        
        /// <summary>
        /// Check if path is clear
        /// </summary>
        public bool IsPathClear(Vector3 direction, float distance)
        {
            return !Physics.SphereCast(transform.position, detectionRadius, direction, out RaycastHit hit, distance, obstacleMask);
        }
        
        /// <summary>
        /// Get nearest obstacle
        /// </summary>
        public GameObject GetNearestObstacle()
        {
            Collider[] colliders = Physics.OverlapSphere(transform.position, detectionDistance, obstacleMask);
            
            if (colliders.Length == 0)
                return null;
            
            GameObject nearest = null;
            float nearestDistance = float.MaxValue;
            
            foreach (var collider in colliders)
            {
                float distance = Vector3.Distance(transform.position, collider.transform.position);
                if (distance < nearestDistance)
                {
                    nearestDistance = distance;
                    nearest = collider.gameObject;
                }
            }
            
            return nearest;
        }
        
        private void OnDrawGizmosSelected()
        {
            // Draw detection range
            Gizmos.color = Color.yellow;
            Gizmos.DrawWireSphere(transform.position, detectionDistance);
            
            // Draw detection rays
            float angleStep = 360f / rayCount;
            for (int i = 0; i < rayCount; i++)
            {
                float angle = i * angleStep;
                Vector3 direction = Quaternion.Euler(0, angle, 0) * transform.forward;
                
                if (Physics.SphereCast(transform.position, detectionRadius, direction, out RaycastHit hit, detectionDistance, obstacleMask))
                {
                    Gizmos.color = Color.red;
                    Gizmos.DrawLine(transform.position, hit.point);
                }
                else
                {
                    Gizmos.color = Color.green;
                    Gizmos.DrawRay(transform.position, direction * detectionDistance);
                }
            }
            
            // Draw avoidance directions
            Gizmos.color = Color.cyan;
            foreach (var dir in avoidanceDirections)
            {
                Gizmos.DrawRay(transform.position, dir * 2f);
            }
        }
    }
}