"""
Visualization Module Collection
==============================

Modular visualization components from Veritaxis Chapter 3.
Includes matplotlib, seaborn, D3.js, SVG Maps, and Worldmap visualization capabilities for LLM analysis.

Modules:
- Module 133: D3VisualizationModule - Interactive web visualizations with D3.js
- Module 134: SVGMapsModule - Geographic visualizations with SVG Maps
- Module 182: Worldmap Integration - Grafana-style geospatial mapping
- PlotEngineModule - Matplotlib plotting
- SeabornPlotsModule - Statistical visualizations
- DynamicVisualizerModule - Dynamic plot generation
"""

from .plot_engine import PlotEngineModule
from .seaborn_plots import SeabornPlotsModule
from .dynamic_visualizer import DynamicVisualizerModule
from .d3_visualization import (
    D3VisualizationModule,
    VisualizationType,
    ChartTheme,
    ExportFormat,
    VisualizationConfig,
    ChartData,
    GraphNode,
    GraphEdge,
    TimelineEvent
)
from .svg_maps import (
    SVGMapsModule,
    MapRegion,
    MapVisualizationType,
    ColorScheme,
    GeographicDataPoint,
    MapConfig,
    FlowConnection
)
from .worldmap_integration import (
    WorldmapPanel,
    GeohashDecoder,
    WorldmapConfig,
    MapCenter,
    LocationData,
    DataPoint,
    CircleMarker,
    LegendConfig,
    TileServer,
    TileServerConfig,
    LocationDataFormat,
    CircleScaling,
    create_world_traffic_map,
    create_geohash_heatmap
)

__all__ = [
    # Original modules
    'PlotEngineModule',
    'SeabornPlotsModule', 
    'DynamicVisualizerModule',
    
    # Module 133: D3 Visualization
    'D3VisualizationModule',
    'VisualizationType',
    'ChartTheme',
    'ExportFormat',
    'VisualizationConfig',
    'ChartData',
    'GraphNode',
    'GraphEdge',
    'TimelineEvent',
    
    # Module 134: SVG Maps
    'SVGMapsModule',
    'MapRegion',
    'MapVisualizationType',
    'ColorScheme',
    'GeographicDataPoint',
    'MapConfig',
    'FlowConnection',
    
    # Module 182: Worldmap Integration
    'WorldmapPanel',
    'GeohashDecoder',
    'WorldmapConfig',
    'MapCenter',
    'LocationData',
    'DataPoint',
    'CircleMarker',
    'LegendConfig',
    'TileServer',
    'TileServerConfig',
    'LocationDataFormat',
    'CircleScaling',
    'create_world_traffic_map',
    'create_geohash_heatmap',
]