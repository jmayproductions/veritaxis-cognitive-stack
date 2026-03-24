using UnityEngine;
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
}