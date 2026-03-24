extends Node
## Godot RPG System - Industry Grade
## Character stats, leveling, skills, equipment, party management, status effects

class_name RPGSystem

#region Data Classes

class CharacterStats:
    var character_name: String = "Hero"
    var level: int = 1
    var experience: int = 0
    var experience_to_next_level: int = 100
    
    # Base stats
    var max_hp: int = 100
    var current_hp: int = 100
    var max_mp: int = 50
    var current_mp: int = 50
    var attack: int = 10
    var defense: int = 5
    var magic_attack: int = 8
    var magic_defense: int = 5
    var speed: int = 10
    var luck: int = 5
    
    # Equipment slots
    var weapon: Equipment = null
    var armor: Equipment = null
    var accessory: Equipment = null
    
    # Learned skills
    var skills: Array[Skill] = []
    
    # Status effects
    var status_effects: Array[StatusEffect] = []
    
    func get_total_stat(stat_name: String) -> int:
        var base = get(stat_name) if stat_name in self else 0
        var bonus = 0
        
        # Add equipment bonuses
        if weapon and weapon.stat_modifiers.has(stat_name):
            bonus += weapon.stat_modifiers[stat_name]
        if armor and armor.stat_modifiers.has(stat_name):
            bonus += armor.stat_modifiers[stat_name]
        if accessory and accessory.stat_modifiers.has(stat_name):
            bonus += accessory.stat_modifiers[stat_name]
        
        return base + bonus

class Equipment:
    var equipment_name: String = ""
    var equipment_type: String = ""  # "weapon", "armor", "accessory"
    var stat_modifiers: Dictionary = {}  # {"attack": 5, "defense": 3}
    var special_effects: Array[String] = []

class Skill:
    var skill_name: String = ""
    var mp_cost: int = 0
    var power: int = 0
    var skill_type: String = "physical"  # "physical", "magical", "support"
    var target_type: String = "single"  # "single", "all", "self"
    var description: String = ""
    var level_required: int = 1

class StatusEffect:
    var effect_name: String = ""
    var duration: int = 3  # turns
    var stat_modifiers: Dictionary = {}
    var damage_per_turn: int = 0

#endregion

#region Signals

signal level_up(character: CharacterStats, new_level: int)
signal experience_gained(character: CharacterStats, amount: int)
signal skill_learned(character: CharacterStats, skill: Skill)
signal status_effect_applied(character: CharacterStats, effect: StatusEffect)
signal character_defeated(character: CharacterStats)

#endregion

#region Leveling System

## Add experience to character
func add_experience(character: CharacterStats, amount: int) -> void:
    character.experience += amount
    experience_gained.emit(character, amount)
    
    # Check for level up
    while character.experience >= character.experience_to_next_level:
        level_up_character(character)

## Level up character
func level_up_character(character: CharacterStats) -> void:
    character.level += 1
    character.experience -= character.experience_to_next_level
    
    # Increase stats
    character.max_hp += 10 + randi() % 5
    character.max_mp += 5 + randi() % 3
    character.attack += 2 + randi() % 3
    character.defense += 1 + randi() % 2
    character.magic_attack += 2 + randi() % 3
    character.magic_defense += 1 + randi() % 2
    character.speed += 1
    character.luck += 1
    
    # Heal to full
    character.current_hp = character.max_hp
    character.current_mp = character.max_mp
    
    # Calculate next level experience
    character.experience_to_next_level = int(100 * pow(1.5, character.level - 1))
    
    level_up.emit(character, character.level)
    
    # Check for new skills
    check_learned_skills(character)

## Check if character learns new skills
func check_learned_skills(character: CharacterStats) -> void:
    # Override with game-specific skill learning logic
    pass

#endregion

#region Combat System

## Calculate damage
func calculate_damage(attacker: CharacterStats, defender: CharacterStats, skill: Skill = null) -> int:
    var base_damage = 0
    
    if skill:
        if skill.skill_type == "physical":
            base_damage = attacker.get_total_stat("attack") + skill.power
            var defense = defender.get_total_stat("defense")
            base_damage = max(1, base_damage - defense / 2)
        elif skill.skill_type == "magical":
            base_damage = attacker.get_total_stat("magic_attack") + skill.power
            var magic_def = defender.get_total_stat("magic_defense")
            base_damage = max(1, base_damage - magic_def / 2)
    else:
        # Basic attack
        base_damage = attacker.get_total_stat("attack")
        var defense = defender.get_total_stat("defense")
        base_damage = max(1, base_damage - defense / 2)
    
    # Add variance
    var variance = randf_range(0.85, 1.15)
    base_damage = int(base_damage * variance)
    
    # Critical hit
    if randf() < attacker.luck / 100.0:
        base_damage *= 2
    
    return base_damage

## Apply damage to character
func apply_damage(character: CharacterStats, damage: int) -> void:
    character.current_hp = max(0, character.current_hp - damage)
    
    if character.current_hp <= 0:
        character_defeated.emit(character)

## Use skill
func use_skill(caster: CharacterStats, skill: Skill, targets: Array[CharacterStats]) -> void:
    # Check MP
    if caster.current_mp < skill.mp_cost:
        push_warning("Not enough MP to use " + skill.skill_name)
        return
    
    # Deduct MP
    caster.current_mp -= skill.mp_cost
    
    # Apply skill effects
    for target in targets:
        if skill.skill_type in ["physical", "magical"]:
            var damage = calculate_damage(caster, target, skill)
            apply_damage(target, damage)
        elif skill.skill_type == "support":
            # Heal or buff
            apply_healing(target, skill.power)

## Apply healing
func apply_healing(character: CharacterStats, amount: int) -> void:
    character.current_hp = min(character.max_hp, character.current_hp + amount)

#endregion

#region Equipment System

## Equip item
func equip_item(character: CharacterStats, equipment: Equipment) -> Equipment:
    var old_equipment: Equipment = null
    
    match equipment.equipment_type:
        "weapon":
            old_equipment = character.weapon
            character.weapon = equipment
        "armor":
            old_equipment = character.armor
            character.armor = equipment
        "accessory":
            old_equipment = character.accessory
            character.accessory = equipment
    
    return old_equipment  # Return old equipment for inventory

## Unequip item
func unequip_item(character: CharacterStats, slot: String) -> Equipment:
    var equipment: Equipment = null
    
    match slot:
        "weapon":
            equipment = character.weapon
            character.weapon = null
        "armor":
            equipment = character.armor
            character.armor = null
        "accessory":
            equipment = character.accessory
            character.accessory = null
    
    return equipment

#endregion

#region Status Effects

## Apply status effect
func apply_status_effect(character: CharacterStats, effect: StatusEffect) -> void:
    character.status_effects.append(effect)
    status_effect_applied.emit(character, effect)

## Update status effects (call each turn)
func update_status_effects(character: CharacterStats) -> void:
    for i in range(character.status_effects.size() - 1, -1, -1):
        var effect = character.status_effects[i]
        
        # Apply damage over time
        if effect.damage_per_turn > 0:
            apply_damage(character, effect.damage_per_turn)
        
        # Reduce duration
        effect.duration -= 1
        if effect.duration <= 0:
            character.status_effects.remove_at(i)

## Check if character has status effect
func has_status_effect(character: CharacterStats, effect_name: String) -> bool:
    for effect in character.status_effects:
        if effect.effect_name == effect_name:
            return true
    return false

#endregion

#region Party System

class Party:
    var members: Array[CharacterStats] = []
    var max_size: int = 4
    var gold: int = 0
    var inventory: Dictionary = {}  # item_name -> quantity
    
    func add_member(character: CharacterStats) -> bool:
        if members.size() < max_size:
            members.append(character)
            return true
        return false
    
    func remove_member(character: CharacterStats) -> void:
        members.erase(character)
    
    func get_alive_members() -> Array[CharacterStats]:
        var alive: Array[CharacterStats] = []
        for member in members:
            if member.current_hp > 0:
                alive.append(member)
        return alive
    
    func is_wiped() -> bool:
        return get_alive_members().is_empty()
    
    func add_gold(amount: int) -> void:
        gold += amount
    
    func add_item(item_name: String, quantity: int = 1) -> void:
        if inventory.has(item_name):
            inventory[item_name] += quantity
        else:
            inventory[item_name] = quantity

#endregion

func _ready() -> void:
    print("RPG System initialized - Industry Grade")
