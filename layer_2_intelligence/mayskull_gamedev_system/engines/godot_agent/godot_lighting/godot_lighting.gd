extends Node
## Godot Lighting System - Industry Grade
## Dynamic lighting - 2D/3D lights, shadows, day/night cycle, light presets, GI

class_name LightingSystem

#region Data Classes

class LightPreset:
    var preset_name: String = ""
    var ambient_color: Color = Color.WHITE
    var ambient_energy: float = 1.0
    var directional_color: Color = Color.WHITE
    var directional_energy: float = 1.0
    var directional_angle: Vector3 = Vector3(-45, 30, 0)  # Euler angles
    var fog_enabled: bool = false
    var fog_color: Color = Color.WHITE
    var fog_density: float = 0.01

class DynamicLight:
    var light_id: int = -1
    var light_node: Node = null
    var light_type: String = "point"  # "point", "spot", "directional", "omni"
    var color: Color = Color.WHITE
    var energy: float = 1.0
    var range: float = 10.0
    var flicker: bool = false
    var flicker_speed: float = 5.0
    var flicker_amount: float = 0.1
    var pulse: bool = false
    var pulse_speed: float = 2.0
    var original_energy: float = 1.0

class LightZone:
    var zone_name: String = ""
    var bounds: AABB = AABB()
    var preset: LightPreset = null
    var transition_time: float = 1.0

#endregion

#region Signals

signal light_created(light_id: int)
signal light_destroyed(light_id: int)
signal lighting_preset_changed(preset_name: String)
signal day_night_time_changed(time_of_day: float)
signal light_zone_entered(zone_name: String)
signal light_zone_exited(zone_name: String)

#endregion

#region Properties

@export_group("Environment")
@export var enable_day_night_cycle: bool = false
@export var day_length: float = 120.0  # Seconds for full day
@export var current_time: float = 12.0  # 0-24 hours

@export_group("Lighting")
@export var enable_shadows: bool = true
@export var shadow_quality: String = "high"  # "low", "medium", "high"
@export var enable_gi: bool = true

var environment: Environment = null
var directional_light: DirectionalLight3D = null
var dynamic_lights: Array[DynamicLight] = []
var light_presets: Dictionary = {}  # preset_name -> LightPreset
var light_zones: Array[LightZone] = []
var current_preset: LightPreset = null

var next_light_id: int = 0
var time_speed: float = 1.0

#endregion

func _ready() -> void:
    initialize_lighting_system()
    print("Lighting System initialized - Industry Grade")

func _process(delta: float) -> void:
    if enable_day_night_cycle:
        update_day_night_cycle(delta)
    
    update_dynamic_lights(delta)

#region Initialization

func initialize_lighting_system() -> void:
    # Create environment
    create_default_environment()
    
    # Create directional light
    create_directional_light()
    
    # Register default presets
    register_default_presets()

func create_default_environment() -> void:
    environment = Environment.new()
    environment.background_mode = Environment.BG_SKY
    environment.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
    environment.ambient_light_energy = 1.0
    
    if enable_gi:
        environment.sdfgi_enabled = true
    
    # Apply to world
    if get_viewport():
        get_viewport().world_3d.environment = environment

func create_directional_light() -> void:
    directional_light = DirectionalLight3D.new()
    directional_light.shadow_enabled = enable_shadows
    directional_light.light_energy = 1.0
    directional_light.light_color = Color.WHITE
    add_child(directional_light)

func register_default_presets() -> void:
    # Dawn
    var dawn = LightPreset.new()
    dawn.preset_name = "dawn"
    dawn.ambient_color = Color(0.8, 0.7, 0.9)
    dawn.ambient_energy = 0.3
    dawn.directional_color = Color(1.0, 0.8, 0.7)
    dawn.directional_energy = 0.5
    dawn.directional_angle = Vector3(-15, 30, 0)
    register_preset(dawn)
    
    # Day
    var day = LightPreset.new()
    day.preset_name = "day"
    day.ambient_color = Color(0.9, 0.95, 1.0)
    day.ambient_energy = 1.0
    day.directional_color = Color.WHITE
    day.directional_energy = 1.0
    day.directional_angle = Vector3(-45, 45, 0)
    register_preset(day)
    
    # Dusk
    var dusk = LightPreset.new()
    dusk.preset_name = "dusk"
    dusk.ambient_color = Color(1.0, 0.7, 0.5)
    dusk.ambient_energy = 0.4
    dusk.directional_color = Color(1.0, 0.6, 0.4)
    dusk.directional_energy = 0.6
    dusk.directional_angle = Vector3(-165, 30, 0)
    register_preset(dusk)
    
    # Night
    var night = LightPreset.new()
    night.preset_name = "night"
    night.ambient_color = Color(0.1, 0.1, 0.3)
    night.ambient_energy = 0.1
    night.directional_color = Color(0.4, 0.4, 0.6)
    night.directional_energy = 0.2
    night.directional_angle = Vector3(135, 45, 0)
    register_preset(night)
    
    # Indoor
    var indoor = LightPreset.new()
    indoor.preset_name = "indoor"
    indoor.ambient_color = Color(0.9, 0.9, 0.85)
    indoor.ambient_energy = 0.6
    indoor.directional_color = Color.WHITE
    indoor.directional_energy = 0.3
    register_preset(indoor)
    
    # Cave
    var cave = LightPreset.new()
    cave.preset_name = "cave"
    cave.ambient_color = Color(0.2, 0.2, 0.3)
    cave.ambient_energy = 0.2
    cave.directional_energy = 0.0
    register_preset(cave)

#endregion

#region Preset Management

func register_preset(preset: LightPreset) -> void:
    light_presets[preset.preset_name] = preset

func apply_preset(preset_name: String, transition_time: float = 1.0) -> void:
    if not light_presets.has(preset_name):
        push_warning("Light preset not found: " + preset_name)
        return
    
    var preset = light_presets[preset_name]
    current_preset = preset
    
    if transition_time <= 0:
        apply_preset_immediate(preset)
    else:
        animate_preset_transition(preset, transition_time)
    
    lighting_preset_changed.emit(preset_name)

func apply_preset_immediate(preset: LightPreset) -> void:
    if environment:
        environment.ambient_light_color = preset.ambient_color
        environment.ambient_light_energy = preset.ambient_energy
    
    if directional_light:
        directional_light.light_color = preset.directional_color
        directional_light.light_energy = preset.directional_energy
        directional_light.rotation_degrees = preset.directional_angle

func animate_preset_transition(preset: LightPreset, duration: float) -> void:
    if not environment or not directional_light:
        return
    
    var tween = create_tween()
    tween.set_parallel(true)
    
    # Animate environment
    tween.tween_property(environment, "ambient_light_color", preset.ambient_color, duration)
    tween.tween_property(environment, "ambient_light_energy", preset.ambient_energy, duration)
    
    # Animate directional light
    tween.tween_property(directional_light, "light_color", preset.directional_color, duration)
    tween.tween_property(directional_light, "light_energy", preset.directional_energy, duration)
    tween.tween_property(directional_light, "rotation_degrees", preset.directional_angle, duration)

#endregion

#region Day/Night Cycle

func update_day_night_cycle(delta: float) -> void:
    current_time += (delta / day_length) * 24.0 * time_speed
    if current_time >= 24.0:
        current_time -= 24.0
    
    # Apply lighting based on time
    var preset = get_preset_for_time(current_time)
    if preset:
        apply_preset_immediate(preset)
    
    day_night_time_changed.emit(current_time)

func get_preset_for_time(time: float) -> LightPreset:
    # Dawn: 5-7
    # Day: 7-17
    # Dusk: 17-19
    # Night: 19-5
    
    if time >= 5.0 and time < 7.0:
        return blend_presets("dawn", "day", (time - 5.0) / 2.0)
    elif time >= 7.0 and time < 17.0:
        return light_presets.get("day", null)
    elif time >= 17.0 and time < 19.0:
        return blend_presets("dusk", "night", (time - 17.0) / 2.0)
    else:
        return light_presets.get("night", null)

func blend_presets(preset_a_name: String, preset_b_name: String, blend: float) -> LightPreset:
    var preset_a = light_presets.get(preset_a_name, null)
    var preset_b = light_presets.get(preset_b_name, null)
    
    if not preset_a or not preset_b:
        return preset_a if preset_a else preset_b
    
    var blended = LightPreset.new()
    blended.ambient_color = preset_a.ambient_color.lerp(preset_b.ambient_color, blend)
    blended.ambient_energy = lerp(preset_a.ambient_energy, preset_b.ambient_energy, blend)
    blended.directional_color = preset_a.directional_color.lerp(preset_b.directional_color, blend)
    blended.directional_energy = lerp(preset_a.directional_energy, preset_b.directional_energy, blend)
    
    return blended

func set_time_of_day(time: float) -> void:
    current_time = clamp(time, 0.0, 24.0)

func set_time_speed(speed: float) -> void:
    time_speed = speed

#endregion

#region Dynamic Lights

func create_point_light(position: Vector3, color: Color = Color.WHITE, energy: float = 1.0, range: float = 10.0) -> DynamicLight:
    var light = DynamicLight.new()
    light.light_id = next_light_id
    next_light_id += 1
    light.light_type = "point"
    light.color = color
    light.energy = energy
    light.original_energy = energy
    light.range = range
    
    var light_node = OmniLight3D.new()
    light_node.light_color = color
    light_node.light_energy = energy
    light_node.omni_range = range
    light_node.shadow_enabled = enable_shadows
    light_node.global_position = position
    
    add_child(light_node)
    light.light_node = light_node
    
    dynamic_lights.append(light)
    light_created.emit(light.light_id)
    
    return light

func create_spot_light(position: Vector3, direction: Vector3, color: Color = Color.WHITE, 
                       energy: float = 1.0, range: float = 10.0, angle: float = 45.0) -> DynamicLight:
    var light = DynamicLight.new()
    light.light_id = next_light_id
    next_light_id += 1
    light.light_type = "spot"
    light.color = color
    light.energy = energy
    light.original_energy = energy
    light.range = range
    
    var light_node = SpotLight3D.new()
    light_node.light_color = color
    light_node.light_energy = energy
    light_node.spot_range = range
    light_node.spot_angle = angle
    light_node.shadow_enabled = enable_shadows
    light_node.global_position = position
    light_node.look_at(position + direction)
    
    add_child(light_node)
    light.light_node = light_node
    
    dynamic_lights.append(light)
    light_created.emit(light.light_id)
    
    return light

func destroy_light(light_id: int) -> void:
    for i in range(dynamic_lights.size() - 1, -1, -1):
        if dynamic_lights[i].light_id == light_id:
            var light = dynamic_lights[i]
            if light.light_node:
                light.light_node.queue_free()
            dynamic_lights.remove_at(i)
            light_destroyed.emit(light_id)
            return

func update_dynamic_lights(delta: float) -> void:
    for light in dynamic_lights:
        if not light.light_node:
            continue
        
        # Flicker effect
        if light.flicker:
            var flicker_value = sin(Time.get_ticks_msec() * 0.001 * light.flicker_speed) * light.flicker_amount
            light.light_node.light_energy = light.original_energy + flicker_value
        
        # Pulse effect
        if light.pulse:
            var pulse_value = (sin(Time.get_ticks_msec() * 0.001 * light.pulse_speed) + 1.0) * 0.5
            light.light_node.light_energy = light.original_energy * pulse_value

func set_light_flicker(light_id: int, enabled: bool, speed: float = 5.0, amount: float = 0.1) -> void:
    for light in dynamic_lights:
        if light.light_id == light_id:
            light.flicker = enabled
            light.flicker_speed = speed
            light.flicker_amount = amount
            return

func set_light_pulse(light_id: int, enabled: bool, speed: float = 2.0) -> void:
    for light in dynamic_lights:
        if light.light_id == light_id:
            light.pulse = enabled
            light.pulse_speed = speed
            return

#endregion

#region Light Zones

func create_light_zone(zone_name: String, bounds: AABB, preset_name: String) -> LightZone:
    var zone = LightZone.new()
    zone.zone_name = zone_name
    zone.bounds = bounds
    zone.preset = light_presets.get(preset_name, null)
    light_zones.append(zone)
    return zone

func check_light_zones(position: Vector3) -> void:
    for zone in light_zones:
        if zone.bounds.has_point(position):
            if zone.preset and current_preset != zone.preset:
                apply_preset(zone.preset.preset_name, zone.transition_time)
                light_zone_entered.emit(zone.zone_name)

#endregion

#region Utility

func get_light(light_id: int) -> DynamicLight:
    for light in dynamic_lights:
        if light.light_id == light_id:
            return light
    return null

func set_global_light_intensity(multiplier: float) -> void:
    if directional_light:
        directional_light.light_energy *= multiplier
    
    for light in dynamic_lights:
        if light.light_node:
            light.light_node.light_energy *= multiplier

func enable_all_shadows(enabled: bool) -> void:
    enable_shadows = enabled
    
    if directional_light:
        directional_light.shadow_enabled = enabled
    
    for light in dynamic_lights:
        if light.light_node:
            light.light_node.shadow_enabled = enabled

#endregion
