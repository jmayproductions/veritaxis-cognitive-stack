"""
Pydantic schemas for combat and animation data.

Provides type-safe data models for:
- Fighting styles and movesets
- Military unit combat
- Animation cycles and frame timing
- Hitbox/hurtbox data
- Formations and tactics
"""

from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field


class Palette(BaseModel):
    """Color palette for visual style."""
    primary: List[str] = Field(description="Primary colors (hex codes)")
    secondary: List[str] = Field(description="Secondary colors")
    accents: List[str] = Field(description="Accent colors")
    palette_confidence: float = Field(ge=0.0, le=1.0, description="Confidence score")


class Silhouette(BaseModel):
    """Character silhouette and shape language."""
    stance: str = Field(description="Stance description")
    motion_curve: str = Field(description="Type of motion curve")
    signature_frame: str = Field(description="Most iconic frame/pose")


class MotionRules(BaseModel):
    """Animation motion rules."""
    idle: str = Field(description="Idle animation description and frame count")
    attack: str = Field(description="Attack animation rules")
    recovery: str = Field(description="Recovery animation rules")
    transition: str = Field(description="Transition animation rules")
    exaggeration: str = Field(description="Exaggeration principles")


class HitDesign(BaseModel):
    """Hit impact design specifications."""
    impact_frames: str = Field(description="Number of impact frames")
    hit_pause: str = Field(description="Hit pause duration")
    effect: str = Field(description="Visual effect description")


class Move(BaseModel):
    """Individual fighting move."""
    name: str
    frames: int = Field(description="Total frame count")
    anticipation: int = Field(description="Anticipation frames")
    impact: int = Field(description="Impact/active frames")
    recovery: int = Field(description="Recovery frames")
    notes: Optional[str] = Field(default=None, description="Additional notes")
    damage: Optional[float] = Field(default=None, ge=0, description="Damage value")
    startup: Optional[int] = Field(default=None, description="Startup frames")
    active: Optional[int] = Field(default=None, description="Active frames")
    hit_advantage: Optional[int] = Field(default=None, description="Frame advantage on hit")
    block_advantage: Optional[int] = Field(default=None, description="Frame advantage on block")


class MoveSet(BaseModel):
    """Complete moveset for a fighting style."""
    style_id: str
    moves: List[Move]
    combo_routes: Optional[List[List[str]]] = Field(default=None, description="Valid combo sequences")
    cancel_windows: Optional[Dict[str, List[int]]] = Field(default=None, description="Cancel frame windows")


class FightingStyle(BaseModel):
    """Complete fighting style specification."""
    style_id: str
    schema_version: str = "1.0.0"
    era: str
    genre: List[str]
    mood: List[str]
    palette: Palette
    silhouette: Silhouette
    motion_rules: MotionRules
    hit_design: HitDesign
    move_set: Optional[List[Move]] = None
    reference_movements: List[str]
    tags: List[str]
    notes: str


class AnimationFrame(BaseModel):
    """Single animation frame data."""
    frame_number: int
    duration_ms: float
    sprite_x: int
    sprite_y: int
    sprite_width: int
    sprite_height: int
    offset_x: int = 0
    offset_y: int = 0
    is_smear: bool = False
    metadata: Optional[Dict[str, Any]] = None


class AnimationCycle(BaseModel):
    """Complete animation cycle."""
    id: str
    frames: int
    loop: bool
    description: str
    fps: int = 60
    frame_data: Optional[List[AnimationFrame]] = None
    easing: Optional[str] = Field(default="linear", description="Easing function")


class CombatUnit(BaseModel):
    """Military unit specification."""
    era: str
    unit_type: str
    weapon: str
    shield: Optional[str] = None
    armor: str
    formations: List[str]
    animation_cycles: Dict[str, List[AnimationCycle]]
    tags: List[str]
    historical_notes: Optional[str] = None


class FrameTiming(BaseModel):
    """Frame timing data for animation."""
    total_frames: int
    anticipation_frames: int
    active_frames: int
    recovery_frames: int
    fps: int = 60
    hit_pause_frames: int = 0
    smear_frames: List[int] = Field(default_factory=list)
    key_frames: List[int] = Field(default_factory=list)


class HitboxData(BaseModel):
    """Hitbox/hurtbox collision data."""
    frame: int
    hitbox_x: int
    hitbox_y: int
    hitbox_width: int
    hitbox_height: int
    hurtbox_x: int
    hurtbox_y: int
    hurtbox_width: int
    hurtbox_height: int
    priority: int = 0
    pushback: Optional[Dict[str, float]] = None


class FormationData(BaseModel):
    """Military formation data."""
    formation_type: str
    era: str
    unit_positions: List[Dict[str, Any]]
    spacing: float
    facing: str
    tactics: List[str]
    counters: List[str]
    terrain_requirements: Optional[List[str]] = None
    unit_count: int


class StyleBlend(BaseModel):
    """Blended fighting style."""
    name: str
    source_styles: List[Dict[str, float]]  # {style_id: weight}
    blended_palette: Palette
    blended_motion_rules: MotionRules
    hybrid_moves: List[Move]
    transition_rules: Dict[str, str]
    blend_ratio: Dict[str, float]


class BattleSequence(BaseModel):
    """Choreographed battle sequence."""
    sequence_id: str
    duration_seconds: float
    participants: List[str]
    action_timeline: List[Dict[str, Any]]
    camera_angles: Optional[List[str]] = None
    tactics_used: List[str]


class SpritesheetLayout(BaseModel):
    """Spritesheet layout data."""
    width: int
    height: int
    sprite_width: int
    sprite_height: int
    sprites: List[Dict[str, Any]]
    atlas_path: Optional[str] = None
    metadata_path: Optional[str] = None
