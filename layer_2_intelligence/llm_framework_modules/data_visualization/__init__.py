"""
Data Visualization Subsystem

Comprehensive data visualization framework providing plot creation,
customization, and layout management capabilities.

Modules:
- Module 158: Basic Plotting
- Module 159: Advanced Visualizations
- Module 160: Plot Customization
- Module 161: Subplots & Layouts

Clinical-grade implementation following Matplotlib methodology.
"""

# Module 158: Basic Plotting
from .basic_plotting import (
    # Classes
    PlotCreator,
    AxisFormatter,
    LineStyleManager,
    LegendManager,
    # Data classes
    PlotSeries,
    AxisProperties,
    LegendProperties,
    PlotData,
    # Enumerations
    PlotType,
    LineStyle,
    MarkerStyle,
    LegendPosition,
    # Helper functions
    plot,
    scatter,
    bar,
    barh,
    pie,
    xlabel,
    ylabel,
    title
)

# Module 159: Advanced Visualizations
from .advanced_visualizations import (
    # Classes
    HistogramPlotter,
    ContourPlotter,
    HeatmapCreator,
    Plot3D,
    # Data classes
    HistogramData,
    ContourData,
    HeatmapData,
    Plot3DData,
    # Enumerations
    HistogramType,
    ContourType,
    ColormapType,
    Plot3DType,
    # Helper functions
    hist,
    contour,
    contourf,
    heatmap,
    surface,
    wireframe
)

# Module 160: Plot Customization
from .plot_customization import (
    # Classes
    AnnotationManager,
    ColormapManager,
    StyleManager,
    TextFormatter,
    # Data classes
    TextAnnotation,
    ArrowAnnotation,
    ShapeAnnotation,
    ColorMapDefinition,
    StyleParameters,
    # Enumerations
    AnnotationType,
    ArrowStyle,
    HorizontalAlignment,
    VerticalAlignment,
    PlotStyle,
    # Helper functions
    annotate,
    arrow,
    style,
    get_cmap,
    format_sci,
    format_num,
    sup,
    sub
)

# Module 161: Subplots & Layouts
from .subplots_layouts import (
    # Classes
    SubplotManager,
    LayoutOptimizer,
    FigureManager,
    GridSpecCreator,
    # Data classes
    SubplotPosition,
    SubplotSpec,
    GridSpec,
    FigureProperties,
    LayoutPadding,
    # Enumerations
    LayoutType,
    ConstrainedLayoutMode,
    ShareAxisMode,
    FigureFormat,
    # Helper functions
    subplots,
    subplot,
    figure,
    tight_layout,
    gridspec
)

__all__ = [
    # Module 158: Basic Plotting - Classes
    'PlotCreator',
    'AxisFormatter',
    'LineStyleManager',
    'LegendManager',
    # Module 158: Basic Plotting - Data classes
    'PlotSeries',
    'AxisProperties',
    'LegendProperties',
    'PlotData',
    # Module 158: Basic Plotting - Enums
    'PlotType',
    'LineStyle',
    'MarkerStyle',
    'LegendPosition',
    # Module 158: Basic Plotting - Helpers
    'plot',
    'scatter',
    'bar',
    'barh',
    'pie',
    'xlabel',
    'ylabel',
    'title',
    
    # Module 159: Advanced Visualizations - Classes
    'HistogramPlotter',
    'ContourPlotter',
    'HeatmapCreator',
    'Plot3D',
    # Module 159: Advanced Visualizations - Data classes
    'HistogramData',
    'ContourData',
    'HeatmapData',
    'Plot3DData',
    # Module 159: Advanced Visualizations - Enums
    'HistogramType',
    'ContourType',
    'ColormapType',
    'Plot3DType',
    # Module 159: Advanced Visualizations - Helpers
    'hist',
    'contour',
    'contourf',
    'heatmap',
    'surface',
    'wireframe',
    
    # Module 160: Plot Customization - Classes
    'AnnotationManager',
    'ColormapManager',
    'StyleManager',
    'TextFormatter',
    # Module 160: Plot Customization - Data classes
    'TextAnnotation',
    'ArrowAnnotation',
    'ShapeAnnotation',
    'ColorMapDefinition',
    'StyleParameters',
    # Module 160: Plot Customization - Enums
    'AnnotationType',
    'ArrowStyle',
    'HorizontalAlignment',
    'VerticalAlignment',
    'PlotStyle',
    # Module 160: Plot Customization - Helpers
    'annotate',
    'arrow',
    'style',
    'get_cmap',
    'format_sci',
    'format_num',
    'sup',
    'sub',
    
    # Module 161: Subplots & Layouts - Classes
    'SubplotManager',
    'LayoutOptimizer',
    'FigureManager',
    'GridSpecCreator',
    # Module 161: Subplots & Layouts - Data classes
    'SubplotPosition',
    'SubplotSpec',
    'GridSpec',
    'FigureProperties',
    'LayoutPadding',
    # Module 161: Subplots & Layouts - Enums
    'LayoutType',
    'ConstrainedLayoutMode',
    'ShareAxisMode',
    'FigureFormat',
    # Module 161: Subplots & Layouts - Helpers
    'subplots',
    'subplot',
    'figure',
    'tight_layout',
    'gridspec',
]

__version__ = '1.0.0'
__author__ = 'Veritaxis Data Analysis Framework'
__description__ = 'Clinical-grade data visualization subsystem'
