# Core Objects - Examples

## Example 1: Object Hierarchy Setup
```gml
// In game initialization
object_register(obj_entity, noone);  // Root entity
object_register(obj_enemy, obj_entity);
object_register(obj_player, obj_entity);
object_register(obj_zombie, obj_enemy);
object_register(obj_skeleton, obj_enemy);

// Check relationships
if (object_is_ancestor(obj_zombie, obj_entity)) {
    // Zombie inherits from entity
}
```

## Example 2: Object Pooling for Bullets
```gml
// Create Event of obj_gun
bullet_pool = pool_create(obj_bullet, 100);

// When firing
var bullet = pool_get(bullet_pool);
if (bullet != noone) {
    bullet.x = x;
    bullet.y = y;
    bullet.direction = image_angle;
    bullet.speed = 10;
}

// In obj_bullet collision event
pool_return(other.bullet_pool, id);
```

## Example 3: State-Based AI
```gml
// Create Event
object_set_state(id, "idle");

// Step Event
switch(object_get_state(id)) {
    case "idle":
        if (distance_to_object(obj_player) < 200) {
            object_set_state(id, "alert");
        }
        break;
    
    case "alert":
        if (distance_to_object(obj_player) < 100) {
            object_set_state(id, "chase");
        }
        break;
    
    case "chase":
        move_towards_point(obj_player.x, obj_player.y, 3);
        break;
}
```

## Example 4: Instance Management
```gml
// Find all enemies
var enemies = instance_get_all_of_type(obj_enemy);
for (var i = 0; i < array_length(enemies); i++) {
    enemies[i].hp -= 10; // AOE damage
}

// Count specific type
var zombie_count = instance_count_type(obj_zombie);
show_debug_message("Zombies remaining: " + string(zombie_count));

// Find nearest enemy
var nearest = instance_get_nearest(x, y, obj_enemy);
if (instance_exists(nearest)) {
    // Target nearest enemy
}
```
