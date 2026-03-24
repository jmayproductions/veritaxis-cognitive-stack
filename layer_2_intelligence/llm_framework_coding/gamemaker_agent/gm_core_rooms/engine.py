"""
GameMaker Core Rooms Engine - Production Grade
Room management, layer system, instance handling, room transitions
"""

class GmCoreRoomsEngine:
    def __init__(self):
        self.name = "gm_core_rooms"
        self.category = "Core Systems"
        self.version = "2.0.0"
        
    def generate_room_system(self):
        return """
/// @description Core Room Management System

#region Room Transitions

global.__room_transition_active = false;
global.__room_transition_type = "";
global.__room_transition_target = -1;
global.__room_transition_progress = 0;

/// @function room_transition_start(target_room, transition_type, duration)
/// @param {Asset.GMRoom} target_room
/// @param {String} transition_type - "fade", "slide_left", "slide_right", "slide_up", "slide_down"
/// @param {Real} duration
function room_transition_start(target_room, transition_type = "fade", duration = 30) {
    global.__room_transition_active = true;
    global.__room_transition_type = transition_type;
    global.__room_transition_target = target_room;
    global.__room_transition_duration = duration;
    global.__room_transition_progress = 0;
}

/// @function room_transition_update()
function room_transition_update() {
    if (!global.__room_transition_active) return;
    
    global.__room_transition_progress++;
    
    if (global.__room_transition_progress >= global.__room_transition_duration / 2) {
        if (room != global.__room_transition_target) {
            room_goto(global.__room_transition_target);
        }
    }
    
    if (global.__room_transition_progress >= global.__room_transition_duration) {
        global.__room_transition_active = false;
    }
}

/// @function room_transition_draw()
function room_transition_draw() {
    if (!global.__room_transition_active) return;
    
    var progress = global.__room_transition_progress / global.__room_transition_duration;
    var alpha = (progress < 0.5) ? progress * 2 : (1 - progress) * 2;
    
    switch (global.__room_transition_type) {
        case "fade":
            draw_set_alpha(alpha);
            draw_rectangle_color(0, 0, room_width, room_height, c_black, c_black, c_black, c_black, false);
            draw_set_alpha(1);
            break;
            
        case "slide_left":
            var offset = lerp(0, -room_width, progress);
            draw_surface_ext(application_surface, offset, 0, 1, 1, 0, c_white, 1);
            break;
    }
}

#endregion

#region Layer Management

/// @function layer_instance_create(layer_name, x, y, object_id)
/// @param {String} layer_name
/// @param {Real} x
/// @param {Real} y
/// @param {Asset.GMObject} object_id
/// @returns {Id.Instance}
function layer_instance_create(layer_name, x, y, object_id) {
    var layer_id = layer_get_id(layer_name);
    if (layer_id == -1) {
        layer_id = layer_create(0, layer_name);
    }
    return instance_create_layer(x, y, layer_id, object_id);
}

/// @function layer_set_visible_by_name(layer_name, visible)
/// @param {String} layer_name
/// @param {Bool} visible
function layer_set_visible_by_name(layer_name, visible) {
    var layer_id = layer_get_id(layer_name);
    if (layer_id != -1) {
        layer_set_visible(layer_id, visible);
    }
}

/// @function layer_get_all_instances(layer_name)
/// @param {String} layer_name
/// @returns {Array}
function layer_get_all_instances(layer_name) {
    var layer_id = layer_get_id(layer_name);
    if (layer_id == -1) return [];
    
    var instances = layer_get_all_elements(layer_id);
    var result = [];
    var count = 0;
    
    for (var i = 0; i < array_length(instances); i++) {
        if (layer_get_element_type(instances[i]) == layerelementtype_instance) {
            result[count++] = layer_instance_get_instance(instances[i]);
        }
    }
    
    return result;
}

#endregion

#region Room Data

/// @function room_set_persistent_data(key, value)
/// @param {String} key
/// @param {Any} value
function room_set_persistent_data(key, value) {
    if (!variable_global_exists("__room_data")) {
        global.__room_data = ds_map_create();
    }
    
    var room_key = room_get_name(room) + ":" + key;
    ds_map_set(global.__room_data, room_key, value);
}

/// @function room_get_persistent_data(key, default_value)
/// @param {String} key
/// @param {Any} default_value
/// @returns {Any}
function room_get_persistent_data(key, default_value = undefined) {
    if (!variable_global_exists("__room_data")) {
        return default_value;
    }
    
    var room_key = room_get_name(room) + ":" + key;
    if (ds_map_exists(global.__room_data, room_key)) {
        return ds_map_find_value(global.__room_data, room_key);
    }
    
    return default_value;
}

#endregion

show_debug_message("Core Rooms System loaded - Production Grade v2.0");
"""
