extends Node
## Godot Audio System - Industry Grade
## Audio management - sound effects, music, 3D spatial audio, mixing, ducking, transitions

class_name AudioSystem

#region Data Classes

class AudioTrack:
    var track_name: String = ""
    var audio_stream: AudioStream = null
    var volume_db: float = 0.0
    var pitch_scale: float = 1.0
    var loop: bool = false
    var fade_in_duration: float = 0.0
    var fade_out_duration: float = 0.0

class AudioLayer:
    var layer_name: String = ""
    var tracks: Array[AudioTrack] = []
    var volume_db: float = 0.0
    var is_muted: bool = false
    var is_solo: bool = false

class SoundEffect:
    var sound_id: String = ""
    var audio_stream: AudioStream = null
    var volume_db: float = 0.0
    var pitch_variation: float = 0.0  # Random pitch variance
    var max_instances: int = 5  # Limit concurrent plays
    var cooldown: float = 0.0  # Minimum time between plays
    var last_play_time: float = 0.0
    var active_instances: int = 0

#endregion

#region Signals

signal music_started(track_name: String)
signal music_stopped(track_name: String)
signal music_faded_out(track_name: String)
signal sound_played(sound_id: String)
signal volume_changed(bus: String, volume: float)
signal audio_bus_muted(bus: String, muted: bool)

#endregion

#region Properties

@export_group("Music")
@export var music_bus: String = "Music"
@export var default_music_volume: float = 0.0
@export var music_fade_duration: float = 2.0

@export_group("SFX")
@export var sfx_bus: String = "SFX"
@export var default_sfx_volume: float = 0.0
@export var max_sfx_voices: int = 32

@export_group("3D Audio")
@export var enable_3d_audio: bool = true
@export var max_3d_distance: float = 50.0
@export var attenuation_model: int = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE

@export_group("Ducking")
@export var enable_ducking: bool = true
@export var duck_amount: float = -10.0
@export var duck_fade_time: float = 0.5

# Audio players
var music_player: AudioStreamPlayer = null
var music_crossfade_player: AudioStreamPlayer = null
var sfx_player_pool: Array[AudioStreamPlayer] = []
var audio_3d_player_pool: Array[AudioStreamPlayer3D] = []

# State
var current_music_track: String = ""
var queued_music_track: String = ""
var is_music_fading: bool = false
var registered_sounds: Dictionary = {}  # sound_id -> SoundEffect
var music_tracks: Dictionary = {}  # track_name -> AudioTrack
var audio_layers: Dictionary = {}  # layer_name -> AudioLayer

# Volume settings
var master_volume: float = 1.0
var music_volume: float = 1.0
var sfx_volume: float = 1.0

#endregion

func _ready() -> void:
    initialize_audio_system()
    print("Audio System initialized - Industry Grade")

func _process(delta: float) -> void:
    # Update cooldowns
    for sound_id in registered_sounds:
        var sound = registered_sounds[sound_id]
        if sound.last_play_time > 0:
            sound.last_play_time += delta

#region Initialization

func initialize_audio_system() -> void:
    # Create music players
    music_player = AudioStreamPlayer.new()
    music_player.bus = music_bus
    add_child(music_player)
    
    music_crossfade_player = AudioStreamPlayer.new()
    music_crossfade_player.bus = music_bus
    add_child(music_crossfade_player)
    
    # Create SFX player pool
    for i in range(max_sfx_voices):
        var player = AudioStreamPlayer.new()
        player.bus = sfx_bus
        add_child(player)
        sfx_player_pool.append(player)
    
    # Create 3D audio player pool
    if enable_3d_audio:
        for i in range(max_sfx_voices):
            var player = AudioStreamPlayer3D.new()
            player.bus = sfx_bus
            player.max_distance = max_3d_distance
            player.attenuation_model = attenuation_model
            add_child(player)
            audio_3d_player_pool.append(player)
    
    # Set initial volumes
    set_master_volume(master_volume)
    set_music_volume(music_volume)
    set_sfx_volume(sfx_volume)

#endregion

#region Music System

func register_music_track(track_name: String, audio_stream: AudioStream, loop: bool = true) -> void:
    var track = AudioTrack.new()
    track.track_name = track_name
    track.audio_stream = audio_stream
    track.loop = loop
    music_tracks[track_name] = track

func play_music(track_name: String, fade_in: bool = true) -> void:
    if not music_tracks.has(track_name):
        push_warning("Music track not found: " + track_name)
        return
    
    var track = music_tracks[track_name]
    
    # Stop current music if playing
    if music_player.playing:
        if fade_in:
            crossfade_music(track_name)
            return
        else:
            stop_music(false)
    
    # Play new track
    music_player.stream = track.audio_stream
    music_player.volume_db = track.volume_db if not fade_in else -80.0
    music_player.pitch_scale = track.pitch_scale
    music_player.play()
    
    current_music_track = track_name
    music_started.emit(track_name)
    
    # Fade in
    if fade_in:
        fade_music_volume(music_player, track.volume_db, music_fade_duration)

func crossfade_music(new_track_name: String) -> void:
    if is_music_fading:
        return
    
    if not music_tracks.has(new_track_name):
        push_warning("Music track not found: " + new_track_name)
        return
    
    is_music_fading = true
    var new_track = music_tracks[new_track_name]
    
    # Start new track on crossfade player
    music_crossfade_player.stream = new_track.audio_stream
    music_crossfade_player.volume_db = -80.0
    music_crossfade_player.pitch_scale = new_track.pitch_scale
    music_crossfade_player.play()
    
    # Fade out old, fade in new
    fade_music_volume(music_player, -80.0, music_fade_duration)
    fade_music_volume(music_crossfade_player, new_track.volume_db, music_fade_duration)
    
    await get_tree().create_timer(music_fade_duration).timeout
    
    # Swap players
    music_player.stop()
    var temp = music_player
    music_player = music_crossfade_player
    music_crossfade_player = temp
    
    current_music_track = new_track_name
    is_music_fading = false

func stop_music(fade_out: bool = true) -> void:
    if not music_player.playing:
        return
    
    if fade_out:
        fade_music_volume(music_player, -80.0, music_fade_duration)
        await get_tree().create_timer(music_fade_duration).timeout
        music_faded_out.emit(current_music_track)
    
    music_player.stop()
    music_stopped.emit(current_music_track)
    current_music_track = ""

func pause_music() -> void:
    music_player.stream_paused = true

func resume_music() -> void:
    music_player.stream_paused = false

func fade_music_volume(player: AudioStreamPlayer, target_db: float, duration: float) -> void:
    var tween = create_tween()
    tween.tween_property(player, "volume_db", target_db, duration)

#endregion

#region Sound Effects

func register_sound(sound_id: String, audio_stream: AudioStream, volume_db: float = 0.0, 
                    pitch_variation: float = 0.0, max_instances: int = 5) -> void:
    var sound = SoundEffect.new()
    sound.sound_id = sound_id
    sound.audio_stream = audio_stream
    sound.volume_db = volume_db
    sound.pitch_variation = pitch_variation
    sound.max_instances = max_instances
    registered_sounds[sound_id] = sound

func play_sound(sound_id: String, volume_override: float = -999.0) -> void:
    if not registered_sounds.has(sound_id):
        push_warning("Sound not registered: " + sound_id)
        return
    
    var sound = registered_sounds[sound_id]
    
    # Check cooldown
    if sound.cooldown > 0 and sound.last_play_time < sound.cooldown:
        return
    
    # Check max instances
    if sound.active_instances >= sound.max_instances:
        return
    
    # Find available player
    var player = get_available_sfx_player()
    if player == null:
        return
    
    # Set up player
    player.stream = sound.audio_stream
    player.volume_db = volume_override if volume_override > -999.0 else sound.volume_db
    player.pitch_scale = 1.0 + randf_range(-sound.pitch_variation, sound.pitch_variation)
    
    # Play
    player.play()
    sound.active_instances += 1
    sound.last_play_time = 0.0
    sound_played.emit(sound_id)
    
    # Cleanup when finished
    player.finished.connect(func(): 
        sound.active_instances = max(0, sound.active_instances - 1)
    , CONNECT_ONE_SHOT)

func play_sound_3d(sound_id: String, position: Vector3, volume_override: float = -999.0) -> void:
    if not enable_3d_audio:
        play_sound(sound_id, volume_override)
        return
    
    if not registered_sounds.has(sound_id):
        push_warning("Sound not registered: " + sound_id)
        return
    
    var sound = registered_sounds[sound_id]
    
    # Find available 3D player
    var player = get_available_3d_player()
    if player == null:
        return
    
    # Set up player
    player.stream = sound.audio_stream
    player.volume_db = volume_override if volume_override > -999.0 else sound.volume_db
    player.pitch_scale = 1.0 + randf_range(-sound.pitch_variation, sound.pitch_variation)
    player.global_position = position
    
    # Play
    player.play()
    sound.active_instances += 1
    sound_played.emit(sound_id)
    
    # Cleanup when finished
    player.finished.connect(func(): 
        sound.active_instances = max(0, sound.active_instances - 1)
    , CONNECT_ONE_SHOT)

func get_available_sfx_player() -> AudioStreamPlayer:
    for player in sfx_player_pool:
        if not player.playing:
            return player
    return null

func get_available_3d_player() -> AudioStreamPlayer3D:
    for player in audio_3d_player_pool:
        if not player.playing:
            return player
    return null

#endregion

#region Volume Control

func set_master_volume(volume: float) -> void:
    master_volume = clamp(volume, 0.0, 1.0)
    var db = linear_to_db(master_volume)
    AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Master"), db)
    volume_changed.emit("Master", master_volume)

func set_music_volume(volume: float) -> void:
    music_volume = clamp(volume, 0.0, 1.0)
    var db = linear_to_db(music_volume)
    var bus_idx = AudioServer.get_bus_index(music_bus)
    if bus_idx >= 0:
        AudioServer.set_bus_volume_db(bus_idx, db)
    volume_changed.emit(music_bus, music_volume)

func set_sfx_volume(volume: float) -> void:
    sfx_volume = clamp(volume, 0.0, 1.0)
    var db = linear_to_db(sfx_volume)
    var bus_idx = AudioServer.get_bus_index(sfx_bus)
    if bus_idx >= 0:
        AudioServer.set_bus_volume_db(bus_idx, db)
    volume_changed.emit(sfx_bus, sfx_volume)

func mute_bus(bus_name: String, muted: bool) -> void:
    var bus_idx = AudioServer.get_bus_index(bus_name)
    if bus_idx >= 0:
        AudioServer.set_bus_mute(bus_idx, muted)
        audio_bus_muted.emit(bus_name, muted)

func linear_to_db(linear: float) -> float:
    if linear <= 0.0:
        return -80.0
    return 20.0 * log(linear) / log(10.0)

#endregion

#region Audio Ducking

func duck_music(duck: bool) -> void:
    if not enable_ducking:
        return
    
    var target_db = default_music_volume if not duck else default_music_volume + duck_amount
    fade_music_volume(music_player, target_db, duck_fade_time)

#endregion

#region Layered Music

func create_audio_layer(layer_name: String) -> AudioLayer:
    var layer = AudioLayer.new()
    layer.layer_name = layer_name
    audio_layers[layer_name] = layer
    return layer

func add_track_to_layer(layer_name: String, track: AudioTrack) -> void:
    if audio_layers.has(layer_name):
        audio_layers[layer_name].tracks.append(track)

func set_layer_volume(layer_name: String, volume_db: float) -> void:
    if audio_layers.has(layer_name):
        audio_layers[layer_name].volume_db = volume_db

func mute_layer(layer_name: String, muted: bool) -> void:
    if audio_layers.has(layer_name):
        audio_layers[layer_name].is_muted = muted

#endregion

#region Query

func is_music_playing() -> bool:
    return music_player.playing

func get_current_music_track() -> String:
    return current_music_track

func get_music_position() -> float:
    return music_player.get_playback_position()

#endregion
