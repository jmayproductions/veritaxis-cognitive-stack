extends Node
## Godot Tower Defense System - Industry Grade
## Tower placement, enemy waves, pathfinding, tower upgrades, economy

class_name TowerDefenseSystem

#region Data Classes

class Tower:
    var tower_id: int = -1
    var tower_name: String = ""
    var tower_type: String = "basic"  # "basic", "sniper", "splash", "slow", "support"
    var level: int = 1
    var position: Vector3 = Vector3.ZERO
    var range: float = 10.0
    var damage: float = 10.0
    var fire_rate: float = 1.0  # Shots per second
    var projectile_speed: float = 20.0
    var cost: int = 100
    var upgrade_cost: int = 150
    var sell_value: int = 75
    var special_effect: String = ""  # "slow", "splash", "pierce", "chain"
    var node: Node3D = null
    
    # State
    var current_target: Enemy = null
    var fire_timer: float = 0.0
    var kills: int = 0
    
    func can_fire() -> bool:
        return fire_timer >= (1.0 / fire_rate)
    
    func fire() -> void:
        if can_fire():
            fire_timer = 0.0
    
    func is_in_range(enemy: Enemy) -> bool:
        if node == null or enemy.node == null:
            return false
        return node.global_position.distance_to(enemy.node.global_position) <= range
    
    func get_upgrade_cost() -> int:
        return int(upgrade_cost * pow(1.5, level - 1))

class Enemy:
    var enemy_id: int = -1
    var enemy_name: String = ""
    var enemy_type: String = "basic"
    var max_health: float = 100.0
    var current_health: float = 100.0
    var move_speed: float = 5.0
    var armor: float = 0.0
    var bounty: int = 10
    var damage_to_base: int = 1
    var node: Node3D = null
    
    # Pathfinding
    var path: Array[Vector3] = []
    var current_path_index: int = 0
    
    # Status effects
    var slow_amount: float = 0.0
    var slow_duration: float = 0.0
    
    func is_alive() -> bool:
        return current_health > 0
    
    func take_damage(amount: float) -> void:
        var actual_damage = max(1, amount - armor)
        current_health -= actual_damage
    
    func get_current_speed() -> float:
        return move_speed * (1.0 - slow_amount)
    
    func apply_slow(amount: float, duration: float) -> void:
        slow_amount = max(slow_amount, amount)
        slow_duration = max(slow_duration, duration)

class Wave:
    var wave_number: int = 1
    var enemies: Array[Dictionary] = []  # [{"type": "basic", "count": 10, "interval": 1.0}]
    var reward: int = 100
    var is_active: bool = false
    var enemies_spawned: int = 0
    var spawn_timer: float = 0.0
    var current_group_index: int = 0
    var current_group_count: int = 0

class TowerType:
    var type_id: String = ""
    var display_name: String = ""
    var base_cost: int = 100
    var base_damage: float = 10.0
    var base_range: float = 10.0
    var base_fire_rate: float = 1.0
    var projectile_speed: float = 20.0
    var special_effect: String = ""
    var description: String = ""

#endregion

#region Signals

signal tower_placed(tower: Tower)
signal tower_upgraded(tower: Tower, new_level: int)
signal tower_sold(tower: Tower, refund: int)
signal enemy_spawned(enemy: Enemy)
signal enemy_killed(enemy: Enemy, tower: Tower)
signal enemy_reached_end(enemy: Enemy)
signal wave_started(wave: Wave)
signal wave_completed(wave: Wave)
signal game_over(waves_survived: int)
signal currency_changed(amount: int)
signal lives_changed(remaining: int)

#endregion

#region Properties

@export var starting_currency: int = 500
@export var starting_lives: int = 20
@export var currency_per_wave: int = 100

var towers: Array[Tower] = []
var enemies: Array[Enemy] = []
var waves: Array[Wave] = []
var tower_types: Dictionary = {}  # type_id -> TowerType

var current_currency: int = starting_currency
var current_lives: int = starting_lives
var current_wave_index: int = -1
var current_wave: Wave = null
var is_game_over: bool = false

var waypoints: Array[Vector3] = []
var next_tower_id: int = 0
var next_enemy_id: int = 0

#endregion

func _ready() -> void:
    initialize_tower_types()
    generate_waves()
    print("Tower Defense System initialized - Industry Grade")

func _process(delta: float) -> void:
    # Update towers
    for tower in towers:
        update_tower(tower, delta)
    
    # Update enemies
    for i in range(enemies.size() - 1, -1, -1):
        update_enemy(enemies[i], delta)
    
    # Update wave spawning
    if current_wave and current_wave.is_active:
        update_wave_spawning(delta)

#region Initialization

func initialize_tower_types() -> void:
    # Basic Tower
    var basic = TowerType.new()
    basic.type_id = "basic"
    basic.display_name = "Basic Tower"
    basic.base_cost = 100
    basic.base_damage = 10.0
    basic.base_range = 10.0
    basic.base_fire_rate = 1.0
    tower_types["basic"] = basic
    
    # Sniper Tower
    var sniper = TowerType.new()
    sniper.type_id = "sniper"
    sniper.display_name = "Sniper Tower"
    sniper.base_cost = 200
    sniper.base_damage = 50.0
    sniper.base_range = 20.0
    sniper.base_fire_rate = 0.5
    tower_types["sniper"] = sniper
    
    # Splash Tower
    var splash = TowerType.new()
    splash.type_id = "splash"
    splash.display_name = "Splash Tower"
    splash.base_cost = 150
    splash.base_damage = 15.0
    splash.base_range = 8.0
    splash.base_fire_rate = 0.8
    splash.special_effect = "splash"
    tower_types["splash"] = splash
    
    # Slow Tower
    var slow = TowerType.new()
    slow.type_id = "slow"
    slow.display_name = "Slow Tower"
    slow.base_cost = 120
    slow.base_damage = 5.0
    slow.base_range = 12.0
    slow.base_fire_rate = 2.0
    slow.special_effect = "slow"
    tower_types["slow"] = slow

func generate_waves() -> void:
    for i in range(1, 21):  # 20 waves
        var wave = Wave.new()
        wave.wave_number = i
        
        # Increase difficulty
        var enemy_count = 5 + i * 2
        var enemy_health_mult = 1.0 + i * 0.2
        
        wave.enemies.append({
            "type": "basic",
            "count": enemy_count,
            "interval": max(0.5, 2.0 - i * 0.05),
            "health_mult": enemy_health_mult
        })
        
        wave.reward = 50 + i * 25
        waves.append(wave)

#endregion

#region Tower Management

func place_tower(tower_type: String, position: Vector3) -> Tower:
    if not tower_types.has(tower_type):
        return null
    
    var type_data = tower_types[tower_type]
    
    if current_currency < type_data.base_cost:
        push_warning("Not enough currency")
        return null
    
    var tower = Tower.new()
    tower.tower_id = next_tower_id
    next_tower_id += 1
    tower.tower_type = tower_type
    tower.tower_name = type_data.display_name
    tower.position = position
    tower.damage = type_data.base_damage
    tower.range = type_data.base_range
    tower.fire_rate = type_data.base_fire_rate
    tower.projectile_speed = type_data.projectile_speed
    tower.cost = type_data.base_cost
    tower.special_effect = type_data.special_effect
    
    towers.append(tower)
    modify_currency(-tower.cost)
    tower_placed.emit(tower)
    
    return tower

func upgrade_tower(tower: Tower) -> bool:
    var cost = tower.get_upgrade_cost()
    
    if current_currency < cost:
        return false
    
    tower.level += 1
    tower.damage *= 1.2
    tower.range *= 1.1
    tower.fire_rate *= 1.1
    
    modify_currency(-cost)
    tower_upgraded.emit(tower, tower.level)
    return true

func sell_tower(tower: Tower) -> void:
    var refund = tower.sell_value + int(tower.get_upgrade_cost() * 0.7 * (tower.level - 1))
    towers.erase(tower)
    modify_currency(refund)
    tower_sold.emit(tower, refund)

func update_tower(tower: Tower, delta: float) -> void:
    tower.fire_timer += delta
    
    # Find target
    if tower.current_target == null or not tower.current_target.is_alive() or not tower.is_in_range(tower.current_target):
        tower.current_target = find_best_target(tower)
    
    # Fire at target
    if tower.current_target and tower.can_fire():
        fire_tower(tower)

func find_best_target(tower: Tower) -> Enemy:
    var best_target: Enemy = null
    var best_progress: float = -1.0
    
    for enemy in enemies:
        if not enemy.is_alive():
            continue
        
        if tower.is_in_range(enemy):
            # Target furthest along path
            if enemy.current_path_index > best_progress:
                best_progress = enemy.current_path_index
                best_target = enemy
    
    return best_target

func fire_tower(tower: Tower) -> void:
    tower.fire()
    
    if tower.current_target:
        apply_damage_to_enemy(tower.current_target, tower.damage, tower)
        
        # Special effects
        match tower.special_effect:
            "slow":
                tower.current_target.apply_slow(0.5, 2.0)
            "splash":
                apply_splash_damage(tower.current_target.node.global_position, 3.0, tower.damage * 0.5, tower)

func apply_splash_damage(position: Vector3, radius: float, damage: float, tower: Tower) -> void:
    for enemy in enemies:
        if enemy.node and enemy.node.global_position.distance_to(position) <= radius:
            apply_damage_to_enemy(enemy, damage, tower)

func apply_damage_to_enemy(enemy: Enemy, damage: float, tower: Tower) -> void:
    enemy.take_damage(damage)
    
    if not enemy.is_alive():
        kill_enemy(enemy, tower)

#endregion

#region Enemy Management

func spawn_enemy(enemy_type: String, health_mult: float = 1.0) -> Enemy:
    var enemy = Enemy.new()
    enemy.enemy_id = next_enemy_id
    next_enemy_id += 1
    enemy.enemy_type = enemy_type
    enemy.max_health = 100.0 * health_mult
    enemy.current_health = enemy.max_health
    enemy.move_speed = 5.0
    enemy.bounty = int(10 * health_mult)
    enemy.path = waypoints.duplicate()
    enemies.append(enemy)
    enemy_spawned.emit(enemy)
    return enemy

func update_enemy(enemy: Enemy, delta: float) -> void:
    if not enemy.is_alive():
        return
    
    # Update status effects
    if enemy.slow_duration > 0:
        enemy.slow_duration -= delta
        if enemy.slow_duration <= 0:
            enemy.slow_amount = 0.0
    
    # Move along path
    if enemy.node and enemy.current_path_index < enemy.path.size():
        var target_pos = enemy.path[enemy.current_path_index]
        var direction = (target_pos - enemy.node.global_position).normalized()
        var distance = enemy.node.global_position.distance_to(target_pos)
        
        if distance > 0.5:
            enemy.node.global_position += direction * enemy.get_current_speed() * delta
        else:
            enemy.current_path_index += 1
            if enemy.current_path_index >= enemy.path.size():
                enemy_reached_end(enemy)

func enemy_reached_end(enemy: Enemy) -> void:
    modify_lives(-enemy.damage_to_base)
    enemies.erase(enemy)
    enemy_reached_end.emit(enemy)

func kill_enemy(enemy: Enemy, tower: Tower) -> void:
    modify_currency(enemy.bounty)
    enemies.erase(enemy)
    if tower:
        tower.kills += 1
    enemy_killed.emit(enemy, tower)

#endregion

#region Wave Management

func start_wave(wave_index: int = -1) -> bool:
    if wave_index == -1:
        wave_index = current_wave_index + 1
    
    if wave_index >= waves.size():
        return false
    
    current_wave_index = wave_index
    current_wave = waves[wave_index]
    current_wave.is_active = true
    current_wave.enemies_spawned = 0
    current_wave.spawn_timer = 0.0
    current_wave.current_group_index = 0
    current_wave.current_group_count = 0
    
    wave_started.emit(current_wave)
    return true

func update_wave_spawning(delta: float) -> void:
    if current_wave.current_group_index >= current_wave.enemies.size():
        # Check if wave is complete
        if enemies.is_empty():
            complete_wave()
        return
    
    var group = current_wave.enemies[current_wave.current_group_index]
    current_wave.spawn_timer += delta
    
    if current_wave.spawn_timer >= group["interval"]:
        current_wave.spawn_timer = 0.0
        spawn_enemy(group["type"], group.get("health_mult", 1.0))
        current_wave.current_group_count += 1
        current_wave.enemies_spawned += 1
        
        if current_wave.current_group_count >= group["count"]:
            current_wave.current_group_index += 1
            current_wave.current_group_count = 0

func complete_wave() -> void:
    if current_wave:
        modify_currency(current_wave.reward)
        wave_completed.emit(current_wave)
        current_wave.is_active = false
        current_wave = null

func start_next_wave() -> bool:
    return start_wave()

#endregion

#region Economy

func modify_currency(amount: int) -> void:
    current_currency += amount
    currency_changed.emit(current_currency)

func modify_lives(amount: int) -> void:
    current_lives += amount
    lives_changed.emit(current_lives)
    
    if current_lives <= 0:
        trigger_game_over()

func can_afford(cost: int) -> bool:
    return current_currency >= cost

#endregion

#region Game State

func trigger_game_over() -> void:
    is_game_over = true
    game_over.emit(current_wave_index)

func restart_game() -> void:
    towers.clear()
    enemies.clear()
    current_currency = starting_currency
    current_lives = starting_lives
    current_wave_index = -1
    current_wave = null
    is_game_over = false
    next_tower_id = 0
    next_enemy_id = 0

#endregion

#region Utility

func set_waypoints(new_waypoints: Array[Vector3]) -> void:
    waypoints = new_waypoints

func get_tower_at_position(position: Vector3, radius: float = 1.0) -> Tower:
    for tower in towers:
        if tower.position.distance_to(position) <= radius:
            return tower
    return null

#endregion
