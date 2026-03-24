extends Node
## Godot Signal/Event Bus System
## Global event broadcasting and subscription management

class_name CoreSignalSystem

## Global event bus
var _event_bus: Dictionary = {}
var _deferred_events: Array = []

func _ready() -> void:
    print("Core Signal System initialized")

## Subscribe to event
func subscribe(event_name: String, callback: Callable, target: Node = null) -> void:
    if not _event_bus.has(event_name):
        _event_bus[event_name] = []
    
    var subscription = {
        "callback": callback,
        "target": target
    }
    
    _event_bus[event_name].append(subscription)

## Unsubscribe from event
func unsubscribe(event_name: String, callback: Callable) -> void:
    if not _event_bus.has(event_name):
        return
    
    var subscriptions = _event_bus[event_name]
    for i in range(subscriptions.size() - 1, -1, -1):
        if subscriptions[i].callback == callback:
            subscriptions.remove_at(i)

## Broadcast event immediately
func broadcast(event_name: String, data: Variant = null) -> void:
    if not _event_bus.has(event_name):
        return
    
    var subscriptions = _event_bus[event_name]
    for sub in subscriptions:
        # Check if target still valid
        if sub.target != null and not is_instance_valid(sub.target):
            continue
        
        # Call callback
        if sub.target != null:
            sub.callback.call_deferred(data)
        else:
            sub.callback.call(data)

## Broadcast event next frame
func broadcast_deferred(event_name: String, data: Variant = null) -> void:
    _deferred_events.append({"event": event_name, "data": data})

func _process(_delta: float) -> void:
    # Process deferred events
    if not _deferred_events.is_empty():
        for event_data in _deferred_events:
            broadcast(event_data.event, event_data.data)
        _deferred_events.clear()

## Clear all subscriptions for an event
func clear_event(event_name: String) -> void:
    if _event_bus.has(event_name):
        _event_bus.erase(event_name)

## Clear all subscriptions
func clear_all() -> void:
    _event_bus.clear()

## Get subscriber count
func get_subscriber_count(event_name: String) -> int:
    if _event_bus.has(event_name):
        return _event_bus[event_name].size()
    return 0
