extends CanvasLayer
## Godot UI Notifications System - Industry Grade
## Complete notification management - toasts, achievements, alerts, banners, progress indicators

class_name UINotificationsSystem

#region Data Classes

class Notification:
    var id: String = ""
    var message: String = ""
    var title: String = ""
    var type: String = "info"  # info, success, warning, error, achievement
    var duration: float = 3.0
    var icon: Texture2D = null
    var priority: int = 0
    var dismissible: bool = true
    var progress: float = -1.0  # -1 = no progress bar
    var callback: Callable = Callable()
    var custom_data: Dictionary = {}

class AchievementData:
    var achievement_id: String = ""
    var title: String = ""
    var description: String = ""
    var icon: Texture2D = null
    var points: int = 0
    var rarity: String = "common"  # common, rare, epic, legendary

class BannerData:
    var message: String = ""
    var background_color: Color = Color(0.2, 0.2, 0.2, 0.9)
    var text_color: Color = Color.WHITE
    var duration: float = 5.0
    var position: String = "top"  # top, bottom

#endregion

#region Signals

signal notification_shown(notification_id: String)
signal notification_dismissed(notification_id: String)
signal notification_clicked(notification_id: String)
signal achievement_unlocked(achievement_id: String)
signal banner_displayed(message: String)
signal progress_notification_updated(notification_id: String, progress: float)

#endregion

#region Properties

@export var max_visible_notifications: int = 5
@export var default_notification_duration: float = 3.0
@export var notification_spacing: float = 10.0
@export var enable_sound_effects: bool = true
@export var notification_position: String = "top_right"  # top_left, top_right, bottom_left, bottom_right

var notification_queue: Array[Notification] = []
var active_notifications: Array[Control] = []
var notification_container: VBoxContainer = null
var banner_container: Control = null
var achievement_container: Control = null

# Notification types with colors
var notification_colors: Dictionary = {
    "info": Color(0.2, 0.5, 0.8, 0.95),
    "success": Color(0.2, 0.7, 0.3, 0.95),
    "warning": Color(0.9, 0.7, 0.2, 0.95),
    "error": Color(0.8, 0.2, 0.2, 0.95),
    "achievement": Color(0.7, 0.5, 0.9, 0.95)
}

var next_notification_id: int = 0

#endregion

func _ready() -> void:
    initialize_notification_system()
    print("UI Notifications System initialized - Industry Grade")

#region Initialization

func initialize_notification_system() -> void:
    # Main container
    var main_container = Control.new()
    main_container.set_anchors_preset(Control.PRESET_FULL_RECT)
    main_container.mouse_filter = Control.MOUSE_FILTER_IGNORE
    add_child(main_container)
    
    # Notification container (based on position)
    create_notification_container(main_container)
    
    # Banner container (top/bottom)
    create_banner_container(main_container)
    
    # Achievement container (center)
    create_achievement_container(main_container)

func create_notification_container(parent: Control) -> void:
    var margin = MarginContainer.new()
    
    # Position based on settings
    match notification_position:
        "top_right":
            margin.set_anchors_preset(Control.PRESET_TOP_RIGHT)
            margin.add_theme_constant_override("margin_right", 20)
            margin.add_theme_constant_override("margin_top", 20)
        "top_left":
            margin.set_anchors_preset(Control.PRESET_TOP_LEFT)
            margin.add_theme_constant_override("margin_left", 20)
            margin.add_theme_constant_override("margin_top", 20)
        "bottom_right":
            margin.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
            margin.add_theme_constant_override("margin_right", 20)
            margin.add_theme_constant_override("margin_bottom", 20)
        "bottom_left":
            margin.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
            margin.add_theme_constant_override("margin_left", 20)
            margin.add_theme_constant_override("margin_bottom", 20)
    
    parent.add_child(margin)
    
    notification_container = VBoxContainer.new()
    notification_container.add_theme_constant_override("separation", int(notification_spacing))
    margin.add_child(notification_container)

func create_banner_container(parent: Control) -> void:
    banner_container = Control.new()
    banner_container.set_anchors_preset(Control.PRESET_TOP_WIDE)
    banner_container.mouse_filter = Control.MOUSE_FILTER_IGNORE
    parent.add_child(banner_container)

func create_achievement_container(parent: Control) -> void:
    achievement_container = Control.new()
    achievement_container.set_anchors_preset(Control.PRESET_CENTER)
    achievement_container.mouse_filter = Control.MOUSE_FILTER_IGNORE
    parent.add_child(achievement_container)

#endregion

#region Toast Notifications

func show_notification(message: String, type: String = "info", duration: float = -1.0, 
                       title: String = "", icon: Texture2D = null) -> String:
    var notif = Notification.new()
    notif.id = "notif_" + str(next_notification_id)
    next_notification_id += 1
    notif.message = message
    notif.type = type
    notif.duration = duration if duration > 0 else default_notification_duration
    notif.title = title
    notif.icon = icon
    
    notification_queue.append(notif)
    process_notification_queue()
    
    return notif.id

func show_info(message: String, duration: float = -1.0) -> String:
    return show_notification(message, "info", duration)

func show_success(message: String, duration: float = -1.0) -> String:
    return show_notification(message, "success", duration)

func show_warning(message: String, duration: float = -1.0) -> String:
    return show_notification(message, "warning", duration)

func show_error(message: String, duration: float = -1.0) -> String:
    return show_notification(message, "error", duration)

func process_notification_queue() -> void:
    while notification_queue.size() > 0 and active_notifications.size() < max_visible_notifications:
        var notif = notification_queue.pop_front()
        display_notification(notif)

func display_notification(notif: Notification) -> void:
    var panel = create_notification_panel(notif)
    
    notification_container.add_child(panel)
    active_notifications.append(panel)
    
    # Animate in
    panel.modulate.a = 0.0
    panel.scale = Vector2(0.8, 0.8)
    
    var tween = create_tween()
    tween.set_parallel(true)
    tween.tween_property(panel, "modulate:a", 1.0, 0.3)
    tween.tween_property(panel, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
    
    notification_shown.emit(notif.id)
    
    # Auto-dismiss
    if notif.duration > 0:
        await get_tree().create_timer(notif.duration).timeout
        dismiss_notification_panel(panel, notif.id)

func create_notification_panel(notif: Notification) -> Control:
    var panel = PanelContainer.new()
    panel.custom_minimum_size = Vector2(300, 0)
    
    # Style
    var style = StyleBoxFlat.new()
    style.bg_color = notification_colors.get(notif.type, notification_colors["info"])
    style.corner_radius_top_left = 8
    style.corner_radius_top_right = 8
    style.corner_radius_bottom_left = 8
    style.corner_radius_bottom_right = 8
    style.content_margin_left = 15
    style.content_margin_right = 15
    style.content_margin_top = 10
    style.content_margin_bottom = 10
    panel.add_theme_stylebox_override("panel", style)
    
    var hbox = HBoxContainer.new()
    hbox.add_theme_constant_override("separation", 10)
    panel.add_child(hbox)
    
    # Icon
    if notif.icon:
        var icon_rect = TextureRect.new()
        icon_rect.texture = notif.icon
        icon_rect.custom_minimum_size = Vector2(32, 32)
        icon_rect.expand_mode = TextureRect.EXPAND_FIT_WIDTH_PROPORTIONAL
        hbox.add_child(icon_rect)
    
    # Text content
    var vbox = VBoxContainer.new()
    vbox.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    hbox.add_child(vbox)
    
    if not notif.title.is_empty():
        var title_label = Label.new()
        title_label.text = notif.title
        title_label.add_theme_font_size_override("font_size", 16)
        vbox.add_child(title_label)
    
    var message_label = Label.new()
    message_label.text = notif.message
    message_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    vbox.add_child(message_label)
    
    # Progress bar
    if notif.progress >= 0:
        var progress_bar = ProgressBar.new()
        progress_bar.custom_minimum_size = Vector2(0, 20)
        progress_bar.value = notif.progress * 100
        vbox.add_child(progress_bar)
        panel.set_meta("progress_bar", progress_bar)
    
    # Dismiss button
    if notif.dismissible:
        var dismiss_btn = Button.new()
        dismiss_btn.text = "✕"
        dismiss_btn.custom_minimum_size = Vector2(30, 30)
        dismiss_btn.pressed.connect(func(): dismiss_notification_panel(panel, notif.id))
        hbox.add_child(dismiss_btn)
    
    # Store notification data
    panel.set_meta("notification_id", notif.id)
    panel.set_meta("notification_data", notif)
    
    # Click callback
    if notif.callback.is_valid():
        var click_detector = Button.new()
        click_detector.set_anchors_preset(Control.PRESET_FULL_RECT)
        click_detector.flat = true
        click_detector.pressed.connect(func(): 
            notif.callback.call()
            notification_clicked.emit(notif.id)
        )
        panel.add_child(click_detector)
        panel.move_child(click_detector, 0)
    
    return panel

func dismiss_notification_panel(panel: Control, notification_id: String) -> void:
    if not is_instance_valid(panel):
        return
    
    active_notifications.erase(panel)
    
    var tween = create_tween()
    tween.set_parallel(true)
    tween.tween_property(panel, "modulate:a", 0.0, 0.2)
    tween.tween_property(panel, "scale:x", 0.0, 0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
    await tween.finished
    
    panel.queue_free()
    notification_dismissed.emit(notification_id)
    
    process_notification_queue()

func update_notification_progress(notification_id: String, progress: float) -> void:
    for panel in active_notifications:
        if panel.get_meta("notification_id") == notification_id:
            if panel.has_meta("progress_bar"):
                var progress_bar = panel.get_meta("progress_bar")
                progress_bar.value = clamp(progress, 0.0, 1.0) * 100
            progress_notification_updated.emit(notification_id, progress)
            break

func dismiss_notification(notification_id: String) -> void:
    for panel in active_notifications:
        if panel.get_meta("notification_id") == notification_id:
            dismiss_notification_panel(panel, notification_id)
            break

#endregion

#region Achievement Notifications

func show_achievement(achievement: AchievementData) -> void:
    var panel = create_achievement_panel(achievement)
    achievement_container.add_child(panel)
    
    # Animate in from top
    panel.position.y = -200
    panel.modulate.a = 0.0
    
    var tween = create_tween()
    tween.set_parallel(true)
    tween.tween_property(panel, "position:y", 0, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
    tween.tween_property(panel, "modulate:a", 1.0, 0.3)
    
    achievement_unlocked.emit(achievement.achievement_id)
    
    # Hold and dismiss
    await get_tree().create_timer(4.0).timeout
    
    tween = create_tween()
    tween.set_parallel(true)
    tween.tween_property(panel, "position:y", -200, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
    tween.tween_property(panel, "modulate:a", 0.0, 0.3)
    await tween.finished
    
    panel.queue_free()

func create_achievement_panel(achievement: AchievementData) -> Control:
    var panel = PanelContainer.new()
    panel.custom_minimum_size = Vector2(400, 120)
    
    # Rarity colors
    var rarity_colors = {
        "common": Color(0.5, 0.5, 0.5, 0.95),
        "rare": Color(0.2, 0.5, 0.8, 0.95),
        "epic": Color(0.6, 0.2, 0.8, 0.95),
        "legendary": Color(0.9, 0.7, 0.2, 0.95)
    }
    
    var style = StyleBoxFlat.new()
    style.bg_color = rarity_colors.get(achievement.rarity, rarity_colors["common"])
    style.border_width_left = 4
    style.border_width_right = 4
    style.border_width_top = 4
    style.border_width_bottom = 4
    style.border_color = Color(1, 1, 1, 0.5)
    style.corner_radius_top_left = 10
    style.corner_radius_top_right = 10
    style.corner_radius_bottom_left = 10
    style.corner_radius_bottom_right = 10
    style.content_margin_left = 20
    style.content_margin_right = 20
    style.content_margin_top = 15
    style.content_margin_bottom = 15
    panel.add_theme_stylebox_override("panel", style)
    
    var hbox = HBoxContainer.new()
    hbox.add_theme_constant_override("separation", 15)
    panel.add_child(hbox)
    
    # Icon
    if achievement.icon:
        var icon_rect = TextureRect.new()
        icon_rect.texture = achievement.icon
        icon_rect.custom_minimum_size = Vector2(64, 64)
        icon_rect.expand_mode = TextureRect.EXPAND_FIT_WIDTH_PROPORTIONAL
        hbox.add_child(icon_rect)
    
    # Text
    var vbox = VBoxContainer.new()
    vbox.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    hbox.add_child(vbox)
    
    var header = Label.new()
    header.text = "Achievement Unlocked!"
    header.add_theme_font_size_override("font_size", 14)
    header.modulate = Color(1, 1, 1, 0.8)
    vbox.add_child(header)
    
    var title = Label.new()
    title.text = achievement.title
    title.add_theme_font_size_override("font_size", 20)
    vbox.add_child(title)
    
    var desc = Label.new()
    desc.text = achievement.description
    desc.add_theme_font_size_override("font_size", 12)
    desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    vbox.add_child(desc)
    
    if achievement.points > 0:
        var points = Label.new()
        points.text = "+" + str(achievement.points) + " points"
        points.add_theme_font_size_override("font_size", 14)
        points.modulate = Color(1, 0.9, 0.3)
        vbox.add_child(points)
    
    return panel

#endregion

#region Banner Notifications

func show_banner(message: String, duration: float = 5.0, position: String = "top", 
                 bg_color: Color = Color(0.2, 0.2, 0.2, 0.9)) -> void:
    var banner = create_banner(message, bg_color)
    
    # Position
    if position == "bottom":
        banner.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
    else:
        banner.set_anchors_preset(Control.PRESET_TOP_WIDE)
    
    banner_container.add_child(banner)
    
    # Slide in
    var start_y = -50.0 if position == "top" else 50.0
    banner.position.y = start_y
    
    var tween = create_tween()
    tween.tween_property(banner, "position:y", 0, 0.4).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
    
    banner_displayed.emit(message)
    
    # Hold and dismiss
    await get_tree().create_timer(duration).timeout
    
    tween = create_tween()
    tween.tween_property(banner, "position:y", start_y, 0.4).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
    await tween.finished
    
    banner.queue_free()

func create_banner(message: String, bg_color: Color) -> Control:
    var panel = Panel.new()
    panel.custom_minimum_size.y = 50
    
    var style = StyleBoxFlat.new()
    style.bg_color = bg_color
    panel.add_theme_stylebox_override("panel", style)
    
    var label = Label.new()
    label.text = message
    label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
    label.add_theme_font_size_override("font_size", 18)
    label.set_anchors_preset(Control.PRESET_FULL_RECT)
    panel.add_child(label)
    
    return panel

#endregion

#region Progress Notifications

func show_progress_notification(title: String, message: String, initial_progress: float = 0.0) -> String:
    var notif = Notification.new()
    notif.id = "progress_" + str(next_notification_id)
    next_notification_id += 1
    notif.title = title
    notif.message = message
    notif.type = "info"
    notif.duration = 0  # Persistent until dismissed
    notif.progress = initial_progress
    notif.dismissible = false
    
    display_notification(notif)
    return notif.id

#endregion

#region Utility

func clear_all_notifications() -> void:
    for panel in active_notifications.duplicate():
        var notif_id = panel.get_meta("notification_id")
        dismiss_notification_panel(panel, notif_id)
    notification_queue.clear()

func get_active_notification_count() -> int:
    return active_notifications.size()

func get_queued_notification_count() -> int:
    return notification_queue.size()

#endregion
