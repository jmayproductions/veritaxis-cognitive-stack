"""
Unity Combat System Intelligence - Health & Damage Core Generator
Module #177

Generates core combat systems for health, damage, and combat management.
"""


class HealthDamageCoreGenerator:
    """Generator for health and damage core systems"""
    
    def generate_health_system(self) -> str:
        """
        Generate Health System
        
        Manages entity health, damage, healing, and death
        """
        return '''using UnityEngine;
using UnityEngine.Events;
using System;
using System.Collections.Generic;

/// <summary>
/// Health System - Manages entity health, damage, healing, and death
/// Part of Module #177: Unity Combat System Intelligence
/// </summary>
public class HealthSystem : MonoBehaviour
{
    [Header("Health Settings")]
    [SerializeField] private float maxHealth = 100f;
    [SerializeField] private float currentHealth;
    [SerializeField] private bool startAtMaxHealth = true;
    [SerializeField] private bool canRegenerate = false;
    [SerializeField] private float regenerationRate = 1f; // HP per second
    [SerializeField] private float regenerationDelay = 3f; // Delay after taking damage
    
    [Header("Defense")]
    [SerializeField] private float armor = 0f;
    [SerializeField] private float armorReduction = 0.01f; // 1% reduction per armor point
    [SerializeField] private Dictionary<DamageType, float> resistances = new Dictionary<DamageType, float>();
    
    [Header("Death Settings")]
    [SerializeField] private bool isInvulnerable = false;
    [SerializeField] private bool destroyOnDeath = false;
    [SerializeField] private float destroyDelay = 2f;
    [SerializeField] private GameObject deathEffect;
    [SerializeField] private AudioClip deathSound;
    
    [Header("State")]
    [SerializeField] private bool isDead = false;
    [SerializeField] private bool isInvulnerableTemporary = false;
    [SerializeField] private float invulnerabilityDuration = 0f;
    private float timeSinceLastDamage = 0f;
    private float invulnerabilityTimer = 0f;
    
    // Events
    public event Action<float, float> OnHealthChanged; // current, max
    public event Action<float, float> OnDamaged; // damage, current health
    public event Action<float, float> OnHealed; // amount, current health
    public event Action OnDeath;
    public event Action OnRevive;
    public event Action<float> OnMaxHealthChanged; // new max health
    
    private void Start()
    {
        if (startAtMaxHealth)
        {
            currentHealth = maxHealth;
        }
        
        OnHealthChanged?.Invoke(currentHealth, maxHealth);
    }
    
    private void Update()
    {
        if (isDead) return;
        
        // Handle regeneration
        if (canRegenerate && currentHealth < maxHealth)
        {
            timeSinceLastDamage += Time.deltaTime;
            
            if (timeSinceLastDamage >= regenerationDelay)
            {
                Heal(regenerationRate * Time.deltaTime, showEffect: false);
            }
        }
        
        // Handle temporary invulnerability
        if (isInvulnerableTemporary)
        {
            invulnerabilityTimer -= Time.deltaTime;
            if (invulnerabilityTimer <= 0f)
            {
                isInvulnerableTemporary = false;
            }
        }
    }
    
    /// <summary>
    /// Take damage
    /// </summary>
    public void TakeDamage(float damage, DamageType damageType = DamageType.Physical, GameObject attacker = null)
    {
        if (isDead || isInvulnerable || isInvulnerableTemporary || damage <= 0f)
        {
            return;
        }
        
        // Apply armor reduction
        float damageReduction = 1f - (armor * armorReduction / (1f + armor * armorReduction));
        float reducedDamage = damage * damageReduction;
        
        // Apply resistance
        if (resistances.ContainsKey(damageType))
        {
            reducedDamage *= (1f - resistances[damageType]);
        }
        
        // Apply damage
        currentHealth -= reducedDamage;
        timeSinceLastDamage = 0f;
        
        OnDamaged?.Invoke(reducedDamage, currentHealth);
        OnHealthChanged?.Invoke(currentHealth, maxHealth);
        
        // Check for death
        if (currentHealth <= 0f)
        {
            currentHealth = 0f;
            Die();
        }
    }
    
    /// <summary>
    /// Heal health
    /// </summary>
    public void Heal(float amount, bool showEffect = true)
    {
        if (isDead || amount <= 0f)
        {
            return;
        }
        
        float oldHealth = currentHealth;
        currentHealth = Mathf.Min(currentHealth + amount, maxHealth);
        float actualHealing = currentHealth - oldHealth;
        
        if (actualHealing > 0f)
        {
            OnHealed?.Invoke(actualHealing, currentHealth);
            OnHealthChanged?.Invoke(currentHealth, maxHealth);
        }
    }
    
    /// <summary>
    /// Heal to full health
    /// </summary>
    public void HealToFull()
    {
        Heal(maxHealth - currentHealth);
    }
    
    /// <summary>
    /// Set current health directly
    /// </summary>
    public void SetHealth(float health)
    {
        currentHealth = Mathf.Clamp(health, 0f, maxHealth);
        OnHealthChanged?.Invoke(currentHealth, maxHealth);
        
        if (currentHealth <= 0f && !isDead)
        {
            Die();
        }
    }
    
    /// <summary>
    /// Set max health
    /// </summary>
    public void SetMaxHealth(float newMaxHealth, bool healToFull = false)
    {
        maxHealth = Mathf.Max(1f, newMaxHealth);
        
        if (healToFull)
        {
            currentHealth = maxHealth;
        }
        else
        {
            currentHealth = Mathf.Min(currentHealth, maxHealth);
        }
        
        OnMaxHealthChanged?.Invoke(maxHealth);
        OnHealthChanged?.Invoke(currentHealth, maxHealth);
    }
    
    /// <summary>
    /// Add armor
    /// </summary>
    public void AddArmor(float amount)
    {
        armor += amount;
        armor = Mathf.Max(0f, armor);
    }
    
    /// <summary>
    /// Set resistance for damage type
    /// </summary>
    public void SetResistance(DamageType damageType, float resistance)
    {
        resistance = Mathf.Clamp01(resistance); // 0-100%
        resistances[damageType] = resistance;
    }
    
    /// <summary>
    /// Get resistance for damage type
    /// </summary>
    public float GetResistance(DamageType damageType)
    {
        return resistances.ContainsKey(damageType) ? resistances[damageType] : 0f;
    }
    
    /// <summary>
    /// Make temporarily invulnerable
    /// </summary>
    public void MakeInvulnerable(float duration)
    {
        isInvulnerableTemporary = true;
        invulnerabilityTimer = duration;
    }
    
    /// <summary>
    /// Handle death
    /// </summary>
    private void Die()
    {
        if (isDead) return;
        
        isDead = true;
        OnDeath?.Invoke();
        
        // Spawn death effect
        if (deathEffect != null)
        {
            Instantiate(deathEffect, transform.position, Quaternion.identity);
        }
        
        // Play death sound
        if (deathSound != null)
        {
            AudioSource.PlayClipAtPoint(deathSound, transform.position);
        }
        
        // Destroy if configured
        if (destroyOnDeath)
        {
            Destroy(gameObject, destroyDelay);
        }
    }
    
    /// <summary>
    /// Revive with specified health
    /// </summary>
    public void Revive(float health = -1f)
    {
        if (!isDead) return;
        
        isDead = false;
        currentHealth = health >= 0f ? Mathf.Min(health, maxHealth) : maxHealth;
        
        OnRevive?.Invoke();
        OnHealthChanged?.Invoke(currentHealth, maxHealth);
    }
    
    /// <summary>
    /// Get current health
    /// </summary>
    public float GetCurrentHealth() => currentHealth;
    
    /// <summary>
    /// Get max health
    /// </summary>
    public float GetMaxHealth() => maxHealth;
    
    /// <summary>
    /// Get health percentage (0-1)
    /// </summary>
    public float GetHealthPercent() => currentHealth / maxHealth;
    
    /// <summary>
    /// Check if dead
    /// </summary>
    public bool IsDead() => isDead;
    
    /// <summary>
    /// Check if at full health
    /// </summary>
    public bool IsAtFullHealth() => Mathf.Approximately(currentHealth, maxHealth);
    
    /// <summary>
    /// Get armor value
    /// </summary>
    public float GetArmor() => armor;
    
    /// <summary>
    /// Check if invulnerable
    /// </summary>
    public bool IsInvulnerable() => isInvulnerable || isInvulnerableTemporary;
}

/// <summary>
/// Damage types for resistance system
/// </summary>
public enum DamageType
{
    Physical,
    Fire,
    Ice,
    Lightning,
    Poison,
    Holy,
    Dark,
    Magic,
    True // Ignores resistances
}
'''
    
    def generate_damage_system(self) -> str:
        """
        Generate Damage System
        
        Handles damage calculation, modifiers, and critical hits
        """
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

/// <summary>
/// Damage System - Handles damage calculation, modifiers, and critical hits
/// Part of Module #177: Unity Combat System Intelligence
/// </summary>
public class DamageSystem : MonoBehaviour
{
    [Header("Base Stats")]
    [SerializeField] private float baseDamage = 10f;
    [SerializeField] private float attackPower = 0f; // Scaling stat
    [SerializeField] private float damageMultiplier = 1f;
    
    [Header("Critical Hits")]
    [SerializeField] private float criticalChance = 0.1f; // 10%
    [SerializeField] private float criticalMultiplier = 2f; // 200% damage
    
    [Header("Damage Types")]
    [SerializeField] private DamageType primaryDamageType = DamageType.Physical;
    [SerializeField] private List<DamageComponent> additionalDamageComponents = new List<DamageComponent>();
    
    [Header("Effects")]
    [SerializeField] private GameObject hitEffect;
    [SerializeField] private GameObject criticalHitEffect;
    [SerializeField] private AudioClip hitSound;
    [SerializeField] private AudioClip criticalHitSound;
    
    // Events
    public event Action<GameObject, float, bool> OnDamageDealt; // target, damage, isCritical
    
    [System.Serializable]
    public class DamageComponent
    {
        public DamageType damageType;
        public float damage;
        
        public DamageComponent(DamageType type, float dmg)
        {
            damageType = type;
            damage = dmg;
        }
    }
    
    /// <summary>
    /// Deal damage to target
    /// </summary>
    public void DealDamageTo(GameObject target)
    {
        if (target == null) return;
        
        HealthSystem targetHealth = target.GetComponent<HealthSystem>();
        if (targetHealth == null) return;
        
        // Calculate total damage
        float totalDamage = CalculateDamage(out bool isCritical);
        
        // Apply primary damage
        targetHealth.TakeDamage(totalDamage, primaryDamageType, gameObject);
        
        // Apply additional damage components
        foreach (var component in additionalDamageComponents)
        {
            float componentDamage = component.damage * damageMultiplier;
            if (isCritical)
            {
                componentDamage *= criticalMultiplier;
            }
            targetHealth.TakeDamage(componentDamage, component.damageType, gameObject);
        }
        
        // Spawn effects
        SpawnHitEffect(target.transform.position, isCritical);
        PlayHitSound(isCritical);
        
        OnDamageDealt?.Invoke(target, totalDamage, isCritical);
    }
    
    /// <summary>
    /// Calculate damage with critical chance
    /// </summary>
    public float CalculateDamage(out bool isCritical)
    {
        float damage = baseDamage + attackPower;
        damage *= damageMultiplier;
        
        // Check for critical hit
        isCritical = UnityEngine.Random.value <= criticalChance;
        if (isCritical)
        {
            damage *= criticalMultiplier;
        }
        
        return damage;
    }
    
    /// <summary>
    /// Calculate damage without critical (for display)
    /// </summary>
    public float CalculateBaseDamage()
    {
        return (baseDamage + attackPower) * damageMultiplier;
    }
    
    /// <summary>
    /// Set base damage
    /// </summary>
    public void SetBaseDamage(float damage)
    {
        baseDamage = Mathf.Max(0f, damage);
    }
    
    /// <summary>
    /// Add damage bonus
    /// </summary>
    public void AddDamageBonus(float bonus)
    {
        baseDamage += bonus;
        baseDamage = Mathf.Max(0f, baseDamage);
    }
    
    /// <summary>
    /// Set attack power
    /// </summary>
    public void SetAttackPower(float power)
    {
        attackPower = Mathf.Max(0f, power);
    }
    
    /// <summary>
    /// Set damage multiplier
    /// </summary>
    public void SetDamageMultiplier(float multiplier)
    {
        damageMultiplier = Mathf.Max(0f, multiplier);
    }
    
    /// <summary>
    /// Add damage multiplier (stacks additively)
    /// </summary>
    public void AddDamageMultiplier(float multiplier)
    {
        damageMultiplier += multiplier;
        damageMultiplier = Mathf.Max(0f, damageMultiplier);
    }
    
    /// <summary>
    /// Set critical chance
    /// </summary>
    public void SetCriticalChance(float chance)
    {
        criticalChance = Mathf.Clamp01(chance);
    }
    
    /// <summary>
    /// Add critical chance
    /// </summary>
    public void AddCriticalChance(float chance)
    {
        criticalChance += chance;
        criticalChance = Mathf.Clamp01(criticalChance);
    }
    
    /// <summary>
    /// Set critical multiplier
    /// </summary>
    public void SetCriticalMultiplier(float multiplier)
    {
        criticalMultiplier = Mathf.Max(1f, multiplier);
    }
    
    /// <summary>
    /// Add additional damage component
    /// </summary>
    public void AddDamageComponent(DamageType damageType, float damage)
    {
        additionalDamageComponents.Add(new DamageComponent(damageType, damage));
    }
    
    /// <summary>
    /// Remove all damage components of type
    /// </summary>
    public void RemoveDamageComponent(DamageType damageType)
    {
        additionalDamageComponents.RemoveAll(c => c.damageType == damageType);
    }
    
    /// <summary>
    /// Clear all additional damage components
    /// </summary>
    public void ClearDamageComponents()
    {
        additionalDamageComponents.Clear();
    }
    
    /// <summary>
    /// Spawn hit effect
    /// </summary>
    private void SpawnHitEffect(Vector3 position, bool isCritical)
    {
        GameObject effectPrefab = isCritical && criticalHitEffect != null ? criticalHitEffect : hitEffect;
        
        if (effectPrefab != null)
        {
            Instantiate(effectPrefab, position, Quaternion.identity);
        }
    }
    
    /// <summary>
    /// Play hit sound
    /// </summary>
    private void PlayHitSound(bool isCritical)
    {
        AudioClip clip = isCritical && criticalHitSound != null ? criticalHitSound : hitSound;
        
        if (clip != null)
        {
            AudioSource.PlayClipAtPoint(clip, transform.position);
        }
    }
    
    /// <summary>
    /// Get base damage
    /// </summary>
    public float GetBaseDamage() => baseDamage;
    
    /// <summary>
    /// Get attack power
    /// </summary>
    public float GetAttackPower() => attackPower;
    
    /// <summary>
    /// Get damage multiplier
    /// </summary>
    public float GetDamageMultiplier() => damageMultiplier;
    
    /// <summary>
    /// Get critical chance
    /// </summary>
    public float GetCriticalChance() => criticalChance;
    
    /// <summary>
    /// Get critical multiplier
    /// </summary>
    public float GetCriticalMultiplier() => criticalMultiplier;
}
'''
    
    def generate_combat_manager(self) -> str:
        """
        Generate Combat Manager
        
        Manages combat state, targeting, and combat flow
        """
        return '''using UnityEngine;
using UnityEngine.Events;
using System;
using System.Collections.Generic;
using System.Linq;

/// <summary>
/// Combat Manager - Manages combat state, targeting, and combat flow
/// Part of Module #177: Unity Combat System Intelligence
/// </summary>
public class CombatManager : MonoBehaviour
{
    public static CombatManager Instance { get; private set; }
    
    [Header("Combat Settings")]
    [SerializeField] private bool isInCombat = false;
    [SerializeField] private float combatTimeout = 5f; // Exit combat after this many seconds without action
    [SerializeField] private float combatRange = 20f; // Max range for combat
    
    [Header("Targeting")]
    [SerializeField] private GameObject currentTarget;
    [SerializeField] private LayerMask targetLayers;
    [SerializeField] private float autoTargetRange = 15f;
    [SerializeField] private bool autoTargetClosest = true;
    
    [Header("Combat Tracking")]
    [SerializeField] private List<GameObject> combatants = new List<GameObject>();
    [SerializeField] private List<GameObject> allies = new List<GameObject>();
    [SerializeField] private List<GameObject> enemies = new List<GameObject>();
    
    private float timeSinceLastCombatAction = 0f;
    private Dictionary<GameObject, CombatStats> combatStatistics = new Dictionary<GameObject, CombatStats>();
    
    // Events
    public event Action OnCombatStart;
    public event Action OnCombatEnd;
    public event Action<GameObject> OnTargetChanged;
    public event Action<GameObject, GameObject, float> OnDamageDealt; // attacker, target, damage
    
    [System.Serializable]
    public class CombatStats
    {
        public float totalDamageDealt;
        public float totalDamageTaken;
        public int killCount;
        public int hitCount;
        public int criticalHitCount;
        public float combatTime;
    }
    
    private void Awake()
    {
        if (Instance == null)
        {
            Instance = this;
        }
        else
        {
            Destroy(gameObject);
        }
    }
    
    private void Update()
    {
        if (isInCombat)
        {
            timeSinceLastCombatAction += Time.deltaTime;
            
            // Check combat timeout
            if (timeSinceLastCombatAction >= combatTimeout)
            {
                EndCombat();
            }
            
            // Update combat stats
            foreach (var kvp in combatStatistics)
            {
                kvp.Value.combatTime += Time.deltaTime;
            }
            
            // Validate target
            if (currentTarget != null)
            {
                if (!IsValidTarget(currentTarget))
                {
                    ClearTarget();
                    
                    if (autoTargetClosest)
                    {
                        AutoTarget();
                    }
                }
            }
        }
    }
    
    /// <summary>
    /// Start combat
    /// </summary>
    public void StartCombat()
    {
        if (isInCombat) return;
        
        isInCombat = true;
        timeSinceLastCombatAction = 0f;
        
        OnCombatStart?.Invoke();
        Debug.Log("Combat started!");
    }
    
    /// <summary>
    /// End combat
    /// </summary>
    public void EndCombat()
    {
        if (!isInCombat) return;
        
        isInCombat = false;
        combatants.Clear();
        ClearTarget();
        
        OnCombatEnd?.Invoke();
        Debug.Log("Combat ended!");
    }
    
    /// <summary>
    /// Register combat action (resets timeout)
    /// </summary>
    public void RegisterCombatAction()
    {
        timeSinceLastCombatAction = 0f;
        
        if (!isInCombat)
        {
            StartCombat();
        }
    }
    
    /// <summary>
    /// Set current target
    /// </summary>
    public void SetTarget(GameObject target)
    {
        if (target == currentTarget) return;
        
        if (target != null && !IsValidTarget(target))
        {
            Debug.LogWarning("Invalid target: " + target.name);
            return;
        }
        
        currentTarget = target;
        OnTargetChanged?.Invoke(currentTarget);
        
        if (currentTarget != null)
        {
            RegisterCombatAction();
        }
    }
    
    /// <summary>
    /// Clear current target
    /// </summary>
    public void ClearTarget()
    {
        SetTarget(null);
    }
    
    /// <summary>
    /// Auto-target nearest enemy
    /// </summary>
    public GameObject AutoTarget()
    {
        GameObject player = GameObject.FindGameObjectWithTag("Player");
        if (player == null) return null;
        
        Collider[] colliders = Physics.OverlapSphere(player.transform.position, autoTargetRange, targetLayers);
        
        GameObject closestTarget = null;
        float closestDistance = float.MaxValue;
        
        foreach (var collider in colliders)
        {
            if (collider.gameObject == player) continue;
            
            HealthSystem health = collider.GetComponent<HealthSystem>();
            if (health == null || health.IsDead()) continue;
            
            float distance = Vector3.Distance(player.transform.position, collider.transform.position);
            if (distance < closestDistance)
            {
                closestDistance = distance;
                closestTarget = collider.gameObject;
            }
        }
        
        if (closestTarget != null)
        {
            SetTarget(closestTarget);
        }
        
        return closestTarget;
    }
    
    /// <summary>
    /// Check if target is valid
    /// </summary>
    public bool IsValidTarget(GameObject target)
    {
        if (target == null) return false;
        
        HealthSystem health = target.GetComponent<HealthSystem>();
        if (health == null || health.IsDead()) return false;
        
        // Check range
        GameObject player = GameObject.FindGameObjectWithTag("Player");
        if (player != null)
        {
            float distance = Vector3.Distance(player.transform.position, target.transform.position);
            if (distance > combatRange) return false;
        }
        
        return true;
    }
    
    /// <summary>
    /// Register damage dealt
    /// </summary>
    public void RegisterDamage(GameObject attacker, GameObject target, float damage, bool isCritical = false)
    {
        RegisterCombatAction();
        
        // Update statistics
        if (!combatStatistics.ContainsKey(attacker))
        {
            combatStatistics[attacker] = new CombatStats();
        }
        
        var stats = combatStatistics[attacker];
        stats.totalDamageDealt += damage;
        stats.hitCount++;
        if (isCritical)
        {
            stats.criticalHitCount++;
        }
        
        OnDamageDealt?.Invoke(attacker, target, damage);
        
        // Add to combatants
        if (!combatants.Contains(attacker))
        {
            combatants.Add(attacker);
        }
        if (!combatants.Contains(target))
        {
            combatants.Add(target);
        }
    }
    
    /// <summary>
    /// Register death/kill
    /// </summary>
    public void RegisterKill(GameObject attacker, GameObject target)
    {
        if (!combatStatistics.ContainsKey(attacker))
        {
            combatStatistics[attacker] = new CombatStats();
        }
        
        combatStatistics[attacker].killCount++;
        combatants.Remove(target);
    }
    
    /// <summary>
    /// Get combat statistics for entity
    /// </summary>
    public CombatStats GetCombatStats(GameObject entity)
    {
        return combatStatistics.ContainsKey(entity) ? combatStatistics[entity] : new CombatStats();
    }
    
    /// <summary>
    /// Reset combat statistics
    /// </summary>
    public void ResetCombatStats()
    {
        combatStatistics.Clear();
    }
    
    /// <summary>
    /// Get all enemies in range
    /// </summary>
    public List<GameObject> GetEnemiesInRange(Vector3 position, float range)
    {
        List<GameObject> enemiesInRange = new List<GameObject>();
        
        Collider[] colliders = Physics.OverlapSphere(position, range, targetLayers);
        
        foreach (var collider in colliders)
        {
            HealthSystem health = collider.GetComponent<HealthSystem>();
            if (health != null && !health.IsDead())
            {
                enemiesInRange.Add(collider.gameObject);
            }
        }
        
        return enemiesInRange;
    }
    
    /// <summary>
    /// Get current target
    /// </summary>
    public GameObject GetCurrentTarget() => currentTarget;
    
    /// <summary>
    /// Check if in combat
    /// </summary>
    public bool IsInCombat() => isInCombat;
    
    /// <summary>
    /// Get all combatants
    /// </summary>
    public List<GameObject> GetCombatants() => new List<GameObject>(combatants);
}
'''
    
    def generate_all_health_damage_core_systems(self) -> dict:
        """Generate all health and damage core systems"""
        return {
            "HealthSystem.cs": self.generate_health_system(),
            "DamageSystem.cs": self.generate_damage_system(),
            "CombatManager.cs": self.generate_combat_manager(),
        }
