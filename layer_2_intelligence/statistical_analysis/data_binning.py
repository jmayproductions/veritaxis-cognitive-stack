"""
Module 169: Data Binning & Discretization

Provides functionality for binning continuous data into discrete intervals.
Implements fixed interval binning, quantile-based binning, and categorical encoding.
"""

from typing import List, Union, Optional, Tuple, Dict, Any
from enum import Enum
from dataclasses import dataclass
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from core.intelligence.data_manipulation.data_structures import Series, DataFrame


# ============================================================================
# ENUMERATIONS
# ============================================================================

class BinningStrategy(Enum):
    """Strategy for creating bins"""
    FIXED = "fixed"  # Fixed width bins
    QUANTILE = "quantile"  # Equal frequency bins
    CUSTOM = "custom"  # Custom bin edges


class LabelType(Enum):
    """Type of labels for bins"""
    INDEX = "index"  # 0, 1, 2, ...
    INTERVAL = "interval"  # (0, 10], (10, 20], ...
    CUSTOM = "custom"  # User-provided labels


class EdgeInclusion(Enum):
    """Which edge of interval to include"""
    LEFT = "left"  # [a, b)
    RIGHT = "right"  # (a, b]


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class BinInfo:
    """Information about a binning operation"""
    edges: List[float]
    labels: List[str]
    counts: List[int]
    strategy: BinningStrategy
    n_bins: int


# ============================================================================
# BINNING OPERATIONS
# ============================================================================

class Binning:
    """
    Fixed interval and quantile-based binning operations.
    """
    
    @staticmethod
    def cut(
        data: Union[List[float], Series],
        bins: Union[int, List[float]],
        labels: Optional[List[str]] = None,
        include_edge: EdgeInclusion = EdgeInclusion.RIGHT,
        include_lowest: bool = True
    ) -> Tuple[List[str], BinInfo]:
        """
        Bin values into discrete intervals.
        
        Args:
            data: Values to bin
            bins: Number of equal-width bins or list of bin edges
            labels: Labels for bins (None for default)
            include_edge: Which edge to include (left or right)
            include_lowest: Whether to include lowest value
            
        Returns:
            Tuple of (binned labels, bin info)
        """
        values = data.values if isinstance(data, Series) else data
        
        # Determine bin edges
        if isinstance(bins, int):
            # Create equal-width bins
            min_val = min(values)
            max_val = max(values)
            width = (max_val - min_val) / bins
            edges = [min_val + i * width for i in range(bins + 1)]
            n_bins = bins
        else:
            # Use provided edges
            edges = sorted(bins)
            n_bins = len(edges) - 1
        
        # Create default labels if not provided
        if labels is None:
            if include_edge == EdgeInclusion.RIGHT:
                labels = [f"({edges[i]:.2f}, {edges[i+1]:.2f}]" for i in range(n_bins)]
            else:
                labels = [f"[{edges[i]:.2f}, {edges[i+1]:.2f})" for i in range(n_bins)]
        
        # Bin the data
        binned = []
        counts = [0] * n_bins
        
        for val in values:
            bin_idx = Binning._find_bin(
                val, edges, include_edge, include_lowest
            )
            if bin_idx is not None:
                binned.append(labels[bin_idx])
                counts[bin_idx] += 1
            else:
                binned.append("NaN")
        
        # Create bin info
        info = BinInfo(
            edges=edges,
            labels=labels,
            counts=counts,
            strategy=BinningStrategy.FIXED,
            n_bins=n_bins
        )
        
        return binned, info
    
    @staticmethod
    def qcut(
        data: Union[List[float], Series],
        q: Union[int, List[float]],
        labels: Optional[List[str]] = None,
        duplicates: str = "raise"
    ) -> Tuple[List[str], BinInfo]:
        """
        Quantile-based discretization (equal-frequency bins).
        
        Args:
            data: Values to bin
            q: Number of quantiles or list of quantile values (0-1)
            labels: Labels for bins
            duplicates: How to handle duplicate edges ("raise" or "drop")
            
        Returns:
            Tuple of (binned labels, bin info)
        """
        values = data.values if isinstance(data, Series) else data
        sorted_vals = sorted(values)
        n = len(sorted_vals)
        
        # Determine quantile edges
        if isinstance(q, int):
            # Create equal-frequency bins
            quantiles = [i / q for i in range(q + 1)]
            n_bins = q
        else:
            # Use provided quantiles
            quantiles = sorted([0.0] + list(q) + [1.0])
            # Remove duplicates
            seen = set()
            quantiles = [x for x in quantiles if not (x in seen or seen.add(x))]
            n_bins = len(quantiles) - 1
        
        # Calculate edges from quantiles
        edges = []
        for quant in quantiles:
            if quant == 0:
                edges.append(sorted_vals[0])
            elif quant == 1:
                edges.append(sorted_vals[-1])
            else:
                idx = int(quant * (n - 1))
                edges.append(sorted_vals[idx])
        
        # Handle duplicate edges
        if len(set(edges)) < len(edges):
            if duplicates == "raise":
                raise ValueError("Bin edges are not unique. Try fewer bins or duplicates='drop'")
            else:
                # Remove duplicate edges
                unique_edges = [edges[0]]
                for e in edges[1:]:
                    if e > unique_edges[-1]:
                        unique_edges.append(e)
                edges = unique_edges
                n_bins = len(edges) - 1
        
        # Create default labels if not provided
        if labels is None:
            labels = [f"Q{i+1}" for i in range(n_bins)]
        
        # Bin the data
        binned = []
        counts = [0] * n_bins
        
        for val in values:
            bin_idx = Binning._find_bin(val, edges, EdgeInclusion.RIGHT, True)
            if bin_idx is not None:
                binned.append(labels[bin_idx])
                counts[bin_idx] += 1
            else:
                binned.append("NaN")
        
        # Create bin info
        info = BinInfo(
            edges=edges,
            labels=labels,
            counts=counts,
            strategy=BinningStrategy.QUANTILE,
            n_bins=n_bins
        )
        
        return binned, info
    
    @staticmethod
    def _find_bin(
        value: float,
        edges: List[float],
        include_edge: EdgeInclusion,
        include_lowest: bool
    ) -> Optional[int]:
        """
        Find which bin a value belongs to.
        
        Args:
            value: Value to bin
            edges: Bin edges
            include_edge: Which edge to include
            include_lowest: Whether to include lowest value
            
        Returns:
            Bin index or None if out of range
        """
        n_bins = len(edges) - 1
        
        # Handle values outside range
        if value < edges[0] or value > edges[-1]:
            return None
        
        # Find the bin - iterate in reverse to handle boundaries correctly
        # This ensures that boundary values go to the higher bin
        if include_edge == EdgeInclusion.RIGHT:
            # (left, right] - right boundary is included
            for i in range(n_bins - 1, -1, -1):
                left = edges[i]
                right = edges[i + 1]
                
                if i == 0 and include_lowest:
                    # First bin includes both edges [left, right]
                    if left <= value <= right:
                        return i
                else:
                    # Other bins: (left, right]
                    if left < value <= right:
                        return i
        else:
            # [left, right) - left boundary is included
            for i in range(n_bins):
                left = edges[i]
                right = edges[i + 1]
                
                if i == n_bins - 1:
                    # Last bin includes both edges [left, right]
                    if left <= value <= right:
                        return i
                else:
                    # Other bins: [left, right)
                    if left <= value < right:
                        return i
        
        return None


# ============================================================================
# CATEGORICAL ENCODING
# ============================================================================

class CategoricalEncoder:
    """
    Encode categorical variables.
    """
    
    @staticmethod
    def label_encode(
        data: Union[List[Any], Series],
        mapping: Optional[Dict[Any, int]] = None
    ) -> Tuple[List[int], Dict[Any, int]]:
        """
        Encode labels as integers.
        
        Args:
            data: Categorical values
            mapping: Existing category->index mapping (None to create new)
            
        Returns:
            Tuple of (encoded values, mapping)
        """
        values = data.values if isinstance(data, Series) else data
        
        # Create mapping if not provided
        if mapping is None:
            unique = sorted(set(values), key=str)
            mapping = {val: idx for idx, val in enumerate(unique)}
        
        # Encode values
        encoded = [mapping.get(val, -1) for val in values]
        
        return encoded, mapping
    
    @staticmethod
    def one_hot_encode(
        data: Union[List[Any], Series],
        categories: Optional[List[Any]] = None
    ) -> Tuple[List[List[int]], List[Any]]:
        """
        One-hot encode categorical variables.
        
        Args:
            data: Categorical values
            categories: List of categories (None to infer from data)
            
        Returns:
            Tuple of (encoded matrix, categories)
        """
        values = data.values if isinstance(data, Series) else data
        
        # Determine categories
        if categories is None:
            categories = sorted(set(values), key=str)
        
        # Create mapping
        cat_to_idx = {cat: idx for idx, cat in enumerate(categories)}
        
        # Encode values
        encoded = []
        for val in values:
            row = [0] * len(categories)
            if val in cat_to_idx:
                row[cat_to_idx[val]] = 1
            encoded.append(row)
        
        return encoded, categories
    
    @staticmethod
    def ordinal_encode(
        data: Union[List[Any], Series],
        order: List[Any]
    ) -> List[int]:
        """
        Encode ordinal variables with specified order.
        
        Args:
            data: Categorical values
            order: Ordered list of categories (low to high)
            
        Returns:
            Encoded values
        """
        values = data.values if isinstance(data, Series) else data
        
        # Create mapping
        mapping = {cat: idx for idx, cat in enumerate(order)}
        
        # Encode values
        encoded = [mapping.get(val, -1) for val in values]
        
        return encoded


# ============================================================================
# FREQUENCY ANALYSIS
# ============================================================================

class FrequencyAnalyzer:
    """
    Analyze frequency distributions of binned data.
    """
    
    @staticmethod
    def value_counts(
        data: Union[List[Any], Series],
        normalize: bool = False,
        sort: bool = True,
        ascending: bool = False
    ) -> Dict[Any, Union[int, float]]:
        """
        Count occurrences of unique values.
        
        Args:
            data: Values to count
            normalize: Return proportions instead of counts
            sort: Sort by frequency
            ascending: Sort order
            
        Returns:
            Dictionary of value->count/proportion
        """
        values = data.values if isinstance(data, Series) else data
        
        # Count values
        counts = {}
        for val in values:
            counts[val] = counts.get(val, 0) + 1
        
        # Normalize if requested
        if normalize:
            total = len(values)
            counts = {k: v / total for k, v in counts.items()}
        
        # Sort if requested
        if sort:
            counts = dict(sorted(counts.items(), key=lambda x: x[1], reverse=not ascending))
        
        return counts
    
    @staticmethod
    def frequency_table(
        data: Union[List[Any], Series],
        bins: Optional[int] = None
    ) -> Dict[str, List[Union[str, int, float]]]:
        """
        Create frequency table with counts and proportions.
        
        Args:
            data: Values to analyze
            bins: Number of bins for continuous data (None for categorical)
            
        Returns:
            Dictionary with 'category', 'count', 'proportion', 'cumulative'
        """
        values = data.values if isinstance(data, Series) else data
        
        # Bin continuous data if requested
        if bins is not None:
            binned, _ = Binning.cut(values, bins)
            values = binned
        
        # Get counts
        counts = FrequencyAnalyzer.value_counts(values, normalize=False, sort=True)
        total = sum(counts.values())
        
        # Build table
        categories = []
        count_list = []
        proportions = []
        cumulative = []
        
        cum_count = 0
        for cat, count in counts.items():
            categories.append(cat)
            count_list.append(count)
            prop = count / total
            proportions.append(prop)
            cum_count += count
            cumulative.append(cum_count / total)
        
        return {
            'category': categories,
            'count': count_list,
            'proportion': proportions,
            'cumulative': cumulative
        }
    
    @staticmethod
    def mode(data: Union[List[Any], Series]) -> Tuple[Any, int]:
        """
        Find most frequent value.
        
        Args:
            data: Values to analyze
            
        Returns:
            Tuple of (mode value, count)
        """
        counts = FrequencyAnalyzer.value_counts(data, normalize=False, sort=True)
        
        if not counts:
            return None, 0
        
        mode_val = next(iter(counts))
        mode_count = counts[mode_val]
        
        return mode_val, mode_count


# ============================================================================
# DISCRETIZATION STRATEGIES
# ============================================================================

class DiscretizationStrategy:
    """
    Advanced discretization strategies.
    """
    
    @staticmethod
    def equal_width(
        data: Union[List[float], Series],
        n_bins: int
    ) -> Tuple[List[str], BinInfo]:
        """
        Equal-width binning.
        
        Args:
            data: Values to bin
            n_bins: Number of bins
            
        Returns:
            Tuple of (binned labels, bin info)
        """
        return Binning.cut(data, n_bins)
    
    @staticmethod
    def equal_frequency(
        data: Union[List[float], Series],
        n_bins: int
    ) -> Tuple[List[str], BinInfo]:
        """
        Equal-frequency binning.
        
        Args:
            data: Values to bin
            n_bins: Number of bins
            
        Returns:
            Tuple of (binned labels, bin info)
        """
        return Binning.qcut(data, n_bins, duplicates="drop")
    
    @staticmethod
    def custom_edges(
        data: Union[List[float], Series],
        edges: List[float],
        labels: Optional[List[str]] = None
    ) -> Tuple[List[str], BinInfo]:
        """
        Custom bin edges.
        
        Args:
            data: Values to bin
            edges: Custom bin edges
            labels: Labels for bins
            
        Returns:
            Tuple of (binned labels, bin info)
        """
        return Binning.cut(data, edges, labels=labels)
    
    @staticmethod
    def percentile_based(
        data: Union[List[float], Series],
        percentiles: List[float]
    ) -> Tuple[List[str], BinInfo]:
        """
        Bin based on percentiles.
        
        Args:
            data: Values to bin
            percentiles: Percentile cutpoints (0-100)
            
        Returns:
            Tuple of (binned labels, bin info)
        """
        # Convert percentiles to quantiles
        quantiles = [p / 100.0 for p in percentiles]
        return Binning.qcut(data, quantiles, duplicates="drop")


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def cut(
    data: Union[List[float], Series],
    bins: Union[int, List[float]],
    labels: Optional[List[str]] = None
) -> List[str]:
    """
    Bin values into discrete intervals.
    
    Args:
        data: Values to bin
        bins: Number of bins or bin edges
        labels: Labels for bins
        
    Returns:
        Binned labels
    """
    binned, _ = Binning.cut(data, bins, labels=labels)
    return binned


def qcut(
    data: Union[List[float], Series],
    q: Union[int, List[float]],
    labels: Optional[List[str]] = None
) -> List[str]:
    """
    Quantile-based discretization.
    
    Args:
        data: Values to bin
        q: Number of quantiles or quantile values
        labels: Labels for bins
        
    Returns:
        Binned labels
    """
    binned, _ = Binning.qcut(data, q, labels=labels, duplicates="drop")
    return binned


def value_counts(
    data: Union[List[Any], Series],
    normalize: bool = False
) -> Dict[Any, Union[int, float]]:
    """
    Count occurrences of unique values.
    
    Args:
        data: Values to count
        normalize: Return proportions instead of counts
        
    Returns:
        Dictionary of value->count/proportion
    """
    return FrequencyAnalyzer.value_counts(data, normalize=normalize)


def label_encode(data: Union[List[Any], Series]) -> List[int]:
    """
    Encode labels as integers.
    
    Args:
        data: Categorical values
        
    Returns:
        Encoded values
    """
    encoded, _ = CategoricalEncoder.label_encode(data)
    return encoded


def one_hot_encode(data: Union[List[Any], Series]) -> List[List[int]]:
    """
    One-hot encode categorical variables.
    
    Args:
        data: Categorical values
        
    Returns:
        Encoded matrix
    """
    encoded, _ = CategoricalEncoder.one_hot_encode(data)
    return encoded
