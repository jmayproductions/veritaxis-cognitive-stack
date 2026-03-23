"""
Pydantic schemas for Content Sanitization & Motion Intelligence System
Module #156

Type-safe models for prompt sanitization, motion translation, and ToS compliance.
"""

from pydantic import BaseModel, Field, validator
from typing import List, Dict, Optional, Literal, Tuple
from enum import Enum
from datetime import datetime


# ============================================================================
# ENUMERATIONS
# ============================================================================

class SanitizationMode(str, Enum):
    """Prompt processing modes"""
    AUTO_FIX = "auto_fix"
    DUAL_PROMPT = "dual_prompt"
    INTERACTIVE = "interactive"


class ContentType(str, Enum):
    """Type of content being sanitized"""
    GENERAL = "general"
    DANCE_MOTION = "dance_motion"
    INFOGRAPHIC = "infographic"
    VISUAL_ART = "visual_art"
    ANIMATION = "animation"


class RiskLevel(str, Enum):
    """ToS violation risk levels"""
    SAFE = "safe"           # 0.0-0.2
    LOW = "low"             # 0.2-0.4
    MODERATE = "moderate"   # 0.4-0.6
    HIGH = "high"           # 0.6-0.8
    CRITICAL = "critical"   # 0.8-1.0


class MotionIntensity(str, Enum):
    """Motion intensity levels"""
    SLOW = "slow"           # 60-80 BPM
    MODERATE = "moderate"   # 80-100 BPM
    ENERGETIC = "energetic" # 100-120 BPM
    RAPID = "rapid"         # 120-140 BPM
    EXTREME = "extreme"     # 140+ BPM


class BodyRegion(str, Enum):
    """Anatomical body regions for motion"""
    HEAD_NECK = "head_neck"
    SHOULDERS = "shoulders"
    TORSO = "torso"
    ARMS = "arms"
    HIPS_PELVIS = "hips_pelvis"
    LEGS = "legs"
    FULL_BODY = "full_body"


class CameraAngle(str, Enum):
    """Cinematic camera angles"""
    LOW_ANGLE = "low_angle"
    HIGH_ANGLE = "high_angle"
    EYE_LEVEL = "eye_level"
    DUTCH_ANGLE = "dutch_angle"
    OVERHEAD = "overhead"
    CLOSE_UP = "close_up"
    MID_SHOT = "mid_shot"
    WIDE_SHOT = "wide_shot"


class ChartType(str, Enum):
    """Infographic chart types"""
    BAR_CHART = "bar_chart"
    PIE_CHART = "pie_chart"
    LINE_CHART = "line_chart"
    SCATTER_PLOT = "scatter_plot"
    HEATMAP = "heatmap"
    FUNNEL_CHART = "funnel_chart"
    TREEMAP = "treemap"
    AREA_CHART = "area_chart"


# ============================================================================
# CORRECTION & SANITIZATION MODELS
# ============================================================================

class CorrectionRecord(BaseModel):
    """Single correction/transformation"""
    original_term: str
    corrected_term: str
    confidence: float = Field(ge=0.0, le=1.0)
    correction_type: Literal["spelling", "nsfw", "grammar", "contradiction", "injection"]
    reason: Optional[str] = None


class PromptCorrection(BaseModel):
    """Complete prompt correction result"""
    original_prompt: str
    corrected_prompt: str
    corrections: List[CorrectionRecord]
    total_confidence: float = Field(ge=0.0, le=1.0)
    tokens_changed: int
    change_ratio: float = Field(ge=0.0, le=1.0)


# ============================================================================
# TOS COMPLIANCE MODELS
# ============================================================================

class ToSViolation(BaseModel):
    """Detected ToS violation"""
    term: str
    violation_type: Literal["explicit_term", "nsfw_action", "voyeuristic", "injection", "illegal"]
    risk_score: float = Field(ge=0.0, le=1.0)
    platform: Literal["openai", "discord", "meta", "stability", "midjourney"]
    suggested_replacement: Optional[str] = None


class ToSComplianceReport(BaseModel):
    """Complete ToS compliance analysis"""
    overall_risk_score: float = Field(ge=0.0, le=1.0)
    risk_level: RiskLevel
    violations: List[ToSViolation]
    is_compliant: bool
    warnings: List[str]
    recommendations: List[str]


# ============================================================================
# MOTION & CHOREOGRAPHY MODELS
# ============================================================================

class AnatomicalDescriptor(BaseModel):
    """ToS-compliant anatomical description"""
    body_region: BodyRegion
    anatomical_term: str
    motion_descriptor: str
    intensity: MotionIntensity


class MotionPhrase(BaseModel):
    """Complete motion description"""
    motion_name: str
    body_regions: List[BodyRegion]
    descriptors: List[AnatomicalDescriptor]
    bpm_range: Tuple[int, int]
    tempo_aligned: bool
    cultural_context: Optional[str] = None


class ChoreographicSequence(BaseModel):
    """Frame-by-frame motion sequence"""
    sequence_name: str
    total_frames: int
    frames: List[Dict[str, str]]  # frame_number: motion_description
    bpm: int
    duration_seconds: float
    emotional_overlay: Optional[str] = None


class FacialExpression(BaseModel):
    """ToS-compliant facial expression"""
    expression_type: str
    muscle_movements: List[str]
    emotional_state: str
    intensity: Literal["subtle", "moderate", "pronounced"]
    tos_compliant_descriptor: str


# ============================================================================
# VISUAL & CINEMATIC MODELS
# ============================================================================

class CinematicFrame(BaseModel):
    """Camera framing description"""
    angle: CameraAngle
    shot_type: Literal["close_up", "medium_shot", "wide_shot", "extreme_close_up"]
    focus_subject: str
    lighting: Optional[str] = None
    composition: Optional[str] = None


class GarmentDescription(BaseModel):
    """ToS-compliant clothing description"""
    garment_type: str
    material: str
    cut_style: str
    silhouette: str
    tos_compliant_description: str
    original_term: Optional[str] = None


class VisualStyle(BaseModel):
    """Visual/artistic style descriptor"""
    style_name: str
    descriptors: List[str]
    mood: str
    color_palette: Optional[str] = None
    artistic_references: Optional[List[str]] = None


# ============================================================================
# INFOGRAPHIC MODELS
# ============================================================================

class ChartSpecification(BaseModel):
    """Infographic chart specification"""
    chart_type: ChartType
    data_labels: List[str]
    title: str
    legend_required: bool
    scale_type: Literal["linear", "logarithmic", "categorical"]
    visual_hierarchy: List[str]


class InfographicElement(BaseModel):
    """Single infographic element"""
    element_type: Literal["chart", "text", "icon", "divider"]
    content: str
    position: Literal["top", "middle", "bottom", "left", "right"]
    style: Optional[str] = None


class DataVisualizationPrompt(BaseModel):
    """Complete infographic prompt"""
    chart_spec: ChartSpecification
    elements: List[InfographicElement]
    color_scheme: str
    typography: str
    background: str
    legibility_score: float = Field(ge=0.0, le=1.0)


# ============================================================================
# CULTURAL & CONTEXT MODELS
# ============================================================================

class CulturalContext(BaseModel):
    """Regional dance/motion cultural context"""
    region: str
    dance_style: str
    characteristic_movements: List[str]
    cultural_modifiers: List[str]
    tos_safe_descriptors: List[str]


class RhythmicMapping(BaseModel):
    """BPM to motion mapping"""
    bpm: int
    intensity: MotionIntensity
    recommended_movements: List[str]
    tempo_descriptors: List[str]


# ============================================================================
# PROCESSING PIPELINE MODELS
# ============================================================================

class ProcessingStage(BaseModel):
    """Single pipeline stage result"""
    stage_name: str
    input_text: str
    output_text: str
    transformations: List[CorrectionRecord]
    stage_confidence: float = Field(ge=0.0, le=1.0)
    warnings: List[str]


class SanitizationPipeline(BaseModel):
    """Complete sanitization pipeline result"""
    original_prompt: str
    final_prompt: str
    mode: SanitizationMode
    content_type: ContentType
    stages: List[ProcessingStage]
    total_corrections: int
    overall_confidence: float = Field(ge=0.0, le=1.0)
    tos_compliance: ToSComplianceReport
    processing_time_ms: float


# ============================================================================
# CHARACTER & ARCHETYPE MODELS
# ============================================================================

class CharacterArchetype(BaseModel):
    """Character-driven pose archetype"""
    archetype_name: str
    personality_traits: List[str]
    signature_poses: List[str]
    emotional_range: List[str]
    motion_style: str


class CharacterPose(BaseModel):
    """Complete character pose"""
    archetype: CharacterArchetype
    pose_description: str
    body_language: List[str]
    facial_expression: FacialExpression
    narrative_context: Optional[str] = None


# ============================================================================
# INTERACTIVE REWRITE MODELS
# ============================================================================

class RewriteSuggestion(BaseModel):
    """Alternative prompt suggestion"""
    suggested_text: str
    confidence: float = Field(ge=0.0, le=1.0)
    changes_from_original: List[str]
    rationale: str


class InteractiveRewriteResponse(BaseModel):
    """Interactive mode response"""
    original_prompt: str
    primary_rewrite: str
    alternative_rewrites: List[RewriteSuggestion]
    tos_compliance: ToSComplianceReport
    user_feedback_requested: List[str]


# ============================================================================
# SPELL GUARD MODELS
# ============================================================================

class VisualVocabularyEntry(BaseModel):
    """Visual dictionary entry"""
    correct_term: str
    common_misspellings: List[str]
    phonetic_variants: List[str]
    category: Literal["style", "object", "action", "descriptor", "technical"]
    usage_frequency: int


class SpellCheckResult(BaseModel):
    """Spell checking result"""
    original_text: str
    corrected_text: str
    misspellings: List[CorrectionRecord]
    proper_nouns_preserved: List[str]
    confidence: float = Field(ge=0.0, le=1.0)


# ============================================================================
# CONTRADICTION MODELS
# ============================================================================

class LogicalContradiction(BaseModel):
    """Detected logical contradiction"""
    term_a: str
    term_b: str
    conflict_type: Literal["visual", "temporal", "physical", "stylistic"]
    explanation: str
    suggested_resolution: str


class ContradictionReport(BaseModel):
    """Complete contradiction analysis"""
    contradictions: List[LogicalContradiction]
    hallucination_risks: List[str]
    resolved_prompt: str


# ============================================================================
# ANALYSIS OUTPUT MODELS
# ============================================================================

class ContentSanitizationAnalysis(BaseModel):
    """Main analysis output"""
    analysis_id: str
    timestamp: datetime
    original_prompt: str
    sanitized_prompt: str
    content_type: ContentType
    mode: SanitizationMode
    
    # Components
    spell_check: Optional[SpellCheckResult] = None
    tos_compliance: ToSComplianceReport
    motion_translation: Optional[MotionPhrase] = None
    cinematic_framing: Optional[CinematicFrame] = None
    infographic_spec: Optional[DataVisualizationPrompt] = None
    contradiction_report: Optional[ContradictionReport] = None
    
    # Pipeline
    pipeline: SanitizationPipeline
    
    # Metadata
    confidence_score: float = Field(ge=0.0, le=1.0)
    processing_time_ms: float
    warnings: List[str]
    recommendations: List[str]


# ============================================================================
# STATISTICS & LOGGING
# ============================================================================

class ProcessingStatistics(BaseModel):
    """System statistics"""
    total_prompts_processed: int
    avg_confidence: float
    avg_processing_time_ms: float
    total_corrections: int
    tos_violations_prevented: int
    most_common_violations: List[Tuple[str, int]]
    content_type_distribution: Dict[str, int]
