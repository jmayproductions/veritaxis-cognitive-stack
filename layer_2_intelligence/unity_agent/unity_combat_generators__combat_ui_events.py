"""
Unity Combat System Intelligence - Combat UI & Events Generator
Module #177

Generates combat UI elements and combat event system.
"""


class CombatUIEventsGenerator:
    """Generator for combat UI and events systems"""
    
    def generate_combat_ui(self) -> str:
        """
        Generate Combat UI
        
        Displays health bars, damage numbers, cooldowns, and combat info
        """
        return '''using UnityEngine;
using UnityEngine.UI;
using TMPro;
using System.Collections.Generic;

/// <summary>
/// Combat UI - Displays health bars, damage numbers, cooldowns, and combat info
/// Part of Module #177: Unity Combat System Intelligence
/// </summary>
public class CombatUI : MonoBehaviour
{
    [Header("Health Display")]
    [SerializeField] private Slider healthBar;
    [SerializeField] private TextMeshProUGUI healthText;
    [SerializeField] private Image healthFillImage;
    [SerializeField] private Gradient healthColorGradient;
    
    [Header("Resource Display")]
    [SerializeField] private Slider manaBar;
    [SerializeField] private TextMeshProUGUI manaText;
    [SerializeField] private Slider staminaBar;
    [SerializeField] private TextMeshProUGUI staminaText;
    
    [Header("Target Display")]
    [SerializeField] private GameObject targetPanel;
    [SerializeField] private TextMeshProUGUI targetNameText;
    [SerializeField] private Slider targetHealthBar;
    [SerializeField] private TextMeshProUGUI targetHealthText;
    
    [Header("Damage Numbers")]
    [SerializeField] private GameObject damageNumberPrefab;
    [SerializeField] private Transform damageNumberContainer;
    [SerializeField] private Color normalDamageColor = Color.white;
    [SerializeField] private Color criticalDamageColor = Color.yellow;
    [SerializeField] private Color healingColor = Color.green;
    
    [Header("Status Effects")]
    [SerializeField] private Transform statusEffectContainer;
    [SerializeField] private GameObject statusEffectIconPrefab;
    
    [Header("Ability Bar")]
    [SerializeField] private Transform abilityBar;
    [SerializeField] private GameObject abilitySlotPrefab;
    private List<AbilitySlot> abilitySlots = new List<AbilitySlot>();
    
    [Header("Combat State")]
    [SerializeField] private GameObject combatIndicator;
    [SerializeField] private TextMeshProUGUI combatStateText;
    
    private HealthSystem playerHealth;
    private AbilitySystem playerAbilities;
    private GameObject currentTarget;
    
    private class AbilitySlot
    {
        public GameObject slotObject;
        public Image iconImage;
        public Image cooldownOverlay;
        public TextMeshProUGUI cooldownText;
        public TextMeshProUGUI hotkeyText;
        public AbilityData ability;
    }
    
    private void Start()
    {
        // Find player
        GameObject player = GameObject.FindGameObjectWithTag("Player");
        if (player != null)
        {
            playerHealth = player.GetComponent<HealthSystem>();
            playerAbilities = player.GetComponent<AbilitySystem>();
            
            // Subscribe to events
            if (playerHealth != null)
            {
                playerHealth.OnHealthChanged += UpdateHealthDisplay;
                playerHealth.OnDamaged += ShowDamageNumber;
                playerHealth.OnHealed += ShowHealingNumber;
            }
            
            if (playerAbilities != null)
            {
                playerAbilities.OnManaChanged += UpdateManaDisplay;
                playerAbilities.OnStaminaChanged += UpdateStaminaDisplay;
                playerAbilities.OnCooldownStart += UpdateAbilityCooldown;
            }
        }
        
        // Subscribe to combat manager
        if (CombatManager.Instance != null)
        {
            CombatManager.Instance.OnCombatStart += OnCombatStart;
            CombatManager.Instance.OnCombatEnd += OnCombatEnd;
            CombatManager.Instance.OnTargetChanged += OnTargetChanged;
        }
        
        // Initialize ability bar
        InitializeAbilityBar();
        
        // Hide target panel initially
        if (targetPanel != null)
        {
            targetPanel.SetActive(false);
        }
        
        // Hide combat indicator
        if (combatIndicator != null)
        {
            combatIndicator.SetActive(false);
        }
    }
    
    private void Update()
    {
        // Update ability cooldowns
        UpdateAbilityCooldowns();
        
        // Update target health
        UpdateTargetDisplay();
    }
    
    /// <summary>
    /// Update health display
    /// </summary>
    private void UpdateHealthDisplay(float current, float max)
    {
        if (healthBar != null)
        {
            healthBar.maxValue = max;
            healthBar.value = current;
        }
        
        if (healthText != null)
        {
            healthText.text = $"{Mathf.Ceil(current)} / {Mathf.Ceil(max)}";
        }
        
        // Update color
        if (healthFillImage != null && healthColorGradient != null)
        {
            float percent = current / max;
            healthFillImage.color = healthColorGradient.Evaluate(percent);
        }
    }
    
    /// <summary>
    /// Update mana display
    /// </summary>
    private void UpdateManaDisplay(float current, float max)
    {
        if (manaBar != null)
        {
            manaBar.maxValue = max;
            manaBar.value = current;
        }
        
        if (manaText != null)
        {
            manaText.text = $"{Mathf.Ceil(current)} / {Mathf.Ceil(max)}";
        }
    }
    
    /// <summary>
    /// Update stamina display
    /// </summary>
    private void UpdateStaminaDisplay(float current, float max)
    {
        if (staminaBar != null)
        {
            staminaBar.maxValue = max;
            staminaBar.value = current;
        }
        
        if (staminaText != null)
        {
            staminaText.text = $"{Mathf.Ceil(current)} / {Mathf.Ceil(max)}";
        }
    }
    
    /// <summary>
    /// Show damage number
    /// </summary>
    private void ShowDamageNumber(float damage, float remainingHealth)
    {
        SpawnDamageNumber(damage, normalDamageColor, playerHealth.transform.position);
    }
    
    /// <summary>
    /// Show healing number
    /// </summary>
    private void ShowHealingNumber(float healing, float currentHealth)
    {
        SpawnDamageNumber(healing, healingColor, playerHealth.transform.position);
    }
    
    /// <summary>
    /// Spawn damage number at position
    /// </summary>
    public void SpawnDamageNumber(float amount, Color color, Vector3 worldPosition)
    {
        if (damageNumberPrefab == null) return;
        
        // Convert world position to screen position
        Vector3 screenPos = Camera.main.WorldToScreenPoint(worldPosition + Vector3.up);
        
        // Spawn damage number
        GameObject numObj = Instantiate(damageNumberPrefab, damageNumberContainer != null ? damageNumberContainer : transform);
        numObj.transform.position = screenPos;
        
        // Setup text
        TextMeshProUGUI text = numObj.GetComponent<TextMeshProUGUI>();
        if (text != null)
        {
            text.text = Mathf.Ceil(amount).ToString();
            text.color = color;
        }
        
        // Add animation component
        DamageNumber damageNum = numObj.GetComponent<DamageNumber>();
        if (damageNum == null)
        {
            damageNum = numObj.AddComponent<DamageNumber>();
        }
        
        Destroy(numObj, 2f);
    }
    
    /// <summary>
    /// Initialize ability bar
    /// </summary>
    private void InitializeAbilityBar()
    {
        if (playerAbilities == null || abilityBar == null || abilitySlotPrefab == null) return;
        
        var abilities = playerAbilities.GetKnownAbilities();
        
        for (int i = 0; i < abilities.Count && i < 10; i++)
        {
            CreateAbilitySlot(abilities[i], (i + 1) % 10); // 1-9, 0
        }
    }
    
    /// <summary>
    /// Create ability slot
    /// </summary>
    private void CreateAbilitySlot(AbilityData ability, int hotkey)
    {
        GameObject slotObj = Instantiate(abilitySlotPrefab, abilityBar);
        
        AbilitySlot slot = new AbilitySlot
        {
            slotObject = slotObj,
            iconImage = slotObj.transform.Find("Icon")?.GetComponent<Image>(),
            cooldownOverlay = slotObj.transform.Find("CooldownOverlay")?.GetComponent<Image>(),
            cooldownText = slotObj.transform.Find("CooldownText")?.GetComponent<TextMeshProUGUI>(),
            hotkeyText = slotObj.transform.Find("HotkeyText")?.GetComponent<TextMeshProUGUI>(),
            ability = ability
        };
        
        // Setup icon
        if (slot.iconImage != null && ability.icon != null)
        {
            slot.iconImage.sprite = ability.icon;
        }
        
        // Setup hotkey text
        if (slot.hotkeyText != null)
        {
            slot.hotkeyText.text = hotkey.ToString();
        }
        
        // Hide cooldown overlay initially
        if (slot.cooldownOverlay != null)
        {
            slot.cooldownOverlay.fillAmount = 0f;
        }
        
        abilitySlots.Add(slot);
    }
    
    /// <summary>
    /// Update ability cooldowns
    /// </summary>
    private void UpdateAbilityCooldowns()
    {
        if (playerAbilities == null) return;
        
        foreach (var slot in abilitySlots)
        {
            if (slot.ability == null) continue;
            
            float cooldownRemaining = playerAbilities.GetCooldownRemaining(slot.ability.abilityId);
            float cooldownPercent = cooldownRemaining / slot.ability.cooldown;
            
            // Update cooldown overlay
            if (slot.cooldownOverlay != null)
            {
                slot.cooldownOverlay.fillAmount = cooldownPercent;
            }
            
            // Update cooldown text
            if (slot.cooldownText != null)
            {
                if (cooldownRemaining > 0f)
                {
                    slot.cooldownText.text = Mathf.Ceil(cooldownRemaining).ToString();
                    slot.cooldownText.gameObject.SetActive(true);
                }
                else
                {
                    slot.cooldownText.gameObject.SetActive(false);
                }
            }
        }
    }
    
    /// <summary>
    /// Update ability cooldown (event handler)
    /// </summary>
    private void UpdateAbilityCooldown(string abilityId, float duration, float remaining)
    {
        // Handled in Update loop
    }
    
    /// <summary>
    /// Update target display
    /// </summary>
    private void UpdateTargetDisplay()
    {
        if (currentTarget == null)
        {
            if (targetPanel != null)
            {
                targetPanel.SetActive(false);
            }
            return;
        }
        
        HealthSystem targetHealth = currentTarget.GetComponent<HealthSystem>();
        if (targetHealth == null || targetHealth.IsDead())
        {
            currentTarget = null;
            if (targetPanel != null)
            {
                targetPanel.SetActive(false);
            }
            return;
        }
        
        // Show target panel
        if (targetPanel != null)
        {
            targetPanel.SetActive(true);
        }
        
        // Update name
        if (targetNameText != null)
        {
            targetNameText.text = currentTarget.name;
        }
        
        // Update health bar
        if (targetHealthBar != null)
        {
            targetHealthBar.maxValue = targetHealth.GetMaxHealth();
            targetHealthBar.value = targetHealth.GetCurrentHealth();
        }
        
        // Update health text
        if (targetHealthText != null)
        {
            targetHealthText.text = $"{Mathf.Ceil(targetHealth.GetCurrentHealth())} / {Mathf.Ceil(targetHealth.GetMaxHealth())}";
        }
    }
    
    /// <summary>
    /// On combat start
    /// </summary>
    private void OnCombatStart()
    {
        if (combatIndicator != null)
        {
            combatIndicator.SetActive(true);
        }
        
        if (combatStateText != null)
        {
            combatStateText.text = "IN COMBAT";
        }
    }
    
    /// <summary>
    /// On combat end
    /// </summary>
    private void OnCombatEnd()
    {
        if (combatIndicator != null)
        {
            combatIndicator.SetActive(false);
        }
    }
    
    /// <summary>
    /// On target changed
    /// </summary>
    private void OnTargetChanged(GameObject newTarget)
    {
        currentTarget = newTarget;
    }
}

/// <summary>
/// Damage Number - Animated damage number component
/// </summary>
public class DamageNumber : MonoBehaviour
{
    [SerializeField] private float floatSpeed = 50f;
    [SerializeField] private float fadeSpeed = 1f;
    [SerializeField] private Vector3 randomOffset = new Vector3(30f, 0f, 0f);
    
    private TextMeshProUGUI text;
    private Vector3 velocity;
    
    private void Start()
    {
        text = GetComponent<TextMeshProUGUI>();
        
        // Random horizontal offset
        velocity = new Vector3(
            Random.Range(-randomOffset.x, randomOffset.x),
            floatSpeed,
            0f
        );
    }
    
    private void Update()
    {
        // Move upward
        transform.position += velocity * Time.deltaTime;
        
        // Fade out
        if (text != null)
        {
            Color color = text.color;
            color.a -= fadeSpeed * Time.deltaTime;
            text.color = color;
        }
    }
}
'''
    
    def generate_combat_events(self) -> str:
        """
        Generate Combat Events System
        
        Tracks and broadcasts combat events for logging and achievements
        """
        return '''using UnityEngine;
using UnityEngine.Events;
using System;
using System.Collections.Generic;

/// <summary>
/// Combat Events System - Tracks and broadcasts combat events
/// Part of Module #177: Unity Combat System Intelligence
/// </summary>
public class CombatEvents : MonoBehaviour
{
    public static CombatEvents Instance { get; private set; }
    
    [Header("Combat Statistics")]
    [SerializeField] private CombatSessionStats sessionStats = new CombatSessionStats();
    [SerializeField] private bool trackStatistics = true;
    
    [Header("Event History")]
    [SerializeField] private List<CombatEvent> eventHistory = new List<CombatEvent>();
    [SerializeField] private int maxHistorySize = 100;
    
    // Events
    public event Action<GameObject, GameObject, float, bool> OnDamageDealt; // attacker, target, damage, isCritical
    public event Action<GameObject, GameObject> OnKill; // killer, victim
    public event Action<GameObject, float> OnHealing; // target, amount
    public event Action<GameObject, StatusEffectData> OnStatusApplied;
    public event Action<GameObject, AbilityData> OnAbilityCast;
    public event Action<string> OnCombatEvent; // Generic combat event
    
    [System.Serializable]
    public class CombatSessionStats
    {
        public float totalDamageDealt;
        public float totalDamageTaken;
        public float totalHealingDone;
        public float totalHealingReceived;
        public int killCount;
        public int deathCount;
        public int hitCount;
        public int missCount;
        public int criticalHitCount;
        public int abilitiesCast;
        public float sessionDuration;
        public Dictionary<string, int> abilityUsageCount = new Dictionary<string, int>();
        public Dictionary<DamageType, float> damageByType = new Dictionary<DamageType, float>();
        
        public void Reset()
        {
            totalDamageDealt = 0f;
            totalDamageTaken = 0f;
            totalHealingDone = 0f;
            totalHealingReceived = 0f;
            killCount = 0;
            deathCount = 0;
            hitCount = 0;
            missCount = 0;
            criticalHitCount = 0;
            abilitiesCast = 0;
            sessionDuration = 0f;
            abilityUsageCount.Clear();
            damageByType.Clear();
        }
    }
    
    [System.Serializable]
    public class CombatEvent
    {
        public float timestamp;
        public string eventType;
        public GameObject source;
        public GameObject target;
        public float value;
        public string description;
        
        public CombatEvent(string type, GameObject src, GameObject tgt, float val, string desc)
        {
            timestamp = Time.time;
            eventType = type;
            source = src;
            target = tgt;
            value = val;
            description = desc;
        }
    }
    
    private void Awake()
    {
        if (Instance == null)
        {
            Instance = this;
            DontDestroyOnLoad(gameObject);
        }
        else
        {
            Destroy(gameObject);
        }
    }
    
    private void Update()
    {
        if (trackStatistics)
        {
            sessionStats.sessionDuration += Time.deltaTime;
        }
    }
    
    /// <summary>
    /// Register damage dealt
    /// </summary>
    public void RegisterDamageDealt(GameObject attacker, GameObject target, float damage, bool isCritical, DamageType damageType = DamageType.Physical)
    {
        OnDamageDealt?.Invoke(attacker, target, damage, isCritical);
        
        if (trackStatistics)
        {
            sessionStats.totalDamageDealt += damage;
            sessionStats.hitCount++;
            
            if (isCritical)
            {
                sessionStats.criticalHitCount++;
            }
            
            // Track by damage type
            if (!sessionStats.damageByType.ContainsKey(damageType))
            {
                sessionStats.damageByType[damageType] = 0f;
            }
            sessionStats.damageByType[damageType] += damage;
        }
        
        // Add to history
        AddEvent(new CombatEvent(
            "Damage",
            attacker,
            target,
            damage,
            $"{attacker.name} dealt {damage:F1} {(isCritical ? "CRITICAL " : "")}damage to {target.name}"
        ));
    }
    
    /// <summary>
    /// Register damage taken
    /// </summary>
    public void RegisterDamageTaken(GameObject target, float damage)
    {
        if (trackStatistics)
        {
            sessionStats.totalDamageTaken += damage;
        }
    }
    
    /// <summary>
    /// Register kill
    /// </summary>
    public void RegisterKill(GameObject killer, GameObject victim)
    {
        OnKill?.Invoke(killer, victim);
        
        if (trackStatistics)
        {
            sessionStats.killCount++;
        }
        
        AddEvent(new CombatEvent(
            "Kill",
            killer,
            victim,
            0f,
            $"{killer.name} killed {victim.name}"
        ));
        
        OnCombatEvent?.Invoke($"Kill: {killer.name} eliminated {victim.name}");
    }
    
    /// <summary>
    /// Register death
    /// </summary>
    public void RegisterDeath(GameObject entity)
    {
        if (trackStatistics)
        {
            sessionStats.deathCount++;
        }
        
        AddEvent(new CombatEvent(
            "Death",
            entity,
            null,
            0f,
            $"{entity.name} died"
        ));
    }
    
    /// <summary>
    /// Register healing
    /// </summary>
    public void RegisterHealing(GameObject healer, GameObject target, float amount)
    {
        OnHealing?.Invoke(target, amount);
        
        if (trackStatistics)
        {
            sessionStats.totalHealingDone += amount;
            
            // Check if healing self
            if (healer == target)
            {
                sessionStats.totalHealingReceived += amount;
            }
        }
        
        AddEvent(new CombatEvent(
            "Healing",
            healer,
            target,
            amount,
            $"{healer.name} healed {target.name} for {amount:F1}"
        ));
    }
    
    /// <summary>
    /// Register status effect applied
    /// </summary>
    public void RegisterStatusEffect(GameObject target, StatusEffectData effect)
    {
        OnStatusApplied?.Invoke(target, effect);
        
        AddEvent(new CombatEvent(
            "StatusEffect",
            null,
            target,
            0f,
            $"{effect.effectName} applied to {target.name}"
        ));
    }
    
    /// <summary>
    /// Register ability cast
    /// </summary>
    public void RegisterAbilityCast(GameObject caster, AbilityData ability)
    {
        OnAbilityCast?.Invoke(caster, ability);
        
        if (trackStatistics)
        {
            sessionStats.abilitiesCast++;
            
            // Track ability usage
            if (!sessionStats.abilityUsageCount.ContainsKey(ability.abilityId))
            {
                sessionStats.abilityUsageCount[ability.abilityId] = 0;
            }
            sessionStats.abilityUsageCount[ability.abilityId]++;
        }
        
        AddEvent(new CombatEvent(
            "Ability",
            caster,
            null,
            0f,
            $"{caster.name} cast {ability.abilityName}"
        ));
    }
    
    /// <summary>
    /// Register miss
    /// </summary>
    public void RegisterMiss(GameObject attacker, GameObject target)
    {
        if (trackStatistics)
        {
            sessionStats.missCount++;
        }
        
        AddEvent(new CombatEvent(
            "Miss",
            attacker,
            target,
            0f,
            $"{attacker.name} missed {target.name}"
        ));
    }
    
    /// <summary>
    /// Add event to history
    /// </summary>
    private void AddEvent(CombatEvent combatEvent)
    {
        eventHistory.Add(combatEvent);
        
        // Limit history size
        if (eventHistory.Count > maxHistorySize)
        {
            eventHistory.RemoveAt(0);
        }
    }
    
    /// <summary>
    /// Get combat statistics
    /// </summary>
    public CombatSessionStats GetSessionStats()
    {
        return sessionStats;
    }
    
    /// <summary>
    /// Get event history
    /// </summary>
    public List<CombatEvent> GetEventHistory()
    {
        return new List<CombatEvent>(eventHistory);
    }
    
    /// <summary>
    /// Get events by type
    /// </summary>
    public List<CombatEvent> GetEventsByType(string eventType)
    {
        return eventHistory.FindAll(e => e.eventType == eventType);
    }
    
    /// <summary>
    /// Get recent events
    /// </summary>
    public List<CombatEvent> GetRecentEvents(int count)
    {
        int startIndex = Mathf.Max(0, eventHistory.Count - count);
        return eventHistory.GetRange(startIndex, eventHistory.Count - startIndex);
    }
    
    /// <summary>
    /// Clear event history
    /// </summary>
    public void ClearHistory()
    {
        eventHistory.Clear();
    }
    
    /// <summary>
    /// Reset session statistics
    /// </summary>
    public void ResetSessionStats()
    {
        sessionStats.Reset();
    }
    
    /// <summary>
    /// Print combat summary
    /// </summary>
    public void PrintCombatSummary()
    {
        Debug.Log("=== Combat Session Summary ===");
        Debug.Log($"Duration: {sessionStats.sessionDuration:F1}s");
        Debug.Log($"Damage Dealt: {sessionStats.totalDamageDealt:F1}");
        Debug.Log($"Damage Taken: {sessionStats.totalDamageTaken:F1}");
        Debug.Log($"Healing Done: {sessionStats.totalHealingDone:F1}");
        Debug.Log($"Kills: {sessionStats.killCount}");
        Debug.Log($"Deaths: {sessionStats.deathCount}");
        Debug.Log($"Hits: {sessionStats.hitCount} (Critical: {sessionStats.criticalHitCount})");
        Debug.Log($"Misses: {sessionStats.missCount}");
        Debug.Log($"Abilities Cast: {sessionStats.abilitiesCast}");
        
        if (sessionStats.hitCount > 0)
        {
            float critRate = (float)sessionStats.criticalHitCount / sessionStats.hitCount * 100f;
            Debug.Log($"Critical Hit Rate: {critRate:F1}%");
        }
        
        if (sessionStats.hitCount + sessionStats.missCount > 0)
        {
            float accuracy = (float)sessionStats.hitCount / (sessionStats.hitCount + sessionStats.missCount) * 100f;
            Debug.Log($"Accuracy: {accuracy:F1}%");
        }
        
        Debug.Log("======================");
    }
}
'''
    
    def generate_all_combat_ui_events_systems(self) -> dict:
        """Generate all combat UI and events systems"""
        return {
            "CombatUI.cs": self.generate_combat_ui(),
            "CombatEvents.cs": self.generate_combat_events(),
        }
