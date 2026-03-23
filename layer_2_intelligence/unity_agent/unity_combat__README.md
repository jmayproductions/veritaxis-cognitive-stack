# Unity Combat System Intelligence - Module #177

Comprehensive combat system for Unity games with health, damage, abilities, weapons, projectiles, status effects, and combat UI.

## Overview

This module generates 9 complete Unity C# combat systems:

### Health & Damage Core (3 systems)
- **HealthSystem** - Health management with armor, resistances, regeneration
- **DamageSystem** - Damage calculation with critical hits and modifiers
- **CombatManager** - Combat state, targeting, and statistics tracking

### Ability & Status Effects (2 systems)
- **AbilitySystem** - Abilities with mana, stamina, cooldowns, and casting
- **StatusEffectSystem** - Buffs, debuffs, DoT, HoT, and stat modifiers

### Weapons & Projectiles (2 systems)
- **WeaponSystem** - Melee and ranged weapons with combos
- **Projectile** - Projectile movement, homing, piercing, and area effects

### Combat UI & Events (2 systems)
- **CombatUI** - Health bars, damage numbers, ability cooldowns, target display
- **CombatEvents** - Combat event tracking, statistics, and logging

## Installation

```python
from unity_combat import CombatEngine

engine = CombatEngine()
systems = engine.generate_all_combat_systems()

# Save systems to Unity project
for filename, code in systems.items():
    with open(f"Assets/Scripts/Combat/{filename}", "w") as f:
        f.write(code)
```

## Quick Start

### Health System

```csharp
// Add health to entity
HealthSystem health = gameObject.AddComponent<HealthSystem>();
health.SetMaxHealth(100f, healToFull: true);
health.SetArmor(20f); // Armor reduces physical damage
health.SetResistance(DamageType.Fire, 0.5f); // 50% fire resistance

// Take damage
health.TakeDamage(30f, DamageType.Physical);

// Heal
health.Heal(25f);

// Enable regeneration
health.canRegenerate = true;
health.regenerationRate = 5f; // 5 HP per second
health.regenerationDelay = 3f; // Start after 3s without damage

// Events
health.OnDamaged += (damage, currentHP) => Debug.Log($"Took {damage} damage!");
health.OnHealed += (amount, currentHP) => Debug.Log($"Healed {amount} HP");
health.OnDeath += () => Debug.Log("Entity died!");
```

### Damage System

```csharp
// Setup damage dealer
DamageSystem damage = gameObject.AddComponent<DamageSystem>();
damage.SetBaseDamage(25f);
damage.SetAttackPower(50f); // Scales with stats
damage.SetCriticalChance(0.15f); // 15% crit chance
damage.SetCriticalMultiplier(2.5f); // 250% damage on crit

// Add elemental damage
damage.AddDamageComponent(DamageType.Fire, 10f);
damage.AddDamageComponent(DamageType.Poison, 5f);

// Deal damage to target
damage.DealDamageTo(enemyGameObject);

// Damage multipliers (buffs/debuffs)
damage.AddDamageMultiplier(0.25f); // +25% damage
```

### Combat Manager

```csharp
// Start combat
CombatManager.Instance.StartCombat();

// Set target
CombatManager.Instance.SetTarget(enemyGameObject);

// Auto-target nearest enemy
GameObject target = CombatManager.Instance.AutoTarget();

// Register combat actions (resets timeout)
CombatManager.Instance.RegisterCombatAction();

// Get combat statistics
var stats = CombatManager.Instance.GetCombatStats(playerGameObject);
Debug.Log($"Total damage: {stats.totalDamageDealt}");
Debug.Log($"Kills: {stats.killCount}");
Debug.Log($"Critical hits: {stats.criticalHitCount}");

// Events
CombatManager.Instance.OnCombatStart += () => Debug.Log("Combat started!");
CombatManager.Instance.OnCombatEnd += () => Debug.Log("Combat ended!");
CombatManager.Instance.OnTargetChanged += (target) => Debug.Log($"Target: {target.name}");
```

### Ability System

```csharp
// Create ability data (ScriptableObject)
AbilityData fireball = ScriptableObject.CreateInstance<AbilityData>();
fireball.abilityId = "fireball";
fireball.abilityName = "Fireball";
fireball.manaCost = 30f;
fireball.castTime = 1.5f; // 1.5 second cast
fireball.cooldown = 5f;
fireball.damage = 75f;
fireball.damageType = DamageType.Fire;
fireball.range = 20f;
fireball.requiresTarget = true;

// Setup ability system
AbilitySystem abilities = gameObject.AddComponent<AbilitySystem>();
abilities.SetMaxMana(200f);
abilities.SetMaxStamina(150f);

// Learn ability
abilities.LearnAbility(fireball);

// Cast ability
abilities.CastAbility("fireball", targetGameObject);

// Check cooldown
bool onCooldown = abilities.IsOnCooldown("fireball");
float remaining = abilities.GetCooldownRemaining("fireball");

// Events
abilities.OnAbilityCast += (ability) => Debug.Log($"Cast {ability.abilityName}!");
abilities.OnAbilityCastInterrupted += (ability) => Debug.Log("Cast interrupted!");
```

### Status Effects

```csharp
// Create status effect (ScriptableObject)
StatusEffectData poison = ScriptableObject.CreateInstance<StatusEffectData>();
poison.effectId = "poison";
poison.effectName = "Poison";
poison.effectType = StatusEffectType.Poison;
poison.duration = 10f;
poison.tickInterval = 1f; // Tick every second
poison.damagePerTick = 5f;
poison.damageType = DamageType.Poison;
poison.stackable = true;
poison.maxStacks = 5;

// Apply status effect
StatusEffectSystem statusEffects = gameObject.AddComponent<StatusEffectSystem>();
statusEffects.ApplyStatusEffect(poison, attackerGameObject);

// Create buff
StatusEffectData strengthBuff = ScriptableObject.CreateInstance<StatusEffectData>();
strengthBuff.effectId = "strength";
strengthBuff.effectName = "Strength";
strengthBuff.effectType = StatusEffectType.Buff;
strengthBuff.duration = 30f;
strengthBuff.damageMultiplier = 0.5f; // +50% damage

statusEffects.ApplyStatusEffect(strengthBuff);

// Check effects
bool hasPoison = statusEffects.HasStatusEffect("poison");
var activeEffects = statusEffects.GetActiveEffects();

// Remove effect
statusEffects.RemoveStatusEffect("poison");

// Add immunity
statusEffects.AddImmunity(StatusEffectType.Stun);
```

### Weapon System

```csharp
// Create weapon (ScriptableObject)
WeaponData sword = ScriptableObject.CreateInstance<WeaponData>();
sword.weaponId = "iron_sword";
sword.weaponName = "Iron Sword";
sword.weaponType = WeaponType.Melee;
sword.baseDamage = 30f;
sword.attackSpeed = 1.2f;
sword.range = 2.5f;
sword.attackAngle = 120f;

// Combo system
sword.hasCombo = true;
sword.comboAttacks = new List<WeaponData.ComboAttack> {
    new WeaponData.ComboAttack { damageMultiplier = 1.0f }, // First hit
    new WeaponData.ComboAttack { damageMultiplier = 1.2f }, // Second hit
    new WeaponData.ComboAttack { damageMultiplier = 1.5f }  // Final hit
};

// Setup weapon system
WeaponSystem weapons = gameObject.AddComponent<WeaponSystem>();
weapons.EquipWeapon(sword);

// Attack
weapons.Attack(); // Performs combo automatically

// Events
weapons.OnAttackStart += (weapon) => Debug.Log("Attack started!");
weapons.OnAttackHit += (weapon) => Debug.Log("Hit!");
weapons.OnComboStep += (step) => Debug.Log($"Combo step {step}");
```

### Projectiles

```csharp
// Create projectile prefab with Projectile component
GameObject projectilePrefab = new GameObject("Fireball");
Projectile projectile = projectilePrefab.AddComponent<Projectile>();

// Configure projectile
projectile.speed = 25f;
projectile.maxLifetime = 5f;
projectile.maxDistance = 50f;
projectile.destroyOnImpact = true;

// Homing projectile
projectile.isHoming = true;
projectile.homingStrength = 8f;
projectile.SetTarget(enemyGameObject);

// Piercing projectile
projectile.piercing = true;
projectile.maxPierceCount = 3;

// Area effect
projectile.hasAreaEffect = true;
projectile.areaRadius = 5f;

// Spawn projectile (done automatically by WeaponSystem for ranged weapons)
Vector3 spawnPos = transform.position + transform.forward;
GameObject proj = Instantiate(projectilePrefab, spawnPos, Quaternion.identity);
Projectile projScript = proj.GetComponent<Projectile>();
projScript.Initialize(gameObject, transform.forward, 20f, 30f);
```

### Combat UI

```csharp
// Add CombatUI to Canvas
CombatUI combatUI = canvas.AddComponent<CombatUI>();

// Assign UI references in inspector:
// - healthBar (Slider)
// - healthText (TextMeshProUGUI)
// - manaBar, staminaBar
// - targetPanel (GameObject)
// - damageNumberPrefab
// - abilityBar (Transform)

// UI updates automatically via events
// Spawn custom damage number
combatUI.SpawnDamageNumber(
    amount: 150f,
    color: Color.yellow,
    worldPosition: enemyTransform.position
);
```

### Combat Events

```csharp
// Track combat events
CombatEvents.Instance.RegisterDamageDealt(player, enemy, 50f, isCritical: true, DamageType.Physical);
CombatEvents.Instance.RegisterKill(player, enemy);
CombatEvents.Instance.RegisterHealing(player, player, 30f);
CombatEvents.Instance.RegisterAbilityCast(player, fireballAbility);

// Get statistics
var stats = CombatEvents.Instance.GetSessionStats();
Debug.Log($"Session Duration: {stats.sessionDuration}s");
Debug.Log($"Total Damage: {stats.totalDamageDealt}");
Debug.Log($"Kills: {stats.killCount}");
Debug.Log($"Critical Rate: {stats.criticalHitCount / (float)stats.hitCount * 100f}%");

// Print summary
CombatEvents.Instance.PrintCombatSummary();

// Get event history
var recentEvents = CombatEvents.Instance.GetRecentEvents(10);
foreach (var evt in recentEvents) {
    Debug.Log($"[{evt.timestamp}] {evt.description}");
}

// Events
CombatEvents.Instance.OnDamageDealt += (attacker, target, damage, isCrit) => {
    Debug.Log($"{attacker.name} dealt {damage} damage!");
};
CombatEvents.Instance.OnKill += (killer, victim) => {
    Debug.Log($"{killer.name} eliminated {victim.name}!");
};
```

## Complete Combat Setup Example

```csharp
// Player setup
GameObject player = GameObject.FindGameObjectWithTag("Player");

// Health
HealthSystem health = player.AddComponent<HealthSystem>();
health.SetMaxHealth(200f, true);
health.SetArmor(30f);
health.canRegenerate = true;

// Damage
DamageSystem damage = player.AddComponent<DamageSystem>();
damage.SetBaseDamage(25f);
damage.SetCriticalChance(0.2f);

// Abilities
AbilitySystem abilities = player.AddComponent<AbilitySystem>();
abilities.SetMaxMana(150f);
abilities.SetMaxStamina(100f);
abilities.LearnAbility(fireballAbility);
abilities.LearnAbility(healAbility);

// Status Effects
StatusEffectSystem statusEffects = player.AddComponent<StatusEffectSystem>();

// Weapons
WeaponSystem weapons = player.AddComponent<WeaponSystem>();
weapons.EquipWeapon(swordWeapon);

// Enemy setup
GameObject enemy = new GameObject("Enemy");
enemy.AddComponent<HealthSystem>().SetMaxHealth(100f, true);
enemy.AddComponent<DamageSystem>().SetBaseDamage(15f);

// Start combat
CombatManager.Instance.SetTarget(enemy);
CombatManager.Instance.StartCombat();

// Attack
weapons.Attack();

// Cast ability
abilities.CastAbility("fireball", enemy);
```

## Integration

### With Inventory System (Module #176)

```csharp
// Equip weapon from inventory
void OnEquipWeapon(ItemData item) {
    if (item is EquipmentData equipment) {
        // Convert to weapon data
        WeaponData weapon = GetWeaponData(equipment);
        weaponSystem.EquipWeapon(weapon);
        
        // Apply weapon stats
        damageSystem.SetBaseDamage(equipment.GetStatValue("Damage"));
    }
}

// Use consumable for health
void OnUseHealthPotion(ItemData item) {
    float healAmount = item.GetStatValue("Healing");
    healthSystem.Heal(healAmount);
}

// Apply equipment stats
void UpdateEquipmentStats() {
    var stats = EquipmentManager.Instance.GetTotalStats();
    healthSystem.SetMaxHealth(100f + stats["Max HP"]);
    damageSystem.SetAttackPower(stats["Attack Power"]);
    damageSystem.SetCriticalChance(stats["Critical Chance"]);
}
```

### With Quest System (Module #174)

```csharp
// Quest: Kill 10 enemies
CombatEvents.Instance.OnKill += (killer, victim) => {
    if (killer.CompareTag("Player") && victim.CompareTag("Enemy")) {
        QuestManager.Instance.UpdateObjective(questId, "kill_enemies", 1);
    }
};

// Quest: Deal X damage
CombatEvents.Instance.OnDamageDealt += (attacker, target, damage, isCrit) => {
    if (attacker.CompareTag("Player")) {
        QuestManager.Instance.UpdateObjective(questId, "deal_damage", (int)damage);
    }
};

// Quest: Learn ability
abilitySystem.OnAbilityCast += (ability) => {
    if (ability.abilityId == "fireball") {
        QuestManager.Instance.CompleteObjective(questId, "cast_fireball");
    }
};
```

### With Save System (Module #173)

```csharp
[System.Serializable]
public class CombatSaveData {
    public float currentHealth;
    public float maxHealth;
    public float currentMana;
    public float currentStamina;
    public string equippedWeaponId;
    public List<string> knownAbilityIds;
    public List<ActiveStatusEffectData> activeEffects;
}

public void SaveCombat() {
    var saveData = new CombatSaveData {
        currentHealth = healthSystem.GetCurrentHealth(),
        maxHealth = healthSystem.GetMaxHealth(),
        currentMana = abilitySystem.GetCurrentMana(),
        currentStamina = abilitySystem.GetCurrentStamina(),
        equippedWeaponId = weaponSystem.GetEquippedWeapon()?.weaponId,
        knownAbilityIds = GetKnownAbilityIds(),
        activeEffects = SerializeActiveEffects()
    };
    SaveSystem.Instance.SaveData("combat", saveData);
}

public void LoadCombat() {
    var saveData = SaveSystem.Instance.LoadData<CombatSaveData>("combat");
    if (saveData != null) {
        healthSystem.SetMaxHealth(saveData.maxHealth);
        healthSystem.SetHealth(saveData.currentHealth);
        abilitySystem.RestoreMana(saveData.currentMana);
        abilitySystem.RestoreStamina(saveData.currentStamina);
        RestoreWeapon(saveData.equippedWeaponId);
        RestoreAbilities(saveData.knownAbilityIds);
        RestoreStatusEffects(saveData.activeEffects);
    }
}
```

## System Requirements

- Unity 2020.3 or higher
- TextMeshPro (for UI text)
- Physics system for hit detection

## Architecture

- **Event-Driven**: All systems use C# events for loose coupling
- **Component-Based**: Modular components attach to GameObjects
- **ScriptableObjects**: Data-driven design for abilities, weapons, status effects
- **Singleton Pattern**: Global managers (CombatManager, CombatEvents)
- **Stats System**: Flexible stat modifiers and bonuses
- **Layered Damage**: Multiple damage types, resistances, and modifiers

## Features

### Health System
- Armor damage reduction
- Damage type resistances (8 types)
- Health regeneration with delay
- Temporary invulnerability
- Death events and auto-destroy
- Max health modification

### Damage System
- Critical hit system with configurable chance/multiplier
- Multiple damage components (elemental damage)
- Attack power scaling
- Damage multipliers (stacking buffs)
- Visual and audio feedback
- Hit/critical effects

### Combat Manager
- Combat state tracking (in/out of combat)
- Combat timeout (auto-exit after inactivity)
- Target management with validation
- Auto-targeting nearest enemy
- Combat statistics per entity
- Combatant tracking

### Ability System
- Dual resource system (mana & stamina)
- Cast time with progress tracking
- Cooldown management
- Global cooldown
- Resource costs and regeneration
- Target requirements and range checks
- Ability learning system
- Cast interruption

### Status Effects
- 15 effect types (Buff, Debuff, DoT, HoT, CC, etc.)
- Stackable effects with max stacks
- Tick-based effects (damage/healing over time)
- Stat modifiers (damage, armor, crit, speed)
- Immunity system
- Refresh and duration management
- Visual effects and sounds

### Weapon System
- Melee and ranged weapon types
- Combo system with multiple steps
- Hit detection (sphere cast with angle)
- Attack cooldown/speed
- Projectile spawning for ranged
- Weapon model swapping
- Attack effects and sounds

### Projectile System
- Configurable speed and lifetime
- Homing missiles with target tracking
- Piercing (hit multiple targets)
- Area of effect damage with falloff
- Gravity support for arcing projectiles
- Trail effects
- Impact effects and sounds
- Collision detection

### Combat UI
- Health/mana/stamina bars with gradients
- Target health display
- Damage numbers (floating combat text)
- Critical hit highlighting
- Ability bar with cooldown overlays
- Status effect icons
- Combat state indicator

### Combat Events
- Comprehensive event tracking
- Session statistics (damage, kills, crits, etc.)
- Event history with timestamps
- Damage breakdown by type
- Ability usage tracking
- Combat summary printing
- Achievement integration ready

## Performance

- Event-driven updates minimize polling
- Efficient collision detection with layer masks
- Object pooling recommended for projectiles/damage numbers
- ScriptableObjects shared in memory
- Optimized sphere casts for hit detection

## License

Part of the AI Logic System - Module #177

---

**Module #177: Unity Combat System Intelligence**  
*9 comprehensive combat systems for Unity games*
