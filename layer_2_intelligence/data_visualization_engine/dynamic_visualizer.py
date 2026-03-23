"""
Dynamic Visualizer Module
========================

Dynamic visualization engine from Veritaxis Chapter 3.
Auto-selects appropriate plot types and generates insights.
"""

from typing import Any, Dict, List, Optional, Union
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from ..base_module import BaseModule

class DynamicVisualizerModule(BaseModule):
    """Dynamic visualization with auto-plot selection"""
    
    def __init__(self):
        super().__init__(
            name="dynamic_visualizer",
            version="1.0.0",
            category="visualization"
        )
        self.description = "Dynamic visualization engine with auto-plot selection and LLM insights"
        self.required_inputs = ["data"]
        self.dependencies = ["matplotlib", "seaborn", "pandas", "numpy"]
        self.tags = ["visualization", "auto-plot", "dynamic", "insights"]
        
        # Plot type mappings
        self.plot_types = {
            "distribution": ["hist", "box", "violin", "kde"],
            "correlation": ["heatmap", "scatter", "pairplot"],
            "time_series": ["line", "area"],
            "categorical": ["bar", "count", "swarm"],
            "comparison": ["box", "violin", "strip"]
        }
        
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute dynamic visualization"""
        try:
            data = inputs["data"]
            config = config or {}
            
            # Auto-detect data characteristics
            data_analysis = self._analyze_data(data)
            
            # Generate appropriate visualizations
            visualizations = self._generate_visualizations(data, data_analysis, config)
            
            # Generate insights
            insights = self._generate_insights(data, data_analysis, visualizations)
            
            output = {
                "data_analysis": data_analysis,
                "visualizations": visualizations,
                "insights": insights,
                "recommended_plots": self._get_recommendations(data_analysis),
                "llm_summary": self._create_llm_summary(data_analysis, insights)
            }
            
            self.log_execution(inputs, output, True)
            return self.format_output(output)
            
        except Exception as e:
            error_output = {"error": str(e), "step": "dynamic_visualization"}
            self.log_execution(inputs, error_output, False)
            return self.format_output(error_output, "error")
    
    def _analyze_data(self, data: Any) -> Dict[str, Any]:
        """Analyze data characteristics for plot selection"""
        analysis = {
            "data_type": type(data).__name__,
            "visualization_ready": False
        }
        
        if isinstance(data, pd.DataFrame):
            analysis.update({
                "visualization_ready": True,
                "shape": data.shape,
                "columns": list(data.columns),
                "numeric_columns": list(data.select_dtypes(include=[np.number]).columns),
                "categorical_columns": list(data.select_dtypes(include=['object', 'category']).columns),
                "datetime_columns": list(data.select_dtypes(include=['datetime64']).columns),
                "missing_values": data.isnull().sum().to_dict(),
                "data_types": data.dtypes.to_dict()
            })
            
            # Determine data characteristics
            analysis["characteristics"] = []
            
            if len(analysis["numeric_columns"]) > 1:
                analysis["characteristics"].append("multi_numeric")
            if len(analysis["categorical_columns"]) > 0:
                analysis["characteristics"].append("has_categorical")
            if len(analysis["datetime_columns"]) > 0:
                analysis["characteristics"].append("time_series")
            if data.shape[0] > 1000:
                analysis["characteristics"].append("large_dataset")
            
            # Check for correlations
            if len(analysis["numeric_columns"]) > 1:
                corr_matrix = data[analysis["numeric_columns"]].corr()
                max_corr = corr_matrix.abs().unstack().sort_values(ascending=False)
                # Remove self-correlations
                max_corr = max_corr[max_corr < 1.0]
                if not max_corr.empty:
                    analysis["max_correlation"] = float(max_corr.iloc[0])
                    analysis["highly_correlated"] = analysis["max_correlation"] > 0.7
                    
        elif isinstance(data, (list, np.ndarray)):
            data_array = np.array(data)
            analysis.update({
                "visualization_ready": True,
                "shape": data_array.shape,
                "data_type": "array",
                "numeric": np.issubdtype(data_array.dtype, np.number),
                "characteristics": ["array_data"]
            })
            
            if analysis["numeric"]:
                analysis["characteristics"].append("numeric_array")
                analysis["statistics"] = {
                    "mean": float(np.mean(data_array)),
                    "std": float(np.std(data_array)),
                    "min": float(np.min(data_array)),
                    "max": float(np.max(data_array))
                }
        
        return analysis
    
    def _generate_visualizations(self, data: Any, analysis: Dict, config: Dict) -> Dict[str, Any]:
        """Generate appropriate visualizations based on data analysis"""
        visualizations = {}
        
        if not analysis["visualization_ready"]:
            return {"error": "Data not suitable for visualization"}
        
        # Set style
        plt.style.use(config.get("style", "default"))
        fig_size = config.get("figsize", (10, 6))
        
        if isinstance(data, pd.DataFrame):
            # Distribution plots for numeric columns
            if analysis["numeric_columns"]:
                visualizations["distributions"] = self._create_distribution_plots(
                    data, analysis["numeric_columns"], fig_size
                )
            
            # Correlation heatmap
            if len(analysis["numeric_columns"]) > 1:
                visualizations["correlation"] = self._create_correlation_heatmap(
                    data, analysis["numeric_columns"], fig_size
                )
            
            # Categorical plots
            if analysis["categorical_columns"]:
                visualizations["categorical"] = self._create_categorical_plots(
                    data, analysis["categorical_columns"], fig_size
                )
            
            # Time series plots
            if analysis["datetime_columns"]:
                visualizations["time_series"] = self._create_time_series_plots(
                    data, analysis["datetime_columns"], analysis["numeric_columns"], fig_size
                )
            
            # Pairplot for multi-numeric
            if len(analysis["numeric_columns"]) > 2 and len(analysis["numeric_columns"]) <= 6:
                visualizations["pairplot"] = self._create_pairplot(data, analysis["numeric_columns"])
                
        elif isinstance(data, (list, np.ndarray)):
            data_array = np.array(data)
            if analysis["numeric"]:
                visualizations["array_distribution"] = self._create_array_plots(data_array, fig_size)
        
        return visualizations
    
    def _create_distribution_plots(self, data: pd.DataFrame, columns: List[str], fig_size: tuple) -> Dict:
        """Create distribution plots for numeric columns"""
        plots = {}
        
        for col in columns[:4]:  # Limit to first 4 columns
            plt.figure(figsize=fig_size)
            
            # Create subplot with histogram and boxplot
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=fig_size)
            
            # Histogram
            data[col].hist(bins=30, ax=ax1, alpha=0.7)
            ax1.set_title(f"Distribution of {col}")
            ax1.set_ylabel("Frequency")
            
            # Boxplot
            data[col].plot.box(ax=ax2)
            ax2.set_title(f"Boxplot of {col}")
            
            plt.tight_layout()
            plots[col] = {
                "type": "distribution",
                "description": f"Distribution analysis for {col}",
                "figure": fig
            }
        
        return plots
    
    def _create_correlation_heatmap(self, data: pd.DataFrame, columns: List[str], fig_size: tuple) -> Dict:
        """Create correlation heatmap"""
        plt.figure(figsize=fig_size)
        
        corr_matrix = data[columns].corr()
        mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
        
        fig, ax = plt.subplots(figsize=fig_size)
        sns.heatmap(corr_matrix, mask=mask, annot=True, cmap='coolwarm', center=0,
                   square=True, linewidths=0.5, cbar_kws={"shrink": 0.8}, ax=ax)
        ax.set_title("Correlation Heatmap")
        
        return {
            "type": "correlation_heatmap",
            "description": "Correlation matrix heatmap",
            "figure": fig,
            "correlation_matrix": corr_matrix.to_dict()
        }
    
    def _create_categorical_plots(self, data: pd.DataFrame, columns: List[str], fig_size: tuple) -> Dict:
        """Create categorical plots"""
        plots = {}
        
        for col in columns[:3]:  # Limit to first 3 columns
            plt.figure(figsize=fig_size)
            
            # Value counts bar plot
            fig, ax = plt.subplots(figsize=fig_size)
            value_counts = data[col].value_counts()
            value_counts.plot.bar(ax=ax)
            ax.set_title(f"Value Counts for {col}")
            ax.set_ylabel("Count")
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            plots[col] = {
                "type": "categorical_bar",
                "description": f"Value counts for {col}",
                "figure": fig,
                "value_counts": value_counts.to_dict()
            }
        
        return plots
    
    def _create_time_series_plots(self, data: pd.DataFrame, date_cols: List[str], 
                                 numeric_cols: List[str], fig_size: tuple) -> Dict:
        """Create time series plots"""
        plots = {}
        
        if date_cols and numeric_cols:
            date_col = date_cols[0]
            
            for num_col in numeric_cols[:3]:  # Limit to first 3 numeric columns
                plt.figure(figsize=fig_size)
                
                fig, ax = plt.subplots(figsize=fig_size)
                data.plot(x=date_col, y=num_col, ax=ax)
                ax.set_title(f"Time Series: {num_col} over {date_col}")
                ax.set_ylabel(num_col)
                plt.xticks(rotation=45)
                plt.tight_layout()
                
                plots[f"{date_col}_{num_col}"] = {
                    "type": "time_series",
                    "description": f"Time series plot of {num_col}",
                    "figure": fig
                }
        
        return plots
    
    def _create_pairplot(self, data: pd.DataFrame, columns: List[str]) -> Dict:
        """Create pairplot for multiple numeric variables"""
        subset_data = data[columns].dropna()
        
        g = sns.pairplot(subset_data, diag_kind='hist')
        g.fig.suptitle("Pairwise Relationships", y=1.02)
        
        return {
            "type": "pairplot",
            "description": "Pairwise relationships between numeric variables",
            "figure": g.fig,
            "variables": columns
        }
    
    def _create_array_plots(self, data_array: np.ndarray, fig_size: tuple) -> Dict:
        """Create plots for array data"""
        fig, axes = plt.subplots(2, 1, figsize=fig_size)
        
        # Histogram
        axes[0].hist(data_array.flatten(), bins=30, alpha=0.7)
        axes[0].set_title("Data Distribution")
        axes[0].set_ylabel("Frequency")
        
        # Line plot (if 1D) or heatmap (if 2D)
        if data_array.ndim == 1:
            axes[1].plot(data_array)
            axes[1].set_title("Data Sequence")
            axes[1].set_ylabel("Value")
        elif data_array.ndim == 2:
            im = axes[1].imshow(data_array, cmap='viridis', aspect='auto')
            axes[1].set_title("Data Heatmap")
            plt.colorbar(im, ax=axes[1])
        
        plt.tight_layout()
        
        return {
            "type": "array_visualization",
            "description": f"Visualization of {data_array.ndim}D array data",
            "figure": fig,
            "array_shape": data_array.shape
        }
    
    def _generate_insights(self, data: Any, analysis: Dict, visualizations: Dict) -> Dict[str, Any]:
        """Generate insights from data and visualizations"""
        insights = {
            "data_insights": [],
            "visualization_insights": [],
            "recommendations": []
        }
        
        # Data insights
        if isinstance(data, pd.DataFrame):
            if analysis.get("highly_correlated", False):
                insights["data_insights"].append(
                    f"High correlation detected (max: {analysis['max_correlation']:.2f}). "
                    "Consider feature selection or dimensionality reduction."
                )
            
            missing_ratio = sum(analysis["missing_values"].values()) / (data.shape[0] * data.shape[1])
            if missing_ratio > 0.1:
                insights["data_insights"].append(
                    f"High missing value ratio ({missing_ratio:.1%}). Consider imputation strategies."
                )
            
            if len(analysis["numeric_columns"]) > len(analysis["categorical_columns"]) * 3:
                insights["data_insights"].append(
                    "Dataset is primarily numeric. Consider scaling for machine learning applications."
                )
        
        # Visualization insights
        if "correlation" in visualizations:
            insights["visualization_insights"].append(
                "Correlation heatmap reveals variable relationships. Check for multicollinearity."
            )
        
        if "distributions" in visualizations:
            insights["visualization_insights"].append(
                "Distribution plots show data spread. Look for outliers and skewness."
            )
        
        # Recommendations
        if analysis.get("characteristics"):
            if "large_dataset" in analysis["characteristics"]:
                insights["recommendations"].append("Consider sampling for faster visualization.")
            
            if "time_series" in analysis["characteristics"]:
                insights["recommendations"].append("Explore temporal patterns and seasonality.")
            
            if "multi_numeric" in analysis["characteristics"]:
                insights["recommendations"].append("Consider dimensionality reduction techniques.")
        
        return insights
    
    def _get_recommendations(self, analysis: Dict) -> List[str]:
        """Get plot recommendations based on data analysis"""
        recommendations = []
        
        if isinstance(analysis.get("characteristics"), list):
            characteristics = analysis["characteristics"]
            
            if "multi_numeric" in characteristics:
                recommendations.extend(["correlation_heatmap", "pairplot", "scatter_matrix"])
            
            if "has_categorical" in characteristics:
                recommendations.extend(["bar_plot", "count_plot", "box_plot"])
            
            if "time_series" in characteristics:
                recommendations.extend(["line_plot", "area_plot", "seasonal_decomposition"])
            
            if "large_dataset" in characteristics:
                recommendations.extend(["sampling", "density_plot", "hexbin"])
        
        return recommendations
    
    def _create_llm_summary(self, analysis: Dict, insights: Dict) -> str:
        """Create LLM-friendly summary"""
        summary_parts = []
        
        if isinstance(analysis.get("shape"), tuple):
            summary_parts.append(f"Dataset contains {analysis['shape'][0]} rows and {analysis['shape'][1]} columns.")
        
        if analysis.get("numeric_columns"):
            summary_parts.append(f"Found {len(analysis['numeric_columns'])} numeric variables.")
        
        if analysis.get("categorical_columns"):
            summary_parts.append(f"Found {len(analysis['categorical_columns'])} categorical variables.")
        
        if insights.get("data_insights"):
            summary_parts.append("Key insights: " + " ".join(insights["data_insights"]))
        
        return " ".join(summary_parts)
    
    def visualize_distribution(self, data: Any, kind: str = 'hist') -> Dict[str, Any]:
        """Convenience method for distribution visualization"""
        config = {"plot_type": kind}
        inputs = {"data": data, "operation": "distribution"}
        return self.execute(inputs, config)
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define expected output structure"""
        return {
            "type": "object",
            "properties": {
                "data_analysis": {"type": "object"},
                "visualizations": {"type": "object"},
                "insights": {"type": "object"},
                "recommended_plots": {"type": "array", "items": {"type": "string"}},
                "llm_summary": {"type": "string"}
            },
            "required": ["data_analysis", "visualizations", "insights"]
        }