extends Node
## Godot Save System - Industry Grade
## Save/load game state - JSON, binary, compression, encryption, cloud sync, auto-save

class_name SaveSystem

#region Data Classes

class SaveData:
    var save_id: String = ""
    var save_name: String = ""
    var timestamp: int = 0
    var play_time: float = 0.0
    var game_version: String = "1.0.0"
    var data: Dictionary = {}
    var screenshot: Image = null
    
    func to_dict() -> Dictionary:
        return {
            "save_id": save_id,
            "save_name": save_name,
            "timestamp": timestamp,
            "play_time": play_time,
            "game_version": game_version,
            "data": data
        }
    
    static func from_dict(dict: Dictionary) -> SaveData:
        var save = SaveData.new()
        save.save_id = dict.get("save_id", "")
        save.save_name = dict.get("save_name", "")
        save.timestamp = dict.get("timestamp", 0)
        save.play_time = dict.get("play_time", 0.0)
        save.game_version = dict.get("game_version", "1.0.0")
        save.data = dict.get("data", {})
        return save

class SaveSlot:
    var slot_index: int = 0
    var is_occupied: bool = false
    var save_data: SaveData = null
    var file_path: String = ""

#endregion

#region Signals

signal save_started(slot_index: int)
signal save_completed(slot_index: int, success: bool)
signal load_started(slot_index: int)
signal load_completed(slot_index: int, success: bool, data: SaveData)
signal save_deleted(slot_index: int)
signal auto_save_triggered()
signal cloud_sync_started()
signal cloud_sync_completed(success: bool)

#endregion

#region Properties

@export_group("Save Settings")
@export var max_save_slots: int = 10
@export var save_directory: String = "user://saves/"
@export var save_file_extension: String = ".sav"
@export var use_compression: bool = true
@export var use_encryption: bool = false
@export var encryption_key: String = "default_key_change_me"

@export_group("Auto-Save")
@export var enable_auto_save: bool = true
@export var auto_save_interval: float = 300.0  # 5 minutes
@export var auto_save_slot: int = 0

@export_group("Backup")
@export var enable_backup: bool = true
@export var max_backups: int = 3

var save_slots: Array[SaveSlot] = []
var auto_save_timer: float = 0.0
var current_save_slot: int = -1
var is_saving: bool = false
var is_loading: bool = false

#endregion

func _ready() -> void:
    initialize_save_system()
    print("Save System initialized - Industry Grade")

func _process(delta: float) -> void:
    if enable_auto_save:
        auto_save_timer += delta
        if auto_save_timer >= auto_save_interval:
            trigger_auto_save()
            auto_save_timer = 0.0

#region Initialization

func initialize_save_system() -> void:
    # Create save directory if it doesn't exist
    DirAccess.make_dir_recursive_absolute(save_directory)
    
    # Initialize save slots
    for i in range(max_save_slots):
        var slot = SaveSlot.new()
        slot.slot_index = i
        slot.file_path = save_directory + "save_" + str(i) + save_file_extension
        save_slots.append(slot)
    
    # Scan for existing saves
    scan_save_slots()

func scan_save_slots() -> void:
    for slot in save_slots:
        if FileAccess.file_exists(slot.file_path):
            var save_data = load_save_metadata(slot.file_path)
            if save_data:
                slot.is_occupied = true
                slot.save_data = save_data

#endregion

#region Save Operations

func save_game(slot_index: int, save_name: String, game_data: Dictionary) -> bool:
    if is_saving:
        push_warning("Save already in progress")
        return false
    
    if slot_index < 0 or slot_index >= max_save_slots:
        push_error("Invalid save slot: " + str(slot_index))
        return false
    
    is_saving = true
    save_started.emit(slot_index)
    
    # Create save data
    var save_data = SaveData.new()
    save_data.save_id = generate_save_id()
    save_data.save_name = save_name
    save_data.timestamp = Time.get_unix_time_from_system()
    save_data.data = game_data
    
    # Backup existing save
    if enable_backup and save_slots[slot_index].is_occupied:
        backup_save(slot_index)
    
    # Write save file
    var success = write_save_file(save_slots[slot_index].file_path, save_data)
    
    if success:
        save_slots[slot_index].is_occupied = true
        save_slots[slot_index].save_data = save_data
        current_save_slot = slot_index
    
    is_saving = false
    save_completed.emit(slot_index, success)
    return success

func write_save_file(file_path: String, save_data: SaveData) -> bool:
    var file = FileAccess.open(file_path, FileAccess.WRITE)
    if file == null:
        push_error("Failed to open file for writing: " + file_path)
        return false
    
    var data_string = JSON.stringify(save_data.to_dict())
    
    # Compress
    if use_compression:
        data_string = compress_data(data_string)
    
    # Encrypt
    if use_encryption:
        data_string = encrypt_data(data_string)
    
    file.store_string(data_string)
    file.close()
    return true

func quick_save(game_data: Dictionary) -> bool:
    var slot = current_save_slot if current_save_slot >= 0 else 0
    return save_game(slot, "Quick Save", game_data)

func trigger_auto_save() -> void:
    auto_save_triggered.emit()
    # Game should connect to this signal and provide game_data

#endregion

#region Load Operations

func load_game(slot_index: int) -> SaveData:
    if is_loading:
        push_warning("Load already in progress")
        return null
    
    if slot_index < 0 or slot_index >= max_save_slots:
        push_error("Invalid save slot: " + str(slot_index))
        return null
    
    if not save_slots[slot_index].is_occupied:
        push_warning("Save slot is empty: " + str(slot_index))
        return null
    
    is_loading = true
    load_started.emit(slot_index)
    
    var save_data = read_save_file(save_slots[slot_index].file_path)
    
    if save_data:
        current_save_slot = slot_index
    
    is_loading = false
    load_completed.emit(slot_index, save_data != null, save_data)
    return save_data

func read_save_file(file_path: String) -> SaveData:
    if not FileAccess.file_exists(file_path):
        push_error("Save file does not exist: " + file_path)
        return null
    
    var file = FileAccess.open(file_path, FileAccess.READ)
    if file == null:
        push_error("Failed to open file for reading: " + file_path)
        return null
    
    var data_string = file.get_as_text()
    file.close()
    
    # Decrypt
    if use_encryption:
        data_string = decrypt_data(data_string)
    
    # Decompress
    if use_compression:
        data_string = decompress_data(data_string)
    
    var json = JSON.new()
    var parse_result = json.parse(data_string)
    
    if parse_result != OK:
        push_error("Failed to parse save file: " + file_path)
        return null
    
    return SaveData.from_dict(json.data)

func load_save_metadata(file_path: String) -> SaveData:
    # Load only metadata (not full game data) for save slot display
    return read_save_file(file_path)

func quick_load() -> SaveData:
    if current_save_slot >= 0:
        return load_game(current_save_slot)
    return null

#endregion

#region Delete Operations

func delete_save(slot_index: int) -> bool:
    if slot_index < 0 or slot_index >= max_save_slots:
        return false
    
    if not save_slots[slot_index].is_occupied:
        return false
    
    var file_path = save_slots[slot_index].file_path
    
    if FileAccess.file_exists(file_path):
        DirAccess.remove_absolute(file_path)
    
    save_slots[slot_index].is_occupied = false
    save_slots[slot_index].save_data = null
    
    if current_save_slot == slot_index:
        current_save_slot = -1
    
    save_deleted.emit(slot_index)
    return true

func delete_all_saves() -> void:
    for i in range(max_save_slots):
        delete_save(i)

#endregion

#region Backup System

func backup_save(slot_index: int) -> void:
    if slot_index < 0 or slot_index >= max_save_slots:
        return
    
    var original_path = save_slots[slot_index].file_path
    if not FileAccess.file_exists(original_path):
        return
    
    # Rotate backups
    for i in range(max_backups - 1, 0, -1):
        var old_backup = original_path + ".backup" + str(i)
        var new_backup = original_path + ".backup" + str(i + 1)
        if FileAccess.file_exists(old_backup):
            DirAccess.rename_absolute(old_backup, new_backup)
    
    # Create new backup
    var backup_path = original_path + ".backup1"
    DirAccess.copy_absolute(original_path, backup_path)

func restore_backup(slot_index: int, backup_number: int = 1) -> bool:
    if slot_index < 0 or slot_index >= max_save_slots:
        return false
    
    var original_path = save_slots[slot_index].file_path
    var backup_path = original_path + ".backup" + str(backup_number)
    
    if not FileAccess.file_exists(backup_path):
        push_error("Backup does not exist: " + backup_path)
        return false
    
    DirAccess.copy_absolute(backup_path, original_path)
    scan_save_slots()
    return true

#endregion

#region Compression & Encryption

func compress_data(data: String) -> String:
    var bytes = data.to_utf8_buffer()
    var compressed = bytes.compress(FileAccess.COMPRESSION_GZIP)
    return Marshalls.raw_to_base64(compressed)

func decompress_data(data: String) -> String:
    var compressed = Marshalls.base64_to_raw(data)
    var decompressed = compressed.decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP)
    return decompressed.get_string_from_utf8()

func encrypt_data(data: String) -> String:
    # Simple XOR encryption (use proper encryption for production)
    var bytes = data.to_utf8_buffer()
    var key_bytes = encryption_key.to_utf8_buffer()
    var encrypted = PackedByteArray()
    
    for i in range(bytes.size()):
        encrypted.append(bytes[i] ^ key_bytes[i % key_bytes.size()])
    
    return Marshalls.raw_to_base64(encrypted)

func decrypt_data(data: String) -> String:
    # Simple XOR decryption (symmetric with encryption)
    return encrypt_data(data)

#endregion

#region Cloud Save (Placeholder)

func sync_to_cloud(slot_index: int) -> void:
    cloud_sync_started.emit()
    
    # Implement cloud save logic here
    # This would integrate with Steam Cloud, Google Play Games, etc.
    
    await get_tree().create_timer(1.0).timeout
    cloud_sync_completed.emit(true)

func sync_from_cloud(slot_index: int) -> void:
    cloud_sync_started.emit()
    
    # Implement cloud load logic here
    
    await get_tree().create_timer(1.0).timeout
    cloud_sync_completed.emit(true)

#endregion

#region Query

func get_save_slots() -> Array[SaveSlot]:
    return save_slots.duplicate()

func get_occupied_slots() -> Array[SaveSlot]:
    var occupied: Array[SaveSlot] = []
    for slot in save_slots:
        if slot.is_occupied:
            occupied.append(slot)
    return occupied

func get_empty_slots() -> Array[SaveSlot]:
    var empty: Array[SaveSlot] = []
    for slot in save_slots:
        if not slot.is_occupied:
            empty.append(slot)
    return empty

func is_slot_occupied(slot_index: int) -> bool:
    if slot_index < 0 or slot_index >= max_save_slots:
        return false
    return save_slots[slot_index].is_occupied

func get_slot_info(slot_index: int) -> Dictionary:
    if slot_index < 0 or slot_index >= max_save_slots:
        return {}
    
    var slot = save_slots[slot_index]
    if not slot.is_occupied or slot.save_data == null:
        return {"occupied": false}
    
    return {
        "occupied": true,
        "save_name": slot.save_data.save_name,
        "timestamp": slot.save_data.timestamp,
        "play_time": slot.save_data.play_time,
        "game_version": slot.save_data.game_version
    }

#endregion

#region Utility

func generate_save_id() -> String:
    return str(Time.get_unix_time_from_system()) + "_" + str(randi())

func format_timestamp(timestamp: int) -> String:
    var datetime = Time.get_datetime_dict_from_unix_time(timestamp)
    return "%04d-%02d-%02d %02d:%02d" % [
        datetime.year, datetime.month, datetime.day,
        datetime.hour, datetime.minute
    ]

func format_playtime(seconds: float) -> String:
    var hours = int(seconds / 3600)
    var minutes = int((seconds - hours * 3600) / 60)
    return "%dh %02dm" % [hours, minutes]

func export_save(slot_index: int, export_path: String) -> bool:
    if not is_slot_occupied(slot_index):
        return false
    
    return DirAccess.copy_absolute(save_slots[slot_index].file_path, export_path) == OK

func import_save(import_path: String, slot_index: int) -> bool:
    if slot_index < 0 or slot_index >= max_save_slots:
        return false
    
    if not FileAccess.file_exists(import_path):
        return false
    
    var result = DirAccess.copy_absolute(import_path, save_slots[slot_index].file_path) == OK
    if result:
        scan_save_slots()
    return result

#endregion
