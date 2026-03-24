"""
Unity C# Code Generator

Generates Unity MonoBehaviour scripts from game design concepts.
Based on Unity 6 and modern C# patterns.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass


@dataclass
class UnityScript:
    """Represents a Unity C# script"""
    filename: str
    namespace: str
    class_name: str
    base_class: str
    code: str
    dependencies: List[str]
    
    def get_full_code(self) -> str:
        """Get complete script with using statements"""
        usings = "\n".join([f"using {dep};" for dep in self.dependencies])
        return f"{usings}\n\n{self.code}"


class CSharpGenerator:
    """Generates Unity C# scripts from design patterns"""
    
    def __init__(self):
        self.indent = "    "
        
    def generate_player_controller(
        self,
        mechanics: List[str],
        input_type: str = "new",
        movement_speed: float = 5.0,
        jump_force: float = 12.0
    ) -> UnityScript:
        """Generate player controller MonoBehaviour"""
        
        has_jump = "jump" in str(mechanics).lower()
        has_dash = "dash" in str(mechanics).lower()
        has_attack = "attack" in str(mechanics).lower() or "combat" in str(mechanics).lower()
        
        dependencies = [
            "UnityEngine",
            "System.Collections"
        ]
        
        if input_type == "new":
            dependencies.append("UnityEngine.InputSystem")
        
        # Build class body
        fields = [
            f"{self.indent}[Header(\"Movement\")]",
            f"{self.indent}[SerializeField] private float moveSpeed = {movement_speed}f;",
            f"{self.indent}[SerializeField] private float acceleration = 10f;",
        ]
        
        if has_jump:
            fields.extend([
                f"{self.indent}",
                f"{self.indent}[Header(\"Jump\")]",
                f"{self.indent}[SerializeField] private float jumpForce = {jump_force}f;",
                f"{self.indent}[SerializeField] private float gravity = 19.6f;",
                f"{self.indent}[SerializeField] private LayerMask groundLayer;",
                f"{self.indent}[SerializeField] private Transform groundCheck;",
                f"{self.indent}[SerializeField] private float groundCheckRadius = 0.2f;",
            ])
        
        if has_dash:
            fields.extend([
                f"{self.indent}",
                f"{self.indent}[Header(\"Dash\")]",
                f"{self.indent}[SerializeField] private float dashDistance = 5f;",
                f"{self.indent}[SerializeField] private float dashDuration = 0.2f;",
                f"{self.indent}[SerializeField] private float dashCooldown = 1f;",
            ])
        
        if has_attack:
            fields.extend([
                f"{self.indent}",
                f"{self.indent}[Header(\"Combat\")]",
                f"{self.indent}[SerializeField] private float attackRange = 1.5f;",
                f"{self.indent}[SerializeField] private int attackDamage = 10;",
                f"{self.indent}[SerializeField] private LayerMask enemyLayer;",
            ])
        
        # Private fields
        fields.extend([
            f"{self.indent}",
            f"{self.indent}// Components",
            f"{self.indent}private Rigidbody2D rb;",
            f"{self.indent}private Animator animator;",
            f"{self.indent}",
            f"{self.indent}// State",
            f"{self.indent}private Vector2 moveInput;",
            f"{self.indent}private Vector2 velocity;",
        ])
        
        if has_jump:
            fields.append(f"{self.indent}private bool isGrounded;")
        if has_dash:
            fields.extend([
                f"{self.indent}private bool isDashing;",
                f"{self.indent}private float lastDashTime;",
            ])
        
        # Methods
        methods = []
        
        # Awake
        awake = [
            f"{self.indent}private void Awake()",
            f"{self.indent}{{",
            f"{self.indent}{self.indent}rb = GetComponent<Rigidbody2D>();",
            f"{self.indent}{self.indent}animator = GetComponent<Animator>();",
            f"{self.indent}}}"
        ]
        methods.append("\n".join(awake))
        
        # Update
        update_body = []
        if has_jump:
            update_body.extend([
                f"{self.indent}{self.indent}isGrounded = Physics2D.OverlapCircle(groundCheck.position, groundCheckRadius, groundLayer);",
                f"{self.indent}{self.indent}",
            ])
        
        update_body.extend([
            f"{self.indent}{self.indent}// Update animator parameters",
            f"{self.indent}{self.indent}animator.SetFloat(\"Speed\", Mathf.Abs(velocity.x));",
        ])
        
        if has_jump:
            update_body.append(f"{self.indent}{self.indent}animator.SetBool(\"IsGrounded\", isGrounded);")
        
        update = [
            f"{self.indent}private void Update()",
            f"{self.indent}{{",
            *update_body,
            f"{self.indent}}}"
        ]
        methods.append("\n".join(update))
        
        # FixedUpdate (movement)
        fixed_update_body = [
            f"{self.indent}{self.indent}if (isDashing) return;",
            f"{self.indent}{self.indent}",
            f"{self.indent}{self.indent}// Horizontal movement with acceleration",
            f"{self.indent}{self.indent}float targetVelocityX = moveInput.x * moveSpeed;",
            f"{self.indent}{self.indent}velocity.x = Mathf.MoveTowards(velocity.x, targetVelocityX, acceleration * Time.fixedDeltaTime);",
        ] if has_dash else [
            f"{self.indent}{self.indent}// Horizontal movement with acceleration",
            f"{self.indent}{self.indent}float targetVelocityX = moveInput.x * moveSpeed;",
            f"{self.indent}{self.indent}velocity.x = Mathf.MoveTowards(velocity.x, targetVelocityX, acceleration * Time.fixedDeltaTime);",
        ]
        
        if has_jump:
            fixed_update_body.extend([
                f"{self.indent}{self.indent}",
                f"{self.indent}{self.indent}// Gravity",
                f"{self.indent}{self.indent}if (!isGrounded)",
                f"{self.indent}{self.indent}{{",
                f"{self.indent}{self.indent}{self.indent}velocity.y -= gravity * Time.fixedDeltaTime;",
                f"{self.indent}{self.indent}}}",
            ])
        
        fixed_update_body.extend([
            f"{self.indent}{self.indent}",
            f"{self.indent}{self.indent}rb.velocity = velocity;",
        ])
        
        fixed_update = [
            f"{self.indent}private void FixedUpdate()",
            f"{self.indent}{{",
            *fixed_update_body,
            f"{self.indent}}}"
        ]
        methods.append("\n".join(fixed_update))
        
        # Input handlers
        if input_type == "new":
            # New Input System
            input_methods = [
                f"{self.indent}// Input System callbacks",
                f"{self.indent}public void OnMove(InputAction.CallbackContext context)",
                f"{self.indent}{{",
                f"{self.indent}{self.indent}moveInput = context.ReadValue<Vector2>();",
                f"{self.indent}}}",
            ]
            
            if has_jump:
                input_methods.extend([
                    f"{self.indent}",
                    f"{self.indent}public void OnJump(InputAction.CallbackContext context)",
                    f"{self.indent}{{",
                    f"{self.indent}{self.indent}if (context.performed && isGrounded)",
                    f"{self.indent}{self.indent}{{",
                    f"{self.indent}{self.indent}{self.indent}velocity.y = jumpForce;",
                    f"{self.indent}{self.indent}}}",
                    f"{self.indent}}}",
                ])
            
            if has_dash:
                input_methods.extend([
                    f"{self.indent}",
                    f"{self.indent}public void OnDash(InputAction.CallbackContext context)",
                    f"{self.indent}{{",
                    f"{self.indent}{self.indent}if (context.performed && !isDashing && Time.time > lastDashTime + dashCooldown)",
                    f"{self.indent}{self.indent}{{",
                    f"{self.indent}{self.indent}{self.indent}StartCoroutine(DashCoroutine());",
                    f"{self.indent}{self.indent}}}",
                    f"{self.indent}}}",
                ])
            
            if has_attack:
                input_methods.extend([
                    f"{self.indent}",
                    f"{self.indent}public void OnAttack(InputAction.CallbackContext context)",
                    f"{self.indent}{{",
                    f"{self.indent}{self.indent}if (context.performed)",
                    f"{self.indent}{self.indent}{{",
                    f"{self.indent}{self.indent}{self.indent}PerformAttack();",
                    f"{self.indent}{self.indent}}}",
                    f"{self.indent}}}",
                ])
            
            methods.append("\n".join(input_methods))
        
        # Dash coroutine
        if has_dash:
            dash_coroutine = [
                f"{self.indent}private IEnumerator DashCoroutine()",
                f"{self.indent}{{",
                f"{self.indent}{self.indent}isDashing = true;",
                f"{self.indent}{self.indent}lastDashTime = Time.time;",
                f"{self.indent}{self.indent}",
                f"{self.indent}{self.indent}float dashDirection = transform.localScale.x;",
                f"{self.indent}{self.indent}float dashSpeed = dashDistance / dashDuration;",
                f"{self.indent}{self.indent}",
                f"{self.indent}{self.indent}float elapsed = 0f;",
                f"{self.indent}{self.indent}while (elapsed < dashDuration)",
                f"{self.indent}{self.indent}{{",
                f"{self.indent}{self.indent}{self.indent}rb.velocity = new Vector2(dashSpeed * dashDirection, 0f);",
                f"{self.indent}{self.indent}{self.indent}elapsed += Time.deltaTime;",
                f"{self.indent}{self.indent}{self.indent}yield return null;",
                f"{self.indent}{self.indent}}}",
                f"{self.indent}{self.indent}",
                f"{self.indent}{self.indent}isDashing = false;",
                f"{self.indent}}}",
            ]
            methods.append("\n".join(dash_coroutine))
        
        # Attack method
        if has_attack:
            attack_method = [
                f"{self.indent}private void PerformAttack()",
                f"{self.indent}{{",
                f"{self.indent}{self.indent}animator.SetTrigger(\"Attack\");",
                f"{self.indent}{self.indent}",
                f"{self.indent}{self.indent}Vector2 attackPoint = (Vector2)transform.position + Vector2.right * transform.localScale.x * attackRange * 0.5f;",
                f"{self.indent}{self.indent}Collider2D[] hits = Physics2D.OverlapCircleAll(attackPoint, attackRange * 0.5f, enemyLayer);",
                f"{self.indent}{self.indent}",
                f"{self.indent}{self.indent}foreach (Collider2D hit in hits)",
                f"{self.indent}{self.indent}{{",
                f"{self.indent}{self.indent}{self.indent}if (hit.TryGetComponent<IDamageable>(out var damageable))",
                f"{self.indent}{self.indent}{self.indent}{{",
                f"{self.indent}{self.indent}{self.indent}{self.indent}damageable.TakeDamage(attackDamage);",
                f"{self.indent}{self.indent}{self.indent}}}",
                f"{self.indent}{self.indent}}}",
                f"{self.indent}}}",
            ]
            methods.append("\n".join(attack_method))
        
        # Gizmos for debugging
        gizmos = [
            f"{self.indent}private void OnDrawGizmosSelected()",
            f"{self.indent}{{",
        ]
        if has_jump:
            gizmos.extend([
                f"{self.indent}{self.indent}// Ground check",
                f"{self.indent}{self.indent}if (groundCheck != null)",
                f"{self.indent}{self.indent}{{",
                f"{self.indent}{self.indent}{self.indent}Gizmos.color = Color.green;",
                f"{self.indent}{self.indent}{self.indent}Gizmos.DrawWireSphere(groundCheck.position, groundCheckRadius);",
                f"{self.indent}{self.indent}}}",
            ])
        if has_attack:
            gizmos.extend([
                f"{self.indent}{self.indent}",
                f"{self.indent}{self.indent}// Attack range",
                f"{self.indent}{self.indent}Gizmos.color = Color.red;",
                f"{self.indent}{self.indent}Vector2 attackPoint = (Vector2)transform.position + Vector2.right * transform.localScale.x * attackRange * 0.5f;",
                f"{self.indent}{self.indent}Gizmos.DrawWireSphere(attackPoint, attackRange * 0.5f);",
            ])
        gizmos.append(f"{self.indent}}}")
        methods.append("\n".join(gizmos))
        
        # Build full class
        class_body = [
            "namespace GameProject.Player",
            "{",
            f"{self.indent}[RequireComponent(typeof(Rigidbody2D))]",
            f"{self.indent}[RequireComponent(typeof(Animator))]",
            f"{self.indent}public class PlayerController : MonoBehaviour",
            f"{self.indent}{{",
            *fields,
            f"{self.indent}{self.indent}",
            *[f"{self.indent}{self.indent}{line}" if not line.startswith(self.indent) else line for method in methods for line in method.split('\n')],
            f"{self.indent}}}",
            "}"
        ]
        
        code = "\n".join(class_body)
        
        return UnityScript(
            filename="PlayerController.cs",
            namespace="GameProject.Player",
            class_name="PlayerController",
            base_class="MonoBehaviour",
            code=code,
            dependencies=dependencies
        )
    
    def generate_enemy_ai(
        self,
        behavior_type: str = "patrol",
        detection_range: float = 5.0,
        attack_range: float = 1.5
    ) -> UnityScript:
        """Generate enemy AI controller"""
        
        dependencies = [
            "UnityEngine",
            "UnityEngine.AI",
            "System.Collections"
        ]
        
        code = f"""namespace GameProject.Enemies
{{
    [RequireComponent(typeof(NavMeshAgent))]
    public class EnemyAI : MonoBehaviour
    {{
        [Header("Detection")]
        [SerializeField] private float detectionRange = {detection_range}f;
        [SerializeField] private float attackRange = {attack_range}f;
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
        {{
            agent = GetComponent<NavMeshAgent>();
            animator = GetComponent<Animator>();
            
            // 2D setup
            agent.updateRotation = false;
            agent.updateUpAxis = false;
        }}
        
        private void Start()
        {{
            player = GameObject.FindGameObjectWithTag("Player")?.transform;
            
            if (patrolPoints.Length > 0)
            {{
                StartCoroutine(PatrolRoutine());
            }}
        }}
        
        private void Update()
        {{
            if (player == null) return;
            
            float distanceToPlayer = Vector3.Distance(transform.position, player.position);
            
            // State machine
            if (distanceToPlayer <= attackRange)
            {{
                AttackState();
            }}
            else if (distanceToPlayer <= detectionRange)
            {{
                ChaseState();
            }}
            else if (isPatrolling)
            {{
                // Handled by coroutine
            }}
            
            // Update animator
            animator.SetFloat("Speed", agent.velocity.magnitude);
        }}
        
        private void ChaseState()
        {{
            isPatrolling = false;
            agent.isStopped = false;
            agent.SetDestination(player.position);
        }}
        
        private void AttackState()
        {{
            agent.isStopped = true;
            
            // Face player
            Vector3 direction = (player.position - transform.position).normalized;
            if (direction.x != 0)
            {{
                transform.localScale = new Vector3(Mathf.Sign(direction.x), 1, 1);
            }}
            
            if (Time.time > lastAttackTime + attackCooldown)
            {{
                PerformAttack();
                lastAttackTime = Time.time;
            }}
        }}
        
        private void PerformAttack()
        {{
            animator.SetTrigger("Attack");
            
            if (player.TryGetComponent<IDamageable>(out var damageable))
            {{
                damageable.TakeDamage(damage);
            }}
        }}
        
        private IEnumerator PatrolRoutine()
        {{
            while (true)
            {{
                if (isPatrolling && patrolPoints.Length > 0)
                {{
                    agent.isStopped = false;
                    agent.SetDestination(patrolPoints[currentPatrolIndex].position);
                    
                    // Wait until reached
                    while (agent.remainingDistance > agent.stoppingDistance)
                    {{
                        yield return null;
                    }}
                    
                    yield return new WaitForSeconds(patrolWaitTime);
                    
                    currentPatrolIndex = (currentPatrolIndex + 1) % patrolPoints.Length;
                }}
                else
                {{
                    yield return null;
                }}
            }}
        }}
        
        private void OnDrawGizmosSelected()
        {{
            // Detection range
            Gizmos.color = Color.yellow;
            Gizmos.DrawWireSphere(transform.position, detectionRange);
            
            // Attack range
            Gizmos.color = Color.red;
            Gizmos.DrawWireSphere(transform.position, attackRange);
        }}
    }}
}}"""
        
        return UnityScript(
            filename="EnemyAI.cs",
            namespace="GameProject.Enemies",
            class_name="EnemyAI",
            base_class="MonoBehaviour",
            code=code,
            dependencies=dependencies
        )
    
    def generate_health_system(self, max_health: int = 100) -> UnityScript:
        """Generate health system interface and implementation"""
        
        dependencies = [
            "UnityEngine",
            "UnityEngine.Events",
            "System"
        ]
        
        code = f"""namespace GameProject.Combat
{{
    // Interface for anything that can take damage
    public interface IDamageable
    {{
        void TakeDamage(int damage);
        void Heal(int amount);
        bool IsDead {{ get; }}
    }}
    
    public class HealthSystem : MonoBehaviour, IDamageable
    {{
        [Header("Health")]
        [SerializeField] private int maxHealth = {max_health};
        [SerializeField] private bool destroyOnDeath = true;
        [SerializeField] private float deathDelay = 0f;
        
        [Header("Events")]
        public UnityEvent<int> OnHealthChanged;
        public UnityEvent OnDeath;
        public UnityEvent<int> OnDamageTaken;
        public UnityEvent<int> OnHealed;
        
        private int currentHealth;
        private bool isDead;
        
        public int CurrentHealth => currentHealth;
        public int MaxHealth => maxHealth;
        public float HealthPercent => (float)currentHealth / maxHealth;
        public bool IsDead => isDead;
        
        private void Awake()
        {{
            currentHealth = maxHealth;
        }}
        
        public void TakeDamage(int damage)
        {{
            if (isDead) return;
            
            damage = Mathf.Max(0, damage);
            currentHealth -= damage;
            currentHealth = Mathf.Max(0, currentHealth);
            
            OnHealthChanged?.Invoke(currentHealth);
            OnDamageTaken?.Invoke(damage);
            
            if (currentHealth <= 0)
            {{
                Die();
            }}
        }}
        
        public void Heal(int amount)
        {{
            if (isDead) return;
            
            amount = Mathf.Max(0, amount);
            currentHealth += amount;
            currentHealth = Mathf.Min(maxHealth, currentHealth);
            
            OnHealthChanged?.Invoke(currentHealth);
            OnHealed?.Invoke(amount);
        }}
        
        private void Die()
        {{
            if (isDead) return;
            
            isDead = true;
            OnDeath?.Invoke();
            
            // Disable physics
            if (TryGetComponent<Rigidbody2D>(out var rb))
            {{
                rb.simulated = false;
            }}
            
            // Disable colliders
            foreach (var collider in GetComponents<Collider2D>())
            {{
                collider.enabled = false;
            }}
            
            if (destroyOnDeath)
            {{
                Destroy(gameObject, deathDelay);
            }}
        }}
        
        public void SetMaxHealth(int newMaxHealth)
        {{
            maxHealth = newMaxHealth;
            currentHealth = Mathf.Min(currentHealth, maxHealth);
            OnHealthChanged?.Invoke(currentHealth);
        }}
    }}
}}"""
        
        return UnityScript(
            filename="HealthSystem.cs",
            namespace="GameProject.Combat",
            class_name="HealthSystem",
            base_class="MonoBehaviour",
            code=code,
            dependencies=dependencies
        )
    
    def generate_scriptable_object(
        self,
        class_name: str,
        properties: Dict[str, str],
        menu_name: str
    ) -> UnityScript:
        """Generate ScriptableObject for data storage"""
        
        dependencies = ["UnityEngine"]
        
        # Build property declarations
        prop_lines = []
        for prop_name, prop_type in properties.items():
            prop_lines.append(f"{self.indent}{self.indent}public {prop_type} {prop_name};")
        
        code = f"""namespace GameProject.Data
{{
    [CreateAssetMenu(fileName = "{class_name}", menuName = "{menu_name}")]
    public class {class_name} : ScriptableObject
    {{
{chr(10).join(prop_lines)}
    }}
}}"""
        
        return UnityScript(
            filename=f"{class_name}.cs",
            namespace="GameProject.Data",
            class_name=class_name,
            base_class="ScriptableObject",
            code=code,
            dependencies=dependencies
        )
