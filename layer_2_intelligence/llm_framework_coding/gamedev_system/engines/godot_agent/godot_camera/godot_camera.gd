extends Camera2D
## Godot Camera System - Industry Grade
## Follow target, shake effects, smooth zoom, screen bounds, cinematic transitions

class_name CameraSystem

#region Exports

@export_group("Follow")
@export var follow_target: Node2D
@export var follow_smoothing: float = 5.0
@export var follow_offset: Vector2 = Vector2.ZERO
@export var look_ahead_distance: float = 50.0
@export var look_ahead_smoothing: float = 3.0

@export_group("Boundaries")
@export var use_bounds: bool = false
@export var bounds_rect: Rect2 = Rect2(0, 0, 1920, 1080)

@export_group("Shake")
@export var shake_decay: float = 5.0

@export_group("Zoom")
@export var min_zoom: float = 0.5
@export var max_zoom: float = 3.0
@export var zoom_smoothing: float = 8.0

#endregion

#region State

var shake_strength: float = 0.0
var shake_offset: Vector2 = Vector2.ZERO
var target_zoom: float = 1.0
var look_ahead_offset: Vector2 = Vector2.ZERO
var previous_target_position: Vector2 = Vector2.ZERO

#endregion

#region Signals

signal zoom_changed(new_zoom: float)
signal shake_started(strength: float)
signal shake_ended
signal bounds_reached(edge: String)

#endregion

func _ready() -> void:
    if follow_target:
        global_position = follow_target.global_position + follow_offset
        previous_target_position = follow_target.global_position
    
    target_zoom = zoom.x
    print("Camera System initialized - Industry Grade")

func _process(delta: float) -> void:
    if follow_target and is_instance_valid(follow_target):
        _update_follow(delta)
    
    _update_shake(delta)
    _update_zoom(delta)
    _apply_bounds()

#region Follow System

func _update_follow(delta: float) -> void:
    # Calculate look-ahead
    var target_velocity = (follow_target.global_position - previous_target_position) / delta
    var look_ahead = target_velocity.normalized() * look_ahead_distance
    look_ahead_offset = look_ahead_offset.lerp(look_ahead, look_ahead_smoothing * delta)
    
    # Calculate target position
    var target_pos = follow_target.global_position + follow_offset + look_ahead_offset
    
    # Smooth follow
    global_position = global_position.lerp(target_pos, follow_smoothing * delta)
    
    previous_target_position = follow_target.global_position

## Set follow target
func set_follow_target(target: Node2D) -> void:
    follow_target = target
    if target:
        previous_target_position = target.global_position

## Snap to target immediately
func snap_to_target() -> void:
    if follow_target and is_instance_valid(follow_target):
        global_position = follow_target.global_position + follow_offset

#endregion

#region Shake System

func _update_shake(delta: float) -> void:
    if shake_strength > 0:
        shake_strength = max(0, shake_strength - shake_decay * delta)
        
        # Random shake offset
        shake_offset = Vector2(
            randf_range(-shake_strength, shake_strength),
            randf_range(-shake_strength, shake_strength)
        )
        
        offset = shake_offset
        
        if shake_strength <= 0:
            shake_ended.emit()
    else:
        offset = Vector2.ZERO

## Start camera shake
func shake(strength: float, duration: float = -1) -> void:
    shake_strength = strength
    shake_started.emit(strength)
    
    if duration > 0:
        await get_tree().create_timer(duration).timeout
        shake_strength = 0

## Add trauma-based shake (0-1 range, gets squared for intensity)
func add_trauma(trauma: float) -> void:
    shake_strength = min(shake_strength + trauma * 100.0, 100.0)

#endregion

#region Zoom System

func _update_zoom(delta: float) -> void:
    var current_zoom = zoom.x
    if abs(current_zoom - target_zoom) > 0.01:
        var new_zoom = lerp(current_zoom, target_zoom, zoom_smoothing * delta)
        zoom = Vector2(new_zoom, new_zoom)
        zoom_changed.emit(new_zoom)

## Set target zoom level
func set_target_zoom(new_zoom: float) -> void:
    target_zoom = clamp(new_zoom, min_zoom, max_zoom)

## Zoom in
func zoom_in(amount: float = 0.1) -> void:
    set_target_zoom(target_zoom + amount)

## Zoom out
func zoom_out(amount: float = 0.1) -> void:
    set_target_zoom(target_zoom - amount)

## Snap zoom immediately
func snap_zoom(new_zoom: float) -> void:
    target_zoom = clamp(new_zoom, min_zoom, max_zoom)
    zoom = Vector2(target_zoom, target_zoom)
    zoom_changed.emit(target_zoom)

#endregion

#region Bounds

func _apply_bounds() -> void:
    if not use_bounds:
        return
    
    var camera_size = get_viewport_rect().size / zoom
    var half_size = camera_size / 2
    
    var was_clamped = false
    var edge = ""
    
    # Clamp X
    if global_position.x - half_size.x < bounds_rect.position.x:
        global_position.x = bounds_rect.position.x + half_size.x
        was_clamped = true
        edge = "left"
    elif global_position.x + half_size.x > bounds_rect.end.x:
        global_position.x = bounds_rect.end.x - half_size.x
        was_clamped = true
        edge = "right"
    
    # Clamp Y
    if global_position.y - half_size.y < bounds_rect.position.y:
        global_position.y = bounds_rect.position.y + half_size.y
        was_clamped = true
        edge = "top"
    elif global_position.y + half_size.y > bounds_rect.end.y:
        global_position.y = bounds_rect.end.y - half_size.y
        was_clamped = true
        edge = "bottom"
    
    if was_clamped:
        bounds_reached.emit(edge)

## Set camera bounds
func set_bounds(rect: Rect2) -> void:
    bounds_rect = rect
    use_bounds = true

## Clear bounds
func clear_bounds() -> void:
    use_bounds = false

#endregion

#region Cinematic

## Smooth pan to position
func pan_to(target_position: Vector2, duration: float = 1.0) -> void:
    var tween = create_tween()
    tween.tween_property(self, "global_position", target_position, duration).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
    await tween.finished

## Cinematic zoom
func cinematic_zoom(target_zoom_level: float, duration: float = 1.0) -> void:
    var tween = create_tween()
    var target_zoom_vec = Vector2(target_zoom_level, target_zoom_level)
    tween.tween_property(self, "zoom", target_zoom_vec, duration).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
    await tween.finished
    target_zoom = target_zoom_level

## Follow path (for cutscenes)
func follow_path(path: Path2D, duration: float = 5.0, zoom_curve: Curve = null) -> void:
    var tween = create_tween()
    var path_follow = PathFollow2D.new()
    path.add_child(path_follow)
    
    # Animate along path
    tween.tween_property(path_follow, "progress_ratio", 1.0, duration)
    
    while path_follow.progress_ratio < 1.0:
        global_position = path_follow.global_position
        
        # Apply zoom curve if provided
        if zoom_curve:
            var zoom_val = zoom_curve.sample(path_follow.progress_ratio)
            zoom = Vector2(zoom_val, zoom_val)
        
        await get_tree().process_frame
    
    path_follow.queue_free()

#endregion
