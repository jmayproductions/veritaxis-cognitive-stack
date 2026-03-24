"""
Unity Combat System Intelligence - Weapon & Projectile Generator
Module #177

Generates weapon attack systems and projectile mechanics.
"""


class WeaponProjectileGenerator:
    """Generator for weapon and projectile systems"""
    
    def generate_weapon_system(self) -> str:
        """
        Generate Weapon System
        
        Handles melee and ranged weapon attacks with combos
        """
        return '''using UnityEngine;
using UnityEngine.Events;
using System;
using System.Collections.Generic;

/// <summary>
/// Weapon System - Handles melee and ranged weapon attacks with combos
/// Part of Module #177: Unity Combat System Intelligence
/// </summary>
public class WeaponSystem : MonoBehaviour
{
    [Header("Weapon Settings")]
    [SerializeField] private WeaponData equippedWeapon;
    [SerializeField] private Transform weaponPoint; // Where weapon is held
    [SerializeField] private Transform projectileSpawnPoint;
    
    [Header("Attack State")]
    [SerializeField] private bool isAttacking = false;
    [SerializeField] private float attackCooldown = 0f;
    [SerializeField] private int currentComboStep = 0;
    [SerializeField] private float comboResetTimer = 0f;
    
    [Header("Hit Detection")]
    [SerializeField] private LayerMask hitLayers;
    [SerializeField] private float meleeRange = 2f;
    [SerializeField] private float meleeRadius = 0.5f;
    [SerializeField] private bool debugDrawHitbox = true;
    
    [Header("Effects")]
    [SerializeField] private GameObject slashEffect;
    [SerializeField] private GameObject impactEffect;
    
    // Events
    public event Action<WeaponData> OnAttackStart;
    public event Action<WeaponData> OnAttackHit;
    public event Action<WeaponData> OnAttackEnd;
    public event Action<int> OnComboStep; // combo step number
    
    private DamageSystem damageSystem;
    private List<GameObject> hitTargets = new List<GameObject>();
    
    private void Awake()
    {
        damageSystem = GetComponent<DamageSystem>();
    }
    
    private void Update()
    {
        // Update cooldown
        if (attackCooldown > 0f)
        {
            attackCooldown -= Time.deltaTime;
        }
        
        // Update combo reset timer
        if (comboResetTimer > 0f)
        {
            comboResetTimer -= Time.deltaTime;
            
            if (comboResetTimer <= 0f)
            {
                ResetCombo();
            }
        }
    }
    
    /// <summary>
    /// Perform attack
    /// </summary>
    public void Attack()
    {
        if (equippedWeapon == null)
        {
            Debug.LogWarning("No weapon equipped!");
            return;
        }
        
        if (isAttacking || attackCooldown > 0f)
        {
            return;
        }
        
        // Start attack
        isAttacking = true;
        attackCooldown = equippedWeapon.attackSpeed;
        hitTargets.Clear();
        
        OnAttackStart?.Invoke(equippedWeapon);
        
        // Handle combo
        if (equippedWeapon.hasCombo && equippedWeapon.comboAttacks.Count > 0)
        {
            PerformComboAttack();
        }
        else
        {
            PerformBasicAttack();
        }
        
        // Reset combo timer
        comboResetTimer = equippedWeapon.comboResetTime;
        
        // Register combat action
        CombatManager.Instance?.RegisterCombatAction();
    }
    
    /// <summary>
    /// Perform basic attack
    /// </summary>
    private void PerformBasicAttack()
    {
        if (equippedWeapon.weaponType == WeaponType.Melee)
        {
            PerformMeleeAttack();
        }
        else if (equippedWeapon.weaponType == WeaponType.Ranged)
        {
            FireProjectile();
        }
        
        // Play animation
        Animator animator = GetComponent<Animator>();
        animator?.SetTrigger("Attack");
        
        // Play sound
        if (equippedWeapon.attackSound != null)
        {
            AudioSource.PlayClipAtPoint(equippedWeapon.attackSound, transform.position);
        }
        
        // Spawn slash effect
        if (slashEffect != null)
        {
            Instantiate(slashEffect, weaponPoint.position, weaponPoint.rotation);
        }
        
        isAttacking = false;
        OnAttackEnd?.Invoke(equippedWeapon);
    }
    
    /// <summary>
    /// Perform combo attack
    /// </summary>
    private void PerformComboAttack()
    {
        if (currentComboStep >= equippedWeapon.comboAttacks.Count)
        {
            ResetCombo();
        }
        
        var comboAttack = equippedWeapon.comboAttacks[currentComboStep];
        
        // Apply combo damage multiplier
        if (damageSystem != null)
        {
            float originalMultiplier = damageSystem.GetDamageMultiplier();
            damageSystem.SetDamageMultiplier(originalMultiplier * comboAttack.damageMultiplier);
        }
        
        // Perform attack
        if (equippedWeapon.weaponType == WeaponType.Melee)
        {
            PerformMeleeAttack();
        }
        else if (equippedWeapon.weaponType == WeaponType.Ranged)
        {
            // Fire multiple projectiles if specified
            for (int i = 0; i < comboAttack.projectileCount; i++)
            {
                FireProjectile();
            }
        }
        
        // Play combo animation
        Animator animator = GetComponent<Animator>();
        animator?.SetTrigger($"Combo{currentComboStep + 1}");
        
        // Play sound
        if (comboAttack.attackSound != null)
        {
            AudioSource.PlayClipAtPoint(comboAttack.attackSound, transform.position);
        }
        
        // Spawn effect
        if (comboAttack.effectPrefab != null)
        {
            Instantiate(comboAttack.effectPrefab, weaponPoint.position, weaponPoint.rotation);
        }
        
        OnComboStep?.Invoke(currentComboStep + 1);
        
        // Advance combo
        currentComboStep++;
        
        // Reset damage multiplier
        if (damageSystem != null)
        {
            damageSystem.SetDamageMultiplier(1f);
        }
        
        isAttacking = false;
        OnAttackEnd?.Invoke(equippedWeapon);
    }
    
    /// <summary>
    /// Perform melee attack with hit detection
    /// </summary>
    private void PerformMeleeAttack()
    {
        Vector3 attackOrigin = weaponPoint != null ? weaponPoint.position : transform.position + transform.forward;
        
        // Sphere cast for hit detection
        Collider[] hits = Physics.OverlapSphere(attackOrigin, meleeRadius, hitLayers);
        
        foreach (var hit in hits)
        {
            if (hit.gameObject == gameObject) continue;
            if (hitTargets.Contains(hit.gameObject)) continue;
            
            // Check if in front of attacker
            Vector3 directionToTarget = (hit.transform.position - transform.position).normalized;
            float angle = Vector3.Angle(transform.forward, directionToTarget);
            
            if (angle > equippedWeapon.attackAngle / 2f)
            {
                continue;
            }
            
            // Check range
            float distance = Vector3.Distance(transform.position, hit.transform.position);
            if (distance > meleeRange)
            {
                continue;
            }
            
            // Deal damage
            if (damageSystem != null)
            {
                damageSystem.DealDamageTo(hit.gameObject);
            }
            
            // Spawn impact effect
            if (impactEffect != null)
            {
                Instantiate(impactEffect, hit.transform.position, Quaternion.identity);
            }
            
            hitTargets.Add(hit.gameObject);
            OnAttackHit?.Invoke(equippedWeapon);
        }
    }
    
    /// <summary>
    /// Fire projectile
    /// </summary>
    private void FireProjectile()
    {
        if (equippedWeapon.projectilePrefab == null)
        {
            Debug.LogWarning("No projectile prefab set!");
            return;
        }
        
        Vector3 spawnPosition = projectileSpawnPoint != null ? projectileSpawnPoint.position : transform.position + transform.forward;
        Vector3 direction = transform.forward;
        
        // Aim at target if available
        GameObject target = CombatManager.Instance?.GetCurrentTarget();
        if (target != null)
        {
            direction = (target.transform.position - spawnPosition).normalized;
        }
        
        // Instantiate projectile
        GameObject projectileObj = Instantiate(equippedWeapon.projectilePrefab, spawnPosition, Quaternion.LookRotation(direction));
        
        // Setup projectile
        Projectile projectile = projectileObj.GetComponent<Projectile>();
        if (projectile != null)
        {
            projectile.Initialize(gameObject, direction, equippedWeapon.projectileSpeed, equippedWeapon.range);
        }
        
        // Apply damage to projectile
        DamageSystem projectileDamage = projectileObj.GetComponent<DamageSystem>();
        if (projectileDamage != null && damageSystem != null)
        {
            projectileDamage.SetBaseDamage(damageSystem.GetBaseDamage());
            projectileDamage.SetAttackPower(damageSystem.GetAttackPower());
        }
    }
    
    /// <summary>
    /// Reset combo
    /// </summary>
    private void ResetCombo()
    {
        currentComboStep = 0;
    }
    
    /// <summary>
    /// Equip weapon
    /// </summary>
    public void EquipWeapon(WeaponData weapon)
    {
        equippedWeapon = weapon;
        
        // Update damage system
        if (damageSystem != null && weapon != null)
        {
            damageSystem.SetBaseDamage(weapon.baseDamage);
        }
        
        // Spawn weapon model
        if (weapon != null && weapon.weaponModelPrefab != null && weaponPoint != null)
        {
            // Clear existing weapon
            foreach (Transform child in weaponPoint)
            {
                Destroy(child.gameObject);
            }
            
            Instantiate(weapon.weaponModelPrefab, weaponPoint);
        }
    }
    
    /// <summary>
    /// Unequip weapon
    /// </summary>
    public void UnequipWeapon()
    {
        equippedWeapon = null;
        
        // Clear weapon model
        if (weaponPoint != null)
        {
            foreach (Transform child in weaponPoint)
            {
                Destroy(child.gameObject);
            }
        }
    }
    
    public WeaponData GetEquippedWeapon() => equippedWeapon;
    public bool IsAttacking() => isAttacking;
    public bool CanAttack() => !isAttacking && attackCooldown <= 0f;
    public int GetCurrentComboStep() => currentComboStep;
    
    private void OnDrawGizmosSelected()
    {
        if (!debugDrawHitbox) return;
        
        Gizmos.color = Color.red;
        Vector3 attackOrigin = weaponPoint != null ? weaponPoint.position : transform.position + transform.forward;
        Gizmos.DrawWireSphere(attackOrigin, meleeRadius);
        
        // Draw attack angle
        Vector3 leftBoundary = Quaternion.Euler(0, -equippedWeapon?.attackAngle / 2f ?? 90f, 0) * transform.forward * meleeRange;
        Vector3 rightBoundary = Quaternion.Euler(0, equippedWeapon?.attackAngle / 2f ?? 90f, 0) * transform.forward * meleeRange;
        
        Gizmos.color = Color.yellow;
        Gizmos.DrawLine(transform.position, transform.position + leftBoundary);
        Gizmos.DrawLine(transform.position, transform.position + rightBoundary);
    }
}

/// <summary>
/// Weapon Data - ScriptableObject defining a weapon
/// </summary>
[CreateAssetMenu(fileName = "New Weapon", menuName = "Combat/Weapon")]
public class WeaponData : ScriptableObject
{
    [Header("Identity")]
    public string weaponId;
    public string weaponName;
    [TextArea(2, 4)]
    public string description;
    public Sprite icon;
    
    [Header("Type")]
    public WeaponType weaponType;
    
    [Header("Stats")]
    public float baseDamage = 10f;
    public float attackSpeed = 1f; // Attacks per second
    public float range = 2f;
    public float attackAngle = 90f; // For melee
    
    [Header("Projectile (Ranged Only)")]
    public GameObject projectilePrefab;
    public float projectileSpeed = 20f;
    
    [Header("Combo System")]
    public bool hasCombo = false;
    public List<ComboAttack> comboAttacks = new List<ComboAttack>();
    public float comboResetTime = 2f;
    
    [Header("Visual")]
    public GameObject weaponModelPrefab;
    public AudioClip attackSound;
    
    [System.Serializable]
    public class ComboAttack
    {
        public float damageMultiplier = 1f;
        public int projectileCount = 1;
        public AudioClip attackSound;
        public GameObject effectPrefab;
    }
}

public enum WeaponType
{
    Melee,
    Ranged
}
'''
    
    def generate_projectile_system(self) -> str:
        """
        Generate Projectile System
        
        Handles projectile movement, collision, and effects
        """
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

/// <summary>
/// Projectile System - Handles projectile movement, collision, and effects
/// Part of Module #177: Unity Combat System Intelligence
/// </summary>
public class Projectile : MonoBehaviour
{
    [Header("Movement")]
    [SerializeField] private float speed = 20f;
    [SerializeField] private Vector3 direction = Vector3.forward;
    [SerializeField] private bool useGravity = false;
    [SerializeField] private float gravityMultiplier = 1f;
    
    [Header("Lifetime")]
    [SerializeField] private float maxLifetime = 5f;
    [SerializeField] private float maxDistance = 50f;
    private float currentLifetime = 0f;
    private Vector3 startPosition;
    
    [Header("Targeting")]
    [SerializeField] private GameObject target;
    [SerializeField] private bool isHoming = false;
    [SerializeField] private float homingStrength = 5f;
    
    [Header("Collision")]
    [SerializeField] private bool piercing = false;
    [SerializeField] private int maxPierceCount = 1;
    [SerializeField] private float collisionRadius = 0.2f;
    [SerializeField] private LayerMask hitLayers;
    private List<GameObject> hitTargets = new List<GameObject>();
    private int pierceCount = 0;
    
    [Header("Effects")]
    [SerializeField] private GameObject impactEffect;
    [SerializeField] private GameObject trailEffect;
    [SerializeField] private AudioClip impactSound;
    [SerializeField] private bool destroyOnImpact = true;
    
    [Header("Area Effect")]
    [SerializeField] private bool hasAreaEffect = false;
    [SerializeField] private float areaRadius = 3f;
    [SerializeField] private GameObject areaEffectPrefab;
    
    private GameObject owner;
    private DamageSystem damageSystem;
    private Rigidbody rb;
    private GameObject trailInstance;
    
    // Events
    public event Action<GameObject> OnHit;
    public event Action OnDestroyed;
    
    private void Awake()
    {
        rb = GetComponent<Rigidbody>();
        damageSystem = GetComponent<DamageSystem>();
        startPosition = transform.position;
        
        // Spawn trail effect
        if (trailEffect != null)
        {
            trailInstance = Instantiate(trailEffect, transform);
        }
    }
    
    private void Update()
    {
        // Update lifetime
        currentLifetime += Time.deltaTime;
        
        if (currentLifetime >= maxLifetime)
        {
            DestroyProjectile();
            return;
        }
        
        // Check max distance
        float distanceTraveled = Vector3.Distance(startPosition, transform.position);
        if (distanceTraveled >= maxDistance)
        {
            DestroyProjectile();
            return;
        }
        
        // Handle homing
        if (isHoming && target != null)
        {
            Vector3 targetDirection = (target.transform.position - transform.position).normalized;
            direction = Vector3.Lerp(direction, targetDirection, homingStrength * Time.deltaTime);
            transform.rotation = Quaternion.LookRotation(direction);
        }
        
        // Move projectile
        if (rb != null && !useGravity)
        {
            rb.velocity = direction * speed;
        }
        else
        {
            transform.position += direction * speed * Time.deltaTime;
            
            if (useGravity)
            {
                direction += Physics.gravity * gravityMultiplier * Time.deltaTime;
                direction.Normalize();
            }
        }
        
        // Check collisions
        CheckCollisions();
    }
    
    /// <summary>
    /// Initialize projectile
    /// </summary>
    public void Initialize(GameObject projectileOwner, Vector3 projectileDirection, float projectileSpeed, float projectileMaxDistance)
    {
        owner = projectileOwner;
        direction = projectileDirection.normalized;
        speed = projectileSpeed;
        maxDistance = projectileMaxDistance;
        startPosition = transform.position;
        
        transform.rotation = Quaternion.LookRotation(direction);
    }
    
    /// <summary>
    /// Set target for homing
    /// </summary>
    public void SetTarget(GameObject homingTarget)
    {
        target = homingTarget;
        isHoming = true;
    }
    
    /// <summary>
    /// Check for collisions
    /// </summary>
    private void CheckCollisions()
    {
        Collider[] hits = Physics.OverlapSphere(transform.position, collisionRadius, hitLayers);
        
        foreach (var hit in hits)
        {
            // Ignore owner
            if (hit.gameObject == owner) continue;
            
            // Ignore already hit targets if piercing
            if (piercing && hitTargets.Contains(hit.gameObject)) continue;
            
            // Hit target
            HitTarget(hit.gameObject);
            
            // Check pierce count
            if (!piercing || pierceCount >= maxPierceCount)
            {
                if (destroyOnImpact)
                {
                    DestroyProjectile();
                }
                return;
            }
        }
    }
    
    /// <summary>
    /// Hit target
    /// </summary>
    private void HitTarget(GameObject hitTarget)
    {
        // Deal damage
        if (damageSystem != null)
        {
            damageSystem.DealDamageTo(hitTarget);
        }
        
        // Spawn impact effect
        if (impactEffect != null)
        {
            Instantiate(impactEffect, transform.position, Quaternion.identity);
        }
        
        // Play impact sound
        if (impactSound != null)
        {
            AudioSource.PlayClipAtPoint(impactSound, transform.position);
        }
        
        // Handle area effect
        if (hasAreaEffect)
        {
            ApplyAreaEffect();
        }
        
        // Track hit
        hitTargets.Add(hitTarget);
        pierceCount++;
        
        OnHit?.Invoke(hitTarget);
        
        // Register damage with combat manager
        if (damageSystem != null)
        {
            float damage = damageSystem.CalculateBaseDamage();
            CombatManager.Instance?.RegisterDamage(owner, hitTarget, damage);
        }
    }
    
    /// <summary>
    /// Apply area effect damage
    /// </summary>
    private void ApplyAreaEffect()
    {
        // Spawn area effect visual
        if (areaEffectPrefab != null)
        {
            Instantiate(areaEffectPrefab, transform.position, Quaternion.identity);
        }
        
        // Find all targets in area
        Collider[] hits = Physics.OverlapSphere(transform.position, areaRadius, hitLayers);
        
        foreach (var hit in hits)
        {
            if (hit.gameObject == owner) continue;
            if (hitTargets.Contains(hit.gameObject)) continue;
            
            // Deal reduced damage based on distance
            float distance = Vector3.Distance(transform.position, hit.transform.position);
            float damageFalloff = 1f - (distance / areaRadius);
            
            if (damageSystem != null)
            {
                float originalMultiplier = damageSystem.GetDamageMultiplier();
                damageSystem.SetDamageMultiplier(originalMultiplier * damageFalloff);
                damageSystem.DealDamageTo(hit.gameObject);
                damageSystem.SetDamageMultiplier(originalMultiplier);
            }
            
            hitTargets.Add(hit.gameObject);
        }
    }
    
    /// <summary>
    /// Destroy projectile
    /// </summary>
    private void DestroyProjectile()
    {
        OnDestroyed?.Invoke();
        
        // Detach trail
        if (trailInstance != null)
        {
            trailInstance.transform.SetParent(null);
            Destroy(trailInstance, 2f);
        }
        
        Destroy(gameObject);
    }
    
    private void OnTriggerEnter(Collider other)
    {
        // Backup collision detection
        if (other.gameObject == owner) return;
        if (piercing && hitTargets.Contains(other.gameObject)) return;
        
        HitTarget(other.gameObject);
        
        if (!piercing || pierceCount >= maxPierceCount)
        {
            if (destroyOnImpact)
            {
                DestroyProjectile();
            }
        }
    }
    
    private void OnDrawGizmosSelected()
    {
        Gizmos.color = Color.cyan;
        Gizmos.DrawWireSphere(transform.position, collisionRadius);
        
        if (hasAreaEffect)
        {
            Gizmos.color = Color.red;
            Gizmos.DrawWireSphere(transform.position, areaRadius);
        }
    }
}
'''
    
    def generate_all_weapon_projectile_systems(self) -> dict:
        """Generate all weapon and projectile systems"""
        return {
            "WeaponSystem.cs": self.generate_weapon_system(),
            "Projectile.cs": self.generate_projectile_system(),
        }
