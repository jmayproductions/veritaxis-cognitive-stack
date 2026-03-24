"""
Module 160: Plot Customization

This module provides plot customization and styling capabilities including:
- Annotations (text, arrows, shapes)
- Colormap management (sequential, diverging, qualitative)
- Style management (themes, RC params, templates)
- Text formatting (fonts, sizes, rotation, alignment)
- Plot elements styling (spines, ticks, backgrounds)

Provides Matplotlib-equivalent customization without external dependencies.
"""

from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Any, Dict, Union
from enum import Enum
import math


# ============================================================================
# ENUMERATIONS
# ============================================================================

class AnnotationType(Enum):
    """Types of annotations"""
    TEXT = "text"
    ARROW = "arrow"
    RECTANGLE = "rectangle"
    CIRCLE = "circle"
    ELLIPSE = "ellipse"
    POLYGON = "polygon"
    LINE = "line"


class ArrowStyle(Enum):
    """Arrow head styles"""
    SIMPLE = "simple"
    FANCY = "fancy"
    WEDGE = "wedge"
    NONE = "none"


class HorizontalAlignment(Enum):
    """Horizontal text alignment"""
    LEFT = "left"
    CENTER = "center"
    RIGHT = "right"


class VerticalAlignment(Enum):
    """Vertical text alignment"""
    TOP = "top"
    CENTER = "center"
    BOTTOM = "bottom"
    BASELINE = "baseline"


class PlotStyle(Enum):
    """Predefined plot styles/themes"""
    DEFAULT = "default"
    SEABORN = "seaborn"
    GGPLOT = "ggplot"
    DARK = "dark_background"
    GRAYSCALE = "grayscale"
    CLASSIC = "classic"
    BMH = "bmh"
    FIVETHIRTYEIGHT = "fivethirtyeight"


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class TextAnnotation:
    """Text annotation properties"""
    text: str
    x: float
    y: float
    font_size: float = 12.0
    font_family: str = "sans-serif"
    font_weight: str = "normal"  # normal, bold
    font_style: str = "normal"   # normal, italic
    color: str = "#000000"
    rotation: float = 0.0  # degrees
    horizontal_align: HorizontalAlignment = HorizontalAlignment.CENTER
    vertical_align: VerticalAlignment = VerticalAlignment.CENTER
    background_color: Optional[str] = None
    border_color: Optional[str] = None
    border_width: float = 0.0
    alpha: float = 1.0


@dataclass
class ArrowAnnotation:
    """Arrow annotation properties"""
    x_start: float
    y_start: float
    x_end: float
    y_end: float
    arrow_style: ArrowStyle = ArrowStyle.SIMPLE
    color: str = "#000000"
    width: float = 1.0
    head_width: float = 8.0
    head_length: float = 10.0
    alpha: float = 1.0
    text: Optional[str] = None
    text_offset: Tuple[float, float] = (0.0, 0.0)


@dataclass
class ShapeAnnotation:
    """Shape annotation properties"""
    annotation_type: AnnotationType
    x: float
    y: float
    width: float = 1.0
    height: float = 1.0
    fill_color: Optional[str] = None
    edge_color: str = "#000000"
    edge_width: float = 1.0
    alpha: float = 1.0
    rotation: float = 0.0


@dataclass
class ColorMapDefinition:
    """Custom colormap definition"""
    name: str
    colors: List[str]  # List of hex colors
    n_bins: int = 256
    interpolate: bool = True


@dataclass
class StyleParameters:
    """Plot style parameters (RC params)"""
    # Figure
    figure_facecolor: str = "#ffffff"
    figure_edgecolor: str = "#ffffff"
    
    # Axes
    axes_facecolor: str = "#ffffff"
    axes_edgecolor: str = "#000000"
    axes_linewidth: float = 1.0
    axes_grid: bool = False
    axes_grid_alpha: float = 0.3
    
    # Lines
    line_linewidth: float = 1.5
    line_color: str = "#1f77b4"
    
    # Fonts
    font_family: str = "sans-serif"
    font_size: float = 10.0
    
    # Ticks
    xtick_color: str = "#000000"
    ytick_color: str = "#000000"
    xtick_labelsize: float = 10.0
    ytick_labelsize: float = 10.0
    
    # Grid
    grid_color: str = "#b0b0b0"
    grid_linestyle: str = "solid"
    grid_linewidth: float = 0.8
    
    # Legend
    legend_frameon: bool = True
    legend_facecolor: str = "#ffffff"
    legend_edgecolor: str = "#000000"


# ============================================================================
# ANNOTATION MANAGER
# ============================================================================

class AnnotationManager:
    """
    Manages plot annotations including text, arrows, and shapes
    
    Provides:
    - Text annotations with formatting
    - Arrow annotations with various styles
    - Shape annotations (rectangles, circles, etc.)
    - Annotation positioning and styling
    """
    
    def __init__(self):
        self.annotations: List[Union[TextAnnotation, ArrowAnnotation, ShapeAnnotation]] = []
    
    def add_text(self, text: str, x: float, y: float,
                 font_size: float = 12.0,
                 color: str = "#000000",
                 rotation: float = 0.0,
                 horizontal_align: HorizontalAlignment = HorizontalAlignment.CENTER,
                 vertical_align: VerticalAlignment = VerticalAlignment.CENTER,
                 **kwargs) -> TextAnnotation:
        """
        Add text annotation
        
        Args:
            text: Text content
            x: X coordinate
            y: Y coordinate
            font_size: Font size in points
            color: Text color
            rotation: Rotation angle in degrees
            horizontal_align: Horizontal alignment
            vertical_align: Vertical alignment
            **kwargs: Additional TextAnnotation parameters
            
        Returns:
            TextAnnotation object
        """
        annotation = TextAnnotation(
            text=text,
            x=x,
            y=y,
            font_size=font_size,
            color=color,
            rotation=rotation,
            horizontal_align=horizontal_align,
            vertical_align=vertical_align,
            **kwargs
        )
        self.annotations.append(annotation)
        return annotation
    
    def add_arrow(self, x_start: float, y_start: float,
                  x_end: float, y_end: float,
                  arrow_style: ArrowStyle = ArrowStyle.SIMPLE,
                  color: str = "#000000",
                  width: float = 1.0,
                  text: Optional[str] = None,
                  **kwargs) -> ArrowAnnotation:
        """
        Add arrow annotation
        
        Args:
            x_start: Starting X coordinate
            y_start: Starting Y coordinate
            x_end: Ending X coordinate
            y_end: Ending Y coordinate
            arrow_style: Style of arrow head
            color: Arrow color
            width: Arrow line width
            text: Optional text label
            **kwargs: Additional ArrowAnnotation parameters
            
        Returns:
            ArrowAnnotation object
        """
        annotation = ArrowAnnotation(
            x_start=x_start,
            y_start=y_start,
            x_end=x_end,
            y_end=y_end,
            arrow_style=arrow_style,
            color=color,
            width=width,
            text=text,
            **kwargs
        )
        self.annotations.append(annotation)
        return annotation
    
    def add_rectangle(self, x: float, y: float,
                     width: float, height: float,
                     fill_color: Optional[str] = None,
                     edge_color: str = "#000000",
                     edge_width: float = 1.0,
                     **kwargs) -> ShapeAnnotation:
        """
        Add rectangle annotation
        
        Args:
            x: Bottom-left X coordinate
            y: Bottom-left Y coordinate
            width: Rectangle width
            height: Rectangle height
            fill_color: Fill color (None for no fill)
            edge_color: Edge color
            edge_width: Edge line width
            **kwargs: Additional ShapeAnnotation parameters
            
        Returns:
            ShapeAnnotation object
        """
        annotation = ShapeAnnotation(
            annotation_type=AnnotationType.RECTANGLE,
            x=x,
            y=y,
            width=width,
            height=height,
            fill_color=fill_color,
            edge_color=edge_color,
            edge_width=edge_width,
            **kwargs
        )
        self.annotations.append(annotation)
        return annotation
    
    def add_circle(self, x: float, y: float, radius: float,
                   fill_color: Optional[str] = None,
                   edge_color: str = "#000000",
                   edge_width: float = 1.0,
                   **kwargs) -> ShapeAnnotation:
        """
        Add circle annotation
        
        Args:
            x: Center X coordinate
            y: Center Y coordinate
            radius: Circle radius
            fill_color: Fill color (None for no fill)
            edge_color: Edge color
            edge_width: Edge line width
            **kwargs: Additional ShapeAnnotation parameters
            
        Returns:
            ShapeAnnotation object
        """
        annotation = ShapeAnnotation(
            annotation_type=AnnotationType.CIRCLE,
            x=x,
            y=y,
            width=radius * 2,  # Store diameter as width
            height=radius * 2,
            fill_color=fill_color,
            edge_color=edge_color,
            edge_width=edge_width,
            **kwargs
        )
        self.annotations.append(annotation)
        return annotation
    
    def clear_annotations(self):
        """Remove all annotations"""
        self.annotations.clear()
    
    def get_annotations(self, annotation_type: Optional[AnnotationType] = None) -> List[Any]:
        """
        Get annotations, optionally filtered by type
        
        Args:
            annotation_type: Filter by annotation type (None for all)
            
        Returns:
            List of annotations
        """
        if annotation_type is None:
            return self.annotations.copy()
        
        return [ann for ann in self.annotations 
                if isinstance(ann, ShapeAnnotation) and ann.annotation_type == annotation_type]


# ============================================================================
# COLORMAP MANAGER
# ============================================================================

class ColormapManager:
    """
    Manages colormaps for visualizations
    
    Provides:
    - Sequential colormaps (single hue gradients)
    - Diverging colormaps (two-hue gradients)
    - Qualitative colormaps (distinct colors)
    - Custom colormap creation
    - Color interpolation
    """
    
    def __init__(self):
        self.sequential_maps = {
            "blues": ["#f7fbff", "#deebf7", "#c6dbef", "#9ecae1", "#6baed6", 
                     "#4292c6", "#2171b5", "#08519c", "#08306b"],
            "reds": ["#fff5f0", "#fee0d2", "#fcbba1", "#fc9272", "#fb6a4a",
                    "#ef3b2c", "#cb181d", "#a50f15", "#67000d"],
            "greens": ["#f7fcf5", "#e5f5e0", "#c7e9c0", "#a1d99b", "#74c476",
                      "#41ab5d", "#238b45", "#006d2c", "#00441b"],
            "purples": ["#fcfbfd", "#efedf5", "#dadaeb", "#bcbddc", "#9e9ac8",
                       "#807dba", "#6a51a3", "#54278f", "#3f007d"],
            "greys": ["#ffffff", "#f0f0f0", "#d9d9d9", "#bdbdbd", "#969696",
                     "#737373", "#525252", "#252525", "#000000"]
        }
        
        self.diverging_maps = {
            "rdbu": ["#67001f", "#b2182b", "#d6604d", "#f4a582", "#fddbc7",
                    "#f7f7f7", "#d1e5f0", "#92c5de", "#4393c3", "#2166ac", "#053061"],
            "rdylgn": ["#a50026", "#d73027", "#f46d43", "#fdae61", "#fee08b",
                      "#ffffbf", "#d9ef8b", "#a6d96a", "#66bd63", "#1a9850", "#006837"],
            "brbg": ["#543005", "#8c510a", "#bf812d", "#dfc27d", "#f6e8c3",
                    "#f5f5f5", "#c7eae5", "#80cdc1", "#35978f", "#01665e", "#003c30"],
            "piyg": ["#8e0152", "#c51b7d", "#de77ae", "#f1b6da", "#fde0ef",
                    "#f7f7f7", "#e6f5d0", "#b8e186", "#7fbc41", "#4d9221", "#276419"]
        }
        
        self.qualitative_maps = {
            "set1": ["#e41a1c", "#377eb8", "#4daf4a", "#984ea3", "#ff7f00",
                    "#ffff33", "#a65628", "#f781bf", "#999999"],
            "set2": ["#66c2a5", "#fc8d62", "#8da0cb", "#e78ac3", "#a6d854",
                    "#ffd92f", "#e5c494", "#b3b3b3"],
            "set3": ["#8dd3c7", "#ffffb3", "#bebada", "#fb8072", "#80b1d3",
                    "#fdb462", "#b3de69", "#fccde5", "#d9d9d9", "#bc80bd"],
            "paired": ["#a6cee3", "#1f78b4", "#b2df8a", "#33a02c", "#fb9a99",
                      "#e31a1c", "#fdbf6f", "#ff7f00", "#cab2d6", "#6a3d9a"]
        }
    
    def get_sequential(self, name: str = "blues") -> List[str]:
        """
        Get sequential colormap
        
        Args:
            name: Colormap name
            
        Returns:
            List of color hex codes
        """
        return self.sequential_maps.get(name.lower(), self.sequential_maps["blues"])
    
    def get_diverging(self, name: str = "rdbu") -> List[str]:
        """
        Get diverging colormap
        
        Args:
            name: Colormap name
            
        Returns:
            List of color hex codes
        """
        return self.diverging_maps.get(name.lower(), self.diverging_maps["rdbu"])
    
    def get_qualitative(self, name: str = "set1") -> List[str]:
        """
        Get qualitative colormap
        
        Args:
            name: Colormap name
            
        Returns:
            List of color hex codes
        """
        return self.qualitative_maps.get(name.lower(), self.qualitative_maps["set1"])
    
    def interpolate_color(self, color1: str, color2: str, fraction: float) -> str:
        """
        Interpolate between two colors
        
        Args:
            color1: Start color (hex)
            color2: End color (hex)
            fraction: Interpolation fraction (0-1)
            
        Returns:
            Interpolated color (hex)
        """
        # Parse hex colors
        r1 = int(color1[1:3], 16)
        g1 = int(color1[3:5], 16)
        b1 = int(color1[5:7], 16)
        
        r2 = int(color2[1:3], 16)
        g2 = int(color2[3:5], 16)
        b2 = int(color2[5:7], 16)
        
        # Interpolate
        r = int(r1 + (r2 - r1) * fraction)
        g = int(g1 + (g2 - g1) * fraction)
        b = int(b1 + (b2 - b1) * fraction)
        
        # Clamp to valid range
        r = max(0, min(255, r))
        g = max(0, min(255, g))
        b = max(0, min(255, b))
        
        return f"#{r:02x}{g:02x}{b:02x}"
    
    def create_gradient(self, colors: List[str], n_colors: int = 256) -> List[str]:
        """
        Create color gradient from list of colors
        
        Args:
            colors: List of key colors (hex)
            n_colors: Number of colors in gradient
            
        Returns:
            List of interpolated colors
        """
        if len(colors) < 2:
            return colors * n_colors
        
        gradient = []
        n_segments = len(colors) - 1
        colors_per_segment = n_colors // n_segments
        
        for i in range(n_segments):
            for j in range(colors_per_segment):
                fraction = j / colors_per_segment
                color = self.interpolate_color(colors[i], colors[i + 1], fraction)
                gradient.append(color)
        
        # Add final color
        gradient.append(colors[-1])
        
        return gradient[:n_colors]
    
    def value_to_color(self, value: float, colormap: List[str],
                      vmin: float = 0.0, vmax: float = 1.0) -> str:
        """
        Map value to color using colormap
        
        Args:
            value: Value to map
            colormap: List of colors
            vmin: Minimum value
            vmax: Maximum value
            
        Returns:
            Color (hex)
        """
        # Normalize value to 0-1
        if vmax == vmin:
            normalized = 0.5
        else:
            normalized = (value - vmin) / (vmax - vmin)
        
        # Clamp to 0-1
        normalized = max(0.0, min(1.0, normalized))
        
        # Map to color index
        index = int(normalized * (len(colormap) - 1))
        index = max(0, min(len(colormap) - 1, index))
        
        return colormap[index]


# ============================================================================
# STYLE MANAGER
# ============================================================================

class StyleManager:
    """
    Manages plot styles and themes
    
    Provides:
    - Predefined style themes
    - RC parameter management
    - Style templates
    - Custom style creation
    """
    
    def __init__(self):
        self.current_style = PlotStyle.DEFAULT
        self.custom_params = StyleParameters()
    
    def get_style_params(self, style: PlotStyle) -> StyleParameters:
        """
        Get parameters for predefined style
        
        Args:
            style: PlotStyle enum
            
        Returns:
            StyleParameters object
        """
        params = StyleParameters()
        
        if style == PlotStyle.SEABORN:
            params.axes_facecolor = "#eaeaf2"
            params.axes_edgecolor = "#000000"
            params.axes_grid = True
            params.grid_color = "#ffffff"
            params.grid_linewidth = 1.5
            
        elif style == PlotStyle.GGPLOT:
            params.axes_facecolor = "#e5e5e5"
            params.axes_edgecolor = "#ffffff"
            params.axes_grid = True
            params.grid_color = "#ffffff"
            params.grid_linewidth = 1.0
            
        elif style == PlotStyle.DARK:
            params.figure_facecolor = "#1c1c1c"
            params.axes_facecolor = "#1c1c1c"
            params.axes_edgecolor = "#ffffff"
            params.xtick_color = "#ffffff"
            params.ytick_color = "#ffffff"
            params.grid_color = "#404040"
            
        elif style == PlotStyle.GRAYSCALE:
            params.line_color = "#404040"
            params.axes_edgecolor = "#404040"
            params.xtick_color = "#404040"
            params.ytick_color = "#404040"
            params.grid_color = "#b0b0b0"
            
        elif style == PlotStyle.CLASSIC:
            params.axes_facecolor = "#ffffff"
            params.axes_edgecolor = "#000000"
            params.axes_linewidth = 1.0
            params.axes_grid = False
            
        elif style == PlotStyle.BMH:
            params.axes_facecolor = "#f0f0f0"
            params.axes_edgecolor = "#000000"
            params.axes_grid = True
            params.grid_color = "#ffffff"
            
        elif style == PlotStyle.FIVETHIRTYEIGHT:
            params.figure_facecolor = "#f0f0f0"
            params.axes_facecolor = "#f0f0f0"
            params.axes_edgecolor = "#f0f0f0"
            params.axes_grid = True
            params.grid_color = "#cbcbcb"
            params.grid_linewidth = 1.5
        
        return params
    
    def apply_style(self, style: PlotStyle) -> StyleParameters:
        """
        Apply predefined style
        
        Args:
            style: PlotStyle to apply
            
        Returns:
            Applied StyleParameters
        """
        self.current_style = style
        self.custom_params = self.get_style_params(style)
        return self.custom_params
    
    def update_params(self, **kwargs) -> StyleParameters:
        """
        Update specific style parameters
        
        Args:
            **kwargs: Parameter name-value pairs
            
        Returns:
            Updated StyleParameters
        """
        for key, value in kwargs.items():
            if hasattr(self.custom_params, key):
                setattr(self.custom_params, key, value)
        
        return self.custom_params
    
    def reset_style(self):
        """Reset to default style"""
        self.current_style = PlotStyle.DEFAULT
        self.custom_params = StyleParameters()


# ============================================================================
# TEXT FORMATTER
# ============================================================================

class TextFormatter:
    """
    Manages text formatting for plot elements
    
    Provides:
    - Font management
    - Text sizing
    - Text rotation and alignment
    - Special characters and symbols
    """
    
    def __init__(self):
        self.default_font_family = "sans-serif"
        self.default_font_size = 10.0
    
    def format_text(self, text: str,
                   font_size: Optional[float] = None,
                   font_family: Optional[str] = None,
                   font_weight: str = "normal",
                   font_style: str = "normal",
                   color: str = "#000000") -> Dict[str, Any]:
        """
        Create text formatting specification
        
        Args:
            text: Text content
            font_size: Font size in points
            font_family: Font family name
            font_weight: Font weight (normal, bold)
            font_style: Font style (normal, italic)
            color: Text color
            
        Returns:
            Text format specification dictionary
        """
        return {
            "text": text,
            "font_size": font_size or self.default_font_size,
            "font_family": font_family or self.default_font_family,
            "font_weight": font_weight,
            "font_style": font_style,
            "color": color
        }
    
    def rotate_text(self, rotation: float,
                   horizontal_align: HorizontalAlignment = HorizontalAlignment.CENTER,
                   vertical_align: VerticalAlignment = VerticalAlignment.CENTER) -> Dict[str, Any]:
        """
        Create text rotation specification
        
        Args:
            rotation: Rotation angle in degrees
            horizontal_align: Horizontal alignment
            vertical_align: Vertical alignment
            
        Returns:
            Rotation specification dictionary
        """
        return {
            "rotation": rotation,
            "horizontal_align": horizontal_align.value,
            "vertical_align": vertical_align.value
        }
    
    def format_number(self, value: float, precision: int = 2,
                     scientific: bool = False) -> str:
        """
        Format number for display
        
        Args:
            value: Number to format
            precision: Decimal places
            scientific: Use scientific notation
            
        Returns:
            Formatted string
        """
        if scientific:
            return f"{value:.{precision}e}"
        else:
            return f"{value:.{precision}f}"
    
    def create_superscript(self, base: str, superscript: str) -> str:
        """
        Create superscript notation (for labels)
        
        Args:
            base: Base text
            superscript: Superscript text
            
        Returns:
            Formatted string with markup
        """
        return f"{base}^{{{superscript}}}"
    
    def create_subscript(self, base: str, subscript: str) -> str:
        """
        Create subscript notation (for labels)
        
        Args:
            base: Base text
            subscript: Subscript text
            
        Returns:
            Formatted string with markup
        """
        return f"{base}_{{{subscript}}}"
    
    def wrap_text(self, text: str, max_width: int = 40) -> List[str]:
        """
        Wrap text to multiple lines
        
        Args:
            text: Text to wrap
            max_width: Maximum characters per line
            
        Returns:
            List of text lines
        """
        words = text.split()
        lines = []
        current_line = []
        current_length = 0
        
        for word in words:
            word_length = len(word)
            
            if current_length + word_length + len(current_line) <= max_width:
                current_line.append(word)
                current_length += word_length
            else:
                if current_line:
                    lines.append(" ".join(current_line))
                current_line = [word]
                current_length = word_length
        
        if current_line:
            lines.append(" ".join(current_line))
        
        return lines


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def annotate(text: str, xy: Tuple[float, float], **kwargs) -> TextAnnotation:
    """
    Quick text annotation
    
    Args:
        text: Text content
        xy: (x, y) coordinates
        **kwargs: Additional annotation parameters
        
    Returns:
        TextAnnotation object
    """
    manager = AnnotationManager()
    return manager.add_text(text, xy[0], xy[1], **kwargs)


def arrow(xy_start: Tuple[float, float], xy_end: Tuple[float, float], **kwargs) -> ArrowAnnotation:
    """
    Quick arrow annotation
    
    Args:
        xy_start: (x, y) start coordinates
        xy_end: (x, y) end coordinates
        **kwargs: Additional arrow parameters
        
    Returns:
        ArrowAnnotation object
    """
    manager = AnnotationManager()
    return manager.add_arrow(xy_start[0], xy_start[1], xy_end[0], xy_end[1], **kwargs)


def style(name: str) -> StyleParameters:
    """
    Quick style application
    
    Args:
        name: Style name
        
    Returns:
        StyleParameters object
    """
    manager = StyleManager()
    style_enum = PlotStyle[name.upper()] if hasattr(PlotStyle, name.upper()) else PlotStyle.DEFAULT
    return manager.apply_style(style_enum)


def get_cmap(name: str, cmap_type: str = "sequential") -> List[str]:
    """
    Get colormap by name
    
    Args:
        name: Colormap name
        cmap_type: Type: 'sequential', 'diverging', or 'qualitative'
        
    Returns:
        List of colors
    """
    manager = ColormapManager()
    
    if cmap_type == "sequential":
        return manager.get_sequential(name)
    elif cmap_type == "diverging":
        return manager.get_diverging(name)
    elif cmap_type == "qualitative":
        return manager.get_qualitative(name)
    else:
        return manager.get_sequential(name)


def format_sci(value: float, precision: int = 2) -> str:
    """Format number in scientific notation"""
    formatter = TextFormatter()
    return formatter.format_number(value, precision, scientific=True)


def format_num(value: float, precision: int = 2) -> str:
    """Format number with fixed precision"""
    formatter = TextFormatter()
    return formatter.format_number(value, precision, scientific=False)


def sup(base: str, superscript: str) -> str:
    """Create superscript notation"""
    formatter = TextFormatter()
    return formatter.create_superscript(base, superscript)


def sub(base: str, subscript: str) -> str:
    """Create subscript notation"""
    formatter = TextFormatter()
    return formatter.create_subscript(base, subscript)
