"""
Module 159: Advanced Visualizations

This module provides advanced plotting capabilities including:
- Histograms (bins, density, cumulative)
- Contour plots (levels, filled, labels)
- Heatmaps (colormaps, annotations, color bars)
- 3D plots (surface, wireframe, scatter3d, mesh)

Provides Matplotlib-equivalent advanced plotting without external dependencies.
"""

from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Any, Dict, Union, Callable
from enum import Enum
import math


# ============================================================================
# ENUMERATIONS
# ============================================================================

class HistogramType(Enum):
    """Types of histograms"""
    STANDARD = "standard"
    DENSITY = "density"
    CUMULATIVE = "cumulative"
    STEP = "step"
    STEPFILLED = "stepfilled"


class ContourType(Enum):
    """Types of contour plots"""
    LINE = "line"
    FILLED = "filled"
    BOTH = "both"


class ColormapType(Enum):
    """Colormap types for heatmaps and contours"""
    VIRIDIS = "viridis"
    PLASMA = "plasma"
    INFERNO = "inferno"
    MAGMA = "magma"
    CIVIDIS = "cividis"
    COOLWARM = "coolwarm"
    RDB = "RdBu"
    SPECTRAL = "spectral"
    GREYS = "greys"
    BLUES = "blues"
    REDS = "reds"
    GREENS = "greens"


class Plot3DType(Enum):
    """Types of 3D plots"""
    SURFACE = "surface"
    WIREFRAME = "wireframe"
    SCATTER = "scatter"
    CONTOUR3D = "contour3d"
    MESH = "mesh"


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class HistogramData:
    """Data for histogram plots"""
    values: List[float]
    bins: Union[int, List[float]] = 10
    hist_type: HistogramType = HistogramType.STANDARD
    density: bool = False
    cumulative: bool = False
    color: str = "#1f77b4"
    edge_color: str = "#000000"
    alpha: float = 0.7
    label: Optional[str] = None


@dataclass
class ContourData:
    """Data for contour plots"""
    x: List[List[float]]  # 2D grid X coordinates
    y: List[List[float]]  # 2D grid Y coordinates
    z: List[List[float]]  # 2D grid Z values
    levels: Union[int, List[float]] = 10
    contour_type: ContourType = ContourType.LINE
    colormap: ColormapType = ColormapType.VIRIDIS
    line_widths: List[float] = field(default_factory=lambda: [1.0])
    show_labels: bool = False
    alpha: float = 1.0


@dataclass
class HeatmapData:
    """Data for heatmap plots"""
    data: List[List[float]]  # 2D array
    colormap: ColormapType = ColormapType.VIRIDIS
    show_values: bool = False
    value_format: str = ".2f"
    x_labels: Optional[List[str]] = None
    y_labels: Optional[List[str]] = None
    vmin: Optional[float] = None
    vmax: Optional[float] = None
    center: Optional[float] = None
    cbar_label: str = ""


@dataclass
class Plot3DData:
    """Data for 3D plots"""
    x: Union[List[float], List[List[float]]]
    y: Union[List[float], List[List[float]]]
    z: Union[List[float], List[List[float]]]
    plot_type: Plot3DType = Plot3DType.SURFACE
    colormap: ColormapType = ColormapType.VIRIDIS
    color: Optional[str] = None
    alpha: float = 1.0
    wireframe_width: float = 1.0
    marker_size: float = 5.0


# ============================================================================
# HISTOGRAM PLOTTER
# ============================================================================

class HistogramPlotter:
    """
    Creates histogram visualizations with various options
    
    Provides:
    - Standard histograms with configurable bins
    - Density histograms (normalized)
    - Cumulative histograms
    - Step histograms
    - Multiple histogram overlays
    """
    
    def __init__(self):
        self.default_color = "#1f77b4"
    
    def calculate_bins(self, data: List[float], n_bins: int = 10,
                       method: str = "auto") -> List[float]:
        """
        Calculate bin edges for histogram
        
        Args:
            data: Input data values
            n_bins: Number of bins (if method is not 'auto')
            method: Binning method ('auto', 'sturges', 'scott', 'fd')
            
        Returns:
            List of bin edges
        """
        if not data:
            return [0.0, 1.0]
        
        data_min = min(data)
        data_max = max(data)
        
        if method == "sturges":
            # Sturges' formula
            n_bins = int(math.ceil(math.log2(len(data)) + 1))
        elif method == "scott":
            # Scott's normal reference rule
            if len(data) > 1:
                data_std = self._calculate_std(data)
                if data_std > 0:
                    bin_width = 3.5 * data_std / (len(data) ** (1/3))
                    n_bins = max(1, int(math.ceil((data_max - data_min) / bin_width)))
                else:
                    n_bins = 10
            else:
                n_bins = 1
        elif method == "fd":
            # Freedman-Diaconis rule
            if len(data) > 1:
                iqr = self._calculate_iqr(data)
                if iqr > 0:
                    bin_width = 2 * iqr / (len(data) ** (1/3))
                    n_bins = max(1, int(math.ceil((data_max - data_min) / bin_width)))
                else:
                    n_bins = 10
            else:
                n_bins = 1
        
        # Generate bin edges
        bin_width = (data_max - data_min) / n_bins if n_bins > 0 else 1.0
        bins = [data_min + i * bin_width for i in range(n_bins + 1)]
        
        return bins
    
    def _calculate_std(self, data: List[float]) -> float:
        """Calculate standard deviation"""
        if not data:
            return 0.0
        mean = sum(data) / len(data)
        variance = sum((x - mean) ** 2 for x in data) / len(data)
        return math.sqrt(variance)
    
    def _calculate_iqr(self, data: List[float]) -> float:
        """Calculate interquartile range"""
        if not data:
            return 0.0
        sorted_data = sorted(data)
        n = len(sorted_data)
        q1_idx = n // 4
        q3_idx = (3 * n) // 4
        return sorted_data[q3_idx] - sorted_data[q1_idx]
    
    def compute_histogram(self, data: List[float],
                         bins: Union[int, List[float]] = 10,
                         density: bool = False) -> Tuple[List[float], List[float]]:
        """
        Compute histogram counts and bin edges
        
        Args:
            data: Input data
            bins: Number of bins or bin edges
            density: If True, normalize to density
            
        Returns:
            (counts, bin_edges)
        """
        if isinstance(bins, int):
            bin_edges = self.calculate_bins(data, bins)
        else:
            bin_edges = list(bins)
        
        # Count values in each bin
        counts = [0] * (len(bin_edges) - 1)
        
        for value in data:
            # Find which bin this value belongs to
            for i in range(len(bin_edges) - 1):
                if bin_edges[i] <= value < bin_edges[i + 1]:
                    counts[i] += 1
                    break
                elif i == len(bin_edges) - 2 and value == bin_edges[i + 1]:
                    # Include right edge in last bin
                    counts[i] += 1
        
        # Convert to density if requested
        if density and len(data) > 0:
            total_area = sum(counts[i] * (bin_edges[i+1] - bin_edges[i]) 
                           for i in range(len(counts)))
            if total_area > 0:
                counts = [c / total_area for c in counts]
        
        return counts, bin_edges
    
    def create_histogram(self, data: List[float],
                        bins: Union[int, List[float]] = 10,
                        hist_type: HistogramType = HistogramType.STANDARD,
                        density: bool = False,
                        cumulative: bool = False,
                        color: Optional[str] = None,
                        label: Optional[str] = None) -> HistogramData:
        """
        Create histogram data structure
        
        Args:
            data: Input data values
            bins: Number of bins or bin edges
            hist_type: Type of histogram
            density: Normalize to density
            cumulative: Create cumulative histogram
            color: Bar color
            label: Histogram label
            
        Returns:
            HistogramData object
        """
        return HistogramData(
            values=list(data),
            bins=bins,
            hist_type=hist_type,
            density=density,
            cumulative=cumulative,
            color=color or self.default_color,
            label=label
        )


# ============================================================================
# CONTOUR PLOTTER
# ============================================================================

class ContourPlotter:
    """
    Creates contour plots from 2D data
    
    Provides:
    - Line contours
    - Filled contours
    - Contour labels
    - Multiple contour levels
    - Custom colormaps
    """
    
    def create_meshgrid(self, x_range: Tuple[float, float],
                       y_range: Tuple[float, float],
                       nx: int = 50, ny: int = 50) -> Tuple[List[List[float]], List[List[float]]]:
        """
        Create 2D coordinate meshgrid
        
        Args:
            x_range: (x_min, x_max)
            y_range: (y_min, y_max)
            nx: Number of x points
            ny: Number of y points
            
        Returns:
            (X, Y) meshgrid as 2D lists
        """
        x_min, x_max = x_range
        y_min, y_max = y_range
        
        # Create coordinate arrays
        x_vals = [x_min + i * (x_max - x_min) / (nx - 1) for i in range(nx)]
        y_vals = [y_min + i * (y_max - y_min) / (ny - 1) for i in range(ny)]
        
        # Create meshgrid
        X = [[x for x in x_vals] for _ in range(ny)]
        Y = [[y_vals[j] for _ in range(nx)] for j in range(ny)]
        
        return X, Y
    
    def evaluate_function(self, func: Callable[[float, float], float],
                         X: List[List[float]],
                         Y: List[List[float]]) -> List[List[float]]:
        """
        Evaluate function over meshgrid
        
        Args:
            func: Function f(x, y) -> z
            X: X meshgrid
            Y: Y meshgrid
            
        Returns:
            Z values as 2D list
        """
        ny = len(X)
        nx = len(X[0]) if ny > 0 else 0
        
        Z = []
        for j in range(ny):
            row = []
            for i in range(nx):
                row.append(func(X[j][i], Y[j][i]))
            Z.append(row)
        
        return Z
    
    def calculate_levels(self, Z: List[List[float]],
                        n_levels: int = 10) -> List[float]:
        """
        Calculate contour levels from Z data
        
        Args:
            Z: 2D data array
            n_levels: Number of contour levels
            
        Returns:
            List of level values
        """
        # Flatten Z to find min/max
        all_values = [val for row in Z for val in row]
        if not all_values:
            return [0.0]
        
        z_min = min(all_values)
        z_max = max(all_values)
        
        # Generate evenly spaced levels
        if n_levels <= 1:
            return [(z_min + z_max) / 2]
        
        levels = [z_min + i * (z_max - z_min) / (n_levels - 1) 
                 for i in range(n_levels)]
        
        return levels
    
    def create_contour(self, X: List[List[float]],
                      Y: List[List[float]],
                      Z: List[List[float]],
                      levels: Union[int, List[float]] = 10,
                      contour_type: ContourType = ContourType.LINE,
                      colormap: ColormapType = ColormapType.VIRIDIS,
                      show_labels: bool = False) -> ContourData:
        """
        Create contour plot data
        
        Args:
            X: X coordinate meshgrid
            Y: Y coordinate meshgrid
            Z: Z values meshgrid
            levels: Number of levels or explicit level values
            contour_type: Type of contour plot
            colormap: Colormap for contours
            show_labels: Show contour labels
            
        Returns:
            ContourData object
        """
        return ContourData(
            x=X,
            y=Y,
            z=Z,
            levels=levels,
            contour_type=contour_type,
            colormap=colormap,
            show_labels=show_labels
        )


# ============================================================================
# HEATMAP CREATOR
# ============================================================================

class HeatmapCreator:
    """
    Creates heatmap visualizations from 2D data
    
    Provides:
    - Color-coded matrix visualization
    - Annotations with values
    - Custom colormaps
    - Color normalization
    - Row/column labels
    """
    
    def normalize_data(self, data: List[List[float]],
                      vmin: Optional[float] = None,
                      vmax: Optional[float] = None,
                      center: Optional[float] = None) -> List[List[float]]:
        """
        Normalize data for color mapping
        
        Args:
            data: 2D data array
            vmin: Minimum value for color scale
            vmax: Maximum value for color scale
            center: Center value for diverging colormaps
            
        Returns:
            Normalized data (0-1 range)
        """
        # Flatten to find actual min/max
        all_values = [val for row in data for val in row]
        if not all_values:
            return data
        
        if vmin is None:
            vmin = min(all_values)
        if vmax is None:
            vmax = max(all_values)
        
        # Normalize to 0-1
        value_range = vmax - vmin
        if value_range == 0:
            return [[0.5 for _ in row] for row in data]
        
        normalized = []
        for row in data:
            norm_row = [(val - vmin) / value_range for val in row]
            normalized.append(norm_row)
        
        return normalized
    
    def create_heatmap(self, data: List[List[float]],
                      colormap: ColormapType = ColormapType.VIRIDIS,
                      show_values: bool = False,
                      value_format: str = ".2f",
                      x_labels: Optional[List[str]] = None,
                      y_labels: Optional[List[str]] = None,
                      vmin: Optional[float] = None,
                      vmax: Optional[float] = None,
                      center: Optional[float] = None,
                      cbar_label: str = "") -> HeatmapData:
        """
        Create heatmap data structure
        
        Args:
            data: 2D data array
            colormap: Colormap to use
            show_values: Annotate cells with values
            value_format: Format string for values
            x_labels: Column labels
            y_labels: Row labels
            vmin: Minimum value for color scale
            vmax: Maximum value for color scale
            center: Center value for diverging colormaps
            cbar_label: Label for color bar
            
        Returns:
            HeatmapData object
        """
        return HeatmapData(
            data=data,
            colormap=colormap,
            show_values=show_values,
            value_format=value_format,
            x_labels=x_labels,
            y_labels=y_labels,
            vmin=vmin,
            vmax=vmax,
            center=center,
            cbar_label=cbar_label
        )


# ============================================================================
# 3D PLOT CREATOR
# ============================================================================

class Plot3D:
    """
    Creates 3D visualizations
    
    Provides:
    - Surface plots
    - Wireframe plots
    - 3D scatter plots
    - 3D contour plots
    - Mesh plots
    """
    
    def create_surface_data(self, func: Callable[[float, float], float],
                           x_range: Tuple[float, float],
                           y_range: Tuple[float, float],
                           nx: int = 50, ny: int = 50) -> Tuple[List[List[float]], List[List[float]], List[List[float]]]:
        """
        Create surface plot data from function
        
        Args:
            func: Function f(x, y) -> z
            x_range: (x_min, x_max)
            y_range: (y_min, y_max)
            nx: Number of x points
            ny: Number of y points
            
        Returns:
            (X, Y, Z) as 2D lists
        """
        x_min, x_max = x_range
        y_min, y_max = y_range
        
        # Create meshgrid
        X = []
        Y = []
        Z = []
        
        for j in range(ny):
            y = y_min + j * (y_max - y_min) / (ny - 1)
            x_row = []
            y_row = []
            z_row = []
            
            for i in range(nx):
                x = x_min + i * (x_max - x_min) / (nx - 1)
                x_row.append(x)
                y_row.append(y)
                z_row.append(func(x, y))
            
            X.append(x_row)
            Y.append(y_row)
            Z.append(z_row)
        
        return X, Y, Z
    
    def create_surface(self, X: List[List[float]],
                      Y: List[List[float]],
                      Z: List[List[float]],
                      colormap: ColormapType = ColormapType.VIRIDIS,
                      alpha: float = 1.0) -> Plot3DData:
        """
        Create surface plot
        
        Args:
            X: X coordinates (2D)
            Y: Y coordinates (2D)
            Z: Z values (2D)
            colormap: Colormap for surface
            alpha: Opacity
            
        Returns:
            Plot3DData object
        """
        return Plot3DData(
            x=X,
            y=Y,
            z=Z,
            plot_type=Plot3DType.SURFACE,
            colormap=colormap,
            alpha=alpha
        )
    
    def create_wireframe(self, X: List[List[float]],
                        Y: List[List[float]],
                        Z: List[List[float]],
                        color: str = "#1f77b4",
                        wireframe_width: float = 1.0) -> Plot3DData:
        """
        Create wireframe plot
        
        Args:
            X: X coordinates (2D)
            Y: Y coordinates (2D)
            Z: Z values (2D)
            color: Wire color
            wireframe_width: Line width
            
        Returns:
            Plot3DData object
        """
        return Plot3DData(
            x=X,
            y=Y,
            z=Z,
            plot_type=Plot3DType.WIREFRAME,
            color=color,
            wireframe_width=wireframe_width
        )
    
    def create_scatter3d(self, x: List[float],
                        y: List[float],
                        z: List[float],
                        color: Optional[str] = None,
                        colormap: Optional[ColormapType] = None,
                        marker_size: float = 5.0) -> Plot3DData:
        """
        Create 3D scatter plot
        
        Args:
            x: X coordinates
            y: Y coordinates
            z: Z values
            color: Fixed color or None for colormap
            colormap: Colormap if color is None
            marker_size: Size of markers
            
        Returns:
            Plot3DData object
        """
        return Plot3DData(
            x=x,
            y=y,
            z=z,
            plot_type=Plot3DType.SCATTER,
            color=color,
            colormap=colormap or ColormapType.VIRIDIS,
            marker_size=marker_size
        )


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def hist(data: List[float], bins: Union[int, List[float]] = 10, **kwargs) -> HistogramData:
    """
    Quick histogram creation
    
    Args:
        data: Input data
        bins: Number of bins or bin edges
        **kwargs: Additional histogram arguments
        
    Returns:
        HistogramData object
    """
    plotter = HistogramPlotter()
    return plotter.create_histogram(data, bins, **kwargs)


def contour(X: List[List[float]], Y: List[List[float]], Z: List[List[float]], **kwargs) -> ContourData:
    """
    Quick contour plot creation
    
    Args:
        X: X meshgrid
        Y: Y meshgrid
        Z: Z values
        **kwargs: Additional contour arguments
        
    Returns:
        ContourData object
    """
    plotter = ContourPlotter()
    return plotter.create_contour(X, Y, Z, **kwargs)


def contourf(X: List[List[float]], Y: List[List[float]], Z: List[List[float]], **kwargs) -> ContourData:
    """
    Quick filled contour plot creation
    
    Args:
        X: X meshgrid
        Y: Y meshgrid
        Z: Z values
        **kwargs: Additional contour arguments
        
    Returns:
        ContourData object with filled type
    """
    plotter = ContourPlotter()
    return plotter.create_contour(X, Y, Z, contour_type=ContourType.FILLED, **kwargs)


def heatmap(data: List[List[float]], **kwargs) -> HeatmapData:
    """
    Quick heatmap creation
    
    Args:
        data: 2D data array
        **kwargs: Additional heatmap arguments
        
    Returns:
        HeatmapData object
    """
    creator = HeatmapCreator()
    return creator.create_heatmap(data, **kwargs)


def surface(X: List[List[float]], Y: List[List[float]], Z: List[List[float]], **kwargs) -> Plot3DData:
    """
    Quick surface plot creation
    
    Args:
        X: X coordinates
        Y: Y coordinates
        Z: Z values
        **kwargs: Additional surface arguments
        
    Returns:
        Plot3DData object
    """
    plot3d = Plot3D()
    return plot3d.create_surface(X, Y, Z, **kwargs)


def wireframe(X: List[List[float]], Y: List[List[float]], Z: List[List[float]], **kwargs) -> Plot3DData:
    """
    Quick wireframe plot creation
    
    Args:
        X: X coordinates
        Y: Y coordinates
        Z: Z values
        **kwargs: Additional wireframe arguments
        
    Returns:
        Plot3DData object
    """
    plot3d = Plot3D()
    return plot3d.create_wireframe(X, Y, Z, **kwargs)
