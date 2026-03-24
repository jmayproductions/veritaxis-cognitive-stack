extends Node
## Godot Core Node Management System
## Handles node lifecycle, scene tree operations, and node pooling

class_name CoreNodeSystem

## Node pooling for performance optimization
var _node_pools: Dictionary = {}

## Initialize the core node system
func _ready() -> void:
    print("Core Node System initialized")

## Create a node pool for reusable nodes
func create_node_pool(scene: PackedScene, initial_size: int = 20) -> String:
    var pool_id = str(scene.resource_path)
    var pool = []
    
    for i in range(initial_size):
        var node = scene.instantiate()
        node.process_mode = Node.PROCESS_MODE_DISABLED
        node.visible = false
        add_child(node)
        pool.append(node)
    
    _node_pools[pool_id] = pool
    return pool_id

## Get node from pool
func get_from_pool(pool_id: String) -> Node:
    if not _node_pools.has(pool_id):
        push_error("Pool not found: " + pool_id)
        return null
    
    var pool = _node_pools[pool_id]
    if pool.is_empty():
        push_warning("Pool exhausted: " + pool_id)
        return null
    
    var node = pool.pop_front()
    node.process_mode = Node.PROCESS_MODE_INHERIT
    node.visible = true
    return node

## Return node to pool
func return_to_pool(pool_id: String, node: Node) -> void:
    if not _node_pools.has(pool_id):
        push_error("Pool not found: " + pool_id)
        return
    
    node.process_mode = Node.PROCESS_MODE_DISABLED
    node.visible = false
    _node_pools[pool_id].append(node)

## Find nodes by group
func find_nodes_in_group(group_name: String) -> Array[Node]:
    return get_tree().get_nodes_in_group(group_name)

## Safe node removal with cleanup
func safe_remove_node(node: Node, free_after: bool = true) -> void:
    if not is_instance_valid(node):
        return
    
    if node.is_inside_tree():
        node.get_parent().remove_child(node)
    
    if free_after:
        node.queue_free()

## Defer node instantiation to avoid physics issues
func deferred_instantiate(scene: PackedScene, parent: Node, position: Vector2 = Vector2.ZERO) -> Node:
    var node = scene.instantiate()
    parent.call_deferred("add_child", node)
    if node is Node2D:
        node.position = position
    elif node is Node3D:
        node.position = Vector3(position.x, 0, position.y)
    return node

## Traverse scene tree with callback
func traverse_tree(node: Node, callback: Callable) -> void:
    callback.call(node)
    for child in node.get_children():
        traverse_tree(child, callback)
