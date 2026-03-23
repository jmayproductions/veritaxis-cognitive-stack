"""
GameMaker Combat Engine - Production Grade
Melee, ranged, hitboxes, damage calculation, combo system
"""

class GmCombatEngine:
    def __init__(self):
        self.name = "gm_combat"
        self.category = "Gameplay Systems"
        self.version = "2.0.0"
        
    def generate_combat_system(self):
        return """
/// @description Combat System - Production Grade

#region Damage System

/// @function combat_damage_calculate(base_damage, attacker_stats, defender_stats)
/// @param {Real} base_damage
/// @param {Struct} attacker_stats - {attack: Real, crit_chance: Real, crit_multiplier: Real}
/// @param {Struct} defender_stats - {defense: Real, resistance: Real}
/// @returns {Struct}
function combat_damage_calculate(base_damage, attacker_stats, defender_stats) {
    var damage = base_damage + attacker_stats.attack;
    
    // Apply defense reduction
    var defense_reduction = defender_stats.defense / (defender_stats.defense + 100);
    damage *= (1 - defense_reduction);
    
    // Apply resistance
    damage *= (1 - defender_stats.resistance);
    
    // Critical hit check
    var is_crit = random(1) < attacker_stats.crit_chance;
    if (is_crit) {
        damage *= attacker_stats.crit_multiplier;
    }
    
    return {
        damage: max(1, floor(damage)),
        is_crit: is_crit
    };
}

/// @function combat_apply_damage(target_id, damage, knockback_force, knockback_dir)
/// @param {Id.Instance} target_id
/// @param {Real} damage
/// @param {Real} knockback_force
/// @param {Real} knockback_dir
function combat_apply_damage(target_id, damage, knockback_force = 0, knockback_dir = 0) {
    if (!instance_exists(target_id)) return;
    
    if (variable_instance_exists(target_id, "hp")) {
        target_id.hp -= damage;
        
        // Apply knockback
        if (knockback_force > 0) {
            if (variable_instance_exists(target_id, "knockback_x")) {
                target_id.knockback_x = lengthdir_x(knockback_force, knockback_dir);
                target_id.knockback_y = lengthdir_y(knockback_force, knockback_dir);
            }
        }
        
        // Trigger hit event
        if (variable_instance_exists(target_id, "on_hit")) {
            target_id.on_hit(damage);
        }
    }
}

#endregion

#region Hitbox System

/// @function combat_hitbox_create(x, y, width, height, damage, lifetime, team)
/// @returns {Struct}
function combat_hitbox_create(x, y, width, height, damage, lifetime, team = 0) {
    return {
        x: x,
        y: y,
        width: width,
        height: height,
        damage: damage,
        lifetime: lifetime,
        timer: 0,
        team: team,
        hit_list: ds_list_create(),
        active: true
    };
}

/// @function combat_hitbox_update(hitbox)
/// @param {Struct} hitbox
/// @returns {Bool}
function combat_hitbox_update(hitbox) {
    if (!hitbox.active) return false;
    
    hitbox.timer++;
    
    if (hitbox.timer >= hitbox.lifetime) {
        hitbox.active = false;
        ds_list_destroy(hitbox.hit_list);
        return false;
    }
    
    return true;
}

/// @function combat_hitbox_check_collision(hitbox, target_id)
/// @param {Struct} hitbox
/// @param {Id.Instance} target_id
/// @returns {Bool}
function combat_hitbox_check_collision(hitbox, target_id) {
    if (!hitbox.active) return false;
    if (!instance_exists(target_id)) return false;
    
    // Check if already hit
    if (ds_list_find_index(hitbox.hit_list, target_id) != -1) return false;
    
    // Check team
    if (variable_instance_exists(target_id, "team")) {
        if (target_id.team == hitbox.team) return false;
    }
    
    // Collision check
    var hit = point_in_rectangle(
        target_id.x, target_id.y,
        hitbox.x - hitbox.width / 2,
        hitbox.y - hitbox.height / 2,
        hitbox.x + hitbox.width / 2,
        hitbox.y + hitbox.height / 2
    );
    
    if (hit) {
        ds_list_add(hitbox.hit_list, target_id);
        return true;
    }
    
    return false;
}

#endregion

#region Combo System

/// @function combat_combo_init(window_frames)
/// @param {Real} window_frames
/// @returns {Struct}
function combat_combo_init(window_frames) {
    return {
        count: 0,
        window: window_frames,
        timer: 0,
        active: false
    };
}

/// @function combat_combo_hit(combo_data)
/// @param {Struct} combo_data
function combat_combo_hit(combo_data) {
    combo_data.count++;
    combo_data.timer = 0;
    combo_data.active = true;
}

/// @function combat_combo_update(combo_data)
/// @param {Struct} combo_data
function combat_combo_update(combo_data) {
    if (combo_data.active) {
        combo_data.timer++;
        if (combo_data.timer >= combo_data.window) {
            combo_data.count = 0;
            combo_data.active = false;
        }
    }
}

#endregion

show_debug_message("Combat System loaded - Production Grade v2.0");
"""
