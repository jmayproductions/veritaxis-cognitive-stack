extends Node
## Godot Shader System - Industry Grade
## Shader management - materials, post-processing, shader parameters, shader library

class_name ShaderSystem

#region Data Classes

class ShaderMaterial:
    var material_name: String = ""
    var shader: Shader = null
    var material: ShaderMaterial = null
    var parameters: Dictionary = {}  # parameter_name -> value
    var textures: Dictionary = {}  # texture_name -> Texture2D
    
    func set_parameter(param_name: String, value: Variant) -> void:
        parameters[param_name] = value
        if material:
            material.set_shader_parameter(param_name, value)
    
    func get_parameter(param_name: String) -> Variant:
        return parameters.get(param_name, null)

class PostProcessEffect:
    var effect_name: String = ""
    var shader: Shader = null
    var material: ShaderMaterial = null
    var enabled: bool = true
    var priority: int = 0
    var parameters: Dictionary = {}

#endregion

#region Signals

signal shader_loaded(shader_name: String)
signal post_process_enabled(effect_name: String)
signal post_process_disabled(effect_name: String)
signal material_parameter_changed(material_name: String, param: String, value: Variant)

#endregion

#region Properties

@export var enable_post_processing: bool = true
@export var shader_library_path: String = "res://shaders/"

var registered_shaders: Dictionary = {}  # shader_name -> Shader
var shader_materials: Dictionary = {}  # material_name -> ShaderMaterial
var post_process_effects: Array[PostProcessEffect] = []
var active_materials: Array[ShaderMaterial] = []

#endregion

func _ready() -> void:
    initialize_shader_library()
    print("Shader System initialized - Industry Grade")

#region Initialization

func initialize_shader_library() -> void:
    # Register common shader templates
    register_built_in_shaders()

func register_built_in_shaders() -> void:
    # Shaders would be loaded from files in production
    pass

#endregion

#region Shader Management

func register_shader(shader_name: String, shader: Shader) -> void:
    registered_shaders[shader_name] = shader
    shader_loaded.emit(shader_name)

func load_shader(shader_path: String) -> Shader:
    if not FileAccess.file_exists(shader_path):
        push_error("Shader file not found: " + shader_path)
        return null
    
    var shader = load(shader_path) as Shader
    if shader:
        var shader_name = shader_path.get_file().get_basename()
        register_shader(shader_name, shader)
    return shader

func get_shader(shader_name: String) -> Shader:
    return registered_shaders.get(shader_name, null)

#endregion

#region Material System

func create_shader_material(material_name: String, shader_name: String) -> ShaderMaterial:
    var shader = get_shader(shader_name)
    if shader == null:
        push_error("Shader not found: " + shader_name)
        return null
    
    var shader_mat = ShaderMaterial.new()
    shader_mat.material_name = material_name
    shader_mat.shader = shader
    
    var godot_material = ShaderMaterial.new()
    godot_material.shader = shader
    shader_mat.material = godot_material
    
    shader_materials[material_name] = shader_mat
    return shader_mat

func get_material(material_name: String) -> ShaderMaterial:
    return shader_materials.get(material_name, null)

func set_material_parameter(material_name: String, param_name: String, value: Variant) -> void:
    var mat = get_material(material_name)
    if mat:
        mat.set_parameter(param_name, value)
        material_parameter_changed.emit(material_name, param_name, value)

func get_material_parameter(material_name: String, param_name: String) -> Variant:
    var mat = get_material(material_name)
    if mat:
        return mat.get_parameter(param_name)
    return null

func animate_material_parameter(material_name: String, param_name: String, 
                                from_value: Variant, to_value: Variant, duration: float) -> void:
    var mat = get_material(material_name)
    if mat == null or mat.material == null:
        return
    
    var tween = create_tween()
    tween.tween_method(
        func(value): set_material_parameter(material_name, param_name, value),
        from_value,
        to_value,
        duration
    )

#endregion

#region Post-Processing

func register_post_process_effect(effect_name: String, shader: Shader, priority: int = 0) -> PostProcessEffect:
    var effect = PostProcessEffect.new()
    effect.effect_name = effect_name
    effect.shader = shader
    effect.priority = priority
    
    var material = ShaderMaterial.new()
    material.shader = shader
    effect.material = material
    
    post_process_effects.append(effect)
    sort_post_process_effects()
    
    return effect

func enable_post_process(effect_name: String) -> void:
    for effect in post_process_effects:
        if effect.effect_name == effect_name:
            effect.enabled = true
            post_process_enabled.emit(effect_name)
            return

func disable_post_process(effect_name: String) -> void:
    for effect in post_process_effects:
        if effect.effect_name == effect_name:
            effect.enabled = false
            post_process_disabled.emit(effect_name)
            return

func set_post_process_parameter(effect_name: String, param_name: String, value: Variant) -> void:
    for effect in post_process_effects:
        if effect.effect_name == effect_name:
            effect.parameters[param_name] = value
            if effect.material:
                effect.material.set_shader_parameter(param_name, value)
            return

func sort_post_process_effects() -> void:
    post_process_effects.sort_custom(func(a, b): return a.priority < b.priority)

func get_post_process_effect(effect_name: String) -> PostProcessEffect:
    for effect in post_process_effects:
        if effect.effect_name == effect_name:
            return effect
    return null

#endregion

#region Common Shader Effects

## Dissolve Effect
func create_dissolve_material(material_name: String) -> ShaderMaterial:
    var shader_code = """
shader_type spatial;

uniform sampler2D dissolve_texture;
uniform float dissolve_amount : hint_range(0.0, 1.0) = 0.0;
uniform vec3 edge_color : source_color = vec3(1.0, 0.5, 0.0);
uniform float edge_width : hint_range(0.0, 0.5) = 0.1;

void fragment() {
    vec4 tex = texture(TEXTURE, UV);
    float dissolve = texture(dissolve_texture, UV).r;
    
    if (dissolve < dissolve_amount) {
        discard;
    }
    
    float edge = smoothstep(dissolve_amount, dissolve_amount + edge_width, dissolve);
    vec3 final_color = mix(edge_color, tex.rgb, edge);
    
    ALBEDO = final_color;
    ALPHA = tex.a;
}
"""
    
    var shader = Shader.new()
    shader.code = shader_code
    register_shader("dissolve", shader)
    return create_shader_material(material_name, "dissolve")

## Outline Shader
func create_outline_material(material_name: String) -> ShaderMaterial:
    var shader_code = """
shader_type spatial;
render_mode unshaded;

uniform vec4 outline_color : source_color = vec4(0.0, 0.0, 0.0, 1.0);
uniform float outline_width : hint_range(0.0, 0.1) = 0.01;

void vertex() {
    VERTEX += NORMAL * outline_width;
}

void fragment() {
    ALBEDO = outline_color.rgb;
    ALPHA = outline_color.a;
}
"""
    
    var shader = Shader.new()
    shader.code = shader_code
    register_shader("outline", shader)
    return create_shader_material(material_name, "outline")

## Fresnel Glow
func create_fresnel_material(material_name: String) -> ShaderMaterial:
    var shader_code = """
shader_type spatial;

uniform vec4 glow_color : source_color = vec4(0.0, 1.0, 1.0, 1.0);
uniform float glow_power : hint_range(0.0, 10.0) = 2.0;
uniform float glow_intensity : hint_range(0.0, 5.0) = 1.0;

void fragment() {
    float fresnel = pow(1.0 - dot(NORMAL, VIEW), glow_power);
    vec3 emission = glow_color.rgb * fresnel * glow_intensity;
    EMISSION = emission;
}
"""
    
    var shader = Shader.new()
    shader.code = shader_code
    register_shader("fresnel", shader)
    return create_shader_material(material_name, "fresnel")

## Water Shader
func create_water_material(material_name: String) -> ShaderMaterial:
    var shader_code = """
shader_type spatial;

uniform vec4 water_color : source_color = vec4(0.1, 0.3, 0.6, 0.8);
uniform float wave_speed : hint_range(0.0, 5.0) = 1.0;
uniform float wave_amplitude : hint_range(0.0, 1.0) = 0.1;
uniform float wave_frequency : hint_range(0.0, 10.0) = 2.0;

void vertex() {
    float wave = sin(VERTEX.x * wave_frequency + TIME * wave_speed) * wave_amplitude;
    wave += sin(VERTEX.z * wave_frequency * 0.7 + TIME * wave_speed * 0.8) * wave_amplitude * 0.5;
    VERTEX.y += wave;
}

void fragment() {
    ALBEDO = water_color.rgb;
    ALPHA = water_color.a;
    ROUGHNESS = 0.1;
    METALLIC = 0.5;
}
"""
    
    var shader = Shader.new()
    shader.code = shader_code
    register_shader("water", shader)
    return create_shader_material(material_name, "water")

## Hologram Shader
func create_hologram_material(material_name: String) -> ShaderMaterial:
    var shader_code = """
shader_type spatial;

uniform vec4 hologram_color : source_color = vec4(0.0, 1.0, 1.0, 1.0);
uniform float scan_speed : hint_range(0.0, 5.0) = 2.0;
uniform float scan_width : hint_range(0.0, 1.0) = 0.1;
uniform float flicker_speed : hint_range(0.0, 10.0) = 5.0;

void fragment() {
    float scan_line = fract((VERTEX.y + TIME * scan_speed) * 5.0);
    float scan = smoothstep(0.0, scan_width, scan_line) * smoothstep(1.0, 1.0 - scan_width, scan_line);
    
    float flicker = sin(TIME * flicker_speed) * 0.05 + 0.95;
    
    vec3 color = hologram_color.rgb * (0.8 + scan * 0.4) * flicker;
    float alpha = hologram_color.a * flicker;
    
    ALBEDO = color;
    ALPHA = alpha;
    EMISSION = color * 0.5;
}
"""
    
    var shader = Shader.new()
    shader.code = shader_code
    register_shader("hologram", shader)
    return create_shader_material(material_name, "hologram")

#endregion

#region Post-Process Effects

## Bloom Effect
func create_bloom_effect() -> PostProcessEffect:
    var shader_code = """
shader_type canvas_item;

uniform float bloom_threshold : hint_range(0.0, 1.0) = 0.8;
uniform float bloom_intensity : hint_range(0.0, 5.0) = 1.0;

void fragment() {
    vec4 color = texture(TEXTURE, UV);
    float brightness = dot(color.rgb, vec3(0.299, 0.587, 0.114));
    
    if (brightness > bloom_threshold) {
        COLOR = color * bloom_intensity;
    } else {
        COLOR = vec4(0.0);
    }
}
"""
    
    var shader = Shader.new()
    shader.code = shader_code
    return register_post_process_effect("bloom", shader, 10)

## Vignette Effect
func create_vignette_effect() -> PostProcessEffect:
    var shader_code = """
shader_type canvas_item;

uniform float vignette_intensity : hint_range(0.0, 1.0) = 0.5;
uniform float vignette_smoothness : hint_range(0.0, 1.0) = 0.5;

void fragment() {
    vec4 color = texture(TEXTURE, UV);
    vec2 center = vec2(0.5, 0.5);
    float dist = distance(UV, center);
    float vignette = smoothstep(0.5, 0.5 - vignette_smoothness, dist * vignette_intensity);
    COLOR = vec4(color.rgb * vignette, color.a);
}
"""
    
    var shader = Shader.new()
    shader.code = shader_code
    return register_post_process_effect("vignette", shader, 20)

## Chromatic Aberration
func create_chromatic_aberration_effect() -> PostProcessEffect:
    var shader_code = """
shader_type canvas_item;

uniform float aberration_amount : hint_range(0.0, 0.1) = 0.01;

void fragment() {
    vec2 offset = vec2(aberration_amount, 0.0);
    float r = texture(TEXTURE, UV + offset).r;
    float g = texture(TEXTURE, UV).g;
    float b = texture(TEXTURE, UV - offset).b;
    COLOR = vec4(r, g, b, 1.0);
}
"""
    
    var shader = Shader.new()
    shader.code = shader_code
    return register_post_process_effect("chromatic_aberration", shader, 15)

#endregion

#region Utility

func apply_material_to_node(node: Node3D, material_name: String) -> void:
    var mat = get_material(material_name)
    if mat == null or mat.material == null:
        return
    
    if node is MeshInstance3D:
        node.material_override = mat.material
    elif node is CSGShape3D:
        node.material = mat.material

func create_material_instance(base_material_name: String, instance_name: String) -> ShaderMaterial:
    var base = get_material(base_material_name)
    if base == null:
        return null
    
    var instance = ShaderMaterial.new()
    instance.material_name = instance_name
    instance.shader = base.shader
    instance.parameters = base.parameters.duplicate()
    instance.textures = base.textures.duplicate()
    
    var godot_material = ShaderMaterial.new()
    godot_material.shader = base.shader
    instance.material = godot_material
    
    shader_materials[instance_name] = instance
    return instance

#endregion
