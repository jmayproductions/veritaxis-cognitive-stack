extends Node
## Godot Core Resources System - Industry Grade
## Complete resource management - loading, caching, streaming, preloading, memory optimization

class_name CoreResourcesSystem

#region Data Classes

class ResourceEntry:
    var resource_path: String = ""
    var resource: Resource = null
    var reference_count: int = 0
    var last_access_time: float = 0.0
    var is_preloaded: bool = false
    var memory_size: int = 0
    var load_priority: int = 0

class LoadRequest:
    var resource_path: String = ""
    var callback: Callable = Callable()
    var use_cache: bool = true
    var priority: int = 0
    var context: String = ""

class ResourceGroup:
    var group_name: String = ""
    var resource_paths: Array[String] = []
    var is_loaded: bool = false
    var preload_on_start: bool = false

#endregion

#region Signals

signal resource_loaded(path: String, resource: Resource)
signal resource_unloaded(path: String)
signal resource_load_failed(path: String, error: String)
signal group_loaded(group_name: String)
signal group_unloaded(group_name: String)
signal cache_cleared()
signal memory_warning(current_usage: int, limit: int)

#endregion

#region Properties

@export var enable_caching: bool = true
@export var enable_async_loading: bool = true
@export var max_cache_size_mb: int = 512
@export var cache_cleanup_interval: float = 60.0
@export var auto_unload_unused: bool = true
@export var unused_resource_timeout: float = 300.0

var resource_cache: Dictionary = {}  # String -> ResourceEntry
var resource_groups: Dictionary = {}  # String -> ResourceGroup
var load_queue: Array[LoadRequest] = []
var is_loading: bool = false

# Memory tracking
var current_cache_size: int = 0
var max_cache_bytes: int = 0

# Threading
var loading_thread: Thread = null
var thread_mutex: Mutex = Mutex.new()

# Stats
var total_loads: int = 0
var cache_hits: int = 0
var cache_misses: int = 0

#endregion

func _ready() -> void:
    initialize_resource_system()
    print("Core Resources System initialized - Industry Grade")

func _process(_delta: float) -> void:
    process_load_queue()

func _exit_tree() -> void:
    cleanup_resource_system()

#region Initialization

func initialize_resource_system() -> void:
    max_cache_bytes = max_cache_size_mb * 1024 * 1024
    
    # Start cache cleanup timer
    if auto_unload_unused:
        var timer = Timer.new()
        timer.wait_time = cache_cleanup_interval
        timer.timeout.connect(cleanup_unused_resources)
        timer.autostart = true
        add_child(timer)

func cleanup_resource_system() -> void:
    if loading_thread and loading_thread.is_alive():
        loading_thread.wait_to_finish()
    clear_cache()

#endregion

#region Resource Loading

func load_resource(path: String, use_cache: bool = true) -> Resource:
    total_loads += 1
    
    # Check cache first
    if use_cache and enable_caching and resource_cache.has(path):
        var entry = resource_cache[path]
        entry.reference_count += 1
        entry.last_access_time = Time.get_ticks_msec() / 1000.0
        cache_hits += 1
        return entry.resource
    
    cache_misses += 1
    
    # Load resource
    var resource = load(path)
    
    if resource:
        if use_cache and enable_caching:
            cache_resource(path, resource)
        resource_loaded.emit(path, resource)
        return resource
    else:
        resource_load_failed.emit(path, "Failed to load resource")
        return null

func load_resource_async(path: String, callback: Callable, use_cache: bool = true, priority: int = 0) -> void:
    # Check cache first
    if use_cache and enable_caching and resource_cache.has(path):
        var entry = resource_cache[path]
        entry.reference_count += 1
        entry.last_access_time = Time.get_ticks_msec() / 1000.0
        cache_hits += 1
        if callback.is_valid():
            callback.call(entry.resource)
        return
    
    # Add to load queue
    var request = LoadRequest.new()
    request.resource_path = path
    request.callback = callback
    request.use_cache = use_cache
    request.priority = priority
    
    load_queue.append(request)
    load_queue.sort_custom(func(a, b): return a.priority > b.priority)

func process_load_queue() -> void:
    if load_queue.is_empty() or is_loading:
        return
    
    is_loading = true
    var request = load_queue.pop_front()
    
    if enable_async_loading:
        # Use ResourceLoader for true async
        var status = ResourceLoader.load_threaded_request(request.resource_path)
        if status == OK:
            await_threaded_load(request)
        else:
            resource_load_failed.emit(request.resource_path, "Failed to start threaded load")
            is_loading = false
    else:
        # Synchronous load
        var resource = load_resource(request.resource_path, request.use_cache)
        if request.callback.is_valid():
            request.callback.call(resource)
        is_loading = false

func await_threaded_load(request: LoadRequest) -> void:
    while true:
        var progress = []
        var status = ResourceLoader.load_threaded_get_status(request.resource_path, progress)
        
        match status:
            ResourceLoader.THREAD_LOAD_LOADED:
                var resource = ResourceLoader.load_threaded_get(request.resource_path)
                if resource and request.use_cache:
                    cache_resource(request.resource_path, resource)
                resource_loaded.emit(request.resource_path, resource)
                if request.callback.is_valid():
                    request.callback.call(resource)
                is_loading = false
                break
            ResourceLoader.THREAD_LOAD_FAILED, ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
                resource_load_failed.emit(request.resource_path, "Threaded load failed")
                if request.callback.is_valid():
                    request.callback.call(null)
                is_loading = false
                break
            ResourceLoader.THREAD_LOAD_IN_PROGRESS:
                await get_tree().process_frame
        
        await get_tree().process_frame

#endregion

#region Caching

func cache_resource(path: String, resource: Resource) -> void:
    if not enable_caching:
        return
    
    var entry = ResourceEntry.new()
    entry.resource_path = path
    entry.resource = resource
    entry.reference_count = 1
    entry.last_access_time = Time.get_ticks_msec() / 1000.0
    entry.memory_size = estimate_resource_size(resource)
    
    # Check memory limit
    if current_cache_size + entry.memory_size > max_cache_bytes:
        free_cache_space(entry.memory_size)
    
    resource_cache[path] = entry
    current_cache_size += entry.memory_size

func estimate_resource_size(resource: Resource) -> int:
    if resource is Texture2D:
        var tex = resource as Texture2D
        return tex.get_width() * tex.get_height() * 4  # RGBA
    elif resource is AudioStream:
        return 1024 * 1024  # Estimate 1MB for audio
    elif resource is PackedScene:
        return 512 * 1024  # Estimate 512KB for scenes
    else:
        return 256 * 1024  # Default estimate

func free_cache_space(needed_bytes: int) -> void:
    # Sort by last access time (oldest first)
    var entries = resource_cache.values()
    entries.sort_custom(func(a, b): return a.last_access_time < b.last_access_time)
    
    var freed_bytes = 0
    for entry in entries:
        if entry.reference_count == 0 and not entry.is_preloaded:
            unload_resource(entry.resource_path)
            freed_bytes += entry.memory_size
            if freed_bytes >= needed_bytes:
                break

func unload_resource(path: String) -> void:
    if resource_cache.has(path):
        var entry = resource_cache[path]
        current_cache_size -= entry.memory_size
        resource_cache.erase(path)
        resource_unloaded.emit(path)

func release_resource(path: String) -> void:
    if resource_cache.has(path):
        var entry = resource_cache[path]
        entry.reference_count = max(0, entry.reference_count - 1)

func clear_cache() -> void:
    for path in resource_cache.keys():
        var entry = resource_cache[path]
        if not entry.is_preloaded:
            unload_resource(path)
    cache_cleared.emit()

func cleanup_unused_resources() -> void:
    var current_time = Time.get_ticks_msec() / 1000.0
    var paths_to_remove = []
    
    for path in resource_cache.keys():
        var entry = resource_cache[path]
        if entry.reference_count == 0 and not entry.is_preloaded:
            if current_time - entry.last_access_time > unused_resource_timeout:
                paths_to_remove.append(path)
    
    for path in paths_to_remove:
        unload_resource(path)

#endregion

#region Resource Groups

func register_resource_group(group_name: String, resource_paths: Array[String], preload_on_start: bool = false) -> void:
    var group = ResourceGroup.new()
    group.group_name = group_name
    group.resource_paths = resource_paths.duplicate()
    group.preload_on_start = preload_on_start
    
    resource_groups[group_name] = group
    
    if preload_on_start:
        load_resource_group(group_name)

func load_resource_group(group_name: String) -> void:
    if not resource_groups.has(group_name):
        push_error("Resource group not found: " + group_name)
        return
    
    var group = resource_groups[group_name]
    
    for path in group.resource_paths:
        load_resource(path, true)
    
    group.is_loaded = true
    group_loaded.emit(group_name)

func load_resource_group_async(group_name: String, callback: Callable = Callable()) -> void:
    if not resource_groups.has(group_name):
        push_error("Resource group not found: " + group_name)
        return
    
    var group = resource_groups[group_name]
    var loaded_count = 0
    var total_count = group.resource_paths.size()
    
    for path in group.resource_paths:
        load_resource_async(path, func(_res):
            loaded_count += 1
            if loaded_count == total_count:
                group.is_loaded = true
                group_loaded.emit(group_name)
                if callback.is_valid():
                    callback.call()
        )

func unload_resource_group(group_name: String) -> void:
    if not resource_groups.has(group_name):
        return
    
    var group = resource_groups[group_name]
    
    for path in group.resource_paths:
        release_resource(path)
    
    group.is_loaded = false
    group_unloaded.emit(group_name)

func is_group_loaded(group_name: String) -> bool:
    if resource_groups.has(group_name):
        return resource_groups[group_name].is_loaded
    return false

#endregion

#region Preloading

func preload_resources(paths: Array[String]) -> void:
    for path in paths:
        var resource = load_resource(path, true)
        if resource and resource_cache.has(path):
            resource_cache[path].is_preloaded = true

func preload_resources_async(paths: Array[String], callback: Callable = Callable()) -> void:
    var loaded_count = 0
    var total_count = paths.size()
    
    for path in paths:
        load_resource_async(path, func(resource):
            if resource and resource_cache.has(path):
                resource_cache[path].is_preloaded = true
            loaded_count += 1
            if loaded_count == total_count and callback.is_valid():
                callback.call()
        )

#endregion

#region Resource Streaming

func stream_large_resource(path: String, chunk_size: int = 1024) -> void:
    # Placeholder for streaming large files
    # In production, would handle file streaming for very large assets
    load_resource_async(path, func(_resource):
        pass
    )

#endregion

#region Utility & Stats

func get_resource_from_cache(path: String) -> Resource:
    if resource_cache.has(path):
        return resource_cache[path].resource
    return null

func is_resource_cached(path: String) -> bool:
    return resource_cache.has(path)

func get_cache_size_bytes() -> int:
    return current_cache_size

func get_cache_size_mb() -> float:
    return current_cache_size / (1024.0 * 1024.0)

func get_cached_resource_count() -> int:
    return resource_cache.size()

func get_cache_hit_rate() -> float:
    if total_loads == 0:
        return 0.0
    return float(cache_hits) / float(total_loads)

func get_resource_stats() -> Dictionary:
    return {
        "total_loads": total_loads,
        "cache_hits": cache_hits,
        "cache_misses": cache_misses,
        "cache_hit_rate": get_cache_hit_rate(),
        "cached_resources": get_cached_resource_count(),
        "cache_size_mb": get_cache_size_mb(),
        "max_cache_mb": max_cache_size_mb
    }

func print_resource_stats() -> void:
    var stats = get_resource_stats()
    print("=== Resource System Stats ===")
    print("Total Loads: ", stats["total_loads"])
    print("Cache Hits: ", stats["cache_hits"])
    print("Cache Misses: ", stats["cache_misses"])
    print("Hit Rate: %.2f%%" % (stats["cache_hit_rate"] * 100))
    print("Cached Resources: ", stats["cached_resources"])
    print("Cache Size: %.2f MB / %d MB" % [stats["cache_size_mb"], stats["max_cache_mb"]])

#endregion
