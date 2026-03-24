"""
Font Schema Definitions

JSON schemas and data structures for font classification,
attributes, and metadata according to the Typography Bible.
"""

from typing import Dict, List, Optional, Literal
from pydantic import BaseModel, Field
from enum import Enum


class FontCategory(str, Enum):
    """Primary font categories."""
    SERIF = "serif"
    SANS_SERIF = "sans-serif"
    DISPLAY = "display"
    SCRIPT = "script"
    MONOSPACE = "monospace"
    VARIABLE = "variable"


class SerifSubfamily(str, Enum):
    """Serif subfamilies."""
    OLD_STYLE = "old-style"
    TRANSITIONAL = "transitional"
    MODERN = "modern"
    SLAB_SERIF = "slab-serif"


class SansSerifSubfamily(str, Enum):
    """Sans-serif subfamilies."""
    GROTESQUE = "grotesque"
    NEO_GROTESQUE = "neo-grotesque"
    GEOMETRIC = "geometric"
    HUMANIST = "humanist"


class StrokeContrast(str, Enum):
    """Stroke contrast levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    EXTREME = "extreme"


class TerminalShape(str, Enum):
    """Terminal shape types."""
    BALL = "ball"
    FLAT = "flat"
    ANGLED = "angled"
    ROUNDED = "rounded"


class XHeight(str, Enum):
    """X-height levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class FontAttributes(BaseModel):
    """Detailed font attributes."""
    stroke_contrast: StrokeContrast
    terminal_shape: TerminalShape
    x_height: XHeight
    weight_distribution: str
    optical_sizes: Optional[List[str]] = None


class CulturalContext(BaseModel):
    """Cultural associations and context."""
    region: str
    cultural_associations: List[str]
    mood: List[str]
    ideology: Optional[str] = None
    era: Optional[str] = None
    subcultures: Optional[List[str]] = None


class AccessibilityMetrics(BaseModel):
    """Accessibility scoring and metrics."""
    wcag_level: Literal["A", "AA", "AAA"]
    contrast_ratio: float
    readability_score: float
    screen_reader_compatible: bool
    recommendations: Optional[List[str]] = None


class VariableFontAxes(BaseModel):
    """Variable font axes specification."""
    weight: Optional[tuple[int, int]] = None  # (min, max)
    width: Optional[tuple[int, int]] = None
    slant: Optional[tuple[int, int]] = None
    optical_size: Optional[tuple[int, int]] = None
    grade: Optional[tuple[int, int]] = None
    custom_axes: Optional[Dict[str, tuple[int, int]]] = None


class FontSchema(BaseModel):
    """Complete font schema per Typography Bible."""
    name: str
    category: FontCategory
    subfamily: Optional[str] = None
    attributes: FontAttributes
    cultural_context: CulturalContext
    accessibility: AccessibilityMetrics
    variable_axes: Optional[VariableFontAxes] = None
    use_cases: List[str]
    best_for: List[str]
    avoid_for: List[str]
    file_formats: List[str] = Field(default=["woff2", "ttf"])
    license: Optional[str] = None
    metadata: Optional[Dict] = None


class BrandPersonality(BaseModel):
    """Brand personality attributes."""
    values: List[str]
    tone: str
    industry: str
    target_audience: str
    cultural_markets: List[str]


class TypographyHierarchy(BaseModel):
    """Typography hierarchy specification."""
    headline: Dict[str, any]
    subhead: Dict[str, any]
    body: Dict[str, any]
    caption: Dict[str, any]
    cta: Optional[Dict[str, any]] = None


class ResponsiveBreakpoints(BaseModel):
    """Responsive design breakpoints."""
    mobile: int = 320
    tablet: int = 768
    desktop: int = 1024
    wide: int = 1440


class BrandTypographySystem(BaseModel):
    """Complete brand typography system."""
    brand_name: str
    primary_font: FontSchema
    secondary_font: Optional[FontSchema] = None
    hierarchy: TypographyHierarchy
    color_palette: Dict[str, str]
    responsive_rules: Dict[str, any]
    accessibility_compliance: str
    cultural_adaptations: Optional[Dict[str, any]] = None
    guidelines: List[str]


# JSON Schema Templates

FONT_SCHEMA_TEMPLATE = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "category": {"type": "string", "enum": ["serif", "sans-serif", "display", "script", "monospace", "variable"]},
        "subfamily": {"type": "string"},
        "attributes": {
            "type": "object",
            "properties": {
                "stroke_contrast": {"type": "string"},
                "terminal_shape": {"type": "string"},
                "x_height": {"type": "string"},
                "weight_distribution": {"type": "string"}
            }
        },
        "cultural_context": {
            "type": "object",
            "properties": {
                "region": {"type": "string"},
                "cultural_associations": {"type": "array", "items": {"type": "string"}},
                "mood": {"type": "array", "items": {"type": "string"}},
                "era": {"type": "string"}
            }
        },
        "accessibility": {
            "type": "object",
            "properties": {
                "wcag_level": {"type": "string", "enum": ["A", "AA", "AAA"]},
                "contrast_ratio": {"type": "number"},
                "readability_score": {"type": "number"}
            }
        }
    },
    "required": ["name", "category", "attributes"]
}


def create_font_schema(font_data: Dict) -> FontSchema:
    """Create validated font schema from raw data."""
    return FontSchema(**font_data)


def validate_font_schema(schema: Dict) -> bool:
    """Validate font schema against Typography Bible standards."""
    try:
        FontSchema(**schema)
        return True
    except Exception as e:
        print(f"Schema validation failed: {e}")
        return False


def export_schema_json(schema: FontSchema) -> Dict:
    """Export schema as JSON-serializable dictionary."""
    return schema.model_dump()
