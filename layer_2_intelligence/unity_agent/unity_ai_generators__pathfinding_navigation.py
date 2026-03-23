"""
Unity AI System Intelligence - Pathfinding & Navigation Generator
Module #178

Generates pathfinding and navigation systems for AI movement.
"""


class PathfindingNavigationGenerator:
    """Generator for pathfinding and navigation systems"""
    
    def generate_ai_pathfinding(self) -> str:
        """
        Generate AI Pathfinding System
        
        Advanced pathfinding with dynamic obstacle avoidance
        """
        return '''using UnityEngine;
using UnityEngine.AI;
using System.Collections.Generic;

/// <summary>
/// AI Pathfinding - Advanced pathfinding with dynamic obstacles
/// Part of Module #178: Unity AI System Intelligence
/// </summary>
[RequireComponent(typeof(NavMeshAgent))]
public class AIPathfinding : MonoBehaviour
{
    [Header("Pathfinding Settings")]
    [SerializeField] private float pathUpdateInterval = 0.5f;
    [SerializeField] private float stuckCheckInterval = 2f;
    [SerializeField] private float stuckThreshold = 0.5f;
    
    [Header("Avoidance")]
    [SerializeField] private bool dynamicObstacleAvoidance = true;
    [SerializeField] private float avoidanceRadius = 3f;
    [SerializeField] private LayerMask obstacleLayer;
    
    [Header("Path Smoothing")]
    [SerializeField] private bool smoothPath = true;
    [SerializeField] private float cornerSmoothingDistance = 2f;
    
    [Header("Debug")]
    [SerializeField] private bool debugDraw = false;
    [SerializeField] private Color pathColor = Color.green;
    
    private NavMeshAgent navAgent;
    private NavMeshPath currentPath;
    private List<Vector3> pathCorners = new List<Vector3>();
    
    private float nextPathUpdate;
    private float nextStuckCheck;
    private Vector3 lastPosition;
    private Vector3 currentDestination;
    private bool hasDestination = false;
    
    private void Awake()
    {
        navAgent = GetComponent<NavMeshAgent>();
        currentPath = new NavMeshPath();
    }
    
    private void Update()
    {
        // Check if stuck
        if (Time.time >= nextStuckCheck)
        {
            CheckIfStuck();
            nextStuckCheck = Time.time + stuckCheckInterval;
        }
        
        // Update path if needed
        if (hasDestination && Time.time >= nextPathUpdate)
        {
            UpdatePath();
            nextPathUpdate = Time.time + pathUpdateInterval;
        }
        
        // Dynamic obstacle avoidance
        if (dynamicObstacleAvoidance && navAgent.velocity.magnitude > 0.1f)
        {
            AvoidDynamicObstacles();
        }
    }
    
    /// <summary>
    /// Set destination
    /// </summary>
    public bool SetDestination(Vector3 destination)
    {
        currentDestination = destination;
        hasDestination = true;
        
        // Calculate path
        if (NavMesh.CalculatePath(transform.position, destination, NavMesh.AllAreas, currentPath))
        {
            navAgent.SetPath(currentPath);
            
            if (smoothPath)
            {
                SmoothPath();
            }
            
            pathCorners.Clear();
            pathCorners.AddRange(currentPath.corners);
            
            return true;
        }
        
        return false;
    }
    
    /// <summary>
    /// Stop movement
    /// </summary>
    public void Stop()
    {
        hasDestination = false;
        navAgent.ResetPath();
        pathCorners.Clear();
    }
    
    /// <summary>
    /// Update path to current destination
    /// </summary>
    private void UpdatePath()
    {
        if (!hasDestination) return;
        
        SetDestination(currentDestination);
    }
    
    /// <summary>
    /// Check if AI is stuck
    /// </summary>
    private void CheckIfStuck()
    {
        if (!hasDestination || !navAgent.hasPath) return;
        
        float distanceMoved = Vector3.Distance(transform.position, lastPosition);
        
        if (distanceMoved < stuckThreshold && navAgent.velocity.magnitude > 0.1f)
        {
            // Try to unstuck
            AttemptUnstuck();
        }
        
        lastPosition = transform.position;
    }
    
    /// <summary>
    /// Attempt to get unstuck
    /// </summary>
    private void AttemptUnstuck()
    {
        // Find random nearby point on navmesh
        Vector3 randomOffset = Random.insideUnitSphere * 5f;
        randomOffset.y = 0f;
        
        NavMeshHit hit;
        if (NavMesh.SamplePosition(transform.position + randomOffset, out hit, 5f, NavMesh.AllAreas))
        {
            // Move to nearby point first
            navAgent.SetDestination(hit.position);
            
            // Queue original destination
            Invoke("ReturnToOriginalDestination", 1f);
        }
    }
    
    private void ReturnToOriginalDestination()
    {
        if (hasDestination)
        {
            SetDestination(currentDestination);
        }
    }
    
    /// <summary>
    /// Avoid dynamic obstacles
    /// </summary>
    private void AvoidDynamicObstacles()
    {
        Collider[] obstacles = Physics.OverlapSphere(transform.position, avoidanceRadius, obstacleLayer);
        
        Vector3 avoidanceDirection = Vector3.zero;
        
        foreach (var obstacle in obstacles)
        {
            if (obstacle.gameObject == gameObject) continue;
            
            Vector3 directionAway = (transform.position - obstacle.transform.position).normalized;
            float distance = Vector3.Distance(transform.position, obstacle.transform.position);
            float weight = 1f - (distance / avoidanceRadius);
            
            avoidanceDirection += directionAway * weight;
        }
        
        if (avoidanceDirection != Vector3.zero)
        {
            // Apply avoidance force
            Vector3 targetVelocity = navAgent.velocity.normalized + avoidanceDirection.normalized * 0.5f;
            navAgent.velocity = targetVelocity.normalized * navAgent.speed;
        }
    }
    
    /// <summary>
    /// Smooth path corners
    /// </summary>
    private void SmoothPath()
    {
        if (currentPath.corners.Length < 3) return;
        
        List<Vector3> smoothedCorners = new List<Vector3>();
        smoothedCorners.Add(currentPath.corners[0]);
        
        for (int i = 1; i < currentPath.corners.Length - 1; i++)
        {
            Vector3 prevCorner = currentPath.corners[i - 1];
            Vector3 corner = currentPath.corners[i];
            Vector3 nextCorner = currentPath.corners[i + 1];
            
            // Calculate smoothed position
            Vector3 toPrev = (prevCorner - corner).normalized;
            Vector3 toNext = (nextCorner - corner).normalized;
            Vector3 smoothedPos = corner + (toPrev + toNext) * cornerSmoothingDistance;
            
            smoothedCorners.Add(smoothedPos);
        }
        
        smoothedCorners.Add(currentPath.corners[currentPath.corners.Length - 1]);
    }
    
    /// <summary>
    /// Check if path is complete
    /// </summary>
    public bool IsPathComplete()
    {
        return !navAgent.pathPending && navAgent.remainingDistance <= navAgent.stoppingDistance;
    }
    
    /// <summary>
    /// Check if has valid path
    /// </summary>
    public bool HasPath()
    {
        return navAgent.hasPath;
    }
    
    /// <summary>
    /// Get remaining distance
    /// </summary>
    public float GetRemainingDistance()
    {
        return navAgent.remainingDistance;
    }
    
    /// <summary>
    /// Get path corners
    /// </summary>
    public List<Vector3> GetPathCorners()
    {
        return new List<Vector3>(pathCorners);
    }
    
    private void OnDrawGizmos()
    {
        if (!debugDraw || pathCorners.Count < 2) return;
        
        Gizmos.color = pathColor;
        
        for (int i = 0; i < pathCorners.Count - 1; i++)
        {
            Gizmos.DrawLine(pathCorners[i], pathCorners[i + 1]);
            Gizmos.DrawWireSphere(pathCorners[i], 0.3f);
        }
        
        Gizmos.DrawWireSphere(pathCorners[pathCorners.Count - 1], 0.3f);
        
        // Draw avoidance radius
        if (dynamicObstacleAvoidance)
        {
            Gizmos.color = Color.yellow;
            Gizmos.DrawWireSphere(transform.position, avoidanceRadius);
        }
    }
}
'''
    
    def generate_waypoint_patrol(self) -> str:
        """
        Generate Waypoint Patrol System
        
        Patrol system with waypoints and custom behaviors
        """
        return '''using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Waypoint Patrol - Patrol system with waypoints
/// Part of Module #178: Unity AI System Intelligence
/// </summary>
public class WaypointPatrol : MonoBehaviour
{
    [Header("Patrol Settings")]
    [SerializeField] private List<Transform> waypoints = new List<Transform>();
    [SerializeField] private PatrolMode patrolMode = PatrolMode.Loop;
    [SerializeField] private float waypointReachDistance = 1f;
    
    [Header("Wait Settings")]
    [SerializeField] private bool waitAtWaypoints = true;
    [SerializeField] private float minWaitTime = 1f;
    [SerializeField] private float maxWaitTime = 3f;
    
    [Header("Behavior")]
    [SerializeField] private bool randomizeWaypoints = false;
    [SerializeField] private bool lookAroundAtWaypoints = true;
    [SerializeField] private float lookAroundDuration = 2f;
    
    [Header("Debug")]
    [SerializeField] private bool debugDraw = true;
    [SerializeField] private Color waypointColor = Color.cyan;
    
    private int currentWaypointIndex = 0;
    private bool isWaiting = false;
    private float waitTimer = 0f;
    private bool isReversing = false;
    
    private AIController aiController;
    private AIPathfinding pathfinding;
    
    public enum PatrolMode
    {
        Loop,
        PingPong,
        Random,
        Once
    }
    
    private void Awake()
    {
        aiController = GetComponent<AIController>();
        pathfinding = GetComponent<AIPathfinding>();
    }
    
    private void Start()
    {
        if (randomizeWaypoints && waypoints.Count > 0)
        {
            ShuffleWaypoints();
        }
        
        if (waypoints.Count > 0)
        {
            MoveToCurrentWaypoint();
        }
    }
    
    private void Update()
    {
        if (waypoints.Count == 0) return;
        
        // Handle waiting
        if (isWaiting)
        {
            waitTimer -= Time.deltaTime;
            
            if (lookAroundAtWaypoints)
            {
                LookAround();
            }
            
            if (waitTimer <= 0f)
            {
                isWaiting = false;
                AdvanceToNextWaypoint();
            }
            
            return;
        }
        
        // Check if reached waypoint
        if (HasReachedCurrentWaypoint())
        {
            OnWaypointReached();
        }
    }
    
    /// <summary>
    /// Check if reached current waypoint
    /// </summary>
    private bool HasReachedCurrentWaypoint()
    {
        if (currentWaypointIndex >= waypoints.Count) return false;
        
        float distance = Vector3.Distance(transform.position, waypoints[currentWaypointIndex].position);
        return distance <= waypointReachDistance;
    }
    
    /// <summary>
    /// Called when waypoint is reached
    /// </summary>
    private void OnWaypointReached()
    {
        if (waitAtWaypoints)
        {
            isWaiting = true;
            waitTimer = Random.Range(minWaitTime, maxWaitTime);
            
            if (aiController != null)
            {
                aiController.StopMoving();
            }
        }
        else
        {
            AdvanceToNextWaypoint();
        }
    }
    
    /// <summary>
    /// Move to next waypoint
    /// </summary>
    private void AdvanceToNextWaypoint()
    {
        switch (patrolMode)
        {
            case PatrolMode.Loop:
                currentWaypointIndex = (currentWaypointIndex + 1) % waypoints.Count;
                break;
                
            case PatrolMode.PingPong:
                if (isReversing)
                {
                    currentWaypointIndex--;
                    if (currentWaypointIndex <= 0)
                    {
                        currentWaypointIndex = 0;
                        isReversing = false;
                    }
                }
                else
                {
                    currentWaypointIndex++;
                    if (currentWaypointIndex >= waypoints.Count - 1)
                    {
                        currentWaypointIndex = waypoints.Count - 1;
                        isReversing = true;
                    }
                }
                break;
                
            case PatrolMode.Random:
                int newIndex;
                do
                {
                    newIndex = Random.Range(0, waypoints.Count);
                } while (newIndex == currentWaypointIndex && waypoints.Count > 1);
                currentWaypointIndex = newIndex;
                break;
                
            case PatrolMode.Once:
                currentWaypointIndex++;
                if (currentWaypointIndex >= waypoints.Count)
                {
                    // Stop patrolling
                    enabled = false;
                    return;
                }
                break;
        }
        
        MoveToCurrentWaypoint();
    }
    
    /// <summary>
    /// Move to current waypoint
    /// </summary>
    private void MoveToCurrentWaypoint()
    {
        if (currentWaypointIndex >= waypoints.Count) return;
        
        Vector3 destination = waypoints[currentWaypointIndex].position;
        
        if (pathfinding != null)
        {
            pathfinding.SetDestination(destination);
        }
        else if (aiController != null)
        {
            aiController.MoveTo(destination);
        }
    }
    
    /// <summary>
    /// Look around randomly
    /// </summary>
    private void LookAround()
    {
        float lookTime = waitTimer / lookAroundDuration;
        if (lookTime % 1f < 0.1f)
        {
            Vector3 randomDirection = Random.insideUnitSphere;
            randomDirection.y = 0f;
            
            if (aiController != null && randomDirection != Vector3.zero)
            {
                aiController.FaceDirection(randomDirection);
            }
        }
    }
    
    /// <summary>
    /// Shuffle waypoints
    /// </summary>
    private void ShuffleWaypoints()
    {
        for (int i = waypoints.Count - 1; i > 0; i--)
        {
            int j = Random.Range(0, i + 1);
            Transform temp = waypoints[i];
            waypoints[i] = waypoints[j];
            waypoints[j] = temp;
        }
    }
    
    /// <summary>
    /// Add waypoint
    /// </summary>
    public void AddWaypoint(Transform waypoint)
    {
        if (!waypoints.Contains(waypoint))
        {
            waypoints.Add(waypoint);
        }
    }
    
    /// <summary>
    /// Remove waypoint
    /// </summary>
    public void RemoveWaypoint(Transform waypoint)
    {
        waypoints.Remove(waypoint);
    }
    
    /// <summary>
    /// Get current waypoint
    /// </summary>
    public Transform GetCurrentWaypoint()
    {
        return currentWaypointIndex < waypoints.Count ? waypoints[currentWaypointIndex] : null;
    }
    
    /// <summary>
    /// Reset patrol
    /// </summary>
    public void ResetPatrol()
    {
        currentWaypointIndex = 0;
        isWaiting = false;
        isReversing = false;
        MoveToCurrentWaypoint();
    }
    
    private void OnDrawGizmos()
    {
        if (!debugDraw || waypoints.Count == 0) return;
        
        Gizmos.color = waypointColor;
        
        // Draw waypoints
        for (int i = 0; i < waypoints.Count; i++)
        {
            if (waypoints[i] == null) continue;
            
            Gizmos.DrawWireSphere(waypoints[i].position, waypointReachDistance);
            
            // Draw path
            if (i < waypoints.Count - 1 && waypoints[i + 1] != null)
            {
                Gizmos.DrawLine(waypoints[i].position, waypoints[i + 1].position);
            }
        }
        
        // Draw loop connection
        if (patrolMode == PatrolMode.Loop && waypoints.Count > 1)
        {
            if (waypoints[0] != null && waypoints[waypoints.Count - 1] != null)
            {
                Gizmos.color = Color.yellow;
                Gizmos.DrawLine(waypoints[waypoints.Count - 1].position, waypoints[0].position);
            }
        }
    }
}
'''
    
    def generate_all_pathfinding_navigation_systems(self) -> dict:
        """Generate all pathfinding and navigation systems"""
        return {
            "AIPathfinding.cs": self.generate_ai_pathfinding(),
            "WaypointPatrol.cs": self.generate_waypoint_patrol(),
        }
