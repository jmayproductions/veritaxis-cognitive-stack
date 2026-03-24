"""
AI & Behavior Systems Generator for Unity

Generates advanced AI systems:
- FSM (Finite State Machine)
- Behavior Trees
- Navigation & pathfinding
- Flocking & steering behaviors
- Sensor systems
- AI perception
"""

from dataclasses import dataclass
from typing import List, Dict, Optional
from enum import Enum


class AISystemType(Enum):
    """AI system types"""
    FSM = "fsm"
    BEHAVIOR_TREE = "behavior_tree"
    PATHFINDING = "pathfinding"
    FLOCKING = "flocking"
    STEERING = "steering"
    SENSOR = "sensor"
    PERCEPTION = "perception"


@dataclass
class AIScript:
    """Generated AI script"""
    filename: str
    namespace: str
    class_name: str
    base_class: str
    code: str
    dependencies: List[str]


class AIBehaviorGenerator:
    """Generates Unity AI & behavior systems"""
    
    def __init__(self):
        pass
    
    def generate_fsm_system(self, project_name: str) -> AIScript:
        """Generate finite state machine system"""
        
        code = '''    public interface IState
    {
        void Enter();
        void Execute();
        void Exit();
    }
    
    public class StateMachine : MonoBehaviour
    {
        [Header("Debug")]
        [SerializeField] private bool showDebugInfo = true;
        
        private IState currentState;
        private Dictionary<string, IState> states = new Dictionary<string, IState>();
        private string currentStateName;
        
        private void Update()
        {
            currentState?.Execute();
        }
        
        public void AddState(string stateName, IState state)
        {
            if (!states.ContainsKey(stateName))
            {
                states.Add(stateName, state);
            }
        }
        
        public void ChangeState(string stateName)
        {
            if (!states.ContainsKey(stateName))
            {
                Debug.LogError($"State '{stateName}' not found!");
                return;
            }
            
            currentState?.Exit();
            
            currentState = states[stateName];
            currentStateName = stateName;
            
            currentState.Enter();
            
            if (showDebugInfo)
            {
                Debug.Log($"State changed to: {stateName}");
            }
        }
        
        public string GetCurrentStateName() => currentStateName;
        public IState GetCurrentState() => currentState;
    }
    
    // Example enemy AI states
    public class EnemyIdleState : IState
    {
        private Transform enemy;
        private StateMachine stateMachine;
        private float idleTimer = 0f;
        private float idleDuration = 2f;
        
        public EnemyIdleState(Transform enemy, StateMachine stateMachine)
        {
            this.enemy = enemy;
            this.stateMachine = stateMachine;
        }
        
        public void Enter()
        {
            idleTimer = 0f;
            Debug.Log("Enemy entering idle state");
        }
        
        public void Execute()
        {
            idleTimer += Time.deltaTime;
            
            // Look for player
            if (DetectPlayer())
            {
                stateMachine.ChangeState("Chase");
                return;
            }
            
            // Random movement after idle duration
            if (idleTimer >= idleDuration)
            {
                stateMachine.ChangeState("Patrol");
            }
        }
        
        public void Exit()
        {
        }
        
        private bool DetectPlayer()
        {
            GameObject player = GameObject.FindGameObjectWithTag("Player");
            if (player == null) return false;
            
            float distance = Vector3.Distance(enemy.position, player.transform.position);
            return distance < 10f;
        }
    }
    
    public class EnemyPatrolState : IState
    {
        private Transform enemy;
        private StateMachine stateMachine;
        private Vector3[] patrolPoints;
        private int currentPoint = 0;
        private float moveSpeed = 3f;
        
        public EnemyPatrolState(Transform enemy, StateMachine stateMachine, Vector3[] points)
        {
            this.enemy = enemy;
            this.stateMachine = stateMachine;
            this.patrolPoints = points;
        }
        
        public void Enter()
        {
            Debug.Log("Enemy entering patrol state");
        }
        
        public void Execute()
        {
            if (patrolPoints == null || patrolPoints.Length == 0) return;
            
            // Move to current patrol point
            Vector3 target = patrolPoints[currentPoint];
            enemy.position = Vector3.MoveTowards(enemy.position, target, moveSpeed * Time.deltaTime);
            
            // Look at target
            Vector3 direction = (target - enemy.position).normalized;
            if (direction != Vector3.zero)
            {
                enemy.rotation = Quaternion.LookRotation(direction);
            }
            
            // Check if reached point
            if (Vector3.Distance(enemy.position, target) < 0.5f)
            {
                currentPoint = (currentPoint + 1) % patrolPoints.Length;
            }
            
            // Check for player
            if (DetectPlayer())
            {
                stateMachine.ChangeState("Chase");
            }
        }
        
        public void Exit()
        {
        }
        
        private bool DetectPlayer()
        {
            GameObject player = GameObject.FindGameObjectWithTag("Player");
            if (player == null) return false;
            
            float distance = Vector3.Distance(enemy.position, player.transform.position);
            return distance < 10f;
        }
    }
    
    public class EnemyChaseState : IState
    {
        private Transform enemy;
        private StateMachine stateMachine;
        private Transform target;
        private float chaseSpeed = 5f;
        private float attackRange = 2f;
        
        public EnemyChaseState(Transform enemy, StateMachine stateMachine)
        {
            this.enemy = enemy;
            this.stateMachine = stateMachine;
        }
        
        public void Enter()
        {
            target = GameObject.FindGameObjectWithTag("Player")?.transform;
            Debug.Log("Enemy entering chase state");
        }
        
        public void Execute()
        {
            if (target == null)
            {
                stateMachine.ChangeState("Idle");
                return;
            }
            
            float distance = Vector3.Distance(enemy.position, target.position);
            
            // Lost player
            if (distance > 20f)
            {
                stateMachine.ChangeState("Patrol");
                return;
            }
            
            // In attack range
            if (distance < attackRange)
            {
                stateMachine.ChangeState("Attack");
                return;
            }
            
            // Chase player
            Vector3 direction = (target.position - enemy.position).normalized;
            enemy.position += direction * chaseSpeed * Time.deltaTime;
            enemy.rotation = Quaternion.LookRotation(direction);
        }
        
        public void Exit()
        {
        }
    }
    
    public class EnemyAttackState : IState
    {
        private Transform enemy;
        private StateMachine stateMachine;
        private Transform target;
        private float attackCooldown = 1f;
        private float cooldownTimer = 0f;
        
        public EnemyAttackState(Transform enemy, StateMachine stateMachine)
        {
            this.enemy = enemy;
            this.stateMachine = stateMachine;
        }
        
        public void Enter()
        {
            target = GameObject.FindGameObjectWithTag("Player")?.transform;
            cooldownTimer = 0f;
            Debug.Log("Enemy entering attack state");
        }
        
        public void Execute()
        {
            if (target == null)
            {
                stateMachine.ChangeState("Idle");
                return;
            }
            
            float distance = Vector3.Distance(enemy.position, target.position);
            
            // Out of range
            if (distance > 3f)
            {
                stateMachine.ChangeState("Chase");
                return;
            }
            
            // Look at target
            Vector3 direction = (target.position - enemy.position).normalized;
            enemy.rotation = Quaternion.LookRotation(direction);
            
            // Attack cooldown
            cooldownTimer += Time.deltaTime;
            if (cooldownTimer >= attackCooldown)
            {
                PerformAttack();
                cooldownTimer = 0f;
            }
        }
        
        public void Exit()
        {
        }
        
        private void PerformAttack()
        {
            Debug.Log("Enemy attacks!");
            // Implement attack logic (damage, animation, etc.)
        }
    }'''
        
        return AIScript(
            filename="StateMachine.cs",
            namespace=f"{project_name}.AI",
            class_name="StateMachine",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "System.Collections.Generic"
            ]
        )
    
    def generate_behavior_tree(self, project_name: str) -> AIScript:
        """Generate behavior tree system"""
        
        code = '''    public enum NodeStatus
    {
        Success,
        Failure,
        Running
    }
    
    public abstract class BehaviorNode
    {
        public abstract NodeStatus Evaluate();
    }
    
    // Composite nodes
    public class SequenceNode : BehaviorNode
    {
        private List<BehaviorNode> children = new List<BehaviorNode>();
        
        public SequenceNode(params BehaviorNode[] nodes)
        {
            children.AddRange(nodes);
        }
        
        public override NodeStatus Evaluate()
        {
            foreach (var child in children)
            {
                NodeStatus status = child.Evaluate();
                
                if (status == NodeStatus.Failure)
                    return NodeStatus.Failure;
                
                if (status == NodeStatus.Running)
                    return NodeStatus.Running;
            }
            
            return NodeStatus.Success;
        }
    }
    
    public class SelectorNode : BehaviorNode
    {
        private List<BehaviorNode> children = new List<BehaviorNode>();
        
        public SelectorNode(params BehaviorNode[] nodes)
        {
            children.AddRange(nodes);
        }
        
        public override NodeStatus Evaluate()
        {
            foreach (var child in children)
            {
                NodeStatus status = child.Evaluate();
                
                if (status == NodeStatus.Success)
                    return NodeStatus.Success;
                
                if (status == NodeStatus.Running)
                    return NodeStatus.Running;
            }
            
            return NodeStatus.Failure;
        }
    }
    
    public class InverterNode : BehaviorNode
    {
        private BehaviorNode child;
        
        public InverterNode(BehaviorNode child)
        {
            this.child = child;
        }
        
        public override NodeStatus Evaluate()
        {
            NodeStatus status = child.Evaluate();
            
            if (status == NodeStatus.Success)
                return NodeStatus.Failure;
            
            if (status == NodeStatus.Failure)
                return NodeStatus.Success;
            
            return NodeStatus.Running;
        }
    }
    
    // Decorator nodes
    public class RepeatNode : BehaviorNode
    {
        private BehaviorNode child;
        private int repeatCount;
        private int currentCount = 0;
        
        public RepeatNode(BehaviorNode child, int count)
        {
            this.child = child;
            this.repeatCount = count;
        }
        
        public override NodeStatus Evaluate()
        {
            while (currentCount < repeatCount)
            {
                NodeStatus status = child.Evaluate();
                
                if (status == NodeStatus.Running)
                    return NodeStatus.Running;
                
                if (status == NodeStatus.Failure)
                    return NodeStatus.Failure;
                
                currentCount++;
            }
            
            currentCount = 0;
            return NodeStatus.Success;
        }
    }
    
    // Leaf nodes (conditions & actions)
    public class ConditionNode : BehaviorNode
    {
        private System.Func<bool> condition;
        
        public ConditionNode(System.Func<bool> condition)
        {
            this.condition = condition;
        }
        
        public override NodeStatus Evaluate()
        {
            return condition() ? NodeStatus.Success : NodeStatus.Failure;
        }
    }
    
    public class ActionNode : BehaviorNode
    {
        private System.Func<NodeStatus> action;
        
        public ActionNode(System.Func<NodeStatus> action)
        {
            this.action = action;
        }
        
        public override NodeStatus Evaluate()
        {
            return action();
        }
    }
    
    // Behavior tree executor
    public class BehaviorTree : MonoBehaviour
    {
        [Header("Debug")]
        [SerializeField] private bool showDebugInfo = true;
        
        private BehaviorNode rootNode;
        
        private void Update()
        {
            if (rootNode != null)
            {
                NodeStatus status = rootNode.Evaluate();
                
                if (showDebugInfo)
                {
                    Debug.Log($"Tree status: {status}");
                }
            }
        }
        
        public void SetRootNode(BehaviorNode node)
        {
            rootNode = node;
        }
        
        // Example: Create enemy AI behavior tree
        public static BehaviorNode CreateEnemyAI(Transform enemy, Transform player)
        {
            return new SelectorNode(
                // Try to attack if close
                new SequenceNode(
                    new ConditionNode(() => Vector3.Distance(enemy.position, player.position) < 2f),
                    new ActionNode(() =>
                    {
                        Debug.Log("Attacking player!");
                        return NodeStatus.Success;
                    })
                ),
                // Chase if in range
                new SequenceNode(
                    new ConditionNode(() => Vector3.Distance(enemy.position, player.position) < 10f),
                    new ActionNode(() =>
                    {
                        Vector3 direction = (player.position - enemy.position).normalized;
                        enemy.position += direction * 5f * Time.deltaTime;
                        return NodeStatus.Running;
                    })
                ),
                // Otherwise patrol
                new ActionNode(() =>
                {
                    Debug.Log("Patrolling...");
                    return NodeStatus.Success;
                })
            );
        }
    }'''
        
        return AIScript(
            filename="BehaviorTree.cs",
            namespace=f"{project_name}.AI",
            class_name="BehaviorTree",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "System",
                "System.Collections.Generic"
            ]
        )
    
    def generate_pathfinding_system(self, project_name: str) -> AIScript:
        """Generate A* pathfinding system"""
        
        code = '''    public class PathNode
    {
        public Vector3 position;
        public int gridX;
        public int gridY;
        public bool walkable;
        
        public float gCost;  // Distance from start
        public float hCost;  // Distance to target
        public float fCost => gCost + hCost;
        
        public PathNode parent;
        
        public PathNode(Vector3 position, int x, int y, bool walkable)
        {
            this.position = position;
            this.gridX = x;
            this.gridY = y;
            this.walkable = walkable;
        }
    }
    
    public class Pathfinding : MonoBehaviour
    {
        [Header("Grid Settings")]
        [SerializeField] private Vector2 gridSize = new Vector2(50, 50);
        [SerializeField] private float nodeRadius = 0.5f;
        [SerializeField] private LayerMask unwalkableMask;
        
        [Header("Debug")]
        [SerializeField] private bool showGrid = true;
        [SerializeField] private bool showPath = true;
        
        private PathNode[,] grid;
        private float nodeDiameter;
        private int gridSizeX, gridSizeY;
        
        private void Start()
        {
            nodeDiameter = nodeRadius * 2;
            gridSizeX = Mathf.RoundToInt(gridSize.x / nodeDiameter);
            gridSizeY = Mathf.RoundToInt(gridSize.y / nodeDiameter);
            
            CreateGrid();
        }
        
        private void CreateGrid()
        {
            grid = new PathNode[gridSizeX, gridSizeY];
            
            Vector3 worldBottomLeft = transform.position - Vector3.right * gridSize.x / 2 - Vector3.forward * gridSize.y / 2;
            
            for (int x = 0; x < gridSizeX; x++)
            {
                for (int y = 0; y < gridSizeY; y++)
                {
                    Vector3 worldPoint = worldBottomLeft + Vector3.right * (x * nodeDiameter + nodeRadius) +
                                        Vector3.forward * (y * nodeDiameter + nodeRadius);
                    
                    bool walkable = !Physics.CheckSphere(worldPoint, nodeRadius, unwalkableMask);
                    
                    grid[x, y] = new PathNode(worldPoint, x, y, walkable);
                }
            }
        }
        
        public List<Vector3> FindPath(Vector3 startPos, Vector3 targetPos)
        {
            PathNode startNode = GetNodeFromWorldPoint(startPos);
            PathNode targetNode = GetNodeFromWorldPoint(targetPos);
            
            if (startNode == null || targetNode == null || !targetNode.walkable)
            {
                return new List<Vector3>();
            }
            
            List<PathNode> openSet = new List<PathNode>();
            HashSet<PathNode> closedSet = new HashSet<PathNode>();
            
            openSet.Add(startNode);
            
            while (openSet.Count > 0)
            {
                PathNode currentNode = openSet[0];
                
                // Find node with lowest fCost
                for (int i = 1; i < openSet.Count; i++)
                {
                    if (openSet[i].fCost < currentNode.fCost ||
                        (openSet[i].fCost == currentNode.fCost && openSet[i].hCost < currentNode.hCost))
                    {
                        currentNode = openSet[i];
                    }
                }
                
                openSet.Remove(currentNode);
                closedSet.Add(currentNode);
                
                // Path found
                if (currentNode == targetNode)
                {
                    return RetracePath(startNode, targetNode);
                }
                
                // Check neighbors
                foreach (PathNode neighbor in GetNeighbors(currentNode))
                {
                    if (!neighbor.walkable || closedSet.Contains(neighbor))
                        continue;
                    
                    float newMovementCostToNeighbor = currentNode.gCost + GetDistance(currentNode, neighbor);
                    
                    if (newMovementCostToNeighbor < neighbor.gCost || !openSet.Contains(neighbor))
                    {
                        neighbor.gCost = newMovementCostToNeighbor;
                        neighbor.hCost = GetDistance(neighbor, targetNode);
                        neighbor.parent = currentNode;
                        
                        if (!openSet.Contains(neighbor))
                        {
                            openSet.Add(neighbor);
                        }
                    }
                }
            }
            
            return new List<Vector3>();  // No path found
        }
        
        private List<Vector3> RetracePath(PathNode startNode, PathNode endNode)
        {
            List<PathNode> path = new List<PathNode>();
            PathNode currentNode = endNode;
            
            while (currentNode != startNode)
            {
                path.Add(currentNode);
                currentNode = currentNode.parent;
            }
            
            path.Reverse();
            
            List<Vector3> waypoints = new List<Vector3>();
            foreach (var node in path)
            {
                waypoints.Add(node.position);
            }
            
            return waypoints;
        }
        
        private PathNode GetNodeFromWorldPoint(Vector3 worldPosition)
        {
            Vector3 localPos = worldPosition - (transform.position - Vector3.right * gridSize.x / 2 - Vector3.forward * gridSize.y / 2);
            
            int x = Mathf.RoundToInt(localPos.x / nodeDiameter - 0.5f);
            int y = Mathf.RoundToInt(localPos.z / nodeDiameter - 0.5f);
            
            if (x >= 0 && x < gridSizeX && y >= 0 && y < gridSizeY)
            {
                return grid[x, y];
            }
            
            return null;
        }
        
        private List<PathNode> GetNeighbors(PathNode node)
        {
            List<PathNode> neighbors = new List<PathNode>();
            
            for (int x = -1; x <= 1; x++)
            {
                for (int y = -1; y <= 1; y++)
                {
                    if (x == 0 && y == 0) continue;
                    
                    int checkX = node.gridX + x;
                    int checkY = node.gridY + y;
                    
                    if (checkX >= 0 && checkX < gridSizeX && checkY >= 0 && checkY < gridSizeY)
                    {
                        neighbors.Add(grid[checkX, checkY]);
                    }
                }
            }
            
            return neighbors;
        }
        
        private float GetDistance(PathNode nodeA, PathNode nodeB)
        {
            int dstX = Mathf.Abs(nodeA.gridX - nodeB.gridX);
            int dstY = Mathf.Abs(nodeA.gridY - nodeB.gridY);
            
            if (dstX > dstY)
                return 14 * dstY + 10 * (dstX - dstY);
            
            return 14 * dstX + 10 * (dstY - dstX);
        }
        
        private void OnDrawGizmos()
        {
            if (grid == null || !showGrid) return;
            
            foreach (PathNode node in grid)
            {
                Gizmos.color = node.walkable ? Color.white : Color.red;
                Gizmos.DrawCube(node.position, Vector3.one * (nodeDiameter - 0.1f));
            }
        }
    }'''
        
        return AIScript(
            filename="Pathfinding.cs",
            namespace=f"{project_name}.AI",
            class_name="Pathfinding",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "System.Collections.Generic"
            ]
        )
    
    def generate_flocking_system(self, project_name: str) -> AIScript:
        """Generate flocking/boids behavior"""
        
        code = '''    public class FlockingAgent : MonoBehaviour
    {
        [Header("Flocking Settings")]
        [SerializeField] private float maxSpeed = 5f;
        [SerializeField] private float maxForce = 0.5f;
        
        [Header("Weights")]
        [SerializeField] private float separationWeight = 1.5f;
        [SerializeField] private float alignmentWeight = 1.0f;
        [SerializeField] private float cohesionWeight = 1.0f;
        
        [Header("Distances")]
        [SerializeField] private float perceptionRadius = 5f;
        [SerializeField] private float separationRadius = 2f;
        
        private Vector3 velocity;
        private FlockingManager manager;
        
        public void Initialize(FlockingManager manager)
        {
            this.manager = manager;
            velocity = Random.insideUnitSphere * maxSpeed;
        }
        
        private void Update()
        {
            if (manager == null) return;
            
            List<FlockingAgent> neighbors = GetNeighbors();
            
            Vector3 separation = Separate(neighbors) * separationWeight;
            Vector3 alignment = Align(neighbors) * alignmentWeight;
            Vector3 cohesion = Cohere(neighbors) * cohesionWeight;
            
            Vector3 acceleration = separation + alignment + cohesion;
            
            velocity += acceleration * Time.deltaTime;
            velocity = Vector3.ClampMagnitude(velocity, maxSpeed);
            
            transform.position += velocity * Time.deltaTime;
            
            if (velocity != Vector3.zero)
            {
                transform.rotation = Quaternion.LookRotation(velocity);
            }
            
            WrapAround();
        }
        
        private List<FlockingAgent> GetNeighbors()
        {
            List<FlockingAgent> neighbors = new List<FlockingAgent>();
            
            foreach (var agent in manager.GetAllAgents())
            {
                if (agent == this) continue;
                
                float distance = Vector3.Distance(transform.position, agent.transform.position);
                
                if (distance < perceptionRadius)
                {
                    neighbors.Add(agent);
                }
            }
            
            return neighbors;
        }
        
        private Vector3 Separate(List<FlockingAgent> neighbors)
        {
            Vector3 steer = Vector3.zero;
            int count = 0;
            
            foreach (var neighbor in neighbors)
            {
                float distance = Vector3.Distance(transform.position, neighbor.transform.position);
                
                if (distance < separationRadius)
                {
                    Vector3 diff = transform.position - neighbor.transform.position;
                    diff.Normalize();
                    diff /= distance;  // Weight by distance
                    steer += diff;
                    count++;
                }
            }
            
            if (count > 0)
            {
                steer /= count;
            }
            
            if (steer.magnitude > 0)
            {
                steer = steer.normalized * maxSpeed;
                steer -= velocity;
                steer = Vector3.ClampMagnitude(steer, maxForce);
            }
            
            return steer;
        }
        
        private Vector3 Align(List<FlockingAgent> neighbors)
        {
            Vector3 sum = Vector3.zero;
            int count = 0;
            
            foreach (var neighbor in neighbors)
            {
                sum += neighbor.velocity;
                count++;
            }
            
            if (count > 0)
            {
                sum /= count;
                sum = sum.normalized * maxSpeed;
                
                Vector3 steer = sum - velocity;
                steer = Vector3.ClampMagnitude(steer, maxForce);
                return steer;
            }
            
            return Vector3.zero;
        }
        
        private Vector3 Cohere(List<FlockingAgent> neighbors)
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
                return Seek(sum);
            }
            
            return Vector3.zero;
        }
        
        private Vector3 Seek(Vector3 target)
        {
            Vector3 desired = target - transform.position;
            desired = desired.normalized * maxSpeed;
            
            Vector3 steer = desired - velocity;
            steer = Vector3.ClampMagnitude(steer, maxForce);
            
            return steer;
        }
        
        private void WrapAround()
        {
            Vector3 pos = transform.position;
            Vector3 bounds = manager.GetBounds();
            
            if (pos.x > bounds.x) pos.x = -bounds.x;
            if (pos.x < -bounds.x) pos.x = bounds.x;
            if (pos.y > bounds.y) pos.y = -bounds.y;
            if (pos.y < -bounds.y) pos.y = bounds.y;
            if (pos.z > bounds.z) pos.z = -bounds.z;
            if (pos.z < -bounds.z) pos.z = bounds.z;
            
            transform.position = pos;
        }
    }
    
    public class FlockingManager : MonoBehaviour
    {
        [Header("Flock Settings")]
        [SerializeField] private GameObject agentPrefab;
        [SerializeField] private int agentCount = 50;
        [SerializeField] private Vector3 spawnBounds = new Vector3(20, 20, 20);
        
        private List<FlockingAgent> agents = new List<FlockingAgent>();
        
        private void Start()
        {
            SpawnAgents();
        }
        
        private void SpawnAgents()
        {
            for (int i = 0; i < agentCount; i++)
            {
                Vector3 randomPos = new Vector3(
                    Random.Range(-spawnBounds.x, spawnBounds.x),
                    Random.Range(-spawnBounds.y, spawnBounds.y),
                    Random.Range(-spawnBounds.z, spawnBounds.z)
                );
                
                GameObject obj = Instantiate(agentPrefab, randomPos, Quaternion.identity, transform);
                FlockingAgent agent = obj.GetComponent<FlockingAgent>();
                
                if (agent == null)
                {
                    agent = obj.AddComponent<FlockingAgent>();
                }
                
                agent.Initialize(this);
                agents.Add(agent);
            }
        }
        
        public List<FlockingAgent> GetAllAgents() => agents;
        public Vector3 GetBounds() => spawnBounds;
    }'''
        
        return AIScript(
            filename="FlockingSystem.cs",
            namespace=f"{project_name}.AI",
            class_name="FlockingAgent",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "System.Collections.Generic"
            ]
        )
