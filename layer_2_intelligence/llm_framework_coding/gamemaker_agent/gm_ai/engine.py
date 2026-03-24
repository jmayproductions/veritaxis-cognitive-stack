"""
GameMaker AI Engine - Production Grade
A* pathfinding, state machines, behavior trees, patrol routes
"""

class GmAiEngine:
    def __init__(self):
        self.name = "gm_ai"
        self.category = "Gameplay Systems"
        self.version = "2.0.0"
        
    def generate_ai_system(self):
        return """
/// @description AI System - Production Grade

#region State Machine

/// @function ai_state_machine_create(initial_state)
/// @param {String} initial_state
/// @returns {Struct}
function ai_state_machine_create(initial_state) {
    return {
        current_state: initial_state,
        previous_state: "",
        state_time: 0,
        states: ds_map_create()
    };
}

/// @function ai_state_add(state_machine, state_name, update_function, enter_function, exit_function)
/// @param {Struct} state_machine
/// @param {String} state_name
/// @param {Function} update_function
/// @param {Function} enter_function
/// @param {Function} exit_function
function ai_state_add(state_machine, state_name, update_function, enter_function = undefined, exit_function = undefined) {
    var state = {
        update: update_function,
        enter: enter_function,
        exit: exit_function
    };
    ds_map_add(state_machine.states, state_name, state);
}

/// @function ai_state_change(state_machine, new_state)
/// @param {Struct} state_machine
/// @param {String} new_state
function ai_state_change(state_machine, new_state) {
    if (state_machine.current_state == new_state) return;
    
    // Exit current state
    var current = ds_map_find_value(state_machine.states, state_machine.current_state);
    if (current != undefined && current.exit != undefined) {
        current.exit();
    }
    
    // Change state
    state_machine.previous_state = state_machine.current_state;
    state_machine.current_state = new_state;
    state_machine.state_time = 0;
    
    // Enter new state
    var new_state_data = ds_map_find_value(state_machine.states, new_state);
    if (new_state_data != undefined && new_state_data.enter != undefined) {
        new_state_data.enter();
    }
}

/// @function ai_state_update(state_machine)
/// @param {Struct} state_machine
function ai_state_update(state_machine) {
    state_machine.state_time++;
    
    var current = ds_map_find_value(state_machine.states, state_machine.current_state);
    if (current != undefined && current.update != undefined) {
        current.update();
    }
}

#endregion

#region Pathfinding (A*)

/// @function ai_path_create_grid(width, height, cell_size)
/// @returns {Id.MpGrid}
function ai_path_create_grid(width, height, cell_size) {
    var grid_w = ceil(width / cell_size);
    var grid_h = ceil(height / cell_size);
    return mp_grid_create(0, 0, grid_w, grid_h, cell_size, cell_size);
}

/// @function ai_path_find_astar(grid_id, path_id, start_x, start_y, end_x, end_y)
/// @param {Id.MpGrid} grid_id
/// @param {Id.Path} path_id
/// @param {Real} start_x
/// @param {Real} start_y
/// @param {Real} end_x
/// @param {Real} end_y
/// @returns {Bool}
function ai_path_find_astar(grid_id, path_id, start_x, start_y, end_x, end_y) {
    return mp_grid_path(grid_id, path_id, start_x, start_y, end_x, end_y, true);
}

/// @function ai_path_follow(path_id, speed)
/// @param {Id.Path} path_id
/// @param {Real} speed
function ai_path_follow(path_id, speed) {
    if (path_index != -1 && path_position < 1) {
        path_position += speed / path_get_length(path_id);
        x = path_get_x(path_id, path_position);
        y = path_get_y(path_id, path_position);
    }
}

#endregion

#region Behavior Trees

/// @function ai_bt_selector(tasks)
/// @param {Array} tasks
/// @returns {Function}
function ai_bt_selector(tasks) {
    return function() {
        for (var i = 0; i < array_length(tasks); i++) {
            if (tasks[i]()) return true;
        }
        return false;
    };
}

/// @function ai_bt_sequence(tasks)
/// @param {Array} tasks
/// @returns {Function}
function ai_bt_sequence(tasks) {
    return function() {
        for (var i = 0; i < array_length(tasks); i++) {
            if (!tasks[i]()) return false;
        }
        return true;
    };
}

#endregion

#region Sensing

/// @function ai_can_see_target(target_id, view_distance, view_angle)
/// @param {Id.Instance} target_id
/// @param {Real} view_distance
/// @param {Real} view_angle
/// @returns {Bool}
function ai_can_see_target(target_id, view_distance, view_angle) {
    if (!instance_exists(target_id)) return false;
    
    var dist = point_distance(x, y, target_id.x, target_id.y);
    if (dist > view_distance) return false;
    
    var dir_to_target = point_direction(x, y, target_id.x, target_id.y);
    var angle_diff = angle_difference(image_angle, dir_to_target);
    
    return abs(angle_diff) < view_angle / 2;
}

#endregion

show_debug_message("AI System loaded - Production Grade v2.0");
"""
