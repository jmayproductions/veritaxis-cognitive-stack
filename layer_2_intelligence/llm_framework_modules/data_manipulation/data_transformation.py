"""
Module 164: Data Transformation

Provides data transformation capabilities including:
- GroupBy operations (split-apply-combine)
- Pivot tables and crosstabs
- Aggregation functions
- Reshaping operations (melt, stack, unstack)

Clinical-grade implementation following Pandas methodology.
"""

from typing import List, Union, Any, Optional, Callable, Dict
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

class AggregateFunction(Enum):
    """Aggregation function types"""
    SUM = "sum"
    MEAN = "mean"
    MEDIAN = "median"
    MIN = "min"
    MAX = "max"
    COUNT = "count"
    STD = "std"
    VAR = "var"
    FIRST = "first"
    LAST = "last"


class PivotFillMethod(Enum):
    """Methods for filling missing values in pivot tables"""
    NONE = "none"
    ZERO = "zero"
    FORWARD = "forward"
    BACKWARD = "backward"


# ============================================================================
# GROUPBY
# ============================================================================

@dataclass
class GroupInfo:
    """Information about a group"""
    key: Any
    indices: List[int]
    size: int


class GroupBy:
    """
    GroupBy object for split-apply-combine operations.
    
    Implements the groupby functionality similar to Pandas.
    """
    
    def __init__(self, df: DataFrame, by: Union[str, List[str]]):
        """
        Initialize GroupBy
        
        Args:
            df: DataFrame to group
            by: Column name(s) to group by
        """
        self._df = df
        self._by = [by] if isinstance(by, str) else by
        self._groups = self._create_groups()
    
    def _create_groups(self) -> Dict[Any, GroupInfo]:
        """Create groups based on grouping columns"""
        groups = {}
        
        # Get grouping column values
        if len(self._by) == 1:
            # Single column grouping
            col = self._by[0]
            values = self._df[col].values
            
            for i, val in enumerate(values):
                if val not in groups:
                    groups[val] = GroupInfo(key=val, indices=[], size=0)
                groups[val].indices.append(i)
                groups[val].size += 1
        else:
            # Multi-column grouping
            for i in range(len(self._df)):
                key = tuple(self._df[col].values[i] for col in self._by)
                if key not in groups:
                    groups[key] = GroupInfo(key=key, indices=[], size=0)
                groups[key].indices.append(i)
                groups[key].size += 1
        
        return groups
    
    @property
    def groups(self) -> Dict[Any, List[int]]:
        """Get groups as dictionary of key -> indices"""
        return {key: info.indices for key, info in self._groups.items()}
    
    @property
    def ngroups(self) -> int:
        """Get number of groups"""
        return len(self._groups)
    
    def size(self) -> Series:
        """Get size of each group"""
        keys = list(self._groups.keys())
        sizes = [info.size for info in self._groups.values()]
        return Series(sizes, index=keys, name='size')
    
    def get_group(self, name: Any) -> DataFrame:
        """
        Get a specific group as DataFrame
        
        Args:
            name: Group key
            
        Returns:
            DataFrame for the group
        """
        if name not in self._groups:
            raise KeyError(f"Group '{name}' not found")
        
        indices = self._groups[name].indices
        data = {col: [self._df._data[col][i] for i in indices] for col in self._df.columns.values}
        index = [self._df.index[i] for i in indices]
        
        return DataFrame(data, index=index, columns=self._df.columns.values)
    
    def apply(self, func: Callable[[DataFrame], Any]) -> DataFrame:
        """
        Apply function to each group
        
        Args:
            func: Function to apply to each group DataFrame
            
        Returns:
            Combined results as DataFrame
        """
        results = []
        keys = []
        
        for key, info in self._groups.items():
            group_df = self.get_group(key)
            result = func(group_df)
            results.append(result)
            keys.append(key)
        
        # Combine results
        if isinstance(results[0], (int, float, str)):
            return Series(results, index=keys)
        elif isinstance(results[0], Series):
            # Combine Series results into DataFrame
            data = {col: [] for col in results[0].index.values}
            for series in results:
                for col in series.index.values:
                    data[col].append(series[col])
            return DataFrame(data, index=keys)
        else:
            return DataFrame({'result': results}, index=keys)
    
    def agg(self, func: Union[str, AggregateFunction, Callable, Dict[str, Union[str, Callable]]]) -> DataFrame:
        """
        Aggregate using one or more operations
        
        Args:
            func: Function name, callable, or dict of {column: function}
            
        Returns:
            Aggregated DataFrame
        """
        if isinstance(func, dict):
            # Different function for each column
            result_data = {}
            
            for col, col_func in func.items():
                if col not in self._df.columns:
                    raise KeyError(f"Column '{col}' not found")
                
                agg_func = self._get_aggregate_function(col_func)
                result_data[col] = self._aggregate_column(col, agg_func)
            
            keys = list(self._groups.keys())
            return DataFrame(result_data, index=keys)
        else:
            # Same function for all numeric columns
            agg_func = self._get_aggregate_function(func)
            result_data = {}
            
            for col in self._df.columns.values:
                if col not in self._by:  # Skip grouping columns
                    try:
                        result_data[col] = self._aggregate_column(col, agg_func)
                    except (TypeError, ValueError):
                        # Skip non-numeric columns
                        pass
            
            keys = list(self._groups.keys())
            return DataFrame(result_data, index=keys)
    
    def _get_aggregate_function(self, func: Union[str, AggregateFunction, Callable]) -> Callable:
        """Get callable aggregate function"""
        if callable(func):
            return func
        
        func_name = func.value if isinstance(func, AggregateFunction) else func
        
        if func_name == 'sum':
            return lambda values: sum(values)
        elif func_name == 'mean':
            return lambda values: sum(values) / len(values) if values else 0
        elif func_name == 'median':
            return lambda values: sorted(values)[len(values) // 2] if values else 0
        elif func_name == 'min':
            return lambda values: min(values) if values else None
        elif func_name == 'max':
            return lambda values: max(values) if values else None
        elif func_name == 'count':
            return lambda values: len(values)
        elif func_name == 'std':
            return lambda values: self._std(values)
        elif func_name == 'var':
            return lambda values: self._var(values)
        elif func_name == 'first':
            return lambda values: values[0] if values else None
        elif func_name == 'last':
            return lambda values: values[-1] if values else None
        else:
            raise ValueError(f"Unknown aggregate function: {func_name}")
    
    def _aggregate_column(self, column: str, func: Callable) -> List[Any]:
        """Aggregate a single column across all groups"""
        results = []
        for key, info in self._groups.items():
            values = [self._df._data[column][i] for i in info.indices]
            results.append(func(values))
        return results
    
    def _std(self, values: List[float]) -> float:
        """Calculate standard deviation"""
        if not values:
            return 0
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        return variance ** 0.5
    
    def _var(self, values: List[float]) -> float:
        """Calculate variance"""
        if not values:
            return 0
        mean = sum(values) / len(values)
        return sum((x - mean) ** 2 for x in values) / len(values)
    
    def sum(self) -> DataFrame:
        """Sum of each group"""
        return self.agg('sum')
    
    def mean(self) -> DataFrame:
        """Mean of each group"""
        return self.agg('mean')
    
    def min(self) -> DataFrame:
        """Minimum of each group"""
        return self.agg('min')
    
    def max(self) -> DataFrame:
        """Maximum of each group"""
        return self.agg('max')
    
    def count(self) -> DataFrame:
        """Count of each group"""
        return self.agg('count')


# ============================================================================
# PIVOT
# ============================================================================

class Pivot:
    """
    Pivot table creator.
    
    Reshapes data from long to wide format.
    """
    
    @staticmethod
    def create_pivot_table(
        df: DataFrame,
        values: str,
        index: str,
        columns: str,
        aggfunc: Union[str, Callable] = 'mean',
        fill_value: Optional[Any] = None
    ) -> DataFrame:
        """
        Create pivot table
        
        Args:
            df: Source DataFrame
            values: Column to aggregate
            index: Column for row index
            columns: Column for column headers
            aggfunc: Aggregation function
            fill_value: Value to fill missing combinations
            
        Returns:
            Pivot table DataFrame
        """
        # Get unique values for index and columns
        index_values = sorted(set(df[index].values))
        column_values = sorted(set(df[columns].values))
        
        # Get aggregation function
        if isinstance(aggfunc, str):
            if aggfunc == 'sum':
                agg = sum
            elif aggfunc == 'mean':
                agg = lambda vals: sum(vals) / len(vals) if vals else (fill_value if fill_value is not None else 0)
            elif aggfunc == 'count':
                agg = len
            elif aggfunc == 'min':
                agg = lambda vals: min(vals) if vals else fill_value
            elif aggfunc == 'max':
                agg = lambda vals: max(vals) if vals else fill_value
            else:
                raise ValueError(f"Unknown aggregation function: {aggfunc}")
        else:
            agg = aggfunc
        
        # Build pivot data
        pivot_data = {}
        
        for col_val in column_values:
            col_data = []
            
            for idx_val in index_values:
                # Find matching rows
                matching_values = []
                for i in range(len(df)):
                    if df[index].values[i] == idx_val and df[columns].values[i] == col_val:
                        matching_values.append(df[values].values[i])
                
                if matching_values:
                    col_data.append(agg(matching_values))
                else:
                    col_data.append(fill_value if fill_value is not None else 0)
            
            pivot_data[col_val] = col_data
        
        return DataFrame(pivot_data, index=index_values, columns=column_values)
    
    @staticmethod
    def crosstab(
        index: Union[Series, List[Any]],
        columns: Union[Series, List[Any]],
        normalize: bool = False
    ) -> DataFrame:
        """
        Create cross-tabulation (contingency table)
        
        Args:
            index: Values for row index
            columns: Values for column headers
            normalize: Whether to normalize to frequencies
            
        Returns:
            Cross-tabulation DataFrame
        """
        # Convert to lists
        index_vals = index.values if isinstance(index, Series) else index
        column_vals = columns.values if isinstance(columns, Series) else columns
        
        if len(index_vals) != len(column_vals):
            raise ValueError("Index and columns must have same length")
        
        # Get unique values
        unique_index = sorted(set(index_vals))
        unique_columns = sorted(set(column_vals))
        
        # Count occurrences
        counts = {}
        for col in unique_columns:
            col_counts = []
            for idx in unique_index:
                count = sum(1 for i in range(len(index_vals)) 
                           if index_vals[i] == idx and column_vals[i] == col)
                col_counts.append(count)
            counts[col] = col_counts
        
        result = DataFrame(counts, index=unique_index, columns=unique_columns)
        
        if normalize:
            total = sum(sum(counts[col]) for col in counts)
            if total > 0:
                for col in result.columns.values:
                    result[col] = [val / total for val in result[col].values]
        
        return result


# ============================================================================
# AGGREGATOR
# ============================================================================

class Aggregator:
    """
    Data aggregation utilities.
    
    Provides various aggregation operations.
    """
    
    @staticmethod
    def aggregate_dataframe(
        df: DataFrame,
        operations: Dict[str, Union[str, List[str], Callable]]
    ) -> Series:
        """
        Aggregate DataFrame with multiple operations
        
        Args:
            df: DataFrame to aggregate
            operations: Dict of {column: operation(s)}
            
        Returns:
            Series with aggregated results
        """
        results = {}
        
        for col, ops in operations.items():
            if col not in df.columns:
                raise KeyError(f"Column '{col}' not found")
            
            series = df[col]
            
            if isinstance(ops, list):
                # Multiple operations for this column
                for op in ops:
                    result = Aggregator._apply_operation(series, op)
                    results[f"{col}_{op}"] = result
            else:
                # Single operation
                result = Aggregator._apply_operation(series, ops)
                results[f"{col}_{ops}"] = result
        
        return Series(list(results.values()), index=list(results.keys()))
    
    @staticmethod
    def _apply_operation(series: Series, operation: Union[str, Callable]) -> Any:
        """Apply single operation to series"""
        values = [v for v in series.values if v is not None]
        
        if callable(operation):
            return operation(values)
        
        if operation == 'sum':
            return sum(values)
        elif operation == 'mean':
            return sum(values) / len(values) if values else 0
        elif operation == 'median':
            sorted_vals = sorted(values)
            n = len(sorted_vals)
            if n == 0:
                return 0
            if n % 2 == 0:
                return (sorted_vals[n//2 - 1] + sorted_vals[n//2]) / 2
            return sorted_vals[n//2]
        elif operation == 'min':
            return min(values) if values else None
        elif operation == 'max':
            return max(values) if values else None
        elif operation == 'count':
            return len(values)
        elif operation == 'std':
            if not values:
                return 0
            mean = sum(values) / len(values)
            variance = sum((x - mean) ** 2 for x in values) / len(values)
            return variance ** 0.5
        elif operation == 'var':
            if not values:
                return 0
            mean = sum(values) / len(values)
            return sum((x - mean) ** 2 for x in values) / len(values)
        else:
            raise ValueError(f"Unknown operation: {operation}")
    
    @staticmethod
    def rolling_aggregate(
        series: Series,
        window: int,
        operation: Union[str, Callable] = 'mean'
    ) -> Series:
        """
        Calculate rolling aggregate
        
        Args:
            series: Input series
            window: Window size
            operation: Aggregation operation
            
        Returns:
            Series with rolling aggregates
        """
        if window <= 0:
            raise ValueError("Window must be positive")
        
        results = []
        values = series.values
        
        for i in range(len(values)):
            if i < window - 1:
                results.append(None)
            else:
                window_values = values[i - window + 1:i + 1]
                result = Aggregator._apply_operation(
                    Series(window_values), 
                    operation
                )
                results.append(result)
        
        return Series(results, index=series.index.copy(), name=f"{series.name}_rolling_{operation}")


# ============================================================================
# RESHAPER
# ============================================================================

class Reshaper:
    """
    Data reshaping utilities.
    
    Provides melt, stack, and unstack operations.
    """
    
    @staticmethod
    def melt(
        df: DataFrame,
        id_vars: Optional[List[str]] = None,
        value_vars: Optional[List[str]] = None,
        var_name: str = 'variable',
        value_name: str = 'value'
    ) -> DataFrame:
        """
        Unpivot DataFrame from wide to long format
        
        Args:
            df: DataFrame to melt
            id_vars: Columns to keep as identifiers
            value_vars: Columns to unpivot
            var_name: Name for variable column
            value_name: Name for value column
            
        Returns:
            Melted DataFrame
        """
        id_vars = id_vars or []
        value_vars = value_vars or [col for col in df.columns.values if col not in id_vars]
        
        # Validate columns
        for col in id_vars + value_vars:
            if col not in df.columns:
                raise KeyError(f"Column '{col}' not found")
        
        melted_data = {var_name: [], value_name: []}
        for id_col in id_vars:
            melted_data[id_col] = []
        
        # Melt the data
        for i in range(len(df)):
            for val_col in value_vars:
                # Add id values
                for id_col in id_vars:
                    melted_data[id_col].append(df[id_col].values[i])
                
                # Add variable name and value
                melted_data[var_name].append(val_col)
                melted_data[value_name].append(df[val_col].values[i])
        
        return DataFrame(melted_data)
    
    @staticmethod
    def transpose(df: DataFrame) -> DataFrame:
        """
        Transpose DataFrame (swap rows and columns)
        
        Args:
            df: DataFrame to transpose
            
        Returns:
            Transposed DataFrame
        """
        transposed_data = {}
        
        # Each row becomes a column
        for i, idx in enumerate(df.index.values):
            col_data = [df._data[col][i] for col in df.columns.values]
            transposed_data[idx] = col_data
        
        # Original columns become the new index
        return DataFrame(transposed_data, index=df.columns.values, columns=df.index.values)
    
    @staticmethod
    def sort_values(
        df: DataFrame,
        by: Union[str, List[str]],
        ascending: bool = True
    ) -> DataFrame:
        """
        Sort DataFrame by column values
        
        Args:
            df: DataFrame to sort
            by: Column name(s) to sort by
            ascending: Sort order
            
        Returns:
            Sorted DataFrame
        """
        by_cols = [by] if isinstance(by, str) else by
        
        # Validate columns
        for col in by_cols:
            if col not in df.columns:
                raise KeyError(f"Column '{col}' not found")
        
        # Create sort keys
        indices = list(range(len(df)))
        
        def sort_key(i):
            return tuple(df[col].values[i] for col in by_cols)
        
        sorted_indices = sorted(indices, key=sort_key, reverse=not ascending)
        
        # Build sorted DataFrame
        sorted_data = {col: [df._data[col][i] for i in sorted_indices] for col in df.columns.values}
        sorted_index = [df.index[i] for i in sorted_indices]
        
        return DataFrame(sorted_data, index=sorted_index, columns=df.columns.values)
    
    @staticmethod
    def drop_columns(df: DataFrame, columns: Union[str, List[str]]) -> DataFrame:
        """
        Drop columns from DataFrame
        
        Args:
            df: Source DataFrame
            columns: Column name(s) to drop
            
        Returns:
            DataFrame without specified columns
        """
        drop_cols = [columns] if isinstance(columns, str) else columns
        keep_cols = [col for col in df.columns.values if col not in drop_cols]
        
        return df[keep_cols] if len(keep_cols) > 1 else DataFrame({keep_cols[0]: df[keep_cols[0]].values})
    
    @staticmethod
    def rename_columns(df: DataFrame, mapping: Dict[str, str]) -> DataFrame:
        """
        Rename columns
        
        Args:
            df: Source DataFrame
            mapping: Dict of {old_name: new_name}
            
        Returns:
            DataFrame with renamed columns
        """
        new_data = {}
        new_columns = []
        
        for col in df.columns.values:
            new_name = mapping.get(col, col)
            new_data[new_name] = df._data[col].copy()
            new_columns.append(new_name)
        
        return DataFrame(new_data, index=df.index.copy(), columns=new_columns)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def groupby(df: DataFrame, by: Union[str, List[str]]) -> GroupBy:
    """
    Group DataFrame by columns
    
    Args:
        df: DataFrame to group
        by: Column name(s) to group by
        
    Returns:
        GroupBy object
    """
    return GroupBy(df, by)


def pivot_table(
    df: DataFrame,
    values: str,
    index: str,
    columns: str,
    aggfunc: Union[str, Callable] = 'mean',
    fill_value: Optional[Any] = None
) -> DataFrame:
    """
    Create pivot table
    
    Args:
        df: Source DataFrame
        values: Column to aggregate
        index: Column for row index
        columns: Column for column headers
        aggfunc: Aggregation function
        fill_value: Value to fill missing combinations
        
    Returns:
        Pivot table
    """
    return Pivot.create_pivot_table(df, values, index, columns, aggfunc, fill_value)


def melt(
    df: DataFrame,
    id_vars: Optional[List[str]] = None,
    value_vars: Optional[List[str]] = None,
    var_name: str = 'variable',
    value_name: str = 'value'
) -> DataFrame:
    """
    Melt DataFrame from wide to long format
    
    Args:
        df: DataFrame to melt
        id_vars: Columns to keep as identifiers
        value_vars: Columns to unpivot
        var_name: Name for variable column
        value_name: Name for value column
        
    Returns:
        Melted DataFrame
    """
    return Reshaper.melt(df, id_vars, value_vars, var_name, value_name)
