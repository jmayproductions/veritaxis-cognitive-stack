"""
GML Script Generator for GameMaker Studio

Generates GameMaker Language (GML) code for objects, scripts, and events.
Based on "GameMaker Fundamentals" and "Game Development with GameMaker 2ed".
"""

from dataclasses import dataclass
from typing import List, Dict, Optional


@dataclass
class GMLScript:
    """Represents a GML script or event"""
    name: str
    object_name: str  # Empty string if standalone script
    event_type: str  # "Create", "Step", "Draw", "Collision", "Script", etc.
    code: str
    description: str
    
    def get_filename(self) -> str:
        """Get the appropriate filename for this script"""
        if self.event_type == "Script":
            return f"{self.name}.gml"
        else:
            # Object event files use specific naming
            event_map = {
                "Create": "Create_0.gml",
                "Step": "Step_0.gml",
                "Draw": "Draw_0.gml",
                "Cleanup": "CleanUp_0.gml",
                "Alarm_0": "Alarm_0.gml",
                "Collision": f"Collision_{self.name.split('_')[-1]}.gml"
            }
            return event_map.get(self.event_type, f"{self.event_type}.gml")


class GMLGenerator:
    """Generates GML code for GameMaker objects and scripts"""
    
    def __init__(self):
        self.generated_scripts: List[GMLScript] = []
    
    def generate_player_object(self, mechanics: List[str], move_speed: float = 4.0, 
                              jump_force: float = 8.0) -> List[GMLScript]:
        """
        Generate player object with Create, Step, and Draw events
        
        Args:
            mechanics: List of player mechanics (e.g., ["movement", "jump", "dash"])
            move_speed: Horizontal movement speed
            jump_force: Jump velocity
            
        Returns:
            List of GMLScript objects for player events
        """
        scripts = []
        
        has_jump = "jump" in mechanics
        has_dash = "dash" in mechanics or "dash_mechanic" in mechanics
        has_combat = "combat" in mechanics or "attack" in mechanics
        
        # CREATE EVENT - Initialize variables
        create_code = f'''/// @description Initialize Player Variables

// Movement
move_speed = {move_speed};
hspd = 0;
vspd = 0;
grv = 0.3;

// State
facing = 1; // 1 = right, -1 = left
'''
        
        if has_jump:
            create_code += f'''
// Jump
jump_force = {jump_force};
jump_count = 0;
max_jumps = 1; // Set to 2 for double jump
'''
        
        if has_dash:
            create_code += '''
// Dash
dash_speed = 8;
dash_duration = 0.2;
dash_cooldown = 1.0;
dash_timer = 0;
dash_cooldown_timer = 0;
is_dashing = false;
'''
        
        if has_combat:
            create_code += '''
// Combat
attack_range = 32;
attack_damage = 10;
attack_cooldown = 0.5;
attack_timer = 0;
can_attack = true;

// Health
max_health = 100;
current_health = max_health;
'''
        
        scripts.append(GMLScript(
            name="player",
            object_name="obj_player",
            event_type="Create",
            code=create_code,
            description="Initialize player variables"
        ))
        
        # STEP EVENT - Game logic
        step_code = '''/// @description Player Logic (Movement, Physics, etc.)

// Get input
key_left = keyboard_check(vk_left) || keyboard_check(ord("A"));
key_right = keyboard_check(vk_right) || keyboard_check(ord("D"));
'''
        
        if has_jump:
            step_code += '''key_jump = keyboard_check_pressed(vk_space);
'''
        
        if has_dash:
            step_code += '''key_dash = keyboard_check_pressed(vk_shift);
'''
        
        if has_combat:
            step_code += '''key_attack = mouse_check_button_pressed(mb_left);
'''
        
        # Dash logic
        if has_dash:
            step_code += '''
// Update dash timers
if (dash_timer > 0) {
    dash_timer -= 1 / room_speed;
    if (dash_timer <= 0) {
        is_dashing = false;
    }
}

if (dash_cooldown_timer > 0) {
    dash_cooldown_timer -= 1 / room_speed;
}

// Dash input
if (key_dash && dash_cooldown_timer <= 0 && !is_dashing) {
    is_dashing = true;
    dash_timer = dash_duration;
    dash_cooldown_timer = dash_cooldown;
}
'''
        
        # Movement logic
        step_code += '''
// Horizontal movement
if (!is_dashing) {
    var move = (key_right - key_left);
    hspd = move * move_speed;
    
    // Update facing direction
    if (move != 0) {
        facing = sign(move);
    }
}'''
        
        if has_dash:
            step_code += ''' else {
    // Dashing
    hspd = facing * dash_speed;
}
'''
        
        # Gravity and jump logic
        if has_jump:
            step_code += '''
// Check if grounded
var grounded = place_meeting(x, y + 1, obj_solid);

// Apply gravity
if (!grounded) {
    vspd += grv;
} else {
    vspd = 0;
    jump_count = 0;
}

// Jumping
if (key_jump && jump_count < max_jumps) {
    vspd = -jump_force;
    jump_count++;
}
'''
        else:
            step_code += '''
// Apply gravity
if (!place_meeting(x, y + 1, obj_solid)) {
    vspd += grv;
} else {
    vspd = 0;
}
'''
        
        # Collision and movement
        step_code += '''
// Horizontal collision
if (place_meeting(x + hspd, y, obj_solid)) {
    while (!place_meeting(x + sign(hspd), y, obj_solid)) {
        x += sign(hspd);
    }
    hspd = 0;
}
x += hspd;

// Vertical collision
if (place_meeting(x, y + vspd, obj_solid)) {
    while (!place_meeting(x, y + sign(vspd), obj_solid)) {
        y += sign(vspd);
    }
    vspd = 0;
}
y += vspd;
'''
        
        # Combat logic
        if has_combat:
            step_code += '''
// Update attack timer
if (attack_timer > 0) {
    attack_timer -= 1 / room_speed;
    can_attack = false;
} else {
    can_attack = true;
}

// Attack input
if (key_attack && can_attack) {
    // Create attack hitbox in facing direction
    var attack_x = x + (facing * attack_range / 2);
    var attack_y = y;
    
    // Check for enemies in range
    var hit = instance_place(attack_x, attack_y, obj_enemy);
    if (hit != noone) {
        with (hit) {
            if (variable_instance_exists(id, "current_health")) {
                current_health -= other.attack_damage;
                
                // Knockback
                hspd = other.facing * 3;
            }
        }
    }
    
    attack_timer = attack_cooldown;
}
'''
        
        scripts.append(GMLScript(
            name="player",
            object_name="obj_player",
            event_type="Step",
            code=step_code,
            description="Player movement and logic"
        ))
        
        # DRAW EVENT - Rendering
        draw_code = '''/// @description Draw Player

// Draw sprite (flipped based on facing direction)
draw_sprite_ext(sprite_index, image_index, x, y, facing, 1, 0, c_white, 1);
'''
        
        if has_combat:
            draw_code += '''
// Debug: Draw attack range
if (keyboard_check(vk_control)) {
    draw_set_alpha(0.3);
    draw_set_color(c_red);
    draw_circle(x + (facing * attack_range / 2), y, attack_range / 2, false);
    draw_set_alpha(1);
    draw_set_color(c_white);
}

// Draw health bar
draw_set_color(c_red);
draw_rectangle(x - 16, y - sprite_height / 2 - 8, x + 16, y - sprite_height / 2 - 4, false);
draw_set_color(c_green);
var health_width = (current_health / max_health) * 32;
draw_rectangle(x - 16, y - sprite_height / 2 - 8, x - 16 + health_width, y - sprite_height / 2 - 4, false);
draw_set_color(c_white);
'''
        
        scripts.append(GMLScript(
            name="player",
            object_name="obj_player",
            event_type="Draw",
            code=draw_code,
            description="Draw player sprite and UI"
        ))
        
        return scripts
    
    def generate_enemy_object(self, behavior_type: str = "patrol", 
                             detection_range: float = 100.0,
                             attack_range: float = 32.0) -> List[GMLScript]:
        """
        Generate enemy AI object with patrol, chase, and attack behavior
        
        Args:
            behavior_type: AI behavior ("patrol", "stationary", "flying")
            detection_range: Distance at which enemy detects player
            attack_range: Distance at which enemy can attack
            
        Returns:
            List of GMLScript objects for enemy
        """
        scripts = []
        
        # CREATE EVENT
        create_code = f'''/// @description Initialize Enemy Variables

// AI State
state = "patrol"; // "patrol", "chase", "attack"
facing = 1;

// Movement
move_speed = 2;
hspd = 0;
vspd = 0;
grv = 0.3;

// AI Parameters
detection_range = {detection_range};
attack_range = {attack_range};
patrol_wait_time = 2.0;
patrol_timer = 0;

// Combat
attack_damage = 15;
attack_cooldown = 1.5;
attack_timer = 0;

// Health
max_health = 50;
current_health = max_health;

// Patrol points
patrol_start_x = x;
patrol_distance = 64;
'''
        
        scripts.append(GMLScript(
            name="enemy",
            object_name="obj_enemy",
            event_type="Create",
            code=create_code,
            description="Initialize enemy variables"
        ))
        
        # STEP EVENT - AI Logic
        step_code = '''/// @description Enemy AI Logic

// Update timers
if (attack_timer > 0) {
    attack_timer -= 1 / room_speed;
}

if (patrol_timer > 0) {
    patrol_timer -= 1 / room_speed;
}

// Check for player
var player = instance_nearest(x, y, obj_player);
var distance_to_player = 9999;
if (player != noone) {
    distance_to_player = point_distance(x, y, player.x, player.y);
}

// State Machine
switch (state) {
    case "patrol":
        // Patrol behavior
        if (patrol_timer <= 0) {
            // Move toward patrol point
            var target_x = (facing > 0) ? patrol_start_x + patrol_distance : patrol_start_x - patrol_distance;
            
            if (abs(x - target_x) > 4) {
                hspd = facing * move_speed;
            } else {
                // Reached patrol point, turn around
                hspd = 0;
                facing *= -1;
                patrol_timer = patrol_wait_time;
            }
        } else {
            hspd = 0;
        }
        
        // Check if player in detection range
        if (distance_to_player < detection_range) {
            state = "chase";
        }
        break;
        
    case "chase":
        // Chase player
        if (distance_to_player < attack_range) {
            state = "attack";
            hspd = 0;
        } else if (distance_to_player < detection_range) {
            // Move toward player
            var direction_to_player = sign(player.x - x);
            hspd = direction_to_player * move_speed * 1.5; // Chase faster
            facing = direction_to_player;
        } else {
            // Lost player
            state = "patrol";
            patrol_timer = patrol_wait_time;
        }
        break;
        
    case "attack":
        hspd = 0;
        
        // Attack if cooldown ready
        if (attack_timer <= 0 && distance_to_player < attack_range) {
            // Damage player
            if (player != noone && variable_instance_exists(player, "current_health")) {
                player.current_health -= attack_damage;
                
                // Knockback
                with (player) {
                    hspd = sign(x - other.x) * 4;
                }
            }
            
            attack_timer = attack_cooldown;
        }
        
        // Return to chase if player moves away
        if (distance_to_player > attack_range) {
            state = "chase";
        } else if (distance_to_player > detection_range) {
            state = "patrol";
        }
        break;
}

// Apply gravity
if (!place_meeting(x, y + 1, obj_solid)) {
    vspd += grv;
} else {
    vspd = 0;
}

// Horizontal collision
if (place_meeting(x + hspd, y, obj_solid)) {
    while (!place_meeting(x + sign(hspd), y, obj_solid)) {
        x += sign(hspd);
    }
    hspd = 0;
    facing *= -1; // Turn around on collision
}
x += hspd;

// Vertical collision
if (place_meeting(x, y + vspd, obj_solid)) {
    while (!place_meeting(x, y + sign(vspd), obj_solid)) {
        y += sign(vspd);
    }
    vspd = 0;
}
y += vspd;

// Death
if (current_health <= 0) {
    instance_destroy();
}
'''
        
        scripts.append(GMLScript(
            name="enemy",
            object_name="obj_enemy",
            event_type="Step",
            code=step_code,
            description="Enemy AI state machine"
        ))
        
        # DRAW EVENT
        draw_code = '''/// @description Draw Enemy

// Draw sprite
draw_sprite_ext(sprite_index, image_index, x, y, facing, 1, 0, c_white, 1);

// Draw health bar
draw_set_color(c_red);
draw_rectangle(x - 16, y - sprite_height / 2 - 8, x + 16, y - sprite_height / 2 - 4, false);
draw_set_color(c_green);
var health_width = (current_health / max_health) * 32;
draw_rectangle(x - 16, y - sprite_height / 2 - 8, x - 16 + health_width, y - sprite_height / 2 - 4, false);
draw_set_color(c_white);

// Debug: Draw detection range
if (keyboard_check(vk_control)) {
    draw_set_alpha(0.2);
    draw_set_color(c_yellow);
    draw_circle(x, y, detection_range, false);
    draw_set_color(c_red);
    draw_circle(x, y, attack_range, false);
    draw_set_alpha(1);
    draw_set_color(c_white);
}
'''
        
        scripts.append(GMLScript(
            name="enemy",
            object_name="obj_enemy",
            event_type="Draw",
            code=draw_code,
            description="Draw enemy sprite and debug info"
        ))
        
        return scripts
    
    def generate_game_controller(self, game_name: str) -> List[GMLScript]:
        """
        Generate game controller object for global game management
        
        Args:
            game_name: Name of the game
            
        Returns:
            List of GMLScript objects for controller
        """
        scripts = []
        
        # CREATE EVENT
        create_code = f'''/// @description Initialize Game Controller

// Game State
game_paused = false;
game_over = false;
game_score = 0;

// Settings
global.game_name = "{game_name}";
global.debug_mode = false;
'''
        
        scripts.append(GMLScript(
            name="controller",
            object_name="obj_controller",
            event_type="Create",
            code=create_code,
            description="Initialize game controller"
        ))
        
        # STEP EVENT
        step_code = '''/// @description Game Controller Logic

// Pause game
if (keyboard_check_pressed(vk_escape)) {
    game_paused = !game_paused;
}

// Debug toggle
if (keyboard_check_pressed(vk_f1)) {
    global.debug_mode = !global.debug_mode;
}

// Restart
if (keyboard_check_pressed(vk_f5)) {
    room_restart();
}
'''
        
        scripts.append(GMLScript(
            name="controller",
            object_name="obj_controller",
            event_type="Step",
            code=step_code,
            description="Global game logic"
        ))
        
        # DRAW GUI EVENT
        draw_gui_code = '''/// @description Draw UI

// Draw score
draw_set_halign(fa_left);
draw_set_valign(fa_top);
draw_set_color(c_white);
draw_text(10, 10, "Score: " + string(game_score));

// Draw pause screen
if (game_paused) {
    draw_set_alpha(0.5);
    draw_set_color(c_black);
    draw_rectangle(0, 0, display_get_gui_width(), display_get_gui_height(), false);
    draw_set_alpha(1);
    
    draw_set_halign(fa_center);
    draw_set_valign(fa_middle);
    draw_set_color(c_white);
    draw_text(display_get_gui_width() / 2, display_get_gui_height() / 2, "PAUSED");
    draw_text(display_get_gui_width() / 2, display_get_gui_height() / 2 + 40, "Press ESC to Resume");
}

// Debug info
if (global.debug_mode) {
    draw_set_halign(fa_right);
    draw_set_valign(fa_top);
    draw_set_color(c_lime);
    draw_text(display_get_gui_width() - 10, 10, "FPS: " + string(fps));
    draw_text(display_get_gui_width() - 10, 30, "Instances: " + string(instance_count));
}

draw_set_color(c_white);
draw_set_halign(fa_left);
draw_set_valign(fa_top);
'''
        
        scripts.append(GMLScript(
            name="controller",
            object_name="obj_controller",
            event_type="Draw",
            code=draw_gui_code,
            description="Draw UI and debug info"
        ))
        
        return scripts
    
    def generate_utility_script(self, script_name: str, script_type: str = "movement") -> GMLScript:
        """
        Generate standalone utility scripts
        
        Args:
            script_name: Name of the script
            script_type: Type of utility ("movement", "collision", "math", "effects")
            
        Returns:
            GMLScript object
        """
        
        if script_type == "movement":
            code = '''/// @function approach(start, end, shift)
/// @description Move 'start' towards 'end' by 'shift' amount
/// @param {real} start Starting value
/// @param {real} end Target value
/// @param {real} shift Amount to move per step
/// @return {real} New value

function approach(start, end, shift) {
    if (start < end) {
        return min(start + shift, end);
    } else {
        return max(start - shift, end);
    }
}
'''
            description = "Utility function for smooth value transitions"
            
        elif script_type == "collision":
            code = '''/// @function collision_line_point(x1, y1, x2, y2, obj, prec, notme)
/// @description Check collision along a line (useful for raycasting)
/// @param {real} x1 Start X
/// @param {real} y1 Start Y
/// @param {real} x2 End X
/// @param {real} y2 End Y
/// @param {asset} obj Object to check
/// @param {bool} prec Precise collision
/// @param {bool} notme Exclude self
/// @return {instance} Colliding instance or noone

function collision_line_point(x1, y1, x2, y2, obj, prec, notme) {
    return collision_line(x1, y1, x2, y2, obj, prec, notme);
}
'''
            description = "Raycast collision detection"
            
        elif script_type == "effects":
            code = '''/// @function screen_shake(intensity, duration)
/// @description Create screen shake effect
/// @param {real} intensity Shake strength
/// @param {real} duration Shake duration in seconds

function screen_shake(intensity, duration) {
    if (instance_exists(obj_camera)) {
        with (obj_camera) {
            shake_intensity = intensity;
            shake_duration = duration * room_speed;
        }
    }
}
'''
            description = "Screen shake effect utility"
            
        else:  # math
            code = '''/// @function wave(from, to, duration, offset)
/// @description Create a wave value that oscillates between two values
/// @param {real} from Minimum value
/// @param {real} to Maximum value
/// @param {real} duration Period of oscillation in seconds
/// @param {real} offset Phase offset
/// @return {real} Current wave value

function wave(from, to, duration, offset) {
    var a = (to - from) * 0.5;
    return from + a + sin((((current_time * 0.001) + duration * offset) / duration) * (pi * 2)) * a;
}
'''
            description = "Wave oscillation utility"
        
        return GMLScript(
            name=script_name,
            object_name="",
            event_type="Script",
            code=code,
            description=description
        )
