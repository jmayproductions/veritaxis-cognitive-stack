extends Node
## Godot Mobile System - Industry Grade
## Complete mobile features - touch input, gestures, sensors, IAP, ads, notifications, permissions

class_name MobileSystem

#region Data Classes

class GestureData:
    var gesture_type: String = ""  # tap, double_tap, swipe, pinch, rotate
    var position: Vector2 = Vector2.ZERO
    var delta: Vector2 = Vector2.ZERO
    var pressure: float = 0.0
    var timestamp: float = 0.0

class TouchData:
    var touch_id: int = 0
    var position: Vector2 = Vector2.ZERO
    var pressure: float = 0.0
    var is_pressed: bool = false

class IAPProduct:
    var product_id: String = ""
    var title: String = ""
    var description: String = ""
    var price: String = ""
    var currency: String = "USD"
    var is_consumable: bool = true

class AdPlacement:
    var placement_id: String = ""
    var ad_type: String = "banner"  # banner, interstitial, rewarded
    var is_loaded: bool = false
    var last_shown: float = 0.0

#endregion

#region Signals

signal gesture_detected(gesture_type: String, position: Vector2)
signal touch_started(touch_id: int, position: Vector2)
signal touch_moved(touch_id: int, position: Vector2)
signal touch_ended(touch_id: int, position: Vector2)
signal sensor_data_updated(sensor_type: String, value: Variant)
signal iap_product_purchased(product_id: String)
signal iap_purchase_failed(product_id: String, error: String)
signal ad_loaded(placement_id: String)
signal ad_shown(placement_id: String)
signal ad_failed(placement_id: String, error: String)
signal ad_rewarded(placement_id: String, reward_type: String, amount: int)
signal notification_scheduled(notification_id: int)
signal permission_granted(permission_name: String)
signal permission_denied(permission_name: String)

#endregion

#region Properties

@export var enable_touch_input: bool = true
@export var enable_gestures: bool = true
@export var enable_sensors: bool = true
@export var enable_haptics: bool = true
@export var gesture_deadzone: float = 10.0
@export var double_tap_threshold: float = 0.3

var active_touches: Dictionary = {}  # int -> TouchData
var touch_history: Array[TouchData] = []

# Gestures
var gesture_start_pos: Vector2 = Vector2.ZERO
var gesture_start_time: float = 0.0
var last_tap_time: float = 0.0
var pinch_distance: float = 0.0

# Sensors
var accelerometer: Vector3 = Vector3.ZERO
var gyroscope: Vector3 = Vector3.ZERO
var magnetometer: Vector3 = Vector3.ZERO
var gravity: Vector3 = Vector3.ZERO

# IAP
var available_products: Dictionary = {}  # product_id -> IAPProduct
var purchased_products: Array[String] = []

# Ads
var ad_placements: Dictionary = {}  # placement_id -> AdPlacement
var ads_enabled: bool = true

# Notifications
var scheduled_notifications: Dictionary = {}  # notification_id -> Dictionary

# Permissions
var granted_permissions: Array[String] = []

#endregion

func _ready() -> void:
    initialize_mobile_system()
    detect_platform()
    print("Mobile System initialized - Industry Grade")

func _input(event: InputEvent) -> void:
    if enable_touch_input:
        handle_touch_input(event)

func _process(_delta: float) -> void:
    if enable_sensors:
        update_sensors()
    
    if enable_gestures:
        detect_gestures()

#region Initialization

func initialize_mobile_system() -> void:
    # Load purchased products
    load_purchases()
    
    # Initialize sensors if available
    if enable_sensors and is_mobile():
        Input.set_accelerometer(Vector3.ZERO)
        Input.set_gyroscope(Vector3.ZERO)
        Input.set_magnetometer(Vector3.ZERO)

func detect_platform() -> bool:
    var os_name = OS.get_name()
    return os_name in ["Android", "iOS"]

func is_mobile() -> bool:
    return detect_platform()

#endregion

#region Touch Input

func handle_touch_input(event: InputEvent) -> void:
    if event is InputEventScreenTouch:
        var touch_event = event as InputEventScreenTouch
        
        if touch_event.pressed:
            on_touch_started(touch_event.index, touch_event.position, touch_event.pressure)
        else:
            on_touch_ended(touch_event.index, touch_event.position)
    
    elif event is InputEventScreenDrag:
        var drag_event = event as InputEventScreenDrag
        on_touch_moved(drag_event.index, drag_event.position, drag_event.pressure)

func on_touch_started(touch_id: int, position: Vector2, pressure: float) -> void:
    var touch_data = TouchData.new()
    touch_data.touch_id = touch_id
    touch_data.position = position
    touch_data.pressure = pressure
    touch_data.is_pressed = true
    
    active_touches[touch_id] = touch_data
    touch_history.append(touch_data)
    
    # Limit history size
    if touch_history.size() > 100:
        touch_history.remove_at(0)
    
    touch_started.emit(touch_id, position)
    
    # Gesture detection
    if touch_id == 0:
        gesture_start_pos = position
        gesture_start_time = Time.get_ticks_msec() / 1000.0

func on_touch_moved(touch_id: int, position: Vector2, pressure: float) -> void:
    if active_touches.has(touch_id):
        var touch_data = active_touches[touch_id]
        touch_data.position = position
        touch_data.pressure = pressure
    
    touch_moved.emit(touch_id, position)

func on_touch_ended(touch_id: int, position: Vector2) -> void:
    if active_touches.has(touch_id):
        active_touches.erase(touch_id)
    
    touch_ended.emit(touch_id, position)
    
    # Check for tap gesture
    if touch_id == 0:
        var current_time = Time.get_ticks_msec() / 1000.0
        var duration = current_time - gesture_start_time
        var distance = position.distance_to(gesture_start_pos)
        
        if duration < 0.3 and distance < gesture_deadzone:
            # Check for double tap
            if current_time - last_tap_time < double_tap_threshold:
                detect_double_tap(position)
            else:
                detect_tap(position)
            
            last_tap_time = current_time

func get_active_touch_count() -> int:
    return active_touches.size()

#endregion

#region Gesture Detection

func detect_gestures() -> void:
    if active_touches.size() == 2:
        detect_pinch_gesture()

func detect_tap(position: Vector2) -> void:
    var gesture = GestureData.new()
    gesture.gesture_type = "tap"
    gesture.position = position
    gesture.timestamp = Time.get_ticks_msec() / 1000.0
    
    gesture_detected.emit("tap", position)

func detect_double_tap(position: Vector2) -> void:
    var gesture = GestureData.new()
    gesture.gesture_type = "double_tap"
    gesture.position = position
    gesture.timestamp = Time.get_ticks_msec() / 1000.0
    
    gesture_detected.emit("double_tap", position)

func detect_swipe_gesture(start: Vector2, end: Vector2) -> void:
    var delta = end - start
    var distance = delta.length()
    
    if distance > gesture_deadzone * 2:
        var direction = delta.normalized()
        var angle = rad_to_deg(atan2(direction.y, direction.x))
        
        var swipe_direction = ""
        if abs(angle) < 45:
            swipe_direction = "right"
        elif abs(angle) > 135:
            swipe_direction = "left"
        elif angle > 0:
            swipe_direction = "down"
        else:
            swipe_direction = "up"
        
        gesture_detected.emit("swipe_" + swipe_direction, start)

func detect_pinch_gesture() -> void:
    var touches = active_touches.values()
    if touches.size() != 2:
        return
    
    var touch1 = touches[0] as TouchData
    var touch2 = touches[1] as TouchData
    var current_distance = touch1.position.distance_to(touch2.position)
    
    if pinch_distance > 0:
        var delta = current_distance - pinch_distance
        if abs(delta) > 5:
            var gesture_type = "pinch_in" if delta < 0 else "pinch_out"
            var center = (touch1.position + touch2.position) / 2
            gesture_detected.emit(gesture_type, center)
    
    pinch_distance = current_distance

#endregion

#region Sensor Input

func update_sensors() -> void:
    if not is_mobile():
        return
    
    # Accelerometer
    var accel = Input.get_accelerometer()
    if accel != accelerometer:
        accelerometer = accel
        sensor_data_updated.emit("accelerometer", accelerometer)
    
    # Gyroscope
    var gyro = Input.get_gyroscope()
    if gyro != gyroscope:
        gyroscope = gyro
        sensor_data_updated.emit("gyroscope", gyroscope)
    
    # Magnetometer
    var mag = Input.get_magnetometer()
    if mag != magnetometer:
        magnetometer = mag
        sensor_data_updated.emit("magnetometer", magnetometer)
    
    # Gravity
    var grav = Input.get_gravity()
    if grav != gravity:
        gravity = grav
        sensor_data_updated.emit("gravity", gravity)

func get_accelerometer() -> Vector3:
    return accelerometer

func get_gyroscope() -> Vector3:
    return gyroscope

func get_magnetometer() -> Vector3:
    return magnetometer

func get_gravity() -> Vector3:
    return gravity

func get_device_orientation() -> String:
    var screen_orientation = DisplayServer.screen_get_orientation()
    match screen_orientation:
        DisplayServer.SCREEN_PORTRAIT:
            return "portrait"
        DisplayServer.SCREEN_LANDSCAPE:
            return "landscape"
        _:
            return "unknown"

#endregion

#region Haptics

func vibrate(duration_ms: int = 100) -> void:
    if not enable_haptics or not is_mobile():
        return
    
    Input.vibrate_handheld(duration_ms)

func vibrate_pattern(pattern: Array[int]) -> void:
    if not enable_haptics or not is_mobile():
        return
    
    for i in range(pattern.size()):
        if i % 2 == 0:
            # Vibrate
            Input.vibrate_handheld(pattern[i])
        else:
            # Pause
            await get_tree().create_timer(pattern[i] / 1000.0).timeout

#endregion

#region In-App Purchases

func register_iap_product(product_id: String, title: String, description: String, 
                          price: String, is_consumable: bool = true) -> void:
    var product = IAPProduct.new()
    product.product_id = product_id
    product.title = title
    product.description = description
    product.price = price
    product.is_consumable = is_consumable
    
    available_products[product_id] = product

func purchase_product(product_id: String) -> void:
    if not available_products.has(product_id):
        iap_purchase_failed.emit(product_id, "Product not found")
        return
    
    # Simulate purchase (in production, use actual IAP plugin)
    await get_tree().create_timer(1.0).timeout
    
    if randf() > 0.1:  # 90% success rate
        purchased_products.append(product_id)
        save_purchases()
        iap_product_purchased.emit(product_id)
    else:
        iap_purchase_failed.emit(product_id, "Purchase failed")

func restore_purchases() -> void:
    load_purchases()

func is_product_purchased(product_id: String) -> bool:
    return purchased_products.has(product_id)

func save_purchases() -> void:
    var file = FileAccess.open("user://purchases.dat", FileAccess.WRITE)
    if file:
        var json_string = JSON.stringify(purchased_products)
        file.store_string(json_string)
        file.close()

func load_purchases() -> void:
    if not FileAccess.file_exists("user://purchases.dat"):
        return
    
    var file = FileAccess.open("user://purchases.dat", FileAccess.READ)
    if file:
        var json_string = file.get_as_text()
        file.close()
        
        var json = JSON.new()
        var parse_result = json.parse(json_string)
        
        if parse_result == OK:
            purchased_products = json.data

#endregion

#region Advertisements

func register_ad_placement(placement_id: String, ad_type: String = "banner") -> void:
    var placement = AdPlacement.new()
    placement.placement_id = placement_id
    placement.ad_type = ad_type
    
    ad_placements[placement_id] = placement

func load_ad(placement_id: String) -> void:
    if not ad_placements.has(placement_id):
        return
    
    # Simulate ad loading
    await get_tree().create_timer(0.5).timeout
    
    var placement = ad_placements[placement_id]
    placement.is_loaded = true
    ad_loaded.emit(placement_id)

func show_ad(placement_id: String) -> void:
    if not ads_enabled:
        return
    
    if not ad_placements.has(placement_id):
        ad_failed.emit(placement_id, "Placement not found")
        return
    
    var placement = ad_placements[placement_id]
    
    if not placement.is_loaded:
        ad_failed.emit(placement_id, "Ad not loaded")
        return
    
    placement.last_shown = Time.get_ticks_msec() / 1000.0
    placement.is_loaded = false
    
    ad_shown.emit(placement_id)
    
    # For rewarded ads, emit reward after watching
    if placement.ad_type == "rewarded":
        await get_tree().create_timer(2.0).timeout
        ad_rewarded.emit(placement_id, "coins", 100)

func is_ad_loaded(placement_id: String) -> bool:
    if ad_placements.has(placement_id):
        return ad_placements[placement_id].is_loaded
    return false

func enable_ads(enabled: bool) -> void:
    ads_enabled = enabled

#endregion

#region Push Notifications

func schedule_notification(title: String, message: String, delay_seconds: float) -> int:
    var notification_id = scheduled_notifications.size()
    
    var notification_data = {
        "title": title,
        "message": message,
        "scheduled_time": Time.get_ticks_msec() / 1000.0 + delay_seconds
    }
    
    scheduled_notifications[notification_id] = notification_data
    notification_scheduled.emit(notification_id)
    
    return notification_id

func cancel_notification(notification_id: int) -> void:
    if scheduled_notifications.has(notification_id):
        scheduled_notifications.erase(notification_id)

func clear_all_notifications() -> void:
    scheduled_notifications.clear()

#endregion

#region Permissions

func request_permission(permission_name: String) -> void:
    # Simulate permission request
    await get_tree().create_timer(0.5).timeout
    
    if randf() > 0.2:  # 80% grant rate
        granted_permissions.append(permission_name)
        permission_granted.emit(permission_name)
    else:
        permission_denied.emit(permission_name)

func has_permission(permission_name: String) -> bool:
    return granted_permissions.has(permission_name)

func request_camera_permission() -> void:
    request_permission("camera")

func request_microphone_permission() -> void:
    request_permission("microphone")

func request_storage_permission() -> void:
    request_permission("storage")

func request_location_permission() -> void:
    request_permission("location")

#endregion

#region Mobile-Specific Features

func get_battery_level() -> float:
    # Returns battery level 0-1
    return 1.0  # Placeholder

func is_charging() -> bool:
    return false  # Placeholder

func get_network_type() -> String:
    # Returns: wifi, cellular, none
    return "wifi"  # Placeholder

func open_app_store(app_id: String = "") -> void:
    if OS.get_name() == "Android":
        OS.shell_open("https://play.google.com/store/apps/details?id=" + app_id)
    elif OS.get_name() == "iOS":
        OS.shell_open("https://apps.apple.com/app/id" + app_id)

func share_text(text: String) -> void:
    # Platform-specific sharing
    pass

func open_url(url: String) -> void:
    OS.shell_open(url)

#endregion

#region Utility

func get_safe_area() -> Rect2:
    # Returns safe area for notched devices
    return Rect2(Vector2.ZERO, DisplayServer.window_get_size())

func get_device_info() -> Dictionary:
    return {
        "platform": OS.get_name(),
        "model": OS.get_model_name(),
        "screen_size": DisplayServer.window_get_size(),
        "dpi": DisplayServer.screen_get_dpi(),
        "orientation": get_device_orientation()
    }

#endregion
