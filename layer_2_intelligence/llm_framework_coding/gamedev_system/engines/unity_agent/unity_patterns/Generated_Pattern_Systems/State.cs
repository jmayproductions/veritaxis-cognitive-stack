using UnityEngine;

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
