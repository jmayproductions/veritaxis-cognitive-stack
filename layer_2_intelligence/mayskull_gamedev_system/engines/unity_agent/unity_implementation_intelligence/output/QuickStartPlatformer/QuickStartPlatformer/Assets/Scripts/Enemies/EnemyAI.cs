using UnityEngine;
using UnityEngine.AI;
using System.Collections;

namespace GameProject.Enemies
{
    [RequireComponent(typeof(NavMeshAgent))]
    public class EnemyAI : MonoBehaviour
    {
        [Header("Detection")]
        [SerializeField] private float detectionRange = 5.0f;
        [SerializeField] private float attackRange = 1.5f;
        [SerializeField] private LayerMask playerLayer;
        
        [Header("Combat")]
        [SerializeField] private int damage = 10;
        [SerializeField] private float attackCooldown = 1f;
        
        [Header("Patrol")]
        [SerializeField] private Transform[] patrolPoints;
        [SerializeField] private float patrolWaitTime = 2f;
        
        private NavMeshAgent agent;
        private Transform player;
        private Animator animator;
        
        private int currentPatrolIndex;
        private float lastAttackTime;
        private bool isPatrolling = true;
        
        private void Awake()
        {
            agent = GetComponent<NavMeshAgent>();
            animator = GetComponent<Animator>();
            
            // 2D setup
            agent.updateRotation = false;
            agent.updateUpAxis = false;
        }
        
        private void Start()
        {
            player = GameObject.FindGameObjectWithTag("Player")?.transform;
            
            if (patrolPoints.Length > 0)
            {
                StartCoroutine(PatrolRoutine());
            }
        }
        
        private void Update()
        {
            if (player == null) return;
            
            float distanceToPlayer = Vector3.Distance(transform.position, player.position);
            
            // State machine
            if (distanceToPlayer <= attackRange)
            {
                AttackState();
            }
            else if (distanceToPlayer <= detectionRange)
            {
                ChaseState();
            }
            else if (isPatrolling)
            {
                // Handled by coroutine
            }
            
            // Update animator
            animator.SetFloat("Speed", agent.velocity.magnitude);
        }
        
        private void ChaseState()
        {
            isPatrolling = false;
            agent.isStopped = false;
            agent.SetDestination(player.position);
        }
        
        private void AttackState()
        {
            agent.isStopped = true;
            
            // Face player
            Vector3 direction = (player.position - transform.position).normalized;
            if (direction.x != 0)
            {
                transform.localScale = new Vector3(Mathf.Sign(direction.x), 1, 1);
            }
            
            if (Time.time > lastAttackTime + attackCooldown)
            {
                PerformAttack();
                lastAttackTime = Time.time;
            }
        }
        
        private void PerformAttack()
        {
            animator.SetTrigger("Attack");
            
            if (player.TryGetComponent<IDamageable>(out var damageable))
            {
                damageable.TakeDamage(damage);
            }
        }
        
        private IEnumerator PatrolRoutine()
        {
            while (true)
            {
                if (isPatrolling && patrolPoints.Length > 0)
                {
                    agent.isStopped = false;
                    agent.SetDestination(patrolPoints[currentPatrolIndex].position);
                    
                    // Wait until reached
                    while (agent.remainingDistance > agent.stoppingDistance)
                    {
                        yield return null;
                    }
                    
                    yield return new WaitForSeconds(patrolWaitTime);
                    
                    currentPatrolIndex = (currentPatrolIndex + 1) % patrolPoints.Length;
                }
                else
                {
                    yield return null;
                }
            }
        }
        
        private void OnDrawGizmosSelected()
        {
            // Detection range
            Gizmos.color = Color.yellow;
            Gizmos.DrawWireSphere(transform.position, detectionRange);
            
            // Attack range
            Gizmos.color = Color.red;
            Gizmos.DrawWireSphere(transform.position, attackRange);
        }
    }
}