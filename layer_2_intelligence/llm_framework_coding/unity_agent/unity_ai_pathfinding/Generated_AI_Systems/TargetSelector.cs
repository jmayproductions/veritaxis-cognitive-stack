using UnityEngine;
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
}