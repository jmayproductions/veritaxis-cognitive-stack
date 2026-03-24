extends Node
## Godot AI System - Industry Grade
## State machines, behavior trees, Navigation Server integration, sensing

class_name AISystem

#region State Machine

class StateMachine:
    var current_state: String = ""
    var previous_state: String = ""
    var states: Dictionary = {}
    var state_time: float = 0.0
    var owner_node: Node
    
    func _init(owner: Node, initial_state: String = "idle") -> void:
        owner_node = owner
        current_state = initial_state
    
    func add_state(state_name: String, enter_callback: Callable = Callable(), update_callback: Callable = Callable(), exit_callback: Callable = Callable()) -> void:
        states[state_name] = {
            "enter": enter_callback,
            "update": update_callback,
            "exit": exit_callback
        }
    
    func change_state(new_state: String) -> void:
        if current_state == new_state:
            return
        
        # Exit current state
        if states.has(current_state) and states[current_state].exit.is_valid():
            states[current_state].exit.call()
        
        previous_state = current_state
        current_state = new_state
        state_time = 0.0
        
        # Enter new state
        if states.has(new_state) and states[new_state].enter.is_valid():
            states[new_state].enter.call()
    
    func update(delta: float) -> void:
        state_time += delta
        
        if states.has(current_state) and states[current_state].update.is_valid():
            states[current_state].update.call(delta)

#endregion

#region Behavior Tree

class BTNode:
    enum Status { SUCCESS, FAILURE, RUNNING }
    var status: Status = Status.FAILURE
    
    func tick(agent: Node, delta: float) -> Status:
        return Status.FAILURE

class BTSelector extends BTNode:
    var children: Array[BTNode] = []
    
    func tick(agent: Node, delta: float) -> Status:
        for child in children:
            var result = child.tick(agent, delta)
            if result != Status.FAILURE:
                status = result
                return result
        status = Status.FAILURE
        return Status.FAILURE

class BTSequence extends BTNode:
    var children: Array[BTNode] = []
    
    func tick(agent: Node, delta: float) -> Status:
        for child in children:
            var result = child.tick(agent, delta)
            if result != Status.SUCCESS:
                status = result
                return result
        status = Status.SUCCESS
        return Status.SUCCESS

class BTCondition extends BTNode:
    var condition_callback: Callable
    
    func _init(callback: Callable) -> void:
        condition_callback = callback
    
    func tick(agent: Node, delta: float) -> Status:
        status = Status.SUCCESS if condition_callback.call(agent) else Status.FAILURE
        return status

class BTAction extends BTNode:
    var action_callback: Callable
    
    func _init(callback: Callable) -> void:
        action_callback = callback
    
    func tick(agent: Node, delta: float) -> Status:
        status = action_callback.call(agent, delta)
        return status

#endregion

#region Pathfinding

## Create navigation path to target
func find_path(from: Vector2, to: Vector2, navigation_map: RID) -> PackedVector2Array:
    var path = NavigationServer2D.map_get_path(navigation_map, from, to, true)
    return path

## Check if path is clear (raycast)
func is_path_clear(from: Vector2, to: Vector2, space_state: PhysicsDirectSpaceState2D, collision_mask: int = 1) -> bool:
    var query = PhysicsRayQueryParameters2D.create(from, to)
    query.collision_mask = collision_mask
    var result = space_state.intersect_ray(query)
    return result.is_empty()

## Get next point in path
func get_next_path_point(current_pos: Vector2, path: PackedVector2Array, arrival_distance: float = 5.0) -> Vector2:
    if path.is_empty():
        return current_pos
    
    # Remove points we've passed
    while path.size() > 0 and current_pos.distance_to(path[0]) < arrival_distance:
        path.remove_at(0)
    
    if path.is_empty():
        return current_pos
    
    return path[0]

#endregion

#region Sensing

## Check if target is visible (line of sight)
func can_see_target(from_pos: Vector2, target_pos: Vector2, space_state: PhysicsDirectSpaceState2D, view_distance: float = 500.0, collision_mask: int = 1) -> bool:
    var distance = from_pos.distance_to(target_pos)
    if distance > view_distance:
        return false
    
    return is_path_clear(from_pos, target_pos, space_state, collision_mask)

## Find targets in radius
func find_targets_in_radius(center: Vector2, radius: float, group_name: String, scene_tree: SceneTree) -> Array[Node]:
    var targets: Array[Node] = []
    var all_targets = scene_tree.get_nodes_in_group(group_name)
    
    for target in all_targets:
        if target is Node2D:
            var target_pos = (target as Node2D).global_position
            if center.distance_to(target_pos) <= radius:
                targets.append(target)
    
    return targets

## Get nearest target
func get_nearest_target(from_pos: Vector2, targets: Array[Node]) -> Node:
    if targets.is_empty():
        return null
    
    var nearest: Node = null
    var min_distance: float = INF
    
    for target in targets:
        if target is Node2D:
            var dist = from_pos.distance_to((target as Node2D).global_position)
            if dist < min_distance:
                min_distance = dist
                nearest = target
    
    return nearest

#endregion

#region Steering Behaviors

## Seek behavior - move towards target
func seek(current_pos: Vector2, target_pos: Vector2, max_speed: float) -> Vector2:
    var desired = (target_pos - current_pos).normalized() * max_speed
    return desired

## Flee behavior - move away from target
func flee(current_pos: Vector2, target_pos: Vector2, max_speed: float) -> Vector2:
    var desired = (current_pos - target_pos).normalized() * max_speed
    return desired

## Pursue behavior - intercept moving target
func pursue(current_pos: Vector2, current_vel: Vector2, target_pos: Vector2, target_vel: Vector2, max_speed: float, prediction_time: float = 1.0) -> Vector2:
    var predicted_pos = target_pos + target_vel * prediction_time
    return seek(current_pos, predicted_pos, max_speed)

## Wander behavior - random movement
func wander(current_vel: Vector2, wander_angle: float, wander_change: float, max_speed: float) -> Vector2:
    wander_angle += randf_range(-wander_change, wander_change)
    var circle_center = current_vel.normalized() * 2.0
    var displacement = Vector2(cos(wander_angle), sin(wander_angle)) * max_speed
    return circle_center + displacement

#endregion

func _ready() -> void:
    print("AI System initialized - Industry Grade")
