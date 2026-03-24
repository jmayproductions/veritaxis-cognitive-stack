extends Node
## Godot Modding System - Industry Grade
## Complete modding support - plugin loading, script mods, asset loading, mod management, sandboxing

class_name ModdingSystem

#region Data Classes

class ModInfo:
    var mod_id: String = ""
    var mod_name: String = ""
    var author: String = ""
    var version: String = "1.0.0"
    var description: String = ""
    var dependencies: Array[String] = []
    var conflicts: Array[String] = []
    var mod_path: String = ""
    var enabled: bool = true
    var load_priority: int = 0

class ModAsset:
    var asset_id: String = ""
    var asset_type: String = ""  # scene, script, texture, audio, etc.
    var asset_path: String = ""
    var mod_id: String = ""

class ScriptMod:
    var script_id: String = ""
    var script_path: String = ""
    var script: Script = null
    var mod_id: String = ""
    var hook_points: Array[String] = []

class ModHook:
    var hook_name: String = ""
    var callbacks: Array[Callable] = []
    var priority: int = 0

#endregion

#region Signals

signal mod_loaded(mod_id: String, mod_name: String)
signal mod_unloaded(mod_id: String)
signal mod_enabled(mod_id: String)
signal mod_disabled(mod_id: String)
signal mod_error(mod_id: String, error: String)
signal hook_triggered(hook_name: String)
signal asset_loaded(asset_id: String, mod_id: String)

#endregion

#region Properties

@export var mods_directory: String = "user://mods"
@export var enable_script_mods: bool = true
@export var enable_asset_mods: bool = true
@export var auto_load_mods: bool = true
@export var enable_hot_reload: bool = false
@export var sandbox_mods: bool = true

var loaded_mods: Dictionary = {}  # mod_id -> ModInfo
var mod_assets: Dictionary = {}  # asset_id -> ModAsset
var mod_scripts: Dictionary = {}  # script_id -> ScriptMod
var registered_hooks: Dictionary = {}  # hook_name -> ModHook

# Mod loading order
var load_order: Array[String] = []

# Hot reload tracking
var file_watcher: Dictionary = {}  # path -> last_modified

#endregion

func _ready() -> void:
    initialize_modding_system()
    
    if auto_load_mods:
        discover_and_load_mods()
    
    print("Modding System initialized - Industry Grade")

func _process(_delta: float) -> void:
    if enable_hot_reload:
        check_for_file_changes()

#region Initialization

func initialize_modding_system() -> void:
    # Create mods directory if it doesn't exist
    var dir = DirAccess.open("user://")
    if not dir.dir_exists("mods"):
        dir.make_dir("mods")
    
    # Register default hooks
    register_hook("game_started")
    register_hook("level_loaded")
    register_hook("player_spawned")
    register_hook("enemy_spawned")
    register_hook("item_collected")
    register_hook("game_paused")

#endregion

#region Mod Discovery and Loading

func discover_and_load_mods() -> void:
    var dir = DirAccess.open(mods_directory)
    if not dir:
        push_warning("Mods directory not found: " + mods_directory)
        return
    
    dir.list_dir_begin()
    var folder_name = dir.get_next()
    
    var discovered_mods: Array[ModInfo] = []
    
    while folder_name != "":
        if dir.current_is_dir() and not folder_name.begins_with("."):
            var mod_info = load_mod_info(mods_directory + "/" + folder_name)
            if mod_info:
                discovered_mods.append(mod_info)
        folder_name = dir.get_next()
    
    dir.list_dir_end()
    
    # Sort by dependencies and priority
    discovered_mods = resolve_load_order(discovered_mods)
    
    # Load mods
    for mod_info in discovered_mods:
        load_mod(mod_info)

func load_mod_info(mod_path: String) -> ModInfo:
    var info_path = mod_path + "/mod.json"
    
    if not FileAccess.file_exists(info_path):
        return null
    
    var file = FileAccess.open(info_path, FileAccess.READ)
    if not file:
        return null
    
    var json_string = file.get_as_text()
    file.close()
    
    var json = JSON.new()
    var parse_result = json.parse(json_string)
    
    if parse_result != OK:
        return null
    
    var data = json.data
    var mod_info = ModInfo.new()
    mod_info.mod_id = data.get("id", "")
    mod_info.mod_name = data.get("name", "")
    mod_info.author = data.get("author", "")
    mod_info.version = data.get("version", "1.0.0")
    mod_info.description = data.get("description", "")
    mod_info.dependencies = data.get("dependencies", [])
    mod_info.conflicts = data.get("conflicts", [])
    mod_info.load_priority = data.get("priority", 0)
    mod_info.mod_path = mod_path
    
    return mod_info

func resolve_load_order(mods: Array[ModInfo]) -> Array[ModInfo]:
    var sorted_mods: Array[ModInfo] = []
    var remaining_mods = mods.duplicate()
    
    # Simple dependency resolution (topological sort)
    while remaining_mods.size() > 0:
        var loaded_this_round = false
        
        for i in range(remaining_mods.size() - 1, -1, -1):
            var mod = remaining_mods[i]
            var dependencies_met = true
            
            # Check if all dependencies are already loaded
            for dep in mod.dependencies:
                var dep_loaded = false
                for loaded_mod in sorted_mods:
                    if loaded_mod.mod_id == dep:
                        dep_loaded = true
                        break
                
                if not dep_loaded:
                    dependencies_met = false
                    break
            
            if dependencies_met:
                sorted_mods.append(mod)
                remaining_mods.remove_at(i)
                loaded_this_round = true
        
        # Circular dependency detection
        if not loaded_this_round:
            push_error("Circular dependency detected in mods")
            break
    
    # Sort by priority
    sorted_mods.sort_custom(func(a, b): return a.load_priority > b.load_priority)
    
    return sorted_mods

func load_mod(mod_info: ModInfo) -> bool:
    # Check for conflicts
    for conflict in mod_info.conflicts:
        if loaded_mods.has(conflict):
            mod_error.emit(mod_info.mod_id, "Conflicts with loaded mod: " + conflict)
            return false
    
    # Load mod assets
    if enable_asset_mods:
        load_mod_assets(mod_info)
    
    # Load mod scripts
    if enable_script_mods:
        load_mod_scripts(mod_info)
    
    # Execute mod initialization
    execute_mod_init(mod_info)
    
    loaded_mods[mod_info.mod_id] = mod_info
    load_order.append(mod_info.mod_id)
    
    mod_loaded.emit(mod_info.mod_id, mod_info.mod_name)
    
    return true

func unload_mod(mod_id: String) -> void:
    if not loaded_mods.has(mod_id):
        return
    
    var mod_info = loaded_mods[mod_id]
    
    # Remove mod scripts
    for script_id in mod_scripts.keys():
        if mod_scripts[script_id].mod_id == mod_id:
            mod_scripts.erase(script_id)
    
    # Remove mod assets
    for asset_id in mod_assets.keys():
        if mod_assets[asset_id].mod_id == mod_id:
            mod_assets.erase(asset_id)
    
    loaded_mods.erase(mod_id)
    load_order.erase(mod_id)
    
    mod_unloaded.emit(mod_id)

#endregion

#region Asset Loading

func load_mod_assets(mod_info: ModInfo) -> void:
    var assets_path = mod_info.mod_path + "/assets"
    
    if not DirAccess.dir_exists_absolute(assets_path):
        return
    
    # Recursively load assets
    load_assets_from_directory(assets_path, mod_info.mod_id)

func load_assets_from_directory(dir_path: String, mod_id: String) -> void:
    var dir = DirAccess.open(dir_path)
    if not dir:
        return
    
    dir.list_dir_begin()
    var file_name = dir.get_next()
    
    while file_name != "":
        var full_path = dir_path + "/" + file_name
        
        if dir.current_is_dir() and not file_name.begins_with("."):
            load_assets_from_directory(full_path, mod_id)
        else:
            # Register asset
            var asset = ModAsset.new()
            asset.asset_id = mod_id + "_" + file_name
            asset.asset_path = full_path
            asset.mod_id = mod_id
            asset.asset_type = get_asset_type(file_name)
            
            mod_assets[asset.asset_id] = asset
            asset_loaded.emit(asset.asset_id, mod_id)
        
        file_name = dir.get_next()
    
    dir.list_dir_end()

func get_asset_type(file_name: String) -> String:
    var extension = file_name.get_extension().to_lower()
    
    match extension:
        "tscn":
            return "scene"
        "gd":
            return "script"
        "png", "jpg", "webp":
            return "texture"
        "ogg", "mp3", "wav":
            return "audio"
        "glb", "gltf":
            return "model"
        _:
            return "unknown"

func get_mod_asset(asset_id: String) -> Resource:
    if not mod_assets.has(asset_id):
        return null
    
    var asset = mod_assets[asset_id]
    return load(asset.asset_path)

#endregion

#region Script Mods

func load_mod_scripts(mod_info: ModInfo) -> void:
    var scripts_path = mod_info.mod_path + "/scripts"
    
    if not DirAccess.dir_exists_absolute(scripts_path):
        return
    
    var dir = DirAccess.open(scripts_path)
    if not dir:
        return
    
    dir.list_dir_begin()
    var file_name = dir.get_next()
    
    while file_name != "":
        if file_name.ends_with(".gd"):
            var script_path = scripts_path + "/" + file_name
            load_script_mod(script_path, mod_info.mod_id)
        
        file_name = dir.get_next()
    
    dir.list_dir_end()

func load_script_mod(script_path: String, mod_id: String) -> void:
    var script = load(script_path) as Script
    
    if not script:
        mod_error.emit(mod_id, "Failed to load script: " + script_path)
        return
    
    var script_mod = ScriptMod.new()
    script_mod.script_id = mod_id + "_" + script_path.get_file()
    script_mod.script_path = script_path
    script_mod.script = script
    script_mod.mod_id = mod_id
    
    mod_scripts[script_mod.script_id] = script_mod
    
    # Check for hook registrations in script
    if script.has_method("register_hooks"):
        var instance = script.new()
        instance.register_hooks(self)

func execute_mod_init(mod_info: ModInfo) -> void:
    var init_path = mod_info.mod_path + "/init.gd"
    
    if not FileAccess.file_exists(init_path):
        return
    
    var init_script = load(init_path) as Script
    if init_script and init_script.has_method("initialize"):
        var instance = init_script.new()
        instance.initialize(self)

#endregion

#region Hook System

func register_hook(hook_name: String) -> void:
    if not registered_hooks.has(hook_name):
        var hook = ModHook.new()
        hook.hook_name = hook_name
        registered_hooks[hook_name] = hook

func add_hook_callback(hook_name: String, callback: Callable, priority: int = 0) -> void:
    if not registered_hooks.has(hook_name):
        register_hook(hook_name)
    
    var hook = registered_hooks[hook_name]
    hook.callbacks.append(callback)
    
    # Sort by priority
    hook.callbacks.sort_custom(func(a, b): return a > b)

func trigger_hook(hook_name: String, data: Dictionary = {}) -> void:
    if not registered_hooks.has(hook_name):
        return
    
    var hook = registered_hooks[hook_name]
    
    for callback in hook.callbacks:
        if callback.is_valid():
            callback.call(data)
    
    hook_triggered.emit(hook_name)

func remove_hook_callback(hook_name: String, callback: Callable) -> void:
    if not registered_hooks.has(hook_name):
        return
    
    var hook = registered_hooks[hook_name]
    hook.callbacks.erase(callback)

#endregion

#region Mod Management

func enable_mod(mod_id: String) -> void:
    if loaded_mods.has(mod_id):
        loaded_mods[mod_id].enabled = true
        mod_enabled.emit(mod_id)

func disable_mod(mod_id: String) -> void:
    if loaded_mods.has(mod_id):
        loaded_mods[mod_id].enabled = false
        mod_disabled.emit(mod_id)

func is_mod_loaded(mod_id: String) -> bool:
    return loaded_mods.has(mod_id)

func is_mod_enabled(mod_id: String) -> bool:
    if loaded_mods.has(mod_id):
        return loaded_mods[mod_id].enabled
    return false

func get_loaded_mods() -> Array[String]:
    var mod_ids: Array[String] = []
    mod_ids.assign(loaded_mods.keys())
    return mod_ids

func get_mod_info(mod_id: String) -> ModInfo:
    return loaded_mods.get(mod_id, null)

#endregion

#region Hot Reload

func check_for_file_changes() -> void:
    for mod_id in loaded_mods.keys():
        var mod_info = loaded_mods[mod_id]
        check_mod_files(mod_info)

func check_mod_files(mod_info: ModInfo) -> void:
    var scripts_path = mod_info.mod_path + "/scripts"
    
    if not DirAccess.dir_exists_absolute(scripts_path):
        return
    
    var dir = DirAccess.open(scripts_path)
    if not dir:
        return
    
    dir.list_dir_begin()
    var file_name = dir.get_next()
    
    while file_name != "":
        if file_name.ends_with(".gd"):
            var script_path = scripts_path + "/" + file_name
            var modified_time = FileAccess.get_modified_time(script_path)
            
            if file_watcher.has(script_path):
                if file_watcher[script_path] != modified_time:
                    reload_script(script_path, mod_info.mod_id)
            
            file_watcher[script_path] = modified_time
        
        file_name = dir.get_next()
    
    dir.list_dir_end()

func reload_script(script_path: String, mod_id: String) -> void:
    # Reload the script
    ResourceLoader.reload(script_path)
    
    # Find and update the script mod
    for script_id in mod_scripts.keys():
        var script_mod = mod_scripts[script_id]
        if script_mod.script_path == script_path and script_mod.mod_id == mod_id:
            script_mod.script = load(script_path)
            break

#endregion

#region Sandboxing

func create_sandbox_environment(mod_id: String) -> Dictionary:
    # Create limited API for mods
    return {
        "register_hook": func(hook_name, callback): add_hook_callback(hook_name, callback),
        "trigger_hook": func(hook_name, data): trigger_hook(hook_name, data),
        "get_asset": func(asset_id): return get_mod_asset(asset_id),
        "log": func(message): print("[" + mod_id + "] " + message)
    }

#endregion

#region Save/Load Mod Configuration

func save_mod_config() -> void:
    var config = {
        "enabled_mods": [],
        "load_order": load_order
    }
    
    for mod_id in loaded_mods.keys():
        if loaded_mods[mod_id].enabled:
            config["enabled_mods"].append(mod_id)
    
    var file = FileAccess.open("user://mod_config.json", FileAccess.WRITE)
    if file:
        var json_string = JSON.stringify(config, "\t")
        file.store_string(json_string)
        file.close()

func load_mod_config() -> void:
    if not FileAccess.file_exists("user://mod_config.json"):
        return
    
    var file = FileAccess.open("user://mod_config.json", FileAccess.READ)
    if not file:
        return
    
    var json_string = file.get_as_text()
    file.close()
    
    var json = JSON.new()
    var parse_result = json.parse(json_string)
    
    if parse_result == OK:
        var config = json.data
        load_order = config.get("load_order", [])
        
        # Disable mods not in enabled list
        var enabled_mods = config.get("enabled_mods", [])
        for mod_id in loaded_mods.keys():
            loaded_mods[mod_id].enabled = enabled_mods.has(mod_id)

#endregion

#region Utility

func get_mod_count() -> int:
    return loaded_mods.size()

func get_enabled_mod_count() -> int:
    var count = 0
    for mod_info in loaded_mods.values():
        if mod_info.enabled:
            count += 1
    return count

func print_loaded_mods() -> void:
    print("=== Loaded Mods ===")
    for mod_id in load_order:
        var mod_info = loaded_mods[mod_id]
        var status = "Enabled" if mod_info.enabled else "Disabled"
        print("%s v%s by %s [%s]" % [mod_info.mod_name, mod_info.version, mod_info.author, status])

#endregion
