"""
Unity AI & Pathfinding Intelligence - Steering & Formation Systems
Module #167

Generates Unity C# code for steering behaviors and formations:
- Steering behaviors (seek, flee, arrive, pursue, evade)
- Flocking (separation, alignment, cohesion)
- Formation movement
- Group coordination
"""


class SteeringFormationGenerator:
    """Generate Unity C# code for steering and formation systems"""
    
    def __init__(self):
        self.namespace = "Game.AI"
    
    def generate_steering_behaviors(self) -> str:
        """
        Generate SteeringBehaviors for movement
        
        Features:
        - Seek, flee, arrive
        - Pursue, evade
        - Wander
        - Combined behaviors
        """
        
        return '''using UnityEngine;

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
}'''
    
    def generate_flocking(self) -> str:
        """
        Generate Flocking for group behavior
        
        Features:
        - Separation (avoid crowding)
        - Alignment (steer with neighbors)
        - Cohesion (move towards center)
        - Combined flocking
        """
        
        return '''using UnityEngine;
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
}'''
    
    def generate_formation(self) -> str:
        """
        Generate Formation for group movement
        
        Features:
        - Formation patterns (line, column, wedge, circle)
        - Formation slots
        - Group movement
        - Formation rotation
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.AI
{
    /// <summary>
    /// Formation management for groups
    /// </summary>
    public class FormationManager : MonoBehaviour
    {
        [Header("Formation")]
        [SerializeField] private FormationType formationType = FormationType.Line;
        [SerializeField] private float spacing = 2f;
        [SerializeField] private Vector3 offset = Vector3.zero;
        
        private List<FormationSlot> slots = new List<FormationSlot>();
        private List<GameObject> members = new List<GameObject>();
        
        public Vector3 FormationCenter => transform.position + offset;
        public int MemberCount => members.Count;
        
        /// <summary>
        /// Add member to formation
        /// </summary>
        public void AddMember(GameObject member)
        {
            if (!members.Contains(member))
            {
                members.Add(member);
                UpdateFormation();
            }
        }
        
        /// <summary>
        /// Remove member from formation
        /// </summary>
        public void RemoveMember(GameObject member)
        {
            if (members.Remove(member))
            {
                UpdateFormation();
            }
        }
        
        /// <summary>
        /// Update formation pattern
        /// </summary>
        public void UpdateFormation()
        {
            slots.Clear();
            
            switch (formationType)
            {
                case FormationType.Line:
                    CreateLineFormation();
                    break;
                case FormationType.Column:
                    CreateColumnFormation();
                    break;
                case FormationType.Wedge:
                    CreateWedgeFormation();
                    break;
                case FormationType.Circle:
                    CreateCircleFormation();
                    break;
                case FormationType.Box:
                    CreateBoxFormation();
                    break;
            }
            
            AssignSlots();
        }
        
        private void CreateLineFormation()
        {
            int count = members.Count;
            float totalWidth = (count - 1) * spacing;
            float startX = -totalWidth / 2f;
            
            for (int i = 0; i < count; i++)
            {
                Vector3 localPos = new Vector3(startX + i * spacing, 0f, 0f);
                Vector3 worldPos = transform.TransformPoint(localPos + offset);
                slots.Add(new FormationSlot(worldPos, transform.forward));
            }
        }
        
        private void CreateColumnFormation()
        {
            for (int i = 0; i < members.Count; i++)
            {
                Vector3 localPos = new Vector3(0f, 0f, -i * spacing);
                Vector3 worldPos = transform.TransformPoint(localPos + offset);
                slots.Add(new FormationSlot(worldPos, transform.forward));
            }
        }
        
        private void CreateWedgeFormation()
        {
            int count = members.Count;
            int row = 0;
            int posInRow = 0;
            
            for (int i = 0; i < count; i++)
            {
                float x = (posInRow - row / 2f) * spacing;
                float z = -row * spacing;
                
                Vector3 localPos = new Vector3(x, 0f, z);
                Vector3 worldPos = transform.TransformPoint(localPos + offset);
                slots.Add(new FormationSlot(worldPos, transform.forward));
                
                posInRow++;
                if (posInRow > row)
                {
                    row++;
                    posInRow = 0;
                }
            }
        }
        
        private void CreateCircleFormation()
        {
            int count = members.Count;
            float angleStep = 360f / count;
            float radius = count * spacing / (2f * Mathf.PI);
            
            for (int i = 0; i < count; i++)
            {
                float angle = i * angleStep * Mathf.Deg2Rad;
                Vector3 localPos = new Vector3(
                    Mathf.Cos(angle) * radius,
                    0f,
                    Mathf.Sin(angle) * radius
                );
                Vector3 worldPos = transform.TransformPoint(localPos + offset);
                Vector3 forward = (FormationCenter - worldPos).normalized;
                slots.Add(new FormationSlot(worldPos, forward));
            }
        }
        
        private void CreateBoxFormation()
        {
            int count = members.Count;
            int sideLength = Mathf.CeilToInt(Mathf.Sqrt(count));
            
            for (int i = 0; i < count; i++)
            {
                int row = i / sideLength;
                int col = i % sideLength;
                
                Vector3 localPos = new Vector3(
                    (col - sideLength / 2f) * spacing,
                    0f,
                    (row - sideLength / 2f) * spacing
                );
                Vector3 worldPos = transform.TransformPoint(localPos + offset);
                slots.Add(new FormationSlot(worldPos, transform.forward));
            }
        }
        
        private void AssignSlots()
        {
            for (int i = 0; i < members.Count && i < slots.Count; i++)
            {
                FormationSlot slot = slots[i];
                GameObject member = members[i];
                
                slot.AssignedMember = member;
                
                // Notify member of its slot
                var mover = member.GetComponent<FormationMover>();
                if (mover != null)
                {
                    mover.SetTargetSlot(slot);
                }
            }
        }
        
        /// <summary>
        /// Set formation type
        /// </summary>
        public void SetFormationType(FormationType type)
        {
            if (formationType != type)
            {
                formationType = type;
                UpdateFormation();
            }
        }
        
        /// <summary>
        /// Get all formation slots
        /// </summary>
        public List<FormationSlot> GetSlots()
        {
            return new List<FormationSlot>(slots);
        }
        
        private void OnDrawGizmos()
        {
            if (slots == null || slots.Count == 0)
                return;
            
            // Draw formation center
            Gizmos.color = Color.yellow;
            Gizmos.DrawWireSphere(FormationCenter, 0.5f);
            
            // Draw slots
            Gizmos.color = Color.green;
            foreach (var slot in slots)
            {
                Gizmos.DrawWireSphere(slot.Position, 0.3f);
                Gizmos.DrawRay(slot.Position, slot.Forward);
            }
            
            // Draw connections
            Gizmos.color = Color.blue;
            foreach (var slot in slots)
            {
                if (slot.AssignedMember != null)
                {
                    Gizmos.DrawLine(slot.Position, slot.AssignedMember.transform.position);
                }
            }
        }
    }
    
    public enum FormationType
    {
        Line,
        Column,
        Wedge,
        Circle,
        Box
    }
    
    [System.Serializable]
    public class FormationSlot
    {
        public Vector3 Position;
        public Vector3 Forward;
        public GameObject AssignedMember;
        
        public FormationSlot(Vector3 position, Vector3 forward)
        {
            Position = position;
            Forward = forward;
        }
    }
    
    /// <summary>
    /// Component for moving to formation slot
    /// </summary>
    public class FormationMover : MonoBehaviour
    {
        [Header("Movement")]
        [SerializeField] private float moveSpeed = 5f;
        [SerializeField] private float arrivalDistance = 0.5f;
        
        private FormationSlot targetSlot;
        private SteeringBehaviors steering;
        
        public bool IsInFormation => targetSlot != null && 
            Vector3.Distance(transform.position, targetSlot.Position) < arrivalDistance;
        
        private void Awake()
        {
            steering = GetComponent<SteeringBehaviors>();
            if (steering == null)
                steering = gameObject.AddComponent<SteeringBehaviors>();
        }
        
        private void Update()
        {
            if (targetSlot != null)
            {
                Vector3 steer = steering.Arrive(targetSlot.Position);
                steering.ApplySteering(steer, Time.deltaTime);
                
                // Match formation facing
                if (IsInFormation)
                {
                    transform.forward = Vector3.Lerp(transform.forward, targetSlot.Forward, Time.deltaTime * 2f);
                }
            }
        }
        
        public void SetTargetSlot(FormationSlot slot)
        {
            targetSlot = slot;
        }
    }
}'''
    
    def generate_all_steering_formation(self) -> dict:
        """Generate all steering and formation systems"""
        
        return {
            "SteeringBehaviors.cs": self.generate_steering_behaviors(),
            "FlockingAgent.cs": self.generate_flocking(),
            "FormationManager.cs": self.generate_formation()
        }


if __name__ == "__main__":
    generator = SteeringFormationGenerator()
    
    print("Unity AI & Pathfinding Intelligence - Steering & Formation")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. SteeringBehaviors - Seek, flee, arrive, pursue, evade, wander")
    print("  2. FlockingAgent - Separation, alignment, cohesion")
    print("  3. FormationManager - Formation patterns and group movement")
    print("\n" + "=" * 60)
