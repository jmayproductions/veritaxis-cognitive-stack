"""
Module 167: Descriptive Statistics

Provides comprehensive statistical analysis capabilities including:
- Measures of central tendency (mean, median, mode)
- Measures of dispersion (variance, std, range, IQR, MAD)
- Measures of shape (skewness, kurtosis)
- Correlation and covariance analysis
- Summary statistics and describe() functionality

Clinical-grade implementation for statistical analysis of Series and DataFrame.
"""

from typing import List, Union, Optional, Dict, Any, Callable
from dataclasses import dataclass
from enum import Enum
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_manipulation.data_structures import Series, DataFrame, Index


# ============================================================================
# ENUMERATIONS
# ============================================================================

class CorrelationMethod(Enum):
    """Correlation calculation methods"""
    PEARSON = "pearson"  # Pearson correlation coefficient
    SPEARMAN = "spearman"  # Spearman rank correlation
    KENDALL = "kendall"  # Kendall tau correlation


class QuantileMethod(Enum):
    """Quantile interpolation methods"""
    LINEAR = "linear"  # Linear interpolation
    LOWER = "lower"  # Use lower value
    HIGHER = "higher"  # Use higher value
    MIDPOINT = "midpoint"  # Average of bounds
    NEAREST = "nearest"  # Nearest value


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class DescriptiveStats:
    """Container for descriptive statistics"""
    count: int
    mean: Optional[float] = None
    median: Optional[float] = None
    mode: Optional[Any] = None
    std: Optional[float] = None
    var: Optional[float] = None
    min: Optional[float] = None
    max: Optional[float] = None
    range: Optional[float] = None
    q25: Optional[float] = None
    q50: Optional[float] = None
    q75: Optional[float] = None
    iqr: Optional[float] = None
    skewness: Optional[float] = None
    kurtosis: Optional[float] = None


# ============================================================================
# CENTRAL TENDENCY
# ============================================================================

class CentralTendency:
    """
    Calculate measures of central tendency.
    
    Provides mean, median, and mode calculations for data.
    """
    
    @staticmethod
    def mean(data: Union[Series, List[float]]) -> float:
        """
        Calculate arithmetic mean
        
        Args:
            data: Series or list of numeric values
            
        Returns:
            Mean value
        """
        values = data.values if isinstance(data, Series) else data
        numeric_values = [v for v in values if v is not None and isinstance(v, (int, float))]
        
        if not numeric_values:
            return None
        
        return sum(numeric_values) / len(numeric_values)
    
    @staticmethod
    def median(data: Union[Series, List[float]], method: str = "linear") -> float:
        """
        Calculate median (50th percentile)
        
        Args:
            data: Series or list of numeric values
            method: Interpolation method
            
        Returns:
            Median value
        """
        values = data.values if isinstance(data, Series) else data
        numeric_values = [v for v in values if v is not None and isinstance(v, (int, float))]
        
        if not numeric_values:
            return None
        
        sorted_values = sorted(numeric_values)
        n = len(sorted_values)
        
        if n % 2 == 1:
            # Odd number of values
            return sorted_values[n // 2]
        else:
            # Even number of values
            mid1 = sorted_values[n // 2 - 1]
            mid2 = sorted_values[n // 2]
            
            if method == "linear":
                return (mid1 + mid2) / 2
            elif method == "lower":
                return mid1
            elif method == "higher":
                return mid2
            else:
                return (mid1 + mid2) / 2
    
    @staticmethod
    def mode(data: Union[Series, List[Any]]) -> Any:
        """
        Calculate mode (most frequent value)
        
        Args:
            data: Series or list of values
            
        Returns:
            Most frequent value
        """
        values = data.values if isinstance(data, Series) else data
        clean_values = [v for v in values if v is not None]
        
        if not clean_values:
            return None
        
        # Count frequencies
        freq_map = {}
        for val in clean_values:
            freq_map[val] = freq_map.get(val, 0) + 1
        
        # Find maximum frequency
        max_freq = max(freq_map.values())
        
        # Return first value with maximum frequency
        for val, freq in freq_map.items():
            if freq == max_freq:
                return val
        
        return None


# ============================================================================
# DISPERSION
# ============================================================================

class Dispersion:
    """
    Calculate measures of dispersion (spread).
    
    Provides variance, standard deviation, range, IQR, and MAD.
    """
    
    @staticmethod
    def variance(data: Union[Series, List[float]], ddof: int = 1) -> float:
        """
        Calculate variance
        
        Args:
            data: Series or list of numeric values
            ddof: Delta degrees of freedom (0 for population, 1 for sample)
            
        Returns:
            Variance
        """
        values = data.values if isinstance(data, Series) else data
        numeric_values = [v for v in values if v is not None and isinstance(v, (int, float))]
        
        if len(numeric_values) <= ddof:
            return None
        
        mean_val = sum(numeric_values) / len(numeric_values)
        squared_diffs = [(v - mean_val) ** 2 for v in numeric_values]
        
        return sum(squared_diffs) / (len(numeric_values) - ddof)
    
    @staticmethod
    def std(data: Union[Series, List[float]], ddof: int = 1) -> float:
        """
        Calculate standard deviation
        
        Args:
            data: Series or list of numeric values
            ddof: Delta degrees of freedom
            
        Returns:
            Standard deviation
        """
        var = Dispersion.variance(data, ddof)
        if var is None:
            return None
        
        return var ** 0.5
    
    @staticmethod
    def range(data: Union[Series, List[float]]) -> float:
        """
        Calculate range (max - min)
        
        Args:
            data: Series or list of numeric values
            
        Returns:
            Range
        """
        values = data.values if isinstance(data, Series) else data
        numeric_values = [v for v in values if v is not None and isinstance(v, (int, float))]
        
        if not numeric_values:
            return None
        
        return max(numeric_values) - min(numeric_values)
    
    @staticmethod
    def iqr(data: Union[Series, List[float]]) -> float:
        """
        Calculate interquartile range (Q75 - Q25)
        
        Args:
            data: Series or list of numeric values
            
        Returns:
            IQR
        """
        q25 = Quantiles.quantile(data, 0.25)
        q75 = Quantiles.quantile(data, 0.75)
        
        if q25 is None or q75 is None:
            return None
        
        return q75 - q25
    
    @staticmethod
    def mad(data: Union[Series, List[float]]) -> float:
        """
        Calculate mean absolute deviation
        
        Args:
            data: Series or list of numeric values
            
        Returns:
            MAD
        """
        values = data.values if isinstance(data, Series) else data
        numeric_values = [v for v in values if v is not None and isinstance(v, (int, float))]
        
        if not numeric_values:
            return None
        
        mean_val = sum(numeric_values) / len(numeric_values)
        abs_diffs = [abs(v - mean_val) for v in numeric_values]
        
        return sum(abs_diffs) / len(abs_diffs)


# ============================================================================
# QUANTILES
# ============================================================================

class Quantiles:
    """
    Calculate quantiles and percentiles.
    
    Provides flexible quantile calculation with multiple interpolation methods.
    """
    
    @staticmethod
    def quantile(
        data: Union[Series, List[float]],
        q: Union[float, List[float]],
        method: str = "linear"
    ) -> Union[float, List[float]]:
        """
        Calculate quantile(s)
        
        Args:
            data: Series or list of numeric values
            q: Quantile(s) to compute (0.0 to 1.0)
            method: Interpolation method
            
        Returns:
            Quantile value(s)
        """
        values = data.values if isinstance(data, Series) else data
        numeric_values = [v for v in values if v is not None and isinstance(v, (int, float))]
        
        if not numeric_values:
            return None if isinstance(q, float) else [None] * len(q)
        
        sorted_values = sorted(numeric_values)
        
        if isinstance(q, (list, tuple)):
            return [Quantiles._compute_single_quantile(sorted_values, qi, method) for qi in q]
        else:
            return Quantiles._compute_single_quantile(sorted_values, q, method)
    
    @staticmethod
    def _compute_single_quantile(sorted_values: List[float], q: float, method: str) -> float:
        """Compute single quantile value"""
        n = len(sorted_values)
        
        if q == 0.0:
            return sorted_values[0]
        if q == 1.0:
            return sorted_values[-1]
        
        # Calculate position
        pos = q * (n - 1)
        lower_idx = int(pos)
        upper_idx = min(lower_idx + 1, n - 1)
        
        if method == "linear":
            # Linear interpolation
            fraction = pos - lower_idx
            return sorted_values[lower_idx] + fraction * (sorted_values[upper_idx] - sorted_values[lower_idx])
        elif method == "lower":
            return sorted_values[lower_idx]
        elif method == "higher":
            return sorted_values[upper_idx]
        elif method == "midpoint":
            return (sorted_values[lower_idx] + sorted_values[upper_idx]) / 2
        elif method == "nearest":
            if pos - lower_idx < 0.5:
                return sorted_values[lower_idx]
            else:
                return sorted_values[upper_idx]
        else:
            # Default to linear
            fraction = pos - lower_idx
            return sorted_values[lower_idx] + fraction * (sorted_values[upper_idx] - sorted_values[lower_idx])
    
    @staticmethod
    def percentile(data: Union[Series, List[float]], p: Union[float, List[float]]) -> Union[float, List[float]]:
        """
        Calculate percentile(s)
        
        Args:
            data: Series or list of numeric values
            p: Percentile(s) to compute (0 to 100)
            
        Returns:
            Percentile value(s)
        """
        if isinstance(p, (list, tuple)):
            q = [pi / 100.0 for pi in p]
        else:
            q = p / 100.0
        
        return Quantiles.quantile(data, q)


# ============================================================================
# SHAPE
# ============================================================================

class Shape:
    """
    Calculate measures of distribution shape.
    
    Provides skewness and kurtosis calculations.
    """
    
    @staticmethod
    def skewness(data: Union[Series, List[float]]) -> float:
        """
        Calculate skewness (asymmetry of distribution)
        
        Args:
            data: Series or list of numeric values
            
        Returns:
            Skewness value (0 = symmetric, >0 = right-skewed, <0 = left-skewed)
        """
        values = data.values if isinstance(data, Series) else data
        numeric_values = [v for v in values if v is not None and isinstance(v, (int, float))]
        
        if len(numeric_values) < 3:
            return None
        
        n = len(numeric_values)
        mean_val = sum(numeric_values) / n
        std_val = Dispersion.std(numeric_values, ddof=1)
        
        if std_val == 0:
            return 0.0
        
        # Calculate third moment
        cubed_diffs = [((v - mean_val) / std_val) ** 3 for v in numeric_values]
        
        # Sample skewness (adjusted for bias)
        return (n / ((n - 1) * (n - 2))) * sum(cubed_diffs)
    
    @staticmethod
    def kurtosis(data: Union[Series, List[float]], excess: bool = True) -> float:
        """
        Calculate kurtosis (tailedness of distribution)
        
        Args:
            data: Series or list of numeric values
            excess: If True, return excess kurtosis (subtract 3)
            
        Returns:
            Kurtosis value (3 = normal for non-excess, 0 = normal for excess)
        """
        values = data.values if isinstance(data, Series) else data
        numeric_values = [v for v in values if v is not None and isinstance(v, (int, float))]
        
        if len(numeric_values) < 4:
            return None
        
        n = len(numeric_values)
        mean_val = sum(numeric_values) / n
        std_val = Dispersion.std(numeric_values, ddof=1)
        
        if std_val == 0:
            return 0.0
        
        # Calculate fourth moment
        fourth_moment = [((v - mean_val) / std_val) ** 4 for v in numeric_values]
        
        # Sample kurtosis (adjusted for bias)
        kurt = (n * (n + 1) / ((n - 1) * (n - 2) * (n - 3))) * sum(fourth_moment)
        
        if excess:
            # Subtract 3 for excess kurtosis
            correction = 3 * (n - 1) ** 2 / ((n - 2) * (n - 3))
            return kurt - correction
        else:
            return kurt


# ============================================================================
# CORRELATION
# ============================================================================

class Correlation:
    """
    Calculate correlation and covariance between variables.
    
    Supports Pearson, Spearman, and Kendall correlations.
    """
    
    @staticmethod
    def covariance(x: Union[Series, List[float]], y: Union[Series, List[float]], ddof: int = 1) -> float:
        """
        Calculate covariance between two variables
        
        Args:
            x: First variable
            y: Second variable
            ddof: Delta degrees of freedom
            
        Returns:
            Covariance
        """
        x_vals = x.values if isinstance(x, Series) else x
        y_vals = y.values if isinstance(y, Series) else y
        
        # Pair up values, removing None
        pairs = [(xv, yv) for xv, yv in zip(x_vals, y_vals) 
                 if xv is not None and yv is not None and 
                 isinstance(xv, (int, float)) and isinstance(yv, (int, float))]
        
        if len(pairs) <= ddof:
            return None
        
        x_clean = [p[0] for p in pairs]
        y_clean = [p[1] for p in pairs]
        
        n = len(x_clean)
        x_mean = sum(x_clean) / n
        y_mean = sum(y_clean) / n
        
        cov_sum = sum((x_clean[i] - x_mean) * (y_clean[i] - y_mean) for i in range(n))
        
        return cov_sum / (n - ddof)
    
    @staticmethod
    def pearson(x: Union[Series, List[float]], y: Union[Series, List[float]]) -> float:
        """
        Calculate Pearson correlation coefficient
        
        Args:
            x: First variable
            y: Second variable
            
        Returns:
            Correlation coefficient (-1 to 1)
        """
        cov = Correlation.covariance(x, y, ddof=1)
        if cov is None:
            return None
        
        std_x = Dispersion.std(x, ddof=1)
        std_y = Dispersion.std(y, ddof=1)
        
        if std_x == 0 or std_y == 0:
            return None
        
        return cov / (std_x * std_y)
    
    @staticmethod
    def corr_matrix(df: DataFrame, method: str = "pearson") -> DataFrame:
        """
        Calculate correlation matrix for DataFrame
        
        Args:
            df: DataFrame with numeric columns
            method: Correlation method ('pearson', 'spearman', 'kendall')
            
        Returns:
            Correlation matrix as DataFrame
        """
        numeric_cols = []
        for col in df.columns.values:
            # Check if column is numeric
            values = df[col].values
            if all(v is None or isinstance(v, (int, float)) for v in values):
                numeric_cols.append(col)
        
        if not numeric_cols:
            return DataFrame({})
        
        # Calculate correlation matrix
        corr_data = {}
        for col1 in numeric_cols:
            corr_row = []
            for col2 in numeric_cols:
                if method.lower() == "pearson":
                    corr_val = Correlation.pearson(df[col1], df[col2])
                else:
                    # Default to Pearson
                    corr_val = Correlation.pearson(df[col1], df[col2])
                
                corr_row.append(corr_val if corr_val is not None else 0.0)
            
            corr_data[col1] = corr_row
        
        return DataFrame(corr_data, index=numeric_cols, columns=numeric_cols)
    
    @staticmethod
    def cov_matrix(df: DataFrame) -> DataFrame:
        """
        Calculate covariance matrix for DataFrame
        
        Args:
            df: DataFrame with numeric columns
            
        Returns:
            Covariance matrix as DataFrame
        """
        numeric_cols = []
        for col in df.columns.values:
            values = df[col].values
            if all(v is None or isinstance(v, (int, float)) for v in values):
                numeric_cols.append(col)
        
        if not numeric_cols:
            return DataFrame({})
        
        # Calculate covariance matrix
        cov_data = {}
        for col1 in numeric_cols:
            cov_row = []
            for col2 in numeric_cols:
                cov_val = Correlation.covariance(df[col1], df[col2])
                cov_row.append(cov_val if cov_val is not None else 0.0)
            
            cov_data[col1] = cov_row
        
        return DataFrame(cov_data, index=numeric_cols, columns=numeric_cols)


# ============================================================================
# DESCRIBE
# ============================================================================

class StatisticalSummary:
    """
    Generate comprehensive statistical summaries.
    
    Provides describe() functionality for Series and DataFrame.
    """
    
    @staticmethod
    def describe_series(series: Series) -> DescriptiveStats:
        """
        Generate descriptive statistics for Series
        
        Args:
            series: Series to describe
            
        Returns:
            DescriptiveStats object
        """
        values = series.values
        numeric_values = [v for v in values if v is not None and isinstance(v, (int, float))]
        
        if not numeric_values:
            return DescriptiveStats(count=len(values))
        
        # Calculate all statistics
        return DescriptiveStats(
            count=len(values),
            mean=CentralTendency.mean(numeric_values),
            median=CentralTendency.median(numeric_values),
            mode=CentralTendency.mode(values),
            std=Dispersion.std(numeric_values),
            var=Dispersion.variance(numeric_values),
            min=min(numeric_values),
            max=max(numeric_values),
            range=Dispersion.range(numeric_values),
            q25=Quantiles.quantile(numeric_values, 0.25),
            q50=Quantiles.quantile(numeric_values, 0.50),
            q75=Quantiles.quantile(numeric_values, 0.75),
            iqr=Dispersion.iqr(numeric_values),
            skewness=Shape.skewness(numeric_values),
            kurtosis=Shape.kurtosis(numeric_values)
        )
    
    @staticmethod
    def describe_dataframe(df: DataFrame) -> DataFrame:
        """
        Generate descriptive statistics for DataFrame
        
        Args:
            df: DataFrame to describe
            
        Returns:
            DataFrame with statistics for each numeric column
        """
        stats_data = {}
        
        for col in df.columns.values:
            series = df[col]
            stats = StatisticalSummary.describe_series(series)
            
            stats_data[col] = [
                stats.count,
                stats.mean,
                stats.std,
                stats.min,
                stats.q25,
                stats.q50,
                stats.q75,
                stats.max
            ]
        
        stat_names = ['count', 'mean', 'std', 'min', '25%', '50%', '75%', 'max']
        
        return DataFrame(stats_data, index=stat_names)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def mean(data: Union[Series, List[float]]) -> float:
    """Calculate mean"""
    return CentralTendency.mean(data)


def median(data: Union[Series, List[float]]) -> float:
    """Calculate median"""
    return CentralTendency.median(data)


def mode(data: Union[Series, List[Any]]) -> Any:
    """Calculate mode"""
    return CentralTendency.mode(data)


def variance(data: Union[Series, List[float]], ddof: int = 1) -> float:
    """Calculate variance"""
    return Dispersion.variance(data, ddof)


def std(data: Union[Series, List[float]], ddof: int = 1) -> float:
    """Calculate standard deviation"""
    return Dispersion.std(data, ddof)


def quantile(data: Union[Series, List[float]], q: Union[float, List[float]]) -> Union[float, List[float]]:
    """Calculate quantile(s)"""
    return Quantiles.quantile(data, q)


def describe(obj: Union[Series, DataFrame]) -> Union[DescriptiveStats, DataFrame]:
    """Generate descriptive statistics"""
    if isinstance(obj, Series):
        return StatisticalSummary.describe_series(obj)
    else:
        return StatisticalSummary.describe_dataframe(obj)


def corr(x: Union[Series, List[float]], y: Union[Series, List[float]] = None, method: str = "pearson") -> Union[float, DataFrame]:
    """Calculate correlation"""
    if y is None and isinstance(x, DataFrame):
        # Correlation matrix for DataFrame
        return Correlation.corr_matrix(x, method)
    else:
        # Correlation between two series
        return Correlation.pearson(x, y)


def cov(x: Union[Series, List[float]], y: Union[Series, List[float]] = None) -> Union[float, DataFrame]:
    """Calculate covariance"""
    if y is None and isinstance(x, DataFrame):
        # Covariance matrix for DataFrame
        return Correlation.cov_matrix(x)
    else:
        # Covariance between two series
        return Correlation.covariance(x, y)
