"""
Seaborn Plots Module
===================

Advanced statistical plots using Seaborn from Veritaxis Chapter 3.
Includes heatmaps, pairplots, violin plots, and distribution analysis.
"""

from typing import Any, Dict, List, Optional, Union
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from ..base_module import BaseModule

class SeabornPlotsModule(BaseModule):
    """Advanced statistical plotting with Seaborn"""
    
    def __init__(self):
        super().__init__(
            name="seaborn_plots",
            version="1.0.0",
            category="visualization"
        )
        self.description = "Advanced statistical plots using Seaborn: heatmaps, pairplots, violin plots"
        self.required_inputs = ["plot_type", "data"]
        self.dependencies = ["seaborn", "matplotlib", "pandas", "numpy"]
        self.tags = ["seaborn", "statistical-plots", "heatmap", "pairplot", "violin"]
        
        # Supported plot types
        self.plot_types = {
            "heatmap": self._plot_heatmap,
            "pairplot": self._plot_pairplot,
            "violin": self._plot_violin,
            "swarm": self._plot_swarm,
            "box": self._plot_box,
            "histogram": self._plot_histogram,
            "scatter": self._plot_scatter,
            "line": self._plot_line,
            "bar": self._plot_bar,
            "correlation_heatmap": self._plot_correlation_heatmap,
            "distribution_grid": self._plot_distribution_grid,
            "regression": self._plot_regression
        }
        
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute seaborn plotting operation"""
        try:
            plot_type = inputs["plot_type"]
            data = inputs["data"]
            config = config or {}
            
            if plot_type not in self.plot_types:
                raise ValueError(f"Plot type '{plot_type}' not supported. Available: {list(self.plot_types.keys())}")
            
            # Set seaborn style
            style = config.get("style", "whitegrid")
            palette = config.get("palette", "Set2")
            context = config.get("context", "notebook")
            
            sns.set_style(style)
            sns.set_palette(palette)
            sns.set_context(context)
            
            # Execute the plot
            plot_func = self.plot_types[plot_type]
            plot_result = plot_func(data, config)
            
            output = {
                "plot_type": plot_type,
                "figure": plt.gcf(),
                "plot_result": plot_result,
                "seaborn_config": {
                    "style": style,
                    "palette": palette,
                    "context": context
                },
                "plot_metadata": self._get_plot_metadata(data, config)
            }
            
            self.log_execution(inputs, output, True)
            return self.format_output(output)
            
        except Exception as e:
            error_output = {"error": str(e), "plot_type": inputs.get("plot_type", "unknown")}
            self.log_execution(inputs, error_output, False)
            return self.format_output(error_output, "error")
    
    def _plot_heatmap(self, data: Any, config: Dict) -> Dict[str, Any]:
        """Create heatmap"""
        if isinstance(data, pd.DataFrame):
            plot_data = data
        elif isinstance(data, np.ndarray):
            plot_data = pd.DataFrame(data)
        else:
            plot_data = pd.DataFrame(np.random.rand(10, 12))  # Default data
        
        # Heatmap parameters
        annot = config.get("annot", True)
        cmap = config.get("cmap", "coolwarm")
        center = config.get("center", 0)
        square = config.get("square", True)
        linewidths = config.get("linewidths", 0.5)
        cbar_kws = config.get("cbar_kws", {"shrink": 0.8})
        
        plt.figure(figsize=config.get("figsize", (10, 8)))
        
        heatmap = sns.heatmap(plot_data, annot=annot, cmap=cmap, center=center,
                             square=square, linewidths=linewidths, cbar_kws=cbar_kws)
        
        plt.title(config.get("title", "Heatmap"))
        plt.tight_layout()
        
        return {
            "data_shape": plot_data.shape,
            "data_range": {
                "min": float(plot_data.min().min()),
                "max": float(plot_data.max().max()),
                "mean": float(plot_data.mean().mean())
            },
            "heatmap_config": {
                "annot": annot,
                "cmap": cmap,
                "center": center
            }
        }
    
    def _plot_pairplot(self, data: pd.DataFrame, config: Dict) -> Dict[str, Any]:
        """Create pairplot"""
        if not isinstance(data, pd.DataFrame):
            raise ValueError("Pairplot requires DataFrame input")
        
        # Select numeric columns only
        numeric_data = data.select_dtypes(include=[np.number])
        if numeric_data.empty:
            raise ValueError("No numeric columns found for pairplot")
        
        # Pairplot parameters
        hue = config.get("hue", None)
        diag_kind = config.get("diag_kind", "hist")
        vars = config.get("vars", None)  # Specific variables to plot
        
        # Limit variables if too many
        if vars is None and len(numeric_data.columns) > 6:
            vars = numeric_data.columns[:6].tolist()
            numeric_data = numeric_data[vars]
        
        g = sns.pairplot(numeric_data, hue=hue, diag_kind=diag_kind, vars=vars)
        g.fig.suptitle(config.get("title", "Pairwise Relationships"), y=1.02)
        
        return {
            "variables": list(numeric_data.columns),
            "variable_count": len(numeric_data.columns),
            "data_points": len(numeric_data),
            "hue_variable": hue,
            "diagonal_plot": diag_kind
        }
    
    def _plot_violin(self, data: pd.DataFrame, config: Dict) -> Dict[str, Any]:
        """Create violin plot"""
        if not isinstance(data, pd.DataFrame):
            raise ValueError("Violin plot requires DataFrame input")
        
        x = config.get("x")
        y = config.get("y") 
        hue = config.get("hue", None)
        
        if not x or not y:
            raise ValueError("Violin plot requires 'x' and 'y' column specifications")
        
        plt.figure(figsize=config.get("figsize", (10, 6)))
        
        violin = sns.violinplot(data=data, x=x, y=y, hue=hue)
        
        plt.title(config.get("title", f"Violin Plot: {y} by {x}"))
        plt.xticks(rotation=config.get("x_rotation", 0))
        plt.tight_layout()
        
        return {
            "x_variable": x,
            "y_variable": y,
            "hue_variable": hue,
            "categories": data[x].unique().tolist(),
            "category_count": data[x].nunique()
        }
    
    def _plot_swarm(self, data: pd.DataFrame, config: Dict) -> Dict[str, Any]:
        """Create swarm plot"""
        if not isinstance(data, pd.DataFrame):
            raise ValueError("Swarm plot requires DataFrame input")
        
        x = config.get("x")
        y = config.get("y")
        hue = config.get("hue", None)
        size = config.get("size", 5)
        
        if not x or not y:
            raise ValueError("Swarm plot requires 'x' and 'y' column specifications")
        
        plt.figure(figsize=config.get("figsize", (10, 6)))
        
        swarm = sns.swarmplot(data=data, x=x, y=y, hue=hue, size=size)
        
        plt.title(config.get("title", f"Swarm Plot: {y} by {x}"))
        plt.xticks(rotation=config.get("x_rotation", 45))
        plt.tight_layout()
        
        return {
            "x_variable": x,
            "y_variable": y,
            "hue_variable": hue,
            "data_points": len(data),
            "categories": data[x].unique().tolist()
        }
    
    def _plot_box(self, data: pd.DataFrame, config: Dict) -> Dict[str, Any]:
        """Create seaborn box plot"""
        if not isinstance(data, pd.DataFrame):
            raise ValueError("Box plot requires DataFrame input")
        
        x = config.get("x")
        y = config.get("y")
        hue = config.get("hue", None)
        
        plt.figure(figsize=config.get("figsize", (10, 6)))
        
        if x and y:
            box = sns.boxplot(data=data, x=x, y=y, hue=hue)
            title = f"Box Plot: {y} by {x}"
        else:
            # Plot all numeric columns
            numeric_data = data.select_dtypes(include=[np.number])
            box = sns.boxplot(data=numeric_data)
            title = "Box Plot of Numeric Variables"
        
        plt.title(config.get("title", title))
        plt.xticks(rotation=config.get("x_rotation", 45))
        plt.tight_layout()
        
        return {
            "x_variable": x,
            "y_variable": y,
            "hue_variable": hue,
            "plot_type": "categorical" if x and y else "multivariate"
        }
    
    def _plot_histogram(self, data: Any, config: Dict) -> Dict[str, Any]:
        """Create seaborn histogram"""
        if isinstance(data, pd.DataFrame):
            column = config.get("column")
            if column:
                plot_data = data[column]
            else:
                plot_data = data.select_dtypes(include=[np.number]).iloc[:, 0]
        else:
            plot_data = pd.Series(data)
        
        bins = config.get("bins", 30)
        kde = config.get("kde", True)
        hue = config.get("hue", None)
        
        plt.figure(figsize=config.get("figsize", (10, 6)))
        
        if isinstance(data, pd.DataFrame) and hue:
            histplot = sns.histplot(data=data, x=plot_data.name, bins=bins, kde=kde, hue=hue)
        else:
            histplot = sns.histplot(plot_data, bins=bins, kde=kde)
        
        plt.title(config.get("title", "Distribution Plot"))
        plt.tight_layout()
        
        return {
            "variable": plot_data.name if hasattr(plot_data, 'name') else "data",
            "bins": bins,
            "kde_included": kde,
            "data_points": len(plot_data),
            "statistics": {
                "mean": float(plot_data.mean()),
                "std": float(plot_data.std()),
                "min": float(plot_data.min()),
                "max": float(plot_data.max())
            }
        }
    
    def _plot_scatter(self, data: pd.DataFrame, config: Dict) -> Dict[str, Any]:
        """Create seaborn scatter plot"""
        if not isinstance(data, pd.DataFrame):
            raise ValueError("Scatter plot requires DataFrame input")
        
        x = config.get("x")
        y = config.get("y")
        hue = config.get("hue", None)
        size = config.get("size", None)
        style = config.get("style", None)
        
        if not x or not y:
            raise ValueError("Scatter plot requires 'x' and 'y' column specifications")
        
        plt.figure(figsize=config.get("figsize", (10, 6)))
        
        scatter = sns.scatterplot(data=data, x=x, y=y, hue=hue, size=size, style=style)
        
        plt.title(config.get("title", f"Scatter Plot: {y} vs {x}"))
        plt.tight_layout()
        
        # Calculate correlation
        correlation = data[x].corr(data[y])
        
        return {
            "x_variable": x,
            "y_variable": y,
            "hue_variable": hue,
            "size_variable": size,
            "style_variable": style,
            "correlation": float(correlation),
            "data_points": len(data)
        }
    
    def _plot_line(self, data: pd.DataFrame, config: Dict) -> Dict[str, Any]:
        """Create seaborn line plot"""
        if not isinstance(data, pd.DataFrame):
            raise ValueError("Line plot requires DataFrame input")
        
        x = config.get("x")
        y = config.get("y")
        hue = config.get("hue", None)
        style = config.get("style", None)
        
        plt.figure(figsize=config.get("figsize", (10, 6)))
        
        if x and y:
            line = sns.lineplot(data=data, x=x, y=y, hue=hue, style=style)
            title = f"Line Plot: {y} over {x}"
        else:
            # Plot first numeric column over index
            numeric_cols = data.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                line = sns.lineplot(data=data, y=numeric_cols[0])
                title = f"Line Plot: {numeric_cols[0]} over Index"
            else:
                raise ValueError("No numeric columns found for line plot")
        
        plt.title(config.get("title", title))
        plt.tight_layout()
        
        return {
            "x_variable": x,
            "y_variable": y,
            "hue_variable": hue,
            "style_variable": style,
            "data_points": len(data)
        }
    
    def _plot_bar(self, data: pd.DataFrame, config: Dict) -> Dict[str, Any]:
        """Create seaborn bar plot"""
        if not isinstance(data, pd.DataFrame):
            raise ValueError("Bar plot requires DataFrame input")
        
        x = config.get("x")
        y = config.get("y")
        hue = config.get("hue", None)
        estimator = config.get("estimator", "mean")
        
        if not x or not y:
            raise ValueError("Bar plot requires 'x' and 'y' column specifications")
        
        plt.figure(figsize=config.get("figsize", (10, 6)))
        
        # Map estimator string to function
        estimator_map = {
            "mean": np.mean,
            "sum": np.sum,
            "count": len,
            "median": np.median,
            "std": np.std
        }
        
        estimator_func = estimator_map.get(estimator, np.mean)
        
        bar = sns.barplot(data=data, x=x, y=y, hue=hue, estimator=estimator_func)
        
        plt.title(config.get("title", f"Bar Plot: {estimator} of {y} by {x}"))
        plt.xticks(rotation=config.get("x_rotation", 45))
        plt.tight_layout()
        
        return {
            "x_variable": x,
            "y_variable": y,
            "hue_variable": hue,
            "estimator": estimator,
            "categories": data[x].unique().tolist(),
            "category_count": data[x].nunique()
        }
    
    def _plot_correlation_heatmap(self, data: pd.DataFrame, config: Dict) -> Dict[str, Any]:
        """Create correlation heatmap from Veritaxis documentation"""
        if not isinstance(data, pd.DataFrame):
            raise ValueError("Correlation heatmap requires DataFrame input")
        
        # Select only numeric columns
        numeric_data = data.select_dtypes(include=[np.number])
        if numeric_data.empty:
            raise ValueError("No numeric columns found for correlation analysis")
        
        corr = numeric_data.corr()
        
        # Optional: mask upper triangle
        mask = None
        if config.get("mask_upper", False):
            mask = np.triu(np.ones_like(corr, dtype=bool))
        
        plt.figure(figsize=config.get("figsize", (10, 8)))
        
        heatmap = sns.heatmap(corr, mask=mask, annot=True, cmap='coolwarm', center=0,
                             square=True, linewidths=0.5, cbar_kws={"shrink": 0.8})
        
        plt.title(config.get("title", "Correlation Heatmap"))
        plt.tight_layout()
        
        return {
            "correlation_matrix": corr.to_dict(),
            "variables": list(corr.columns),
            "variable_count": len(corr.columns),
            "strongest_correlation": {
                "value": float(corr.abs().unstack().sort_values(ascending=False).iloc[1]),
                "variables": corr.abs().unstack().sort_values(ascending=False).index[1]
            }
        }
    
    def _plot_distribution_grid(self, data: pd.DataFrame, config: Dict) -> Dict[str, Any]:
        """Create distribution grid for multiple variables"""
        if not isinstance(data, pd.DataFrame):
            raise ValueError("Distribution grid requires DataFrame input")
        
        numeric_data = data.select_dtypes(include=[np.number])
        if numeric_data.empty:
            raise ValueError("No numeric columns found")
        
        # Limit to first 6 columns to avoid overcrowding
        columns = numeric_data.columns[:6]
        
        # Calculate grid dimensions
        n_cols = min(3, len(columns))
        n_rows = int(np.ceil(len(columns) / n_cols))
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=config.get("figsize", (15, 5*n_rows)))
        
        if n_rows * n_cols == 1:
            axes = [axes]
        else:
            axes = axes.flatten()
        
        plot_results = {}
        
        for i, col in enumerate(columns):
            if i < len(axes):
                sns.histplot(data=numeric_data, x=col, kde=True, ax=axes[i])
                axes[i].set_title(f"Distribution of {col}")
                
                plot_results[col] = {
                    "mean": float(numeric_data[col].mean()),
                    "std": float(numeric_data[col].std()),
                    "skewness": float(numeric_data[col].skew())
                }
        
        # Hide unused subplots
        for i in range(len(columns), len(axes)):
            axes[i].set_visible(False)
        
        plt.tight_layout()
        
        return {
            "variables_plotted": list(columns),
            "grid_dimensions": (n_rows, n_cols),
            "distribution_stats": plot_results
        }
    
    def _plot_regression(self, data: pd.DataFrame, config: Dict) -> Dict[str, Any]:
        """Create regression plot"""
        if not isinstance(data, pd.DataFrame):
            raise ValueError("Regression plot requires DataFrame input")
        
        x = config.get("x")
        y = config.get("y")
        
        if not x or not y:
            raise ValueError("Regression plot requires 'x' and 'y' column specifications")
        
        plt.figure(figsize=config.get("figsize", (10, 6)))
        
        regplot = sns.regplot(data=data, x=x, y=y, scatter_kws={'alpha': 0.6})
        
        plt.title(config.get("title", f"Regression Plot: {y} vs {x}"))
        plt.tight_layout()
        
        # Calculate regression statistics
        correlation = data[x].corr(data[y])
        
        return {
            "x_variable": x,
            "y_variable": y,
            "correlation": float(correlation),
            "r_squared": float(correlation ** 2),
            "data_points": len(data)
        }
    
    def _get_plot_metadata(self, data: Any, config: Dict) -> Dict[str, Any]:
        """Generate metadata about the plot"""
        metadata = {
            "data_type": type(data).__name__,
            "config_keys": list(config.keys())
        }
        
        if isinstance(data, pd.DataFrame):
            metadata.update({
                "data_shape": data.shape,
                "column_types": data.dtypes.to_dict(),
                "numeric_columns": list(data.select_dtypes(include=[np.number]).columns),
                "categorical_columns": list(data.select_dtypes(include=['object', 'category']).columns)
            })
        
        return metadata
    
    def list_plot_types(self) -> List[str]:
        """List all available plot types"""
        return list(self.plot_types.keys())
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define expected output structure"""
        return {
            "type": "object",
            "properties": {
                "plot_type": {"type": "string"},
                "figure": {"type": "object"},
                "plot_result": {"type": "object"},
                "seaborn_config": {"type": "object"},
                "plot_metadata": {"type": "object"}
            },
            "required": ["plot_type", "figure", "plot_result"]
        }