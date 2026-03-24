extends CharacterBody2D
## Godot Platformer System - Industry Grade
## Complete platformer mechanics: double jump, wall slide, wall jump, dash, coyote time, jump buffering

class_name PlatformerController

#region Exports

@export_group("Movement")
@export var move_speed: float = 300.0
@export var acceleration: float = 1500.0
@export var friction: float = 1200.0
@export var air_acceleration: float = 800.0
@export var air_resistance: float = 200.0

@export_group("Jumping")
@export var jump_velocity: float = -500.0
@export var double_jump_velocity: float = -450.0
@export var variable_jump_height: bool = true
@export var jump_release_multiplier: float = 0.5
@export var coyote_time: float = 0.15
@export var jump_buffer_time: float = 0.1

@export_group("Wall Mechanics")
@export var wall_slide_speed: float = 100.0
@export var wall_jump_velocity: Vector2 = Vector2(400, -500)
@export var wall_jump_time: float = 0.2

@export_group("Dash")
@export var dash_speed: float = 600.0
@export var dash_duration: float = 0.2
@export var dash_cooldown: float = 1.0

@export_group("Physics")
@export var gravity: float = 1800.0
@export var max_fall_speed: float = 1000.0

#endregion

#region State Variables

var can_double_jump: bool = true
var can_dash: bool = true
var is_wall_sliding: bool = false
var is_dashing: bool = false

var coyote_timer: float = 0.0
var jump_buffer_timer: float = 0.0
var wall_jump_timer: float = 0.0
var dash_timer: float = 0.0
var dash_cooldown_timer: float = 0.0

var wall_normal: Vector2 = Vector2.ZERO

#endregion

#region Signals

signal jumped(jump_type: String)  # "normal", "double", "wall"
signal dashed
signal landed
signal wall_slide_started
signal wall_slide_ended

#endregion

func _ready() -> void:
    print("Platformer Controller initialized - Industry Grade")

func _physics_process(delta: float) -> void:
    var was_on_floor = is_on_floor()
    
    # Update timers
    _update_timers(delta)
    
    # Get input
    var input_dir = Input.get_axis("move_left", "move_right")
    
    # Handle dashing
    if is_dashing:
        _handle_dash()
        move_and_slide()
        return
    
    # Apply gravity
    if not is_on_floor():
        velocity.y += gravity * delta
        velocity.y = min(velocity.y, max_fall_speed)
        
        # Wall sliding
        if _check_wall_slide():
            velocity.y = min(velocity.y, wall_slide_speed)
    
    # Horizontal movement
    _handle_horizontal_movement(input_dir, delta)
    
    # Jumping
    _handle_jumping(input_dir)
    
    # Dash
    _handle_dash_input()
    
    # Move
    move_and_slide()
    
    # Post-movement checks
    if is_on_floor() and not was_on_floor:
        _on_landed()

func _update_timers(delta: float) -> void:
    # Coyote time
    if is_on_floor():
        coyote_timer = coyote_time
    else:
        coyote_timer = max(0, coyote_timer - delta)
    
    # Jump buffer
    jump_buffer_timer = max(0, jump_buffer_timer - delta)
    
    # Wall jump timer
    wall_jump_timer = max(0, wall_jump_timer - delta)
    
    # Dash timers
    dash_timer = max(0, dash_timer - delta)
    dash_cooldown_timer = max(0, dash_cooldown_timer - delta)

func _handle_horizontal_movement(input_dir: float, delta: float) -> void:
    # Wall jump override
    if wall_jump_timer > 0:
        return
    
    if input_dir != 0:
        var accel = acceleration if is_on_floor() else air_acceleration
        velocity.x = move_toward(velocity.x, input_dir * move_speed, accel * delta)
    else:
        var resist = friction if is_on_floor() else air_resistance
        velocity.x = move_toward(velocity.x, 0, resist * delta)

func _handle_jumping(input_dir: float) -> void:
    # Jump buffer
    if Input.is_action_just_pressed("jump"):
        jump_buffer_timer = jump_buffer_time
    
    # Wall jump
    if jump_buffer_timer > 0 and is_wall_sliding:
        _wall_jump(input_dir)
        jump_buffer_timer = 0
        return
    
    # Normal jump
    if jump_buffer_timer > 0 and coyote_timer > 0:
        _jump()
        jump_buffer_timer = 0
        return
    
    # Double jump
    if jump_buffer_timer > 0 and not is_on_floor() and can_double_jump and coyote_timer <= 0:
        _double_jump()
        jump_buffer_timer = 0
        return
    
    # Variable jump height
    if variable_jump_height and Input.is_action_just_released("jump") and velocity.y < 0:
        velocity.y *= jump_release_multiplier

func _jump() -> void:
    velocity.y = jump_velocity
    coyote_timer = 0
    can_double_jump = true
    jumped.emit("normal")

func _double_jump() -> void:
    velocity.y = double_jump_velocity
    can_double_jump = false
    jumped.emit("double")

func _wall_jump(input_dir: float) -> void:
    # Jump away from wall
    velocity = Vector2(wall_normal.x * wall_jump_velocity.x, wall_jump_velocity.y)
    wall_jump_timer = wall_jump_time
    can_double_jump = true
    
    # End wall slide
    is_wall_sliding = false
    wall_slide_ended.emit()
    
    jumped.emit("wall")

func _check_wall_slide() -> bool:
    # Must be moving down
    if velocity.y <= 0:
        if is_wall_sliding:
            is_wall_sliding = false
            wall_slide_ended.emit()
        return false
    
    # Check for wall
    var was_sliding = is_wall_sliding
    
    if is_on_wall():
        wall_normal = get_wall_normal()
        is_wall_sliding = true
        
        if not was_sliding:
            wall_slide_started.emit()
        
        return true
    
    if was_sliding:
        is_wall_sliding = false
        wall_slide_ended.emit()
    
    return false

func _handle_dash_input() -> void:
    if Input.is_action_just_pressed("dash") and can_dash and dash_cooldown_timer <= 0:
        _start_dash()

func _start_dash() -> void:
    is_dashing = true
    dash_timer = dash_duration
    dash_cooldown_timer = dash_cooldown
    
    # Dash direction
    var dash_dir = Vector2.ZERO
    dash_dir.x = Input.get_axis("move_left", "move_right")
    dash_dir.y = Input.get_axis("move_up", "move_down")
    
    if dash_dir == Vector2.ZERO:
        dash_dir.x = 1 if not is_flipped() else -1
    
    dash_dir = dash_dir.normalized()
    velocity = dash_dir * dash_speed
    
    dashed.emit()

func _handle_dash() -> void:
    if dash_timer <= 0:
        is_dashing = false
        velocity *= 0.5  # Slow down after dash

func _on_landed() -> void:
    can_double_jump = true
    can_dash = true
    landed.emit()

func is_flipped() -> bool:
    return velocity.x < 0

#region Helper Functions

## Reset all abilities (useful for respawn)
func reset_abilities() -> void:
    can_double_jump = true
    can_dash = true
    is_dashing = false
    is_wall_sliding = false
    dash_cooldown_timer = 0

## Apply external force (knockback, wind, etc.)
func apply_force(force: Vector2) -> void:
    velocity += force

#endregion
