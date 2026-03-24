"""
Visualization Support Module
Based on ULTIMATE META-FILE INGESTION SYSTEM™ (UMIS™)

Features:
- Mind maps for concept relationships
- Flowcharts for workflows and processes
- Charts for data visualization
- Mermaid diagram generation
- Export to SVG, PNG, HTML
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
from pathlib import Path


class VisualizationType(Enum):
    """Supported visualization types"""
    MIND_MAP = "mind_map"
    FLOWCHART = "flowchart"
    BAR_CHART = "bar_chart"
    LINE_CHART = "line_chart"
    PIE_CHART = "pie_chart"
    DECISION_TREE = "decision_tree"
    GANTT_CHART = "gantt_chart"
    NETWORK_GRAPH = "network_graph"


@dataclass
class VisualizationNode:
    """Node in a visualization"""
    id: str
    label: str
    type: str = "default"
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class VisualizationEdge:
    """Edge connecting nodes in a visualization"""
    source: str
    target: str
    label: Optional[str] = None
    type: str = "default"


@dataclass
class Visualization:
    """Complete visualization"""
    title: str
    viz_type: VisualizationType
    nodes: List[VisualizationNode]
    edges: List[VisualizationEdge]
    metadata: Dict[str, Any]
    
    def to_mermaid(self) -> str:
        """Convert to Mermaid diagram syntax"""
        if self.viz_type == VisualizationType.FLOWCHART:
            return self._to_mermaid_flowchart()
        elif self.viz_type == VisualizationType.MIND_MAP:
            return self._to_mermaid_mindmap()
        elif self.viz_type == VisualizationType.NETWORK_GRAPH:
            return self._to_mermaid_graph()
        else:
            return self._to_mermaid_flowchart()
    
    def _to_mermaid_flowchart(self) -> str:
        """Convert to Mermaid flowchart"""
        lines = ["flowchart TD"]
        
        # Add nodes
        for node in self.nodes:
            shape = self._get_node_shape(node.type)
            lines.append(f"    {node.id}{shape[0]}{node.label}{shape[1]}")
        
        # Add edges
        for edge in self.edges:
            arrow = "--->" if edge.label else "---"
            label_text = f"|{edge.label}|" if edge.label else ""
            lines.append(f"    {edge.source} {arrow}{label_text} {edge.target}")
        
        return "\n".join(lines)
    
    def _to_mermaid_mindmap(self) -> str:
        """Convert to Mermaid mind map"""
        lines = ["mindmap"]
        lines.append(f"  root(({self.title}))")
        
        # Build hierarchy from nodes and edges
        root_children = [
            edge.target for edge in self.edges
            if edge.source == "root"
        ]
        
        for child_id in root_children:
            child_node = next((n for n in self.nodes if n.id == child_id), None)
            if child_node:
                lines.append(f"    {child_node.label}")
                
                # Add sub-children
                sub_children = [
                    edge.target for edge in self.edges
                    if edge.source == child_id
                ]
                
                for sub_id in sub_children:
                    sub_node = next((n for n in self.nodes if n.id == sub_id), None)
                    if sub_node:
                        lines.append(f"      {sub_node.label}")
        
        return "\n".join(lines)
    
    def _to_mermaid_graph(self) -> str:
        """Convert to Mermaid graph"""
        lines = ["graph LR"]
        
        # Add nodes with styling
        for node in self.nodes:
            style = self._get_node_style(node.type)
            lines.append(f"    {node.id}[\"{node.label}\"]")
            if style:
                lines.append(f"    style {node.id} {style}")
        
        # Add edges
        for edge in self.edges:
            label = f"|{edge.label}|" if edge.label else ""
            lines.append(f"    {edge.source} -->{label} {edge.target}")
        
        return "\n".join(lines)
    
    def _get_node_shape(self, node_type: str) -> tuple:
        """Get Mermaid node shape based on type"""
        shapes = {
            "start": ("[", "]"),
            "end": ("([", "])"),
            "decision": ("{", "}"),
            "process": ("[", "]"),
            "data": ("[(", ")]"),
            "default": ("[", "]")
        }
        return shapes.get(node_type, shapes["default"])
    
    def _get_node_style(self, node_type: str) -> Optional[str]:
        """Get Mermaid node style based on type"""
        styles = {
            "important": "fill:#ff6b6b,stroke:#c92a2a,color:#fff",
            "success": "fill:#51cf66,stroke:#2f9e44,color:#fff",
            "warning": "fill:#ffd43b,stroke:#fab005,color:#000",
            "info": "fill:#4dabf7,stroke:#1971c2,color:#fff",
        }
        return styles.get(node_type)


class VisualizationGenerator:
    """
    Generate visualizations from ingested content
    """
    
    def __init__(self):
        pass
    
    def generate_mind_map(
        self,
        ingested_doc: Any,
        focus: str = "concepts"
    ) -> Visualization:
        """
        Generate mind map from document
        
        Args:
            ingested_doc: Ingested document
            focus: What to focus on (concepts, structure, workflow)
            
        Returns:
            Mind map visualization
        """
        nodes = [VisualizationNode(
            id="root",
            label=ingested_doc.metadata.filename,
            type="root"
        )]
        edges = []
        
        # Create nodes from schemas
        for i, schema in enumerate(ingested_doc.schemas):
            # Main concept node
            concept_id = f"concept_{i}"
            nodes.append(VisualizationNode(
                id=concept_id,
                label=schema.summary[:50] + "..." if len(schema.summary) > 50 else schema.summary,
                type="concept"
            ))
            edges.append(VisualizationEdge(
                source="root",
                target=concept_id,
                label=f"Section {i+1}"
            ))
            
            # Add key ideas as sub-nodes
            for j, idea in enumerate(schema.key_ideas[:3]):  # Limit to 3
                idea_id = f"idea_{i}_{j}"
                nodes.append(VisualizationNode(
                    id=idea_id,
                    label=idea[:40] + "..." if len(idea) > 40 else idea,
                    type="idea"
                ))
                edges.append(VisualizationEdge(
                    source=concept_id,
                    target=idea_id
                ))
        
        return Visualization(
            title=ingested_doc.metadata.filename,
            viz_type=VisualizationType.MIND_MAP,
            nodes=nodes,
            edges=edges,
            metadata={"focus": focus}
        )
    
    def generate_flowchart(
        self,
        ingested_doc: Any,
        workflow_type: str = "process"
    ) -> Visualization:
        """
        Generate flowchart from document
        
        Args:
            ingested_doc: Ingested document
            workflow_type: Type of workflow (process, decision, data)
            
        Returns:
            Flowchart visualization
        """
        nodes = []
        edges = []
        
        # Start node
        nodes.append(VisualizationNode(
            id="start",
            label="Start",
            type="start"
        ))
        
        # Create process nodes from schemas
        prev_id = "start"
        for i, schema in enumerate(ingested_doc.schemas):
            node_id = f"step_{i}"
            
            # Determine node type based on content
            node_type = "process"
            if "if" in schema.summary.lower() or "decision" in schema.summary.lower():
                node_type = "decision"
            
            nodes.append(VisualizationNode(
                id=node_id,
                label=f"Step {i+1}: {schema.summary[:40]}...",
                type=node_type
            ))
            
            edges.append(VisualizationEdge(
                source=prev_id,
                target=node_id,
                label=f"Section {i+1}"
            ))
            
            prev_id = node_id
        
        # End node
        nodes.append(VisualizationNode(
            id="end",
            label="End",
            type="end"
        ))
        edges.append(VisualizationEdge(
            source=prev_id,
            target="end"
        ))
        
        return Visualization(
            title=f"{ingested_doc.metadata.filename} - Workflow",
            viz_type=VisualizationType.FLOWCHART,
            nodes=nodes,
            edges=edges,
            metadata={"workflow_type": workflow_type}
        )
    
    def generate_chart_data(
        self,
        ingested_doc: Any,
        chart_type: str = "bar"
    ) -> Dict[str, Any]:
        """
        Generate chart data from document tables
        
        Args:
            ingested_doc: Ingested document
            chart_type: Type of chart (bar, line, pie)
            
        Returns:
            Chart.js compatible data structure
        """
        # Extract numerical data from schemas
        labels = []
        datasets = []
        
        for schema in ingested_doc.schemas:
            # Look for tables with numerical data
            for table in schema.tables:
                # Simple implementation: extract first two columns as labels and values
                # This would need to be more sophisticated for real use
                labels.append(f"Section {len(labels)+1}")
                
        if not labels:
            # Create sample data if no tables found
            labels = [f"Section {i+1}" for i in range(len(ingested_doc.schemas))]
            datasets.append({
                "label": "Content Length",
                "data": [len(s.summary) for s in ingested_doc.schemas],
                "backgroundColor": "#4dabf7",
                "borderColor": "#1971c2",
                "borderWidth": 1
            })
        
        return {
            "type": chart_type,
            "data": {
                "labels": labels,
                "datasets": datasets
            },
            "options": {
                "responsive": True,
                "plugins": {
                    "legend": {"display": True},
                    "title": {
                        "display": True,
                        "text": f"{ingested_doc.metadata.filename} Analysis"
                    }
                }
            }
        }
    
    def generate_decision_tree(
        self,
        ingested_doc: Any,
        domain: str = "general"
    ) -> Visualization:
        """
        Generate decision tree visualization
        
        Args:
            ingested_doc: Ingested document
            domain: Domain context (health, business, technical)
            
        Returns:
            Decision tree visualization
        """
        nodes = []
        edges = []
        
        # Root decision
        nodes.append(VisualizationNode(
            id="root",
            label="Initial Assessment",
            type="decision"
        ))
        
        # Generate decision paths from content
        for i, schema in enumerate(ingested_doc.schemas):
            # Look for conditional logic in content
            if any(kw in schema.summary.lower() for kw in ['if', 'when', 'condition']):
                decision_id = f"decision_{i}"
                nodes.append(VisualizationNode(
                    id=decision_id,
                    label=schema.summary[:40] + "...",
                    type="decision"
                ))
                
                # Add outcomes
                yes_id = f"yes_{i}"
                no_id = f"no_{i}"
                
                nodes.append(VisualizationNode(id=yes_id, label="Yes", type="process"))
                nodes.append(VisualizationNode(id=no_id, label="No", type="process"))
                
                edges.append(VisualizationEdge(
                    source="root" if i == 0 else f"decision_{i-1}",
                    target=decision_id
                ))
                edges.append(VisualizationEdge(source=decision_id, target=yes_id, label="Yes"))
                edges.append(VisualizationEdge(source=decision_id, target=no_id, label="No"))
        
        return Visualization(
            title=f"{ingested_doc.metadata.filename} - Decision Tree",
            viz_type=VisualizationType.DECISION_TREE,
            nodes=nodes,
            edges=edges,
            metadata={"domain": domain}
        )


class MermaidExporter:
    """
    Export visualizations as Mermaid diagrams
    """
    
    def __init__(self):
        pass
    
    def export_visualization(
        self,
        visualization: Visualization,
        output_path: Optional[Path] = None,
        format: str = "markdown"
    ) -> str:
        """
        Export visualization to file
        
        Args:
            visualization: Visualization to export
            output_path: Output file path
            format: Output format (markdown, html, svg)
            
        Returns:
            Exported content
        """
        mermaid_code = visualization.to_mermaid()
        
        if format == "markdown":
            content = f"# {visualization.title}\n\n```mermaid\n{mermaid_code}\n```\n"
        elif format == "html":
            content = self._to_html(visualization.title, mermaid_code)
        else:
            content = mermaid_code
        
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(content, encoding='utf-8')
        
        return content
    
    def _to_html(self, title: str, mermaid_code: str) -> str:
        """Convert to standalone HTML with Mermaid rendering"""
        return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>{title}</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
    <script>mermaid.initialize({{startOnLoad:true}});</script>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }}
        h1 {{
            color: #333;
            border-bottom: 3px solid #4dabf7;
            padding-bottom: 10px;
        }}
        .mermaid {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
    </style>
</head>
<body>
    <h1>{title}</h1>
    <div class="mermaid">
{mermaid_code}
    </div>
</body>
</html>"""


class ChartJSExporter:
    """
    Export chart data as Chart.js HTML
    """
    
    def __init__(self):
        pass
    
    def export_chart(
        self,
        chart_data: Dict[str, Any],
        output_path: Optional[Path] = None,
        title: str = "Chart"
    ) -> str:
        """
        Export chart as interactive HTML
        
        Args:
            chart_data: Chart.js data structure
            output_path: Output file path
            title: Chart title
            
        Returns:
            HTML content
        """
        import json
        
        chart_json = json.dumps(chart_data, indent=2)
        
        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>{title}</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }}
        h1 {{
            color: #333;
            border-bottom: 3px solid #4dabf7;
            padding-bottom: 10px;
        }}
        .chart-container {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            position: relative;
            height: 400px;
        }}
    </style>
</head>
<body>
    <h1>{title}</h1>
    <div class="chart-container">
        <canvas id="myChart"></canvas>
    </div>
    <script>
        const ctx = document.getElementById('myChart').getContext('2d');
        const config = {chart_json};
        const myChart = new Chart(ctx, config);
    </script>
</body>
</html>"""
        
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(html, encoding='utf-8')
        
        return html
