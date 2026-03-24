extends Node
## Godot Analytics System - Industry Grade
## Complete analytics - event tracking, player metrics, heatmaps, session tracking, A/B testing

class_name AnalyticsSystem

#region Data Classes

class AnalyticsEvent:
    var event_name: String = ""
    var category: String = ""
    var properties: Dictionary = {}
    var timestamp: float = 0.0
    var session_id: String = ""
    var user_id: String = ""

class SessionData:
    var session_id: String = ""
    var start_time: float = 0.0
    var end_time: float = 0.0
    var duration: float = 0.0
    var events_count: int = 0
    var user_id: String = ""
    var platform: String = ""
    var game_version: String = ""

class HeatmapPoint:
    var position: Vector3 = Vector3.ZERO
    var event_type: String = ""
    var timestamp: float = 0.0
    var metadata: Dictionary = {}

class MetricData:
    var metric_name: String = ""
    var value: float = 0.0
    var timestamp: float = 0.0
    var tags: Dictionary = {}

class ABTest:
    var test_name: String = ""
    var variant: String = ""
    var start_time: float = 0.0
    var conversion_tracked: bool = false

#endregion

#region Signals

signal event_tracked(event_name: String, category: String)
signal session_started(session_id: String)
signal session_ended(session_id: String, duration: float)
signal metric_recorded(metric_name: String, value: float)
signal heatmap_point_added(position: Vector3, event_type: String)
signal analytics_flushed(event_count: int)

#endregion

#region Properties

@export var enable_analytics: bool = true
@export var enable_heatmaps: bool = true
@export var auto_flush_interval: float = 60.0
@export var batch_size: int = 50
@export var enable_debug_logging: bool = false
@export var api_endpoint: String = ""

var event_queue: Array[AnalyticsEvent] = []
var current_session: SessionData = null
var heatmap_data: Array[HeatmapPoint] = []
var metrics_data: Array[MetricData] = []

# Session tracking
var session_start_time: float = 0.0
var events_this_session: int = 0

# User tracking
var user_id: String = ""
var device_id: String = ""

# A/B Testing
var active_ab_tests: Dictionary = {}  # test_name -> ABTest

# Metrics
var total_events_tracked: int = 0
var total_sessions: int = 0
var flush_timer: Timer = null

#endregion

func _ready() -> void:
    initialize_analytics()
    start_session()
    print("Analytics System initialized - Industry Grade")

func _exit_tree() -> void:
    end_session()
    flush_events()

#region Initialization

func initialize_analytics() -> void:
    # Generate device ID
    device_id = generate_device_id()
    
    # Load or generate user ID
    user_id = load_or_create_user_id()
    
    # Setup auto-flush timer
    if auto_flush_interval > 0:
        flush_timer = Timer.new()
        flush_timer.wait_time = auto_flush_interval
        flush_timer.timeout.connect(flush_events)
        flush_timer.autostart = true
        add_child(flush_timer)

func generate_device_id() -> String:
    # Use OS unique identifier
    return OS.get_unique_id()

func load_or_create_user_id() -> String:
    var config = ConfigFile.new()
    var err = config.load("user://analytics.cfg")
    
    if err == OK and config.has_section_key("user", "id"):
        return config.get_value("user", "id")
    else:
        # Generate new user ID
        var new_id = generate_uuid()
        config.set_value("user", "id", new_id)
        config.save("user://analytics.cfg")
        return new_id

func generate_uuid() -> String:
    return "%s-%s-%s-%s" % [
        randf_range(0, 0xFFFFFFFF),
        randf_range(0, 0xFFFFFFFF),
        randf_range(0, 0xFFFFFFFF),
        Time.get_ticks_msec()
    ]

#endregion

#region Session Management

func start_session() -> void:
    if not enable_analytics:
        return
    
    current_session = SessionData.new()
    current_session.session_id = generate_uuid()
    current_session.start_time = Time.get_ticks_msec() / 1000.0
    current_session.user_id = user_id
    current_session.platform = OS.get_name()
    current_session.game_version = ProjectSettings.get_setting("application/config/version", "1.0.0")
    
    session_start_time = current_session.start_time
    events_this_session = 0
    total_sessions += 1
    
    session_started.emit(current_session.session_id)
    
    # Track session start event
    track_event("session_start", "system", {
        "platform": current_session.platform,
        "game_version": current_session.game_version
    })

func end_session() -> void:
    if not current_session:
        return
    
    current_session.end_time = Time.get_ticks_msec() / 1000.0
    current_session.duration = current_session.end_time - current_session.start_time
    current_session.events_count = events_this_session
    
    session_ended.emit(current_session.session_id, current_session.duration)
    
    # Track session end event
    track_event("session_end", "system", {
        "duration": current_session.duration,
        "events_count": events_this_session
    })
    
    flush_events()

#endregion

#region Event Tracking

func track_event(event_name: String, category: String = "gameplay", properties: Dictionary = {}) -> void:
    if not enable_analytics:
        return
    
    var event = AnalyticsEvent.new()
    event.event_name = event_name
    event.category = category
    event.properties = properties.duplicate()
    event.timestamp = Time.get_ticks_msec() / 1000.0
    event.session_id = current_session.session_id if current_session else ""
    event.user_id = user_id
    
    event_queue.append(event)
    events_this_session += 1
    total_events_tracked += 1
    
    event_tracked.emit(event_name, category)
    
    if enable_debug_logging:
        print("[Analytics] Event: %s | Category: %s | Properties: %s" % [event_name, category, properties])
    
    # Auto-flush if batch size reached
    if event_queue.size() >= batch_size:
        flush_events()

func track_player_action(action: String, context: Dictionary = {}) -> void:
    track_event("player_action", "gameplay", {
        "action": action,
        "context": context
    })

func track_level_complete(level_name: String, completion_time: float, score: int = 0) -> void:
    track_event("level_complete", "progression", {
        "level": level_name,
        "time": completion_time,
        "score": score
    })

func track_level_start(level_name: String) -> void:
    track_event("level_start", "progression", {
        "level": level_name
    })

func track_level_fail(level_name: String, reason: String = "") -> void:
    track_event("level_fail", "progression", {
        "level": level_name,
        "reason": reason
    })

func track_achievement_unlocked(achievement_id: String, achievement_name: String) -> void:
    track_event("achievement_unlocked", "progression", {
        "achievement_id": achievement_id,
        "achievement_name": achievement_name
    })

func track_item_purchased(item_id: String, item_name: String, currency: String, amount: float) -> void:
    track_event("item_purchased", "economy", {
        "item_id": item_id,
        "item_name": item_name,
        "currency": currency,
        "amount": amount
    })

func track_error(error_type: String, message: String, stack_trace: String = "") -> void:
    track_event("error", "system", {
        "error_type": error_type,
        "message": message,
        "stack_trace": stack_trace
    })

func track_tutorial_step(step_name: String, step_number: int) -> void:
    track_event("tutorial_step", "onboarding", {
        "step": step_name,
        "step_number": step_number
    })

#endregion

#region Heatmap Tracking

func track_heatmap_point(position: Vector3, event_type: String = "generic", metadata: Dictionary = {}) -> void:
    if not enable_analytics or not enable_heatmaps:
        return
    
    var point = HeatmapPoint.new()
    point.position = position
    point.event_type = event_type
    point.timestamp = Time.get_ticks_msec() / 1000.0
    point.metadata = metadata.duplicate()
    
    heatmap_data.append(point)
    heatmap_point_added.emit(position, event_type)

func track_player_death(position: Vector3, cause: String = "") -> void:
    track_heatmap_point(position, "death", {"cause": cause})

func track_enemy_spawn(position: Vector3, enemy_type: String = "") -> void:
    track_heatmap_point(position, "enemy_spawn", {"type": enemy_type})

func track_pickup_collected(position: Vector3, pickup_type: String = "") -> void:
    track_heatmap_point(position, "pickup", {"type": pickup_type})

func get_heatmap_points_by_type(event_type: String) -> Array[HeatmapPoint]:
    var filtered: Array[HeatmapPoint] = []
    for point in heatmap_data:
        if point.event_type == event_type:
            filtered.append(point)
    return filtered

func clear_heatmap_data() -> void:
    heatmap_data.clear()

#endregion

#region Metrics Tracking

func record_metric(metric_name: String, value: float, tags: Dictionary = {}) -> void:
    if not enable_analytics:
        return
    
    var metric = MetricData.new()
    metric.metric_name = metric_name
    metric.value = value
    metric.timestamp = Time.get_ticks_msec() / 1000.0
    metric.tags = tags.duplicate()
    
    metrics_data.append(metric)
    metric_recorded.emit(metric_name, value)

func record_framerate(fps: float) -> void:
    record_metric("fps", fps)

func record_memory_usage(bytes: int) -> void:
    record_metric("memory_usage", bytes / (1024.0 * 1024.0))  # MB

func record_loading_time(scene_name: String, duration: float) -> void:
    record_metric("loading_time", duration, {"scene": scene_name})

func get_average_metric(metric_name: String, last_n_samples: int = -1) -> float:
    var samples: Array[float] = []
    
    for metric in metrics_data:
        if metric.metric_name == metric_name:
            samples.append(metric.value)
    
    if samples.is_empty():
        return 0.0
    
    if last_n_samples > 0:
        samples = samples.slice(max(0, samples.size() - last_n_samples))
    
    var sum = 0.0
    for value in samples:
        sum += value
    
    return sum / samples.size()

#endregion

#region A/B Testing

func start_ab_test(test_name: String, variants: Array[String]) -> String:
    if active_ab_tests.has(test_name):
        return active_ab_tests[test_name].variant
    
    # Randomly assign variant
    var variant = variants[randi() % variants.size()]
    
    var test = ABTest.new()
    test.test_name = test_name
    test.variant = variant
    test.start_time = Time.get_ticks_msec() / 1000.0
    
    active_ab_tests[test_name] = test
    
    # Track assignment
    track_event("ab_test_assigned", "ab_testing", {
        "test_name": test_name,
        "variant": variant
    })
    
    return variant

func track_ab_conversion(test_name: String, conversion_value: float = 1.0) -> void:
    if not active_ab_tests.has(test_name):
        return
    
    var test = active_ab_tests[test_name]
    if test.conversion_tracked:
        return
    
    test.conversion_tracked = true
    
    track_event("ab_test_conversion", "ab_testing", {
        "test_name": test_name,
        "variant": test.variant,
        "conversion_value": conversion_value,
        "time_to_convert": (Time.get_ticks_msec() / 1000.0) - test.start_time
    })

func get_ab_variant(test_name: String) -> String:
    if active_ab_tests.has(test_name):
        return active_ab_tests[test_name].variant
    return ""

#endregion

#region Data Flushing

func flush_events() -> void:
    if event_queue.is_empty():
        return
    
    var events_to_send = event_queue.duplicate()
    event_queue.clear()
    
    # Send to analytics backend
    if not api_endpoint.is_empty():
        send_to_backend(events_to_send)
    else:
        # Save locally
        save_events_locally(events_to_send)
    
    analytics_flushed.emit(events_to_send.size())

func send_to_backend(events: Array[AnalyticsEvent]) -> void:
    # Prepare HTTP request
    var http = HTTPRequest.new()
    add_child(http)
    
    var payload = {
        "events": [],
        "session_id": current_session.session_id if current_session else "",
        "user_id": user_id,
        "device_id": device_id
    }
    
    for event in events:
        payload["events"].append({
            "name": event.event_name,
            "category": event.category,
            "properties": event.properties,
            "timestamp": event.timestamp
        })
    
    var json_string = JSON.stringify(payload)
    var headers = ["Content-Type: application/json"]
    
    http.request(api_endpoint, headers, HTTPClient.METHOD_POST, json_string)
    
    # Clean up after request completes
    await http.request_completed
    http.queue_free()

func save_events_locally(events: Array[AnalyticsEvent]) -> void:
    var timestamp = Time.get_unix_time_from_system()
    var file_path = "user://analytics/events_%d.json" % timestamp
    
    var dir = DirAccess.open("user://")
    if not dir.dir_exists("analytics"):
        dir.make_dir("analytics")
    
    var file = FileAccess.open(file_path, FileAccess.WRITE)
    if file:
        var data = []
        for event in events:
            data.append({
                "name": event.event_name,
                "category": event.category,
                "properties": event.properties,
                "timestamp": event.timestamp,
                "session_id": event.session_id,
                "user_id": event.user_id
            })
        
        var json_string = JSON.stringify(data, "\t")
        file.store_string(json_string)
        file.close()

#endregion

#region User Properties

func set_user_property(property_name: String, value: Variant) -> void:
    track_event("user_property_set", "user", {
        "property": property_name,
        "value": str(value)
    })

func identify_user(external_user_id: String) -> void:
    user_id = external_user_id
    
    # Save to config
    var config = ConfigFile.new()
    config.set_value("user", "id", user_id)
    config.save("user://analytics.cfg")
    
    track_event("user_identified", "user", {
        "user_id": user_id
    })

#endregion

#region Statistics

func get_analytics_stats() -> Dictionary:
    return {
        "total_events": total_events_tracked,
        "events_this_session": events_this_session,
        "total_sessions": total_sessions,
        "queued_events": event_queue.size(),
        "heatmap_points": heatmap_data.size(),
        "user_id": user_id,
        "device_id": device_id,
        "session_duration": (Time.get_ticks_msec() / 1000.0) - session_start_time if current_session else 0.0
    }

func print_analytics_stats() -> void:
    var stats = get_analytics_stats()
    print("=== Analytics Stats ===")
    print("Total Events: ", stats["total_events"])
    print("Events This Session: ", stats["events_this_session"])
    print("Total Sessions: ", stats["total_sessions"])
    print("Queued Events: ", stats["queued_events"])
    print("Heatmap Points: ", stats["heatmap_points"])
    print("Session Duration: %.2f seconds" % stats["session_duration"])

#endregion

#region Utility

func enable_analytics_tracking(enabled: bool) -> void:
    enable_analytics = enabled

func clear_all_data() -> void:
    event_queue.clear()
    heatmap_data.clear()
    metrics_data.clear()
    active_ab_tests.clear()

#endregion
