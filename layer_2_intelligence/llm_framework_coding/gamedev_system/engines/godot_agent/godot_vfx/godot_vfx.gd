extends Node
## Godot VFX System - Industry Grade
## Visual effects - screen shake, camera effects, flash, blur, color grading, distortion

class_name VFXSystem

#region Data Classes

class ScreenShake:
    var duration: float = 0.0
    var intensity: float = 0.0
    var decay: float = 1.0
    var time_remaining: float = 0.0
    
    func is_active() -> bool:
        return time_remaining > 0.0

class ScreenFlash:
    var color: Color = Color.WHITE
    var duration: float = 0.3
    var fade_out: bool = true

class CameraEffect:
    var effect_name: String = ""
    var duration: float = 1.0
    var target_zoom: float = 1.0
    var target_rotation: float = 0.0
    var original_zoom: float = 1.0
    var original_rotation: float = 0.0

#endregion

#region Signals

signal screen_shake_started(intensity: float, duration: float)
signal screen_shake_ended()
signal screen_flash_triggered(color: Color)
signal vfx_effect_started(effect_name: String)
signal vfx_effect_completed(effect_name: String)
signal slow_motion_started(time_scale: float)
signal slow_motion_ended()

#endregion

#region Properties

@export var enable_screen_shake: bool = true
@export var enable_camera_effects: bool = true
@export var max_shake_intensity: float = 50.0

var active_shakes: Array[ScreenShake] = []
var camera: Camera3D = null
var camera_2d: Camera2D = null
var original_camera_position: Vector3 = Vector3.ZERO
var original_camera_2d_position: Vector2 = Vector2.ZERO

# Screen effects
var flash_overlay: ColorRect = null
var blur_effect_active: bool = false
var chromatic_aberration_amount: float = 0.0
var vignette_intensity: float = 0.0

# Time effects
var time_scale: float = 1.0
var slow_motion_active: bool = false

#endregion

func _ready() -> void:
    initialize_vfx_system()
    print("VFX System initialized - Industry Grade")

func _process(delta: float) -> void:
    update_screen_shake(delta)

#region Initialization

func initialize_vfx_system() -> void:
    # Create flash overlay
    create_flash_overlay()

func create_flash_overlay() -> void:
    flash_overlay = ColorRect.new()
    flash_overlay.color = Color(1, 1, 1, 0)
    flash_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
    flash_overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
    flash_overlay.z_index = 100
    flash_overlay.visible = false

func set_camera(cam: Camera3D) -> void:
    camera = cam
    if camera:
        original_camera_position = camera.position

func set_camera_2d(cam: Camera2D) -> void:
    camera_2d = cam
    if camera_2d:
        original_camera_2d_position = camera_2d.offset

#endregion

#region Screen Shake

func add_screen_shake(intensity: float, duration: float, decay: float = 1.0) -> void:
    if not enable_screen_shake:
        return
    
    var shake = ScreenShake.new()
    shake.intensity = min(intensity, max_shake_intensity)
    shake.duration = duration
    shake.time_remaining = duration
    shake.decay = decay
    
    active_shakes.append(shake)
    screen_shake_started.emit(intensity, duration)

func add_trauma_shake(trauma: float) -> void:
    # Convert trauma (0-1) to shake
    var intensity = trauma * trauma * max_shake_intensity
    var duration = 0.5 + trauma * 0.5
    add_screen_shake(intensity, duration, 3.0)

func update_screen_shake(delta: float) -> void:
    if active_shakes.is_empty():
        return
    
    var total_offset = Vector3.ZERO
    var total_offset_2d = Vector2.ZERO
    
    # Update and accumulate all active shakes
    for i in range(active_shakes.size() - 1, -1, -1):
        var shake = active_shakes[i]
        shake.time_remaining -= delta
        
        if shake.time_remaining <= 0:
            active_shakes.remove_at(i)
            if active_shakes.is_empty():
                reset_camera_position()
                screen_shake_ended.emit()
            continue
        
        # Calculate shake decay
        var decay_factor = pow(shake.time_remaining / shake.duration, shake.decay)
        var current_intensity = shake.intensity * decay_factor
        
        # Random offset
        var offset = Vector3(
            randf_range(-1, 1),
            randf_range(-1, 1),
            randf_range(-1, 1)
        ) * current_intensity * 0.01
        
        total_offset += offset
        total_offset_2d += Vector2(offset.x, offset.y)
    
    # Apply shake to camera
    if camera:
        camera.position = original_camera_position + total_offset
    
    if camera_2d:
        camera_2d.offset = original_camera_2d_position + total_offset_2d

func reset_camera_position() -> void:
    if camera:
        camera.position = original_camera_position
    if camera_2d:
        camera_2d.offset = original_camera_2d_position

func clear_all_shakes() -> void:
    active_shakes.clear()
    reset_camera_position()

#endregion

#region Screen Flash

func screen_flash(color: Color = Color.WHITE, duration: float = 0.3) -> void:
    if not flash_overlay:
        return
    
    flash_overlay.color = color
    flash_overlay.visible = true
    screen_flash_triggered.emit(color)
    
    # Fade out
    var tween = create_tween()
    tween.tween_property(flash_overlay, "color:a", 0.0, duration)
    tween.tween_callback(func(): flash_overlay.visible = false)

func damage_flash(damage_amount: float = 0.0) -> void:
    var intensity = min(damage_amount / 100.0, 1.0)
    var red_color = Color(1.0, 0.0, 0.0, intensity * 0.5)
    screen_flash(red_color, 0.2)

func heal_flash() -> void:
    screen_flash(Color(0.0, 1.0, 0.0, 0.3), 0.3)

func death_flash() -> void:
    screen_flash(Color(0.5, 0.0, 0.0, 0.8), 1.0)

#endregion

#region Camera Effects

func camera_zoom_punch(zoom_amount: float, duration: float = 0.3) -> void:
    if not camera_2d:
        return
    
    var original_zoom = camera_2d.zoom
    var target_zoom = original_zoom * (1.0 + zoom_amount)
    
    var tween = create_tween()
    tween.tween_property(camera_2d, "zoom", target_zoom, duration * 0.5)
    tween.tween_property(camera_2d, "zoom", original_zoom, duration * 0.5)

func camera_rotation_punch(rotation_amount: float, duration: float = 0.3) -> void:
    if not camera_2d:
        return
    
    var original_rotation = camera_2d.rotation
    var target_rotation = original_rotation + rotation_amount
    
    var tween = create_tween()
    tween.tween_property(camera_2d, "rotation", target_rotation, duration * 0.5)
    tween.tween_property(camera_2d, "rotation", original_rotation, duration * 0.5)

func camera_fov_punch(fov_change: float, duration: float = 0.3) -> void:
    if not camera:
        return
    
    var original_fov = camera.fov
    var target_fov = original_fov + fov_change
    
    var tween = create_tween()
    tween.tween_property(camera, "fov", target_fov, duration * 0.5)
    tween.tween_property(camera, "fov", original_fov, duration * 0.5)

func camera_dolly_zoom(duration: float = 1.0, intensity: float = 1.0) -> void:
    if not camera:
        return
    
    var original_fov = camera.fov
    var original_pos = camera.position
    
    var tween = create_tween()
    tween.set_parallel(true)
    tween.tween_property(camera, "fov", original_fov + 20.0 * intensity, duration * 0.5)
    tween.tween_property(camera, "position:z", original_pos.z - 5.0 * intensity, duration * 0.5)
    
    tween.chain()
    tween.set_parallel(true)
    tween.tween_property(camera, "fov", original_fov, duration * 0.5)
    tween.tween_property(camera, "position:z", original_pos.z, duration * 0.5)

#endregion

#region Time Effects

func set_slow_motion(time_scale_value: float, duration: float = 0.0) -> void:
    time_scale = clamp(time_scale_value, 0.01, 1.0)
    Engine.time_scale = time_scale
    slow_motion_active = true
    slow_motion_started.emit(time_scale)
    
    if duration > 0:
        await get_tree().create_timer(duration * time_scale).timeout
        reset_time_scale()

func reset_time_scale() -> void:
    time_scale = 1.0
    Engine.time_scale = 1.0
    slow_motion_active = false
    slow_motion_ended.emit()

func add_freeze_frame(duration: float = 0.1) -> void:
    Engine.time_scale = 0.0
    await get_tree().create_timer(duration, true, false, true).timeout
    Engine.time_scale = 1.0

func add_hit_pause(duration: float = 0.05) -> void:
    add_freeze_frame(duration)

#endregion

#region Post-Process Effects

func set_blur_effect(enabled: bool, amount: float = 1.0) -> void:
    blur_effect_active = enabled
    # Implement with shader or compositor

func set_chromatic_aberration(amount: float) -> void:
    chromatic_aberration_amount = clamp(amount, 0.0, 1.0)
    # Apply to shader

func set_vignette(intensity: float) -> void:
    vignette_intensity = clamp(intensity, 0.0, 1.0)
    # Apply to shader

func apply_desaturation(amount: float, duration: float = 0.5) -> void:
    # Animate desaturation
    var tween = create_tween()
    # Implementation depends on shader setup

func apply_color_overlay(color: Color, intensity: float, duration: float = 1.0) -> void:
    if not flash_overlay:
        return
    
    flash_overlay.color = Color(color.r, color.g, color.b, intensity)
    flash_overlay.visible = true
    
    await get_tree().create_timer(duration).timeout
    
    var tween = create_tween()
    tween.tween_property(flash_overlay, "color:a", 0.0, 0.3)
    tween.tween_callback(func(): flash_overlay.visible = false)

#endregion

#region Impact Effects

func impact_effect(position: Vector3, intensity: float = 1.0) -> void:
    # Combine multiple effects
    add_screen_shake(20.0 * intensity, 0.3)
    add_freeze_frame(0.03 * intensity)
    
    if camera:
        camera_fov_punch(5.0 * intensity, 0.2)

func explosion_effect(position: Vector3, intensity: float = 1.0) -> void:
    add_screen_shake(40.0 * intensity, 0.5, 2.0)
    screen_flash(Color(1.0, 0.8, 0.3, 0.5 * intensity), 0.4)
    
    if camera:
        camera_fov_punch(10.0 * intensity, 0.4)

func landing_effect(velocity: float) -> void:
    var intensity = min(velocity / 20.0, 1.0)
    add_screen_shake(15.0 * intensity, 0.2)
    
    if camera_2d:
        camera_zoom_punch(-0.1 * intensity, 0.2)

func jump_effect() -> void:
    if camera_2d:
        camera_zoom_punch(0.05, 0.15)

func dash_effect() -> void:
    add_screen_shake(10.0, 0.1)
    set_chromatic_aberration(0.5)
    
    await get_tree().create_timer(0.1).timeout
    set_chromatic_aberration(0.0)

#endregion

#region Preset Effects

func critical_hit_effect() -> void:
    add_screen_shake(30.0, 0.3)
    screen_flash(Color(1.0, 1.0, 0.0, 0.5), 0.2)
    add_freeze_frame(0.08)
    
    if camera_2d:
        camera_zoom_punch(0.2, 0.3)

func level_up_effect() -> void:
    screen_flash(Color(1.0, 1.0, 0.0, 0.6), 0.5)
    
    if camera_2d:
        var tween = create_tween()
        tween.tween_property(camera_2d, "zoom", camera_2d.zoom * 1.2, 0.3)
        tween.tween_property(camera_2d, "zoom", camera_2d.zoom, 0.3)

func boss_appearance_effect() -> void:
    add_screen_shake(50.0, 1.0, 2.0)
    screen_flash(Color.BLACK, 0.5)
    set_slow_motion(0.3, 1.0)

func teleport_effect() -> void:
    screen_flash(Color(0.5, 0.5, 1.0, 0.8), 0.2)
    add_screen_shake(15.0, 0.2)

func power_up_effect() -> void:
    screen_flash(Color(0.0, 1.0, 1.0, 0.4), 0.4)
    
    if camera:
        camera_fov_punch(-10.0, 0.5)

#endregion

#region Utility

func get_flash_overlay() -> ColorRect:
    return flash_overlay

func add_flash_overlay_to_scene(parent: Node) -> void:
    if flash_overlay and not flash_overlay.get_parent():
        parent.add_child(flash_overlay)

func is_shaking() -> bool:
    return not active_shakes.is_empty()

func get_current_shake_intensity() -> float:
    var total_intensity = 0.0
    for shake in active_shakes:
        total_intensity += shake.intensity
    return total_intensity

#endregion
