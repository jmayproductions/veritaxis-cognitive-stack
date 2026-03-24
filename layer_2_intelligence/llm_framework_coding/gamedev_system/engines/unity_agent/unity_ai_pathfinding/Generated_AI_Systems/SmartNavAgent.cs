using UnityEngine;
using UnityEngine.AI;
using System.Collections.Generic;

namespace Game.AI
{
    /// <summary>
    /// Enhanced NavMesh agent with additional features
    /// </summary>
    [RequireComponent(typeof(NavMeshAgent))]
    public class SmartNavAgent : MonoBehaviour
    {
        [Header("Movement")]
        [SerializeField] private float arrivalDistance = 0.5f;
        [SerializeField] private bool autoRepath = true;
        [SerializeField] private float repathInterval = 0.5f;
        
        [Header("Avoidance")]
        [SerializeField] private float avoidanceRadius = 2f;
        [SerializeField] private LayerMask avoidanceMask;
        
        private NavMeshAgent agent;
        private Vector3 currentTarget;
        private bool hasTarget = false;
        private float lastRepathTime = 0f;
        private List<Vector3> currentPath = new List<Vector3>();
        
        public System.Action OnDestinationReached;
        public System.Action OnPathBlocked;
        
        public bool HasReachedDestination => hasTarget && !agent.pathPending && agent.remainingDistance <= arrivalDistance;
        public bool IsMoving => agent.velocity.magnitude > 0.1f;
        public Vector3 Velocity => agent.velocity;
        
        private void Awake()
        {
            agent = GetComponent<NavMeshAgent>();
        }
        
        private void Update()
        {
            if (!hasTarget)
                return;
            
            // Check if reached destination
            if (HasReachedDestination)
            {
                hasTarget = false;
                OnDestinationReached?.Invoke();
                return;
            }
            
            // Auto-repath
            if (autoRepath && Time.time - lastRepathTime > repathInterval)
            {
                RecalculatePath();
                lastRepathTime = Time.time;
            }
            
            // Check if path is blocked
            if (agent.pathStatus == NavMeshPathStatus.PathInvalid)
            {
                OnPathBlocked?.Invoke();
            }
        }
        
        /// <summary>
        /// Set destination for agent
        /// </summary>
        public bool SetDestination(Vector3 target)
        {
            currentTarget = target;
            hasTarget = true;
            
            bool success = agent.SetDestination(target);
            if (success)
            {
                UpdateCurrentPath();
            }
            
            return success;
        }
        
        /// <summary>
        /// Stop agent movement
        /// </summary>
        public void Stop()
        {
            hasTarget = false;
            agent.ResetPath();
        }
        
        /// <summary>
        /// Recalculate path to current target
        /// </summary>
        public void RecalculatePath()
        {
            if (hasTarget)
            {
                agent.SetDestination(currentTarget);
                UpdateCurrentPath();
            }
        }
        
        private void UpdateCurrentPath()
        {
            currentPath.Clear();
            
            if (agent.hasPath)
            {
                currentPath.AddRange(agent.path.corners);
            }
        }
        
        /// <summary>
        /// Get current path
        /// </summary>
        public List<Vector3> GetPath()
        {
            return new List<Vector3>(currentPath);
        }
        
        /// <summary>
        /// Set agent speed
        /// </summary>
        public void SetSpeed(float speed)
        {
            agent.speed = speed;
        }
        
        /// <summary>
        /// Set stopping distance
        /// </summary>
        public void SetStoppingDistance(float distance)
        {
            agent.stoppingDistance = distance;
        }
        
        /// <summary>
        /// Warp agent to position
        /// </summary>
        public bool Warp(Vector3 position)
        {
            return agent.Warp(position);
        }
        
        /// <summary>
        /// Calculate path distance
        /// </summary>
        public float GetPathLength()
        {
            if (currentPath.Count <= 1)
                return 0f;
            
            float length = 0f;
            for (int i = 0; i < currentPath.Count - 1; i++)
            {
                length += Vector3.Distance(currentPath[i], currentPath[i + 1]);
            }
            
            return length;
        }
        
        /// <summary>
        /// Check if path is available to target
        /// </summary>
        public static bool IsPathAvailable(Vector3 from, Vector3 to)
        {
            NavMeshPath path = new NavMeshPath();
            return NavMesh.CalculatePath(from, to, NavMesh.AllAreas, path) && path.status == NavMeshPathStatus.PathComplete;
        }
        
        /// <summary>
        /// Find nearest point on NavMesh
        /// </summary>
        public static Vector3 GetNearestNavMeshPoint(Vector3 position, float maxDistance = 10f)
        {
            if (NavMesh.SamplePosition(position, out NavMeshHit hit, maxDistance, NavMesh.AllAreas))
            {
                return hit.position;
            }
            return position;
        }
        
        private void OnDrawGizmosSelected()
        {
            if (agent != null && agent.hasPath)
            {
                Gizmos.color = Color.green;
                Vector3[] corners = agent.path.corners;
                
                for (int i = 0; i < corners.Length - 1; i++)
                {
                    Gizmos.DrawLine(corners[i], corners[i + 1]);
                }
            }
            
            // Draw arrival distance
            Gizmos.color = Color.yellow;
            Gizmos.DrawWireSphere(transform.position, arrivalDistance);
        }
    }
}