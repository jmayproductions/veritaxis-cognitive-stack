extends Node
## Godot Multiplayer System - Industry Grade
## ENet/WebRTC networking, state synchronization, RPC management

class_name MultiplayerSystem

#region Configuration

@export var server_port: int = 7777
@export var max_players: int = 32
@export var server_address: String = "127.0.0.1"

#endregion

#region Signals

signal player_connected(peer_id: int)
signal player_disconnected(peer_id: int)
signal server_started
signal server_stopped
signal client_connected
signal client_disconnected
signal connection_failed(error: String)

#endregion

#region State

var peer: ENetMultiplayerPeer
var players: Dictionary = {}  # peer_id -> player_data

#endregion

func _ready() -> void:
    # Connect multiplayer signals
    multiplayer.peer_connected.connect(_on_peer_connected)
    multiplayer.peer_disconnected.connect(_on_peer_disconnected)
    multiplayer.connected_to_server.connect(_on_connected_to_server)
    multiplayer.connection_failed.connect(_on_connection_failed)
    multiplayer.server_disconnected.connect(_on_server_disconnected)
    
    print("Multiplayer System initialized - Industry Grade")

#region Server Functions

## Start server
func start_server() -> Error:
    peer = ENetMultiplayerPeer.new()
    var error = peer.create_server(server_port, max_players)
    
    if error != OK:
        push_error("Failed to start server: " + str(error))
        return error
    
    multiplayer.multiplayer_peer = peer
    
    # Add server as player
    players[1] = {"peer_id": 1, "name": "Server", "ready": false}
    
    print("Server started on port " + str(server_port))
    server_started.emit()
    return OK

## Stop server
func stop_server() -> void:
    if peer:
        peer.close()
        peer = null
    
    multiplayer.multiplayer_peer = null
    players.clear()
    
    server_stopped.emit()
    print("Server stopped")

## Kick player
func kick_player(peer_id: int) -> void:
    if multiplayer.is_server():
        peer.disconnect_peer(peer_id)
        if players.has(peer_id):
            players.erase(peer_id)

#endregion

#region Client Functions

## Join server
func join_server(address: String = server_address) -> Error:
    peer = ENetMultiplayerPeer.new()
    var error = peer.create_client(address, server_port)
    
    if error != OK:
        push_error("Failed to connect: " + str(error))
        connection_failed.emit("Failed to connect: " + str(error))
        return error
    
    multiplayer.multiplayer_peer = peer
    
    print("Connecting to " + address + ":" + str(server_port))
    return OK

## Leave server
func leave_server() -> void:
    if peer:
        peer.close()
        peer = null
    
    multiplayer.multiplayer_peer = null
    players.clear()
    
    client_disconnected.emit()
    print("Disconnected from server")

#endregion

#region Player Management

## Register player data
func register_player(peer_id: int, player_name: String, player_data: Dictionary = {}) -> void:
    players[peer_id] = {
        "peer_id": peer_id,
        "name": player_name,
        "ready": false,
        "data": player_data
    }
    
    # Sync to all clients
    if multiplayer.is_server():
        rpc("_sync_player_joined", peer_id, player_name, player_data)

@rpc("authority", "call_remote", "reliable")
func _sync_player_joined(peer_id: int, player_name: String, player_data: Dictionary) -> void:
    if not players.has(peer_id):
        players[peer_id] = {
            "peer_id": peer_id,
            "name": player_name,
            "ready": false,
            "data": player_data
        }

## Set player ready status
func set_player_ready(peer_id: int, ready: bool) -> void:
    if players.has(peer_id):
        players[peer_id].ready = ready
        
        if multiplayer.is_server():
            rpc("_sync_player_ready", peer_id, ready)

@rpc("authority", "call_remote", "reliable")
func _sync_player_ready(peer_id: int, ready: bool) -> void:
    if players.has(peer_id):
        players[peer_id].ready = ready

## Check if all players are ready
func all_players_ready() -> bool:
    for player in players.values():
        if not player.ready:
            return false
    return true

## Get player count
func get_player_count() -> int:
    return players.size()

## Get player data
func get_player_data(peer_id: int) -> Dictionary:
    return players.get(peer_id, {})

#endregion

#region State Synchronization

## Sync variable to all clients
func sync_variable(var_name: String, value: Variant) -> void:
    if multiplayer.is_server():
        rpc("_receive_sync", var_name, value)

@rpc("authority", "call_remote", "reliable")
func _receive_sync(var_name: String, value: Variant) -> void:
    # Override in derived classes to handle synced variables
    pass

## Spawn networked object
func spawn_object(scene_path: String, position: Vector3, rotation: Vector3, data: Dictionary = {}) -> void:
    if multiplayer.is_server():
        rpc("_spawn_object_on_clients", scene_path, position, rotation, data)
        _instantiate_object(scene_path, position, rotation, data)

@rpc("authority", "call_remote", "reliable")
func _spawn_object_on_clients(scene_path: String, position: Vector3, rotation: Vector3, data: Dictionary) -> void:
    _instantiate_object(scene_path, position, rotation, data)

func _instantiate_object(scene_path: String, position: Vector3, rotation: Vector3, data: Dictionary) -> void:
    var scene = load(scene_path) as PackedScene
    if scene:
        var instance = scene.instantiate()
        
        if instance is Node3D:
            instance.position = position
            instance.rotation = rotation
        elif instance is Node2D:
            instance.position = Vector2(position.x, position.y)
            instance.rotation = rotation.z
        
        # Set data
        if instance.has_method("set_network_data"):
            instance.set_network_data(data)
        
        add_child(instance)

#endregion

#region Callbacks

func _on_peer_connected(peer_id: int) -> void:
    print("Peer connected: " + str(peer_id))
    player_connected.emit(peer_id)
    
    # Send existing players to new peer
    if multiplayer.is_server():
        for pid in players:
            if pid != peer_id:
                rpc_id(peer_id, "_sync_player_joined", pid, players[pid].name, players[pid].data)

func _on_peer_disconnected(peer_id: int) -> void:
    print("Peer disconnected: " + str(peer_id))
    
    if players.has(peer_id):
        players.erase(peer_id)
    
    player_disconnected.emit(peer_id)

func _on_connected_to_server() -> void:
    print("Successfully connected to server")
    client_connected.emit()

func _on_connection_failed() -> void:
    print("Connection to server failed")
    connection_failed.emit("Connection failed")

func _on_server_disconnected() -> void:
    print("Server disconnected")
    leave_server()

#endregion

#region Utility

## Check if this instance is server
func is_server() -> bool:
    return multiplayer.is_server()

## Get local peer ID
func get_local_peer_id() -> int:
    return multiplayer.get_unique_id()

## Send chat message
@rpc("any_peer", "call_remote", "reliable")
func send_chat_message(sender_name: String, message: String) -> void:
    # Override to handle chat messages
    print("[CHAT] " + sender_name + ": " + message)

#endregion
