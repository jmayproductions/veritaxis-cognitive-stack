extends Control
## Godot UI Menu System - Industry Grade
## Complete menu management - main menu, pause menu, options, transitions, navigation

class_name UIMenuSystem

#region Data Classes

class MenuDefinition:
    var menu_name: String = ""
    var scene_path: String = ""
    var scene_instance: Control = null
    var is_fullscreen: bool = true
    var blocks_input: bool = true
    var can_pause: bool = false

class MenuItem:
    var id: String = ""
    var text: String = ""
    var icon: Texture2D = null
    var callback: Callable = Callable()
    var enabled: bool = true
    var submenu: String = ""
    var shortcut: String = ""

class MenuTransition:
    var type: String = "fade"  # fade, slide, scale
    var duration: float = 0.3
    var easing: Tween.TransitionType = Tween.TRANS_CUBIC
    var direction: Vector2 = Vector2.LEFT

#endregion

#region Signals

signal menu_opened(menu_name: String)
signal menu_closed(menu_name: String)
signal menu_transition_started(from_menu: String, to_menu: String)
signal menu_transition_completed(menu_name: String)
signal menu_item_selected(menu_name: String, item_id: String)
signal menu_item_hovered(menu_name: String, item_id: String)
signal settings_changed(setting_name: String, value: Variant)

#endregion

#region Properties

@export var default_transition_duration: float = 0.3
@export var enable_gamepad_navigation: bool = true
@export var enable_mouse_navigation: bool = true
@export var enable_keyboard_navigation: bool = true
@export var pause_game_on_menu: bool = true

var registered_menus: Dictionary = {}  # String -> MenuDefinition
var active_menu_stack: Array[String] = []
var current_menu: Control = null
var menu_container: Control = null
var is_transitioning: bool = false

# Settings
var current_settings: Dictionary = {
    "master_volume": 1.0,
    "music_volume": 1.0,
    "sfx_volume": 1.0,
    "fullscreen": false,
    "vsync": true,
    "resolution": Vector2i(1920, 1080),
    "language": "en",
    "difficulty": "normal",
    "mouse_sensitivity": 1.0,
    "controller_vibration": true
}

#endregion

func _ready() -> void:
    initialize_menu_system()
    setup_default_menus()
    print("UI Menu System initialized - Industry Grade")

func _process(_delta: float) -> void:
    handle_menu_input()

#region Initialization

func initialize_menu_system() -> void:
    # Create menu container
    menu_container = Control.new()
    menu_container.set_anchors_preset(Control.PRESET_FULL_RECT)
    menu_container.mouse_filter = Control.MOUSE_FILTER_IGNORE
    add_child(menu_container)
    
    # Load settings
    load_settings()

func setup_default_menus() -> void:
    # Register common menu types
    register_menu("main_menu", "", true, true, false)
    register_menu("pause_menu", "", true, true, true)
    register_menu("options_menu", "", true, true, true)
    register_menu("confirm_dialog", "", false, true, false)

func load_settings() -> void:
    var config = ConfigFile.new()
    var err = config.load("user://settings.cfg")
    
    if err == OK:
        for key in current_settings.keys():
            if config.has_section_key("settings", key):
                current_settings[key] = config.get_value("settings", key)
        apply_all_settings()

func save_settings() -> void:
    var config = ConfigFile.new()
    for key in current_settings.keys():
        config.set_value("settings", key, current_settings[key])
    config.save("user://settings.cfg")

#endregion

#region Menu Registration

func register_menu(menu_name: String, scene_path: String, fullscreen: bool = true, 
                   blocks_input: bool = true, can_pause: bool = false) -> void:
    var menu_def = MenuDefinition.new()
    menu_def.menu_name = menu_name
    menu_def.scene_path = scene_path
    menu_def.is_fullscreen = fullscreen
    menu_def.blocks_input = blocks_input
    menu_def.can_pause = can_pause
    
    registered_menus[menu_name] = menu_def

func unregister_menu(menu_name: String) -> void:
    if registered_menus.has(menu_name):
        var menu_def = registered_menus[menu_name]
        if menu_def.scene_instance:
            menu_def.scene_instance.queue_free()
        registered_menus.erase(menu_name)

#endregion

#region Menu Opening/Closing

func open_menu(menu_name: String, clear_stack: bool = false) -> void:
    if is_transitioning:
        return
    
    if not registered_menus.has(menu_name):
        push_error("Menu not registered: " + menu_name)
        return
    
    if clear_stack:
        close_all_menus()
    
    var menu_def = registered_menus[menu_name]
    
    # Load or get scene
    if not menu_def.scene_instance:
        if menu_def.scene_path.is_empty():
            menu_def.scene_instance = create_default_menu(menu_name)
        else:
            var scene = load(menu_def.scene_path)
            menu_def.scene_instance = scene.instantiate()
    
    # Pause game if needed
    if menu_def.can_pause and pause_game_on_menu:
        get_tree().paused = true
    
    # Add to stack
    active_menu_stack.append(menu_name)
    
    # Show menu with transition
    await show_menu_with_transition(menu_def.scene_instance, menu_name)
    
    current_menu = menu_def.scene_instance
    menu_opened.emit(menu_name)

func close_menu(menu_name: String = "") -> void:
    if is_transitioning:
        return
    
    var target_menu = menu_name if not menu_name.is_empty() else get_current_menu_name()
    
    if target_menu.is_empty():
        return
    
    if not registered_menus.has(target_menu):
        return
    
    var menu_def = registered_menus[target_menu]
    
    # Remove from stack
    var index = active_menu_stack.find(target_menu)
    if index >= 0:
        active_menu_stack.remove_at(index)
    
    # Hide menu with transition
    if menu_def.scene_instance:
        await hide_menu_with_transition(menu_def.scene_instance, target_menu)
    
    # Update current menu
    if active_menu_stack.is_empty():
        current_menu = null
        if pause_game_on_menu:
            get_tree().paused = false
    else:
        var prev_menu_name = active_menu_stack[-1]
        current_menu = registered_menus[prev_menu_name].scene_instance
    
    menu_closed.emit(target_menu)

func close_all_menus() -> void:
    while not active_menu_stack.is_empty():
        var menu_name = active_menu_stack[-1]
        await close_menu(menu_name)

func toggle_menu(menu_name: String) -> void:
    if is_menu_open(menu_name):
        close_menu(menu_name)
    else:
        open_menu(menu_name)

#endregion

#region Menu Transitions

func show_menu_with_transition(menu: Control, menu_name: String) -> void:
    is_transitioning = true
    
    if not menu.get_parent():
        menu_container.add_child(menu)
    
    menu.modulate.a = 0.0
    menu.visible = true
    
    var tween = create_tween()
    tween.tween_property(menu, "modulate:a", 1.0, default_transition_duration)
    await tween.finished
    
    is_transitioning = false
    menu_transition_completed.emit(menu_name)

func hide_menu_with_transition(menu: Control, menu_name: String) -> void:
    is_transitioning = true
    
    var tween = create_tween()
    tween.tween_property(menu, "modulate:a", 0.0, default_transition_duration)
    await tween.finished
    
    menu.visible = false
    is_transitioning = false

func transition_to_menu(from_menu: String, to_menu: String) -> void:
    menu_transition_started.emit(from_menu, to_menu)
    await close_menu(from_menu)
    await open_menu(to_menu)

#endregion

#region Menu Creation

func create_default_menu(menu_name: String) -> Control:
    var panel = Panel.new()
    panel.set_anchors_preset(Control.PRESET_CENTER)
    panel.custom_minimum_size = Vector2(400, 300)
    
    var vbox = VBoxContainer.new()
    vbox.set_anchors_preset(Control.PRESET_FULL_RECT)
    panel.add_child(vbox)
    
    var title = Label.new()
    title.text = menu_name.capitalize()
    title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    vbox.add_child(title)
    
    return panel

func create_main_menu_ui() -> Control:
    var menu = Control.new()
    menu.set_anchors_preset(Control.PRESET_FULL_RECT)
    
    var panel = Panel.new()
    panel.set_anchors_preset(Control.PRESET_CENTER)
    panel.custom_minimum_size = Vector2(400, 500)
    menu.add_child(panel)
    
    var vbox = VBoxContainer.new()
    vbox.set_anchors_preset(Control.PRESET_FULL_RECT)
    vbox.add_theme_constant_override("separation", 10)
    panel.add_child(vbox)
    
    # Title
    var title = Label.new()
    title.text = "MAIN MENU"
    title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    title.add_theme_font_size_override("font_size", 32)
    vbox.add_child(title)
    
    vbox.add_child(VSeparator.new())
    
    # Buttons
    var buttons = ["New Game", "Continue", "Options", "Credits", "Quit"]
    for btn_text in buttons:
        var button = Button.new()
        button.text = btn_text
        button.custom_minimum_size.y = 50
        vbox.add_child(button)
    
    return menu

func create_pause_menu_ui() -> Control:
    var menu = Control.new()
    menu.set_anchors_preset(Control.PRESET_FULL_RECT)
    
    # Dark overlay
    var overlay = ColorRect.new()
    overlay.color = Color(0, 0, 0, 0.7)
    overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
    menu.add_child(overlay)
    
    var panel = Panel.new()
    panel.set_anchors_preset(Control.PRESET_CENTER)
    panel.custom_minimum_size = Vector2(300, 400)
    menu.add_child(panel)
    
    var vbox = VBoxContainer.new()
    vbox.set_anchors_preset(Control.PRESET_FULL_RECT)
    vbox.add_theme_constant_override("separation", 10)
    panel.add_child(vbox)
    
    var title = Label.new()
    title.text = "PAUSED"
    title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    title.add_theme_font_size_override("font_size", 28)
    vbox.add_child(title)
    
    var buttons = ["Resume", "Options", "Main Menu", "Quit"]
    for btn_text in buttons:
        var button = Button.new()
        button.text = btn_text
        button.custom_minimum_size.y = 50
        vbox.add_child(button)
    
    return menu

#endregion

#region Menu Input

func handle_menu_input() -> void:
    if not current_menu or is_transitioning:
        return
    
    # Escape/Back to close menu
    if Input.is_action_just_pressed("ui_cancel"):
        if not active_menu_stack.is_empty():
            close_menu()

#endregion

#region Settings Management

func set_setting(setting_name: String, value: Variant) -> void:
    if current_settings.has(setting_name):
        current_settings[setting_name] = value
        apply_setting(setting_name, value)
        settings_changed.emit(setting_name, value)
        save_settings()

func get_setting(setting_name: String) -> Variant:
    return current_settings.get(setting_name, null)

func apply_setting(setting_name: String, value: Variant) -> void:
    match setting_name:
        "master_volume":
            AudioServer.set_bus_volume_db(0, linear_to_db(value))
        "music_volume":
            var music_bus = AudioServer.get_bus_index("Music")
            if music_bus >= 0:
                AudioServer.set_bus_volume_db(music_bus, linear_to_db(value))
        "sfx_volume":
            var sfx_bus = AudioServer.get_bus_index("SFX")
            if sfx_bus >= 0:
                AudioServer.set_bus_volume_db(sfx_bus, linear_to_db(value))
        "fullscreen":
            if value:
                DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
            else:
                DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
        "vsync":
            if value:
                DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED)
            else:
                DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
        "resolution":
            DisplayServer.window_set_size(value)

func apply_all_settings() -> void:
    for key in current_settings.keys():
        apply_setting(key, current_settings[key])

func reset_settings_to_default() -> void:
    current_settings = {
        "master_volume": 1.0,
        "music_volume": 1.0,
        "sfx_volume": 1.0,
        "fullscreen": false,
        "vsync": true,
        "resolution": Vector2i(1920, 1080),
        "language": "en",
        "difficulty": "normal",
        "mouse_sensitivity": 1.0,
        "controller_vibration": true
    }
    apply_all_settings()
    save_settings()

#endregion

#region Utility

func is_menu_open(menu_name: String = "") -> bool:
    if menu_name.is_empty():
        return not active_menu_stack.is_empty()
    return active_menu_stack.has(menu_name)

func get_current_menu_name() -> String:
    if active_menu_stack.is_empty():
        return ""
    return active_menu_stack[-1]

func is_any_menu_open() -> bool:
    return not active_menu_stack.is_empty()

func get_menu_stack() -> Array[String]:
    return active_menu_stack.duplicate()

#endregion
