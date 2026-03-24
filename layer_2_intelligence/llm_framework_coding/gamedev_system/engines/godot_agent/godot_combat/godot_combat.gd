extends Node
## Godot Combat System - Production Grade
## Damage calculation, hitboxes, combo system

class_name CombatSystem

class HitboxData:
    var position: Vector2
    var size: Vector2
    var damage: float
    var knockback: Vector2
    var team: int
    var lifetime: float
    var hits: Array = []

var _active_hitboxes: Array[HitboxData] = []

signal hit_landed(attacker: Node, target: Node, damage: float)
signal combo_extended(combo_count: int)

## Create hitbox
func create_hitbox(pos: Vector2, size: Vector2, damage: float, lifetime: float, team: int = 0, knockback: Vector2 = Vector2.ZERO) -> HitboxData:
    var hitbox = HitboxData.new()
    hitbox.position = pos
    hitbox.size = size
    hitbox.damage = damage
    hitbox.lifetime = lifetime
    hitbox.team = team
    hitbox.knockback = knockback
    
    _active_hitboxes.append(hitbox)
    return hitbox

## Check hitbox collisions
func check_hitbox_collision(hitbox: HitboxData, targets: Array[Node]) -> void:
    var rect = Rect2(hitbox.position - hitbox.size / 2, hitbox.size)
    
    for target in targets:
        # Skip if already hit
        if target in hitbox.hits:
            continue
        
        # Skip same team
        if target.has_method("get_team"):
            if target.get_team() == hitbox.team:
                continue
        
        # Check collision
        var target_pos = target.global_position if target is Node2D else Vector2.ZERO
        if rect.has_point(target_pos):
            apply_damage(target, hitbox.damage, hitbox.knockback)
            hitbox.hits.append(target)
            hit_landed.emit(null, target, hitbox.damage)

## Apply damage to target
func apply_damage(target: Node, damage: float, knockback: Vector2 = Vector2.ZERO) -> void:
    if target.has_method("take_damage"):
        target.take_damage(damage)
    
    if knockback != Vector2.ZERO and target.has_method("apply_knockback"):
        target.apply_knockback(knockback)

## Calculate damage with stats
func calculate_damage(base_damage: float, attacker_stats: Dictionary, defender_stats: Dictionary) -> Dictionary:
    var damage = base_damage
    
    # Apply attack stat
    if attacker_stats.has("attack"):
        damage += attacker_stats.attack
    
    # Apply defense
    if defender_stats.has("defense"):
        var defense_multiplier = 100.0 / (100.0 + defender_stats.defense)
        damage *= defense_multiplier
    
    # Critical hit
    var is_crit = false
    if attacker_stats.has("crit_chance"):
        is_crit = randf() < attacker_stats.crit_chance
        if is_crit and attacker_stats.has("crit_multiplier"):
            damage *= attacker_stats.crit_multiplier
    
    return {
        "damage": max(1.0, damage),
        "is_crit": is_crit
    }

## Process hitboxes
func _process(delta: float) -> void:
    for i in range(_active_hitboxes.size() - 1, -1, -1):
        var hitbox = _active_hitboxes[i]
        hitbox.lifetime -= delta
        if hitbox.lifetime <= 0:
            _active_hitboxes.remove_at(i)
