extends Node
## Godot Scene Management System
## Handles scene loading, transitions, and state preservation

class_name CoreSceneSystem

signal scene_loading_started(scene_path: String)
signal scene_loading_finished(scene: Node)
signal scene_transition_started
signal scene_transition_finished

var _current_scene: Node = null
var _loading_thread: Thread = null
var _scene_cache: Dictionary = {}
var _transition_active: bool = false

func _ready() -> void:
    _current_scene = get_tree().current_scene
    print("Core Scene System initialized")

## Load scene with transition
func load_scene(scene_path: String, transition_type: String = "fade") -> void:
    if _transition_active:
        push_warning("Transition already in progress")
        return
    
    _transition_active = true
    scene_transition_started.emit()
    scene_loading_started.emit(scene_path)
    
    # Fade out current scene
    await _play_transition_out(transition_type)
    
    # Load new scene
    var new_scene = await _load_scene_async(scene_path)
    
    # Switch scenes
    if _current_scene:
        _current_scene.queue_free()
    
    _current_scene = new_scene
    get_tree().root.add_child(new_scene)
    get_tree().current_scene = new_scene
    
    # Fade in new scene
    await _play_transition_in(transition_type)
    
    scene_loading_finished.emit(new_scene)
    scene_transition_finished.emit()
    _transition_active = false

## Async scene loading
func _load_scene_async(scene_path: String) -> Node:
    # Check cache
    if _scene_cache.has(scene_path):
        return _scene_cache[scene_path].instantiate()
    
    # Load from disk
    var packed_scene = load(scene_path) as PackedScene
    if packed_scene:
        _scene_cache[scene_path] = packed_scene
        return packed_scene.instantiate()
    
    push_error("Failed to load scene: " + scene_path)
    return null

## Transition effects
func _play_transition_out(transition_type: String) -> void:
    match transition_type:
        "fade":
            # Fade to black
            var tween = create_tween()
            tween.tween_property(get_tree().root, "modulate:a", 0.0, 0.5)
            await tween.finished
        "slide_left":
            var tween = create_tween()
            if _current_scene is CanvasItem:
                tween.tween_property(_current_scene, "position:x", -get_viewport().size.x, 0.5)
                await tween.finished

func _play_transition_in(transition_type: String) -> void:
    match transition_type:
        "fade":
            var tween = create_tween()
            tween.tween_property(get_tree().root, "modulate:a", 1.0, 0.5)
            await tween.finished

## Preload scenes for faster switching
func preload_scenes(scene_paths: Array[String]) -> void:
    for path in scene_paths:
        if not _scene_cache.has(path):
            var packed = load(path) as PackedScene
            if packed:
                _scene_cache[path] = packed

## Clear scene cache
func clear_cache() -> void:
    _scene_cache.clear()
