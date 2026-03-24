"""
Unity AI & Pathfinding Intelligence - Pathfinding Systems
Module #167

Generates Unity C# code for pathfinding and navigation:
- A* pathfinding
- NavMesh integration
- Grid-based pathfinding
- Dynamic obstacle avoidance
"""


class PathfindingSystemsGenerator:
    """Generate Unity C# code for pathfinding systems"""
    
    def __init__(self):
        self.namespace = "Game.AI"
    
    def generate_astar_pathfinding(self) -> str:
        """
        Generate A* pathfinding implementation
        
        Features:
        - A* algorithm
        - Grid-based pathfinding
        - Path smoothing
        - Dynamic replanning
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

namespace Game.AI
{
    /// <summary>
    /// A* pathfinding implementation
    /// </summary>
    public class AStarPathfinder
    {
        public class Node
        {
            public Vector3 Position;
            public int GridX, GridY;
            public bool Walkable;
            public float GCost, HCost;
            public Node Parent;
            
            public float FCost => GCost + HCost;
            
            public Node(Vector3 position, int gridX, int gridY, bool walkable)
            {
                Position = position;
                GridX = gridX;
                GridY = gridY;
                Walkable = walkable;
            }
        }
        
        private Node[,] grid;
        private int gridSizeX, gridSizeY;
        private float nodeSize;
        private Vector3 gridWorldPosition;
        private LayerMask unwalkableMask;
        
        public AStarPathfinder(Vector3 worldPosition, Vector2 gridWorldSize, float nodeSize, LayerMask unwalkableMask)
        {
            this.gridWorldPosition = worldPosition;
            this.nodeSize = nodeSize;
            this.unwalkableMask = unwalkableMask;
            
            gridSizeX = Mathf.RoundToInt(gridWorldSize.x / nodeSize);
            gridSizeY = Mathf.RoundToInt(gridWorldSize.y / nodeSize);
            
            CreateGrid();
        }
        
        private void CreateGrid()
        {
            grid = new Node[gridSizeX, gridSizeY];
            Vector3 worldBottomLeft = gridWorldPosition - Vector3.right * (gridSizeX * nodeSize) / 2 
                                                         - Vector3.forward * (gridSizeY * nodeSize) / 2;
            
            for (int x = 0; x < gridSizeX; x++)
            {
                for (int y = 0; y < gridSizeY; y++)
                {
                    Vector3 worldPoint = worldBottomLeft + Vector3.right * (x * nodeSize + nodeSize / 2) 
                                                          + Vector3.forward * (y * nodeSize + nodeSize / 2);
                    
                    bool walkable = !Physics.CheckSphere(worldPoint, nodeSize / 2, unwalkableMask);
                    grid[x, y] = new Node(worldPoint, x, y, walkable);
                }
            }
        }
        
        /// <summary>
        /// Find path from start to target
        /// </summary>
        public List<Vector3> FindPath(Vector3 startPos, Vector3 targetPos)
        {
            Node startNode = NodeFromWorldPoint(startPos);
            Node targetNode = NodeFromWorldPoint(targetPos);
            
            if (startNode == null || targetNode == null || !targetNode.Walkable)
                return null;
            
            List<Node> openSet = new List<Node>();
            HashSet<Node> closedSet = new HashSet<Node>();
            openSet.Add(startNode);
            
            while (openSet.Count > 0)
            {
                Node currentNode = openSet[0];
                for (int i = 1; i < openSet.Count; i++)
                {
                    if (openSet[i].FCost < currentNode.FCost || 
                        (openSet[i].FCost == currentNode.FCost && openSet[i].HCost < currentNode.HCost))
                    {
                        currentNode = openSet[i];
                    }
                }
                
                openSet.Remove(currentNode);
                closedSet.Add(currentNode);
                
                if (currentNode == targetNode)
                {
                    return RetracePath(startNode, targetNode);
                }
                
                foreach (Node neighbor in GetNeighbors(currentNode))
                {
                    if (!neighbor.Walkable || closedSet.Contains(neighbor))
                        continue;
                    
                    float newMovementCostToNeighbor = currentNode.GCost + GetDistance(currentNode, neighbor);
                    if (newMovementCostToNeighbor < neighbor.GCost || !openSet.Contains(neighbor))
                    {
                        neighbor.GCost = newMovementCostToNeighbor;
                        neighbor.HCost = GetDistance(neighbor, targetNode);
                        neighbor.Parent = currentNode;
                        
                        if (!openSet.Contains(neighbor))
                            openSet.Add(neighbor);
                    }
                }
            }
            
            return null;
        }
        
        private List<Vector3> RetracePath(Node startNode, Node endNode)
        {
            List<Node> path = new List<Node>();
            Node currentNode = endNode;
            
            while (currentNode != startNode)
            {
                path.Add(currentNode);
                currentNode = currentNode.Parent;
            }
            
            path.Reverse();
            return path.Select(n => n.Position).ToList();
        }
        
        private List<Node> GetNeighbors(Node node)
        {
            List<Node> neighbors = new List<Node>();
            
            for (int x = -1; x <= 1; x++)
            {
                for (int y = -1; y <= 1; y++)
                {
                    if (x == 0 && y == 0)
                        continue;
                    
                    int checkX = node.GridX + x;
                    int checkY = node.GridY + y;
                    
                    if (checkX >= 0 && checkX < gridSizeX && checkY >= 0 && checkY < gridSizeY)
                    {
                        neighbors.Add(grid[checkX, checkY]);
                    }
                }
            }
            
            return neighbors;
        }
        
        private float GetDistance(Node nodeA, Node nodeB)
        {
            int dstX = Mathf.Abs(nodeA.GridX - nodeB.GridX);
            int dstY = Mathf.Abs(nodeA.GridY - nodeB.GridY);
            
            if (dstX > dstY)
                return 14 * dstY + 10 * (dstX - dstY);
            return 14 * dstX + 10 * (dstY - dstX);
        }
        
        private Node NodeFromWorldPoint(Vector3 worldPosition)
        {
            float percentX = (worldPosition.x - gridWorldPosition.x + (gridSizeX * nodeSize) / 2) / (gridSizeX * nodeSize);
            float percentY = (worldPosition.z - gridWorldPosition.z + (gridSizeY * nodeSize) / 2) / (gridSizeY * nodeSize);
            percentX = Mathf.Clamp01(percentX);
            percentY = Mathf.Clamp01(percentY);
            
            int x = Mathf.RoundToInt((gridSizeX - 1) * percentX);
            int y = Mathf.RoundToInt((gridSizeY - 1) * percentY);
            
            if (x >= 0 && x < gridSizeX && y >= 0 && y < gridSizeY)
                return grid[x, y];
            
            return null;
        }
        
        /// <summary>
        /// Smooth the path
        /// </summary>
        public List<Vector3> SmoothPath(List<Vector3> path)
        {
            if (path == null || path.Count <= 2)
                return path;
            
            List<Vector3> smoothedPath = new List<Vector3> { path[0] };
            int currentIndex = 0;
            
            while (currentIndex < path.Count - 1)
            {
                for (int i = path.Count - 1; i > currentIndex; i--)
                {
                    if (HasLineOfSight(path[currentIndex], path[i]))
                    {
                        smoothedPath.Add(path[i]);
                        currentIndex = i;
                        break;
                    }
                }
                
                if (currentIndex == smoothedPath.Count - 1)
                    currentIndex++;
            }
            
            return smoothedPath;
        }
        
        private bool HasLineOfSight(Vector3 from, Vector3 to)
        {
            Vector3 direction = to - from;
            float distance = direction.magnitude;
            
            return !Physics.Raycast(from, direction.normalized, distance, unwalkableMask);
        }
        
        /// <summary>
        /// Update grid dynamically
        /// </summary>
        public void UpdateGrid()
        {
            CreateGrid();
        }
    }
}'''
    
    def generate_navmesh_agent(self) -> str:
        """
        Generate NavMeshAgent wrapper for Unity NavMesh
        
        Features:
        - NavMesh path calculation
        - Agent movement
        - Obstacle avoidance
        - Area costs
        """
        
        return '''using UnityEngine;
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
}'''
    
    def generate_obstacle_avoidance(self) -> str:
        """
        Generate ObstacleAvoidance for dynamic obstacle avoidance
        
        Features:
        - Ray casting avoidance
        - Dynamic obstacle detection
        - Steering away from obstacles
        - Context steering
        """
        
        return '''using UnityEngine;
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
}'''
    
    def generate_all_pathfinding(self) -> dict:
        """Generate all pathfinding systems"""
        
        return {
            "AStarPathfinder.cs": self.generate_astar_pathfinding(),
            "SmartNavAgent.cs": self.generate_navmesh_agent(),
            "ObstacleAvoidance.cs": self.generate_obstacle_avoidance()
        }


if __name__ == "__main__":
    generator = PathfindingSystemsGenerator()
    
    print("Unity AI & Pathfinding Intelligence - Pathfinding Systems")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. AStarPathfinder - A* pathfinding with grid")
    print("  2. SmartNavAgent - Enhanced NavMesh agent")
    print("  3. ObstacleAvoidance - Dynamic obstacle avoidance")
    print("\n" + "=" * 60)
