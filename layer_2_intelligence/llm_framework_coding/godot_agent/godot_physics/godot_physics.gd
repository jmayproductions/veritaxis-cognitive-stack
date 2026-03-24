extends Node
## Godot Physics System - Industry Grade
## RigidBody management, collision handling, force application, joints, raycasting

class_name PhysicsSystem

#region Force Application

## Apply impulse to rigid body
func apply_impulse(body: RigidBody2D, impulse: Vector2, position: Vector2 = Vector2.ZERO) -> void:
    if is_instance_valid(body):
        body.apply_impulse(impulse, position)

## Apply central impulse
func apply_central_impulse(body: RigidBody2D, impulse: Vector2) -> void:
    if is_instance_valid(body):
        body.apply_central_impulse(impulse)

## Apply force over time
func apply_force(body: RigidBody2D, force: Vector2, position: Vector2 = Vector2.ZERO) -> void:
    if is_instance_valid(body):
        body.apply_force(force, position)

## Apply torque (rotation force)
func apply_torque(body: RigidBody2D, torque: float) -> void:
    if is_instance_valid(body):
        body.apply_torque(torque)

#endregion

#region 3D Physics

## Apply impulse to 3D rigid body
func apply_impulse_3d(body: RigidBody3D, impulse: Vector3, position: Vector3 = Vector3.ZERO) -> void:
    if is_instance_valid(body):
        body.apply_impulse(impulse, position)

## Apply central impulse 3D
func apply_central_impulse_3d(body: RigidBody3D, impulse: Vector3) -> void:
    if is_instance_valid(body):
        body.apply_central_impulse(impulse)

## Apply force 3D
func apply_force_3d(body: RigidBody3D, force: Vector3, position: Vector3 = Vector3.ZERO) -> void:
    if is_instance_valid(body):
        body.apply_force(force, position)

## Apply torque 3D
func apply_torque_3d(body: RigidBody3D, torque: Vector3) -> void:
    if is_instance_valid(body):
        body.apply_torque(torque)

#endregion

#region Raycasting

## Perform 2D raycast
func raycast_2d(from: Vector2, to: Vector2, collision_mask: int = 0xFFFFFFFF, exclude: Array[RID] = []) -> Dictionary:
    var space_state = get_viewport().world_2d.direct_space_state
    var query = PhysicsRayQueryParameters2D.create(from, to)
    query.collision_mask = collision_mask
    query.exclude = exclude
    
    return space_state.intersect_ray(query)

## Perform 3D raycast
func raycast_3d(from: Vector3, to: Vector3, collision_mask: int = 0xFFFFFFFF, exclude: Array[RID] = []) -> Dictionary:
    var space_state = get_viewport().world_3d.direct_space_state
    var query = PhysicsRayQueryParameters3D.create(from, to)
    query.collision_mask = collision_mask
    query.exclude = exclude
    
    return space_state.intersect_ray(query)

## Check if point has line of sight to target
func has_line_of_sight_2d(from: Vector2, to: Vector2, collision_mask: int = 1) -> bool:
    var result = raycast_2d(from, to, collision_mask)
    return result.is_empty()

## Get hit position from raycast
func get_raycast_hit_position(raycast_result: Dictionary) -> Variant:
    if raycast_result.is_empty():
        return null
    return raycast_result.get("position", null)

#endregion

#region Shape Casting

## Perform sphere cast (3D)
func sphere_cast(from: Vector3, to: Vector3, radius: float, collision_mask: int = 0xFFFFFFFF) -> Dictionary:
    var space_state = get_viewport().world_3d.direct_space_state
    var query = PhysicsShapeQueryParameters3D.new()
    
    var shape = SphereShape3D.new()
    shape.radius = radius
    query.shape = shape
    query.collision_mask = collision_mask
    query.transform.origin = from
    
    # Cast along direction
    var direction = (to - from).normalized()
    var distance = from.distance_to(to)
    query.motion = direction * distance
    
    return space_state.cast_motion(query)

## Perform circle cast (2D)
func circle_cast(from: Vector2, to: Vector2, radius: float, collision_mask: int = 0xFFFFFFFF) -> Array:
    var space_state = get_viewport().world_2d.direct_space_state
    var query = PhysicsShapeQueryParameters2D.new()
    
    var shape = CircleShape2D.new()
    shape.radius = radius
    query.shape = shape
    query.collision_mask = collision_mask
    query.transform.origin = from
    
    # Get direction
    var direction = (to - from).normalized()
    var distance = from.distance_to(to)
    query.motion = direction * distance
    
    return space_state.intersect_shape(query)

#endregion

#region Collision Detection

## Get overlapping bodies in area (2D)
func get_overlapping_bodies_2d(position: Vector2, radius: float, collision_mask: int = 0xFFFFFFFF) -> Array:
    var space_state = get_viewport().world_2d.direct_space_state
    var query = PhysicsShapeQueryParameters2D.new()
    
    var shape = CircleShape2D.new()
    shape.radius = radius
    query.shape = shape
    query.collision_mask = collision_mask
    query.transform.origin = position
    
    var results = space_state.intersect_shape(query)
    var bodies = []
    for result in results:
        if result.has("collider"):
            bodies.append(result.collider)
    
    return bodies

## Get overlapping bodies in area (3D)
func get_overlapping_bodies_3d(position: Vector3, radius: float, collision_mask: int = 0xFFFFFFFF) -> Array:
    var space_state = get_viewport().world_3d.direct_space_state
    var query = PhysicsShapeQueryParameters3D.new()
    
    var shape = SphereShape3D.new()
    shape.radius = radius
    query.shape = shape
    query.collision_mask = collision_mask
    query.transform.origin = position
    
    var results = space_state.intersect_shape(query)
    var bodies = []
    for result in results:
        if result.has("collider"):
            bodies.append(result.collider)
    
    return bodies

## Check if point is inside body
func point_inside_body_2d(point: Vector2, body: PhysicsBody2D) -> bool:
    if not is_instance_valid(body):
        return false
    
    var shape_owners = body.get_shape_owners()
    for owner_id in shape_owners:
        var transform = body.shape_owner_get_transform(owner_id)
        var shape_count = body.shape_owner_get_shape_count(owner_id)
        
        for i in range(shape_count):
            var shape = body.shape_owner_get_shape(owner_id, i)
            if shape and shape.collide(transform, shape, Transform2D(0, point)):
                return true
    
    return false

#endregion

#region Joints

## Create pin joint between two bodies
func create_pin_joint_2d(body_a: Node2D, body_b: Node2D, position: Vector2) -> PinJoint2D:
    var joint = PinJoint2D.new()
    get_tree().root.add_child(joint)
    joint.global_position = position
    joint.node_a = joint.get_path_to(body_a)
    joint.node_b = joint.get_path_to(body_b)
    return joint

## Create spring joint
func create_spring_joint_2d(body_a: Node2D, body_b: Node2D, length: float, stiffness: float = 20.0, damping: float = 1.0) -> DampedSpringJoint2D:
    var joint = DampedSpringJoint2D.new()
    get_tree().root.add_child(joint)
    joint.node_a = joint.get_path_to(body_a)
    joint.node_b = joint.get_path_to(body_b)
    joint.length = length
    joint.stiffness = stiffness
    joint.damping = damping
    return joint

#endregion

#region Gravity

## Apply custom gravity to rigid body
func apply_gravity(body: RigidBody2D, gravity_vector: Vector2, delta: float) -> void:
    if is_instance_valid(body):
        var force = body.mass * gravity_vector
        body.apply_central_force(force)

## Create gravity well effect (attract to point)
func apply_gravity_well(body: RigidBody2D, well_position: Vector2, well_strength: float) -> void:
    if is_instance_valid(body):
        var direction = (well_position - body.global_position).normalized()
        var distance = body.global_position.distance_to(well_position)
        
        # Inverse square law
        var strength = well_strength / max(distance * distance, 1.0)
        var force = direction * strength * body.mass
        
        body.apply_central_force(force)

#endregion

func _ready() -> void:
    print("Physics System initialized - Industry Grade")
