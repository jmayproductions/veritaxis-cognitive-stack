"""
Unity Combat System Intelligence - Ability & Status Effect Generator
Module #177

Generates ability system with cooldowns and status effect system.
"""


class AbilityStatusEffectGenerator:
    """Generator for ability and status effect systems"""
    
    def generate_ability_system(self) -> str:
        """
        Generate Ability System
        
        Manages abilities, cooldowns, resources, and casting
        """
        return '''using UnityEngine;
using UnityEngine.Events;
using System;
using System.Collections.Generic;

/// <summary>
/// Ability System - Manages abilities, cooldowns, resources, and casting
/// Part of Module #177: Unity Combat System Intelligence
/// </summary>
public class AbilitySystem : MonoBehaviour
{
    [Header("Resources")]
    [SerializeField] private float maxMana = 100f;
    [SerializeField] private float currentMana = 100f;
    [SerializeField] private float manaRegenRate = 5f; // Per second
    [SerializeField] private float maxStamina = 100f;
    [SerializeField] private float currentStamina = 100f;
    [SerializeField] private float staminaRegenRate = 10f;
    
    [Header("Abilities")]
    [SerializeField] private List<AbilityData> knownAbilities = new List<AbilityData>();
    [SerializeField] private Dictionary<string, float> abilityCooldowns = new Dictionary<string, float>();
    
    [Header("Casting")]
    [SerializeField] private AbilityData currentlyCasting;
    [SerializeField] private float castProgress = 0f;
    [SerializeField] private bool isCasting = false;
    [SerializeField] private bool canCastWhileMoving = false;
    
    [Header("Global Cooldown")]
    [SerializeField] private float globalCooldownDuration = 1f;
    [SerializeField] private float globalCooldownRemaining = 0f;
    
    // Events
    public event Action<AbilityData> OnAbilityCast;
    public event Action<AbilityData> OnAbilityCastStart;
    public event Action<AbilityData> OnAbilityCastComplete;
    public event Action<AbilityData> OnAbilityCastFailed;
    public event Action<AbilityData> OnAbilityCastInterrupted;
    public event Action<float, float> OnManaChanged; // current, max
    public event Action<float, float> OnStaminaChanged;
    public event Action<string, float, float> OnCooldownStart; // abilityId, duration, remaining
    
    private void Update()
    {
        // Regenerate resources
        if (currentMana < maxMana)
        {
            currentMana = Mathf.Min(currentMana + manaRegenRate * Time.deltaTime, maxMana);
            OnManaChanged?.Invoke(currentMana, maxMana);
        }
        
        if (currentStamina < maxStamina)
        {
            currentStamina = Mathf.Min(currentStamina + staminaRegenRate * Time.deltaTime, maxStamina);
            OnStaminaChanged?.Invoke(currentStamina, maxStamina);
        }
        
        // Update cooldowns
        List<string> cooldownKeys = new List<string>(abilityCooldowns.Keys);
        foreach (string abilityId in cooldownKeys)
        {
            abilityCooldowns[abilityId] -= Time.deltaTime;
            if (abilityCooldowns[abilityId] <= 0f)
            {
                abilityCooldowns.Remove(abilityId);
            }
        }
        
        // Update global cooldown
        if (globalCooldownRemaining > 0f)
        {
            globalCooldownRemaining -= Time.deltaTime;
        }
        
        // Handle casting
        if (isCasting && currentlyCasting != null)
        {
            castProgress += Time.deltaTime;
            
            if (castProgress >= currentlyCasting.castTime)
            {
                CompleteCast();
            }
        }
    }
    
    /// <summary>
    /// Cast ability
    /// </summary>
    public bool CastAbility(string abilityId, GameObject target = null)
    {
        AbilityData ability = GetAbility(abilityId);
        if (ability == null)
        {
            Debug.LogWarning($"Ability not found: {abilityId}");
            return false;
        }
        
        return CastAbility(ability, target);
    }
    
    /// <summary>
    /// Cast ability
    /// </summary>
    public bool CastAbility(AbilityData ability, GameObject target = null)
    {
        // Check if ability is known
        if (!knownAbilities.Contains(ability))
        {
            Debug.LogWarning($"Ability not known: {ability.abilityName}");
            OnAbilityCastFailed?.Invoke(ability);
            return false;
        }
        
        // Check if already casting
        if (isCasting)
        {
            Debug.LogWarning("Already casting an ability");
            OnAbilityCastFailed?.Invoke(ability);
            return false;
        }
        
        // Check global cooldown
        if (globalCooldownRemaining > 0f)
        {
            Debug.LogWarning("Global cooldown active");
            OnAbilityCastFailed?.Invoke(ability);
            return false;
        }
        
        // Check cooldown
        if (IsOnCooldown(ability.abilityId))
        {
            Debug.LogWarning($"Ability on cooldown: {ability.abilityName}");
            OnAbilityCastFailed?.Invoke(ability);
            return false;
        }
        
        // Check resource costs
        if (ability.manaCost > currentMana)
        {
            Debug.LogWarning("Not enough mana");
            OnAbilityCastFailed?.Invoke(ability);
            return false;
        }
        
        if (ability.staminaCost > currentStamina)
        {
            Debug.LogWarning("Not enough stamina");
            OnAbilityCastFailed?.Invoke(ability);
            return false;
        }
        
        // Check range
        if (ability.requiresTarget && target != null)
        {
            float distance = Vector3.Distance(transform.position, target.transform.position);
            if (distance > ability.range)
            {
                Debug.LogWarning("Target out of range");
                OnAbilityCastFailed?.Invoke(ability);
                return false;
            }
        }
        
        // Consume resources
        currentMana -= ability.manaCost;
        currentStamina -= ability.staminaCost;
        OnManaChanged?.Invoke(currentMana, maxMana);
        OnStaminaChanged?.Invoke(currentStamina, maxStamina);
        
        // Handle instant cast
        if (ability.castTime <= 0f)
        {
            ExecuteAbility(ability, target);
            StartCooldown(ability);
            OnAbilityCast?.Invoke(ability);
            return true;
        }
        
        // Start casting
        currentlyCasting = ability;
        castProgress = 0f;
        isCasting = true;
        
        OnAbilityCastStart?.Invoke(ability);
        
        return true;
    }
    
    /// <summary>
    /// Complete cast
    /// </summary>
    private void CompleteCast()
    {
        if (currentlyCasting == null) return;
        
        ExecuteAbility(currentlyCasting, CombatManager.Instance?.GetCurrentTarget());
        StartCooldown(currentlyCasting);
        
        OnAbilityCastComplete?.Invoke(currentlyCasting);
        OnAbilityCast?.Invoke(currentlyCasting);
        
        currentlyCasting = null;
        castProgress = 0f;
        isCasting = false;
    }
    
    /// <summary>
    /// Execute ability effect
    /// </summary>
    private void ExecuteAbility(AbilityData ability, GameObject target)
    {
        // Spawn effect
        if (ability.castEffect != null)
        {
            Vector3 spawnPos = ability.spawnAtTarget && target != null ? target.transform.position : transform.position;
            Instantiate(ability.castEffect, spawnPos, Quaternion.identity);
        }
        
        // Play sound
        if (ability.castSound != null)
        {
            AudioSource.PlayClipAtPoint(ability.castSound, transform.position);
        }
        
        // Apply damage
        if (ability.damage > 0f && target != null)
        {
            DamageSystem damageSystem = GetComponent<DamageSystem>();
            if (damageSystem != null)
            {
                // Temporarily set damage
                float originalDamage = damageSystem.GetBaseDamage();
                damageSystem.SetBaseDamage(ability.damage);
                damageSystem.DealDamageTo(target);
                damageSystem.SetBaseDamage(originalDamage);
            }
            else
            {
                // Direct damage
                HealthSystem targetHealth = target.GetComponent<HealthSystem>();
                targetHealth?.TakeDamage(ability.damage, ability.damageType, gameObject);
            }
        }
        
        // Apply healing
        if (ability.healing > 0f)
        {
            HealthSystem targetHealth = target != null ? target.GetComponent<HealthSystem>() : GetComponent<HealthSystem>();
            targetHealth?.Heal(ability.healing);
        }
        
        // Apply status effects
        foreach (var statusEffect in ability.statusEffects)
        {
            StatusEffectSystem statusSystem = target != null ? target.GetComponent<StatusEffectSystem>() : GetComponent<StatusEffectSystem>();
            statusSystem?.ApplyStatusEffect(statusEffect);
        }
        
        // Set global cooldown
        globalCooldownRemaining = globalCooldownDuration;
    }
    
    /// <summary>
    /// Interrupt current cast
    /// </summary>
    public void InterruptCast()
    {
        if (!isCasting) return;
        
        OnAbilityCastInterrupted?.Invoke(currentlyCasting);
        
        currentlyCasting = null;
        castProgress = 0f;
        isCasting = false;
    }
    
    /// <summary>
    /// Start cooldown for ability
    /// </summary>
    private void StartCooldown(AbilityData ability)
    {
        abilityCooldowns[ability.abilityId] = ability.cooldown;
        OnCooldownStart?.Invoke(ability.abilityId, ability.cooldown, ability.cooldown);
    }
    
    /// <summary>
    /// Check if ability is on cooldown
    /// </summary>
    public bool IsOnCooldown(string abilityId)
    {
        return abilityCooldowns.ContainsKey(abilityId) && abilityCooldowns[abilityId] > 0f;
    }
    
    /// <summary>
    /// Get remaining cooldown
    /// </summary>
    public float GetCooldownRemaining(string abilityId)
    {
        return abilityCooldowns.ContainsKey(abilityId) ? abilityCooldowns[abilityId] : 0f;
    }
    
    /// <summary>
    /// Learn ability
    /// </summary>
    public void LearnAbility(AbilityData ability)
    {
        if (!knownAbilities.Contains(ability))
        {
            knownAbilities.Add(ability);
        }
    }
    
    /// <summary>
    /// Forget ability
    /// </summary>
    public void ForgetAbility(string abilityId)
    {
        knownAbilities.RemoveAll(a => a.abilityId == abilityId);
    }
    
    /// <summary>
    /// Get ability by ID
    /// </summary>
    public AbilityData GetAbility(string abilityId)
    {
        return knownAbilities.Find(a => a.abilityId == abilityId);
    }
    
    /// <summary>
    /// Get all known abilities
    /// </summary>
    public List<AbilityData> GetKnownAbilities()
    {
        return new List<AbilityData>(knownAbilities);
    }
    
    /// <summary>
    /// Restore mana
    /// </summary>
    public void RestoreMana(float amount)
    {
        currentMana = Mathf.Min(currentMana + amount, maxMana);
        OnManaChanged?.Invoke(currentMana, maxMana);
    }
    
    /// <summary>
    /// Restore stamina
    /// </summary>
    public void RestoreStamina(float amount)
    {
        currentStamina = Mathf.Min(currentStamina + amount, maxStamina);
        OnStaminaChanged?.Invoke(currentStamina, maxStamina);
    }
    
    /// <summary>
    /// Set max mana
    /// </summary>
    public void SetMaxMana(float max)
    {
        maxMana = Mathf.Max(0f, max);
        currentMana = Mathf.Min(currentMana, maxMana);
        OnManaChanged?.Invoke(currentMana, maxMana);
    }
    
    /// <summary>
    /// Set max stamina
    /// </summary>
    public void SetMaxStamina(float max)
    {
        maxStamina = Mathf.Max(0f, max);
        currentStamina = Mathf.Min(currentStamina, maxStamina);
        OnStaminaChanged?.Invoke(currentStamina, maxStamina);
    }
    
    public float GetCurrentMana() => currentMana;
    public float GetMaxMana() => maxMana;
    public float GetManaPercent() => currentMana / maxMana;
    public float GetCurrentStamina() => currentStamina;
    public float GetMaxStamina() => maxStamina;
    public float GetStaminaPercent() => currentStamina / maxStamina;
    public bool IsCasting() => isCasting;
    public float GetCastProgress() => currentlyCasting != null ? castProgress / currentlyCasting.castTime : 0f;
    public AbilityData GetCurrentCast() => currentlyCasting;
}

/// <summary>
/// Ability Data - ScriptableObject defining an ability
/// </summary>
[CreateAssetMenu(fileName = "New Ability", menuName = "Combat/Ability")]
public class AbilityData : ScriptableObject
{
    [Header("Identity")]
    public string abilityId;
    public string abilityName;
    [TextArea(3, 5)]
    public string description;
    public Sprite icon;
    
    [Header("Costs")]
    public float manaCost = 0f;
    public float staminaCost = 0f;
    
    [Header("Casting")]
    public float castTime = 0f; // 0 = instant
    public float cooldown = 5f;
    public float range = 10f;
    public bool requiresTarget = true;
    
    [Header("Effects")]
    public float damage = 0f;
    public DamageType damageType = DamageType.Magic;
    public float healing = 0f;
    public List<StatusEffectData> statusEffects = new List<StatusEffectData>();
    
    [Header("Visual & Audio")]
    public GameObject castEffect;
    public AudioClip castSound;
    public bool spawnAtTarget = false;
    
    /// <summary>
    /// Validate ability data
    /// </summary>
    private void OnValidate()
    {
        if (string.IsNullOrEmpty(abilityId))
        {
            Debug.LogWarning($"Ability {name} has no ID!");
        }
        
        if (cooldown < 0f)
        {
            cooldown = 0f;
        }
        
        if (castTime < 0f)
        {
            castTime = 0f;
        }
    }
}
'''
    
    def generate_status_effect_system(self) -> str:
        """
        Generate Status Effect System
        
        Manages buffs, debuffs, and ongoing effects
        """
        return '''using UnityEngine;
using UnityEngine.Events;
using System;
using System.Collections.Generic;

/// <summary>
/// Status Effect System - Manages buffs, debuffs, and ongoing effects
/// Part of Module #177: Unity Combat System Intelligence
/// </summary>
public class StatusEffectSystem : MonoBehaviour
{
    [Header("Active Effects")]
    [SerializeField] private List<ActiveStatusEffect> activeEffects = new List<ActiveStatusEffect>();
    [SerializeField] private int maxEffects = 20;
    
    [Header("Immunity")]
    [SerializeField] private List<StatusEffectType> immunities = new List<StatusEffectType>();
    
    // Events
    public event Action<StatusEffectData> OnStatusEffectApplied;
    public event Action<StatusEffectData> OnStatusEffectRemoved;
    public event Action<StatusEffectData> OnStatusEffectRefreshed;
    
    [System.Serializable]
    public class ActiveStatusEffect
    {
        public StatusEffectData data;
        public float remainingDuration;
        public int stackCount;
        public float tickTimer;
        public GameObject source; // Who applied the effect
        
        public ActiveStatusEffect(StatusEffectData effectData, GameObject src)
        {
            data = effectData;
            remainingDuration = effectData.duration;
            stackCount = 1;
            tickTimer = 0f;
            source = src;
        }
    }
    
    private HealthSystem healthSystem;
    private DamageSystem damageSystem;
    private AbilitySystem abilitySystem;
    
    private void Awake()
    {
        healthSystem = GetComponent<HealthSystem>();
        damageSystem = GetComponent<DamageSystem>();
        abilitySystem = GetComponent<AbilitySystem>();
    }
    
    private void Update()
    {
        for (int i = activeEffects.Count - 1; i >= 0; i--)
        {
            var effect = activeEffects[i];
            
            // Update duration
            effect.remainingDuration -= Time.deltaTime;
            
            // Handle tick effects
            if (effect.data.tickInterval > 0f)
            {
                effect.tickTimer += Time.deltaTime;
                
                if (effect.tickTimer >= effect.data.tickInterval)
                {
                    ApplyTickEffect(effect);
                    effect.tickTimer = 0f;
                }
            }
            
            // Remove expired effects
            if (effect.remainingDuration <= 0f)
            {
                RemoveStatusEffect(effect);
            }
        }
    }
    
    /// <summary>
    /// Apply status effect
    /// </summary>
    public void ApplyStatusEffect(StatusEffectData effectData, GameObject source = null)
    {
        if (effectData == null) return;
        
        // Check immunity
        if (immunities.Contains(effectData.effectType))
        {
            Debug.Log($"Immune to {effectData.effectName}");
            return;
        }
        
        // Check for existing effect
        ActiveStatusEffect existing = activeEffects.Find(e => e.data.effectId == effectData.effectId);
        
        if (existing != null)
        {
            // Handle stacking
            if (effectData.stackable && existing.stackCount < effectData.maxStacks)
            {
                existing.stackCount++;
                existing.remainingDuration = effectData.duration; // Refresh duration
                ApplyStatModifiers(effectData);
                OnStatusEffectRefreshed?.Invoke(effectData);
            }
            else if (effectData.refreshable)
            {
                existing.remainingDuration = effectData.duration;
                OnStatusEffectRefreshed?.Invoke(effectData);
            }
            return;
        }
        
        // Check max effects
        if (activeEffects.Count >= maxEffects)
        {
            Debug.LogWarning("Max status effects reached!");
            return;
        }
        
        // Create new effect
        ActiveStatusEffect newEffect = new ActiveStatusEffect(effectData, source);
        activeEffects.Add(newEffect);
        
        // Apply immediate effects
        ApplyImmediateEffect(effectData);
        ApplyStatModifiers(effectData);
        
        // Spawn visual
        if (effectData.effectPrefab != null)
        {
            GameObject vfx = Instantiate(effectData.effectPrefab, transform);
            Destroy(vfx, effectData.duration);
        }
        
        // Play sound
        if (effectData.applySound != null)
        {
            AudioSource.PlayClipAtPoint(effectData.applySound, transform.position);
        }
        
        OnStatusEffectApplied?.Invoke(effectData);
    }
    
    /// <summary>
    /// Remove status effect
    /// </summary>
    public void RemoveStatusEffect(ActiveStatusEffect effect)
    {
        if (effect == null) return;
        
        // Remove stat modifiers
        RemoveStatModifiers(effect.data, effect.stackCount);
        
        // Play remove sound
        if (effect.data.removeSound != null)
        {
            AudioSource.PlayClipAtPoint(effect.data.removeSound, transform.position);
        }
        
        activeEffects.Remove(effect);
        OnStatusEffectRemoved?.Invoke(effect.data);
    }
    
    /// <summary>
    /// Remove status effect by ID
    /// </summary>
    public void RemoveStatusEffect(string effectId)
    {
        ActiveStatusEffect effect = activeEffects.Find(e => e.data.effectId == effectId);
        if (effect != null)
        {
            RemoveStatusEffect(effect);
        }
    }
    
    /// <summary>
    /// Remove all status effects of type
    /// </summary>
    public void RemoveEffectsByType(StatusEffectType type)
    {
        for (int i = activeEffects.Count - 1; i >= 0; i--)
        {
            if (activeEffects[i].data.effectType == type)
            {
                RemoveStatusEffect(activeEffects[i]);
            }
        }
    }
    
    /// <summary>
    /// Clear all status effects
    /// </summary>
    public void ClearAllEffects()
    {
        for (int i = activeEffects.Count - 1; i >= 0; i--)
        {
            RemoveStatusEffect(activeEffects[i]);
        }
    }
    
    /// <summary>
    /// Apply immediate effect
    /// </summary>
    private void ApplyImmediateEffect(StatusEffectData effectData)
    {
        if (effectData.instantDamage > 0f && healthSystem != null)
        {
            healthSystem.TakeDamage(effectData.instantDamage, effectData.damageType);
        }
        
        if (effectData.instantHealing > 0f && healthSystem != null)
        {
            healthSystem.Heal(effectData.instantHealing);
        }
    }
    
    /// <summary>
    /// Apply tick effect
    /// </summary>
    private void ApplyTickEffect(ActiveStatusEffect effect)
    {
        // Damage over time
        if (effect.data.damagePerTick > 0f && healthSystem != null)
        {
            float totalDamage = effect.data.damagePerTick * effect.stackCount;
            healthSystem.TakeDamage(totalDamage, effect.data.damageType, effect.source);
        }
        
        // Healing over time
        if (effect.data.healingPerTick > 0f && healthSystem != null)
        {
            float totalHealing = effect.data.healingPerTick * effect.stackCount;
            healthSystem.Heal(totalHealing);
        }
        
        // Mana drain/restore
        if (abilitySystem != null)
        {
            if (effect.data.manaPerTick != 0f)
            {
                float totalMana = effect.data.manaPerTick * effect.stackCount;
                if (totalMana > 0f)
                {
                    abilitySystem.RestoreMana(totalMana);
                }
                else
                {
                    // Drain mana (TODO: Add DrainMana method to AbilitySystem)
                }
            }
        }
    }
    
    /// <summary>
    /// Apply stat modifiers
    /// </summary>
    private void ApplyStatModifiers(StatusEffectData effectData)
    {
        if (damageSystem != null)
        {
            if (effectData.damageMultiplier != 0f)
            {
                damageSystem.AddDamageMultiplier(effectData.damageMultiplier);
            }
            
            if (effectData.criticalChanceBonus != 0f)
            {
                damageSystem.AddCriticalChance(effectData.criticalChanceBonus);
            }
        }
        
        if (healthSystem != null)
        {
            if (effectData.armorBonus != 0f)
            {
                healthSystem.AddArmor(effectData.armorBonus);
            }
        }
        
        // TODO: Movement speed, attack speed, etc.
    }
    
    /// <summary>
    /// Remove stat modifiers
    /// </summary>
    private void RemoveStatModifiers(StatusEffectData effectData, int stackCount)
    {
        if (damageSystem != null)
        {
            if (effectData.damageMultiplier != 0f)
            {
                damageSystem.AddDamageMultiplier(-effectData.damageMultiplier * stackCount);
            }
            
            if (effectData.criticalChanceBonus != 0f)
            {
                damageSystem.AddCriticalChance(-effectData.criticalChanceBonus * stackCount);
            }
        }
        
        if (healthSystem != null)
        {
            if (effectData.armorBonus != 0f)
            {
                healthSystem.AddArmor(-effectData.armorBonus * stackCount);
            }
        }
    }
    
    /// <summary>
    /// Check if has status effect
    /// </summary>
    public bool HasStatusEffect(string effectId)
    {
        return activeEffects.Find(e => e.data.effectId == effectId) != null;
    }
    
    /// <summary>
    /// Get active effect by ID
    /// </summary>
    public ActiveStatusEffect GetStatusEffect(string effectId)
    {
        return activeEffects.Find(e => e.data.effectId == effectId);
    }
    
    /// <summary>
    /// Get all active effects
    /// </summary>
    public List<ActiveStatusEffect> GetActiveEffects()
    {
        return new List<ActiveStatusEffect>(activeEffects);
    }
    
    /// <summary>
    /// Get effects by type
    /// </summary>
    public List<ActiveStatusEffect> GetEffectsByType(StatusEffectType type)
    {
        return activeEffects.FindAll(e => e.data.effectType == type);
    }
    
    /// <summary>
    /// Add immunity
    /// </summary>
    public void AddImmunity(StatusEffectType type)
    {
        if (!immunities.Contains(type))
        {
            immunities.Add(type);
        }
    }
    
    /// <summary>
    /// Remove immunity
    /// </summary>
    public void RemoveImmunity(StatusEffectType type)
    {
        immunities.Remove(type);
    }
}

/// <summary>
/// Status Effect Data - ScriptableObject defining a status effect
/// </summary>
[CreateAssetMenu(fileName = "New Status Effect", menuName = "Combat/Status Effect")]
public class StatusEffectData : ScriptableObject
{
    [Header("Identity")]
    public string effectId;
    public string effectName;
    [TextArea(2, 4)]
    public string description;
    public Sprite icon;
    public StatusEffectType effectType;
    
    [Header("Duration")]
    public float duration = 5f;
    public bool refreshable = true;
    public bool stackable = false;
    public int maxStacks = 1;
    
    [Header("Immediate Effects")]
    public float instantDamage = 0f;
    public float instantHealing = 0f;
    
    [Header("Tick Effects")]
    public float tickInterval = 1f; // 0 = no ticking
    public float damagePerTick = 0f;
    public float healingPerTick = 0f;
    public float manaPerTick = 0f;
    public DamageType damageType = DamageType.Magic;
    
    [Header("Stat Modifiers")]
    public float damageMultiplier = 0f; // +0.2 = 20% more damage
    public float armorBonus = 0f;
    public float criticalChanceBonus = 0f;
    public float movementSpeedMultiplier = 0f;
    
    [Header("Visual & Audio")]
    public GameObject effectPrefab;
    public AudioClip applySound;
    public AudioClip removeSound;
    
    private void OnValidate()
    {
        if (string.IsNullOrEmpty(effectId))
        {
            Debug.LogWarning($"Status Effect {name} has no ID!");
        }
        
        if (duration < 0f)
        {
            duration = 0f;
        }
        
        if (stackable && maxStacks < 1)
        {
            maxStacks = 1;
        }
    }
}

/// <summary>
/// Status effect types
/// </summary>
public enum StatusEffectType
{
    Buff,
    Debuff,
    DamageOverTime,
    HealOverTime,
    Stun,
    Root,
    Silence,
    Slow,
    Haste,
    Shield,
    Poison,
    Burn,
    Freeze,
    Bleed,
    Regeneration
}
'''
    
    def generate_all_ability_status_effect_systems(self) -> dict:
        """Generate all ability and status effect systems"""
        return {
            "AbilitySystem.cs": self.generate_ability_system(),
            "StatusEffectSystem.cs": self.generate_status_effect_system(),
        }
