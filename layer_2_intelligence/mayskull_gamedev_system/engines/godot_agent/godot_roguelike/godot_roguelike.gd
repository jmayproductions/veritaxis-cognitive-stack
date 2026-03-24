extends Node
## Godot Roguelike System - Industry Grade
## Procedural dungeon generation, permadeath, roguelike mechanics, loot, meta-progression

class_name RoguelikeSystem

#region Data Classes

class DungeonFloor:
    var floor_number: int = 1
    var width: int = 50
    var height: int = 50
    var rooms: Array[Room] = []
    var corridors: Array[Corridor] = []
    var tiles: Array = []  # 2D array [x][y]
    var spawn_position: Vector2i = Vector2i.ZERO
    var exit_position: Vector2i = Vector2i.ZERO
    
    func initialize() -> void:
        tiles = []
        for x in range(width):
            var column = []
            for y in range(height):
                column.append(TileType.WALL)
            tiles.append(column)
    
    func get_tile(x: int, y: int) -> int:
        if x < 0 or x >= width or y < 0 or y >= height:
            return TileType.WALL
        return tiles[x][y]
    
    func set_tile(x: int, y: int, tile_type: int) -> void:
        if x >= 0 and x < width and y >= 0 and y < height:
            tiles[x][y] = tile_type

class Room:
    var position: Vector2i = Vector2i.ZERO
    var size: Vector2i = Vector2i(5, 5)
    var room_type: String = "normal"  # "normal", "treasure", "boss", "shop", "shrine"
    var is_cleared: bool = false
    
    func get_center() -> Vector2i:
        return Vector2i(position.x + size.x / 2, position.y + size.y / 2)
    
    func contains_point(point: Vector2i) -> bool:
        return point.x >= position.x and point.x < position.x + size.x \
            and point.y >= position.y and point.y < position.y + size.y
    
    func overlaps(other: Room, padding: int = 1) -> bool:
        return position.x < other.position.x + other.size.x + padding \
            and position.x + size.x + padding > other.position.x \
            and position.y < other.position.y + other.size.y + padding \
            and position.y + size.y + padding > other.position.y

class Corridor:
    var start: Vector2i = Vector2i.ZERO
    var end: Vector2i = Vector2i.ZERO
    var width: int = 1

enum TileType {
    WALL,
    FLOOR,
    DOOR,
    STAIRS_UP,
    STAIRS_DOWN,
    CHEST,
    TRAP,
    ALTAR
}

class RunStats:
    var floors_cleared: int = 0
    var enemies_killed: int = 0
    var gold_collected: int = 0
    var items_found: int = 0
    var damage_dealt: float = 0.0
    var damage_taken: float = 0.0
    var time_elapsed: float = 0.0
    var death_cause: String = ""

class MetaProgression:
    var total_runs: int = 0
    var total_wins: int = 0
    var deepest_floor: int = 0
    var total_gold: int = 0
    var unlocked_classes: Array[String] = ["warrior"]
    var unlocked_items: Array[String] = []
    var permanent_upgrades: Dictionary = {}  # upgrade_id -> level

#endregion

#region Signals

signal floor_generated(floor: DungeonFloor)
signal room_entered(room: Room)
signal room_cleared(room: Room)
signal floor_completed(floor_number: int)
signal player_died(stats: RunStats)
signal item_found(item_id: String, rarity: String)
signal meta_progression_updated(progression: MetaProgression)

#endregion

#region Properties

@export var min_rooms: int = 5
@export var max_rooms: int = 12
@export var min_room_size: int = 4
@export var max_room_size: int = 10
@export var room_padding: int = 2
@export var corridor_width: int = 1
@export var enable_permadeath: bool = true

var current_floor: DungeonFloor = null
var current_floor_number: int = 1
var current_run_stats: RunStats = RunStats.new()
var meta_progression: MetaProgression = MetaProgression.new()
var is_run_active: bool = false

#endregion

func _ready() -> void:
    print("Roguelike System initialized - Industry Grade")

func _process(delta: float) -> void:
    if is_run_active:
        current_run_stats.time_elapsed += delta

#region Dungeon Generation

func generate_floor(floor_number: int) -> DungeonFloor:
    var floor = DungeonFloor.new()
    floor.floor_number = floor_number
    floor.width = 50 + floor_number * 5
    floor.height = 50 + floor_number * 5
    floor.initialize()
    
    # Generate rooms
    var num_rooms = randi_range(min_rooms, max_rooms)
    var attempts = 0
    var max_attempts = 100
    
    while floor.rooms.size() < num_rooms and attempts < max_attempts:
        var room = generate_random_room(floor)
        
        # Check overlap
        var overlaps = false
        for existing_room in floor.rooms:
            if room.overlaps(existing_room, room_padding):
                overlaps = true
                break
        
        if not overlaps:
            floor.rooms.append(room)
            carve_room(floor, room)
        
        attempts += 1
    
    # Generate corridors
    for i in range(floor.rooms.size() - 1):
        var corridor = connect_rooms(floor.rooms[i], floor.rooms[i + 1])
        floor.corridors.append(corridor)
        carve_corridor(floor, corridor)
    
    # Set spawn and exit
    if floor.rooms.size() > 0:
        floor.spawn_position = floor.rooms[0].get_center()
        floor.exit_position = floor.rooms[-1].get_center()
        floor.set_tile(floor.spawn_position.x, floor.spawn_position.y, TileType.STAIRS_UP)
        floor.set_tile(floor.exit_position.x, floor.exit_position.y, TileType.STAIRS_DOWN)
    
    # Add special rooms
    assign_special_rooms(floor)
    
    # Add features
    add_features(floor)
    
    current_floor = floor
    floor_generated.emit(floor)
    return floor

func generate_random_room(floor: DungeonFloor) -> Room:
    var room = Room.new()
    room.size = Vector2i(
        randi_range(min_room_size, max_room_size),
        randi_range(min_room_size, max_room_size)
    )
    room.position = Vector2i(
        randi_range(1, floor.width - room.size.x - 1),
        randi_range(1, floor.height - room.size.y - 1)
    )
    return room

func carve_room(floor: DungeonFloor, room: Room) -> void:
    for x in range(room.position.x, room.position.x + room.size.x):
        for y in range(room.position.y, room.position.y + room.size.y):
            floor.set_tile(x, y, TileType.FLOOR)

func connect_rooms(room1: Room, room2: Room) -> Corridor:
    var corridor = Corridor.new()
    corridor.start = room1.get_center()
    corridor.end = room2.get_center()
    corridor.width = corridor_width
    return corridor

func carve_corridor(floor: DungeonFloor, corridor: Corridor) -> void:
    var current = corridor.start
    
    # Horizontal first
    while current.x != corridor.end.x:
        for w in range(corridor.width):
            floor.set_tile(current.x, current.y + w, TileType.FLOOR)
        current.x += 1 if current.x < corridor.end.x else -1
    
    # Then vertical
    while current.y != corridor.end.y:
        for w in range(corridor.width):
            floor.set_tile(current.x + w, current.y, TileType.FLOOR)
        current.y += 1 if current.y < corridor.end.y else -1

func assign_special_rooms(floor: DungeonFloor) -> void:
    if floor.rooms.size() < 3:
        return
    
    # Last room is boss room
    floor.rooms[-1].room_type = "boss"
    
    # Random treasure room
    if floor.rooms.size() > 3:
        var treasure_idx = randi_range(1, floor.rooms.size() - 2)
        floor.rooms[treasure_idx].room_type = "treasure"
    
    # Random shop
    if floor.rooms.size() > 5 and randf() > 0.5:
        var shop_idx = randi_range(1, floor.rooms.size() - 2)
        if floor.rooms[shop_idx].room_type == "normal":
            floor.rooms[shop_idx].room_type = "shop"

func add_features(floor: DungeonFloor) -> void:
    # Add chests, traps, altars randomly
    for room in floor.rooms:
        if room.room_type == "treasure":
            var chest_pos = room.get_center()
            floor.set_tile(chest_pos.x, chest_pos.y, TileType.CHEST)
        elif room.room_type == "normal" and randf() > 0.7:
            # Random trap
            var trap_x = randi_range(room.position.x + 1, room.position.x + room.size.x - 2)
            var trap_y = randi_range(room.position.y + 1, room.position.y + room.size.y - 2)
            if floor.get_tile(trap_x, trap_y) == TileType.FLOOR:
                floor.set_tile(trap_x, trap_y, TileType.TRAP)

#endregion

#region Run Management

func start_new_run() -> void:
    current_floor_number = 1
    current_run_stats = RunStats.new()
    is_run_active = true
    generate_floor(current_floor_number)

func advance_to_next_floor() -> void:
    current_run_stats.floors_cleared += 1
    current_floor_number += 1
    floor_completed.emit(current_floor_number - 1)
    generate_floor(current_floor_number)

func end_run(death_cause: String = "") -> void:
    is_run_active = false
    current_run_stats.death_cause = death_cause
    
    # Update meta progression
    meta_progression.total_runs += 1
    meta_progression.deepest_floor = max(meta_progression.deepest_floor, current_run_stats.floors_cleared)
    meta_progression.total_gold += current_run_stats.gold_collected
    
    player_died.emit(current_run_stats)
    meta_progression_updated.emit(meta_progression)

#endregion

#region Room Management

func enter_room(room_position: Vector2i) -> Room:
    for room in current_floor.rooms:
        if room.contains_point(room_position):
            room_entered.emit(room)
            return room
    return null

func clear_room(room: Room) -> void:
    if not room.is_cleared:
        room.is_cleared = true
        room_cleared.emit(room)
        
        # Generate loot
        if room.room_type == "treasure":
            generate_loot(room, 3, 0.5)  # 3 items, 50% rare chance
        elif room.room_type == "boss":
            generate_loot(room, 2, 0.7)  # 2 items, 70% rare chance
        elif randf() > 0.7:
            generate_loot(room, 1, 0.2)  # 1 item, 20% rare chance

#endregion

#region Loot System

func generate_loot(room: Room, count: int, rare_chance: float) -> void:
    for i in range(count):
        var rarity = "common"
        var roll = randf()
        
        if roll < rare_chance * 0.1:
            rarity = "legendary"
        elif roll < rare_chance * 0.3:
            rarity = "epic"
        elif roll < rare_chance:
            rarity = "rare"
        
        var item_id = "item_" + str(randi() % 100)
        current_run_stats.items_found += 1
        item_found.emit(item_id, rarity)

func add_gold(amount: int) -> void:
    current_run_stats.gold_collected += amount

#endregion

#region Stats Tracking

func track_enemy_kill() -> void:
    current_run_stats.enemies_killed += 1

func track_damage_dealt(amount: float) -> void:
    current_run_stats.damage_dealt += amount

func track_damage_taken(amount: float) -> void:
    current_run_stats.damage_taken += amount

#endregion

#region Meta Progression

func unlock_class(class_id: String) -> void:
    if not meta_progression.unlocked_classes.has(class_id):
        meta_progression.unlocked_classes.append(class_id)
        meta_progression_updated.emit(meta_progression)

func unlock_item(item_id: String) -> void:
    if not meta_progression.unlocked_items.has(item_id):
        meta_progression.unlocked_items.append(item_id)
        meta_progression_updated.emit(meta_progression)

func upgrade_permanent(upgrade_id: String) -> bool:
    var current_level = meta_progression.permanent_upgrades.get(upgrade_id, 0)
    var cost = calculate_upgrade_cost(upgrade_id, current_level)
    
    if meta_progression.total_gold >= cost:
        meta_progression.total_gold -= cost
        meta_progression.permanent_upgrades[upgrade_id] = current_level + 1
        meta_progression_updated.emit(meta_progression)
        return true
    
    return false

func calculate_upgrade_cost(upgrade_id: String, level: int) -> int:
    return 100 * (level + 1) * (level + 1)

func get_permanent_upgrade_level(upgrade_id: String) -> int:
    return meta_progression.permanent_upgrades.get(upgrade_id, 0)

#endregion

#region Utility

func get_room_at_position(position: Vector2i) -> Room:
    for room in current_floor.rooms:
        if room.contains_point(position):
            return room
    return null

func is_walkable(position: Vector2i) -> bool:
    if current_floor == null:
        return false
    
    var tile = current_floor.get_tile(position.x, position.y)
    return tile in [TileType.FLOOR, TileType.DOOR, TileType.STAIRS_UP, TileType.STAIRS_DOWN]

func get_neighboring_floor_tiles(position: Vector2i) -> Array[Vector2i]:
    var neighbors: Array[Vector2i] = []
    var directions = [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]
    
    for dir in directions:
        var check_pos = position + dir
        if is_walkable(check_pos):
            neighbors.append(check_pos)
    
    return neighbors

#endregion

#region Serialization

func save_meta_progression() -> Dictionary:
    return {
        "total_runs": meta_progression.total_runs,
        "total_wins": meta_progression.total_wins,
        "deepest_floor": meta_progression.deepest_floor,
        "total_gold": meta_progression.total_gold,
        "unlocked_classes": meta_progression.unlocked_classes,
        "unlocked_items": meta_progression.unlocked_items,
        "permanent_upgrades": meta_progression.permanent_upgrades
    }

func load_meta_progression(data: Dictionary) -> void:
    meta_progression.total_runs = data.get("total_runs", 0)
    meta_progression.total_wins = data.get("total_wins", 0)
    meta_progression.deepest_floor = data.get("deepest_floor", 0)
    meta_progression.total_gold = data.get("total_gold", 0)
    meta_progression.unlocked_classes = data.get("unlocked_classes", ["warrior"])
    meta_progression.unlocked_items = data.get("unlocked_items", [])
    meta_progression.permanent_upgrades = data.get("permanent_upgrades", {})

#endregion
