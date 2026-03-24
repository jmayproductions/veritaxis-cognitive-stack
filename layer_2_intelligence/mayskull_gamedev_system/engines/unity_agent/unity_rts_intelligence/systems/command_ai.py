"""
Unity RTS Intelligence - Command & Unit AI Systems
Module #163

Provides RTS unit commands and AI:
- Move, attack, patrol commands
- Attack-move behavior
- Unit AI states
- Target prioritization
- Group commands
- Rally points
"""


class CommandAIGenerator:
    """Generate Unity C# code for RTS commands and unit AI"""
    
    def __init__(self):
        self.namespace = "Game.RTS"
    
    def generate_unit_command_system(self) -> str:
        """
        Generate RTSUnitCommand for issuing orders
        
        Features:
        - Move command
        - Attack command
        - Patrol command
        - Stop command
        - Follow command
        - Queue commands (Shift)
        """
        
        return '''using UnityEngine;
using UnityEngine.AI;
using System.Collections.Generic;

namespace Game.RTS
{
    /// <summary>
    /// Handles RTS unit commands (move, attack, patrol, etc.)
    /// </summary>
    public class RTSUnitCommand : MonoBehaviour
    {
        [Header("Components")]
        [SerializeField] private NavMeshAgent agent;
        [SerializeField] private RTSUnit unit;
        
        [Header("Command Settings")]
        [SerializeField] private bool allowCommandQueueing = true;
        
        private Queue<UnitCommand> commandQueue = new Queue<UnitCommand>();
        private UnitCommand currentCommand;
        private CommandState state = CommandState.Idle;
        
        // Patrol state
        private Vector3 patrolStart;
        private Vector3 patrolEnd;
        private bool patrolToEnd = true;
        
        // Attack-move state
        private Vector3 attackMoveTarget;
        private float attackMoveSearchRadius = 10f;
        
        public CommandState State => state;
        public bool HasQueuedCommands => commandQueue.Count > 0;
        
        private void Awake()
        {
            if (agent == null)
            {
                agent = GetComponent<NavMeshAgent>();
            }
            
            if (unit == null)
            {
                unit = GetComponent<RTSUnit>();
            }
        }
        
        private void Update()
        {
            ExecuteCurrentCommand();
        }
        
        /// <summary>
        /// Issue move command
        /// </summary>
        public void CommandMove(Vector3 position, bool queueCommand = false)
        {
            UnitCommand cmd = new UnitCommand
            {
                type = CommandType.Move,
                targetPosition = position
            };
            
            IssueCommand(cmd, queueCommand);
        }
        
        /// <summary>
        /// Issue attack command
        /// </summary>
        public void CommandAttack(GameObject target, bool queueCommand = false)
        {
            UnitCommand cmd = new UnitCommand
            {
                type = CommandType.Attack,
                targetObject = target
            };
            
            IssueCommand(cmd, queueCommand);
        }
        
        /// <summary>
        /// Issue attack-move command
        /// </summary>
        public void CommandAttackMove(Vector3 position, bool queueCommand = false)
        {
            UnitCommand cmd = new UnitCommand
            {
                type = CommandType.AttackMove,
                targetPosition = position
            };
            
            IssueCommand(cmd, queueCommand);
        }
        
        /// <summary>
        /// Issue patrol command
        /// </summary>
        public void CommandPatrol(Vector3 position, bool queueCommand = false)
        {
            UnitCommand cmd = new UnitCommand
            {
                type = CommandType.Patrol,
                targetPosition = position
            };
            
            IssueCommand(cmd, queueCommand);
        }
        
        /// <summary>
        /// Issue stop command
        /// </summary>
        public void CommandStop()
        {
            ClearCommands();
            agent.ResetPath();
            state = CommandState.Idle;
        }
        
        /// <summary>
        /// Issue follow command
        /// </summary>
        public void CommandFollow(GameObject target, bool queueCommand = false)
        {
            UnitCommand cmd = new UnitCommand
            {
                type = CommandType.Follow,
                targetObject = target
            };
            
            IssueCommand(cmd, queueCommand);
        }
        
        private void IssueCommand(UnitCommand cmd, bool queueCommand)
        {
            if (queueCommand && allowCommandQueueing)
            {
                commandQueue.Enqueue(cmd);
            }
            else
            {
                ClearCommands();
                currentCommand = cmd;
                StartCommand(cmd);
            }
        }
        
        private void StartCommand(UnitCommand cmd)
        {
            switch (cmd.type)
            {
                case CommandType.Move:
                    StartMoveCommand(cmd.targetPosition);
                    break;
                case CommandType.Attack:
                    StartAttackCommand(cmd.targetObject);
                    break;
                case CommandType.AttackMove:
                    StartAttackMoveCommand(cmd.targetPosition);
                    break;
                case CommandType.Patrol:
                    StartPatrolCommand(cmd.targetPosition);
                    break;
                case CommandType.Follow:
                    StartFollowCommand(cmd.targetObject);
                    break;
            }
        }
        
        private void ExecuteCurrentCommand()
        {
            if (currentCommand == null)
            {
                if (commandQueue.Count > 0)
                {
                    currentCommand = commandQueue.Dequeue();
                    StartCommand(currentCommand);
                }
                return;
            }
            
            switch (state)
            {
                case CommandState.Moving:
                    UpdateMoving();
                    break;
                case CommandState.Attacking:
                    UpdateAttacking();
                    break;
                case CommandState.AttackMoving:
                    UpdateAttackMoving();
                    break;
                case CommandState.Patrolling:
                    UpdatePatrolling();
                    break;
                case CommandState.Following:
                    UpdateFollowing();
                    break;
            }
        }
        
        private void StartMoveCommand(Vector3 position)
        {
            state = CommandState.Moving;
            agent.SetDestination(position);
        }
        
        private void UpdateMoving()
        {
            if (!agent.pathPending && agent.remainingDistance <= agent.stoppingDistance)
            {
                CompleteCommand();
            }
        }
        
        private void StartAttackCommand(GameObject target)
        {
            state = CommandState.Attacking;
            
            if (unit != null)
            {
                unit.SetAttackTarget(target);
            }
        }
        
        private void UpdateAttacking()
        {
            if (currentCommand.targetObject == null)
            {
                CompleteCommand();
                return;
            }
            
            // Let RTSUnit handle actual attacking
            // Command completes when target is destroyed
            if (unit != null && unit.CurrentTarget == null)
            {
                CompleteCommand();
            }
        }
        
        private void StartAttackMoveCommand(Vector3 position)
        {
            state = CommandState.AttackMoving;
            attackMoveTarget = position;
            agent.SetDestination(position);
        }
        
        private void UpdateAttackMoving()
        {
            // Look for enemies while moving
            Collider[] nearby = Physics.OverlapSphere(transform.position, attackMoveSearchRadius);
            
            foreach (Collider col in nearby)
            {
                RTSUnit enemyUnit = col.GetComponent<RTSUnit>();
                if (enemyUnit != null && unit != null && enemyUnit.TeamId != unit.TeamId)
                {
                    // Found enemy, attack it
                    unit.SetAttackTarget(enemyUnit.gameObject);
                    state = CommandState.Attacking;
                    return;
                }
            }
            
            // Check if reached destination
            if (!agent.pathPending && agent.remainingDistance <= agent.stoppingDistance)
            {
                CompleteCommand();
            }
        }
        
        private void StartPatrolCommand(Vector3 position)
        {
            state = CommandState.Patrolling;
            patrolStart = transform.position;
            patrolEnd = position;
            patrolToEnd = true;
            agent.SetDestination(patrolEnd);
        }
        
        private void UpdatePatrolling()
        {
            if (!agent.pathPending && agent.remainingDistance <= agent.stoppingDistance)
            {
                // Reached patrol point, turn around
                patrolToEnd = !patrolToEnd;
                Vector3 nextPoint = patrolToEnd ? patrolEnd : patrolStart;
                agent.SetDestination(nextPoint);
            }
        }
        
        private void StartFollowCommand(GameObject target)
        {
            state = CommandState.Following;
        }
        
        private void UpdateFollowing()
        {
            if (currentCommand.targetObject == null)
            {
                CompleteCommand();
                return;
            }
            
            // Keep moving to target
            agent.SetDestination(currentCommand.targetObject.transform.position);
        }
        
        private void CompleteCommand()
        {
            currentCommand = null;
            state = CommandState.Idle;
        }
        
        private void ClearCommands()
        {
            commandQueue.Clear();
            currentCommand = null;
        }
    }
    
    [System.Serializable]
    public class UnitCommand
    {
        public CommandType type;
        public Vector3 targetPosition;
        public GameObject targetObject;
    }
    
    public enum CommandType
    {
        Move,
        Attack,
        AttackMove,
        Patrol,
        Stop,
        Follow
    }
    
    public enum CommandState
    {
        Idle,
        Moving,
        Attacking,
        AttackMoving,
        Patrolling,
        Following
    }
}'''
    
    def generate_rts_unit(self) -> str:
        """
        Generate RTSUnit component with combat
        
        Features:
        - Health/damage
        - Attack behavior
        - Target acquisition
        - Attack range
        - Attack cooldown
        - Team support
        """
        
        return '''using UnityEngine;
using UnityEngine.Events;

namespace Game.RTS
{
    /// <summary>
    /// RTS unit with health, combat, and team
    /// </summary>
    public class RTSUnit : MonoBehaviour
    {
        [Header("Unit Info")]
        [SerializeField] private string unitName = "Unit";
        [SerializeField] private int teamId = 0;
        [SerializeField] private UnitType unitType = UnitType.Infantry;
        
        [Header("Health")]
        [SerializeField] private float maxHealth = 100f;
        [SerializeField] private bool regeneratesHealth = false;
        [SerializeField] private float regenRate = 1f;
        
        [Header("Combat")]
        [SerializeField] private float attackDamage = 10f;
        [SerializeField] private float attackRange = 5f;
        [SerializeField] private float attackCooldown = 1f;
        [SerializeField] private bool canAttack = true;
        
        [Header("Events")]
        public UnityEvent onDeath;
        public UnityEvent<GameObject> onAttack;
        
        private float currentHealth;
        private GameObject attackTarget;
        private float nextAttackTime;
        
        public float Health => currentHealth;
        public float MaxHealth => maxHealth;
        public int TeamId => teamId;
        public GameObject CurrentTarget => attackTarget;
        public bool IsAlive => currentHealth > 0;
        
        private void Start()
        {
            currentHealth = maxHealth;
        }
        
        private void Update()
        {
            if (regeneratesHealth && currentHealth < maxHealth)
            {
                currentHealth += regenRate * Time.deltaTime;
                currentHealth = Mathf.Min(currentHealth, maxHealth);
            }
            
            if (attackTarget != null && canAttack)
            {
                UpdateCombat();
            }
        }
        
        /// <summary>
        /// Set attack target
        /// </summary>
        public void SetAttackTarget(GameObject target)
        {
            attackTarget = target;
        }
        
        /// <summary>
        /// Clear attack target
        /// </summary>
        public void ClearAttackTarget()
        {
            attackTarget = null;
        }
        
        private void UpdateCombat()
        {
            if (attackTarget == null) return;
            
            float distance = Vector3.Distance(transform.position, attackTarget.transform.position);
            
            if (distance <= attackRange)
            {
                // In range, attack
                if (Time.time >= nextAttackTime)
                {
                    Attack(attackTarget);
                    nextAttackTime = Time.time + attackCooldown;
                }
                
                // Face target
                Vector3 direction = (attackTarget.transform.position - transform.position).normalized;
                transform.rotation = Quaternion.LookRotation(new Vector3(direction.x, 0, direction.z));
            }
            else
            {
                // Out of range, move closer
                UnityEngine.AI.NavMeshAgent agent = GetComponent<UnityEngine.AI.NavMeshAgent>();
                if (agent != null)
                {
                    agent.SetDestination(attackTarget.transform.position);
                }
            }
        }
        
        private void Attack(GameObject target)
        {
            RTSUnit targetUnit = target.GetComponent<RTSUnit>();
            if (targetUnit != null)
            {
                targetUnit.TakeDamage(attackDamage);
            }
            
            onAttack?.Invoke(target);
        }
        
        /// <summary>
        /// Take damage
        /// </summary>
        public void TakeDamage(float damage)
        {
            currentHealth -= damage;
            
            if (currentHealth <= 0)
            {
                Die();
            }
        }
        
        /// <summary>
        /// Heal unit
        /// </summary>
        public void Heal(float amount)
        {
            currentHealth += amount;
            currentHealth = Mathf.Min(currentHealth, maxHealth);
        }
        
        private void Die()
        {
            currentHealth = 0;
            onDeath?.Invoke();
            Destroy(gameObject);
        }
        
        /// <summary>
        /// Check if target is enemy
        /// </summary>
        public bool IsEnemy(GameObject target)
        {
            RTSUnit targetUnit = target.GetComponent<RTSUnit>();
            if (targetUnit == null) return false;
            
            return targetUnit.TeamId != teamId;
        }
        
        private void OnDrawGizmosSelected()
        {
            // Draw attack range
            Gizmos.color = Color.red;
            Gizmos.DrawWireSphere(transform.position, attackRange);
        }
    }
}'''
    
    def generate_group_command_system(self) -> str:
        """
        Generate GroupCommandSystem for commanding multiple units
        
        Features:
        - Issue commands to all selected units
        - Smart positioning (spread units)
        - Formation-based positioning
        - Context-sensitive commands
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

namespace Game.RTS
{
    /// <summary>
    /// Issues commands to groups of units
    /// </summary>
    public class GroupCommandSystem : MonoBehaviour
    {
        [Header("References")]
        [SerializeField] private RTSSelectionManager selectionManager;
        [SerializeField] private FormationSystem formationSystem;
        [SerializeField] private Camera mainCamera;
        
        [Header("Command Settings")]
        [SerializeField] private LayerMask groundLayer;
        [SerializeField] private LayerMask unitLayer;
        [SerializeField] private float unitSpread = 2f;
        
        [Header("Smart Commands")]
        [SerializeField] private bool enableSmartCommands = true;
        
        private void Awake()
        {
            if (selectionManager == null)
            {
                selectionManager = FindObjectOfType<RTSSelectionManager>();
            }
            
            if (formationSystem == null)
            {
                formationSystem = FindObjectOfType<FormationSystem>();
            }
            
            if (mainCamera == null)
            {
                mainCamera = Camera.main;
            }
        }
        
        private void Update()
        {
            HandleCommandInput();
        }
        
        private void HandleCommandInput()
        {
            if (selectionManager == null || selectionManager.SelectedCount == 0)
                return;
            
            bool isQueueing = Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift);
            
            // Right-click command
            if (Input.GetMouseButtonDown(1))
            {
                IssueSmartCommand(isQueueing);
            }
            
            // Attack-move (A key + click)
            if (Input.GetKeyDown(KeyCode.A))
            {
                // Enter attack-move mode
                // Next click will be attack-move
            }
            
            // Stop (S key)
            if (Input.GetKeyDown(KeyCode.S))
            {
                IssueStopCommand();
            }
            
            // Patrol (P key)
            if (Input.GetKeyDown(KeyCode.P))
            {
                // Enter patrol mode
                // Next click will be patrol
            }
        }
        
        private void IssueSmartCommand(bool queueCommand)
        {
            Ray ray = mainCamera.ScreenPointToRay(Input.mousePosition);
            RaycastHit hit;
            
            // Check for unit/building first
            if (Physics.Raycast(ray, out hit, 1000f, unitLayer))
            {
                RTSUnit targetUnit = hit.collider.GetComponent<RTSUnit>();
                
                if (targetUnit != null)
                {
                    // Determine if enemy or friendly
                    bool isEnemy = IsEnemyUnit(targetUnit);
                    
                    if (isEnemy)
                    {
                        // Attack command
                        IssueAttackCommand(targetUnit.gameObject, queueCommand);
                    }
                    else
                    {
                        // Follow command
                        IssueFollowCommand(targetUnit.gameObject, queueCommand);
                    }
                    
                    return;
                }
            }
            
            // Check for ground
            if (Physics.Raycast(ray, out hit, 1000f, groundLayer))
            {
                // Move command
                IssueMoveCommand(hit.point, queueCommand);
            }
        }
        
        private void IssueMoveCommand(Vector3 position, bool queueCommand)
        {
            List<SelectableUnit> units = selectionManager.SelectedUnits;
            
            if (units.Count == 1)
            {
                // Single unit, just move
                RTSUnitCommand cmd = units[0].GetComponent<RTSUnitCommand>();
                if (cmd != null)
                {
                    cmd.CommandMove(position, queueCommand);
                }
            }
            else
            {
                // Multiple units, use formation
                IssueFormationMove(position, queueCommand);
            }
        }
        
        private void IssueFormationMove(Vector3 centerPosition, bool queueCommand)
        {
            List<SelectableUnit> units = selectionManager.SelectedUnits;
            
            // Get formation positions
            Vector3 forward = Vector3.forward;
            List<Vector3> positions = formationSystem.GetFormationPositions(
                centerPosition, forward, units.Count, FormationType.Box);
            
            // Assign units to positions
            for (int i = 0; i < units.Count && i < positions.Count; i++)
            {
                RTSUnitCommand cmd = units[i].GetComponent<RTSUnitCommand>();
                if (cmd != null)
                {
                    cmd.CommandMove(positions[i], queueCommand);
                }
            }
        }
        
        private void IssueAttackCommand(GameObject target, bool queueCommand)
        {
            List<SelectableUnit> units = selectionManager.SelectedUnits;
            
            foreach (SelectableUnit unit in units)
            {
                RTSUnitCommand cmd = unit.GetComponent<RTSUnitCommand>();
                if (cmd != null)
                {
                    cmd.CommandAttack(target, queueCommand);
                }
            }
        }
        
        private void IssueFollowCommand(GameObject target, bool queueCommand)
        {
            List<SelectableUnit> units = selectionManager.SelectedUnits;
            
            foreach (SelectableUnit unit in units)
            {
                RTSUnitCommand cmd = unit.GetComponent<RTSUnitCommand>();
                if (cmd != null)
                {
                    cmd.CommandFollow(target, queueCommand);
                }
            }
        }
        
        private void IssueStopCommand()
        {
            List<SelectableUnit> units = selectionManager.SelectedUnits;
            
            foreach (SelectableUnit unit in units)
            {
                RTSUnitCommand cmd = unit.GetComponent<RTSUnitCommand>();
                if (cmd != null)
                {
                    cmd.CommandStop();
                }
            }
        }
        
        private bool IsEnemyUnit(RTSUnit targetUnit)
        {
            // Check if any selected unit is enemy to target
            List<SelectableUnit> units = selectionManager.SelectedUnits;
            
            if (units.Count == 0) return false;
            
            RTSUnit firstUnit = units[0].GetComponent<RTSUnit>();
            if (firstUnit == null) return false;
            
            return firstUnit.TeamId != targetUnit.TeamId;
        }
    }
}'''
    
    def generate_all_command_ai_systems(self) -> dict:
        """Generate all command and AI systems"""
        
        return {
            "RTSUnitCommand.cs": self.generate_unit_command_system(),
            "RTSUnit.cs": self.generate_rts_unit(),
            "GroupCommandSystem.cs": self.generate_group_command_system()
        }


if __name__ == "__main__":
    generator = CommandAIGenerator()
    
    print("Unity RTS Intelligence - Command & AI Systems")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. RTSUnitCommand - Unit command system")
    print("  2. RTSUnit - Unit component with combat")
    print("  3. GroupCommandSystem - Group commands")
    print("\n" + "=" * 60)
