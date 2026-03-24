extends Node
## Godot RTS System - Industry Grade
## Real-time strategy - unit selection, commands, formations, fog of war, resource management

class_name RTSSystem

#region Data Classes

class RTSUnit:
    var unit_id: int = -1
    var unit_name: String = ""
    var unit_type: String = "infantry"  # "infantry", "vehicle", "building", "worker"
    var team: int = 0
    var max_health: float = 100.0
    var current_health: float = 100.0
    var move_speed: float = 5.0
    var attack_range: float = 10.0
    var attack_damage: float = 10.0
    var attack_cooldown: float = 1.0
    var vision_range: float = 15.0
    var is_selected: bool = false
    var node: Node3D = null
    
    # State
    var current_command: String = "idle"  # "idle", "move", "attack", "patrol", "gather"
    var target_position: Vector3 = Vector3.ZERO
    var target_unit: RTSUnit = null
    var patrol_points: Array[Vector3] = []
    var current_patrol_index: int = 0
    var attack_timer: float = 0.0
    
    func is_alive() -> bool:
        return current_health > 0
    
    func take_damage(amount: float) -> void:
        current_health = max(0, current_health - amount)
    
    func can_attack() -> bool:
        return attack_timer >= attack_cooldown

class RTSBuilding:
    var building_id: int = -1
    var building_name: String = ""
    var building_type: String = "base"
    var team: int = 0
    var max_health: float = 500.0
    var current_health: float = 500.0
    var position: Vector3 = Vector3.ZERO
    var is_constructing: bool = false
    var construction_progress: float = 0.0
    var construction_time: float = 10.0
    var rally_point: Vector3 = Vector3.ZERO
    var production_queue: Array[String] = []
    var node: Node3D = null
    
    func is_complete() -> bool:
        return construction_progress >= construction_time

class Formation:
    var formation_type: String = "line"  # "line", "box", "wedge", "circle"
    var spacing: float = 2.0
    var units: Array[RTSUnit] = []
    
    func get_positions(center: Vector3, facing: Vector3) -> Array[Vector3]:
        var positions: Array[Vector3] = []
        var count = units.size()
        
        match formation_type:
            "line":
                for i in range(count):
                    var offset = (i - count / 2.0) * spacing
                    positions.append(center + facing.cross(Vector3.UP).normalized() * offset)
            "box":
                var side_length = ceil(sqrt(count))
                for i in range(count):
                    var x = (i % side_length - side_length / 2.0) * spacing
                    var z = (i / side_length - side_length / 2.0) * spacing
                    positions.append(center + Vector3(x, 0, z))
            "wedge":
                for i in range(count):
                    var row = floor(sqrt(i * 2))
                    var col = i - (row * (row + 1)) / 2
                    var x = (col - row / 2.0) * spacing
                    var z = -row * spacing
                    positions.append(center + Vector3(x, 0, z))
        
        return positions

#endregion

#region Signals

signal unit_selected(unit: RTSUnit)
signal unit_deselected(unit: RTSUnit)
signal units_selected(units: Array)
signal selection_cleared()
signal unit_command_issued(unit: RTSUnit, command: String)
signal unit_died(unit: RTSUnit)
signal building_constructed(building: RTSBuilding)
signal resources_changed(team: int, resource_type: String, amount: int)

#endregion

#region Properties

@export var enable_fog_of_war: bool = true
@export var fog_update_interval: float = 0.5
@export var max_selection_size: int = 50
@export var double_click_time: float = 0.3

var units: Array[RTSUnit] = []
var buildings: Array[RTSBuilding] = []
var selected_units: Array[RTSUnit] = []
var team_resources: Dictionary = {}  # team -> {resource_type -> amount}

# Selection
var selection_start: Vector2 = Vector2.ZERO
var is_box_selecting: bool = false
var last_click_time: float = 0.0
var last_clicked_unit: RTSUnit = null

# Fog of War
var fog_timer: float = 0.0
var explored_tiles: Dictionary = {}  # Vector2i -> bool
var visible_tiles: Dictionary = {}  # Vector2i -> bool

var next_unit_id: int = 0
var next_building_id: int = 0

#endregion

func _ready() -> void:
    # Initialize resources for teams
    for team in range(4):
        team_resources[team] = {"gold": 1000, "wood": 500, "food": 200}
    
    print("RTS System initialized - Industry Grade")

func _process(delta: float) -> void:
    # Update units
    for unit in units:
        update_unit(unit, delta)
    
    # Update buildings
    for building in buildings:
        update_building(building, delta)
    
    # Update fog of war
    if enable_fog_of_war:
        fog_timer += delta
        if fog_timer >= fog_update_interval:
            update_fog_of_war()
            fog_timer = 0.0

#region Unit Management

func create_unit(unit_type: String, position: Vector3, team: int) -> RTSUnit:
    var unit = RTSUnit.new()
    unit.unit_id = next_unit_id
    next_unit_id += 1
    unit.unit_type = unit_type
    unit.team = team
    unit.target_position = position
    units.append(unit)
    return unit

func remove_unit(unit: RTSUnit) -> void:
    if unit.is_selected:
        deselect_unit(unit)
    units.erase(unit)
    unit_died.emit(unit)

func update_unit(unit: RTSUnit, delta: float) -> void:
    if not unit.is_alive():
        remove_unit(unit)
        return
    
    # Update attack cooldown
    if unit.attack_timer < unit.attack_cooldown:
        unit.attack_timer += delta
    
    # Process commands
    match unit.current_command:
        "move":
            move_unit_to_position(unit, delta)
        "attack":
            attack_unit(unit, delta)
        "patrol":
            patrol_unit(unit, delta)

func move_unit_to_position(unit: RTSUnit, delta: float) -> void:
    if unit.node == null:
        return
    
    var direction = (unit.target_position - unit.node.global_position).normalized()
    var distance = unit.node.global_position.distance_to(unit.target_position)
    
    if distance > 0.5:
        unit.node.global_position += direction * unit.move_speed * delta
    else:
        unit.current_command = "idle"

func attack_unit(unit: RTSUnit, delta: float) -> void:
    if unit.target_unit == null or not unit.target_unit.is_alive():
        unit.current_command = "idle"
        return
    
    if unit.node == null:
        return
    
    var distance = unit.node.global_position.distance_to(unit.target_unit.node.global_position)
    
    if distance > unit.attack_range:
        # Move closer
        unit.target_position = unit.target_unit.node.global_position
        move_unit_to_position(unit, delta)
    else:
        # Attack
        if unit.can_attack():
            unit.target_unit.take_damage(unit.attack_damage)
            unit.attack_timer = 0.0

func patrol_unit(unit: RTSUnit, delta: float) -> void:
    if unit.patrol_points.is_empty():
        unit.current_command = "idle"
        return
    
    unit.target_position = unit.patrol_points[unit.current_patrol_index]
    move_unit_to_position(unit, delta)
    
    if unit.current_command == "idle":
        unit.current_patrol_index = (unit.current_patrol_index + 1) % unit.patrol_points.size()
        unit.current_command = "patrol"

#endregion

#region Selection System

func select_unit(unit: RTSUnit, add_to_selection: bool = false) -> void:
    if not add_to_selection:
        clear_selection()
    
    if not unit.is_selected and selected_units.size() < max_selection_size:
        unit.is_selected = true
        selected_units.append(unit)
        unit_selected.emit(unit)
        units_selected.emit(selected_units)

func deselect_unit(unit: RTSUnit) -> void:
    if unit.is_selected:
        unit.is_selected = false
        selected_units.erase(unit)
        unit_deselected.emit(unit)

func clear_selection() -> void:
    for unit in selected_units:
        unit.is_selected = false
    selected_units.clear()
    selection_cleared.emit()

func select_units_in_rect(rect: Rect2, camera: Camera3D) -> void:
    clear_selection()
    
    for unit in units:
        if unit.node == null:
            continue
        
        var screen_pos = camera.unproject_position(unit.node.global_position)
        if rect.has_point(screen_pos):
            select_unit(unit, true)

func select_all_units_of_type(unit_type: String) -> void:
    clear_selection()
    for unit in units:
        if unit.unit_type == unit_type:
            select_unit(unit, true)

#endregion

#region Command System

func issue_move_command(target_position: Vector3, formation_type: String = "line") -> void:
    if selected_units.is_empty():
        return
    
    if selected_units.size() == 1:
        var unit = selected_units[0]
        unit.current_command = "move"
        unit.target_position = target_position
        unit_command_issued.emit(unit, "move")
    else:
        # Formation movement
        var formation = Formation.new()
        formation.formation_type = formation_type
        formation.units = selected_units.duplicate()
        
        var facing = Vector3.FORWARD  # Calculate from selection center
        var positions = formation.get_positions(target_position, facing)
        
        for i in range(min(selected_units.size(), positions.size())):
            var unit = selected_units[i]
            unit.current_command = "move"
            unit.target_position = positions[i]
            unit_command_issued.emit(unit, "move")

func issue_attack_command(target_unit: RTSUnit) -> void:
    for unit in selected_units:
        unit.current_command = "attack"
        unit.target_unit = target_unit
        unit_command_issued.emit(unit, "attack")

func issue_patrol_command(patrol_points: Array[Vector3]) -> void:
    for unit in selected_units:
        unit.current_command = "patrol"
        unit.patrol_points = patrol_points.duplicate()
        unit.current_patrol_index = 0
        unit_command_issued.emit(unit, "patrol")

func issue_stop_command() -> void:
    for unit in selected_units:
        unit.current_command = "idle"
        unit_command_issued.emit(unit, "stop")

#endregion

#region Building System

func create_building(building_type: String, position: Vector3, team: int) -> RTSBuilding:
    var building = RTSBuilding.new()
    building.building_id = next_building_id
    next_building_id += 1
    building.building_type = building_type
    building.position = position
    building.team = team
    building.is_constructing = true
    buildings.append(building)
    return building

func update_building(building: RTSBuilding, delta: float) -> void:
    if building.is_constructing:
        building.construction_progress += delta
        if building.is_complete():
            building.is_constructing = false
            building_constructed.emit(building)

#endregion

#region Resource Management

func add_resources(team: int, resource_type: String, amount: int) -> void:
    if not team_resources.has(team):
        team_resources[team] = {}
    
    if not team_resources[team].has(resource_type):
        team_resources[team][resource_type] = 0
    
    team_resources[team][resource_type] += amount
    resources_changed.emit(team, resource_type, team_resources[team][resource_type])

func remove_resources(team: int, resource_type: String, amount: int) -> bool:
    if not has_resources(team, resource_type, amount):
        return false
    
    team_resources[team][resource_type] -= amount
    resources_changed.emit(team, resource_type, team_resources[team][resource_type])
    return true

func has_resources(team: int, resource_type: String, amount: int) -> bool:
    if not team_resources.has(team):
        return false
    if not team_resources[team].has(resource_type):
        return false
    return team_resources[team][resource_type] >= amount

func get_resources(team: int, resource_type: String) -> int:
    if not team_resources.has(team):
        return 0
    return team_resources[team].get(resource_type, 0)

#endregion

#region Fog of War

func update_fog_of_war() -> void:
    # Clear visible tiles
    visible_tiles.clear()
    
    # Update visibility based on unit vision
    for unit in units:
        if unit.node == null:
            continue
        reveal_area(unit.node.global_position, unit.vision_range)

func reveal_area(position: Vector3, radius: float) -> void:
    var tile_size = 2.0
    var start_x = int((position.x - radius) / tile_size)
    var end_x = int((position.x + radius) / tile_size)
    var start_z = int((position.z - radius) / tile_size)
    var end_z = int((position.z + radius) / tile_size)
    
    for x in range(start_x, end_x + 1):
        for z in range(start_z, end_z + 1):
            var tile = Vector2i(x, z)
            var tile_pos = Vector3(x * tile_size, 0, z * tile_size)
            if position.distance_to(tile_pos) <= radius:
                visible_tiles[tile] = true
                explored_tiles[tile] = true

func is_tile_visible(tile: Vector2i) -> bool:
    return visible_tiles.get(tile, false)

func is_tile_explored(tile: Vector2i) -> bool:
    return explored_tiles.get(tile, false)

#endregion

#region Query

func get_units_by_team(team: int) -> Array[RTSUnit]:
    var result: Array[RTSUnit] = []
    for unit in units:
        if unit.team == team:
            result.append(unit)
    return result

func get_units_in_radius(position: Vector3, radius: float) -> Array[RTSUnit]:
    var result: Array[RTSUnit] = []
    for unit in units:
        if unit.node and unit.node.global_position.distance_to(position) <= radius:
            result.append(unit)
    return result

#endregion
