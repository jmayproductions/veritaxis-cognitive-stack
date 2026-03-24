# GameMaker Core Objects System

## Features
- **Object Registry**: Track and manage all objects in hierarchy
- **Inheritance System**: Parent-child relationships with ancestor checking
- **Instance Management**: Create, destroy, find, and count instances
- **Object Pooling**: Efficient instance reuse for performance
- **State Management**: Track object states with transitions

## API Reference

### Object Registry
- `object_register(object_id, parent_id)` - Register object in hierarchy
- `object_get_parent(object_id)` - Get parent object
- `object_get_children(object_id)` - Get child objects list
- `object_is_ancestor(object_id, ancestor_id)` - Check inheritance

### Instance Management
- `instance_create_managed(x, y, object_id, persistent, layer_id)` - Create tracked instance
- `instance_destroy_managed(instance_id)` - Destroy tracked instance
- `instance_get_all_of_type(object_id)` - Get all instances of type
- `instance_get_nearest(x, y, object_id)` - Find nearest instance
- `instance_count_type(object_id)` - Count instances of type

### Object Pooling
- `pool_create(object_id, initial_size)` - Create object pool
- `pool_get(pool_id)` - Get instance from pool
- `pool_return(pool_id, instance_id)` - Return instance to pool

### State System
- `object_set_state(instance_id, state_name)` - Set object state
- `object_get_state(instance_id)` - Get current state

## Usage Example
```gml
// Register objects in hierarchy
object_register(obj_enemy, obj_entity);
object_register(obj_zombie, obj_enemy);

// Check inheritance
if (object_is_ancestor(obj_zombie, obj_entity)) {
    show_debug_message("Zombie is an entity");
}

// Create pooled enemies
var enemy_pool = pool_create(obj_enemy, 50);
var enemy1 = pool_get(enemy_pool);
enemy1.x = 100;
enemy1.y = 200;

// State management
object_set_state(enemy1, "patrol");
```
