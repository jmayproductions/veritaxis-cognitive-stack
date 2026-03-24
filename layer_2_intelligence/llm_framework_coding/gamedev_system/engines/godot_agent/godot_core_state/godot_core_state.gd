extends Node
## Godot Core State System - Industry Grade
## Complete state management - state machines, game states, transitions, persistence, history

class_name CoreStateSystem

#region Data Classes

class State:
    var state_name: String = ""
    var state_data: Dictionary = {}
    var enter_callback: Callable = Callable()
    var exit_callback: Callable = Callable()
    var update_callback: Callable = Callable()
    var can_transition_to: Array[String] = []
    var is_blocking: bool = false

class StateTransition:
    var from_state: String = ""
    var to_state: String = ""
    var condition: Callable = Callable()
    var on_transition: Callable = Callable()
    var duration: float = 0.0

class StateHistory:
    var state_name: String = ""
    var timestamp: float = 0.0
    var duration: float = 0.0

class GameState:
    var level: String = ""
    var player_data: Dictionary = {}
    var world_data: Dictionary = {}
    var quest_data: Dictionary = {}
    var inventory_data: Dictionary = {}
    var settings: Dictionary = {}
    var timestamp: float = 0.0

#endregion

#region Signals

signal state_changed(from_state: String, to_state: String)
signal state_entered(state_name: String)
signal state_exited(state_name: String)
signal transition_started(from_state: String, to_state: String)
signal transition_completed(to_state: String)
signal game_state_saved(state_name: String)
signal game_state_loaded(state_name: String)
signal state_stack_pushed(state_name: String)
signal state_stack_popped(previous_state: String, current_state: String)

#endregion

#region Properties

@export var enable_state_history: bool = true
@export var max_history_size: int = 100
@export var enable_auto_transitions: bool = true
@export var debug_state_changes: bool = false

var registered_states: Dictionary = {}  # String -> State
var current_state: String = ""
var previous_state: String = ""
var state_stack: Array[String] = []

# Transitions
var registered_transitions: Array[StateTransition] = []
var is_transitioning: bool = false
var transition_progress: float = 0.0

# State history
var state_history: Array[StateHistory] = []
var current_state_start_time: float = 0.0

# Game state
var current_game_state: GameState = GameState.new()
var saved_game_states: Dictionary = {}  # String -> GameState

# State data persistence
var persistent_state_data: Dictionary = {}

#endregion

func _ready() -> void:
    initialize_state_system()
    setup_default_states()
    print("Core State System initialized - Industry Grade")

func _process(delta: float) -> void:
    if not current_state.is_empty():
        update_current_state(delta)
    
    if enable_auto_transitions:
        check_auto_transitions()

#region Initialization

func initialize_state_system() -> void:
    pass

func setup_default_states() -> void:
    # Common game states
    register_state("boot", {}, Callable(), Callable(), Callable())
    register_state("main_menu", {}, Callable(), Callable(), Callable())
    register_state("loading", {}, Callable(), Callable(), Callable())
    register_state("gameplay", {}, Callable(), Callable(), Callable())
    register_state("paused", {}, Callable(), Callable(), Callable())
    register_state("game_over", {}, Callable(), Callable(), Callable())

#endregion

#region State Registration

func register_state(state_name: String, initial_data: Dictionary = {}, 
                    on_enter: Callable = Callable(), on_exit: Callable = Callable(), 
                    on_update: Callable = Callable()) -> void:
    var state = State.new()
    state.state_name = state_name
    state.state_data = initial_data.duplicate()
    state.enter_callback = on_enter
    state.exit_callback = on_exit
    state.update_callback = on_update
    
    registered_states[state_name] = state

func unregister_state(state_name: String) -> void:
    if registered_states.has(state_name):
        registered_states.erase(state_name)

func set_state_property(state_name: String, property: String, value: Variant) -> void:
    if registered_states.has(state_name):
        registered_states[state_name].state_data[property] = value

func get_state_property(state_name: String, property: String, default_value: Variant = null) -> Variant:
    if registered_states.has(state_name):
        return registered_states[state_name].state_data.get(property, default_value)
    return default_value

#endregion

#region State Transitions

func change_state(new_state: String, force: bool = false) -> bool:
    if new_state == current_state and not force:
        return false
    
    if not registered_states.has(new_state):
        push_error("State not registered: " + new_state)
        return false
    
    # Check if transition is allowed
    if not current_state.is_empty() and not force:
        var current_state_obj = registered_states[current_state]
        if current_state_obj.can_transition_to.size() > 0:
            if not current_state_obj.can_transition_to.has(new_state):
                if debug_state_changes:
                    print("Transition not allowed: %s -> %s" % [current_state, new_state])
                return false
    
    is_transitioning = true
    transition_started.emit(current_state, new_state)
    
    # Exit current state
    if not current_state.is_empty():
        exit_state(current_state)
    
    # Record history
    if enable_state_history and not current_state.is_empty():
        record_state_history(current_state)
    
    # Change state
    previous_state = current_state
    current_state = new_state
    current_state_start_time = Time.get_ticks_msec() / 1000.0
    
    # Enter new state
    enter_state(new_state)
    
    state_changed.emit(previous_state, current_state)
    
    is_transitioning = false
    transition_completed.emit(new_state)
    
    if debug_state_changes:
        print("State changed: %s -> %s" % [previous_state, current_state])
    
    return true

func enter_state(state_name: String) -> void:
    if registered_states.has(state_name):
        var state = registered_states[state_name]
        if state.enter_callback.is_valid():
            state.enter_callback.call()
        state_entered.emit(state_name)

func exit_state(state_name: String) -> void:
    if registered_states.has(state_name):
        var state = registered_states[state_name]
        if state.exit_callback.is_valid():
            state.exit_callback.call()
        state_exited.emit(state_name)

func update_current_state(delta: float) -> void:
    if registered_states.has(current_state):
        var state = registered_states[current_state]
        if state.update_callback.is_valid():
            state.update_callback.call(delta)

#endregion

#region State Stack

func push_state(state_name: String) -> void:
    if not current_state.is_empty():
        state_stack.append(current_state)
    change_state(state_name)
    state_stack_pushed.emit(state_name)

func pop_state() -> String:
    if state_stack.is_empty():
        return ""
    
    var previous = current_state
    var restored_state = state_stack.pop_back()
    change_state(restored_state)
    state_stack_popped.emit(previous, restored_state)
    return restored_state

func clear_state_stack() -> void:
    state_stack.clear()

func get_state_stack_size() -> int:
    return state_stack.size()

#endregion

#region Conditional Transitions

func register_transition(from_state: String, to_state: String, condition: Callable, 
                         on_transition: Callable = Callable(), duration: float = 0.0) -> void:
    var transition = StateTransition.new()
    transition.from_state = from_state
    transition.to_state = to_state
    transition.condition = condition
    transition.on_transition = on_transition
    transition.duration = duration
    
    registered_transitions.append(transition)

func check_auto_transitions() -> void:
    if is_transitioning or current_state.is_empty():
        return
    
    for transition in registered_transitions:
        if transition.from_state == current_state:
            if transition.condition.is_valid() and transition.condition.call():
                if transition.on_transition.is_valid():
                    transition.on_transition.call()
                change_state(transition.to_state)
                break

func clear_transitions() -> void:
    registered_transitions.clear()

#endregion

#region State History

func record_state_history(state_name: String) -> void:
    var history = StateHistory.new()
    history.state_name = state_name
    history.timestamp = Time.get_ticks_msec() / 1000.0
    history.duration = history.timestamp - current_state_start_time
    
    state_history.append(history)
    
    # Limit history size
    if state_history.size() > max_history_size:
        state_history.remove_at(0)

func get_state_history() -> Array[StateHistory]:
    return state_history.duplicate()

func clear_state_history() -> void:
    state_history.clear()

func get_time_in_current_state() -> float:
    var current_time = Time.get_ticks_msec() / 1000.0
    return current_time - current_state_start_time

#endregion

#region Game State Management

func capture_game_state() -> GameState:
    var game_state = GameState.new()
    game_state.level = get_current_level()
    game_state.player_data = get_player_data()
    game_state.world_data = get_world_data()
    game_state.quest_data = get_quest_data()
    game_state.inventory_data = get_inventory_data()
    game_state.settings = get_settings_data()
    game_state.timestamp = Time.get_ticks_msec() / 1000.0
    
    return game_state

func restore_game_state(game_state: GameState) -> void:
    current_game_state = game_state
    apply_game_state(game_state)

func apply_game_state(game_state: GameState) -> void:
    # Apply game state to actual game systems
    # This would interact with other systems like player, world, quests, etc.
    pass

func save_game_state(slot_name: String) -> void:
    var game_state = capture_game_state()
    saved_game_states[slot_name] = game_state
    
    # Save to disk
    save_state_to_disk(slot_name, game_state)
    game_state_saved.emit(slot_name)

func load_game_state(slot_name: String) -> bool:
    if saved_game_states.has(slot_name):
        restore_game_state(saved_game_states[slot_name])
        game_state_loaded.emit(slot_name)
        return true
    
    # Try loading from disk
    var game_state = load_state_from_disk(slot_name)
    if game_state:
        restore_game_state(game_state)
        saved_game_states[slot_name] = game_state
        game_state_loaded.emit(slot_name)
        return true
    
    return false

func delete_game_state(slot_name: String) -> void:
    saved_game_states.erase(slot_name)
    delete_state_from_disk(slot_name)

func get_saved_state_names() -> Array[String]:
    var names: Array[String] = []
    names.assign(saved_game_states.keys())
    return names

#endregion

#region Disk Persistence

func save_state_to_disk(slot_name: String, game_state: GameState) -> void:
    var save_path = "user://saves/%s.save" % slot_name
    
    var dir = DirAccess.open("user://")
    if not dir.dir_exists("saves"):
        dir.make_dir("saves")
    
    var file = FileAccess.open(save_path, FileAccess.WRITE)
    if file:
        var save_data = {
            "level": game_state.level,
            "player_data": game_state.player_data,
            "world_data": game_state.world_data,
            "quest_data": game_state.quest_data,
            "inventory_data": game_state.inventory_data,
            "settings": game_state.settings,
            "timestamp": game_state.timestamp
        }
        
        var json_string = JSON.stringify(save_data, "\t")
        file.store_string(json_string)
        file.close()

func load_state_from_disk(slot_name: String) -> GameState:
    var save_path = "user://saves/%s.save" % slot_name
    
    if not FileAccess.file_exists(save_path):
        return null
    
    var file = FileAccess.open(save_path, FileAccess.READ)
    if file:
        var json_string = file.get_as_text()
        file.close()
        
        var json = JSON.new()
        var parse_result = json.parse(json_string)
        
        if parse_result == OK:
            var save_data = json.data
            var game_state = GameState.new()
            game_state.level = save_data.get("level", "")
            game_state.player_data = save_data.get("player_data", {})
            game_state.world_data = save_data.get("world_data", {})
            game_state.quest_data = save_data.get("quest_data", {})
            game_state.inventory_data = save_data.get("inventory_data", {})
            game_state.settings = save_data.get("settings", {})
            game_state.timestamp = save_data.get("timestamp", 0.0)
            
            return game_state
    
    return null

func delete_state_from_disk(slot_name: String) -> void:
    var save_path = "user://saves/%s.save" % slot_name
    if FileAccess.file_exists(save_path):
        DirAccess.remove_absolute(save_path)

func get_all_save_files() -> Array[String]:
    var saves: Array[String] = []
    var dir = DirAccess.open("user://saves")
    
    if dir:
        dir.list_dir_begin()
        var file_name = dir.get_next()
        
        while file_name != "":
            if not dir.current_is_dir() and file_name.ends_with(".save"):
                saves.append(file_name.replace(".save", ""))
            file_name = dir.get_next()
        
        dir.list_dir_end()
    
    return saves

#endregion

#region Persistent Data

func set_persistent_data(key: String, value: Variant) -> void:
    persistent_state_data[key] = value

func get_persistent_data(key: String, default_value: Variant = null) -> Variant:
    return persistent_state_data.get(key, default_value)

func clear_persistent_data() -> void:
    persistent_state_data.clear()

func save_persistent_data() -> void:
    var file = FileAccess.open("user://persistent_state.dat", FileAccess.WRITE)
    if file:
        var json_string = JSON.stringify(persistent_state_data, "\t")
        file.store_string(json_string)
        file.close()

func load_persistent_data() -> void:
    if not FileAccess.file_exists("user://persistent_state.dat"):
        return
    
    var file = FileAccess.open("user://persistent_state.dat", FileAccess.READ)
    if file:
        var json_string = file.get_as_text()
        file.close()
        
        var json = JSON.new()
        var parse_result = json.parse(json_string)
        
        if parse_result == OK:
            persistent_state_data = json.data

#endregion

#region Helper Methods

func get_current_level() -> String:
    return current_game_state.level

func get_player_data() -> Dictionary:
    return current_game_state.player_data.duplicate()

func get_world_data() -> Dictionary:
    return current_game_state.world_data.duplicate()

func get_quest_data() -> Dictionary:
    return current_game_state.quest_data.duplicate()

func get_inventory_data() -> Dictionary:
    return current_game_state.inventory_data.duplicate()

func get_settings_data() -> Dictionary:
    return current_game_state.settings.duplicate()

#endregion

#region Queries

func is_in_state(state_name: String) -> bool:
    return current_state == state_name

func get_current_state() -> String:
    return current_state

func get_previous_state() -> String:
    return previous_state

func is_state_registered(state_name: String) -> bool:
    return registered_states.has(state_name)

func get_all_state_names() -> Array[String]:
    var names: Array[String] = []
    names.assign(registered_states.keys())
    return names

#endregion
