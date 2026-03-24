extends CharacterBody3D
## Godot FPS Controller - Industry Grade
## First-person shooter mechanics - mouse look, movement, aiming, shooting, recoil, ADS, weapon switching

class_name FPSController

#region Exports

# Movement
@export_group("Movement")
@export var walk_speed: float = 5.0
@export var sprint_speed: float = 8.0
@export var crouch_speed: float = 2.5
@export var acceleration: float = 10.0
@export var friction: float = 8.0
@export var air_control: float = 0.3
@export var jump_velocity: float = 4.5
@export var gravity: float = 9.8

# Mouse Look
@export_group("Mouse Look")
@export var mouse_sensitivity: float = 0.002
@export var vertical_look_limit: float = 89.0
@export var head_bob_enabled: bool = true
@export var head_bob_intensity: float = 0.05
@export var head_bob_speed: float = 10.0

# Camera
@export_group("Camera")
@export var fov_default: float = 90.0
@export var fov_sprint: float = 100.0
@export var fov_ads: float = 65.0
@export var camera_transition_speed: float = 10.0

# Weapon
@export_group("Weapon")
@export var recoil_amount: float = 0.05
@export var recoil_recovery_speed: float = 5.0
@export var weapon_sway_amount: float = 0.02
@export var weapon_sway_speed: float = 5.0

#endregion

#region Signals

signal fired_weapon(weapon_index: int)
signal reloaded_weapon(weapon_index: int)
signal switched_weapon(from_index: int, to_index: int)
signal jumped()
signal landed(fall_distance: float)
signal took_damage(amount: float, source: Node3D)

#endregion

#region Node References

@onready var camera: Camera3D = $Head/Camera3D
@onready var head: Node3D = $Head
@onready var weapon_holder: Node3D = $Head/Camera3D/WeaponHolder

#endregion

#region State Variables

var current_speed: float = walk_speed
var is_sprinting: bool = false
var is_crouching: bool = false
var is_aiming: bool = false
var can_sprint: bool = true

# Camera
var camera_rotation: Vector2 = Vector2.ZERO
var head_bob_time: float = 0.0
var current_fov: float = fov_default

# Weapon
var current_weapon_index: int = 0
var weapons: Array[Weapon] = []
var recoil_offset: Vector2 = Vector2.ZERO
var weapon_sway_offset: Vector2 = Vector2.ZERO

# Physics
var fall_start_height: float = 0.0
var was_on_floor: bool = false

#endregion

#region Weapon Data

class Weapon:
    var weapon_name: String = ""
    var damage: float = 10.0
    var fire_rate: float = 0.1  # Seconds between shots
    var magazine_size: int = 30
    var current_ammo: int = 30
    var reserve_ammo: int = 120
    var reload_time: float = 2.0
    var recoil_pattern: Vector2 = Vector2(0, -0.5)
    var spread: float = 0.01
    var range: float = 100.0
    var is_automatic: bool = true
    var weapon_model: Node3D = null
    
    var time_since_last_shot: float = 0.0
    var is_reloading: bool = false
    var reload_timer: float = 0.0
    
    func can_fire() -> bool:
        return current_ammo > 0 and not is_reloading and time_since_last_shot >= fire_rate
    
    func fire() -> void:
        if can_fire():
            current_ammo -= 1
            time_since_last_shot = 0.0
    
    func reload() -> void:
        if reserve_ammo > 0 and current_ammo < magazine_size and not is_reloading:
            is_reloading = true
            reload_timer = reload_time
    
    func update_reload(delta: float) -> void:
        if is_reloading:
            reload_timer -= delta
            if reload_timer <= 0:
                var ammo_needed = magazine_size - current_ammo
                var ammo_to_add = min(ammo_needed, reserve_ammo)
                current_ammo += ammo_to_add
                reserve_ammo -= ammo_to_add
                is_reloading = false
                reload_timer = 0.0

#endregion

func _ready() -> void:
    # Capture mouse
    Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
    
    # Initialize default weapon
    var default_weapon = Weapon.new()
    default_weapon.weapon_name = "Rifle"
    weapons.append(default_weapon)
    
    print("FPS Controller initialized - Industry Grade")

func _input(event: InputEvent) -> void:
    # Mouse look
    if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
        handle_mouse_look(event.relative)
    
    # Toggle mouse capture
    if event.is_action_pressed("ui_cancel"):
        if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
            Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
        else:
            Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _process(delta: float) -> void:
    # Update weapon
    if weapons.size() > 0:
        var weapon = weapons[current_weapon_index]
        weapon.time_since_last_shot += delta
        weapon.update_reload(delta)
    
    # Handle shooting
    handle_shooting(delta)
    
    # Update camera effects
    update_camera_effects(delta)
    
    # Update weapon sway and recoil
    update_weapon_effects(delta)

func _physics_process(delta: float) -> void:
    # Handle input
    var input_dir = Input.get_vector("move_left", "move_right", "move_forward", "move_back")
    var direction = (transform.basis * Vector3(input_dir.x, 0, input_dir.y)).normalized()
    
    # Handle sprinting
    is_sprinting = Input.is_action_pressed("sprint") and input_dir.y < 0 and can_sprint and is_on_floor()
    
    # Handle crouching
    if Input.is_action_just_pressed("crouch"):
        is_crouching = !is_crouching
    
    # Handle aiming
    is_aiming = Input.is_action_pressed("aim")
    
    # Set speed
    if is_crouching:
        current_speed = crouch_speed
    elif is_sprinting:
        current_speed = sprint_speed
    else:
        current_speed = walk_speed
    
    # Apply gravity
    if not is_on_floor():
        velocity.y -= gravity * delta
    else:
        # Landing check
        if not was_on_floor:
            var fall_distance = fall_start_height - global_position.y
            if fall_distance > 1.0:
                landed.emit(fall_distance)
    
    # Track fall height
    if is_on_floor():
        fall_start_height = global_position.y
    was_on_floor = is_on_floor()
    
    # Handle jump
    if Input.is_action_just_pressed("jump") and is_on_floor():
        velocity.y = jump_velocity
        jumped.emit()
    
    # Calculate movement
    if is_on_floor():
        if direction:
            velocity.x = move_toward(velocity.x, direction.x * current_speed, acceleration * delta)
            velocity.z = move_toward(velocity.z, direction.z * current_speed, acceleration * delta)
        else:
            velocity.x = move_toward(velocity.x, 0, friction * delta)
            velocity.z = move_toward(velocity.z, 0, friction * delta)
    else:
        # Air control
        if direction:
            velocity.x = move_toward(velocity.x, direction.x * current_speed, acceleration * air_control * delta)
            velocity.z = move_toward(velocity.z, direction.z * current_speed, acceleration * air_control * delta)
    
    move_and_slide()

#region Mouse Look

func handle_mouse_look(mouse_delta: Vector2) -> void:
    # Horizontal rotation (body)
    rotate_y(-mouse_delta.x * mouse_sensitivity)
    
    # Vertical rotation (head)
    camera_rotation.x -= mouse_delta.y * mouse_sensitivity
    camera_rotation.x = clamp(camera_rotation.x, -deg_to_rad(vertical_look_limit), deg_to_rad(vertical_look_limit))
    
    if head:
        head.rotation.x = camera_rotation.x

#endregion

#region Camera Effects

func update_camera_effects(delta: float) -> void:
    if not camera:
        return
    
    # Head bob
    if head_bob_enabled and is_on_floor() and velocity.length() > 0.1:
        head_bob_time += delta * head_bob_speed * velocity.length() / current_speed
        var bob_offset = sin(head_bob_time) * head_bob_intensity
        camera.position.y = lerp(camera.position.y, bob_offset, delta * 10.0)
    else:
        camera.position.y = lerp(camera.position.y, 0.0, delta * 10.0)
    
    # FOV transitions
    var target_fov = fov_default
    if is_aiming:
        target_fov = fov_ads
    elif is_sprinting:
        target_fov = fov_sprint
    
    camera.fov = lerp(camera.fov, target_fov, delta * camera_transition_speed)

#endregion

#region Weapon System

func handle_shooting(delta: float) -> void:
    if weapons.is_empty():
        return
    
    var weapon = weapons[current_weapon_index]
    
    # Reload
    if Input.is_action_just_pressed("reload"):
        weapon.reload()
        if weapon.is_reloading:
            reloaded_weapon.emit(current_weapon_index)
    
    # Fire weapon
    var is_firing = Input.is_action_pressed("fire") if weapon.is_automatic else Input.is_action_just_pressed("fire")
    
    if is_firing and weapon.can_fire():
        fire_weapon(weapon)
    
    # Weapon switching
    if Input.is_action_just_pressed("weapon_next"):
        switch_weapon((current_weapon_index + 1) % weapons.size())
    elif Input.is_action_just_pressed("weapon_prev"):
        switch_weapon((current_weapon_index - 1 + weapons.size()) % weapons.size())

func fire_weapon(weapon: Weapon) -> void:
    weapon.fire()
    
    # Apply recoil
    recoil_offset += weapon.recoil_pattern * recoil_amount
    
    # Perform raycast
    if camera:
        var from = camera.global_position
        var spread_offset = Vector3(
            randf_range(-weapon.spread, weapon.spread),
            randf_range(-weapon.spread, weapon.spread),
            0
        )
        var to = from + (-camera.global_transform.basis.z + spread_offset) * weapon.range
        
        var space_state = get_world_3d().direct_space_state
        var query = PhysicsRayQueryParameters3D.create(from, to)
        query.exclude = [self]
        var result = space_state.intersect_ray(query)
        
        if result:
            # Hit something
            if result.collider.has_method("take_damage"):
                result.collider.take_damage(weapon.damage, self)
    
    fired_weapon.emit(current_weapon_index)

func switch_weapon(new_index: int) -> void:
    if new_index < 0 or new_index >= weapons.size() or new_index == current_weapon_index:
        return
    
    var old_index = current_weapon_index
    current_weapon_index = new_index
    switched_weapon.emit(old_index, new_index)

func update_weapon_effects(delta: float) -> void:
    # Recover from recoil
    recoil_offset = recoil_offset.lerp(Vector2.ZERO, delta * recoil_recovery_speed)
    
    # Apply recoil to camera
    if head:
        head.rotation.x = camera_rotation.x + recoil_offset.y
        head.rotation.y = recoil_offset.x
    
    # Weapon sway based on mouse movement
    if weapon_holder and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
        weapon_sway_offset = weapon_sway_offset.lerp(Vector2.ZERO, delta * weapon_sway_speed)
        weapon_holder.position.x = weapon_sway_offset.x
        weapon_holder.position.y = weapon_sway_offset.y

#endregion

#region Utility

func add_weapon(weapon: Weapon) -> void:
    weapons.append(weapon)

func take_damage(amount: float, source: Node3D = null) -> void:
    took_damage.emit(amount, source)

func get_current_weapon() -> Weapon:
    if weapons.is_empty():
        return null
    return weapons[current_weapon_index]

#endregion
