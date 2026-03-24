"""
Unity AI System Intelligence - AI Behavior & State Machine Generator
Module #178

Generates AI behavior systems with state machines and behavior trees.
"""


class AIBehaviorStateGenerator:
    """Generator for AI behavior and state machine systems"""
    
    def generate_ai_state_machine(self) -> str:
        """
        Generate AI State Machine
        
        Manages AI states and transitions
        """
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

/// <summary>
/// AI State Machine - Manages AI states and transitions
/// Part of Module #178: Unity AI System Intelligence
/// </summary>
public class AIStateMachine : MonoBehaviour
{
    [Header("State Settings")]
    [SerializeField] private AIState currentState;
    [SerializeField] private AIState previousState;
    [SerializeField] private AIState defaultState;
    [SerializeField] private bool debugMode = false;
    
    [Header("State Configuration")]
    [SerializeField] private List<AIState> availableStates = new List<AIState>();
    private Dictionary<string, AIState> stateDict = new Dictionary<string, AIState>();
    
    // Events
    public event Action<AIState, AIState> OnStateChanged; // old, new
    public event Action<AIState> OnStateEnter;
    public event Action<AIState> OnStateExit;
    
    private AIController aiController;
    
    private void Awake()
    {
        aiController = GetComponent<AIController>();
        
        // Build state dictionary
        foreach (var state in availableStates)
        {
            if (state != null)
            {
                stateDict[state.stateName] = state;
                state.Initialize(this, aiController);
            }
        }
    }
    
    private void Start()
    {
        if (defaultState != null)
        {
            ChangeState(defaultState);
        }
    }
    
    private void Update()
    {
        if (currentState != null)
        {
            currentState.UpdateState();
            
            // Check transitions
            string nextStateName = currentState.CheckTransitions();
            if (!string.IsNullOrEmpty(nextStateName))
            {
                ChangeState(nextStateName);
            }
        }
    }
    
    private void FixedUpdate()
    {
        currentState?.FixedUpdateState();
    }
    
    /// <summary>
    /// Change to new state by name
    /// </summary>
    public void ChangeState(string stateName)
    {
        if (stateDict.ContainsKey(stateName))
        {
            ChangeState(stateDict[stateName]);
        }
        else
        {
            Debug.LogWarning($"State not found: {stateName}");
        }
    }
    
    /// <summary>
    /// Change to new state
    /// </summary>
    public void ChangeState(AIState newState)
    {
        if (newState == null || newState == currentState) return;
        
        if (debugMode)
        {
            Debug.Log($"[AI] {gameObject.name}: {currentState?.stateName ?? "None"} -> {newState.stateName}");
        }
        
        // Exit current state
        if (currentState != null)
        {
            currentState.ExitState();
            OnStateExit?.Invoke(currentState);
        }
        
        previousState = currentState;
        currentState = newState;
        
        // Enter new state
        currentState.EnterState();
        OnStateEnter?.Invoke(currentState);
        OnStateChanged?.Invoke(previousState, currentState);
    }
    
    /// <summary>
    /// Return to previous state
    /// </summary>
    public void ReturnToPreviousState()
    {
        if (previousState != null)
        {
            ChangeState(previousState);
        }
    }
    
    /// <summary>
    /// Return to default state
    /// </summary>
    public void ReturnToDefaultState()
    {
        if (defaultState != null)
        {
            ChangeState(defaultState);
        }
    }
    
    /// <summary>
    /// Get current state
    /// </summary>
    public AIState GetCurrentState() => currentState;
    
    /// <summary>
    /// Get previous state
    /// </summary>
    public AIState GetPreviousState() => previousState;
    
    /// <summary>
    /// Check if in specific state
    /// </summary>
    public bool IsInState(string stateName)
    {
        return currentState != null && currentState.stateName == stateName;
    }
    
    /// <summary>
    /// Get state by name
    /// </summary>
    public AIState GetState(string stateName)
    {
        return stateDict.ContainsKey(stateName) ? stateDict[stateName] : null;
    }
}

/// <summary>
/// AI State - Base class for AI states
/// </summary>
public abstract class AIState : ScriptableObject
{
    public string stateName;
    [TextArea(2, 4)]
    public string stateDescription;
    
    protected AIStateMachine stateMachine;
    protected AIController aiController;
    protected Transform transform;
    
    /// <summary>
    /// Initialize state
    /// </summary>
    public virtual void Initialize(AIStateMachine machine, AIController controller)
    {
        stateMachine = machine;
        aiController = controller;
        transform = controller.transform;
    }
    
    /// <summary>
    /// Called when entering state
    /// </summary>
    public virtual void EnterState() { }
    
    /// <summary>
    /// Called every frame in this state
    /// </summary>
    public virtual void UpdateState() { }
    
    /// <summary>
    /// Called every fixed frame in this state
    /// </summary>
    public virtual void FixedUpdateState() { }
    
    /// <summary>
    /// Check for state transitions
    /// </summary>
    public virtual string CheckTransitions()
    {
        return null;
    }
    
    /// <summary>
    /// Called when exiting state
    /// </summary>
    public virtual void ExitState() { }
}
'''
    
    def generate_ai_controller(self) -> str:
        """
        Generate AI Controller
        
        Central controller managing AI behavior and components
        """
        return '''using UnityEngine;
using UnityEngine.AI;
using System.Collections.Generic;

/// <summary>
/// AI Controller - Central controller for AI behavior
/// Part of Module #178: Unity AI System Intelligence
/// </summary>
[RequireComponent(typeof(AIStateMachine))]
public class AIController : MonoBehaviour
{
    [Header("AI Settings")]
    [SerializeField] private string aiName = "AI";
    [SerializeField] private AIPersonality personality;
    [SerializeField] private float updateRate = 0.1f; // Update every 0.1s
    
    [Header("Target")]
    [SerializeField] private Transform currentTarget;
    [SerializeField] private Vector3 targetPosition;
    [SerializeField] private bool hasTarget = false;
    
    [Header("Memory")]
    [SerializeField] private List<Transform> knownTargets = new List<Transform>();
    [SerializeField] private Vector3 lastKnownTargetPosition;
    [SerializeField] private float timeSinceTargetLost = 0f;
    
    [Header("Blackboard")]
    private Dictionary<string, object> blackboard = new Dictionary<string, object>();
    
    private AIStateMachine stateMachine;
    private AIPerception perception;
    private NavMeshAgent navAgent;
    private float nextUpdateTime;
    
    // Components (optional)
    private HealthSystem healthSystem;
    private DamageSystem damageSystem;
    private WeaponSystem weaponSystem;
    
    private void Awake()
    {
        stateMachine = GetComponent<AIStateMachine>();
        perception = GetComponent<AIPerception>();
        navAgent = GetComponent<NavMeshAgent>();
        
        // Get combat components if available
        healthSystem = GetComponent<HealthSystem>();
        damageSystem = GetComponent<DamageSystem>();
        weaponSystem = GetComponent<WeaponSystem>();
    }
    
    private void Update()
    {
        // Update timer
        if (hasTarget)
        {
            timeSinceTargetLost = 0f;
        }
        else
        {
            timeSinceTargetLost += Time.deltaTime;
        }
        
        // Throttled update
        if (Time.time >= nextUpdateTime)
        {
            nextUpdateTime = Time.time + updateRate;
            ThrottledUpdate();
        }
    }
    
    /// <summary>
    /// Throttled update (runs at updateRate)
    /// </summary>
    private void ThrottledUpdate()
    {
        // Update target if perception available
        if (perception != null)
        {
            var visibleTargets = perception.GetVisibleTargets();
            if (visibleTargets.Count > 0)
            {
                SetTarget(visibleTargets[0]);
            }
        }
    }
    
    /// <summary>
    /// Set current target
    /// </summary>
    public void SetTarget(Transform target)
    {
        if (target == currentTarget) return;
        
        currentTarget = target;
        hasTarget = target != null;
        
        if (hasTarget)
        {
            targetPosition = target.position;
            lastKnownTargetPosition = target.position;
            
            // Add to known targets
            if (!knownTargets.Contains(target))
            {
                knownTargets.Add(target);
            }
        }
    }
    
    /// <summary>
    /// Clear current target
    /// </summary>
    public void ClearTarget()
    {
        if (hasTarget && currentTarget != null)
        {
            lastKnownTargetPosition = currentTarget.position;
        }
        
        currentTarget = null;
        hasTarget = false;
    }
    
    /// <summary>
    /// Move to position
    /// </summary>
    public bool MoveTo(Vector3 destination)
    {
        if (navAgent == null) return false;
        
        navAgent.SetDestination(destination);
        return true;
    }
    
    /// <summary>
    /// Move to target
    /// </summary>
    public bool MoveToTarget()
    {
        if (!hasTarget || currentTarget == null) return false;
        
        return MoveTo(currentTarget.position);
    }
    
    /// <summary>
    /// Stop movement
    /// </summary>
    public void StopMoving()
    {
        if (navAgent != null && navAgent.enabled)
        {
            navAgent.ResetPath();
        }
    }
    
    /// <summary>
    /// Face target
    /// </summary>
    public void FaceTarget()
    {
        if (!hasTarget || currentTarget == null) return;
        
        Vector3 direction = (currentTarget.position - transform.position).normalized;
        direction.y = 0f;
        
        if (direction != Vector3.zero)
        {
            transform.rotation = Quaternion.Slerp(
                transform.rotation,
                Quaternion.LookRotation(direction),
                Time.deltaTime * 5f
            );
        }
    }
    
    /// <summary>
    /// Face direction
    /// </summary>
    public void FaceDirection(Vector3 direction)
    {
        direction.y = 0f;
        if (direction != Vector3.zero)
        {
            transform.rotation = Quaternion.Slerp(
                transform.rotation,
                Quaternion.LookRotation(direction),
                Time.deltaTime * 5f
            );
        }
    }
    
    /// <summary>
    /// Check if can see target
    /// </summary>
    public bool CanSeeTarget()
    {
        if (!hasTarget || currentTarget == null || perception == null)
        {
            return false;
        }
        
        return perception.CanSee(currentTarget);
    }
    
    /// <summary>
    /// Get distance to target
    /// </summary>
    public float GetDistanceToTarget()
    {
        if (!hasTarget || currentTarget == null)
        {
            return float.MaxValue;
        }
        
        return Vector3.Distance(transform.position, currentTarget.position);
    }
    
    /// <summary>
    /// Check if at destination
    /// </summary>
    public bool IsAtDestination()
    {
        if (navAgent == null || !navAgent.enabled) return true;
        
        return !navAgent.pathPending && navAgent.remainingDistance <= navAgent.stoppingDistance;
    }
    
    /// <summary>
    /// Attack target
    /// </summary>
    public void AttackTarget()
    {
        if (!hasTarget || currentTarget == null) return;
        
        // Use weapon system if available
        if (weaponSystem != null)
        {
            weaponSystem.Attack();
        }
        // Otherwise use damage system directly
        else if (damageSystem != null)
        {
            damageSystem.DealDamageTo(currentTarget.gameObject);
        }
    }
    
    /// <summary>
    /// Blackboard operations
    /// </summary>
    public void SetBlackboardValue(string key, object value)
    {
        blackboard[key] = value;
    }
    
    public object GetBlackboardValue(string key)
    {
        return blackboard.ContainsKey(key) ? blackboard[key] : null;
    }
    
    public T GetBlackboardValue<T>(string key, T defaultValue = default)
    {
        if (blackboard.ContainsKey(key) && blackboard[key] is T)
        {
            return (T)blackboard[key];
        }
        return defaultValue;
    }
    
    public bool HasBlackboardValue(string key)
    {
        return blackboard.ContainsKey(key);
    }
    
    public void ClearBlackboard()
    {
        blackboard.Clear();
    }
    
    // Getters
    public Transform GetCurrentTarget() => currentTarget;
    public bool HasTarget() => hasTarget;
    public Vector3 GetTargetPosition() => targetPosition;
    public Vector3 GetLastKnownTargetPosition() => lastKnownTargetPosition;
    public float GetTimeSinceTargetLost() => timeSinceTargetLost;
    public NavMeshAgent GetNavAgent() => navAgent;
    public AIStateMachine GetStateMachine() => stateMachine;
    public AIPerception GetPerception() => perception;
    public HealthSystem GetHealthSystem() => healthSystem;
    public string GetAIName() => aiName;
}

/// <summary>
/// AI Personality - Defines AI behavior characteristics
/// </summary>
[CreateAssetMenu(fileName = "New AI Personality", menuName = "AI/Personality")]
public class AIPersonality : ScriptableObject
{
    [Header("Behavior")]
    [Range(0f, 1f)] public float aggression = 0.5f;
    [Range(0f, 1f)] public float caution = 0.5f;
    [Range(0f, 1f)] public float confidence = 0.5f;
    
    [Header("Combat")]
    [Range(0f, 1f)] public float accuracy = 0.7f;
    [Range(0f, 1f)] public float reactionSpeed = 0.5f;
    public float engagementRange = 15f;
    public float retreatHealthThreshold = 0.25f;
    
    [Header("Movement")]
    public float walkSpeed = 2f;
    public float runSpeed = 5f;
    public float patrolRadius = 10f;
}
'''
    
    def generate_behavior_tree(self) -> str:
        """
        Generate Behavior Tree System
        
        Modular behavior tree for complex AI decision making
        """
        return '''using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Behavior Tree - Modular AI decision making system
/// Part of Module #178: Unity AI System Intelligence
/// </summary>
public class BehaviorTree : MonoBehaviour
{
    [Header("Tree Settings")]
    [SerializeField] private BehaviorNode rootNode;
    [SerializeField] private float updateInterval = 0.1f;
    [SerializeField] private bool debugMode = false;
    
    private AIController aiController;
    private float nextUpdateTime;
    
    private void Awake()
    {
        aiController = GetComponent<AIController>();
    }
    
    private void Start()
    {
        if (rootNode != null)
        {
            rootNode.Initialize(aiController);
        }
    }
    
    private void Update()
    {
        if (rootNode == null) return;
        
        if (Time.time >= nextUpdateTime)
        {
            nextUpdateTime = Time.time + updateInterval;
            
            NodeStatus status = rootNode.Execute();
            
            if (debugMode)
            {
                Debug.Log($"[BehaviorTree] Root status: {status}");
            }
        }
    }
}

/// <summary>
/// Behavior Node - Base class for behavior tree nodes
/// </summary>
public abstract class BehaviorNode : ScriptableObject
{
    public string nodeName;
    protected AIController aiController;
    
    public virtual void Initialize(AIController controller)
    {
        aiController = controller;
    }
    
    public abstract NodeStatus Execute();
}

/// <summary>
/// Node execution status
/// </summary>
public enum NodeStatus
{
    Success,
    Failure,
    Running
}

/// <summary>
/// Sequence Node - Executes children in order, fails on first failure
/// </summary>
[CreateAssetMenu(fileName = "Sequence Node", menuName = "AI/Behavior Tree/Sequence")]
public class SequenceNode : BehaviorNode
{
    public List<BehaviorNode> children = new List<BehaviorNode>();
    private int currentChildIndex = 0;
    
    public override void Initialize(AIController controller)
    {
        base.Initialize(controller);
        foreach (var child in children)
        {
            child?.Initialize(controller);
        }
    }
    
    public override NodeStatus Execute()
    {
        while (currentChildIndex < children.Count)
        {
            var status = children[currentChildIndex].Execute();
            
            if (status == NodeStatus.Failure)
            {
                currentChildIndex = 0;
                return NodeStatus.Failure;
            }
            
            if (status == NodeStatus.Running)
            {
                return NodeStatus.Running;
            }
            
            currentChildIndex++;
        }
        
        currentChildIndex = 0;
        return NodeStatus.Success;
    }
}

/// <summary>
/// Selector Node - Executes children until one succeeds
/// </summary>
[CreateAssetMenu(fileName = "Selector Node", menuName = "AI/Behavior Tree/Selector")]
public class SelectorNode : BehaviorNode
{
    public List<BehaviorNode> children = new List<BehaviorNode>();
    private int currentChildIndex = 0;
    
    public override void Initialize(AIController controller)
    {
        base.Initialize(controller);
        foreach (var child in children)
        {
            child?.Initialize(controller);
        }
    }
    
    public override NodeStatus Execute()
    {
        while (currentChildIndex < children.Count)
        {
            var status = children[currentChildIndex].Execute();
            
            if (status == NodeStatus.Success)
            {
                currentChildIndex = 0;
                return NodeStatus.Success;
            }
            
            if (status == NodeStatus.Running)
            {
                return NodeStatus.Running;
            }
            
            currentChildIndex++;
        }
        
        currentChildIndex = 0;
        return NodeStatus.Failure;
    }
}

/// <summary>
/// Condition Node - Checks a condition
/// </summary>
public abstract class ConditionNode : BehaviorNode
{
    public abstract bool CheckCondition();
    
    public override NodeStatus Execute()
    {
        return CheckCondition() ? NodeStatus.Success : NodeStatus.Failure;
    }
}

/// <summary>
/// Action Node - Performs an action
/// </summary>
public abstract class ActionNode : BehaviorNode
{
    public abstract NodeStatus PerformAction();
    
    public override NodeStatus Execute()
    {
        return PerformAction();
    }
}

/// <summary>
/// Example: Has Target Condition
/// </summary>
[CreateAssetMenu(fileName = "Has Target Condition", menuName = "AI/Behavior Tree/Conditions/Has Target")]
public class HasTargetCondition : ConditionNode
{
    public override bool CheckCondition()
    {
        return aiController != null && aiController.HasTarget();
    }
}

/// <summary>
/// Example: Move To Target Action
/// </summary>
[CreateAssetMenu(fileName = "Move To Target Action", menuName = "AI/Behavior Tree/Actions/Move To Target")]
public class MoveToTargetAction : ActionNode
{
    public override NodeStatus PerformAction()
    {
        if (aiController == null || !aiController.HasTarget())
        {
            return NodeStatus.Failure;
        }
        
        aiController.MoveToTarget();
        
        return aiController.IsAtDestination() ? NodeStatus.Success : NodeStatus.Running;
    }
}

/// <summary>
/// Example: Attack Target Action
/// </summary>
[CreateAssetMenu(fileName = "Attack Target Action", menuName = "AI/Behavior Tree/Actions/Attack Target")]
public class AttackTargetAction : ActionNode
{
    public float attackRange = 2f;
    
    public override NodeStatus PerformAction()
    {
        if (aiController == null || !aiController.HasTarget())
        {
            return NodeStatus.Failure;
        }
        
        float distance = aiController.GetDistanceToTarget();
        
        if (distance <= attackRange)
        {
            aiController.FaceTarget();
            aiController.AttackTarget();
            return NodeStatus.Success;
        }
        
        return NodeStatus.Failure;
    }
}
'''
    
    def generate_all_ai_behavior_state_systems(self) -> dict:
        """Generate all AI behavior and state machine systems"""
        return {
            "AIStateMachine.cs": self.generate_ai_state_machine(),
            "AIController.cs": self.generate_ai_controller(),
            "BehaviorTree.cs": self.generate_behavior_tree(),
        }
