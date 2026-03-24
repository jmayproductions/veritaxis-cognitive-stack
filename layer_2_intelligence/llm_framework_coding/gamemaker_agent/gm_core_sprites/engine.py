"""
GameMaker Core Sprites Engine - Production Grade
Sprite management, animation, collision masks, sprite sheet handling
"""

class GmCoreSpritesEngine:
    def __init__(self):
        self.name = "gm_core_sprites"
        self.category = "Core Systems"
        self.version = "2.0.0"
        
    def generate_sprite_system(self):
        return """
/// @description Core Sprite Management System

#region Sprite Animation

/// @function sprite_animation_create(sprite_id, frame_speed, loop)
/// @param {Asset.GMSprite} sprite_id
/// @param {Real} frame_speed
/// @param {Bool} loop
/// @returns {Struct}
function sprite_animation_create(sprite_id, frame_speed = 1, loop = true) {
    return {
        sprite: sprite_id,
        frame: 0,
        frame_speed: frame_speed,
        frame_count: sprite_get_number(sprite_id),
        loop: loop,
        playing: true,
        finished: false
    };
}

/// @function sprite_animation_update(anim)
/// @param {Struct} anim
function sprite_animation_update(anim) {
    if (!anim.playing) return;
    
    anim.frame += anim.frame_speed;
    
    if (anim.frame >= anim.frame_count) {
        if (anim.loop) {
            anim.frame = 0;
        } else {
            anim.frame = anim.frame_count - 1;
            anim.playing = false;
            anim.finished = true;
        }
    }
}

/// @function sprite_animation_draw(anim, x, y, xscale, yscale, angle, color, alpha)
function sprite_animation_draw(anim, x, y, xscale = 1, yscale = 1, angle = 0, color = c_white, alpha = 1) {
    draw_sprite_ext(anim.sprite, floor(anim.frame), x, y, xscale, yscale, angle, color, alpha);
}

/// @function sprite_animation_reset(anim)
/// @param {Struct} anim
function sprite_animation_reset(anim) {
    anim.frame = 0;
    anim.playing = true;
    anim.finished = false;
}

#endregion

#region Sprite Sheet Management

/// @function spritesheet_load(filename, frame_width, frame_height)
/// @param {String} filename
/// @param {Real} frame_width
/// @param {Real} frame_height
/// @returns {Id.DsGrid}
function spritesheet_load(filename, frame_width, frame_height) {
    var sprite = sprite_add(filename, 0, false, false, 0, 0);
    
    if (sprite == -1) {
        show_debug_message("Failed to load sprite sheet: " + filename);
        return noone;
    }
    
    var sw = sprite_get_width(sprite);
    var sh = sprite_get_height(sprite);
    var cols = sw div frame_width;
    var rows = sh div frame_height;
    
    var grid = ds_grid_create(cols, rows);
    
    for (var yy = 0; yy < rows; yy++) {
        for (var xx = 0; xx < cols; xx++) {
            var frame_sprite = sprite_duplicate(sprite);
            sprite_set_offset(frame_sprite, frame_width / 2, frame_height / 2);
            ds_grid_set(grid, xx, yy, frame_sprite);
        }
    }
    
    sprite_delete(sprite);
    
    return grid;
}

/// @function spritesheet_get_frame(sheet_grid, col, row)
/// @param {Id.DsGrid} sheet_grid
/// @param {Real} col
/// @param {Real} row
/// @returns {Asset.GMSprite}
function spritesheet_get_frame(sheet_grid, col, row) {
    if (sheet_grid == noone) return -1;
    return ds_grid_get(sheet_grid, col, row);
}

#endregion

#region Collision Masks

/// @function sprite_set_collision_mask(sprite_id, mode, tolerance)
/// @param {Asset.GMSprite} sprite_id
/// @param {Real} mode - 0=precise, 1=bounding box, 2=disk, 3=diamond
/// @param {Real} tolerance
function sprite_set_collision_mask(sprite_id, mode, tolerance = 0) {
    sprite_collision_mask(sprite_id, mode != 0, mode, 0, 0, 0, 0, 0, tolerance);
}

/// @function sprite_get_collision_data(sprite_id)
/// @param {Asset.GMSprite} sprite_id
/// @returns {Struct}
function sprite_get_collision_data(sprite_id) {
    return {
        width: sprite_get_width(sprite_id),
        height: sprite_get_height(sprite_id),
        bbox_left: sprite_get_bbox_left(sprite_id),
        bbox_right: sprite_get_bbox_right(sprite_id),
        bbox_top: sprite_get_bbox_top(sprite_id),
        bbox_bottom: sprite_get_bbox_bottom(sprite_id),
        xoffset: sprite_get_xoffset(sprite_id),
        yoffset: sprite_get_yoffset(sprite_id)
    };
}

#endregion

#region Sprite Effects

/// @function sprite_flash(sprite_id, color, duration)
/// @param {Asset.GMSprite} sprite_id
/// @param {Constant.Color} color
/// @param {Real} duration
/// @returns {Struct}
function sprite_flash(sprite_id, color, duration) {
    return {
        sprite: sprite_id,
        flash_color: color,
        flash_timer: duration,
        flash_duration: duration
    };
}

/// @function sprite_flash_update(flash_data)
/// @param {Struct} flash_data
/// @returns {Bool}
function sprite_flash_update(flash_data) {
    if (flash_data.flash_timer > 0) {
        flash_data.flash_timer--;
        return true;
    }
    return false;
}

/// @function sprite_flash_draw(flash_data, x, y, frame, xscale, yscale)
function sprite_flash_draw(flash_data, x, y, frame, xscale = 1, yscale = 1) {
    if (flash_data.flash_timer > 0) {
        var alpha = flash_data.flash_timer / flash_data.flash_duration;
        draw_sprite_ext(flash_data.sprite, frame, x, y, xscale, yscale, 0, flash_data.flash_color, alpha);
    }
}

#endregion

show_debug_message("Core Sprites System loaded - Production Grade v2.0");
"""
