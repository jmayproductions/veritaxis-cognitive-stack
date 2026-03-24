"""
GameMaker Core Events Engine - Production Grade
Event lifecycle management, custom events, event broadcasting
"""

class GmCoreEventsEngine:
    def __init__(self):
        self.name = "gm_core_events"
        self.category = "Core Systems"
        self.version = "2.0.0"
        
    def generate_event_system(self):
        return """
/// @description Core Event Management System

#region Event Broadcasting

global.__event_listeners = ds_map_create();

/// @function event_subscribe(event_name, callback, context)
/// @param {String} event_name
/// @param {Function} callback
/// @param {Id.Instance} context
function event_subscribe(event_name, callback, context = noone) {
    if (!ds_map_exists(global.__event_listeners, event_name)) {
        ds_map_add(global.__event_listeners, event_name, ds_list_create());
    }
    
    var listeners = ds_map_find_value(global.__event_listeners, event_name);
    var listener = {
        callback: callback,
        context: context
    };
    ds_list_add(listeners, listener);
    
    return ds_list_size(listeners) - 1; // Return subscription ID
}

/// @function event_unsubscribe(event_name, subscription_id)
/// @param {String} event_name
/// @param {Real} subscription_id
function event_unsubscribe(event_name, subscription_id) {
    if (!ds_map_exists(global.__event_listeners, event_name)) return false;
    
    var listeners = ds_map_find_value(global.__event_listeners, event_name);
    if (subscription_id >= 0 && subscription_id < ds_list_size(listeners)) {
        ds_list_delete(listeners, subscription_id);
        return true;
    }
    
    return false;
}

/// @function event_broadcast(event_name, data)
/// @param {String} event_name
/// @param {Any} data
function event_broadcast(event_name, data = undefined) {
    if (!ds_map_exists(global.__event_listeners, event_name)) return;
    
    var listeners = ds_map_find_value(global.__event_listeners, event_name);
    
    for (var i = 0; i < ds_list_size(listeners); i++) {
        var listener = ds_list_find_value(listeners, i);
        
        if (listener.context != noone && !instance_exists(listener.context)) {
            continue; // Skip destroyed contexts
        }
        
        if (listener.context != noone) {
            with (listener.context) {
                listener.callback(data);
            }
        } else {
            listener.callback(data);
        }
    }
}

#endregion

#region Alarm System

/// @function alarm_set_seconds(alarm_index, seconds)
/// @param {Real} alarm_index
/// @param {Real} seconds
function alarm_set_seconds(alarm_index, seconds) {
    alarm[alarm_index] = seconds * room_speed;
}

/// @function alarm_get_seconds(alarm_index)
/// @param {Real} alarm_index
/// @returns {Real}
function alarm_get_seconds(alarm_index) {
    return alarm[alarm_index] / room_speed;
}

/// @function alarm_is_active(alarm_index)
/// @param {Real} alarm_index
/// @returns {Bool}
function alarm_is_active(alarm_index) {
    return alarm[alarm_index] > 0;
}

#endregion

#region Delayed Execution

global.__delayed_calls = ds_list_create();

/// @function call_delayed(callback, delay_frames, context)
/// @param {Function} callback
/// @param {Real} delay_frames
/// @param {Id.Instance} context
function call_delayed(callback, delay_frames, context = noone) {
    var delayed_call = {
        callback: callback,
        remaining: delay_frames,
        context: context
    };
    ds_list_add(global.__delayed_calls, delayed_call);
}

/// @function delayed_calls_update()
function delayed_calls_update() {
    for (var i = ds_list_size(global.__delayed_calls) - 1; i >= 0; i--) {
        var call = ds_list_find_value(global.__delayed_calls, i);
        
        call.remaining--;
        
        if (call.remaining <= 0) {
            if (call.context == noone || instance_exists(call.context)) {
                if (call.context != noone) {
                    with (call.context) {
                        call.callback();
                    }
                } else {
                    call.callback();
                }
            }
            ds_list_delete(global.__delayed_calls, i);
        }
    }
}

#endregion

show_debug_message("Core Events System loaded - Production Grade v2.0");
"""
