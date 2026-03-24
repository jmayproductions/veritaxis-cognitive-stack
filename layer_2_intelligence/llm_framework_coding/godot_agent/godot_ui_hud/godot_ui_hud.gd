extends CanvasLayer
## Godot UI HUD System - Industry Grade
## Complete HUD management - health bars, stamina, minimaps, crosshairs, notifications, ammo counters

class_name UIHUDSystem

#region Data Classes

class HealthBarConfig:
    var max_value: float = 100.0
    var current_value: float = 100.0
    var show_text: bool = true
    var animate_changes: bool = true
    var color_healthy: Color = Color.GREEN
    var color_warning: Color = Color.YELLOW
    var color_critical: Color = Color.RED
    var warning_threshold: float = 0.5
    var critical_threshold: float = 0.25

class MinimapConfig:
    var world_size: Vector2 = Vector2(1000, 1000)
    var minimap_size: Vector2 = Vector2(200, 200)
    var zoom_level: float = 1.0
    var show_player: bool = true
    var show_enemies: bool = true
    var show_objectives: bool = true
    var rotate_with_player: bool = true

class HUDElement:
    var element_name: String = ""
    var control: Control = null
    var visible: bool = true
    var position_preset: String = "top_left"  # top_left, top_right, bottom_left, bottom_right, center
    var fade_duration: float = 0.3

class NotificationData:
    var message: String = ""
    var duration: float = 3.0
    var icon: Texture2D = null
    var color: Color = Color.WHITE

#endregion

#region Signals

signal health_changed(current: float, max_value: float)
signal stamina_changed(current: float, max_value: float)
signal ammo_changed(current: int, reserve: int)
signal score_changed(new_score: int)
signal hud_element_shown(element_name: String)
signal hud_element_hidden(element_name: String)
signal notification_displayed(message: String)
signal minimap_marker_added(marker_id: String, position: Vector2)
signal minimap_marker_removed(marker_id: String)

#endregion

#region Properties

@export var enable_health_bar: bool = true
@export var enable_stamina_bar: bool = true
@export var enable_minimap: bool = true
@export var enable_crosshair: bool = true
@export var enable_ammo_counter: bool = true
@export var notification_queue_size: int = 5

var hud_elements: Dictionary = {}  # String -> HUDElement
var health_bar: ProgressBar = null
var stamina_bar: ProgressBar = null
var minimap: Control = null
var crosshair: Control = null
var ammo_label: Label = null
var score_label: Label = null
var notification_container: VBoxContainer = null

# Health/Stamina
var health_config: HealthBarConfig = HealthBarConfig.new()
var stamina_config: HealthBarConfig = HealthBarConfig.new()

# Minimap
var minimap_config: MinimapConfig = MinimapConfig.new()
var minimap_markers: Dictionary = {}  # String -> Control
var minimap_player_marker: Control = null

# Notifications
var notification_queue: Array[NotificationData] = []
var active_notifications: Array[Control] = []

# Stats
var current_score: int = 0
var current_ammo: int = 30
var reserve_ammo: int = 90

#endregion

func _ready() -> void:
    initialize_hud()
    print("UI HUD System initialized - Industry Grade")

func _process(_delta: float) -> void:
    update_minimap()

#region Initialization

func initialize_hud() -> void:
    # Create main HUD container
    var hud_container = Control.new()
    hud_container.set_anchors_preset(Control.PRESET_FULL_RECT)
    hud_container.mouse_filter = Control.MOUSE_FILTER_IGNORE
    add_child(hud_container)
    
    if enable_health_bar:
        create_health_bar(hud_container)
    
    if enable_stamina_bar:
        create_stamina_bar(hud_container)
    
    if enable_minimap:
        create_minimap(hud_container)
    
    if enable_crosshair:
        create_crosshair(hud_container)
    
    if enable_ammo_counter:
        create_ammo_counter(hud_container)
    
    create_score_display(hud_container)
    create_notification_system(hud_container)

#endregion

#region Health Bar

func create_health_bar(parent: Control) -> void:
    var container = MarginContainer.new()
    container.set_anchors_preset(Control.PRESET_TOP_LEFT)
    container.add_theme_constant_override("margin_left", 20)
    container.add_theme_constant_override("margin_top", 20)
    parent.add_child(container)
    
    var vbox = VBoxContainer.new()
    container.add_child(vbox)
    
    var label = Label.new()
    label.text = "Health"
    vbox.add_child(label)
    
    health_bar = ProgressBar.new()
    health_bar.custom_minimum_size = Vector2(200, 30)
    health_bar.max_value = health_config.max_value
    health_bar.value = health_config.current_value
    health_bar.show_percentage = health_config.show_text
    vbox.add_child(health_bar)
    
    update_health_bar_color()
    
    var element = HUDElement.new()
    element.element_name = "health_bar"
    element.control = container
    hud_elements["health_bar"] = element

func set_health(current: float, max_value: float = -1.0) -> void:
    if max_value > 0:
        health_config.max_value = max_value
        if health_bar:
            health_bar.max_value = max_value
    
    health_config.current_value = clamp(current, 0, health_config.max_value)
    
    if health_bar:
        if health_config.animate_changes:
            var tween = create_tween()
            tween.tween_property(health_bar, "value", health_config.current_value, 0.3)
        else:
            health_bar.value = health_config.current_value
        
        update_health_bar_color()
    
    health_changed.emit(health_config.current_value, health_config.max_value)

func update_health_bar_color() -> void:
    if not health_bar:
        return
    
    var percentage = health_config.current_value / health_config.max_value
    var color: Color
    
    if percentage <= health_config.critical_threshold:
        color = health_config.color_critical
    elif percentage <= health_config.warning_threshold:
        color = health_config.color_warning
    else:
        color = health_config.color_healthy
    
    # Apply color through style override (simplified)
    var style = StyleBoxFlat.new()
    style.bg_color = color
    health_bar.add_theme_stylebox_override("fill", style)

#endregion

#region Stamina Bar

func create_stamina_bar(parent: Control) -> void:
    var container = MarginContainer.new()
    container.set_anchors_preset(Control.PRESET_TOP_LEFT)
    container.add_theme_constant_override("margin_left", 20)
    container.add_theme_constant_override("margin_top", 80)
    parent.add_child(container)
    
    var vbox = VBoxContainer.new()
    container.add_child(vbox)
    
    var label = Label.new()
    label.text = "Stamina"
    vbox.add_child(label)
    
    stamina_bar = ProgressBar.new()
    stamina_bar.custom_minimum_size = Vector2(200, 25)
    stamina_bar.max_value = stamina_config.max_value
    stamina_bar.value = stamina_config.current_value
    stamina_bar.show_percentage = false
    vbox.add_child(stamina_bar)
    
    var style = StyleBoxFlat.new()
    style.bg_color = Color.CYAN
    stamina_bar.add_theme_stylebox_override("fill", style)
    
    var element = HUDElement.new()
    element.element_name = "stamina_bar"
    element.control = container
    hud_elements["stamina_bar"] = element

func set_stamina(current: float, max_value: float = -1.0) -> void:
    if max_value > 0:
        stamina_config.max_value = max_value
        if stamina_bar:
            stamina_bar.max_value = max_value
    
    stamina_config.current_value = clamp(current, 0, stamina_config.max_value)
    
    if stamina_bar:
        if stamina_config.animate_changes:
            var tween = create_tween()
            tween.tween_property(stamina_bar, "value", stamina_config.current_value, 0.2)
        else:
            stamina_bar.value = stamina_config.current_value
    
    stamina_changed.emit(stamina_config.current_value, stamina_config.max_value)

#endregion

#region Minimap

func create_minimap(parent: Control) -> void:
    var container = MarginContainer.new()
    container.set_anchors_preset(Control.PRESET_TOP_RIGHT)
    container.add_theme_constant_override("margin_right", 20)
    container.add_theme_constant_override("margin_top", 20)
    parent.add_child(container)
    
    minimap = Control.new()
    minimap.custom_minimum_size = minimap_config.minimap_size
    container.add_child(minimap)
    
    # Background
    var bg = ColorRect.new()
    bg.color = Color(0.1, 0.1, 0.1, 0.8)
    bg.set_anchors_preset(Control.PRESET_FULL_RECT)
    minimap.add_child(bg)
    
    # Border
    var border = ReferenceRect.new()
    border.border_color = Color.WHITE
    border.border_width = 2.0
    border.set_anchors_preset(Control.PRESET_FULL_RECT)
    minimap.add_child(border)
    
    # Player marker
    if minimap_config.show_player:
        minimap_player_marker = ColorRect.new()
        minimap_player_marker.color = Color.GREEN
        minimap_player_marker.custom_minimum_size = Vector2(8, 8)
        minimap_player_marker.position = minimap_config.minimap_size / 2 - Vector2(4, 4)
        minimap.add_child(minimap_player_marker)
    
    var element = HUDElement.new()
    element.element_name = "minimap"
    element.control = container
    hud_elements["minimap"] = element

func add_minimap_marker(marker_id: String, world_position: Vector2, color: Color = Color.RED, size: float = 6.0) -> void:
    if not minimap:
        return
    
    var marker = ColorRect.new()
    marker.color = color
    marker.custom_minimum_size = Vector2(size, size)
    minimap.add_child(marker)
    
    minimap_markers[marker_id] = marker
    update_minimap_marker(marker_id, world_position)
    minimap_marker_added.emit(marker_id, world_position)

func update_minimap_marker(marker_id: String, world_position: Vector2) -> void:
    if not minimap_markers.has(marker_id):
        return
    
    var marker = minimap_markers[marker_id]
    var minimap_pos = world_to_minimap_position(world_position)
    marker.position = minimap_pos - marker.custom_minimum_size / 2

func remove_minimap_marker(marker_id: String) -> void:
    if minimap_markers.has(marker_id):
        minimap_markers[marker_id].queue_free()
        minimap_markers.erase(marker_id)
        minimap_marker_removed.emit(marker_id)

func world_to_minimap_position(world_pos: Vector2) -> Vector2:
    var normalized = world_pos / minimap_config.world_size
    return normalized * minimap_config.minimap_size

func update_minimap() -> void:
    if not minimap or not minimap_config.rotate_with_player:
        return
    # Rotation logic would go here if player rotation tracking is implemented

#endregion

#region Crosshair

func create_crosshair(parent: Control) -> void:
    crosshair = Control.new()
    crosshair.set_anchors_preset(Control.PRESET_CENTER)
    parent.add_child(crosshair)
    
    # Simple crosshair - 4 lines
    var size = 20.0
    var thickness = 2.0
    var gap = 5.0
    
    # Top
    var top = ColorRect.new()
    top.color = Color.WHITE
    top.size = Vector2(thickness, size)
    top.position = Vector2(-thickness/2, -gap - size)
    crosshair.add_child(top)
    
    # Bottom
    var bottom = ColorRect.new()
    bottom.color = Color.WHITE
    bottom.size = Vector2(thickness, size)
    bottom.position = Vector2(-thickness/2, gap)
    crosshair.add_child(bottom)
    
    # Left
    var left = ColorRect.new()
    left.color = Color.WHITE
    left.size = Vector2(size, thickness)
    left.position = Vector2(-gap - size, -thickness/2)
    crosshair.add_child(left)
    
    # Right
    var right = ColorRect.new()
    right.color = Color.WHITE
    right.size = Vector2(size, thickness)
    right.position = Vector2(gap, -thickness/2)
    crosshair.add_child(right)
    
    var element = HUDElement.new()
    element.element_name = "crosshair"
    element.control = crosshair
    hud_elements["crosshair"] = element

func set_crosshair_color(color: Color) -> void:
    if not crosshair:
        return
    for child in crosshair.get_children():
        if child is ColorRect:
            child.color = color

func set_crosshair_spread(spread: float) -> void:
    if not crosshair:
        return
    var gap = 5.0 + spread
    var children = crosshair.get_children()
    if children.size() >= 4:
        children[0].position.y = -gap - children[0].size.y  # Top
        children[1].position.y = gap  # Bottom
        children[2].position.x = -gap - children[2].size.x  # Left
        children[3].position.x = gap  # Right

#endregion

#region Ammo Counter

func create_ammo_counter(parent: Control) -> void:
    var container = MarginContainer.new()
    container.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
    container.add_theme_constant_override("margin_right", 20)
    container.add_theme_constant_override("margin_bottom", 20)
    parent.add_child(container)
    
    ammo_label = Label.new()
    ammo_label.text = "%d / %d" % [current_ammo, reserve_ammo]
    ammo_label.add_theme_font_size_override("font_size", 32)
    container.add_child(ammo_label)
    
    var element = HUDElement.new()
    element.element_name = "ammo_counter"
    element.control = container
    hud_elements["ammo_counter"] = element

func set_ammo(current: int, reserve: int = -1) -> void:
    current_ammo = current
    if reserve >= 0:
        reserve_ammo = reserve
    
    if ammo_label:
        ammo_label.text = "%d / %d" % [current_ammo, reserve_ammo]
    
    ammo_changed.emit(current_ammo, reserve_ammo)

#endregion

#region Score Display

func create_score_display(parent: Control) -> void:
    var container = MarginContainer.new()
    container.set_anchors_preset(Control.PRESET_TOP_RIGHT)
    container.add_theme_constant_override("margin_right", 20)
    container.add_theme_constant_override("margin_top", 250)
    parent.add_child(container)
    
    var vbox = VBoxContainer.new()
    container.add_child(vbox)
    
    var label = Label.new()
    label.text = "Score"
    vbox.add_child(label)
    
    score_label = Label.new()
    score_label.text = "0"
    score_label.add_theme_font_size_override("font_size", 24)
    vbox.add_child(score_label)
    
    var element = HUDElement.new()
    element.element_name = "score"
    element.control = container
    hud_elements["score"] = element

func set_score(score: int) -> void:
    current_score = score
    if score_label:
        score_label.text = str(current_score)
    score_changed.emit(current_score)

func add_score(amount: int) -> void:
    set_score(current_score + amount)

#endregion

#region Notification System

func create_notification_system(parent: Control) -> void:
    var container = MarginContainer.new()
    container.set_anchors_preset(Control.PRESET_TOP_LEFT)
    container.add_theme_constant_override("margin_left", 250)
    container.add_theme_constant_override("margin_top", 20)
    parent.add_child(container)
    
    notification_container = VBoxContainer.new()
    notification_container.add_theme_constant_override("separation", 5)
    container.add_child(notification_container)

func show_notification(message: String, duration: float = 3.0, color: Color = Color.WHITE) -> void:
    var notif_data = NotificationData.new()
    notif_data.message = message
    notif_data.duration = duration
    notif_data.color = color
    
    notification_queue.append(notif_data)
    process_notification_queue()
    notification_displayed.emit(message)

func process_notification_queue() -> void:
    while notification_queue.size() > 0 and active_notifications.size() < notification_queue_size:
        var notif_data = notification_queue.pop_front()
        display_notification(notif_data)

func display_notification(notif_data: NotificationData) -> void:
    var panel = PanelContainer.new()
    panel.modulate.a = 0.0
    
    var label = Label.new()
    label.text = notif_data.message
    label.modulate = notif_data.color
    panel.add_child(label)
    
    notification_container.add_child(panel)
    active_notifications.append(panel)
    
    # Fade in
    var tween = create_tween()
    tween.tween_property(panel, "modulate:a", 1.0, 0.3)
    
    # Wait and fade out
    await get_tree().create_timer(notif_data.duration).timeout
    
    tween = create_tween()
    tween.tween_property(panel, "modulate:a", 0.0, 0.3)
    await tween.finished
    
    active_notifications.erase(panel)
    panel.queue_free()
    
    process_notification_queue()

#endregion

#region HUD Element Management

func show_hud_element(element_name: String) -> void:
    if hud_elements.has(element_name):
        var element = hud_elements[element_name]
        element.control.visible = true
        element.visible = true
        hud_element_shown.emit(element_name)

func hide_hud_element(element_name: String) -> void:
    if hud_elements.has(element_name):
        var element = hud_elements[element_name]
        element.control.visible = false
        element.visible = false
        hud_element_hidden.emit(element_name)

func toggle_hud_element(element_name: String) -> void:
    if hud_elements.has(element_name):
        var element = hud_elements[element_name]
        if element.visible:
            hide_hud_element(element_name)
        else:
            show_hud_element(element_name)

func fade_hud_element(element_name: String, fade_in: bool, duration: float = 0.3) -> void:
    if hud_elements.has(element_name):
        var element = hud_elements[element_name]
        var target_alpha = 1.0 if fade_in else 0.0
        var tween = create_tween()
        tween.tween_property(element.control, "modulate:a", target_alpha, duration)

#endregion

#region Utility

func clear_all_notifications() -> void:
    for notif in active_notifications:
        notif.queue_free()
    active_notifications.clear()
    notification_queue.clear()

func reset_hud() -> void:
    set_health(health_config.max_value)
    set_stamina(stamina_config.max_value)
    set_score(0)
    set_ammo(30, 90)
    clear_all_notifications()

#endregion
