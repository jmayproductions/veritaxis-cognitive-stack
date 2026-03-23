"""
Godot 4 Core_Nodes Engine - Production Grade
Category: Core Systems
Description: Node lifecycle, scene tree management, node pooling
"""

class CoreNodesEngine:
    """Production-grade Godot engine for godot_core_nodes"""
    
    def __init__(self):
        self.name = "godot_core_nodes"
        self.category = "Core Systems"
        self.version = "1.0.0"
        self.description = "Node lifecycle, scene tree management, node pooling"
        
    def generate_gdscript(self):
        """Generate complete GDScript code"""
        return """extends Node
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
"""
    
    def generate_scene(self, node_name="Node"):
        """Generate Godot scene (.tscn format)"""
        return f"""[gd_scene format=3]

[node name="{node_name}" type="Node"]
script = ExtResource("1_main")
"""
    
    def generate_plugin_cfg(self):
        """Generate plugin.cfg for addon"""
        return f"""[plugin]

name="Core Nodes"
description="Node lifecycle, scene tree management, node pooling"
author="Stack Template"
version="1.0.0"
script="godot_core_nodes.gd"
"""
    
    def generate_complete_module(self, output_dir):
        """Generate all module files"""
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate GDScript
        gdscript_path = os.path.join(output_dir, f"{self.name}.gd")
        with open(gdscript_path, "w", encoding="utf-8") as f:
            f.write(self.generate_gdscript())
        
        # Generate scene
        scene_path = os.path.join(output_dir, f"{self.name}.tscn")
        with open(scene_path, "w", encoding="utf-8") as f:
            f.write(self.generate_scene())
        
        print(f"✅ {self.name}")
        return True

if __name__ == "__main__":
    engine = CoreNodesEngine()
    output_dir = r"S:\Stack Template\Modules\godot_agent\godot_core_nodes"
    engine.generate_complete_module(output_dir)
