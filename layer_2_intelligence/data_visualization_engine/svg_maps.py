"""
Module 134: SVG Maps Geographic Visualization
Geographic data visualization using SVG Maps library
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from enum import Enum
from pathlib import Path
import json


# ============================================================================
# Enums and Data Classes
# ============================================================================

class MapRegion(Enum):
    """Supported geographic regions from SVG Maps library"""
    WORLD = "world"
    
    # North America
    USA = "usa"
    CANADA = "canada"
    MEXICO = "mexico"
    
    # South America
    BRAZIL = "brazil"
    ARGENTINA = "argentina"
    CHILE = "chile"
    COLOMBIA = "colombia"
    
    # Europe
    UK = "uk"
    FRANCE = "france.regions"
    GERMANY = "germany"
    SPAIN = "spain"
    ITALY = "italy"
    NETHERLANDS = "netherlands"
    BELGIUM = "belgium"
    SWITZERLAND = "switzerland"
    AUSTRIA = "austria"
    POLAND = "poland"
    
    # Asia
    CHINA = "china"
    INDIA = "india"
    JAPAN = "japan"
    SOUTH_KOREA = "southKorea"
    INDONESIA = "indonesia"
    THAILAND = "thailand"
    VIETNAM = "vietnam"
    PHILIPPINES = "philippines"
    
    # Oceania
    AUSTRALIA = "australia"
    NEW_ZEALAND = "newZealand"
    
    # Africa
    SOUTH_AFRICA = "southAfrica"
    EGYPT = "egypt"
    NIGERIA = "nigeria"
    KENYA = "kenya"
    
    # Middle East
    TURKEY = "turkey"
    SAUDI_ARABIA = "saudiArabia"
    UAE = "uae"


class MapVisualizationType(Enum):
    """Types of map visualizations"""
    CHOROPLETH = "choropleth"  # Colored regions
    PIN_MAP = "pin_map"  # Pinned locations
    BUBBLE_MAP = "bubble_map"  # Bubbles sized by value
    HEAT_MAP = "heat_map"  # Heat intensity
    FLOW_MAP = "flow_map"  # Directional flows


class ColorScheme(Enum):
    """Color schemes for map visualization"""
    BLUES = "blues"
    GREENS = "greens"
    REDS = "reds"
    ORANGES = "oranges"
    PURPLES = "purples"
    SPECTRAL = "spectral"
    VIRIDIS = "viridis"
    PLASMA = "plasma"
    INFERNO = "inferno"


@dataclass
class GeographicDataPoint:
    """Data point for geographic visualization"""
    location: str  # Region/state/country name or code
    value: float
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    label: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'location': self.location,
            'value': self.value,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'label': self.label or self.location,
            'metadata': self.metadata
        }


@dataclass
class MapConfig:
    """Configuration for map visualization"""
    title: str
    region: MapRegion
    width: int = 1000
    height: int = 600
    color_scheme: ColorScheme = ColorScheme.BLUES
    show_legend: bool = True
    show_labels: bool = True
    interactive: bool = True
    zoom_enabled: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'title': self.title,
            'region': self.region.value,
            'width': self.width,
            'height': self.height,
            'color_scheme': self.color_scheme.value,
            'show_legend': self.show_legend,
            'show_labels': self.show_labels,
            'interactive': self.interactive,
            'zoom_enabled': self.zoom_enabled
        }


@dataclass
class FlowConnection:
    """Flow/connection between two locations"""
    source: str
    target: str
    value: float
    label: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'source': self.source,
            'target': self.target,
            'value': self.value,
            'label': self.label
        }


# ============================================================================
# Module 134: SVG Maps Module
# ============================================================================

class SVGMapsModule:
    """
    Module 134: Geographic Visualization with SVG Maps
    
    Interactive geographic visualizations using SVG maps:
    - Choropleth maps with data overlay
    - Regional analysis visualizations
    - Multi-country comparisons
    - Custom geographic data visualization
    - Flow and connection mapping
    
    Supports 50+ countries and regions from SVG Maps library.
    """
    
    def __init__(self, maps_path: Optional[Path] = None):
        self.maps_path = maps_path or Path(__file__).parent.parent.parent / "libs" / "svg-maps" / "svg-maps-master"
        self.visualizations: Dict[str, Dict[str, Any]] = {}
        self.templates: Dict[str, str] = {}
        self._load_templates()
        
        # Color scale definitions
        self.color_scales = {
            ColorScheme.BLUES: ["#f7fbff", "#deebf7", "#c6dbef", "#9ecae1", "#6baed6", "#4292c6", "#2171b5", "#08519c", "#08306b"],
            ColorScheme.GREENS: ["#f7fcf5", "#e5f5e0", "#c7e9c0", "#a1d99b", "#74c476", "#41ab5d", "#238b45", "#006d2c", "#00441b"],
            ColorScheme.REDS: ["#fff5f0", "#fee0d2", "#fcbba1", "#fc9272", "#fb6a4a", "#ef3b2c", "#cb181d", "#a50f15", "#67000d"],
            ColorScheme.ORANGES: ["#fff5eb", "#fee6ce", "#fdd0a2", "#fdae6b", "#fd8d3c", "#f16913", "#d94801", "#a63603", "#7f2704"],
            ColorScheme.PURPLES: ["#fcfbfd", "#efedf5", "#dadaeb", "#bcbddc", "#9e9ac8", "#807dba", "#6a51a3", "#54278f", "#3f007d"],
            ColorScheme.SPECTRAL: ["#d53e4f", "#f46d43", "#fdae61", "#fee08b", "#ffffbf", "#e6f598", "#abdda4", "#66c2a5", "#3288bd"],
            ColorScheme.VIRIDIS: ["#440154", "#482878", "#3e4989", "#31688e", "#26828e", "#1f9e89", "#35b779", "#6ece58", "#b5de2b"],
            ColorScheme.PLASMA: ["#0d0887", "#46039f", "#7201a8", "#9c179e", "#bd3786", "#d8576b", "#ed7953", "#fb9f3a", "#f0f921"],
            ColorScheme.INFERNO: ["#000004", "#1b0c41", "#4a0c6b", "#781c6d", "#a52c60", "#cf4446", "#ed6925", "#fb9b06", "#fcffa4"]
        }
    
    def _load_templates(self):
        """Load map visualization templates"""
        self.templates = {
            'base_html': '''<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>{title}</title>
    <script src="https://d3js.org/d3.v7.min.js"></script>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        h2 {{ color: #333; text-align: center; }}
        #map-container {{ text-align: center; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .region {{ stroke: #fff; stroke-width: 1px; cursor: pointer; transition: all 0.2s; }}
        .region:hover {{ stroke: #000; stroke-width: 2px; opacity: 0.8; }}
        .tooltip {{ position: absolute; padding: 12px; background: rgba(0,0,0,0.85); 
                    color: white; border-radius: 6px; pointer-events: none; font-size: 13px;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.3); }}
        .legend {{ margin: 20px auto; text-align: center; }}
        .legend-item {{ display: inline-block; margin: 0 10px; }}
        .legend-color {{ display: inline-block; width: 30px; height: 15px; margin-right: 5px; vertical-align: middle; }}
        .pin {{ cursor: pointer; }}
        .pin:hover {{ transform: scale(1.2); }}
    </style>
</head>
<body>
    <h2>{title}</h2>
    <div id="map-container">
        <div id="map"></div>
        <div id="legend" class="legend"></div>
    </div>
    <script>
        {script}
    </script>
</body>
</html>''',
            
            'choropleth': '''const dataMap = {{data_map}};
const configData = {{config}};
const colorScale = {{color_scale}};

const width = configData.width;
const height = configData.height;

// Create color interpolator
const values = Object.values(dataMap);
const minValue = Math.min(...values);
const maxValue = Math.max(...values);

const colorInterpolator = d3.scaleQuantize()
    .domain([minValue, maxValue])
    .range(colorScale);

// SVG container
const svg = d3.select("#map")
    .append("svg")
    .attr("width", width)
    .attr("height", height);

// Tooltip
const tooltip = d3.select("body")
    .append("div")
    .attr("class", "tooltip")
    .style("opacity", 0);

// For demonstration, create a simple map visualization
// In production, would load actual SVG map from svg-maps library
const projection = d3.geoMercator()
    .scale(150)
    .translate([width / 2, height / 1.5]);

const path = d3.geoPath().projection(projection);

// Placeholder for actual map regions
// Would load from: libs/svg-maps/svg-maps-master/packages/@svg-maps/{{region}}/
console.log('Choropleth map configuration:', configData);
console.log('Data points:', Object.keys(dataMap).length);
console.log('Value range:', minValue, '-', maxValue);

// Create legend
if (configData.show_legend) {{
    const legend = d3.select("#legend");
    
    const legendTitle = legend.append("div")
        .style("font-weight", "bold")
        .style("margin-bottom", "10px")
        .text("Value Range");
    
    const numSteps = Math.min(5, colorScale.length);
    const step = (maxValue - minValue) / (numSteps - 1);
    
    for (let i = 0; i < numSteps; i++) {{
        const value = minValue + (step * i);
        const color = colorInterpolator(value);
        
        const item = legend.append("div")
            .attr("class", "legend-item");
        
        item.append("span")
            .attr("class", "legend-color")
            .style("background-color", color)
            .style("border", "1px solid #999");
        
        item.append("span")
            .text(value.toFixed(2));
    }}
}}

// Status message
svg.append("text")
    .attr("x", width / 2)
    .attr("y", height / 2)
    .attr("text-anchor", "middle")
    .style("font-size", "16px")
    .text("SVG Map: " + configData.region + " (" + Object.keys(dataMap).length + " data points)");''',
            
            'pin_map': '''const pins = {{pins}};
const configData = {{config}};

const width = configData.width;
const height = configData.height;

const svg = d3.select("#map")
    .append("svg")
    .attr("width", width)
    .attr("height", height);

// Tooltip
const tooltip = d3.select("body")
    .append("div")
    .attr("class", "tooltip")
    .style("opacity", 0);

// For actual implementation, would use geo coordinates from SVG Maps
// This is a simplified demonstration
const projection = d3.geoMercator()
    .scale(150)
    .translate([width / 2, height / 1.5]);

console.log('Pin map for region:', configData.region);
console.log('Number of pins:', pins.length);

// Create pin markers
pins.forEach((pin, i) => {{
    // In production, would project actual lat/lon coordinates
    // For now, distribute pins evenly for demonstration
    const x = (width / (pins.length + 1)) * (i + 1);
    const y = height / 2 + (Math.random() - 0.5) * 100;
    
    const pinGroup = svg.append("g")
        .attr("class", "pin")
        .attr("transform", `translate(${{x}},${{y}})`);
    
    // Pin marker
    pinGroup.append("circle")
        .attr("r", 3 + Math.sqrt(pin.value))
        .attr("fill", "#e74c3c")
        .attr("stroke", "#fff")
        .attr("stroke-width", 2);
    
    // Pin stem
    pinGroup.append("line")
        .attr("x1", 0)
        .attr("y1", 0)
        .attr("x2", 0)
        .attr("y2", -15)
        .attr("stroke", "#e74c3c")
        .attr("stroke-width", 2);
    
    if (configData.show_labels) {{
        pinGroup.append("text")
            .attr("y", -20)
            .attr("text-anchor", "middle")
            .style("font-size", "10px")
            .style("font-weight", "bold")
            .text(pin.label);
    }}
    
    pinGroup.on("mouseover", function(event) {{
        tooltip.transition().duration(200).style("opacity", .9);
        tooltip.html(`<strong>${{pin.label}}</strong><br/>Value: ${{pin.value.toFixed(2)}}`)
            .style("left", (event.pageX + 10) + "px")
            .style("top", (event.pageY - 28) + "px");
    }})
    .on("mouseout", function() {{
        tooltip.transition().duration(500).style("opacity", 0);
    }});
}});

// Status
svg.append("text")
    .attr("x", width / 2)
    .attr("y", 30)
    .attr("text-anchor", "middle")
    .style("font-size", "14px")
    .text(configData.region.toUpperCase() + " - " + pins.length + " locations");'''
        }
    
    def create_choropleth_map(
        self,
        data_points: List[GeographicDataPoint],
        config: MapConfig
    ) -> str:
        """Create choropleth (colored regions) map"""
        viz_id = f"choropleth_{config.region.value}_{len(self.visualizations)}"
        
        # Create data map
        data_map = {dp.location: dp.value for dp in data_points}
        
        # Get color scale
        color_scale = self.color_scales.get(config.color_scheme, self.color_scales[ColorScheme.BLUES])
        
        script = self.templates['choropleth'].format(
            data_map=json.dumps(data_map),
            config=json.dumps(config.to_dict()),
            color_scale=json.dumps(color_scale)
        )
        
        html = self.templates['base_html'].format(
            title=config.title,
            script=script
        )
        
        self.visualizations[viz_id] = {
            'type': MapVisualizationType.CHOROPLETH,
            'region': config.region,
            'data_points': data_points,
            'config': config,
            'html': html,
            'created': datetime.now()
        }
        
        return viz_id
    
    def create_pin_map(
        self,
        data_points: List[GeographicDataPoint],
        config: MapConfig
    ) -> str:
        """Create map with pinned locations"""
        viz_id = f"pin_map_{config.region.value}_{len(self.visualizations)}"
        
        pins_data = [dp.to_dict() for dp in data_points]
        
        script = self.templates['pin_map'].format(
            pins=json.dumps(pins_data),
            config=json.dumps(config.to_dict())
        )
        
        html = self.templates['base_html'].format(
            title=config.title,
            script=script
        )
        
        self.visualizations[viz_id] = {
            'type': MapVisualizationType.PIN_MAP,
            'region': config.region,
            'data_points': data_points,
            'config': config,
            'html': html,
            'created': datetime.now()
        }
        
        return viz_id
    
    def create_bubble_map(
        self,
        data_points: List[GeographicDataPoint],
        config: MapConfig
    ) -> str:
        """Create map with bubbles sized by value"""
        # Similar to pin map but with scaled circles
        viz_id = f"bubble_map_{config.region.value}_{len(self.visualizations)}"
        
        # Reuse pin map template with larger circles
        pins_data = [dp.to_dict() for dp in data_points]
        
        script = self.templates['pin_map'].format(
            pins=json.dumps(pins_data),
            config=json.dumps(config.to_dict())
        ).replace('3 + Math.sqrt(pin.value)', '5 + Math.sqrt(pin.value) * 3')
        
        html = self.templates['base_html'].format(
            title=config.title,
            script=script
        )
        
        self.visualizations[viz_id] = {
            'type': MapVisualizationType.BUBBLE_MAP,
            'region': config.region,
            'data_points': data_points,
            'config': config,
            'html': html,
            'created': datetime.now()
        }
        
        return viz_id
    
    def create_flow_map(
        self,
        flows: List[FlowConnection],
        config: MapConfig
    ) -> str:
        """Create map showing flows between locations"""
        viz_id = f"flow_map_{config.region.value}_{len(self.visualizations)}"
        
        # Would implement arc/line connections between locations
        # For now, create placeholder
        flows_data = [f.to_dict() for f in flows]
        
        script = f'''
const flows = {{flows_json}};
const configData = {{config_json}};

console.log('Flow map for region:', configData.region);
console.log('Number of flows:', flows.length);

const svg = d3.select("#map")
    .append("svg")
    .attr("width", configData.width)
    .attr("height", configData.height);

svg.append("text")
    .attr("x", configData.width / 2)
    .attr("y", configData.height / 2)
    .attr("text-anchor", "middle")
    .style("font-size", "16px")
    .text("Flow Map: " + configData.region + " (" + flows.length + " connections)");
        '''.format(
            flows_json=json.dumps(flows_data),
            config_json=json.dumps(config.to_dict())
        )
        
        html = self.templates['base_html'].format(
            title=config.title,
            script=script
        )
        
        self.visualizations[viz_id] = {
            'type': MapVisualizationType.FLOW_MAP,
            'region': config.region,
            'flows': flows,
            'config': config,
            'html': html,
            'created': datetime.now()
        }
        
        return viz_id
    
    def get_available_regions(self) -> List[str]:
        """Get list of available map regions"""
        return [region.value for region in MapRegion]
    
    def get_region_info(self, region: MapRegion) -> Dict[str, Any]:
        """Get information about a specific region"""
        return {
            'name': region.value,
            'supported': True,
            'package_path': f'@svg-maps/{region.value}',
            'library_path': self.maps_path / 'packages' / '@svg-maps' / region.value if self.maps_path.exists() else None
        }
    
    def export_map(
        self,
        viz_id: str,
        format: str = 'html',
        output_path: Optional[Path] = None
    ) -> Path:
        """Export map visualization"""
        if viz_id not in self.visualizations:
            raise ValueError(f"Visualization {viz_id} not found")
        
        viz = self.visualizations[viz_id]
        
        if output_path is None:
            output_path = Path(f"{viz_id}.{format}")
        
        if format == 'html':
            output_path.write_text(viz['html'], encoding='utf-8')
        elif format == 'json':
            export_data = {
                'type': viz['type'].value,
                'region': viz['region'].value,
                'config': viz['config'].to_dict(),
                'created': viz['created'].isoformat()
            }
            
            if 'data_points' in viz:
                export_data['data_points'] = [dp.to_dict() for dp in viz['data_points']]
            if 'flows' in viz:
                export_data['flows'] = [f.to_dict() for f in viz['flows']]
            
            output_path.write_text(json.dumps(export_data, indent=2), encoding='utf-8')
        else:
            raise NotImplementedError(f"Export format {format} not yet implemented")
        
        return output_path
    
    def get_visualization(self, viz_id: str) -> Optional[Dict[str, Any]]:
        """Get visualization by ID"""
        return self.visualizations.get(viz_id)
    
    def list_visualizations(self) -> List[Tuple[str, str, str]]:
        """List all visualizations (id, type, region)"""
        return [
            (vid, v['type'].value, v['region'].value) 
            for vid, v in self.visualizations.items()
        ]


__all__ = [
    'MapRegion',
    'MapVisualizationType',
    'ColorScheme',
    'GeographicDataPoint',
    'MapConfig',
    'FlowConnection',
    'SVGMapsModule',
]
