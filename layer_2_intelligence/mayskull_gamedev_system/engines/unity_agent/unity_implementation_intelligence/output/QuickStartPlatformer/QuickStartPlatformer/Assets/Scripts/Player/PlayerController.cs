using UnityEngine;
using System.Collections;
using UnityEngine.InputSystem;

namespace GameProject.Player
{
    [RequireComponent(typeof(Rigidbody2D))]
    [RequireComponent(typeof(Animator))]
    public class PlayerController : MonoBehaviour
    {
    [Header("Movement")]
    [SerializeField] private float moveSpeed = 5.0f;
    [SerializeField] private float acceleration = 10f;
    
    [Header("Jump")]
    [SerializeField] private float jumpForce = 12.0f;
    [SerializeField] private float gravity = 19.6f;
    [SerializeField] private LayerMask groundLayer;
    [SerializeField] private Transform groundCheck;
    [SerializeField] private float groundCheckRadius = 0.2f;
    
    [Header("Dash")]
    [SerializeField] private float dashDistance = 5f;
    [SerializeField] private float dashDuration = 0.2f;
    [SerializeField] private float dashCooldown = 1f;
    
    [Header("Combat")]
    [SerializeField] private float attackRange = 1.5f;
    [SerializeField] private int attackDamage = 10;
    [SerializeField] private LayerMask enemyLayer;
    
    // Components
    private Rigidbody2D rb;
    private Animator animator;
    
    // State
    private Vector2 moveInput;
    private Vector2 velocity;
    private bool isGrounded;
    private bool isDashing;
    private float lastDashTime;
        
    private void Awake()
    {
        rb = GetComponent<Rigidbody2D>();
        animator = GetComponent<Animator>();
    }
    private void Update()
    {
        isGrounded = Physics2D.OverlapCircle(groundCheck.position, groundCheckRadius, groundLayer);
        
        // Update animator parameters
        animator.SetFloat("Speed", Mathf.Abs(velocity.x));
        animator.SetBool("IsGrounded", isGrounded);
    }
    private void FixedUpdate()
    {
        if (isDashing) return;
        
        // Horizontal movement with acceleration
        float targetVelocityX = moveInput.x * moveSpeed;
        velocity.x = Mathf.MoveTowards(velocity.x, targetVelocityX, acceleration * Time.fixedDeltaTime);
        
        // Gravity
        if (!isGrounded)
        {
            velocity.y -= gravity * Time.fixedDeltaTime;
        }
        
        rb.velocity = velocity;
    }
    // Input System callbacks
    public void OnMove(InputAction.CallbackContext context)
    {
        moveInput = context.ReadValue<Vector2>();
    }
    
    public void OnJump(InputAction.CallbackContext context)
    {
        if (context.performed && isGrounded)
        {
            velocity.y = jumpForce;
        }
    }
    
    public void OnDash(InputAction.CallbackContext context)
    {
        if (context.performed && !isDashing && Time.time > lastDashTime + dashCooldown)
        {
            StartCoroutine(DashCoroutine());
        }
    }
    
    public void OnAttack(InputAction.CallbackContext context)
    {
        if (context.performed)
        {
            PerformAttack();
        }
    }
    private IEnumerator DashCoroutine()
    {
        isDashing = true;
        lastDashTime = Time.time;
        
        float dashDirection = transform.localScale.x;
        float dashSpeed = dashDistance / dashDuration;
        
        float elapsed = 0f;
        while (elapsed < dashDuration)
        {
            rb.velocity = new Vector2(dashSpeed * dashDirection, 0f);
            elapsed += Time.deltaTime;
            yield return null;
        }
        
        isDashing = false;
    }
    private void PerformAttack()
    {
        animator.SetTrigger("Attack");
        
        Vector2 attackPoint = (Vector2)transform.position + Vector2.right * transform.localScale.x * attackRange * 0.5f;
        Collider2D[] hits = Physics2D.OverlapCircleAll(attackPoint, attackRange * 0.5f, enemyLayer);
        
        foreach (Collider2D hit in hits)
        {
            if (hit.TryGetComponent<IDamageable>(out var damageable))
            {
                damageable.TakeDamage(attackDamage);
            }
        }
    }
    private void OnDrawGizmosSelected()
    {
        // Ground check
        if (groundCheck != null)
        {
            Gizmos.color = Color.green;
            Gizmos.DrawWireSphere(groundCheck.position, groundCheckRadius);
        }
        
        // Attack range
        Gizmos.color = Color.red;
        Vector2 attackPoint = (Vector2)transform.position + Vector2.right * transform.localScale.x * attackRange * 0.5f;
        Gizmos.DrawWireSphere(attackPoint, attackRange * 0.5f);
    }
    }
}