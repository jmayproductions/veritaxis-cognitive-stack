"""
Module 133: D3.js Data Visualization
D3.js integration for the Veritaxis LLM framework
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple, Union
from enum import Enum
from pathlib import Path
import json


# ============================================================================
# Enums and Data Classes
# ============================================================================

class VisualizationType(Enum):
    """Types of visualizations"""
    BAR_CHART = "bar_chart"
    LINE_CHART = "line_chart"
    PIE_CHART = "pie_chart"
    SCATTER_PLOT = "scatter_plot"
    HEATMAP = "heatmap"
    NETWORK_GRAPH = "network_graph"
    TREE_DIAGRAM = "tree_diagram"
    TIMELINE = "timeline"
    GEOGRAPHIC_MAP = "geographic_map"
    CHOROPLETH_MAP = "choropleth_map"
    SANKEY_DIAGRAM = "sankey_diagram"
    FORCE_DIRECTED_GRAPH = "force_directed_graph"
    HIERARCHICAL_EDGE_BUNDLING = "hierarchical_edge_bundling"
    SUNBURST = "sunburst"
    TREEMAP = "treemap"
    BUBBLE_CHART = "bubble_chart"
    RADAR_CHART = "radar_chart"
    CALENDAR_HEATMAP = "calendar_heatmap"


class ChartTheme(Enum):
    """Visual themes"""
    LIGHT = "light"
    DARK = "dark"
    COLORFUL = "colorful"
    MONOCHROME = "monochrome"
    PROFESSIONAL = "professional"
    SCIENTIFIC = "scientific"


class ExportFormat(Enum):
    """Export formats"""
    SVG = "svg"
    PNG = "png"
    PDF = "pdf"
    HTML = "html"
    JSON = "json"


@dataclass
class VisualizationConfig:
    """Configuration for visualization"""
    title: str
    width: int = 800
    height: int = 600
    theme: ChartTheme = ChartTheme.LIGHT
    interactive: bool = True
    animated: bool = False
    show_legend: bool = True
    show_grid: bool = True
    color_scheme: List[str] = field(default_factory=lambda: [
        "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd",
        "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf"
    ])
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'title': self.title,
            'width': self.width,
            'height': self.height,
            'theme': self.theme.value,
            'interactive': self.interactive,
            'animated': self.animated,
            'show_legend': self.show_legend,
            'show_grid': self.show_grid,
            'color_scheme': self.color_scheme
        }


@dataclass
class ChartData:
    """Data for chart visualization"""
    labels: List[str]
    datasets: List[Dict[str, Any]]
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'labels': self.labels,
            'datasets': self.datasets,
            'metadata': self.metadata
        }


@dataclass
class GraphNode:
    """Node in network/graph visualization"""
    id: str
    label: str
    value: float = 1.0
    group: str = "default"
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'label': self.label,
            'value': self.value,
            'group': self.group,
            'metadata': self.metadata
        }


@dataclass
class GraphEdge:
    """Edge in network/graph visualization"""
    source: str
    target: str
    weight: float = 1.0
    label: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'source': self.source,
            'target': self.target,
            'weight': self.weight,
            'label': self.label,
            'metadata': self.metadata
        }


@dataclass
class TimelineEvent:
    """Event for timeline visualization"""
    timestamp: datetime
    title: str
    description: str = ""
    category: str = "default"
    importance: int = 1  # 1-5
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'timestamp': self.timestamp.isoformat(),
            'title': self.title,
            'description': self.description,
            'category': self.category,
            'importance': self.importance,
            'metadata': self.metadata
        }


# ============================================================================
# Module 133: D3 Visualization Module
# ============================================================================

class D3VisualizationModule:
    """
    Module 133: D3.js Data Visualization
    
    Comprehensive data visualization using D3.js for:
    - Statistical charts (bar, line, pie, scatter)
    - Network graphs and hierarchies
    - Timelines and temporal data
    - Interactive dashboards
    - Custom visualizations
    
    Integrates with D3.js v7+ library for web-based interactive graphics.
    """
    
    def __init__(self, d3_path: Optional[Path] = None):
        self.d3_path = d3_path or Path(__file__).parent.parent.parent / "libs" / "d3" / "d3-main"
        self.visualizations: Dict[str, Dict[str, Any]] = {}
        self.templates: Dict[str, str] = {}
        self._load_templates()
    
    def _load_templates(self):
        """Load D3 visualization templates"""
        self.templates = {
            'base_html': '''<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>{title}</title>
    <script src="https://d3js.org/d3.v7.min.js"></script>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        h2 {{ color: #333; }}
        .chart {{ margin: 20px; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .tooltip {{ position: absolute; padding: 10px; background: rgba(0,0,0,0.8); 
                    color: white; border-radius: 4px; pointer-events: none; font-size: 12px; }}
        .axis {{ font-size: 11px; }}
        .grid line {{ stroke: lightgrey; stroke-opacity: 0.7; shape-rendering: crispEdges; }}
        .grid path {{ stroke-width: 0; }}
    </style>
</head>
<body>
    <h2>{title}</h2>
    <div id="visualization" class="chart"></div>
    <script>
        {script}
    </script>
</body>
</html>''',
            
            'bar_chart': '''const data = {data};
const config = {config};

const margin = {{top: 40, right: 30, bottom: 60, left: 60}};
const width = config.width - margin.left - margin.right;
const height = config.height - margin.top - margin.bottom;

const svg = d3.select("#visualization")
    .append("svg")
    .attr("width", config.width)
    .attr("height", config.height)
    .append("g")
    .attr("transform", `translate(${{margin.left}},${{margin.top}})`);

const x = d3.scaleBand()
    .range([0, width])
    .domain(data.labels)
    .padding(0.2);

const y = d3.scaleLinear()
    .range([height, 0])
    .domain([0, d3.max(data.datasets[0].data) * 1.1]);

// Grid lines
if (config.show_grid) {{
    svg.append("g")
        .attr("class", "grid")
        .call(d3.axisLeft(y).tickSize(-width).tickFormat(""));
}}

// Bars
const tooltip = d3.select("body").append("div").attr("class", "tooltip").style("opacity", 0);

svg.selectAll(".bar")
    .data(data.datasets[0].data)
    .enter().append("rect")
    .attr("class", "bar")
    .attr("x", (d, i) => x(data.labels[i]))
    .attr("width", x.bandwidth())
    .attr("y", d => y(d))
    .attr("height", d => height - y(d))
    .attr("fill", config.color_scheme[0])
    .on("mouseover", function(event, d) {{
        tooltip.transition().duration(200).style("opacity", .9);
        tooltip.html(`Value: ${{d}}`)
            .style("left", (event.pageX + 10) + "px")
            .style("top", (event.pageY - 28) + "px");
        d3.select(this).attr("opacity", 0.7);
    }})
    .on("mouseout", function(d) {{
        tooltip.transition().duration(500).style("opacity", 0);
        d3.select(this).attr("opacity", 1);
    }});

// Axes
svg.append("g")
    .attr("class", "axis")
    .attr("transform", `translate(0,${{height}})`)
    .call(d3.axisBottom(x))
    .selectAll("text")
    .attr("transform", "rotate(-45)")
    .style("text-anchor", "end");

svg.append("g")
    .attr("class", "axis")
    .call(d3.axisLeft(y));

// Title
svg.append("text")
    .attr("x", width / 2)
    .attr("y", -10)
    .attr("text-anchor", "middle")
    .style("font-size", "16px")
    .style("font-weight", "bold")
    .text(config.title);''',
            
            'line_chart': '''const data = {data};
const config = {config};

const margin = {{top: 40, right: 30, bottom: 60, left: 60}};
const width = config.width - margin.left - margin.right;
const height = config.height - margin.top - margin.bottom;

const svg = d3.select("#visualization")
    .append("svg")
    .attr("width", config.width)
    .attr("height", config.height)
    .append("g")
    .attr("transform", `translate(${{margin.left}},${{margin.top}})`);

const x = d3.scalePoint()
    .range([0, width])
    .domain(data.labels);

const allValues = data.datasets.flatMap(ds => ds.data);
const y = d3.scaleLinear()
    .range([height, 0])
    .domain([d3.min(allValues) * 0.9, d3.max(allValues) * 1.1]);

// Grid
if (config.show_grid) {{
    svg.append("g")
        .attr("class", "grid")
        .call(d3.axisLeft(y).tickSize(-width).tickFormat(""));
}}

const tooltip = d3.select("body").append("div").attr("class", "tooltip").style("opacity", 0);

// Draw lines for each dataset
data.datasets.forEach((dataset, idx) => {{
    const line = d3.line()
        .x((d, i) => x(data.labels[i]))
        .y(d => y(d))
        .curve(d3.curveMonotoneX);
    
    const path = svg.append("path")
        .datum(dataset.data)
        .attr("fill", "none")
        .attr("stroke", config.color_scheme[idx % config.color_scheme.length])
        .attr("stroke-width", 2.5)
        .attr("d", line);
    
    // Animate line drawing
    if (config.animated) {{
        const totalLength = path.node().getTotalLength();
        path.attr("stroke-dasharray", totalLength + " " + totalLength)
            .attr("stroke-dashoffset", totalLength)
            .transition()
            .duration(2000)
            .ease(d3.easeLinear)
            .attr("stroke-dashoffset", 0);
    }}
    
    // Add points
    svg.selectAll(`.point-${{idx}}`)
        .data(dataset.data)
        .enter().append("circle")
        .attr("class", `point-${{idx}}`)
        .attr("cx", (d, i) => x(data.labels[i]))
        .attr("cy", d => y(d))
        .attr("r", 4)
        .attr("fill", config.color_scheme[idx % config.color_scheme.length])
        .on("mouseover", function(event, d) {{
            tooltip.transition().duration(200).style("opacity", .9);
            tooltip.html(`Value: ${{d}}`)
                .style("left", (event.pageX + 10) + "px")
                .style("top", (event.pageY - 28) + "px");
            d3.select(this).attr("r", 6);
        }})
        .on("mouseout", function(d) {{
            tooltip.transition().duration(500).style("opacity", 0);
            d3.select(this).attr("r", 4);
        }});
}});

// Axes
svg.append("g")
    .attr("class", "axis")
    .attr("transform", `translate(0,${{height}})`)
    .call(d3.axisBottom(x))
    .selectAll("text")
    .attr("transform", "rotate(-45)")
    .style("text-anchor", "end");

svg.append("g")
    .attr("class", "axis")
    .call(d3.axisLeft(y));

svg.append("text")
    .attr("x", width / 2)
    .attr("y", -10)
    .attr("text-anchor", "middle")
    .style("font-size", "16px")
    .style("font-weight", "bold")
    .text(config.title);''',
            
            'network_graph': '''const nodes = {nodes};
const links = {links};
const config = {config};

const width = config.width;
const height = config.height;

const svg = d3.select("#visualization")
    .append("svg")
    .attr("width", width)
    .attr("height", height);

// Color scale for groups
const colorScale = d3.scaleOrdinal()
    .domain([...new Set(nodes.map(n => n.group))])
    .range(config.color_scheme);

// Force simulation
const simulation = d3.forceSimulation(nodes)
    .force("link", d3.forceLink(links).id(d => d.id).distance(100))
    .force("charge", d3.forceManyBody().strength(-200))
    .force("center", d3.forceCenter(width / 2, height / 2))
    .force("collision", d3.forceCollide().radius(d => 5 + d.value * 2));

// Arrow markers
svg.append("defs").selectAll("marker")
    .data(["end"])
    .enter().append("marker")
    .attr("id", "arrow")
    .attr("viewBox", "0 -5 10 10")
    .attr("refX", 20)
    .attr("refY", 0)
    .attr("markerWidth", 6)
    .attr("markerHeight", 6)
    .attr("orient", "auto")
    .append("path")
    .attr("d", "M0,-5L10,0L0,5")
    .attr("fill", "#999");

// Links
const link = svg.append("g")
    .selectAll("line")
    .data(links)
    .enter().append("line")
    .attr("stroke", "#999")
    .attr("stroke-opacity", 0.6)
    .attr("stroke-width", d => Math.sqrt(d.weight) * 2)
    .attr("marker-end", "url(#arrow)");

// Nodes
const node = svg.append("g")
    .selectAll("g")
    .data(nodes)
    .enter().append("g")
    .call(d3.drag()
        .on("start", dragstarted)
        .on("drag", dragged)
        .on("end", dragended));

node.append("circle")
    .attr("r", d => 5 + d.value * 3)
    .attr("fill", d => colorScale(d.group))
    .attr("stroke", "#fff")
    .attr("stroke-width", 2);

node.append("text")
    .text(d => d.label)
    .attr("x", d => 8 + d.value * 3)
    .attr("y", 3)
    .style("font-size", "11px")
    .style("font-weight", "bold");

// Tooltip
const tooltip = d3.select("body").append("div").attr("class", "tooltip").style("opacity", 0);

node.on("mouseover", function(event, d) {{
    tooltip.transition().duration(200).style("opacity", .9);
    tooltip.html(`${{d.label}}<br/>Group: ${{d.group}}<br/>Value: ${{d.value}}`)
        .style("left", (event.pageX + 10) + "px")
        .style("top", (event.pageY - 28) + "px");
}})
.on("mouseout", function(d) {{
    tooltip.transition().duration(500).style("opacity", 0);
}});

// Update positions
simulation.on("tick", () => {{
    link.attr("x1", d => d.source.x)
        .attr("y1", d => d.source.y)
        .attr("x2", d => d.target.x)
        .attr("y2", d => d.target.y);
    
    node.attr("transform", d => `translate(${{d.x}},${{d.y}})`);
}});

function dragstarted(event, d) {{
    if (!event.active) simulation.alphaTarget(0.3).restart();
    d.fx = d.x;
    d.fy = d.y;
}}

function dragged(event, d) {{
    d.fx = event.x;
    d.fy = event.y;
}}

function dragended(event, d) {{
    if (!event.active) simulation.alphaTarget(0);
    d.fx = null;
    d.fy = null;
}}''',
            
            'timeline': '''const events = {events};
const config = {config};

const margin = {{top: 60, right: 40, bottom: 60, left: 40}};
const width = config.width - margin.left - margin.right;
const height = config.height - margin.top - margin.bottom;

const svg = d3.select("#visualization")
    .append("svg")
    .attr("width", config.width)
    .attr("height", config.height)
    .append("g")
    .attr("transform", `translate(${{margin.left}},${{margin.top}})`);

// Parse timestamps
const parseTime = d3.isoParse;
events.forEach(d => d.timestamp = parseTime(d.timestamp));

// Scales
const x = d3.scaleTime()
    .domain(d3.extent(events, d => d.timestamp))
    .range([0, width]);

// Categories for y-positioning
const categories = [...new Set(events.map(e => e.category))];
const y = d3.scalePoint()
    .domain(categories)
    .range([0, height])
    .padding(0.5);

const colorScale = d3.scaleOrdinal()
    .domain(categories)
    .range(config.color_scheme);

// Timeline axis
svg.append("g")
    .attr("transform", `translate(0,${{height/2}})`)
    .call(d3.axisBottom(x));

// Timeline line
svg.append("line")
    .attr("x1", 0)
    .attr("x2", width)
    .attr("y1", height/2)
    .attr("y2", height/2)
    .attr("stroke", "#999")
    .attr("stroke-width", 2);

const tooltip = d3.select("body").append("div").attr("class", "tooltip").style("opacity", 0);

// Events
const eventGroups = svg.selectAll(".event")
    .data(events)
    .enter().append("g")
    .attr("class", "event")
    .attr("transform", d => `translate(${{x(d.timestamp)}},${{height/2}})`);

eventGroups.append("circle")
    .attr("r", d => 4 + d.importance * 2)
    .attr("fill", d => colorScale(d.category))
    .attr("stroke", "#fff")
    .attr("stroke-width", 2)
    .on("mouseover", function(event, d) {{
        tooltip.transition().duration(200).style("opacity", .9);
        tooltip.html(`<strong>${{d.title}}</strong><br/>${{d.description}}<br/>${{d.timestamp.toLocaleDateString()}}`)
            .style("left", (event.pageX + 10) + "px")
            .style("top", (event.pageY - 28) + "px");
        d3.select(this).attr("r", 4 + d.importance * 3);
    }})
    .on("mouseout", function(event, d) {{
        tooltip.transition().duration(500).style("opacity", 0);
        d3.select(this).attr("r", 4 + d.importance * 2);
    }});

// Event labels
eventGroups.append("text")
    .text(d => d.title)
    .attr("text-anchor", "middle")
    .attr("y", (d, i) => i % 2 === 0 ? -20 : 20)
    .style("font-size", "10px");

// Legend
const legend = svg.append("g")
    .attr("transform", `translate(${{width - 150}}, 10)`);

categories.forEach((cat, i) => {{
    const legendRow = legend.append("g")
        .attr("transform", `translate(0, ${{i * 20}})`);
    
    legendRow.append("circle")
        .attr("r", 5)
        .attr("fill", colorScale(cat));
    
    legendRow.append("text")
        .attr("x", 10)
        .attr("y", 5)
        .style("font-size", "11px")
        .text(cat);
}});'''
        }
    
    def create_bar_chart(
        self,
        data: ChartData,
        config: VisualizationConfig
    ) -> str:
        """Create bar chart visualization"""
        viz_id = f"bar_chart_{len(self.visualizations)}"
        
        script = self.templates['bar_chart'].format(
            data=json.dumps(data.to_dict()),
            config=json.dumps(config.to_dict())
        )
        
        html = self.templates['base_html'].format(
            title=config.title,
            script=script
        )
        
        self.visualizations[viz_id] = {
            'type': VisualizationType.BAR_CHART,
            'data': data,
            'config': config,
            'html': html,
            'created': datetime.now()
        }
        
        return viz_id
    
    def create_line_chart(
        self,
        data: ChartData,
        config: VisualizationConfig
    ) -> str:
        """Create line chart visualization"""
        viz_id = f"line_chart_{len(self.visualizations)}"
        
        script = self.templates['line_chart'].format(
            data=json.dumps(data.to_dict()),
            config=json.dumps(config.to_dict())
        )
        
        html = self.templates['base_html'].format(
            title=config.title,
            script=script
        )
        
        self.visualizations[viz_id] = {
            'type': VisualizationType.LINE_CHART,
            'data': data,
            'config': config,
            'html': html,
            'created': datetime.now()
        }
        
        return viz_id
    
    def create_network_graph(
        self,
        nodes: List[GraphNode],
        edges: List[GraphEdge],
        config: VisualizationConfig
    ) -> str:
        """Create interactive network graph visualization"""
        viz_id = f"network_graph_{len(self.visualizations)}"
        
        nodes_data = [n.to_dict() for n in nodes]
        links_data = [e.to_dict() for e in edges]
        
        script = self.templates['network_graph'].format(
            nodes=json.dumps(nodes_data),
            links=json.dumps(links_data),
            config=json.dumps(config.to_dict())
        )
        
        html = self.templates['base_html'].format(
            title=config.title,
            script=script
        )
        
        self.visualizations[viz_id] = {
            'type': VisualizationType.NETWORK_GRAPH,
            'nodes': nodes,
            'edges': edges,
            'config': config,
            'html': html,
            'created': datetime.now()
        }
        
        return viz_id
    
    def create_timeline(
        self,
        events: List[TimelineEvent],
        config: VisualizationConfig
    ) -> str:
        """Create interactive timeline visualization"""
        viz_id = f"timeline_{len(self.visualizations)}"
        
        # Sort events by timestamp
        sorted_events = sorted(events, key=lambda e: e.timestamp)
        events_data = [e.to_dict() for e in sorted_events]
        
        script = self.templates['timeline'].format(
            events=json.dumps(events_data),
            config=json.dumps(config.to_dict())
        )
        
        html = self.templates['base_html'].format(
            title=config.title,
            script=script
        )
        
        self.visualizations[viz_id] = {
            'type': VisualizationType.TIMELINE,
            'events': sorted_events,
            'config': config,
            'html': html,
            'created': datetime.now()
        }
        
        return viz_id
    
    def export_visualization(
        self,
        viz_id: str,
        format: ExportFormat = ExportFormat.HTML,
        output_path: Optional[Path] = None
    ) -> Path:
        """Export visualization to file"""
        if viz_id not in self.visualizations:
            raise ValueError(f"Visualization {viz_id} not found")
        
        viz = self.visualizations[viz_id]
        
        if output_path is None:
            output_path = Path(f"{viz_id}.{format.value}")
        
        if format == ExportFormat.HTML:
            output_path.write_text(viz['html'], encoding='utf-8')
        elif format == ExportFormat.JSON:
            export_data = {
                'type': viz['type'].value,
                'config': viz['config'].to_dict(),
                'created': viz['created'].isoformat()
            }
            
            # Add type-specific data
            if 'data' in viz:
                export_data['data'] = viz['data'].to_dict()
            if 'nodes' in viz:
                export_data['nodes'] = [n.to_dict() for n in viz['nodes']]
            if 'edges' in viz:
                export_data['edges'] = [e.to_dict() for e in viz['edges']]
            if 'events' in viz:
                export_data['events'] = [e.to_dict() for e in viz['events']]
            
            output_path.write_text(json.dumps(export_data, indent=2), encoding='utf-8')
        else:
            raise NotImplementedError(f"Export format {format.value} requires additional libraries (Puppeteer/Playwright)")
        
        return output_path
    
    def get_visualization(self, viz_id: str) -> Optional[Dict[str, Any]]:
        """Get visualization by ID"""
        return self.visualizations.get(viz_id)
    
    def list_visualizations(self) -> List[Tuple[str, str]]:
        """List all visualizations (id, type)"""
        return [(vid, v['type'].value) for vid, v in self.visualizations.items()]
    
    def clear_visualizations(self):
        """Clear all cached visualizations"""
        self.visualizations.clear()


__all__ = [
    'VisualizationType',
    'ChartTheme',
    'ExportFormat',
    'VisualizationConfig',
    'ChartData',
    'GraphNode',
    'GraphEdge',
    'TimelineEvent',
    'D3VisualizationModule',
]
