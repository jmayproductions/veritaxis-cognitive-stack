"""
Basic Plot Engine Module
=======================

Basic matplotlib plotting engine from Veritaxis Chapter 3.
Provides fundamental plotting capabilities and customization.
"""

from typing import Any, Dict, List, Optional, Union, Tuple
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from ..base_module import BaseModule

class PlotEngineModule(BaseModule):
    """Basic matplotlib plotting engine"""
    
    def __init__(self):
        super().__init__(
            name="plot_engine",
            version="1.0.0",
            category="visualization"
        )
        self.description = "Basic matplotlib plotting with customization options"
        self.required_inputs = ["plot_type", "data"]
        self.dependencies = ["matplotlib", "numpy"]
        self.tags = ["matplotlib", "plotting", "basic-plots", "customization"]
        
        # Supported plot types
        self.plot_types = {
            "line": self._plot_line,
            "bar": self._plot_bar,
            "histogram": self._plot_histogram,
            "scatter": self._plot_scatter,
            "pie": self._plot_pie,
            "box": self._plot_box,
            "subplots": self._plot_subplots,
            "custom": self._plot_custom
        }
        
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute plotting operation"""
        try:
            plot_type = inputs["plot_type"]
            data = inputs["data"]
            config = config or {}
            
            if plot_type not in self.plot_types:
                raise ValueError(f"Plot type '{plot_type}' not supported. Available: {list(self.plot_types.keys())}")
            
            # Set up figure
            fig_size = config.get("figsize", (10, 6))
            style = config.get("style", "default")
            plt.style.use(style)
            
            # Execute the plot
            plot_func = self.plot_types[plot_type]
            plot_result = plot_func(data, config)
            
            # Apply styling
            if "title" in config:
                plt.title(config["title"])
            if "xlabel" in config:
                plt.xlabel(config["xlabel"])
            if "ylabel" in config:
                plt.ylabel(config["ylabel"])
            if config.get("grid", False):
                plt.grid(True)
            if config.get("legend", False):
                plt.legend()
            
            output = {
                "plot_type": plot_type,
                "figure": plt.gcf(),
                "plot_data": plot_result,
                "styling_applied": self._get_applied_styling(config),
                "plot_metadata": self._get_plot_metadata(data, config)
            }
            
            self.log_execution(inputs, output, True)
            return self.format_output(output)
            
        except Exception as e:
            error_output = {"error": str(e), "plot_type": inputs.get("plot_type", "unknown")}
            self.log_execution(inputs, error_output, False)
            return self.format_output(error_output, "error")
    
    def _plot_line(self, data: Any, config: Dict) -> Dict[str, Any]:
        """Create line plot"""
        if isinstance(data, dict):
            x = data.get("x", range(len(data.get("y", []))))
            y = data["y"]
        elif isinstance(data, (list, np.ndarray)):
            x = range(len(data))
            y = data
        elif isinstance(data, pd.DataFrame):
            if "x" in config and "y" in config:
                x = data[config["x"]]
                y = data[config["y"]]
            else:
                x = data.index
                y = data.iloc[:, 0]  # First column
        else:
            raise ValueError("Unsupported data format for line plot")
        
        # Plot styling
        color = config.get("color", "blue")
        marker = config.get("marker", None)
        linestyle = config.get("linestyle", "-")
        linewidth = config.get("linewidth", 1)
        alpha = config.get("alpha", 1.0)
        
        plt.figure(figsize=config.get("figsize", (10, 6)))
        plt.plot(x, y, color=color, marker=marker, linestyle=linestyle, 
                linewidth=linewidth, alpha=alpha, label=config.get("label"))
        
        return {
            "x_data": list(x) if hasattr(x, '__iter__') else [x],
            "y_data": list(y) if hasattr(y, '__iter__') else [y],
            "data_points": len(y) if hasattr(y, '__len__') else 1
        }
    
    def _plot_bar(self, data: Any, config: Dict) -> Dict[str, Any]:
        """Create bar plot"""
        if isinstance(data, dict):
            categories = list(data.keys())
            values = list(data.values())
        elif isinstance(data, pd.DataFrame):
            if "categories" in config and "values" in config:
                categories = data[config["categories"]]
                values = data[config["values"]]
            else:
                categories = data.index
                values = data.iloc[:, 0]
        elif isinstance(data, (list, np.ndarray)) and "categories" in config:
            categories = config["categories"]
            values = data
        else:
            categories = range(len(data))
            values = data
        
        # Plot styling
        color = config.get("color", "skyblue")
        alpha = config.get("alpha", 0.8)
        orientation = config.get("orientation", "vertical")
        
        plt.figure(figsize=config.get("figsize", (10, 6)))
        
        if orientation == "horizontal":
            plt.barh(categories, values, color=color, alpha=alpha)
        else:
            plt.bar(categories, values, color=color, alpha=alpha)
            if config.get("rotate_labels", False):
                plt.xticks(rotation=45)
        
        return {
            "categories": list(categories),
            "values": list(values),
            "category_count": len(categories)
        }
    
    def _plot_histogram(self, data: Any, config: Dict) -> Dict[str, Any]:
        """Create histogram"""
        if isinstance(data, pd.DataFrame):
            if "column" in config:
                plot_data = data[config["column"]]
            else:
                plot_data = data.iloc[:, 0]  # First column
        else:
            plot_data = np.array(data).flatten()
        
        # Plot parameters
        bins = config.get("bins", 30)
        color = config.get("color", "lightblue")
        alpha = config.get("alpha", 0.7)
        density = config.get("density", False)
        
        plt.figure(figsize=config.get("figsize", (10, 6)))
        n, bins_edges, patches = plt.hist(plot_data, bins=bins, color=color, 
                                         alpha=alpha, density=density)
        
        return {
            "histogram_counts": n.tolist(),
            "bin_edges": bins_edges.tolist(),
            "total_values": len(plot_data),
            "bin_count": len(bins_edges) - 1
        }
    
    def _plot_scatter(self, data: Any, config: Dict) -> Dict[str, Any]:
        """Create scatter plot"""
        if isinstance(data, dict):
            x = data["x"]
            y = data["y"]
        elif isinstance(data, pd.DataFrame):
            if "x" in config and "y" in config:
                x = data[config["x"]]
                y = data[config["y"]]
            else:
                x = data.iloc[:, 0]
                y = data.iloc[:, 1]
        else:
            raise ValueError("Scatter plot requires x and y data")
        
        # Plot styling
        color = config.get("color", "blue")
        alpha = config.get("alpha", 0.6)
        s = config.get("s", 50)  # marker size
        marker = config.get("marker", "o")
        
        plt.figure(figsize=config.get("figsize", (10, 6)))
        plt.scatter(x, y, c=color, alpha=alpha, s=s, marker=marker)
        
        # Add trend line if requested
        if config.get("trend_line", False):
            z = np.polyfit(x, y, 1)
            p = np.poly1d(z)
            plt.plot(x, p(x), "r--", alpha=0.8)
        
        return {
            "x_data": list(x),
            "y_data": list(y),
            "data_points": len(x),
            "correlation": float(np.corrcoef(x, y)[0, 1]) if len(x) > 1 else 0
        }
    
    def _plot_pie(self, data: Any, config: Dict) -> Dict[str, Any]:
        """Create pie chart"""
        if isinstance(data, dict):
            labels = list(data.keys())
            sizes = list(data.values())
        elif isinstance(data, pd.DataFrame):
            if "labels" in config and "sizes" in config:
                labels = data[config["labels"]]
                sizes = data[config["sizes"]]
            else:
                labels = data.index
                sizes = data.iloc[:, 0]
        else:
            labels = config.get("labels", [f"Category {i}" for i in range(len(data))])
            sizes = data
        
        # Plot styling
        colors = config.get("colors", plt.cm.Set3.colors)
        explode = config.get("explode", None)
        autopct = config.get("autopct", "%1.1f%%")
        startangle = config.get("startangle", 90)
        
        plt.figure(figsize=config.get("figsize", (8, 8)))
        wedges, texts, autotexts = plt.pie(sizes, labels=labels, colors=colors, 
                                          explode=explode, autopct=autopct, 
                                          startangle=startangle)
        
        return {
            "labels": list(labels),
            "sizes": list(sizes),
            "percentages": [size/sum(sizes)*100 for size in sizes],
            "category_count": len(labels)
        }
    
    def _plot_box(self, data: Any, config: Dict) -> Dict[str, Any]:
        """Create box plot"""
        if isinstance(data, pd.DataFrame):
            if "column" in config:
                plot_data = [data[config["column"]]]
                labels = [config["column"]]
            else:
                numeric_cols = data.select_dtypes(include=[np.number]).columns
                plot_data = [data[col] for col in numeric_cols]
                labels = list(numeric_cols)
        elif isinstance(data, dict):
            plot_data = list(data.values())
            labels = list(data.keys())
        else:
            plot_data = [data]
            labels = ["Data"]
        
        plt.figure(figsize=config.get("figsize", (10, 6)))
        box_plot = plt.boxplot(plot_data, labels=labels, patch_artist=True)
        
        # Styling
        if config.get("fill_boxes", True):
            colors = config.get("colors", ["lightblue"] * len(plot_data))
            for patch, color in zip(box_plot['boxes'], colors):
                patch.set_facecolor(color)
        
        return {
            "labels": labels,
            "data_series_count": len(plot_data),
            "box_plot_elements": list(box_plot.keys())
        }
    
    def _plot_subplots(self, data: Any, config: Dict) -> Dict[str, Any]:
        """Create subplot grid"""
        rows = config.get("rows", 2)
        cols = config.get("cols", 2)
        subplot_configs = config.get("subplots", [])
        
        fig, axes = plt.subplots(rows, cols, figsize=config.get("figsize", (12, 8)))
        
        # Flatten axes array for easier iteration
        if rows * cols > 1:
            axes = axes.flatten()
        else:
            axes = [axes]
        
        subplot_results = {}
        
        for i, subplot_config in enumerate(subplot_configs[:rows*cols]):
            plt.sca(axes[i])  # Set current axes
            
            subplot_type = subplot_config.get("type", "line")
            subplot_data = subplot_config.get("data", data)
            
            if subplot_type in self.plot_types and subplot_type != "subplots":
                result = self.plot_types[subplot_type](subplot_data, subplot_config)
                subplot_results[f"subplot_{i}"] = result
                
                # Apply subplot-specific styling
                if "title" in subplot_config:
                    plt.title(subplot_config["title"])
        
        plt.tight_layout()
        
        return {
            "subplot_grid": (rows, cols),
            "subplots_created": len(subplot_results),
            "subplot_results": subplot_results
        }
    
    def _plot_custom(self, data: Any, config: Dict) -> Dict[str, Any]:
        """Execute custom plot code"""
        custom_code = config.get("code", "")
        if not custom_code:
            raise ValueError("Custom plot requires 'code' in config")
        
        # Create a safe execution environment
        safe_globals = {
            "plt": plt,
            "np": np,
            "data": data,
            "config": config
        }
        
        plt.figure(figsize=config.get("figsize", (10, 6)))
        
        try:
            exec(custom_code, safe_globals)
            return {
                "custom_code_executed": True,
                "code_length": len(custom_code)
            }
        except Exception as e:
            return {
                "custom_code_executed": False,
                "error": str(e)
            }
    
    def _get_applied_styling(self, config: Dict) -> Dict[str, Any]:
        """Get list of styling options that were applied"""
        styling = {}
        
        style_options = ["title", "xlabel", "ylabel", "grid", "legend", "color", 
                        "alpha", "figsize", "style"]
        
        for option in style_options:
            if option in config:
                styling[option] = config[option]
        
        return styling
    
    def _get_plot_metadata(self, data: Any, config: Dict) -> Dict[str, Any]:
        """Generate metadata about the plot"""
        metadata = {
            "data_type": type(data).__name__,
            "config_keys": list(config.keys())
        }
        
        if isinstance(data, (list, np.ndarray)):
            metadata["data_length"] = len(data)
        elif isinstance(data, pd.DataFrame):
            metadata["data_shape"] = data.shape
        elif isinstance(data, dict):
            metadata["data_keys"] = list(data.keys())
        
        return metadata
    
    def list_plot_types(self) -> List[str]:
        """List all available plot types"""
        return list(self.plot_types.keys())
    
    def get_plot_help(self, plot_type: str) -> Dict[str, Any]:
        """Get help for a specific plot type"""
        help_docs = {
            "line": {
                "description": "Line plot for continuous data",
                "data_format": "dict with 'x' and 'y', list/array, or DataFrame",
                "config_options": ["color", "marker", "linestyle", "linewidth", "alpha"]
            },
            "bar": {
                "description": "Bar chart for categorical data",
                "data_format": "dict, DataFrame, or list with categories config",
                "config_options": ["color", "alpha", "orientation", "rotate_labels"]
            },
            "histogram": {
                "description": "Histogram for data distribution",
                "data_format": "list, array, or DataFrame column",
                "config_options": ["bins", "color", "alpha", "density"]
            },
            "scatter": {
                "description": "Scatter plot for correlation analysis",
                "data_format": "dict with 'x' and 'y', or DataFrame with column config",
                "config_options": ["color", "alpha", "s", "marker", "trend_line"]
            }
        }
        
        return help_docs.get(plot_type, {"description": "Plot help not available"})
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define expected output structure"""
        return {
            "type": "object",
            "properties": {
                "plot_type": {"type": "string"},
                "figure": {"type": "object"},
                "plot_data": {"type": "object"},
                "styling_applied": {"type": "object"},
                "plot_metadata": {"type": "object"}
            },
            "required": ["plot_type", "figure", "plot_data"]
        }