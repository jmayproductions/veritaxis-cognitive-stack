"""
Behavioral Design Pattern Generators for Unity
"""


class BehavioralPatternGenerator:
    """Generates behavioral design patterns"""
    
    @staticmethod
    def generate_observer():
        """Generate Observer pattern - event system"""
        return """using UnityEngine;
using System;
using System.Collections.Generic;

/// <summary>
/// Observer pattern implementation with Unity events
/// </summary>
public class GameEventSystem : MonoBehaviour
{
    public static GameEventSystem Instance { get; private set; }
    
    private Dictionary<string, Action<object>> events = new Dictionary<string, Action<object>>();
    
    void Awake()
    {
        if (Instance == null)
            Instance = this;
        else
            Destroy(gameObject);
    }
    
    public void Subscribe(string eventName, Action<object> listener)
    {
        if (events.ContainsKey(eventName))
        {
            events[eventName] += listener;
        }
        else
        {
            events[eventName] = listener;
        }
    }
    
    public void Unsubscribe(string eventName, Action<object> listener)
    {
        if (events.ContainsKey(eventName))
        {
            events[eventName] -= listener;
        }
    }
    
    public void TriggerEvent(string eventName, object data = null)
    {
        if (events.ContainsKey(eventName))
        {
            events[eventName]?.Invoke(data);
        }
    }
}

/// <summary>
/// Generic typed event system
/// </summary>
public class TypedEventSystem
{
    private static Dictionary<Type, Delegate> eventDictionary = new Dictionary<Type, Delegate>();
    
    public static void Subscribe<T>(Action<T> listener)
    {
        Type eventType = typeof(T);
        
        if (eventDictionary.ContainsKey(eventType))
        {
            eventDictionary[eventType] = (Action<T>)eventDictionary[eventType] + listener;
        }
        else
        {
            eventDictionary[eventType] = listener;
        }
    }
    
    public static void Unsubscribe<T>(Action<T> listener)
    {
        Type eventType = typeof(T);
        
        if (eventDictionary.ContainsKey(eventType))
        {
            eventDictionary[eventType] = (Action<T>)eventDictionary[eventType] - listener;
        }
    }
    
    public static void Publish<T>(T eventData)
    {
        Type eventType = typeof(T);
        
        if (eventDictionary.ContainsKey(eventType))
        {
            ((Action<T>)eventDictionary[eventType])?.Invoke(eventData);
        }
    }
}

/// <summary>
/// Example: Game Events
/// </summary>
public class PlayerDiedEvent
{
    public string playerName;
    public Vector3 deathPosition;
}

public class ScoreChangedEvent
{
    public int newScore;
    public int delta;
}

public class PlayerController : MonoBehaviour
{
    void Start()
    {
        TypedEventSystem.Subscribe<PlayerDiedEvent>(OnPlayerDied);
        TypedEventSystem.Subscribe<ScoreChangedEvent>(OnScoreChanged);
    }
    
    void OnDestroy()
    {
        TypedEventSystem.Unsubscribe<PlayerDiedEvent>(OnPlayerDied);
        TypedEventSystem.Unsubscribe<ScoreChangedEvent>(OnScoreChanged);
    }
    
    void OnPlayerDied(PlayerDiedEvent evt)
    {
        Debug.Log($"Player {evt.playerName} died at {evt.deathPosition}");
    }
    
    void OnScoreChanged(ScoreChangedEvent evt)
    {
        Debug.Log($"Score changed: {evt.newScore} ({evt.delta:+0;-0})");
    }
}
"""
    
    @staticmethod
    def generate_command():
        """Generate Command pattern - action encapsulation"""
        return """using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Command pattern for undo/redo functionality
/// </summary>
public interface ICommand
{
    void Execute();
    void Undo();
}

/// <summary>
/// Command Invoker with undo/redo support
/// </summary>
public class CommandInvoker
{
    private Stack<ICommand> undoStack = new Stack<ICommand>();
    private Stack<ICommand> redoStack = new Stack<ICommand>();
    
    public void ExecuteCommand(ICommand command)
    {
        command.Execute();
        undoStack.Push(command);
        redoStack.Clear();
    }
    
    public void Undo()
    {
        if (undoStack.Count > 0)
        {
            ICommand command = undoStack.Pop();
            command.Undo();
            redoStack.Push(command);
        }
    }
    
    public void Redo()
    {
        if (redoStack.Count > 0)
        {
            ICommand command = redoStack.Pop();
            command.Execute();
            undoStack.Push(command);
        }
    }
    
    public bool CanUndo => undoStack.Count > 0;
    public bool CanRedo => redoStack.Count > 0;
}

/// <summary>
/// Example: Move Command
/// </summary>
public class MoveCommand : ICommand
{
    private Transform target;
    private Vector3 newPosition;
    private Vector3 previousPosition;
    
    public MoveCommand(Transform target, Vector3 newPosition)
    {
        this.target = target;
        this.newPosition = newPosition;
        this.previousPosition = target.position;
    }
    
    public void Execute()
    {
        target.position = newPosition;
    }
    
    public void Undo()
    {
        target.position = previousPosition;
    }
}

/// <summary>
/// Example: Rotate Command
/// </summary>
public class RotateCommand : ICommand
{
    private Transform target;
    private Quaternion newRotation;
    private Quaternion previousRotation;
    
    public RotateCommand(Transform target, Quaternion newRotation)
    {
        this.target = target;
        this.newRotation = newRotation;
        this.previousRotation = target.rotation;
    }
    
    public void Execute()
    {
        target.rotation = newRotation;
    }
    
    public void Undo()
    {
        target.rotation = previousRotation;
    }
}

/// <summary>
/// Example: Scale Command
/// </summary>
public class ScaleCommand : ICommand
{
    private Transform target;
    private Vector3 newScale;
    private Vector3 previousScale;
    
    public ScaleCommand(Transform target, Vector3 newScale)
    {
        this.target = target;
        this.newScale = newScale;
        this.previousScale = target.localScale;
    }
    
    public void Execute()
    {
        target.localScale = newScale;
    }
    
    public void Undo()
    {
        target.localScale = previousScale;
    }
}

/// <summary>
/// Example Usage
/// </summary>
public class CommandExample : MonoBehaviour
{
    public Transform targetObject;
    private CommandInvoker invoker = new CommandInvoker();
    
    void Update()
    {
        if (Input.GetKeyDown(KeyCode.W))
        {
            invoker.ExecuteCommand(new MoveCommand(targetObject, targetObject.position + Vector3.forward));
        }
        
        if (Input.GetKeyDown(KeyCode.Z))
        {
            invoker.Undo();
        }
        
        if (Input.GetKeyDown(KeyCode.Y))
        {
            invoker.Redo();
        }
    }
}
"""
    
    @staticmethod
    def generate_state():
        """Generate State pattern - state machine"""
        return """using UnityEngine;

/// <summary>
/// State pattern implementation
/// </summary>
public interface IState
{
    void Enter();
    void Execute();
    void Exit();
}

/// <summary>
/// State Machine
/// </summary>
public class StateMachine
{
    private IState currentState;
    
    public void ChangeState(IState newState)
    {
        currentState?.Exit();
        currentState = newState;
        currentState?.Enter();
    }
    
    public void Update()
    {
        currentState?.Execute();
    }
    
    public IState CurrentState => currentState;
}

/// <summary>
/// Example: Enemy AI States
/// </summary>
public class IdleState : IState
{
    private EnemyAI enemy;
    
    public IdleState(EnemyAI enemy)
    {
        this.enemy = enemy;
    }
    
    public void Enter()
    {
        Debug.Log("Entering Idle State");
        enemy.agent.isStopped = true;
    }
    
    public void Execute()
    {
        if (enemy.CanSeePlayer())
        {
            enemy.ChangeState(new ChaseState(enemy));
        }
    }
    
    public void Exit()
    {
        Debug.Log("Exiting Idle State");
    }
}

public class ChaseState : IState
{
    private EnemyAI enemy;
    
    public ChaseState(EnemyAI enemy)
    {
        this.enemy = enemy;
    }
    
    public void Enter()
    {
        Debug.Log("Entering Chase State");
        enemy.agent.isStopped = false;
    }
    
    public void Execute()
    {
        if (!enemy.CanSeePlayer())
        {
            enemy.ChangeState(new IdleState(enemy));
            return;
        }
        
        enemy.agent.SetDestination(enemy.player.position);
        
        if (enemy.IsInAttackRange())
        {
            enemy.ChangeState(new AttackState(enemy));
        }
    }
    
    public void Exit()
    {
        Debug.Log("Exiting Chase State");
    }
}

public class AttackState : IState
{
    private EnemyAI enemy;
    private float attackCooldown = 1f;
    private float lastAttackTime;
    
    public AttackState(EnemyAI enemy)
    {
        this.enemy = enemy;
    }
    
    public void Enter()
    {
        Debug.Log("Entering Attack State");
        enemy.agent.isStopped = true;
    }
    
    public void Execute()
    {
        if (!enemy.IsInAttackRange())
        {
            enemy.ChangeState(new ChaseState(enemy));
            return;
        }
        
        if (Time.time - lastAttackTime > attackCooldown)
        {
            enemy.Attack();
            lastAttackTime = Time.time;
        }
    }
    
    public void Exit()
    {
        Debug.Log("Exiting Attack State");
    }
}

public class EnemyAI : MonoBehaviour
{
    public Transform player;
    public UnityEngine.AI.NavMeshAgent agent;
    public float sightRange = 10f;
    public float attackRange = 2f;
    
    private StateMachine stateMachine;
    
    void Start()
    {
        stateMachine = new StateMachine();
        stateMachine.ChangeState(new IdleState(this));
    }
    
    void Update()
    {
        stateMachine.Update();
    }
    
    public void ChangeState(IState newState)
    {
        stateMachine.ChangeState(newState);
    }
    
    public bool CanSeePlayer()
    {
        return Vector3.Distance(transform.position, player.position) < sightRange;
    }
    
    public bool IsInAttackRange()
    {
        return Vector3.Distance(transform.position, player.position) < attackRange;
    }
    
    public void Attack()
    {
        Debug.Log("Enemy attacks!");
    }
}
"""
    
    @staticmethod
    def generate_strategy():
        """Generate Strategy pattern - interchangeable algorithms"""
        return """using UnityEngine;

/// <summary>
/// Strategy pattern for movement behaviors
/// </summary>
public interface IMovementStrategy
{
    void Move(Transform transform, Vector3 target, float speed);
}

/// <summary>
/// Direct movement strategy
/// </summary>
public class DirectMovement : IMovementStrategy
{
    public void Move(Transform transform, Vector3 target, float speed)
    {
        Vector3 direction = (target - transform.position).normalized;
        transform.position += direction * speed * Time.deltaTime;
    }
}

/// <summary>
/// Arc movement strategy
/// </summary>
public class ArcMovement : IMovementStrategy
{
    private float height = 2f;
    private float progress = 0f;
    private Vector3 startPosition;
    
    public ArcMovement(float height = 2f)
    {
        this.height = height;
    }
    
    public void Move(Transform transform, Vector3 target, float speed)
    {
        if (progress == 0f)
            startPosition = transform.position;
        
        progress += speed * Time.deltaTime / Vector3.Distance(startPosition, target);
        progress = Mathf.Clamp01(progress);
        
        Vector3 currentPos = Vector3.Lerp(startPosition, target, progress);
        currentPos.y += Mathf.Sin(progress * Mathf.PI) * height;
        
        transform.position = currentPos;
    }
}

/// <summary>
/// Zigzag movement strategy
/// </summary>
public class ZigzagMovement : IMovementStrategy
{
    private float zigzagWidth = 1f;
    private float frequency = 2f;
    private float time = 0f;
    
    public ZigzagMovement(float width = 1f, float frequency = 2f)
    {
        this.zigzagWidth = width;
        this.frequency = frequency;
    }
    
    public void Move(Transform transform, Vector3 target, float speed)
    {
        Vector3 direction = (target - transform.position).normalized;
        Vector3 perpendicular = Vector3.Cross(direction, Vector3.up);
        
        time += Time.deltaTime;
        float offset = Mathf.Sin(time * frequency) * zigzagWidth;
        
        Vector3 movement = direction * speed * Time.deltaTime + perpendicular * offset * Time.deltaTime;
        transform.position += movement;
    }
}

/// <summary>
/// Teleport movement strategy
/// </summary>
public class TeleportMovement : IMovementStrategy
{
    private float teleportDistance = 3f;
    
    public TeleportMovement(float distance = 3f)
    {
        this.teleportDistance = distance;
    }
    
    public void Move(Transform transform, Vector3 target, float speed)
    {
        Vector3 direction = (target - transform.position).normalized;
        Vector3 teleportPosition = transform.position + direction * teleportDistance;
        
        if (Vector3.Distance(teleportPosition, target) < teleportDistance)
        {
            teleportPosition = target;
        }
        
        transform.position = teleportPosition;
    }
}

/// <summary>
/// Movement context using strategies
/// </summary>
public class MovementController : MonoBehaviour
{
    public Transform target;
    public float speed = 5f;
    
    private IMovementStrategy currentStrategy;
    
    void Start()
    {
        SetStrategy(new DirectMovement());
    }
    
    void Update()
    {
        if (target != null && currentStrategy != null)
        {
            currentStrategy.Move(transform, target.position, speed);
        }
        
        // Change strategies with keys
        if (Input.GetKeyDown(KeyCode.Alpha1))
            SetStrategy(new DirectMovement());
        else if (Input.GetKeyDown(KeyCode.Alpha2))
            SetStrategy(new ArcMovement(2f));
        else if (Input.GetKeyDown(KeyCode.Alpha3))
            SetStrategy(new ZigzagMovement(1f, 3f));
        else if (Input.GetKeyDown(KeyCode.Alpha4))
            SetStrategy(new TeleportMovement(3f));
    }
    
    public void SetStrategy(IMovementStrategy strategy)
    {
        currentStrategy = strategy;
        Debug.Log($"Strategy changed to: {strategy.GetType().Name}");
    }
}
"""
    
    @staticmethod
    def generate_all():
        """Generate all behavioral patterns"""
        return {
            'Observer.cs': BehavioralPatternGenerator.generate_observer(),
            'Command.cs': BehavioralPatternGenerator.generate_command(),
            'State.cs': BehavioralPatternGenerator.generate_state(),
            'Strategy.cs': BehavioralPatternGenerator.generate_strategy(),
        }
