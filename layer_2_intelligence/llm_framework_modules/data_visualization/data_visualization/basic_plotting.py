"""
Module 158: Basic Plotting

This module provides fundamental plotting capabilities including:
- Line plots with multiple series
- Scatter plots with marker customization
- Bar charts (vertical and horizontal)
- Pie charts with labels and percentages
- Axis formatting (labels, titles, limits, ticks, grids)
- Line styling (colors, widths, markers, line styles)
- Legend management (positioning, labels, styling)

Provides Matplotlib-equivalent basic plotting without external dependencies.
Uses HTML/SVG output for visualization rendering.
"""

from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Any, Dict, Union
from enum import Enum
import math
import json


# ============================================================================
# ENUMERATIONS
# ============================================================================

class PlotType(Enum):
    """Types of basic plots"""
    LINE = "line"
    SCATTER = "scatter"
    BAR = "bar"
    BARH = "barh"  # Horizontal bar
    PIE = "pie"
    AREA = "area"
    STEP = "step"


class LineStyle(Enum):
    """Line style options"""
    SOLID = "solid"
    DASHED = "dashed"
    DOTTED = "dotted"
    DASHDOT = "dashdot"
    NONE = "none"


class MarkerStyle(Enum):
    """Marker style options for scatter/line plots"""
    CIRCLE = "circle"
    SQUARE = "square"
    TRIANGLE = "triangle"
    DIAMOND = "diamond"
    CROSS = "cross"
    PLUS = "plus"
    STAR = "star"
    NONE = "none"


class LegendPosition(Enum):
    """Legend positioning options"""
    UPPER_RIGHT = "upper right"
    UPPER_LEFT = "upper left"
    LOWER_RIGHT = "lower right"
    LOWER_LEFT = "lower left"
    CENTER = "center"
    CENTER_RIGHT = "center right"
    CENTER_LEFT = "center left"
    UPPER_CENTER = "upper center"
    LOWER_CENTER = "lower center"
    BEST = "best"


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class PlotSeries:
    """Represents a single data series in a plot"""
    x_data: List[float]
    y_data: List[float]
    label: Optional[str] = None
    color: str = "#1f77b4"  # Default blue
    line_style: LineStyle = LineStyle.SOLID
    line_width: float = 2.0
    marker: MarkerStyle = MarkerStyle.NONE
    marker_size: float = 6.0
    alpha: float = 1.0  # Opacity


@dataclass
class AxisProperties:
    """Properties for plot axes"""
    x_label: str = ""
    y_label: str = ""
    title: str = ""
    x_limit: Optional[Tuple[float, float]] = None
    y_limit: Optional[Tuple[float, float]] = None
    x_scale: str = "linear"  # or "log"
    y_scale: str = "linear"
    grid: bool = True
    grid_alpha: float = 0.3


@dataclass
class LegendProperties:
    """Properties for plot legend"""
    show: bool = True
    position: LegendPosition = LegendPosition.BEST
    font_size: float = 10.0
    frame: bool = True
    shadow: bool = False
    alpha: float = 0.8


@dataclass
class PlotData:
    """Complete plot data structure"""
    series: List[PlotSeries] = field(default_factory=list)
    axis_props: AxisProperties = field(default_factory=AxisProperties)
    legend_props: LegendProperties = field(default_factory=LegendProperties)
    plot_type: PlotType = PlotType.LINE
    figure_width: float = 800.0
    figure_height: float = 600.0


# ============================================================================
# PLOT CREATOR
# ============================================================================

class PlotCreator:
    """
    Creates basic plot types with data and styling
    
    Provides methods to create:
    - Line plots
    - Scatter plots
    - Bar charts (vertical and horizontal)
    - Pie charts
    - Area plots
    - Step plots
    """
    
    def __init__(self):
        self.default_colors = [
            "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd",
            "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf"
        ]
        self.color_index = 0
    
    def _get_next_color(self) -> str:
        """Get next color from default palette"""
        color = self.default_colors[self.color_index % len(self.default_colors)]
        self.color_index += 1
        return color
    
    def line_plot(self, x: List[float], y: List[float], 
                  label: Optional[str] = None,
                  color: Optional[str] = None,
                  line_style: LineStyle = LineStyle.SOLID,
                  line_width: float = 2.0,
                  marker: MarkerStyle = MarkerStyle.NONE,
                  marker_size: float = 6.0) -> PlotSeries:
        """
        Create a line plot series
        
        Args:
            x: X-axis data
            y: Y-axis data
            label: Series label for legend
            color: Line color (hex or name)
            line_style: Style of line
            line_width: Width of line in pixels
            marker: Marker style at data points
            marker_size: Size of markers
            
        Returns:
            PlotSeries object
        """
        if len(x) != len(y):
            raise ValueError(f"x and y must have same length: {len(x)} != {len(y)}")
        
        return PlotSeries(
            x_data=list(x),
            y_data=list(y),
            label=label,
            color=color or self._get_next_color(),
            line_style=line_style,
            line_width=line_width,
            marker=marker,
            marker_size=marker_size
        )
    
    def scatter_plot(self, x: List[float], y: List[float],
                     label: Optional[str] = None,
                     color: Optional[str] = None,
                     marker: MarkerStyle = MarkerStyle.CIRCLE,
                     marker_size: float = 8.0,
                     alpha: float = 0.7) -> PlotSeries:
        """
        Create a scatter plot series
        
        Args:
            x: X-axis data
            y: Y-axis data
            label: Series label
            color: Marker color
            marker: Marker shape
            marker_size: Size of markers
            alpha: Opacity (0-1)
            
        Returns:
            PlotSeries object
        """
        if len(x) != len(y):
            raise ValueError(f"x and y must have same length: {len(x)} != {len(y)}")
        
        return PlotSeries(
            x_data=list(x),
            y_data=list(y),
            label=label,
            color=color or self._get_next_color(),
            line_style=LineStyle.NONE,  # No line for scatter
            marker=marker,
            marker_size=marker_size,
            alpha=alpha
        )
    
    def bar_plot(self, categories: List[str], values: List[float],
                 label: Optional[str] = None,
                 color: Optional[str] = None,
                 horizontal: bool = False) -> Dict[str, Any]:
        """
        Create a bar chart
        
        Args:
            categories: Category labels
            values: Bar heights/lengths
            label: Series label
            color: Bar color
            horizontal: If True, create horizontal bars
            
        Returns:
            Dictionary with bar chart data
        """
        if len(categories) != len(values):
            raise ValueError("Categories and values must have same length")
        
        return {
            "type": PlotType.BARH if horizontal else PlotType.BAR,
            "categories": list(categories),
            "values": list(values),
            "label": label,
            "color": color or self._get_next_color()
        }
    
    def pie_chart(self, labels: List[str], sizes: List[float],
                  colors: Optional[List[str]] = None,
                  explode: Optional[List[float]] = None,
                  autopct: bool = True) -> Dict[str, Any]:
        """
        Create a pie chart
        
        Args:
            labels: Slice labels
            sizes: Slice sizes (values, not percentages)
            colors: Custom colors for each slice
            explode: Offset distances for slices
            autopct: If True, show percentages
            
        Returns:
            Dictionary with pie chart data
        """
        if len(labels) != len(sizes):
            raise ValueError("Labels and sizes must have same length")
        
        # Generate colors if not provided
        if colors is None:
            colors = [self.default_colors[i % len(self.default_colors)] 
                     for i in range(len(labels))]
        
        # Default explode (no offset)
        if explode is None:
            explode = [0.0] * len(labels)
        
        # Calculate percentages
        total = sum(sizes)
        percentages = [100.0 * s / total if total > 0 else 0.0 for s in sizes]
        
        return {
            "type": PlotType.PIE,
            "labels": list(labels),
            "sizes": list(sizes),
            "percentages": percentages,
            "colors": colors,
            "explode": explode,
            "autopct": autopct
        }


# ============================================================================
# AXIS FORMATTER
# ============================================================================

class AxisFormatter:
    """
    Manages axis properties, labels, limits, and formatting
    
    Provides control over:
    - Axis labels and titles
    - Axis limits (min/max ranges)
    - Scale types (linear, logarithmic)
    - Tick marks and labels
    - Grid display
    """
    
    def set_labels(self, axis_props: AxisProperties,
                   x_label: str = "", y_label: str = "",
                   title: str = "") -> AxisProperties:
        """
        Set axis labels and title
        
        Args:
            axis_props: AxisProperties to modify
            x_label: X-axis label
            y_label: Y-axis label
            title: Plot title
            
        Returns:
            Updated AxisProperties
        """
        axis_props.x_label = x_label
        axis_props.y_label = y_label
        axis_props.title = title
        return axis_props
    
    def set_limits(self, axis_props: AxisProperties,
                   x_min: Optional[float] = None,
                   x_max: Optional[float] = None,
                   y_min: Optional[float] = None,
                   y_max: Optional[float] = None) -> AxisProperties:
        """
        Set axis limits
        
        Args:
            axis_props: AxisProperties to modify
            x_min: Minimum x value
            x_max: Maximum x value
            y_min: Minimum y value
            y_max: Maximum y value
            
        Returns:
            Updated AxisProperties
        """
        if x_min is not None or x_max is not None:
            axis_props.x_limit = (x_min, x_max)
        if y_min is not None or y_max is not None:
            axis_props.y_limit = (y_min, y_max)
        return axis_props
    
    def set_scale(self, axis_props: AxisProperties,
                  x_scale: str = "linear",
                  y_scale: str = "linear") -> AxisProperties:
        """
        Set axis scale (linear or logarithmic)
        
        Args:
            axis_props: AxisProperties to modify
            x_scale: "linear" or "log"
            y_scale: "linear" or "log"
            
        Returns:
            Updated AxisProperties
        """
        if x_scale not in ["linear", "log"]:
            raise ValueError(f"Invalid x_scale: {x_scale}")
        if y_scale not in ["linear", "log"]:
            raise ValueError(f"Invalid y_scale: {y_scale}")
        
        axis_props.x_scale = x_scale
        axis_props.y_scale = y_scale
        return axis_props
    
    def set_grid(self, axis_props: AxisProperties,
                 show: bool = True,
                 alpha: float = 0.3) -> AxisProperties:
        """
        Configure grid display
        
        Args:
            axis_props: AxisProperties to modify
            show: Whether to show grid
            alpha: Grid opacity (0-1)
            
        Returns:
            Updated AxisProperties
        """
        axis_props.grid = show
        axis_props.grid_alpha = max(0.0, min(1.0, alpha))
        return axis_props
    
    def auto_limits(self, series_list: List[PlotSeries]) -> Tuple[Tuple[float, float], Tuple[float, float]]:
        """
        Calculate automatic axis limits from data
        
        Args:
            series_list: List of PlotSeries to analyze
            
        Returns:
            Tuple of (x_limits, y_limits)
        """
        if not series_list:
            return ((0.0, 1.0), (0.0, 1.0))
        
        # Collect all x and y values
        all_x = []
        all_y = []
        for series in series_list:
            all_x.extend(series.x_data)
            all_y.extend(series.y_data)
        
        if not all_x or not all_y:
            return ((0.0, 1.0), (0.0, 1.0))
        
        # Calculate ranges with 5% padding
        x_min, x_max = min(all_x), max(all_x)
        y_min, y_max = min(all_y), max(all_y)
        
        x_range = x_max - x_min
        y_range = y_max - y_min
        
        # Add padding (5% on each side)
        x_padding = x_range * 0.05 if x_range > 0 else 0.5
        y_padding = y_range * 0.05 if y_range > 0 else 0.5
        
        x_limits = (x_min - x_padding, x_max + x_padding)
        y_limits = (y_min - y_padding, y_max + y_padding)
        
        return (x_limits, y_limits)


# ============================================================================
# LINE STYLE MANAGER
# ============================================================================

class LineStyleManager:
    """
    Manages line styles, colors, and markers
    
    Provides utilities for:
    - Color palette management
    - Line style patterns
    - Marker shapes
    - Style cycling for multiple series
    """
    
    def __init__(self):
        self.color_palettes = {
            "default": ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd",
                       "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf"],
            "pastel": ["#aec7e8", "#ffbb78", "#98df8a", "#ff9896", "#c5b0d5",
                      "#c49c94", "#f7b6d2", "#c7c7c7", "#dbdb8d", "#9edae5"],
            "dark": ["#17517c", "#bf5b00", "#1f6f1f", "#a51d1d", "#6b4c99",
                    "#5d3829", "#b54c8a", "#5c5c5c", "#8c8c16", "#0f8e9e"],
            "vibrant": ["#e60049", "#0bb4ff", "#50e991", "#e6d800", "#9b19f5",
                       "#ffa300", "#dc0ab4", "#b3d4ff", "#00bfa0", "#fdcce5"]
        }
        self.current_palette = "default"
    
    def get_color_palette(self, palette_name: str = "default") -> List[str]:
        """
        Get a color palette by name
        
        Args:
            palette_name: Name of palette
            
        Returns:
            List of color hex codes
        """
        return self.color_palettes.get(palette_name, self.color_palettes["default"])
    
    def cycle_colors(self, n: int, palette: str = "default") -> List[str]:
        """
        Generate n colors cycling through palette
        
        Args:
            n: Number of colors needed
            palette: Palette name
            
        Returns:
            List of n colors
        """
        colors = self.get_color_palette(palette)
        return [colors[i % len(colors)] for i in range(n)]
    
    def apply_style(self, series: PlotSeries,
                    color: Optional[str] = None,
                    line_style: Optional[LineStyle] = None,
                    line_width: Optional[float] = None,
                    marker: Optional[MarkerStyle] = None,
                    marker_size: Optional[float] = None) -> PlotSeries:
        """
        Apply styling to a PlotSeries
        
        Args:
            series: PlotSeries to style
            color: New color
            line_style: New line style
            line_width: New line width
            marker: New marker style
            marker_size: New marker size
            
        Returns:
            Styled PlotSeries
        """
        if color is not None:
            series.color = color
        if line_style is not None:
            series.line_style = line_style
        if line_width is not None:
            series.line_width = line_width
        if marker is not None:
            series.marker = marker
        if marker_size is not None:
            series.marker_size = marker_size
        
        return series
    
    def get_line_dash_pattern(self, line_style: LineStyle) -> str:
        """
        Get SVG dash pattern for line style
        
        Args:
            line_style: LineStyle enum
            
        Returns:
            SVG stroke-dasharray string
        """
        patterns = {
            LineStyle.SOLID: "none",
            LineStyle.DASHED: "8,4",
            LineStyle.DOTTED: "2,2",
            LineStyle.DASHDOT: "8,4,2,4",
            LineStyle.NONE: "none"
        }
        return patterns.get(line_style, "none")


# ============================================================================
# LEGEND MANAGER
# ============================================================================

class LegendManager:
    """
    Manages plot legends
    
    Handles:
    - Legend positioning
    - Label formatting
    - Legend styling
    - Automatic legend generation from series
    """
    
    def create_legend(self, series_list: List[PlotSeries],
                      position: LegendPosition = LegendPosition.BEST,
                      font_size: float = 10.0,
                      show_frame: bool = True,
                      shadow: bool = False) -> LegendProperties:
        """
        Create legend properties from series list
        
        Args:
            series_list: List of PlotSeries
            position: Legend position
            font_size: Font size
            show_frame: Show frame around legend
            shadow: Add shadow effect
            
        Returns:
            LegendProperties object
        """
        # Only show legend if at least one series has a label
        has_labels = any(s.label for s in series_list)
        
        return LegendProperties(
            show=has_labels,
            position=position,
            font_size=font_size,
            frame=show_frame,
            shadow=shadow
        )
    
    def get_position_coords(self, position: LegendPosition,
                           plot_width: float,
                           plot_height: float) -> Tuple[float, float]:
        """
        Convert legend position to coordinates
        
        Args:
            position: LegendPosition enum
            plot_width: Width of plot area
            plot_height: Height of plot area
            
        Returns:
            (x, y) coordinates for legend placement
        """
        # Coordinates relative to plot area (0-1 range)
        positions = {
            LegendPosition.UPPER_RIGHT: (0.95, 0.05),
            LegendPosition.UPPER_LEFT: (0.05, 0.05),
            LegendPosition.LOWER_RIGHT: (0.95, 0.95),
            LegendPosition.LOWER_LEFT: (0.05, 0.95),
            LegendPosition.CENTER: (0.5, 0.5),
            LegendPosition.CENTER_RIGHT: (0.95, 0.5),
            LegendPosition.CENTER_LEFT: (0.05, 0.5),
            LegendPosition.UPPER_CENTER: (0.5, 0.05),
            LegendPosition.LOWER_CENTER: (0.5, 0.95),
            LegendPosition.BEST: (0.95, 0.05)  # Default to upper right
        }
        
        rel_x, rel_y = positions.get(position, (0.95, 0.05))
        return (plot_width * rel_x, plot_height * rel_y)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def plot(x: List[float], y: List[float], **kwargs) -> PlotSeries:
    """
    Quick line plot creation
    
    Args:
        x: X-axis data
        y: Y-axis data
        **kwargs: Additional arguments for line_plot
        
    Returns:
        PlotSeries object
    """
    creator = PlotCreator()
    return creator.line_plot(x, y, **kwargs)


def scatter(x: List[float], y: List[float], **kwargs) -> PlotSeries:
    """
    Quick scatter plot creation
    
    Args:
        x: X-axis data
        y: Y-axis data
        **kwargs: Additional arguments for scatter_plot
        
    Returns:
        PlotSeries object
    """
    creator = PlotCreator()
    return creator.scatter_plot(x, y, **kwargs)


def bar(categories: List[str], values: List[float], **kwargs) -> Dict[str, Any]:
    """
    Quick bar chart creation
    
    Args:
        categories: Category labels
        values: Bar values
        **kwargs: Additional arguments for bar_plot
        
    Returns:
        Bar chart data dictionary
    """
    creator = PlotCreator()
    return creator.bar_plot(categories, values, **kwargs)


def barh(categories: List[str], values: List[float], **kwargs) -> Dict[str, Any]:
    """
    Quick horizontal bar chart creation
    
    Args:
        categories: Category labels
        values: Bar values
        **kwargs: Additional arguments for bar_plot
        
    Returns:
        Horizontal bar chart data dictionary
    """
    creator = PlotCreator()
    return creator.bar_plot(categories, values, horizontal=True, **kwargs)


def pie(labels: List[str], sizes: List[float], **kwargs) -> Dict[str, Any]:
    """
    Quick pie chart creation
    
    Args:
        labels: Slice labels
        sizes: Slice sizes
        **kwargs: Additional arguments for pie_chart
        
    Returns:
        Pie chart data dictionary
    """
    creator = PlotCreator()
    return creator.pie_chart(labels, sizes, **kwargs)


def xlabel(text: str) -> str:
    """Set x-axis label (returns text for use with AxisFormatter)"""
    return text


def ylabel(text: str) -> str:
    """Set y-axis label (returns text for use with AxisFormatter)"""
    return text


def title(text: str) -> str:
    """Set plot title (returns text for use with AxisFormatter)"""
    return text
