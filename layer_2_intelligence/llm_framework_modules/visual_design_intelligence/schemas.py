"""
Pydantic schemas for Visual Design Intelligence System
"""

from typing import List, Dict, Optional, Literal, Any
from pydantic import BaseModel, Field
from enum import Enum


class ColorwayCategory(str, Enum):
    """1990s colorway categories"""
    NEON_BRIGHTS = "neon_brights"
    METALLIC_JEWEL = "metallic_jewel"
    MUTED_RETRO = "muted_retro"


class MaterialType(str, Enum):
    """Print material types"""
    COTTON = "cotton"
    POLYBLEND = "polyblend"
    SYNTHETIC = "synthetic"


class DesignEra(str, Enum):
    """Design era/style periods"""
    NINETIES_SPORTS = "1990s_sports"
    NINETIES_GAME_ART = "1990s_game_art"
    EIGHTIES_RETRO = "1980s_retro"
    MODERN_NOSTALGIA = "modern_nostalgia"


class DropSeries(str, Enum):
    """Design drop/collection series"""
    STREET_REMIX = "street_remix_pack"
    LEGENDS_SERIES = "legends_series"
    SPACE_JAM_TRIBUTE = "space_jam_tribute"
    DREAM_TEAM_92 = "dream_team_92"


class OutputFormat(str, Enum):
    """Export format types"""
    CMYK_PRINT = "cmyk_300dpi"
    RGB_PREVIEW = "rgb_72dpi"
    AR_FILTER = "ar_png_alpha"
    NFT_METADATA = "nft_json"
    SVG_VECTOR = "svg_scalable"


class EmotionalTone(str, Enum):
    """Emotion-encoded visual language"""
    POWER = "power"
    NOSTALGIA = "nostalgia"
    INTENSITY = "intensity"
    PLAYFULNESS = "playfulness"
    TRIUMPH = "triumph"


class MotifType(str, Enum):
    """Design motif categories"""
    GEOMETRIC = "geometric"
    ORGANIC = "organic"
    MOTION_LINES = "motion_lines"
    RADIAL_BURST = "radial_burst"


class TextureType(str, Enum):
    """Vintage texture treatments"""
    HALFTONE = "halftone_dots"
    CRACKED_INK = "cracked_ink"
    VHS_GLITCH = "vhs_glitch"
    PHOTOCOPY_NOISE = "photocopy_noise"
    CHROME_EFFECT = "chrome_gradient"


class TypographyStyle(str, Enum):
    """1990s typography styles"""
    BOLD_SANS = "bold_sans_serif"
    GRAFFITI_SCRIPT = "graffiti_throwup"
    ANGULAR_BLOCKY = "angular_blocky"
    CHROME_3D = "chrome_3d_extrusion"


class GameArtStyle(str, Enum):
    """Retro game art styles"""
    SUPER_FAMICOM = "super_famicom_16bit"
    EVANGELION_MECHA = "evangelion_mecha"
    BORIS_VALLEJO = "boris_vallejo_fantasy"
    COCONUTS_STYLE = "coconuts_cartoon"


# Core Design Schemas

class ColorPalette(BaseModel):
    """1990s color palette definition"""
    primary_colors: List[str] = Field(description="Hex codes for primary colors")
    accent_colors: List[str] = Field(description="Hex codes for accent colors")
    category: ColorwayCategory
    max_colors: int = Field(ge=4, le=32, description="Max colors based on output")
    saturation_adjustment: float = Field(ge=-50.0, le=50.0, default=0.0)
    contrast_ratio: float = Field(ge=0.5, le=1.0, default=0.8)


class TypographyConfig(BaseModel):
    """Typography configuration"""
    style: TypographyStyle
    font_name: str = Field(description="Font family name (e.g., Impact, Eurostile)")
    size_range: tuple[int, int] = Field(description="Min/max font size in points")
    drop_shadow: Optional[Dict[str, Any]] = Field(default=None)
    chrome_effect: bool = Field(default=False)
    outline_width: float = Field(ge=0.0, le=10.0, default=0.0)
    rotation_angle: float = Field(ge=-45.0, le=45.0, default=0.0)


class MotifConfiguration(BaseModel):
    """Design motif settings"""
    motif_type: MotifType
    placement_x: float = Field(ge=0.0, le=1.0, description="X position (0-1 normalized)")
    placement_y: float = Field(ge=0.0, le=1.0, description="Y position (0-1 normalized)")
    scale: float = Field(ge=0.1, le=3.0, default=1.0)
    rotation: float = Field(ge=0.0, le=360.0, default=0.0, description="Rotation angle in degrees")
    opacity: float = Field(ge=0.0, le=1.0, default=1.0)
    color: str = Field(description="Hex color code")


class TextureTreatment(BaseModel):
    """Vintage texture treatment"""
    texture_type: TextureType
    opacity: float = Field(ge=0.0, le=1.0, default=0.3)
    blend_mode: str = Field(default="multiply")
    coverage: float = Field(ge=0.0, le=1.0, description="Canvas coverage percentage")
    tint_color: Optional[str] = Field(default=None)


class MaterialConstraints(BaseModel):
    """Material-based design constraints"""
    material_type: MaterialType
    max_colors: int = Field(ge=4, le=32)
    min_detail_size_mm: float = Field(ge=0.5, le=5.0)
    ink_absorption_factor: float = Field(ge=0.5, le=1.5)
    saturation_multiplier: float = Field(ge=0.5, le=1.5)
    bleed_prevention: bool = Field(default=True)


class StyleRule(BaseModel):
    """Game art style rule with confidence"""
    rule_id: str
    description: str
    logic_type: str = Field(description="e.g., pose-exaggeration, palette-constraint")
    confidence_threshold: float = Field(ge=0.0, le=1.0)
    parameters: Dict[str, Any] = Field(default_factory=dict)


class GameCoverStyle(BaseModel):
    """Retro game cover art style"""
    style_name: GameArtStyle
    rules: List[StyleRule]
    color_limit: int = Field(ge=16, le=512, description="Color limit (16-256 for retro, up to 512 for fantasy art)")
    aspect_ratio: str = Field(default="4:3")
    rendering_mode: str = Field(default="flat_shading")
    fail_safes: List[str] = Field(default_factory=list)


# Design Request Schemas

class ApparelDesignRequest(BaseModel):
    """Request for 1990s apparel design"""
    athlete_name: str = Field(description="Athlete or subject name")
    drop_series: DropSeries
    emotional_tone: EmotionalTone
    material_type: MaterialType
    colorway_preference: Optional[ColorwayCategory] = None
    include_memes: bool = Field(default=True)
    cultural_callbacks: List[str] = Field(default_factory=list, description="e.g., ['Space Jam', 'Dream Team']")
    output_formats: List[OutputFormat] = Field(default=[OutputFormat.CMYK_PRINT])


class GameCoverDesignRequest(BaseModel):
    """Request for retro game cover art"""
    game_title: str
    art_style: GameArtStyle
    character_pose: str = Field(description="e.g., 'triumphant', 'action', 'dramatic'")
    mecha_elements: bool = Field(default=False)
    mythical_elements: bool = Field(default=False)
    color_palette: Optional[ColorwayCategory] = None
    output_formats: List[OutputFormat] = Field(default=[OutputFormat.RGB_PREVIEW])


# Design Output Schemas

class FuzzyLogicAdjustment(BaseModel):
    """Fuzzy logic parameter adjustment"""
    parameter: str
    base_value: float
    adjustment_range: tuple[float, float] = Field(description="Min/max adjustment (+/-)")
    final_value: float
    reason: str


class ConditionalRuleExecution(BaseModel):
    """Conditional rule execution result"""
    condition: str
    evaluated: bool
    action_taken: str
    fallback_triggered: bool = Field(default=False)


class DesignValidation(BaseModel):
    """Design validation results"""
    material_constraints_met: bool
    color_count_valid: bool
    contrast_ratio_acceptable: bool
    resolution_sufficient: bool
    issues: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)


class VisualDesignOutput(BaseModel):
    """Complete visual design output"""
    design_id: str
    design_type: Literal["apparel", "game_cover"]
    color_palette: ColorPalette
    typography: List[TypographyConfig]
    motifs: List[MotifConfiguration]
    textures: List[TextureTreatment]
    material_constraints: MaterialConstraints
    fuzzy_adjustments: List[FuzzyLogicAdjustment] = Field(default_factory=list)
    conditional_rules: List[ConditionalRuleExecution] = Field(default_factory=list)
    validation: DesignValidation
    output_files: Dict[OutputFormat, str] = Field(description="Format -> file path mapping")
    style_confidence: float = Field(ge=0.0, le=1.0, default=0.95)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class StyleConfidenceScore(BaseModel):
    """Style confidence evaluation"""
    style_name: str
    overall_confidence: float = Field(ge=0.0, le=1.0)
    rule_scores: List[Dict[str, float]] = Field(default_factory=list)
    weak_areas: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)


# Knowledge Base Schemas

class ApparelKnowledge(BaseModel):
    """Apparel design knowledge entry"""
    logic_block: str
    rules: List[str]
    weightings: Dict[str, float]
    conditional_logic: List[str]
    fuzzy_logic: List[str]
    examples: List[str]


class GameArtKnowledge(BaseModel):
    """Game art style knowledge entry"""
    style_id: str
    domain: str
    rules: List[StyleRule]
    algorithms: List[str]
    color_palettes: List[str]
    fail_safes: List[str]
    examples: List[str]
