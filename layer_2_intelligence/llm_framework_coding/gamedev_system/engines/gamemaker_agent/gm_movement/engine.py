"""
GameMaker Movement Engine - Production Grade
8-directional, grid-based, smooth movement, acceleration, friction
"""

class GmMovementEngine:
    def __init__(self):
        self.name = "gm_movement"
        self.category = "Gameplay Systems"
        self.version = "2.0.0"
        
    def generate_movement_system(self):
        return """
/// @description Movement System - Production Grade

#region 8-Directional Movement

/// @function movement_8dir(speed, input_right, input_left, input_down, input_up)
/// @param {Real} speed
/// @param {Bool} input_right
/// @param {Bool} input_left
/// @param {Bool} input_down
/// @param {Bool} input_up
/// @returns {Struct}
function movement_8dir(speed, input_right, input_left, input_down, input_up) {
    var h_input = input_right - input_left;
    var v_input = input_down - input_up;
    
    var move_x = 0;
    var move_y = 0;
    
    if (h_input != 0 || v_input != 0) {
        var dir = point_direction(0, 0, h_input, v_input);
        move_x = lengthdir_x(speed, dir);
        move_y = lengthdir_y(speed, dir);
    }
    
    return {
        x: move_x,
        y: move_y,
        direction: (h_input != 0 || v_input != 0) ? point_direction(0, 0, h_input, v_input) : -1,
        moving: (h_input != 0 || v_input != 0)
    };
}

/// @function movement_apply(instance_id, movement_data)
/// @param {Id.Instance} instance_id
/// @param {Struct} movement_data
function movement_apply(instance_id, movement_data) {
    if (!instance_exists(instance_id)) return;
    instance_id.x += movement_data.x;
    instance_id.y += movement_data.y;
}

#endregion

#region Grid Movement

/// @function movement_grid_init(grid_size)
/// @param {Real} grid_size
/// @returns {Struct}
function movement_grid_init(grid_size) {
    return {
        grid_size: grid_size,
        target_x: x,
        target_y: y,
        moving: false,
        move_speed: 4
    };
}

/// @function movement_grid_update(grid_data, input_x, input_y)
/// @param {Struct} grid_data
/// @param {Real} input_x
/// @param {Real} input_y
function movement_grid_update(grid_data, input_x, input_y) {
    if (!grid_data.moving) {
        if (input_x != 0 || input_y != 0) {
            grid_data.target_x = x + input_x * grid_data.grid_size;
            grid_data.target_y = y + input_y * grid_data.grid_size;
            grid_data.moving = true;
        }
    } else {
        var dx = grid_data.target_x - x;
        var dy = grid_data.target_y - y;
        var dist = point_distance(x, y, grid_data.target_x, grid_data.target_y);
        
        if (dist < grid_data.move_speed) {
            x = grid_data.target_x;
            y = grid_data.target_y;
            grid_data.moving = false;
        } else {
            x += sign(dx) * grid_data.move_speed;
            y += sign(dy) * grid_data.move_speed;
        }
    }
}

#endregion

#region Physics Movement

/// @function movement_physics_init(max_speed, acceleration, friction)
/// @returns {Struct}
function movement_physics_init(max_speed, acceleration, friction) {
    return {
        vel_x: 0,
        vel_y: 0,
        max_speed: max_speed,
        acceleration: acceleration,
        friction: friction
    };
}

/// @function movement_physics_update(physics_data, input_x, input_y)
/// @param {Struct} physics_data
/// @param {Real} input_x
/// @param {Real} input_y
function movement_physics_update(physics_data, input_x, input_y) {
    // Apply input acceleration
    if (input_x != 0 || input_y != 0) {
        var dir = point_direction(0, 0, input_x, input_y);
        physics_data.vel_x += lengthdir_x(physics_data.acceleration, dir);
        physics_data.vel_y += lengthdir_y(physics_data.acceleration, dir);
    }
    
    // Apply friction
    physics_data.vel_x *= physics_data.friction;
    physics_data.vel_y *= physics_data.friction;
    
    // Clamp to max speed
    var current_speed = point_distance(0, 0, physics_data.vel_x, physics_data.vel_y);
    if (current_speed > physics_data.max_speed) {
        var dir = point_direction(0, 0, physics_data.vel_x, physics_data.vel_y);
        physics_data.vel_x = lengthdir_x(physics_data.max_speed, dir);
        physics_data.vel_y = lengthdir_y(physics_data.max_speed, dir);
    }
    
    // Apply velocity
    x += physics_data.vel_x;
    y += physics_data.vel_y;
}

#endregion

show_debug_message("Movement System loaded - Production Grade v2.0");
"""
