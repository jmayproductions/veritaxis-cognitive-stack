"""
Explanation Visualization
==========================

Visual representations of explanations.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import uuid


class VisualizationType(Enum):
    """Types of visualizations"""
    DECISION_TREE = "decision_tree"  # Tree diagram
    FEATURE_MAP = "feature_map"  # Feature importance
    SALIENCY_MAP = "saliency_map"  # Important regions
    ATTENTION_MAP = "attention_map"  # Attention weights
    BAR_CHART = "bar_chart"  # Bar chart
    HEATMAP = "heatmap"  # Heatmap
    GRAPH = "graph"  # Network graph


@dataclass
class DecisionTree:
    """Decision tree visualization"""
    tree_id: str
    
    # Tree structure
    root: str  # Root node ID
    nodes: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    edges: List[Tuple[str, str, str]] = field(default_factory=list)  # (from, to, label)
    
    def add_node(
        self,
        node_id: str,
        label: str,
        node_type: str = "decision",
        **kwargs
    ):
        """Add node to tree"""
        self.nodes[node_id] = {
            'label': label,
            'type': node_type,
            **kwargs
        }
    
    def add_edge(self, from_node: str, to_node: str, label: str = ""):
        """Add edge between nodes"""
        self.edges.append((from_node, to_node, label))
    
    def to_mermaid(self) -> str:
        """Convert to Mermaid diagram"""
        lines = ["graph TD"]
        
        # Add nodes
        for node_id, node_data in self.nodes.items():
            label = node_data['label']
            node_type = node_data.get('type', 'decision')
            
            if node_type == 'decision':
                lines.append(f"    {node_id}{{{label}}}")
            elif node_type == 'leaf':
                lines.append(f"    {node_id}[{label}]")
            else:
                lines.append(f"    {node_id}([{label}])")
        
        # Add edges
        for from_node, to_node, label in self.edges:
            if label:
                lines.append(f"    {from_node} -->|{label}| {to_node}")
            else:
                lines.append(f"    {from_node} --> {to_node}")
        
        return "\n".join(lines)
    
    def to_ascii(self) -> str:
        """Convert to ASCII tree"""
        if not self.root or self.root not in self.nodes:
            return "Empty tree"
        
        lines = []
        self._ascii_helper(self.root, "", True, lines)
        return "\n".join(lines)
    
    def _ascii_helper(
        self,
        node_id: str,
        prefix: str,
        is_last: bool,
        lines: List[str]
    ):
        """Helper for ASCII tree generation"""
        node = self.nodes.get(node_id, {})
        label = node.get('label', node_id)
        
        # Add current node
        connector = "└── " if is_last else "├── "
        lines.append(f"{prefix}{connector}{label}")
        
        # Get children
        children = [
            (to_node, edge_label)
            for from_node, to_node, edge_label in self.edges
            if from_node == node_id
        ]
        
        # Add children
        extension = "    " if is_last else "│   "
        for i, (child_id, edge_label) in enumerate(children):
            is_last_child = (i == len(children) - 1)
            
            # Add edge label if present
            if edge_label:
                edge_connector = "└── " if is_last_child else "├── "
                lines.append(f"{prefix}{extension}{edge_connector}[{edge_label}]")
                self._ascii_helper(
                    child_id,
                    prefix + extension + ("    " if is_last_child else "│   "),
                    True,
                    lines
                )
            else:
                self._ascii_helper(
                    child_id,
                    prefix + extension,
                    is_last_child,
                    lines
                )


@dataclass
class FeatureMap:
    """Feature importance map"""
    map_id: str
    
    # Features and their importance
    features: Dict[str, float] = field(default_factory=dict)
    
    # Metadata
    title: str = "Feature Importance"
    
    def add_feature(self, name: str, importance: float):
        """Add feature importance"""
        self.features[name] = importance
    
    def to_bar_chart(self, max_features: int = 10) -> str:
        """
        Convert to ASCII bar chart
        
        Args:
            max_features: Maximum features to show
        """
        if not self.features:
            return "No features to display"
        
        # Sort by importance
        sorted_features = sorted(
            self.features.items(),
            key=lambda x: abs(x[1]),
            reverse=True
        )[:max_features]
        
        # Find max for scaling
        max_importance = max(abs(imp) for _, imp in sorted_features)
        
        # Generate chart
        lines = [self.title, "=" * len(self.title), ""]
        
        max_name_len = max(len(name) for name, _ in sorted_features)
        bar_width = 40
        
        for name, importance in sorted_features:
            # Calculate bar length
            bar_len = int(abs(importance) / max_importance * bar_width)
            
            # Create bar
            if importance >= 0:
                bar = "█" * bar_len
                lines.append(
                    f"{name:<{max_name_len}} | {bar} {importance:.3f}"
                )
            else:
                bar = "█" * bar_len
                lines.append(
                    f"{name:<{max_name_len}} | {bar} {importance:.3f}"
                )
        
        return "\n".join(lines)
    
    def to_heatmap_data(self) -> List[List[float]]:
        """Convert to heatmap data matrix"""
        # Simple 1D to 2D conversion
        features = list(self.features.values())
        
        # Arrange in grid
        import math
        n = len(features)
        cols = int(math.sqrt(n))
        rows = (n + cols - 1) // cols
        
        matrix = []
        for i in range(rows):
            row = []
            for j in range(cols):
                idx = i * cols + j
                if idx < n:
                    row.append(features[idx])
                else:
                    row.append(0.0)
            matrix.append(row)
        
        return matrix


@dataclass
class SaliencyMap:
    """Saliency map highlighting important regions"""
    map_id: str
    
    # Grid of importance scores
    grid: List[List[float]] = field(default_factory=list)
    
    # Dimensions
    height: int = 0
    width: int = 0
    
    def set_grid(self, grid: List[List[float]]):
        """Set saliency grid"""
        self.grid = grid
        self.height = len(grid)
        self.width = len(grid[0]) if grid else 0
    
    def to_ascii(self, levels: int = 5) -> str:
        """Convert to ASCII representation"""
        if not self.grid:
            return "Empty saliency map"
        
        # Characters for different intensity levels
        chars = [' ', '░', '▒', '▓', '█']
        
        # Normalize to 0-1
        all_values = [val for row in self.grid for val in row]
        max_val = max(all_values) if all_values else 1.0
        min_val = min(all_values) if all_values else 0.0
        value_range = max_val - min_val if max_val != min_val else 1.0
        
        # Generate ASCII
        lines = []
        for row in self.grid:
            line = ""
            for val in row:
                # Normalize
                normalized = (val - min_val) / value_range
                # Map to character
                idx = int(normalized * (levels - 1))
                idx = max(0, min(idx, levels - 1))
                line += chars[idx]
            lines.append(line)
        
        return "\n".join(lines)
    
    def get_important_regions(
        self,
        threshold: float = 0.5
    ) -> List[Tuple[int, int]]:
        """Get coordinates of important regions"""
        if not self.grid:
            return []
        
        # Normalize
        all_values = [val for row in self.grid for val in row]
        max_val = max(all_values) if all_values else 1.0
        min_val = min(all_values) if all_values else 0.0
        value_range = max_val - min_val if max_val != min_val else 1.0
        
        # Find regions above threshold
        regions = []
        for i, row in enumerate(self.grid):
            for j, val in enumerate(row):
                normalized = (val - min_val) / value_range
                if normalized >= threshold:
                    regions.append((i, j))
        
        return regions


@dataclass
class AttentionVisualization:
    """Attention weight visualization"""
    viz_id: str
    
    # Attention weights between tokens
    attention_weights: Dict[Tuple[str, str], float] = field(default_factory=dict)
    
    # Tokens
    source_tokens: List[str] = field(default_factory=list)
    target_tokens: List[str] = field(default_factory=list)
    
    def set_weights(
        self,
        source_tokens: List[str],
        target_tokens: List[str],
        weights: List[List[float]]
    ):
        """Set attention weights"""
        self.source_tokens = source_tokens
        self.target_tokens = target_tokens
        
        for i, src in enumerate(source_tokens):
            for j, tgt in enumerate(target_tokens):
                if i < len(weights) and j < len(weights[i]):
                    self.attention_weights[(src, tgt)] = weights[i][j]
    
    def to_heatmap(self) -> str:
        """Convert to ASCII heatmap"""
        if not self.source_tokens or not self.target_tokens:
            return "No attention data"
        
        # Characters for intensity
        chars = [' ', '·', '▫', '▪', '█']
        
        # Generate header
        lines = []
        max_token_len = max(len(t) for t in self.source_tokens)
        
        # Header row
        header = " " * (max_token_len + 1)
        for tgt in self.target_tokens:
            header += f"{tgt[:3]:>4}"
        lines.append(header)
        
        # Data rows
        for src in self.source_tokens:
            row = f"{src:<{max_token_len}} "
            
            for tgt in self.target_tokens:
                weight = self.attention_weights.get((src, tgt), 0.0)
                # Map to character
                idx = int(weight * (len(chars) - 1))
                idx = max(0, min(idx, len(chars) - 1))
                row += f" {chars[idx]:>3}"
            
            lines.append(row)
        
        return "\n".join(lines)
    
    def get_top_attention(
        self,
        n: int = 5
    ) -> List[Tuple[str, str, float]]:
        """Get top N attention weights"""
        sorted_weights = sorted(
            self.attention_weights.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [
            (src, tgt, weight)
            for (src, tgt), weight in sorted_weights[:n]
        ]


class ExplanationVisualizer:
    """
    Generate visual explanations
    
    Creates various visualization types
    """
    
    def __init__(self):
        # Generated visualizations
        self.visualizations: Dict[str, Any] = {}
        
        # Statistics
        self.stats = {
            'total_generated': 0,
            'by_type': {}
        }
    
    def create_decision_tree(
        self,
        decisions: List[Dict[str, Any]]
    ) -> DecisionTree:
        """Create decision tree visualization"""
        tree = DecisionTree(
            tree_id=f"tree_{uuid.uuid4().hex[:8]}",
            root="root"
        )
        
        # Build tree from decisions
        current_id = "root"
        tree.add_node(current_id, "Start", "start")
        
        for i, decision in enumerate(decisions):
            decision_id = f"decision_{i}"
            tree.add_node(
                decision_id,
                decision.get('name', f'Decision {i}'),
                'decision'
            )
            tree.add_edge(current_id, decision_id)
            
            # Add outcomes
            outcomes = decision.get('outcomes', [])
            for j, outcome in enumerate(outcomes):
                outcome_id = f"outcome_{i}_{j}"
                tree.add_node(outcome_id, outcome, 'leaf')
                tree.add_edge(decision_id, outcome_id, f"Option {j+1}")
            
            current_id = decision_id
        
        self.visualizations[tree.tree_id] = tree
        self._update_stats(VisualizationType.DECISION_TREE)
        
        return tree
    
    def create_feature_map(
        self,
        features: Dict[str, float],
        title: str = "Feature Importance"
    ) -> FeatureMap:
        """Create feature importance map"""
        feature_map = FeatureMap(
            map_id=f"fmap_{uuid.uuid4().hex[:8]}",
            title=title
        )
        
        for name, importance in features.items():
            feature_map.add_feature(name, importance)
        
        self.visualizations[feature_map.map_id] = feature_map
        self._update_stats(VisualizationType.FEATURE_MAP)
        
        return feature_map
    
    def create_saliency_map(
        self,
        importance_grid: List[List[float]]
    ) -> SaliencyMap:
        """Create saliency map"""
        saliency_map = SaliencyMap(
            map_id=f"smap_{uuid.uuid4().hex[:8]}"
        )
        saliency_map.set_grid(importance_grid)
        
        self.visualizations[saliency_map.map_id] = saliency_map
        self._update_stats(VisualizationType.SALIENCY_MAP)
        
        return saliency_map
    
    def create_attention_viz(
        self,
        source_tokens: List[str],
        target_tokens: List[str],
        attention_weights: List[List[float]]
    ) -> AttentionVisualization:
        """Create attention visualization"""
        attention_viz = AttentionVisualization(
            viz_id=f"attn_{uuid.uuid4().hex[:8]}"
        )
        attention_viz.set_weights(source_tokens, target_tokens, attention_weights)
        
        self.visualizations[attention_viz.viz_id] = attention_viz
        self._update_stats(VisualizationType.ATTENTION_MAP)
        
        return attention_viz
    
    def visualize(
        self,
        viz_id: str,
        format: str = "ascii"
    ) -> str:
        """Render visualization"""
        viz = self.visualizations.get(viz_id)
        
        if not viz:
            return f"Visualization {viz_id} not found"
        
        if isinstance(viz, DecisionTree):
            if format == "mermaid":
                return viz.to_mermaid()
            else:
                return viz.to_ascii()
        
        elif isinstance(viz, FeatureMap):
            return viz.to_bar_chart()
        
        elif isinstance(viz, SaliencyMap):
            return viz.to_ascii()
        
        elif isinstance(viz, AttentionVisualization):
            return viz.to_heatmap()
        
        return "Unknown visualization type"
    
    def _update_stats(self, viz_type: VisualizationType):
        """Update statistics"""
        self.stats['total_generated'] += 1
        
        type_key = viz_type.value
        self.stats['by_type'][type_key] = (
            self.stats['by_type'].get(type_key, 0) + 1
        )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get visualization statistics"""
        return self.stats.copy()
