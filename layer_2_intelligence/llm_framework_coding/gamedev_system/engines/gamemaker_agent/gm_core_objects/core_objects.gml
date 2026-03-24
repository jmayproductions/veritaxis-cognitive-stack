
/// @description Core Object Management System
/// @category Object System

#region Object Registry

/// @function object_register(object_id, parent_id)
/// @param {Asset.GMObject} object_id - Object to register
/// @param {Asset.GMObject} parent_id - Parent object (noone for root)
/// @description Register object in hierarchy system
function object_register(object_id, parent_id) {
    if (!variable_global_exists("__object_registry")) {
        global.__object_registry = ds_map_create();
        global.__object_hierarchy = ds_map_create();
        global.__object_children = ds_map_create();
    }
    
    var obj_name = object_get_name(object_id);
    ds_map_add(global.__object_registry, obj_name, object_id);
    
    // Set parent relationship
    if (parent_id != noone) {
        ds_map_add(global.__object_hierarchy, object_id, parent_id);
        
        // Add to parent's children list
        var parent_name = object_get_name(parent_id);
        if (!ds_map_exists(global.__object_children, parent_name)) {
            ds_map_add(global.__object_children, parent_name, ds_list_create());
        }
        var children = ds_map_find_value(global.__object_children, parent_name);
        ds_list_add(children, object_id);
    }
    
    return true;
}

/// @function object_get_parent(object_id)
/// @param {Asset.GMObject} object_id
/// @returns {Asset.GMObject}
function object_get_parent(object_id) {
    if (!ds_map_exists(global.__object_hierarchy, object_id)) {
        return noone;
    }
    return ds_map_find_value(global.__object_hierarchy, object_id);
}

/// @function object_get_children(object_id)
/// @param {Asset.GMObject} object_id
/// @returns {Id.DsList}
function object_get_children(object_id) {
    var obj_name = object_get_name(object_id);
    if (!ds_map_exists(global.__object_children, obj_name)) {
        return noone;
    }
    return ds_map_find_value(global.__object_children, obj_name);
}

/// @function object_is_ancestor(object_id, ancestor_id)
/// @param {Asset.GMObject} object_id
/// @param {Asset.GMObject} ancestor_id
/// @returns {Bool}
function object_is_ancestor(object_id, ancestor_id) {
    var current = object_id;
    while (current != noone) {
        if (current == ancestor_id) return true;
        current = object_get_parent(current);
    }
    return false;
}

#endregion

#region Instance Management

/// @function instance_create_managed(x, y, object_id, persistent, layer_id)
/// @param {Real} x
/// @param {Real} y
/// @param {Asset.GMObject} object_id
/// @param {Bool} persistent
/// @param {Id.Layer} layer_id
/// @returns {Id.Instance}
function instance_create_managed(x, y, object_id, persistent = false, layer_id = "Instances") {
    var inst = instance_create_layer(x, y, layer_id, object_id);
    inst.persistent = persistent;
    
    // Register in global instance tracker
    if (!variable_global_exists("__managed_instances")) {
        global.__managed_instances = ds_list_create();
    }
    ds_list_add(global.__managed_instances, inst);
    
    return inst;
}

/// @function instance_destroy_managed(instance_id)
/// @param {Id.Instance} instance_id
function instance_destroy_managed(instance_id) {
    if (instance_exists(instance_id)) {
        // Remove from tracking
        var idx = ds_list_find_index(global.__managed_instances, instance_id);
        if (idx != -1) {
            ds_list_delete(global.__managed_instances, idx);
        }
        instance_destroy(instance_id);
    }
}

/// @function instance_get_all_of_type(object_id)
/// @param {Asset.GMObject} object_id
/// @returns {Array}
function instance_get_all_of_type(object_id) {
    var instances = [];
    var inst = instance_find(object_id, 0);
    var n = 0;
    
    while (instance_exists(inst)) {
        instances[n] = inst;
        n++;
        inst = instance_find(object_id, n);
    }
    
    return instances;
}

/// @function instance_get_nearest(x, y, object_id)
/// @param {Real} x
/// @param {Real} y
/// @param {Asset.GMObject} object_id
/// @returns {Id.Instance}
function instance_get_nearest(x, y, object_id) {
    return instance_nearest(x, y, object_id);
}

/// @function instance_count_type(object_id)
/// @param {Asset.GMObject} object_id
/// @returns {Real}
function instance_count_type(object_id) {
    return instance_number(object_id);
}

#endregion

#region Object Pooling

/// @function pool_create(object_id, initial_size)
/// @param {Asset.GMObject} object_id
/// @param {Real} initial_size
/// @returns {Id.DsList}
function pool_create(object_id, initial_size = 20) {
    var pool = ds_list_create();
    
    repeat(initial_size) {
        var inst = instance_create_depth(0, 0, 0, object_id);
        inst.visible = false;
        inst.active = false;
        ds_list_add(pool, inst);
    }
    
    return pool;
}

/// @function pool_get(pool_id)
/// @param {Id.DsList} pool_id
/// @returns {Id.Instance}
function pool_get(pool_id) {
    if (ds_list_size(pool_id) == 0) {
        show_debug_message("Warning: Pool exhausted, creating new instance");
        return noone;
    }
    
    var inst = ds_list_find_value(pool_id, 0);
    ds_list_delete(pool_id, 0);
    
    inst.visible = true;
    inst.active = true;
    
    return inst;
}

/// @function pool_return(pool_id, instance_id)
/// @param {Id.DsList} pool_id
/// @param {Id.Instance} instance_id
function pool_return(pool_id, instance_id) {
    if (instance_exists(instance_id)) {
        instance_id.visible = false;
        instance_id.active = false;
        instance_id.x = 0;
        instance_id.y = 0;
        ds_list_add(pool_id, instance_id);
    }
}

#endregion

#region Object State System

/// @function object_set_state(instance_id, state_name)
/// @param {Id.Instance} instance_id
/// @param {String} state_name
function object_set_state(instance_id, state_name) {
    if (!instance_exists(instance_id)) return;
    
    if (!variable_instance_exists(instance_id, "__state")) {
        instance_id.__state = "";
        instance_id.__previous_state = "";
    }
    
    instance_id.__previous_state = instance_id.__state;
    instance_id.__state = state_name;
    
    // Trigger state change event if it exists
    if (variable_instance_exists(instance_id, "on_state_change")) {
        instance_id.on_state_change(state_name, instance_id.__previous_state);
    }
}

/// @function object_get_state(instance_id)
/// @param {Id.Instance} instance_id
/// @returns {String}
function object_get_state(instance_id) {
    if (!instance_exists(instance_id)) return "";
    if (!variable_instance_exists(instance_id, "__state")) return "";
    return instance_id.__state;
}

#endregion

show_debug_message("Core Objects System loaded - Production Grade v2.0");
