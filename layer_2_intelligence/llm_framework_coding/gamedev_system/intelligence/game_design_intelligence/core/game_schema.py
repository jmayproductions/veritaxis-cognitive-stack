"""
Pydantic schemas for game design data structures.
"""

from typing import List, Dict, Optional, Literal, Any
from pydantic import BaseModel, Field
from enum import Enum


class ConsoleEra(str, Enum):
    """Console generation eras."""
    FIRST_GEN = "1970s"
    SECOND_GEN = "1980s"
    THIRD_GEN = "1990s"
    FOURTH_GEN = "2000s"
    FIFTH_GEN = "2010s"


class GameGenre(str, Enum):
    """Game genres."""
    PLATFORMER = "platformer"
    ROGUELIKE = "roguelike"
    METROIDVANIA = "metroidvania"
    RPG = "rpg"
    ACTION = "action"
    ADVENTURE = "adventure"
    PUZZLE = "puzzle"
    SHOOTER = "shooter"
    STRATEGY = "strategy"
    SIMULATION = "simulation"
    FIGHTING = "fighting"
    RACING = "racing"
    MMO = "mmo"


class ConsoleHardwareSpec(BaseModel):
    """Hardware specifications for a retro console."""
    
    style_id: str = Field(..., description="Unique console identifier")
    era: str = Field(..., description="Console era (1970s, 1980s, etc.)")
    console_name: str = Field(..., description="Display name of console")
    
    # Technical specs
    cpu: str = Field(..., description="CPU specifications")
    video_chip: Optional[str] = Field(None, description="Video/GPU chip")
    resolution: str = Field(..., description="Display resolution")
    colors_supported: int = Field(..., description="Total palette colors")
    simultaneous_colors: int = Field(..., description="On-screen colors")
    
    # Graphics capabilities
    sprite_limit: Optional[str] = Field(None, description="Maximum sprites")
    sprite_size: Optional[str] = Field(None, description="Sprite dimensions")
    tile_size: Optional[str] = Field(None, description="Tile dimensions")
    background_layers: Optional[str] = Field(None, description="Background layers")
    scrolling: Optional[str] = Field(None, description="Scrolling capabilities")
    
    # Audio & media
    audio: str = Field(..., description="Audio capabilities")
    media: str = Field(..., description="Storage media type")
    
    # Visual style
    palette: Dict[str, List[str]] = Field(default_factory=dict, description="Color palette")
    mood: List[str] = Field(default_factory=list, description="Aesthetic mood")
    textures: List[str] = Field(default_factory=list, description="Visual textures")
    
    # Pixel art notes
    pixel_art_notes: Optional[str] = Field(None, description="Pixel art recreation guidance")


class ProceduralConfig(BaseModel):
    """Configuration for procedural content generation."""
    
    algorithm: Literal["bsp", "cellular_automata", "perlin_noise", "fractal", "wavefront"] = Field(
        ..., description="Generation algorithm"
    )
    seed: int = Field(..., description="Random seed for reproducibility")
    size: tuple[int, int] = Field(..., description="Grid dimensions (width, height)")
    
    # Room/dungeon specific
    room_count: Optional[int] = Field(None, description="Number of rooms")
    connectivity: Optional[float] = Field(0.7, description="Room connectivity ratio")
    min_room_size: Optional[int] = Field(4, description="Minimum room size")
    max_room_size: Optional[int] = Field(12, description="Maximum room size")
    
    # World generation specific
    biome_count: Optional[int] = Field(None, description="Number of biomes")
    elevation_range: Optional[tuple[float, float]] = Field(None, description="Min/max elevation")
    resource_density: Optional[float] = Field(0.3, description="Resource node density")
    
    # Common
    theme: str = Field("dungeon", description="Visual/gameplay theme")
    difficulty: Literal["easy", "medium", "hard", "nightmare"] = Field("medium")
    handcrafted_ratio: float = Field(0.2, description="Ratio of handcrafted content")


class NarrativeTrigger(BaseModel):
    """Spatial narrative trigger definition."""
    
    trigger_id: str = Field(..., description="Unique trigger identifier")
    location: tuple[int, int] = Field(..., description="Grid position (x, y)")
    radius: int = Field(5, description="Activation radius")
    
    # Trigger conditions
    required_items: List[str] = Field(default_factory=list, description="Required inventory items")
    required_flags: List[str] = Field(default_factory=list, description="Required story flags")
    min_progress: float = Field(0.0, description="Minimum story progress (0-1)")
    
    # Narrative content
    narrative_type: Literal["cutscene", "dialogue", "voiceover", "environmental", "scripted_event"] = Field(...)
    content: str = Field(..., description="Narrative content or reference")
    
    # Behavior
    repeatable: bool = Field(False, description="Can trigger multiple times")
    priority: int = Field(1, description="Trigger priority (higher = more important)")
    skip_allowed: bool = Field(True, description="Player can skip this trigger")


class GameFeelProfile(BaseModel):
    """Game feel and responsiveness configuration."""
    
    # Input
    input_latency: float = Field(50, description="Input latency in milliseconds")
    control_smoothness: float = Field(0.9, description="Control smoothness (0-1)")
    
    # Movement feel
    acceleration: float = Field(0.5, description="Movement acceleration")
    deceleration: float = Field(0.3, description="Movement deceleration")
    max_speed: float = Field(5.0, description="Maximum movement speed")
    
    # Jump mechanics (if applicable)
    jump_height: Optional[float] = Field(None, description="Jump height in tiles")
    jump_duration: Optional[float] = Field(None, description="Jump duration in seconds")
    coyote_time: Optional[float] = Field(0.1, description="Coyote time in seconds")
    jump_buffer: Optional[float] = Field(0.15, description="Jump buffer in seconds")
    gravity_multiplier: Optional[float] = Field(2.5, description="Gravity multiplier")
    
    # Feedback/juice
    screen_shake: float = Field(0.1, description="Screen shake intensity (0-1)")
    particles: bool = Field(True, description="Enable particle effects")
    sound_effects: bool = Field(True, description="Enable sound feedback")
    haptic_feedback: bool = Field(False, description="Enable haptic feedback")
    
    # Animation
    animation_framerate: int = Field(60, description="Animation target framerate")
    animation_smoothness: Literal["stepped", "smooth", "interpolated"] = Field("smooth")


class EconomyMetrics(BaseModel):
    """MMO economy health metrics."""
    
    # Player base
    active_players: int = Field(..., description="Active player count")
    concurrent_peak: int = Field(..., description="Peak concurrent players")
    avg_session_time: float = Field(..., description="Average session time (hours)")
    
    # Economy health
    gold_circulation: int = Field(..., description="Total gold in circulation")
    avg_player_wealth: int = Field(..., description="Average player wealth")
    inflation_rate: float = Field(..., description="Monthly inflation rate")
    deflation_risk: float = Field(0.0, description="Deflation risk score")
    
    # Trading
    auction_house_volume: int = Field(..., description="Daily AH transaction volume")
    real_money_trades: int = Field(0, description="RMT transaction count")
    player_trades: int = Field(..., description="Player-to-player trades")
    
    # Security
    bot_activity: float = Field(..., description="Bot activity score (0-1)")
    exploit_incidents: int = Field(0, description="Recent exploit incidents")
    
    # Social
    guild_activity: float = Field(..., description="Guild activity score (0-1)")
    roleplay_engagement: float = Field(0.0, description="Roleplay engagement (0-1)")
    political_systems: bool = Field(False, description="Player governance enabled")


class GameDesignSchema(BaseModel):
    """Complete game design specification."""
    
    # Core identity
    game_title: str = Field(..., description="Game title")
    concept: str = Field(..., description="High-level game concept")
    genre: GameGenre = Field(..., description="Primary genre")
    subgenres: List[GameGenre] = Field(default_factory=list, description="Secondary genres")
    
    # Target platform
    target_console: Optional[str] = Field(None, description="Target console (if retro)")
    target_platform: Literal["console", "pc", "mobile", "web"] = Field("console")
    hardware_specs: Optional[ConsoleHardwareSpec] = Field(None, description="Hardware constraints")
    
    # Core mechanics
    core_loop: List[str] = Field(..., description="Core gameplay loop steps")
    mechanics: Dict[str, Any] = Field(default_factory=dict, description="Mechanic definitions")
    player_agency: float = Field(0.8, description="Player agency score (0-1)")
    emergence_potential: float = Field(0.6, description="Emergent gameplay potential (0-1)")
    
    # Procedural systems
    procedural_config: Optional[ProceduralConfig] = Field(None, description="Procedural generation config")
    handcrafted_ratio: float = Field(0.5, description="Handcrafted content ratio (0-1)")
    
    # Narrative
    narrative_structure: Literal["linear", "branching", "environmental", "emergent"] = Field("linear")
    narrative_triggers: List[NarrativeTrigger] = Field(default_factory=list, description="Spatial triggers")
    story_beats: List[str] = Field(default_factory=list, description="Key story moments")
    
    # Game feel
    game_feel: GameFeelProfile = Field(default_factory=GameFeelProfile, description="Feel configuration")
    
    # Economy (if MMO)
    economy_metrics: Optional[EconomyMetrics] = Field(None, description="Economy configuration")
    
    # Visual style
    art_style: str = Field(..., description="Visual art style description")
    color_palette: Dict[str, List[str]] = Field(default_factory=dict, description="Color palette")
    mood: List[str] = Field(default_factory=list, description="Mood/tone descriptors")
    
    # Development constraints
    team_size: int = Field(5, description="Development team size")
    timeline_months: int = Field(12, description="Development timeline")
    budget_category: Literal["indie", "aa", "aaa"] = Field("indie")
    
    # Metadata
    target_audience: str = Field("general", description="Target audience description")
    monetization: Literal["premium", "freemium", "subscription", "f2p"] = Field("premium")
    estimated_playtime: float = Field(10.0, description="Estimated playtime (hours)")


class GDDSection(BaseModel):
    """Game Design Document section."""
    
    title: str = Field(..., description="Section title")
    content: str = Field(..., description="Section content (markdown)")
    subsections: List['GDDSection'] = Field(default_factory=list, description="Nested subsections")
    order: int = Field(0, description="Display order")


class GameDesignDocument(BaseModel):
    """Complete Game Design Document."""
    
    game_design: GameDesignSchema = Field(..., description="Core game design")
    sections: List[GDDSection] = Field(default_factory=list, description="Document sections")
    version: str = Field("1.0.0", description="Document version")
    last_updated: str = Field(..., description="Last update timestamp")
    contributors: List[str] = Field(default_factory=list, description="Document contributors")


# Allow forward references
GDDSection.model_rebuild()
