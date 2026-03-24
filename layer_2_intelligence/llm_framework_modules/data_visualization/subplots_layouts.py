"""
Module 161: Subplots & Layouts

Provides comprehensive subplot and layout management functionality including:
- Subplot grids and flexible layouts
- Axis sharing and positioning
- Figure management and configuration
- GridSpec for complex layouts
- Layout optimization

Clinical-grade implementation following Matplotlib methodology.
"""

from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Dict, Any
from enum import Enum
import math


# ============================================================================
# ENUMERATIONS
# ============================================================================

class LayoutType(Enum):
    """Types of subplot layouts"""
    GRID = "grid"
    MOSAIC = "mosaic"
    CUSTOM = "custom"


class ConstrainedLayoutMode(Enum):
    """Layout constraint modes"""
    NONE = "none"
    TIGHT = "tight"
    CONSTRAINED = "constrained"


class ShareAxisMode(Enum):
    """Axis sharing modes for subplots"""
    NONE = "none"
    ALL = "all"
    ROW = "row"
    COL = "col"


class FigureFormat(Enum):
    """Supported figure output formats"""
    PNG = "png"
    SVG = "svg"
    PDF = "pdf"
    JPG = "jpg"
    EPS = "eps"


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class SubplotPosition:
    """Position and dimensions of a subplot"""
    row: int
    col: int
    rowspan: int = 1
    colspan: int = 1
    left: float = 0.0
    bottom: float = 0.0
    width: float = 1.0
    height: float = 1.0


@dataclass
class SubplotSpec:
    """Specification for a subplot"""
    position: SubplotPosition
    sharex: Optional[int] = None  # Index of subplot to share x-axis with
    sharey: Optional[int] = None  # Index of subplot to share y-axis with
    projection: str = "rectilinear"  # or "polar", "3d"
    aspect: str = "auto"  # or "equal"


@dataclass
class GridSpec:
    """Grid specification for subplot layout"""
    nrows: int
    ncols: int
    left: float = 0.125
    right: float = 0.9
    bottom: float = 0.11
    top: float = 0.88
    wspace: float = 0.2  # Width spacing between subplots
    hspace: float = 0.2  # Height spacing between subplots
    width_ratios: Optional[List[float]] = None
    height_ratios: Optional[List[float]] = None


@dataclass
class FigureProperties:
    """Properties of a figure"""
    figsize: Tuple[float, float] = (8.0, 6.0)  # Width, height in inches
    dpi: float = 100.0
    facecolor: str = "#ffffff"
    edgecolor: str = "#ffffff"
    frameon: bool = True
    tight_layout: bool = False
    constrained_layout: bool = False


@dataclass
class LayoutPadding:
    """Padding specifications for layout"""
    left: float = 0.125
    right: float = 0.9
    top: float = 0.88
    bottom: float = 0.11
    wspace: float = 0.2
    hspace: float = 0.2


# ============================================================================
# MAIN CLASSES
# ============================================================================

class SubplotManager:
    """
    Manages subplot creation and organization.
    
    Provides methods for creating subplot grids, accessing individual
    subplots, and managing subplot relationships.
    """
    
    def __init__(self):
        """Initialize subplot manager"""
        self.subplots: List[SubplotSpec] = []
        self.gridspec: Optional[GridSpec] = None
        self.current_subplot: int = 0
    
    def create_grid(
        self,
        nrows: int,
        ncols: int,
        sharex: ShareAxisMode = ShareAxisMode.NONE,
        sharey: ShareAxisMode = ShareAxisMode.NONE,
        **kwargs
    ) -> List[SubplotSpec]:
        """
        Create a grid of subplots.
        
        Args:
            nrows: Number of rows
            ncols: Number of columns
            sharex: X-axis sharing mode
            sharey: Y-axis sharing mode
            **kwargs: Additional GridSpec parameters
            
        Returns:
            List of subplot specifications
        """
        # Create gridspec
        self.gridspec = GridSpec(nrows=nrows, ncols=ncols, **kwargs)
        
        # Calculate normalized positions
        total_width = self.gridspec.right - self.gridspec.left
        total_height = self.gridspec.top - self.gridspec.bottom
        
        # Account for spacing
        width_ratios = self.gridspec.width_ratios or [1.0] * ncols
        height_ratios = self.gridspec.height_ratios or [1.0] * nrows
        
        total_width_ratio = sum(width_ratios)
        total_height_ratio = sum(height_ratios)
        
        # Calculate spacing
        total_wspace = self.gridspec.wspace * (ncols - 1) if ncols > 1 else 0
        total_hspace = self.gridspec.hspace * (nrows - 1) if nrows > 1 else 0
        
        available_width = total_width - total_wspace
        available_height = total_height - total_hspace
        
        # Create subplots
        self.subplots = []
        subplot_idx = 0
        
        for row in range(nrows):
            for col in range(ncols):
                # Calculate position
                width = (width_ratios[col] / total_width_ratio) * available_width
                height = (height_ratios[row] / total_height_ratio) * available_height
                
                # Calculate left position
                left = self.gridspec.left
                for c in range(col):
                    left += (width_ratios[c] / total_width_ratio) * available_width
                    left += self.gridspec.wspace
                
                # Calculate bottom position (from bottom of figure)
                bottom = self.gridspec.bottom
                for r in range(nrows - 1, row, -1):
                    bottom += (height_ratios[r] / total_height_ratio) * available_height
                    bottom += self.gridspec.hspace
                
                # Determine axis sharing
                sharex_idx = None
                sharey_idx = None
                
                if sharex == ShareAxisMode.ALL and subplot_idx > 0:
                    sharex_idx = 0
                elif sharex == ShareAxisMode.COL and row > 0:
                    sharex_idx = col
                elif sharex == ShareAxisMode.ROW and col > 0:
                    sharex_idx = subplot_idx - 1
                
                if sharey == ShareAxisMode.ALL and subplot_idx > 0:
                    sharey_idx = 0
                elif sharey == ShareAxisMode.COL and col > 0:
                    sharey_idx = subplot_idx - 1
                elif sharey == ShareAxisMode.ROW and row > 0:
                    sharey_idx = subplot_idx - ncols
                
                position = SubplotPosition(
                    row=row,
                    col=col,
                    left=left,
                    bottom=bottom,
                    width=width,
                    height=height
                )
                
                spec = SubplotSpec(
                    position=position,
                    sharex=sharex_idx,
                    sharey=sharey_idx
                )
                
                self.subplots.append(spec)
                subplot_idx += 1
        
        return self.subplots
    
    def get_subplot(self, row: int, col: int) -> Optional[SubplotSpec]:
        """
        Get subplot at specific grid position.
        
        Args:
            row: Row index
            col: Column index
            
        Returns:
            Subplot specification or None
        """
        if not self.gridspec:
            return None
        
        idx = row * self.gridspec.ncols + col
        if 0 <= idx < len(self.subplots):
            return self.subplots[idx]
        return None
    
    def get_subplot_by_index(self, index: int) -> Optional[SubplotSpec]:
        """
        Get subplot by linear index.
        
        Args:
            index: Subplot index
            
        Returns:
            Subplot specification or None
        """
        if 0 <= index < len(self.subplots):
            return self.subplots[index]
        return None
    
    def set_current(self, index: int) -> bool:
        """
        Set current active subplot.
        
        Args:
            index: Subplot index
            
        Returns:
            True if successful
        """
        if 0 <= index < len(self.subplots):
            self.current_subplot = index
            return True
        return False
    
    def next_subplot(self) -> Optional[SubplotSpec]:
        """
        Move to next subplot and return it.
        
        Returns:
            Next subplot specification or None
        """
        if self.current_subplot < len(self.subplots) - 1:
            self.current_subplot += 1
            return self.subplots[self.current_subplot]
        return None


class LayoutOptimizer:
    """
    Optimizes subplot layouts to prevent overlap and maximize space usage.
    
    Provides tight layout and constrained layout algorithms.
    """
    
    def __init__(self):
        """Initialize layout optimizer"""
        self.padding = LayoutPadding()
    
    def tight_layout(
        self,
        subplots: List[SubplotSpec],
        gridspec: GridSpec,
        pad: float = 1.08,
        w_pad: float = 3.0,
        h_pad: float = 3.0
    ) -> GridSpec:
        """
        Apply tight layout to minimize whitespace.
        
        Args:
            subplots: List of subplots
            gridspec: Current grid specification
            pad: Padding around figure
            w_pad: Width padding between subplots
            h_pad: Height padding between subplots
            
        Returns:
            Optimized GridSpec
        """
        # Calculate optimal spacing
        nrows = gridspec.nrows
        ncols = gridspec.ncols
        
        # Adjust margins
        new_left = 0.05 + (pad * 0.01)
        new_right = 0.95 - (pad * 0.01)
        new_bottom = 0.05 + (pad * 0.01)
        new_top = 0.95 - (pad * 0.01)
        
        # Adjust spacing between subplots
        new_wspace = w_pad * 0.02 if ncols > 1 else 0.0
        new_hspace = h_pad * 0.02 if nrows > 1 else 0.0
        
        return GridSpec(
            nrows=nrows,
            ncols=ncols,
            left=new_left,
            right=new_right,
            bottom=new_bottom,
            top=new_top,
            wspace=new_wspace,
            hspace=new_hspace,
            width_ratios=gridspec.width_ratios,
            height_ratios=gridspec.height_ratios
        )
    
    def constrained_layout(
        self,
        subplots: List[SubplotSpec],
        gridspec: GridSpec,
        w_pad: float = 0.04,
        h_pad: float = 0.04,
        wspace: float = 0.02,
        hspace: float = 0.02
    ) -> GridSpec:
        """
        Apply constrained layout for automatic spacing.
        
        Args:
            subplots: List of subplots
            gridspec: Current grid specification
            w_pad: Width padding (fraction of figure width)
            h_pad: Height padding (fraction of figure height)
            wspace: Width spacing between subplots
            hspace: Height spacing between subplots
            
        Returns:
            Optimized GridSpec
        """
        return GridSpec(
            nrows=gridspec.nrows,
            ncols=gridspec.ncols,
            left=w_pad,
            right=1.0 - w_pad,
            bottom=h_pad,
            top=1.0 - h_pad,
            wspace=wspace,
            hspace=hspace,
            width_ratios=gridspec.width_ratios,
            height_ratios=gridspec.height_ratios
        )
    
    def calculate_optimal_padding(
        self,
        nrows: int,
        ncols: int,
        has_titles: bool = True,
        has_labels: bool = True
    ) -> LayoutPadding:
        """
        Calculate optimal padding based on content.
        
        Args:
            nrows: Number of rows
            ncols: Number of columns
            has_titles: Whether subplots have titles
            has_labels: Whether subplots have axis labels
            
        Returns:
            Optimized padding specification
        """
        # Base padding
        left = 0.125 if has_labels else 0.05
        right = 0.9
        top = 0.88 if has_titles else 0.95
        bottom = 0.11 if has_labels else 0.05
        
        # Spacing increases with more subplots
        wspace = 0.2 + (ncols - 1) * 0.02 if ncols > 1 else 0.0
        hspace = 0.2 + (nrows - 1) * 0.02 if nrows > 1 else 0.0
        
        return LayoutPadding(
            left=left,
            right=right,
            top=top,
            bottom=bottom,
            wspace=min(wspace, 0.4),
            hspace=min(hspace, 0.4)
        )


class FigureManager:
    """
    Manages figure properties and operations.
    
    Handles figure size, DPI, colors, and export options.
    """
    
    def __init__(self):
        """Initialize figure manager"""
        self.properties = FigureProperties()
    
    def set_size(self, width: float, height: float) -> None:
        """
        Set figure size in inches.
        
        Args:
            width: Width in inches
            height: Height in inches
        """
        self.properties.figsize = (width, height)
    
    def set_dpi(self, dpi: float) -> None:
        """
        Set figure resolution.
        
        Args:
            dpi: Dots per inch
        """
        self.properties.dpi = dpi
    
    def get_size_pixels(self) -> Tuple[int, int]:
        """
        Get figure size in pixels.
        
        Returns:
            Width and height in pixels
        """
        width_px = int(self.properties.figsize[0] * self.properties.dpi)
        height_px = int(self.properties.figsize[1] * self.properties.dpi)
        return (width_px, height_px)
    
    def set_facecolor(self, color: str) -> None:
        """
        Set figure background color.
        
        Args:
            color: Color specification
        """
        self.properties.facecolor = color
    
    def set_edgecolor(self, color: str) -> None:
        """
        Set figure edge color.
        
        Args:
            color: Color specification
        """
        self.properties.edgecolor = color
    
    def enable_tight_layout(self) -> None:
        """Enable tight layout mode"""
        self.properties.tight_layout = True
        self.properties.constrained_layout = False
    
    def enable_constrained_layout(self) -> None:
        """Enable constrained layout mode"""
        self.properties.constrained_layout = True
        self.properties.tight_layout = False
    
    def disable_layout_engine(self) -> None:
        """Disable automatic layout"""
        self.properties.tight_layout = False
        self.properties.constrained_layout = False
    
    def get_aspect_ratio(self) -> float:
        """
        Calculate figure aspect ratio.
        
        Returns:
            Width/height ratio
        """
        return self.properties.figsize[0] / self.properties.figsize[1]
    
    def get_export_params(self, format: FigureFormat) -> Dict[str, Any]:
        """
        Get export parameters for specified format.
        
        Args:
            format: Output format
            
        Returns:
            Dictionary of export parameters
        """
        params = {
            "format": format.value,
            "dpi": self.properties.dpi,
            "facecolor": self.properties.facecolor,
            "edgecolor": self.properties.edgecolor
        }
        
        if format == FigureFormat.PNG:
            params["transparent"] = False
        elif format == FigureFormat.SVG:
            params["transparent"] = True
        elif format == FigureFormat.PDF:
            params["bbox_inches"] = "tight"
        
        return params


class GridSpecCreator:
    """
    Creates flexible grid specifications for complex layouts.
    
    Supports nested grids, variable subplot sizes, and custom arrangements.
    """
    
    def __init__(self):
        """Initialize grid spec creator"""
        self.gridspecs: List[GridSpec] = []
    
    def create_uniform_grid(
        self,
        nrows: int,
        ncols: int,
        **kwargs
    ) -> GridSpec:
        """
        Create uniform grid with equal-sized subplots.
        
        Args:
            nrows: Number of rows
            ncols: Number of columns
            **kwargs: Additional parameters
            
        Returns:
            GridSpec instance
        """
        gridspec = GridSpec(nrows=nrows, ncols=ncols, **kwargs)
        self.gridspecs.append(gridspec)
        return gridspec
    
    def create_variable_grid(
        self,
        nrows: int,
        ncols: int,
        width_ratios: List[float],
        height_ratios: List[float],
        **kwargs
    ) -> GridSpec:
        """
        Create grid with variable subplot sizes.
        
        Args:
            nrows: Number of rows
            ncols: Number of columns
            width_ratios: Relative widths of columns
            height_ratios: Relative heights of rows
            **kwargs: Additional parameters
            
        Returns:
            GridSpec instance
        """
        if len(width_ratios) != ncols:
            raise ValueError(f"width_ratios length ({len(width_ratios)}) must match ncols ({ncols})")
        if len(height_ratios) != nrows:
            raise ValueError(f"height_ratios length ({len(height_ratios)}) must match nrows ({nrows})")
        
        gridspec = GridSpec(
            nrows=nrows,
            ncols=ncols,
            width_ratios=width_ratios,
            height_ratios=height_ratios,
            **kwargs
        )
        self.gridspecs.append(gridspec)
        return gridspec
    
    def create_nested_grid(
        self,
        parent_gridspec: GridSpec,
        parent_row: int,
        parent_col: int,
        nrows: int,
        ncols: int
    ) -> GridSpec:
        """
        Create nested grid within a parent subplot.
        
        Args:
            parent_gridspec: Parent grid specification
            parent_row: Parent row index
            parent_col: Parent column index
            nrows: Number of rows in nested grid
            ncols: Number of columns in nested grid
            
        Returns:
            Nested GridSpec instance
        """
        # Calculate parent subplot bounds
        width_ratios = parent_gridspec.width_ratios or [1.0] * parent_gridspec.ncols
        height_ratios = parent_gridspec.height_ratios or [1.0] * parent_gridspec.nrows
        
        total_width_ratio = sum(width_ratios)
        total_height_ratio = sum(height_ratios)
        
        # Calculate parent position
        total_width = parent_gridspec.right - parent_gridspec.left
        total_height = parent_gridspec.top - parent_gridspec.bottom
        
        parent_width = (width_ratios[parent_col] / total_width_ratio) * total_width
        parent_height = (height_ratios[parent_row] / total_height_ratio) * total_height
        
        parent_left = parent_gridspec.left + sum(width_ratios[:parent_col]) / total_width_ratio * total_width
        parent_bottom = parent_gridspec.bottom + sum(height_ratios[parent_row+1:]) / total_height_ratio * total_height
        
        # Create nested gridspec
        nested_gridspec = GridSpec(
            nrows=nrows,
            ncols=ncols,
            left=parent_left,
            right=parent_left + parent_width,
            bottom=parent_bottom,
            top=parent_bottom + parent_height,
            wspace=0.1,
            hspace=0.1
        )
        
        self.gridspecs.append(nested_gridspec)
        return nested_gridspec
    
    def calculate_subplot_geometry(
        self,
        total_subplots: int,
        max_cols: Optional[int] = None
    ) -> Tuple[int, int]:
        """
        Calculate optimal grid geometry for given number of subplots.
        
        Args:
            total_subplots: Total number of subplots needed
            max_cols: Maximum columns (optional)
            
        Returns:
            (nrows, ncols) tuple
        """
        if total_subplots <= 0:
            return (0, 0)
        
        if max_cols:
            ncols = min(max_cols, total_subplots)
            nrows = math.ceil(total_subplots / ncols)
        else:
            # Try to create roughly square layout
            ncols = math.ceil(math.sqrt(total_subplots))
            nrows = math.ceil(total_subplots / ncols)
        
        return (nrows, ncols)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def subplots(
    nrows: int = 1,
    ncols: int = 1,
    sharex: ShareAxisMode = ShareAxisMode.NONE,
    sharey: ShareAxisMode = ShareAxisMode.NONE,
    figsize: Tuple[float, float] = (8.0, 6.0),
    **kwargs
) -> Tuple[FigureProperties, List[SubplotSpec]]:
    """
    Create figure and subplots.
    
    Args:
        nrows: Number of subplot rows
        ncols: Number of subplot columns
        sharex: X-axis sharing mode
        sharey: Y-axis sharing mode
        figsize: Figure size in inches
        **kwargs: Additional parameters
        
    Returns:
        Tuple of (figure properties, subplot list)
    """
    manager = SubplotManager()
    subplot_list = manager.create_grid(nrows, ncols, sharex, sharey, **kwargs)
    
    fig_props = FigureProperties(figsize=figsize)
    
    return (fig_props, subplot_list)


def subplot(nrows: int, ncols: int, index: int) -> SubplotSpec:
    """
    Add single subplot to figure.
    
    Args:
        nrows: Number of rows
        ncols: Number of columns
        index: Subplot index (1-based)
        
    Returns:
        Subplot specification
    """
    manager = SubplotManager()
    manager.create_grid(nrows, ncols)
    return manager.get_subplot_by_index(index - 1)


def figure(
    figsize: Tuple[float, float] = (8.0, 6.0),
    dpi: float = 100.0,
    facecolor: str = "#ffffff",
    edgecolor: str = "#ffffff",
    tight_layout: bool = False
) -> FigureProperties:
    """
    Create new figure.
    
    Args:
        figsize: Figure size (width, height) in inches
        dpi: Resolution in dots per inch
        facecolor: Background color
        edgecolor: Edge color
        tight_layout: Enable tight layout
        
    Returns:
        Figure properties
    """
    return FigureProperties(
        figsize=figsize,
        dpi=dpi,
        facecolor=facecolor,
        edgecolor=edgecolor,
        tight_layout=tight_layout
    )


def tight_layout(pad: float = 1.08, w_pad: float = 3.0, h_pad: float = 3.0) -> LayoutPadding:
    """
    Apply tight layout to current figure.
    
    Args:
        pad: Padding around figure
        w_pad: Width padding between subplots
        h_pad: Height padding between subplots
        
    Returns:
        Layout padding specification
    """
    optimizer = LayoutOptimizer()
    # Return padding directly since we don't have actual subplots
    return LayoutPadding(
        left=0.05 + (pad * 0.01),
        right=0.95 - (pad * 0.01),
        bottom=0.05 + (pad * 0.01),
        top=0.95 - (pad * 0.01),
        wspace=w_pad * 0.02,
        hspace=h_pad * 0.02
    )


def gridspec(
    nrows: int,
    ncols: int,
    width_ratios: Optional[List[float]] = None,
    height_ratios: Optional[List[float]] = None,
    **kwargs
) -> GridSpec:
    """
    Create grid specification.
    
    Args:
        nrows: Number of rows
        ncols: Number of columns
        width_ratios: Relative column widths
        height_ratios: Relative row heights
        **kwargs: Additional GridSpec parameters
        
    Returns:
        GridSpec instance
    """
    creator = GridSpecCreator()
    if width_ratios or height_ratios:
        return creator.create_variable_grid(
            nrows, ncols,
            width_ratios or [1.0] * ncols,
            height_ratios or [1.0] * nrows,
            **kwargs
        )
    else:
        return creator.create_uniform_grid(nrows, ncols, **kwargs)
