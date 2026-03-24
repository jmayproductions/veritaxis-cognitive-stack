"""
Unity AI & Pathfinding Intelligence - Perception & Decision Systems
Module #167

Generates Unity C# code for AI perception and decision making:
- Sensor system (sight, hearing, touch)
- Target selection
- Utility AI
- Goal-oriented action planning (GOAP)
"""


class PerceptionDecisionGenerator:
    """Generate Unity C# code for perception and decision systems"""
    
    def __init__(self):
        self.namespace = "Game.AI"
    
    def generate_sensor_system(self) -> str:
        """
        Generate SensorSystem for AI perception
        
        Features:
        - Sight sensor (raycast, FOV)
        - Hearing sensor (sound detection)
        - Touch sensor (collision)
        - Memory system
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

namespace Game.AI
{
    /// <summary>
    /// Perception sensor for AI agents
    /// </summary>
    public class SensorSystem : MonoBehaviour
    {
        [Header("Sight")]
        [SerializeField] private float sightRange = 15f;
        [SerializeField] private float sightAngle = 90f;
        [SerializeField] private LayerMask sightMask;
        [SerializeField] private LayerMask obstacleMask;
        
        [Header("Hearing")]
        [SerializeField] private float hearingRange = 20f;
        
        [Header("Touch")]
        [SerializeField] private float touchRange = 2f;
        
        [Header("Memory")]
        [SerializeField] private float memoryDuration = 5f;
        [SerializeField] private int maxMemoryEntries = 20;
        
        private List<PerceptedObject> visibleObjects = new List<PerceptedObject>();
        private List<PerceptedObject> heardObjects = new List<PerceptedObject>();
        private List<PerceptedObject> touchedObjects = new List<PerceptedObject>();
        private Dictionary<GameObject, MemoryEntry> memory = new Dictionary<GameObject, MemoryEntry>();
        
        public System.Action<GameObject> OnObjectDetected;
        public System.Action<GameObject> OnObjectLost;
        
        public IReadOnlyList<PerceptedObject> VisibleObjects => visibleObjects;
        public IReadOnlyList<PerceptedObject> HeardObjects => heardObjects;
        public IReadOnlyList<PerceptedObject> TouchedObjects => touchedObjects;
        
        private void Update()
        {
            UpdateSight();
            UpdateHearing();
            UpdateTouch();
            UpdateMemory();
        }
        
        private void UpdateSight()
        {
            visibleObjects.Clear();
            
            Collider[] colliders = Physics.OverlapSphere(transform.position, sightRange, sightMask);
            
            foreach (var collider in colliders)
            {
                if (collider.gameObject == gameObject)
                    continue;
                
                Vector3 directionToTarget = (collider.transform.position - transform.position).normalized;
                float angleToTarget = Vector3.Angle(transform.forward, directionToTarget);
                
                if (angleToTarget < sightAngle / 2f)
                {
                    float distanceToTarget = Vector3.Distance(transform.position, collider.transform.position);
                    
                    if (!Physics.Raycast(transform.position, directionToTarget, distanceToTarget, obstacleMask))
                    {
                        PerceptedObject percept = new PerceptedObject
                        {
                            GameObject = collider.gameObject,
                            Position = collider.transform.position,
                            Distance = distanceToTarget,
                            Direction = directionToTarget,
                            PerceptionType = PerceptionType.Sight
                        };
                        
                        visibleObjects.Add(percept);
                        AddToMemory(percept);
                        
                        OnObjectDetected?.Invoke(collider.gameObject);
                    }
                }
            }
        }
        
        private void UpdateHearing()
        {
            heardObjects.Clear();
            
            // This would be integrated with a sound system
            // For now, just detect objects within hearing range
            Collider[] colliders = Physics.OverlapSphere(transform.position, hearingRange, sightMask);
            
            foreach (var collider in colliders)
            {
                if (collider.gameObject == gameObject)
                    continue;
                
                float distance = Vector3.Distance(transform.position, collider.transform.position);
                
                PerceptedObject percept = new PerceptedObject
                {
                    GameObject = collider.gameObject,
                    Position = collider.transform.position,
                    Distance = distance,
                    Direction = (collider.transform.position - transform.position).normalized,
                    PerceptionType = PerceptionType.Hearing
                };
                
                heardObjects.Add(percept);
                AddToMemory(percept);
            }
        }
        
        private void UpdateTouch()
        {
            touchedObjects.Clear();
            
            Collider[] colliders = Physics.OverlapSphere(transform.position, touchRange, sightMask);
            
            foreach (var collider in colliders)
            {
                if (collider.gameObject == gameObject)
                    continue;
                
                PerceptedObject percept = new PerceptedObject
                {
                    GameObject = collider.gameObject,
                    Position = collider.transform.position,
                    Distance = Vector3.Distance(transform.position, collider.transform.position),
                    Direction = (collider.transform.position - transform.position).normalized,
                    PerceptionType = PerceptionType.Touch
                };
                
                touchedObjects.Add(percept);
                AddToMemory(percept);
            }
        }
        
        private void AddToMemory(PerceptedObject percept)
        {
            if (!memory.ContainsKey(percept.GameObject))
            {
                memory[percept.GameObject] = new MemoryEntry
                {
                    Object = percept,
                    LastSeen = Time.time
                };
            }
            else
            {
                memory[percept.GameObject].Object = percept;
                memory[percept.GameObject].LastSeen = Time.time;
            }
        }
        
        private void UpdateMemory()
        {
            List<GameObject> toRemove = new List<GameObject>();
            
            foreach (var kvp in memory)
            {
                if (Time.time - kvp.Value.LastSeen > memoryDuration)
                {
                    toRemove.Add(kvp.Key);
                    OnObjectLost?.Invoke(kvp.Key);
                }
            }
            
            foreach (var obj in toRemove)
            {
                memory.Remove(obj);
            }
            
            // Limit memory size
            if (memory.Count > maxMemoryEntries)
            {
                var oldest = memory.OrderBy(kvp => kvp.Value.LastSeen).First();
                memory.Remove(oldest.Key);
            }
        }
        
        /// <summary>
        /// Get all remembered objects
        /// </summary>
        public List<PerceptedObject> GetMemory()
        {
            return memory.Values.Select(m => m.Object).ToList();
        }
        
        /// <summary>
        /// Check if object is remembered
        /// </summary>
        public bool IsRemembered(GameObject obj)
        {
            return memory.ContainsKey(obj);
        }
        
        /// <summary>
        /// Get last known position of object
        /// </summary>
        public Vector3 GetLastKnownPosition(GameObject obj)
        {
            if (memory.ContainsKey(obj))
                return memory[obj].Object.Position;
            return Vector3.zero;
        }
        
        /// <summary>
        /// Clear memory
        /// </summary>
        public void ClearMemory()
        {
            memory.Clear();
        }
        
        private void OnDrawGizmosSelected()
        {
            // Draw sight range
            Gizmos.color = Color.yellow;
            Gizmos.DrawWireSphere(transform.position, sightRange);
            
            // Draw sight cone
            Vector3 leftBoundary = Quaternion.Euler(0, -sightAngle / 2, 0) * transform.forward * sightRange;
            Vector3 rightBoundary = Quaternion.Euler(0, sightAngle / 2, 0) * transform.forward * sightRange;
            Gizmos.DrawLine(transform.position, transform.position + leftBoundary);
            Gizmos.DrawLine(transform.position, transform.position + rightBoundary);
            
            // Draw hearing range
            Gizmos.color = Color.blue;
            Gizmos.DrawWireSphere(transform.position, hearingRange);
            
            // Draw touch range
            Gizmos.color = Color.red;
            Gizmos.DrawWireSphere(transform.position, touchRange);
            
            // Draw visible objects
            Gizmos.color = Color.green;
            foreach (var obj in visibleObjects)
            {
                Gizmos.DrawLine(transform.position, obj.Position);
            }
        }
    }
    
    public enum PerceptionType
    {
        Sight,
        Hearing,
        Touch
    }
    
    [System.Serializable]
    public struct PerceptedObject
    {
        public GameObject GameObject;
        public Vector3 Position;
        public float Distance;
        public Vector3 Direction;
        public PerceptionType PerceptionType;
        
        public override string ToString()
        {
            return $"{GameObject.name} ({PerceptionType}) at {Distance:F1}m";
        }
    }
    
    public class MemoryEntry
    {
        public PerceptedObject Object;
        public float LastSeen;
    }
}'''
    
    def generate_utility_ai(self) -> str:
        """
        Generate UtilityAI for decision making
        
        Features:
        - Utility-based decision making
        - Action scoring
        - Considerations
        - Response curves
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

namespace Game.AI
{
    /// <summary>
    /// Utility-based AI for decision making
    /// </summary>
    public class UtilityAI
    {
        private List<UtilityAction> actions = new List<UtilityAction>();
        private AIContext context;
        
        public UtilityAI(AIContext context)
        {
            this.context = context;
        }
        
        /// <summary>
        /// Add action to consider
        /// </summary>
        public void AddAction(UtilityAction action)
        {
            actions.Add(action);
        }
        
        /// <summary>
        /// Select best action based on utility
        /// </summary>
        public UtilityAction SelectBestAction()
        {
            UtilityAction bestAction = null;
            float bestScore = float.MinValue;
            
            foreach (var action in actions)
            {
                float score = action.CalculateUtility(context);
                
                if (score > bestScore)
                {
                    bestScore = score;
                    bestAction = action;
                }
            }
            
            return bestAction;
        }
        
        /// <summary>
        /// Get all actions sorted by utility
        /// </summary>
        public List<(UtilityAction action, float score)> GetRankedActions()
        {
            var ranked = actions
                .Select(a => (action: a, score: a.CalculateUtility(context)))
                .OrderByDescending(x => x.score)
                .ToList();
            
            return ranked;
        }
    }
    
    /// <summary>
    /// Base class for utility actions
    /// </summary>
    public abstract class UtilityAction
    {
        public string Name { get; protected set; }
        protected List<UtilityConsideration> considerations = new List<UtilityConsideration>();
        
        public UtilityAction(string name)
        {
            Name = name;
        }
        
        /// <summary>
        /// Add consideration to action
        /// </summary>
        public void AddConsideration(UtilityConsideration consideration)
        {
            considerations.Add(consideration);
        }
        
        /// <summary>
        /// Calculate utility score
        /// </summary>
        public float CalculateUtility(AIContext context)
        {
            if (considerations.Count == 0)
                return 0f;
            
            float utility = 1f;
            
            foreach (var consideration in considerations)
            {
                float score = consideration.Evaluate(context);
                utility *= score;
            }
            
            // Apply compensation factor to prevent very low scores
            float compensationFactor = 1f - (1f / considerations.Count);
            float makeupValue = (1f - utility) * compensationFactor;
            utility += makeupValue * utility;
            
            return utility;
        }
        
        /// <summary>
        /// Execute the action
        /// </summary>
        public abstract void Execute(AIContext context);
    }
    
    /// <summary>
    /// Base class for utility considerations
    /// </summary>
    public abstract class UtilityConsideration
    {
        public string Name { get; protected set; }
        public ResponseCurve ResponseCurve { get; set; }
        
        public UtilityConsideration(string name)
        {
            Name = name;
            ResponseCurve = new LinearCurve();
        }
        
        /// <summary>
        /// Evaluate consideration
        /// </summary>
        public float Evaluate(AIContext context)
        {
            float value = GetValue(context);
            return ResponseCurve.Evaluate(value);
        }
        
        /// <summary>
        /// Get raw value (0-1)
        /// </summary>
        protected abstract float GetValue(AIContext context);
    }
    
    /// <summary>
    /// Response curve for mapping input to output
    /// </summary>
    public abstract class ResponseCurve
    {
        public abstract float Evaluate(float input);
    }
    
    public class LinearCurve : ResponseCurve
    {
        public override float Evaluate(float input)
        {
            return Mathf.Clamp01(input);
        }
    }
    
    public class InverseCurve : ResponseCurve
    {
        public override float Evaluate(float input)
        {
            return 1f - Mathf.Clamp01(input);
        }
    }
    
    public class QuadraticCurve : ResponseCurve
    {
        public override float Evaluate(float input)
        {
            float clamped = Mathf.Clamp01(input);
            return clamped * clamped;
        }
    }
    
    public class LogisticCurve : ResponseCurve
    {
        private float steepness;
        private float midpoint;
        
        public LogisticCurve(float steepness = 5f, float midpoint = 0.5f)
        {
            this.steepness = steepness;
            this.midpoint = midpoint;
        }
        
        public override float Evaluate(float input)
        {
            return 1f / (1f + Mathf.Exp(-steepness * (input - midpoint)));
        }
    }
    
    /// <summary>
    /// AI context for decision making
    /// </summary>
    public class AIContext
    {
        private Dictionary<string, object> data = new Dictionary<string, object>();
        
        public void SetValue<T>(string key, T value)
        {
            data[key] = value;
        }
        
        public T GetValue<T>(string key, T defaultValue = default(T))
        {
            if (data.TryGetValue(key, out object value) && value is T typedValue)
            {
                return typedValue;
            }
            return defaultValue;
        }
        
        public bool HasKey(string key)
        {
            return data.ContainsKey(key);
        }
    }
}'''
    
    def generate_target_selector(self) -> str:
        """
        Generate TargetSelector for choosing targets
        
        Features:
        - Threat assessment
        - Target scoring
        - Priority targeting
        - Target switching
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

namespace Game.AI
{
    /// <summary>
    /// Target selection and prioritization
    /// </summary>
    public class TargetSelector : MonoBehaviour
    {
        [Header("Selection")]
        [SerializeField] private float selectionInterval = 0.5f;
        [SerializeField] private TargetingStrategy strategy = TargetingStrategy.Closest;
        
        [Header("Weights")]
        [SerializeField] private float distanceWeight = 1f;
        [SerializeField] private float healthWeight = 0.5f;
        [SerializeField] private float threatWeight = 0.7f;
        [SerializeField] private float angleWeight = 0.3f;
        
        private GameObject currentTarget;
        private SensorSystem sensor;
        private float lastSelectionTime = 0f;
        private List<TargetInfo> potentialTargets = new List<TargetInfo>();
        
        public System.Action<GameObject> OnTargetChanged;
        
        public GameObject CurrentTarget => currentTarget;
        public bool HasTarget => currentTarget != null;
        
        private void Awake()
        {
            sensor = GetComponent<SensorSystem>();
        }
        
        private void Update()
        {
            if (Time.time - lastSelectionTime > selectionInterval)
            {
                UpdateTargetSelection();
                lastSelectionTime = Time.time;
            }
        }
        
        private void UpdateTargetSelection()
        {
            // Gather potential targets
            potentialTargets.Clear();
            
            foreach (var percept in sensor.VisibleObjects)
            {
                TargetInfo info = EvaluateTarget(percept.GameObject);
                if (info != null)
                {
                    potentialTargets.Add(info);
                }
            }
            
            // Select best target
            GameObject newTarget = SelectTarget();
            
            if (newTarget != currentTarget)
            {
                currentTarget = newTarget;
                OnTargetChanged?.Invoke(currentTarget);
            }
        }
        
        private TargetInfo EvaluateTarget(GameObject target)
        {
            if (target == null || target == gameObject)
                return null;
            
            TargetInfo info = new TargetInfo
            {
                GameObject = target,
                Position = target.transform.position,
                Distance = Vector3.Distance(transform.position, target.transform.position)
            };
            
            // Get health (if exists)
            var health = target.GetComponent<Health>();
            if (health != null)
            {
                info.Health = health.CurrentHealth;
                info.MaxHealth = health.MaxHealth;
            }
            
            // Calculate angle
            Vector3 directionToTarget = (target.transform.position - transform.position).normalized;
            info.Angle = Vector3.Angle(transform.forward, directionToTarget);
            
            // Calculate threat level (customize based on your game)
            info.ThreatLevel = CalculateThreat(target);
            
            // Calculate total score
            info.Score = CalculateScore(info);
            
            return info;
        }
        
        private float CalculateThreat(GameObject target)
        {
            // Example threat calculation
            float threat = 1f;
            
            // Check if target is attacking
            var attacker = target.GetComponent<Attacker>();
            if (attacker != null && attacker.IsAttacking)
            {
                threat += 2f;
            }
            
            // Check if target is close
            float distance = Vector3.Distance(transform.position, target.transform.position);
            if (distance < 5f)
            {
                threat += 1f;
            }
            
            return threat;
        }
        
        private float CalculateScore(TargetInfo info)
        {
            float score = 0f;
            
            switch (strategy)
            {
                case TargetingStrategy.Closest:
                    score = 1f / (info.Distance + 1f);
                    break;
                
                case TargetingStrategy.Weakest:
                    score = info.MaxHealth > 0 ? (1f - info.Health / info.MaxHealth) : 0f;
                    break;
                
                case TargetingStrategy.HighestThreat:
                    score = info.ThreatLevel;
                    break;
                
                case TargetingStrategy.Weighted:
                    float distanceScore = 1f / (info.Distance + 1f);
                    float healthScore = info.MaxHealth > 0 ? (1f - info.Health / info.MaxHealth) : 0f;
                    float threatScore = info.ThreatLevel / 5f;
                    float angleScore = 1f - (info.Angle / 180f);
                    
                    score = distanceScore * distanceWeight +
                           healthScore * healthWeight +
                           threatScore * threatWeight +
                           angleScore * angleWeight;
                    break;
            }
            
            return score;
        }
        
        private GameObject SelectTarget()
        {
            if (potentialTargets.Count == 0)
                return null;
            
            // Sort by score
            var sorted = potentialTargets.OrderByDescending(t => t.Score).ToList();
            
            return sorted[0].GameObject;
        }
        
        /// <summary>
        /// Force set target
        /// </summary>
        public void SetTarget(GameObject target)
        {
            if (target != currentTarget)
            {
                currentTarget = target;
                OnTargetChanged?.Invoke(currentTarget);
            }
        }
        
        /// <summary>
        /// Clear current target
        /// </summary>
        public void ClearTarget()
        {
            if (currentTarget != null)
            {
                currentTarget = null;
                OnTargetChanged?.Invoke(null);
            }
        }
        
        /// <summary>
        /// Get all potential targets sorted by score
        /// </summary>
        public List<TargetInfo> GetRankedTargets()
        {
            return potentialTargets.OrderByDescending(t => t.Score).ToList();
        }
    }
    
    public enum TargetingStrategy
    {
        Closest,
        Weakest,
        HighestThreat,
        Weighted
    }
    
    [System.Serializable]
    public class TargetInfo
    {
        public GameObject GameObject;
        public Vector3 Position;
        public float Distance;
        public float Health;
        public float MaxHealth;
        public float ThreatLevel;
        public float Angle;
        public float Score;
        
        public override string ToString()
        {
            return $"{GameObject.name}: Score={Score:F2}, Dist={Distance:F1}, Threat={ThreatLevel:F1}";
        }
    }
    
    // Example Health component
    public class Health : MonoBehaviour
    {
        public float CurrentHealth = 100f;
        public float MaxHealth = 100f;
    }
    
    // Example Attacker component
    public class Attacker : MonoBehaviour
    {
        public bool IsAttacking = false;
    }
}'''
    
    def generate_all_perception_decision(self) -> dict:
        """Generate all perception and decision systems"""
        
        return {
            "SensorSystem.cs": self.generate_sensor_system(),
            "UtilityAI.cs": self.generate_utility_ai(),
            "TargetSelector.cs": self.generate_target_selector()
        }


if __name__ == "__main__":
    generator = PerceptionDecisionGenerator()
    
    print("Unity AI & Pathfinding Intelligence - Perception & Decision")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. SensorSystem - Sight, hearing, touch sensors")
    print("  2. UtilityAI - Utility-based decision making")
    print("  3. TargetSelector - Target selection and prioritization")
    print("\n" + "=" * 60)
