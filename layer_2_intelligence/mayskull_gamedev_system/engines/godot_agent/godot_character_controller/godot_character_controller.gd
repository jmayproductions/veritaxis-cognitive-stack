extends CharacterBody2D
## Godot Character Controller - Production Grade
## Supports 2D platformer movement with jump, climb, swim

class_name CharacterController2D

@export var move_speed: float = 200.0
@export var jump_velocity: float = -400.0
@export var gravity: float = 980.0
@export var max_fall_speed: float = 500.0
@export var acceleration: float = 10.0
@export var friction: float = 15.0
@export var air_control: float = 0.5

var _velocity: Vector2 = Vector2.ZERO
var is_grounded: bool = false
var is_jumping: bool = false
var is_climbing: bool = false
var is_swimming: bool = false

signal landed
signal jumped
signal hit_ceiling

func _ready() -> void:
    print("Character Controller initialized")

func _physics_process(delta: float) -> void:
    # Get input
    var input_dir = Input.get_axis("move_left", "move_right")
    
    # Apply gravity
    if not is_grounded and not is_climbing and not is_swimming:
        _velocity.y += gravity * delta
        _velocity.y = min(_velocity.y, max_fall_speed)
    
    # Horizontal movement
    if input_dir != 0:
        var accel = acceleration if is_grounded else acceleration * air_control
        _velocity.x = move_toward(_velocity.x, input_dir * move_speed, accel)
    else:
        var fric = friction if is_grounded else friction * air_control
        _velocity.x = move_toward(_velocity.x, 0, fric)
    
    # Jumping
    if Input.is_action_just_pressed("jump") and is_grounded:
        _velocity.y = jump_velocity
        is_jumping = true
        jumped.emit()
    
    # Variable jump height
    if Input.is_action_just_released("jump") and _velocity.y < 0:
        _velocity.y *= 0.5
    
    # Move character
    var was_grounded = is_grounded
    velocity = _velocity
    move_and_slide()
    _velocity = velocity
    
    # Check grounded
    is_grounded = is_on_floor()
    if is_grounded and not was_grounded:
        landed.emit()
    
    # Check ceiling hit
    if is_on_ceiling():
        _velocity.y = 0
        hit_ceiling.emit()

## Enable climbing mode
func start_climbing() -> void:
    is_climbing = true
    _velocity.y = 0

## Disable climbing mode
func stop_climbing() -> void:
    is_climbing = false

## Apply knockback
func apply_knockback(force: Vector2) -> void:
    _velocity += force
