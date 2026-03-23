"""
Unity AI System Intelligence - Perception & Decision Generator
Module #178

Generates AI perception and decision-making systems.
"""


class PerceptionDecisionGenerator:
    """Generator for AI perception and decision systems"""
    
    def generate_ai_perception(self) -> str:
        """
        Generate AI Perception System
        
        Vision, hearing, and target detection
        """
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

/// <summary>
/// AI Perception - Vision, hearing, and target detection
/// Part of Module #178: Unity AI System Intelligence
/// </summary>
public class AIPerception : MonoBehaviour
{
    [Header("Vision")]
    [SerializeField] private float visionRange = 15f;
    [SerializeField] private float visionAngle = 90f;
    [SerializeField] private LayerMask visionBlockingLayers;
    [SerializeField] private LayerMask targetLayers;
    
    [Header("Hearing")]
    [SerializeField] private float hearingRange = 20f;
    [SerializeField] private bool canHear = true;
    
    [Header("Detection")]
    [SerializeField] private float detectionUpdateRate = 0.2f;
    [SerializeField] private float memoryDuration = 5f;
    
    [Header("Debug")]
    [SerializeField] private bool debugDraw = false;
    [SerializeField] private Color visionColor = Color.yellow;
    [SerializeField] private Color hearingColor = Color.blue;
    
    private List<Transform> visibleTargets = new List<Transform>();
    private Dictionary<Transform, float> targetMemory = new Dictionary<Transform, float>();
    private float nextDetectionUpdate;
    
    private void Update()
    {
        if (Time.time >= nextDetectionUpdate)
        {
            UpdatePerception();
            nextDetectionUpdate = Time.time + detectionUpdateRate;
        }
        
        // Update memory
        UpdateMemory();
    }
    
    /// <summary>
    /// Update perception (vision and hearing)
    /// </summary>
    private void UpdatePerception()
    {
        visibleTargets.Clear();
        
        // Vision detection
        Collider[] targetsInRange = Physics.OverlapSphere(transform.position, visionRange, targetLayers);
        
        foreach (var target in targetsInRange)
        {
            if (target.transform == transform) continue;
            
            if (CanSee(target.transform))
            {
                visibleTargets.Add(target.transform);
                targetMemory[target.transform] = Time.time;
            }
        }
        
        // Hearing detection (if enabled)
        if (canHear)
        {
            DetectSounds();
        }
    }
    
    /// <summary>
    /// Check if can see target
    /// </summary>
    public bool CanSee(Transform target)
    {
        Vector3 directionToTarget = (target.position - transform.position).normalized;
        float distanceToTarget = Vector3.Distance(transform.position, target.position);
        
        // Check range
        if (distanceToTarget > visionRange)
        {
            return false;
        }
        
        // Check angle
        float angleToTarget = Vector3.Angle(transform.forward, directionToTarget);
        if (angleToTarget > visionAngle / 2f)
        {
            return false;
        }
        
        // Check line of sight
        RaycastHit hit;
        if (Physics.Raycast(transform.position + Vector3.up * 0.5f, directionToTarget, out hit, distanceToTarget, visionBlockingLayers))
        {
            // Something is blocking vision
            return hit.transform == target;
        }
        
        return true;
    }
    
    /// <summary>
    /// Detect sounds in range
    /// </summary>
    private void DetectSounds()
    {
        Collider[] soundSources = Physics.OverlapSphere(transform.position, hearingRange, targetLayers);
        
        foreach (var source in soundSources)
        {
            if (source.transform == transform) continue;
            
            // Check if making noise (moving)
            Rigidbody rb = source.GetComponent<Rigidbody>();
            if (rb != null && rb.velocity.magnitude > 0.5f)
            {
                if (!targetMemory.ContainsKey(source.transform))
                {
                    targetMemory[source.transform] = Time.time;
                }
            }
        }
    }
    
    /// <summary>
    /// Update target memory
    /// </summary>
    private void UpdateMemory()
    {
        List<Transform> forgottenTargets = new List<Transform>();
        
        foreach (var kvp in targetMemory)
        {
            if (Time.time - kvp.Value > memoryDuration)
            {
                forgottenTargets.Add(kvp.Key);
            }
        }
        
        foreach (var target in forgottenTargets)
        {
            targetMemory.Remove(target);
        }
    }
    
    /// <summary>
    /// Get all visible targets
    /// </summary>
    public List<Transform> GetVisibleTargets()
    {
        return new List<Transform>(visibleTargets);
    }
    
    /// <summary>
    /// Get closest visible target
    /// </summary>
    public Transform GetClosestVisibleTarget()
    {
        if (visibleTargets.Count == 0) return null;
        
        return visibleTargets
            .OrderBy(t => Vector3.Distance(transform.position, t.position))
            .FirstOrDefault();
    }
    
    /// <summary>
    /// Get all remembered targets
    /// </summary>
    public List<Transform> GetRememberedTargets()
    {
        return new List<Transform>(targetMemory.Keys);
    }
    
    /// <summary>
    /// Check if target is remembered
    /// </summary>
    public bool IsTargetRemembered(Transform target)
    {
        return targetMemory.ContainsKey(target);
    }
    
    /// <summary>
    /// Get time since target was seen
    /// </summary>
    public float GetTimeSinceTargetSeen(Transform target)
    {
        if (targetMemory.ContainsKey(target))
        {
            return Time.time - targetMemory[target];
        }
        return float.MaxValue;
    }
    
    /// <summary>
    /// Forget target
    /// </summary>
    public void ForgetTarget(Transform target)
    {
        targetMemory.Remove(target);
        visibleTargets.Remove(target);
    }
    
    /// <summary>
    /// Clear all memory
    /// </summary>
    public void ClearMemory()
    {
        targetMemory.Clear();
        visibleTargets.Clear();
    }
    
    /// <summary>
    /// Alert to position (manual alert)
    /// </summary>
    public void AlertToPosition(Vector3 position)
    {
        // Find closest target near alert position
        Collider[] targets = Physics.OverlapSphere(position, 5f, targetLayers);
        
        foreach (var target in targets)
        {
            if (target.transform != transform)
            {
                targetMemory[target.transform] = Time.time;
            }
        }
    }
    
    private void OnDrawGizmos()
    {
        if (!debugDraw) return;
        
        // Draw vision cone
        Gizmos.color = visionColor;
        Vector3 leftBoundary = Quaternion.Euler(0, -visionAngle / 2f, 0) * transform.forward * visionRange;
        Vector3 rightBoundary = Quaternion.Euler(0, visionAngle / 2f, 0) * transform.forward * visionRange;
        
        Gizmos.DrawLine(transform.position, transform.position + leftBoundary);
        Gizmos.DrawLine(transform.position, transform.position + rightBoundary);
        Gizmos.DrawLine(transform.position + leftBoundary, transform.position + rightBoundary);
        
        // Draw hearing range
        if (canHear)
        {
            Gizmos.color = hearingColor;
            Gizmos.DrawWireSphere(transform.position, hearingRange);
        }
        
        // Draw visible targets
        Gizmos.color = Color.red;
        foreach (var target in visibleTargets)
        {
            if (target != null)
            {
                Gizmos.DrawLine(transform.position, target.position);
                Gizmos.DrawWireSphere(target.position, 0.5f);
            }
        }
    }
}
'''
    
    def generate_ai_decision_maker(self) -> str:
        """
        Generate AI Decision Maker
        
        Utility-based decision making system
        """
        return '''using UnityEngine;
using System;
using System.Collections.Generic;
using System.Linq;

/// <summary>
/// AI Decision Maker - Utility-based decision making
/// Part of Module #178: Unity AI System Intelligence
/// </summary>
public class AIDecisionMaker : MonoBehaviour
{
    [Header("Decision Settings")]
    [SerializeField] private List<AIDecision> availableDecisions = new List<AIDecision>();
    [SerializeField] private float decisionUpdateInterval = 1f;
    [SerializeField] private float minimumUtilityThreshold = 0.1f;
    
    [Header("Current Decision")]
    [SerializeField] private AIDecision currentDecision;
    [SerializeField] private float currentUtility = 0f;
    
    [Header("Debug")]
    [SerializeField] private bool debugMode = false;
    
    private AIController aiController;
    private float nextDecisionUpdate;
    private Dictionary<AIDecision, float> decisionScores = new Dictionary<AIDecision, float>();
    
    private void Awake()
    {
        aiController = GetComponent<AIController>();
        
        // Initialize decisions
        foreach (var decision in availableDecisions)
        {
            if (decision != null)
            {
                decision.Initialize(aiController);
            }
        }
    }
    
    private void Update()
    {
        if (Time.time >= nextDecisionUpdate)
        {
            MakeDecision();
            nextDecisionUpdate = Time.time + decisionUpdateInterval;
        }
        
        // Execute current decision
        if (currentDecision != null)
        {
            currentDecision.Execute();
        }
    }
    
    /// <summary>
    /// Make decision based on utility scores
    /// </summary>
    private void MakeDecision()
    {
        decisionScores.Clear();
        
        // Calculate utility for each decision
        foreach (var decision in availableDecisions)
        {
            if (decision == null) continue;
            
            float utility = decision.CalculateUtility();
            decisionScores[decision] = utility;
        }
        
        // Find best decision
        var bestDecision = decisionScores
            .Where(kvp => kvp.Value >= minimumUtilityThreshold)
            .OrderByDescending(kvp => kvp.Value)
            .FirstOrDefault();
        
        if (bestDecision.Key != null && bestDecision.Key != currentDecision)
        {
            // Change decision
            if (currentDecision != null)
            {
                currentDecision.OnDecisionEnd();
            }
            
            currentDecision = bestDecision.Key;
            currentUtility = bestDecision.Value;
            
            currentDecision.OnDecisionStart();
            
            if (debugMode)
            {
                Debug.Log($"[AI Decision] {aiController.GetAIName()}: {currentDecision.decisionName} (Utility: {currentUtility:F2})");
            }
        }
    }
    
    /// <summary>
    /// Force specific decision
    /// </summary>
    public void ForceDecision(AIDecision decision)
    {
        if (decision == null) return;
        
        if (currentDecision != null)
        {
            currentDecision.OnDecisionEnd();
        }
        
        currentDecision = decision;
        currentDecision.OnDecisionStart();
    }
    
    /// <summary>
    /// Get current decision
    /// </summary>
    public AIDecision GetCurrentDecision() => currentDecision;
    
    /// <summary>
    /// Get decision scores
    /// </summary>
    public Dictionary<AIDecision, float> GetDecisionScores()
    {
        return new Dictionary<AIDecision, float>(decisionScores);
    }
}

/// <summary>
/// AI Decision - Base class for AI decisions
/// </summary>
public abstract class AIDecision : ScriptableObject
{
    public string decisionName;
    [TextArea(2, 4)]
    public string description;
    
    [Header("Utility Factors")]
    [SerializeField] protected List<UtilityFactor> utilityFactors = new List<UtilityFactor>();
    
    protected AIController aiController;
    
    [System.Serializable]
    public class UtilityFactor
    {
        public string factorName;
        [Range(0f, 1f)] public float weight = 1f;
        public AnimationCurve responseCurve = AnimationCurve.Linear(0f, 0f, 1f, 1f);
    }
    
    /// <summary>
    /// Initialize decision
    /// </summary>
    public virtual void Initialize(AIController controller)
    {
        aiController = controller;
    }
    
    /// <summary>
    /// Calculate utility score (0-1)
    /// </summary>
    public abstract float CalculateUtility();
    
    /// <summary>
    /// Called when decision starts
    /// </summary>
    public virtual void OnDecisionStart() { }
    
    /// <summary>
    /// Execute decision behavior
    /// </summary>
    public abstract void Execute();
    
    /// <summary>
    /// Called when decision ends
    /// </summary>
    public virtual void OnDecisionEnd() { }
    
    /// <summary>
    /// Evaluate utility factor
    /// </summary>
    protected float EvaluateFactor(UtilityFactor factor, float value)
    {
        float curveValue = factor.responseCurve.Evaluate(value);
        return curveValue * factor.weight;
    }
}

/// <summary>
/// Example: Attack Decision
/// </summary>
[CreateAssetMenu(fileName = "Attack Decision", menuName = "AI/Decisions/Attack")]
public class AttackDecision : AIDecision
{
    [Header("Attack Settings")]
    public float attackRange = 3f;
    public float optimalHealthThreshold = 0.5f;
    
    public override float CalculateUtility()
    {
        if (aiController == null || !aiController.HasTarget())
        {
            return 0f;
        }
        
        float utility = 0f;
        float totalWeight = 0f;
        
        // Factor 1: Distance to target
        float distance = aiController.GetDistanceToTarget();
        float distanceScore = 1f - Mathf.Clamp01(distance / attackRange);
        utility += distanceScore * 0.4f;
        totalWeight += 0.4f;
        
        // Factor 2: Health level
        var health = aiController.GetHealthSystem();
        if (health != null)
        {
            float healthPercent = health.GetHealthPercent();
            float healthScore = Mathf.Clamp01(healthPercent / optimalHealthThreshold);
            utility += healthScore * 0.3f;
            totalWeight += 0.3f;
        }
        
        // Factor 3: Can see target
        if (aiController.CanSeeTarget())
        {
            utility += 0.3f;
            totalWeight += 0.3f;
        }
        
        return totalWeight > 0f ? utility / totalWeight : 0f;
    }
    
    public override void OnDecisionStart()
    {
        // Set combat state if available
        CombatManager.Instance?.StartCombat();
    }
    
    public override void Execute()
    {
        if (!aiController.HasTarget()) return;
        
        float distance = aiController.GetDistanceToTarget();
        
        if (distance <= attackRange)
        {
            // In range, attack
            aiController.FaceTarget();
            aiController.AttackTarget();
        }
        else
        {
            // Move closer
            aiController.MoveToTarget();
        }
    }
}

/// <summary>
/// Example: Flee Decision
/// </summary>
[CreateAssetMenu(fileName = "Flee Decision", menuName = "AI/Decisions/Flee")]
public class FleeDecision : AIDecision
{
    [Header("Flee Settings")]
    public float fleeDistance = 10f;
    public float lowHealthThreshold = 0.3f;
    
    public override float CalculateUtility()
    {
        var health = aiController?.GetHealthSystem();
        if (health == null) return 0f;
        
        float healthPercent = health.GetHealthPercent();
        
        // High utility when low health
        if (healthPercent < lowHealthThreshold)
        {
            return 1f - (healthPercent / lowHealthThreshold);
        }
        
        return 0f;
    }
    
    public override void Execute()
    {
        // Find safe position away from threats
        Vector3 fleeDirection = transform.position - aiController.GetCurrentTarget().position;
        fleeDirection.Normalize();
        
        Vector3 fleePosition = transform.position + fleeDirection * fleeDistance;
        
        aiController.MoveTo(fleePosition);
    }
}

/// <summary>
/// Example: Patrol Decision
/// </summary>
[CreateAssetMenu(fileName = "Patrol Decision", menuName = "AI/Decisions/Patrol")]
public class PatrolDecision : AIDecision
{
    public override float CalculateUtility()
    {
        // Default behavior when nothing else to do
        if (!aiController.HasTarget())
        {
            return 0.5f;
        }
        
        return 0f;
    }
    
    public override void Execute()
    {
        // Let WaypointPatrol component handle this
        // Or implement custom patrol logic here
    }
}
'''
    
    def generate_all_perception_decision_systems(self) -> dict:
        """Generate all perception and decision systems"""
        return {
            "AIPerception.cs": self.generate_ai_perception(),
            "AIDecisionMaker.cs": self.generate_ai_decision_maker(),
        }
