extends Node
## Godot Particle System - Industry Grade
## Particle systems - GPU particles, CPU particles, trails, emitters, particle pools

class_name ParticleSystem

#region Data Classes

class ParticleEffect:
    var effect_name: String = ""
    var particle_scene: PackedScene = null
    var emission_shape: String = "point"  # "point", "sphere", "box", "cone"
    var emission_rate: float = 10.0
    var lifetime: float = 2.0
    var one_shot: bool = false
    var auto_destroy: bool = true
    var pool_size: int = 50
    var is_3d: bool = true

class ParticleEmitter:
    var emitter_id: int = -1
    var effect: ParticleEffect = null
    var position: Vector3 = Vector3.ZERO
    var is_active: bool = true
    var particles_node: Node = null
    var emission_timer: float = 0.0

class TrailEffect:
    var trail_name: String = ""
    var lifetime: float = 1.0
    var width: float = 0.5
    var color: Color = Color.WHITE
    var fade_out: bool = true
    var points: Array[Vector3] = []
    var point_times: Array[float] = []

#endregion

#region Signals

signal particle_effect_spawned(effect_name: String, position: Vector3)
signal particle_effect_completed(effect_name: String)
signal emitter_created(emitter_id: int)
signal emitter_destroyed(emitter_id: int)

#endregion

#region Properties

@export var enable_particle_pooling: bool = true
@export var max_particles: int = 1000
@export var particle_quality: String = "high"  # "low", "medium", "high"

var registered_effects: Dictionary = {}  # effect_name -> ParticleEffect
var active_emitters: Array[ParticleEmitter] = []
var particle_pools: Dictionary = {}  # effect_name -> Array[Node]
var trail_effects: Array[TrailEffect] = []

var next_emitter_id: int = 0
var active_particle_count: int = 0

#endregion

func _ready() -> void:
    initialize_particle_system()
    print("Particle System initialized - Industry Grade")

func _process(delta: float) -> void:
    update_emitters(delta)
    update_trails(delta)

#region Initialization

func initialize_particle_system() -> void:
    # Set up particle system based on quality
    apply_quality_settings()

func apply_quality_settings() -> void:
    match particle_quality:
        "low":
            max_particles = 500
        "medium":
            max_particles = 1000
        "high":
            max_particles = 2000

#endregion

#region Effect Registration

func register_particle_effect(effect: ParticleEffect) -> void:
    registered_effects[effect.effect_name] = effect
    
    # Pre-allocate pool if pooling is enabled
    if enable_particle_pooling:
        create_particle_pool(effect)

func create_particle_pool(effect: ParticleEffect) -> void:
    if not particle_pools.has(effect.effect_name):
        particle_pools[effect.effect_name] = []
    
    var pool = particle_pools[effect.effect_name]
    for i in range(effect.pool_size):
        var particle = create_particle_node(effect)
        if particle:
            particle.visible = false
            add_child(particle)
            pool.append(particle)

func create_particle_node(effect: ParticleEffect) -> Node:
    if effect.is_3d:
        var particles = GPUParticles3D.new()
        particles.emitting = false
        particles.one_shot = effect.one_shot
        particles.lifetime = effect.lifetime
        return particles
    else:
        var particles = GPUParticles2D.new()
        particles.emitting = false
        particles.one_shot = effect.one_shot
        particles.lifetime = effect.lifetime
        return particles

#endregion

#region Particle Spawning

func spawn_particle_effect(effect_name: String, position: Vector3, auto_destroy: bool = true) -> Node:
    if not registered_effects.has(effect_name):
        push_warning("Particle effect not registered: " + effect_name)
        return null
    
    var effect = registered_effects[effect_name]
    var particle_node = get_particle_from_pool(effect_name)
    
    if particle_node == null:
        particle_node = create_particle_node(effect)
        if particle_node == null:
            return null
        add_child(particle_node)
    
    # Configure particle node
    if particle_node is GPUParticles3D:
        particle_node.global_position = position
    elif particle_node is GPUParticles2D:
        particle_node.global_position = Vector2(position.x, position.y)
    
    particle_node.visible = true
    particle_node.emitting = true
    active_particle_count += 1
    
    particle_effect_spawned.emit(effect_name, position)
    
    # Auto-destroy after lifetime
    if auto_destroy and effect.one_shot:
        await get_tree().create_timer(effect.lifetime).timeout
        return_particle_to_pool(effect_name, particle_node)
        particle_effect_completed.emit(effect_name)
    
    return particle_node

func spawn_particle_effect_2d(effect_name: String, position: Vector2, auto_destroy: bool = true) -> Node:
    return spawn_particle_effect(effect_name, Vector3(position.x, position.y, 0), auto_destroy)

func get_particle_from_pool(effect_name: String) -> Node:
    if not enable_particle_pooling:
        return null
    
    if not particle_pools.has(effect_name):
        return null
    
    var pool = particle_pools[effect_name]
    for particle in pool:
        if not particle.visible:
            return particle
    
    return null

func return_particle_to_pool(effect_name: String, particle_node: Node) -> void:
    if particle_node:
        particle_node.emitting = false
        particle_node.visible = false
        active_particle_count = max(0, active_particle_count - 1)

#endregion

#region Emitter System

func create_emitter(effect_name: String, position: Vector3, continuous: bool = true) -> ParticleEmitter:
    if not registered_effects.has(effect_name):
        push_warning("Particle effect not registered: " + effect_name)
        return null
    
    var emitter = ParticleEmitter.new()
    emitter.emitter_id = next_emitter_id
    next_emitter_id += 1
    emitter.effect = registered_effects[effect_name]
    emitter.position = position
    emitter.is_active = continuous
    
    active_emitters.append(emitter)
    emitter_created.emit(emitter.emitter_id)
    
    return emitter

func destroy_emitter(emitter_id: int) -> void:
    for i in range(active_emitters.size() - 1, -1, -1):
        if active_emitters[i].emitter_id == emitter_id:
            var emitter = active_emitters[i]
            if emitter.particles_node:
                return_particle_to_pool(emitter.effect.effect_name, emitter.particles_node)
            active_emitters.remove_at(i)
            emitter_destroyed.emit(emitter_id)
            return

func update_emitters(delta: float) -> void:
    for emitter in active_emitters:
        if not emitter.is_active:
            continue
        
        emitter.emission_timer += delta
        
        if emitter.emission_timer >= (1.0 / emitter.effect.emission_rate):
            spawn_particle_effect(emitter.effect.effect_name, emitter.position, true)
            emitter.emission_timer = 0.0

func set_emitter_active(emitter_id: int, active: bool) -> void:
    for emitter in active_emitters:
        if emitter.emitter_id == emitter_id:
            emitter.is_active = active
            return

func move_emitter(emitter_id: int, new_position: Vector3) -> void:
    for emitter in active_emitters:
        if emitter.emitter_id == emitter_id:
            emitter.position = new_position
            return

#endregion

#region Trail System

func create_trail(trail_name: String, lifetime: float = 1.0, width: float = 0.5, color: Color = Color.WHITE) -> TrailEffect:
    var trail = TrailEffect.new()
    trail.trail_name = trail_name
    trail.lifetime = lifetime
    trail.width = width
    trail.color = color
    trail_effects.append(trail)
    return trail

func add_trail_point(trail: TrailEffect, point: Vector3) -> void:
    trail.points.append(point)
    trail.point_times.append(0.0)

func update_trails(delta: float) -> void:
    for trail in trail_effects:
        # Update point ages
        for i in range(trail.point_times.size() - 1, -1, -1):
            trail.point_times[i] += delta
            
            # Remove old points
            if trail.point_times[i] > trail.lifetime:
                trail.points.remove_at(i)
                trail.point_times.remove_at(i)

func clear_trail(trail: TrailEffect) -> void:
    trail.points.clear()
    trail.point_times.clear()

#endregion

#region Preset Effects

## Explosion Effect
func create_explosion_effect(effect_name: String = "explosion") -> ParticleEffect:
    var effect = ParticleEffect.new()
    effect.effect_name = effect_name
    effect.emission_shape = "sphere"
    effect.emission_rate = 100.0
    effect.lifetime = 1.0
    effect.one_shot = true
    effect.auto_destroy = true
    effect.is_3d = true
    register_particle_effect(effect)
    return effect

## Smoke Effect
func create_smoke_effect(effect_name: String = "smoke") -> ParticleEffect:
    var effect = ParticleEffect.new()
    effect.effect_name = effect_name
    effect.emission_shape = "sphere"
    effect.emission_rate = 20.0
    effect.lifetime = 3.0
    effect.one_shot = false
    effect.is_3d = true
    register_particle_effect(effect)
    return effect

## Fire Effect
func create_fire_effect(effect_name: String = "fire") -> ParticleEffect:
    var effect = ParticleEffect.new()
    effect.effect_name = effect_name
    effect.emission_shape = "cone"
    effect.emission_rate = 50.0
    effect.lifetime = 1.5
    effect.one_shot = false
    effect.is_3d = true
    register_particle_effect(effect)
    return effect

## Sparks Effect
func create_sparks_effect(effect_name: String = "sparks") -> ParticleEffect:
    var effect = ParticleEffect.new()
    effect.effect_name = effect_name
    effect.emission_shape = "sphere"
    effect.emission_rate = 100.0
    effect.lifetime = 0.5
    effect.one_shot = true
    effect.auto_destroy = true
    effect.is_3d = true
    register_particle_effect(effect)
    return effect

## Rain Effect
func create_rain_effect(effect_name: String = "rain") -> ParticleEffect:
    var effect = ParticleEffect.new()
    effect.effect_name = effect_name
    effect.emission_shape = "box"
    effect.emission_rate = 200.0
    effect.lifetime = 2.0
    effect.one_shot = false
    effect.is_3d = true
    register_particle_effect(effect)
    return effect

## Magic Sparkle Effect
func create_sparkle_effect(effect_name: String = "sparkle") -> ParticleEffect:
    var effect = ParticleEffect.new()
    effect.effect_name = effect_name
    effect.emission_shape = "sphere"
    effect.emission_rate = 30.0
    effect.lifetime = 1.0
    effect.one_shot = false
    effect.is_3d = true
    register_particle_effect(effect)
    return effect

## Blood Splatter Effect
func create_blood_effect(effect_name: String = "blood") -> ParticleEffect:
    var effect = ParticleEffect.new()
    effect.effect_name = effect_name
    effect.emission_shape = "cone"
    effect.emission_rate = 50.0
    effect.lifetime = 0.8
    effect.one_shot = true
    effect.auto_destroy = true
    effect.is_3d = true
    register_particle_effect(effect)
    return effect

#endregion

#region Utility

func stop_all_emitters() -> void:
    for emitter in active_emitters:
        emitter.is_active = false

func resume_all_emitters() -> void:
    for emitter in active_emitters:
        emitter.is_active = true

func clear_all_particles() -> void:
    for effect_name in particle_pools:
        var pool = particle_pools[effect_name]
        for particle in pool:
            if particle:
                return_particle_to_pool(effect_name, particle)
    
    active_particle_count = 0

func get_active_particle_count() -> int:
    return active_particle_count

func set_particle_quality(quality: String) -> void:
    particle_quality = quality
    apply_quality_settings()

#endregion

#region Query

func get_emitter(emitter_id: int) -> ParticleEmitter:
    for emitter in active_emitters:
        if emitter.emitter_id == emitter_id:
            return emitter
    return null

func is_effect_registered(effect_name: String) -> bool:
    return registered_effects.has(effect_name)

func get_emitter_count() -> int:
    return active_emitters.size()

#endregion
