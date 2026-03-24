"""
GameMaker Core Project Engine - Production Grade
Project structure, resource management, build configuration
"""

class GmCoreProjectEngine:
    def __init__(self):
        self.name = "gm_core_project"
        self.category = "Core Systems"
        self.version = "2.0.0"
        
    def generate_project_system(self):
        return """
/// @description Core Project Management System

#region Resource Management

global.__resource_cache = ds_map_create();

/// @function resource_load(resource_path, resource_type)
/// @param {String} resource_path
/// @param {String} resource_type - "sprite", "sound", "font"
/// @returns {Any}
function resource_load(resource_path, resource_type) {
    var cache_key = resource_type + ":" + resource_path;
    
    if (ds_map_exists(global.__resource_cache, cache_key)) {
        return ds_map_find_value(global.__resource_cache, cache_key);
    }
    
    var resource_id = -1;
    
    switch (resource_type) {
        case "sprite":
            resource_id = sprite_add(resource_path, 0, false, false, 0, 0);
            break;
        case "sound":
            resource_id = audio_create_stream(resource_path);
            break;
        case "font":
            // Fonts loaded via IDE
            break;
    }
    
    if (resource_id != -1) {
        ds_map_add(global.__resource_cache, cache_key, resource_id);
    }
    
    return resource_id;
}

/// @function resource_unload(resource_path, resource_type)
/// @param {String} resource_path
/// @param {String} resource_type
function resource_unload(resource_path, resource_type) {
    var cache_key = resource_type + ":" + resource_path;
    
    if (ds_map_exists(global.__resource_cache, cache_key)) {
        var resource_id = ds_map_find_value(global.__resource_cache, cache_key);
        
        switch (resource_type) {
            case "sprite":
                if (sprite_exists(resource_id)) sprite_delete(resource_id);
                break;
            case "sound":
                if (audio_exists(resource_id)) audio_destroy_stream(resource_id);
                break;
        }
        
        ds_map_delete(global.__resource_cache, cache_key);
    }
}

#endregion

#region Build Configuration

/// @function config_get(key, default_value)
/// @param {String} key
/// @param {Any} default_value
/// @returns {Any}
function config_get(key, default_value = undefined) {
    if (!variable_global_exists("__config")) {
        global.__config = ds_map_create();
    }
    
    if (ds_map_exists(global.__config, key)) {
        return ds_map_find_value(global.__config, key);
    }
    
    return default_value;
}

/// @function config_set(key, value)
/// @param {String} key
/// @param {Any} value
function config_set(key, value) {
    if (!variable_global_exists("__config")) {
        global.__config = ds_map_create();
    }
    
    ds_map_set(global.__config, key, value);
}

/// @function config_load_from_file(filename)
/// @param {String} filename
function config_load_from_file(filename) {
    if (file_exists(filename)) {
        var file = file_text_open_read(filename);
        
        while (!file_text_eof(file)) {
            var line = file_text_readln(file);
            var pos = string_pos("=", line);
            
            if (pos > 0) {
                var key = string_copy(line, 1, pos - 1);
                var value = string_delete(line, 1, pos);
                config_set(string_trim(key), string_trim(value));
            }
        }
        
        file_text_close(file);
        return true;
    }
    
    return false;
}

#endregion

#region Debug System

/// @function debug_log(message, category)
/// @param {String} message
/// @param {String} category
function debug_log(message, category = "INFO") {
    if (config_get("debug_mode", false)) {
        show_debug_message("[" + category + "] " + message);
    }
}

/// @function debug_draw_bounds(x1, y1, x2, y2, color)
function debug_draw_bounds(x1, y1, x2, y2, color = c_red) {
    if (config_get("debug_mode", false)) {
        draw_rectangle_color(x1, y1, x2, y2, color, color, color, color, true);
    }
}

#endregion

show_debug_message("Core Project System loaded - Production Grade v2.0");
"""
