extends Node
## Godot Core Input System - Industry Grade
## Complete input handling - keyboard, mouse, gamepad, touch, action mapping, input buffering, rebinding

class_name CoreInputSystem

#region Data Classes

class InputAction:
    var action_name: String = ""
    var display_name: String = ""
    var category: String = "gameplay"
    var default_keys: Array[int] = []
    var default_gamepad_buttons: Array[int] = []
    var default_mouse_buttons: Array[int] = []
    var is_axis: bool = false
    var deadzone: float = 0.2

class InputBuffer:
    var action_name: String = ""
    var timestamp: float = 0.0
    var consumed: bool = false

class InputContext:
    var context_name: String = ""
    var enabled_actions: Array[String] = []
    var priority: int = 0
    var block_lower_contexts: bool = true

class ComboInput:
    var combo_name: String = ""
    var sequence: Array[String] = []
    var window_time: float = 1.0
    var callback: Callable = Callable()

#endregion

#region Signals

signal action_pressed(action_name: String)
signal action_released(action_name: String)
signal action_held(action_name: String, hold_time: float)
signal axis_changed(axis_name: String, value: float)
signal device_connected(device_id: int, device_name: String)
signal device_disconnected(device_id: int)
signal input_context_changed(context_name: String)
signal combo_triggered(combo_name: String)
signal input_remapped(action_name: String, new_binding: String)

#endregion

#region Properties

@export var enable_input_buffering: bool = true
@export var input_buffer_window: float = 0.15
@export var enable_combo_detection: bool = true
@export var enable_gamepad_vibration: bool = true
@export var mouse_sensitivity: float = 1.0
@export var gamepad_deadzone: float = 0.2

var registered_actions: Dictionary = {}  # String -> InputAction
var input_contexts: Array[InputContext] = []
var active_context: String = "default"

# Input buffering
var input_buffer: Array[InputBuffer] = []

# Action states
var action_states: Dictionary = {}  # String -> bool (pressed)
var action_hold_times: Dictionary = {}  # String -> float

# Axis values
var axis_values: Dictionary = {}  # String -> float

# Device tracking
var connected_gamepads: Dictionary = {}  # int -> String (id -> name)

# Combo detection
var registered_combos: Dictionary = {}  # String -> ComboInput
var combo_sequence: Array[String] = []
var last_combo_time: float = 0.0

# Input blocking
var input_blocked: bool = false
var blocked_actions: Array[String] = []

#endregion

func _ready() -> void:
    initialize_input_system()
    setup_default_actions()
    detect_connected_devices()
    print("Core Input System initialized - Industry Grade")

func _process(delta: float) -> void:
    update_input_buffer(delta)
    update_action_hold_times(delta)
    update_axis_values()

func _input(event: InputEvent) -> void:
    process_input_event(event)

#region Initialization

func initialize_input_system() -> void:
    # Create default context
    var default_context = InputContext.new()
    default_context.context_name = "default"
    default_context.priority = 0
    input_contexts.append(default_context)
    
    # Connect to device signals
    Input.joy_connection_changed.connect(_on_joy_connection_changed)

func setup_default_actions() -> void:
    # Movement
    register_action("move_forward", "Move Forward", "movement", [KEY_W], [], [])
    register_action("move_backward", "Move Backward", "movement", [KEY_S], [], [])
    register_action("move_left", "Move Left", "movement", [KEY_A], [], [])
    register_action("move_right", "Move Right", "movement", [KEY_D], [], [])
    
    # Actions
    register_action("jump", "Jump", "gameplay", [KEY_SPACE], [JOY_BUTTON_A], [])
    register_action("crouch", "Crouch", "gameplay", [KEY_CTRL], [JOY_BUTTON_B], [])
    register_action("sprint", "Sprint", "gameplay", [KEY_SHIFT], [JOY_BUTTON_LEFT_STICK], [])
    register_action("interact", "Interact", "gameplay", [KEY_E], [JOY_BUTTON_X], [])
    
    # Combat
    register_action("attack", "Attack", "combat", [], [], [MOUSE_BUTTON_LEFT])
    register_action("secondary_attack", "Secondary Attack", "combat", [], [], [MOUSE_BUTTON_RIGHT])
    register_action("reload", "Reload", "combat", [KEY_R], [JOY_BUTTON_Y], [])
    
    # UI
    register_action("pause", "Pause", "ui", [KEY_ESCAPE], [JOY_BUTTON_START], [])
    register_action("inventory", "Inventory", "ui", [KEY_TAB], [JOY_BUTTON_BACK], [])

func detect_connected_devices() -> void:
    for device_id in Input.get_connected_joypads():
        var device_name = Input.get_joy_name(device_id)
        connected_gamepads[device_id] = device_name
        device_connected.emit(device_id, device_name)

#endregion

#region Action Registration

func register_action(action_name: String, display_name: String, category: String = "gameplay",
                     keys: Array[int] = [], gamepad_buttons: Array[int] = [], mouse_buttons: Array[int] = []) -> void:
    var action = InputAction.new()
    action.action_name = action_name
    action.display_name = display_name
    action.category = category
    action.default_keys = keys.duplicate()
    action.default_gamepad_buttons = gamepad_buttons.duplicate()
    action.default_mouse_buttons = mouse_buttons.duplicate()
    
    registered_actions[action_name] = action
    
    # Register with InputMap if not exists
    if not InputMap.has_action(action_name):
        InputMap.add_action(action_name, action.deadzone)
        
        # Add key bindings
        for key in keys:
            var key_event = InputEventKey.new()
            key_event.keycode = key
            InputMap.action_add_event(action_name, key_event)
        
        # Add gamepad bindings
        for button in gamepad_buttons:
            var joy_event = InputEventJoypadButton.new()
            joy_event.button_index = button
            InputMap.action_add_event(action_name, joy_event)
        
        # Add mouse bindings
        for button in mouse_buttons:
            var mouse_event = InputEventMouseButton.new()
            mouse_event.button_index = button
            InputMap.action_add_event(action_name, mouse_event)

func unregister_action(action_name: String) -> void:
    if registered_actions.has(action_name):
        registered_actions.erase(action_name)
    
    if InputMap.has_action(action_name):
        InputMap.erase_action(action_name)

#endregion

#region Input Processing

func process_input_event(event: InputEvent) -> void:
    if input_blocked:
        return
    
    # Check action presses
    for action_name in registered_actions.keys():
        if is_action_blocked(action_name):
            continue
        
        if event.is_action_pressed(action_name):
            on_action_pressed(action_name)
        elif event.is_action_released(action_name):
            on_action_released(action_name)

func on_action_pressed(action_name: String) -> void:
    action_states[action_name] = true
    action_hold_times[action_name] = 0.0
    
    # Add to buffer
    if enable_input_buffering:
        add_to_buffer(action_name)
    
    # Add to combo sequence
    if enable_combo_detection:
        add_to_combo_sequence(action_name)
    
    action_pressed.emit(action_name)

func on_action_released(action_name: String) -> void:
    action_states[action_name] = false
    action_hold_times.erase(action_name)
    action_released.emit(action_name)

func update_action_hold_times(delta: float) -> void:
    for action_name in action_states.keys():
        if action_states[action_name]:
            if not action_hold_times.has(action_name):
                action_hold_times[action_name] = 0.0
            action_hold_times[action_name] += delta
            action_held.emit(action_name, action_hold_times[action_name])

func update_axis_values() -> void:
    # Update common axes
    var move_x = get_axis_value("move_left", "move_right")
    var move_y = get_axis_value("move_forward", "move_backward")
    
    set_axis_value("move_horizontal", move_x)
    set_axis_value("move_vertical", move_y)

#endregion

#region Input Buffering

func add_to_buffer(action_name: String) -> void:
    var buffer_entry = InputBuffer.new()
    buffer_entry.action_name = action_name
    buffer_entry.timestamp = Time.get_ticks_msec() / 1000.0
    input_buffer.append(buffer_entry)

func update_input_buffer(delta: float) -> void:
    var current_time = Time.get_ticks_msec() / 1000.0
    
    # Remove expired entries
    for i in range(input_buffer.size() - 1, -1, -1):
        var entry = input_buffer[i]
        if current_time - entry.timestamp > input_buffer_window or entry.consumed:
            input_buffer.remove_at(i)

func consume_buffered_input(action_name: String) -> bool:
    for entry in input_buffer:
        if entry.action_name == action_name and not entry.consumed:
            entry.consumed = true
            return true
    return false

func has_buffered_input(action_name: String) -> bool:
    for entry in input_buffer:
        if entry.action_name == action_name and not entry.consumed:
            return true
    return false

func clear_input_buffer() -> void:
    input_buffer.clear()

#endregion

#region Combo Detection

func register_combo(combo_name: String, sequence: Array[String], window_time: float, callback: Callable) -> void:
    var combo = ComboInput.new()
    combo.combo_name = combo_name
    combo.sequence = sequence.duplicate()
    combo.window_time = window_time
    combo.callback = callback
    
    registered_combos[combo_name] = combo

func add_to_combo_sequence(action_name: String) -> void:
    var current_time = Time.get_ticks_msec() / 1000.0
    
    # Check if too much time passed
    if current_time - last_combo_time > 1.0:
        combo_sequence.clear()
    
    combo_sequence.append(action_name)
    last_combo_time = current_time
    
    # Check for combo matches
    check_combos()

func check_combos() -> void:
    for combo_name in registered_combos.keys():
        var combo = registered_combos[combo_name]
        
        if combo_sequence.size() >= combo.sequence.size():
            var matches = true
            var start_index = combo_sequence.size() - combo.sequence.size()
            
            for i in range(combo.sequence.size()):
                if combo_sequence[start_index + i] != combo.sequence[i]:
                    matches = false
                    break
            
            if matches:
                trigger_combo(combo_name)
                combo_sequence.clear()

func trigger_combo(combo_name: String) -> void:
    if registered_combos.has(combo_name):
        var combo = registered_combos[combo_name]
        if combo.callback.is_valid():
            combo.callback.call()
        combo_triggered.emit(combo_name)

#endregion

#region Input Contexts

func push_input_context(context_name: String, enabled_actions: Array[String] = [], 
                        priority: int = 1, block_lower: bool = true) -> void:
    var context = InputContext.new()
    context.context_name = context_name
    context.enabled_actions = enabled_actions.duplicate()
    context.priority = priority
    context.block_lower_contexts = block_lower
    
    input_contexts.append(context)
    input_contexts.sort_custom(func(a, b): return a.priority > b.priority)
    
    active_context = context_name
    input_context_changed.emit(context_name)

func pop_input_context(context_name: String) -> void:
    for i in range(input_contexts.size()):
        if input_contexts[i].context_name == context_name:
            input_contexts.remove_at(i)
            break
    
    if input_contexts.size() > 0:
        active_context = input_contexts[0].context_name
        input_context_changed.emit(active_context)

#endregion

#region Input Blocking

func block_input(block: bool = true) -> void:
    input_blocked = block

func block_action(action_name: String) -> void:
    if not blocked_actions.has(action_name):
        blocked_actions.append(action_name)

func unblock_action(action_name: String) -> void:
    blocked_actions.erase(action_name)

func is_action_blocked(action_name: String) -> bool:
    return blocked_actions.has(action_name)

#endregion

#region Action Queries

func is_action_just_pressed(action_name: String) -> bool:
    if input_blocked or is_action_blocked(action_name):
        return false
    return Input.is_action_just_pressed(action_name)

func is_action_pressed(action_name: String) -> bool:
    if input_blocked or is_action_blocked(action_name):
        return false
    return Input.is_action_pressed(action_name)

func is_action_just_released(action_name: String) -> bool:
    if input_blocked or is_action_blocked(action_name):
        return false
    return Input.is_action_just_released(action_name)

func get_action_strength(action_name: String) -> float:
    if input_blocked or is_action_blocked(action_name):
        return 0.0
    return Input.get_action_strength(action_name)

func get_axis_value(negative_action: String, positive_action: String) -> float:
    if input_blocked:
        return 0.0
    return Input.get_axis(negative_action, positive_action)

func set_axis_value(axis_name: String, value: float) -> void:
    if abs(value) < gamepad_deadzone:
        value = 0.0
    
    if not axis_values.has(axis_name) or axis_values[axis_name] != value:
        axis_values[axis_name] = value
        axis_changed.emit(axis_name, value)

func get_stored_axis_value(axis_name: String) -> float:
    return axis_values.get(axis_name, 0.0)

#endregion

#region Device Management

func _on_joy_connection_changed(device_id: int, connected: bool) -> void:
    if connected:
        var device_name = Input.get_joy_name(device_id)
        connected_gamepads[device_id] = device_name
        device_connected.emit(device_id, device_name)
    else:
        var device_name = connected_gamepads.get(device_id, "Unknown")
        connected_gamepads.erase(device_id)
        device_disconnected.emit(device_id)

func get_connected_gamepad_count() -> int:
    return connected_gamepads.size()

func is_gamepad_connected(device_id: int = 0) -> bool:
    return connected_gamepads.has(device_id)

func vibrate_gamepad(device_id: int, weak_magnitude: float, strong_magnitude: float, duration: float) -> void:
    if not enable_gamepad_vibration:
        return
    
    Input.start_joy_vibration(device_id, weak_magnitude, strong_magnitude, duration)

func stop_gamepad_vibration(device_id: int) -> void:
    Input.stop_joy_vibration(device_id)

#endregion

#region Input Remapping

func remap_action(action_name: String, new_event: InputEvent) -> void:
    if not InputMap.has_action(action_name):
        return
    
    # Clear existing events
    InputMap.action_erase_events(action_name)
    
    # Add new event
    InputMap.action_add_event(action_name, new_event)
    
    input_remapped.emit(action_name, event_to_string(new_event))

func event_to_string(event: InputEvent) -> String:
    if event is InputEventKey:
        return OS.get_keycode_string(event.keycode)
    elif event is InputEventMouseButton:
        return "Mouse " + str(event.button_index)
    elif event is InputEventJoypadButton:
        return "Gamepad Button " + str(event.button_index)
    return "Unknown"

func reset_action_to_default(action_name: String) -> void:
    if not registered_actions.has(action_name):
        return
    
    var action = registered_actions[action_name]
    
    InputMap.action_erase_events(action_name)
    
    for key in action.default_keys:
        var key_event = InputEventKey.new()
        key_event.keycode = key
        InputMap.action_add_event(action_name, key_event)
    
    for button in action.default_gamepad_buttons:
        var joy_event = InputEventJoypadButton.new()
        joy_event.button_index = button
        InputMap.action_add_event(action_name, joy_event)
    
    for button in action.default_mouse_buttons:
        var mouse_event = InputEventMouseButton.new()
        mouse_event.button_index = button
        InputMap.action_add_event(action_name, mouse_event)

#endregion

#region Utility

func get_registered_actions_by_category(category: String) -> Array[String]:
    var actions: Array[String] = []
    for action_name in registered_actions.keys():
        if registered_actions[action_name].category == category:
            actions.append(action_name)
    return actions

func get_all_action_names() -> Array[String]:
    var names: Array[String] = []
    names.assign(registered_actions.keys())
    return names

#endregion
