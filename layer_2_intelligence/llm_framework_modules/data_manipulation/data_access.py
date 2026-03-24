"""
Module 163: Data Access

Provides advanced indexing and selection capabilities including:
- Label-based indexing (.loc)
- Integer-based indexing (.iloc)
- Boolean indexing
- Query expressions

Clinical-grade implementation following Pandas methodology.
"""

from typing import List, Union, Any, Optional, Tuple, Callable
from dataclasses import dataclass
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_manipulation.data_structures import Series, DataFrame, Index


# ============================================================================
# LOCATION INDEXER (loc)
# ============================================================================

class LocationIndexer:
    """
    Label-based indexing for Series and DataFrame.
    
    Access rows and columns by labels using .loc accessor.
    """
    
    def __init__(self, obj: Union[Series, DataFrame]):
        """
        Initialize location indexer
        
        Args:
            obj: Series or DataFrame to index
        """
        self._obj = obj
    
    def __getitem__(self, key: Union[Any, Tuple[Any, Any], slice, List[Any]]) -> Union[Any, Series, DataFrame]:
        """
        Get items by label
        
        Args:
            key: Label, list of labels, slice, or (row, col) tuple
            
        Returns:
            Selected data
        """
        if isinstance(self._obj, Series):
            return self._getitem_series(key)
        else:
            return self._getitem_dataframe(key)
    
    def _getitem_series(self, key: Union[Any, List[Any], slice]) -> Union[Any, Series]:
        """Get items from Series by label"""
        if isinstance(key, list):
            # Multiple labels
            return self._obj[key]
        elif isinstance(key, slice):
            # Slice by labels
            start_idx = self._obj.index.get_loc(key.start) if key.start is not None else 0
            stop_idx = self._obj.index.get_loc(key.stop) + 1 if key.stop is not None else len(self._obj)
            
            subset_data = self._obj.values[start_idx:stop_idx]
            subset_index = self._obj.index[start_idx:stop_idx]
            
            return Series(subset_data, index=subset_index, name=self._obj.name, dtype=self._obj.dtype)
        else:
            # Single label
            return self._obj[key]
    
    def _getitem_dataframe(self, key: Union[Any, Tuple[Any, Any], List[Any]]) -> Union[Series, DataFrame, Any]:
        """Get items from DataFrame by label"""
        # Tuple indexing: (rows, columns)
        if isinstance(key, tuple):
            if len(key) != 2:
                raise ValueError("Invalid indexer")
            
            row_key, col_key = key
            
            # Get rows
            if isinstance(row_key, slice):
                row_data = self._get_row_slice(row_key)
            elif isinstance(row_key, list):
                row_data = self._get_row_list(row_key)
            else:
                row_data = self._get_single_row(row_key)
            
            # Get columns from row data
            if isinstance(col_key, str):
                # Single column
                if isinstance(row_data, DataFrame):
                    return row_data[col_key]
                else:
                    # row_data is a Series (single row)
                    return row_data[col_key]
            elif isinstance(col_key, list):
                # Multiple columns
                if isinstance(row_data, DataFrame):
                    return row_data[col_key]
                else:
                    # row_data is a Series
                    subset_data = [row_data[col] for col in col_key]
                    return Series(subset_data, index=col_key)
            elif isinstance(col_key, slice):
                # Column slice
                if isinstance(row_data, DataFrame):
                    start_idx = row_data.columns.get_loc(col_key.start) if col_key.start else 0
                    stop_idx = row_data.columns.get_loc(col_key.stop) + 1 if col_key.stop else len(row_data.columns)
                    cols = row_data.columns[start_idx:stop_idx]
                    return row_data[cols]
                else:
                    raise ValueError("Cannot slice columns on Series result")
            else:
                raise ValueError(f"Invalid column key type: {type(col_key)}")
        
        # Single key - get rows
        elif isinstance(key, slice):
            return self._get_row_slice(key)
        elif isinstance(key, list):
            return self._get_row_list(key)
        else:
            return self._get_single_row(key)
    
    def _get_single_row(self, label: Any) -> Series:
        """Get single row by label"""
        idx = self._obj.index.get_loc(label)
        row_data = [self._obj._data[col][idx] for col in self._obj.columns.values]
        return Series(row_data, index=self._obj.columns.values, name=label)
    
    def _get_row_slice(self, key: slice) -> DataFrame:
        """Get rows by label slice"""
        start_idx = self._obj.index.get_loc(key.start) if key.start is not None else 0
        stop_idx = self._obj.index.get_loc(key.stop) + 1 if key.stop is not None else len(self._obj.index)
        
        subset_data = {col: self._obj._data[col][start_idx:stop_idx] for col in self._obj.columns.values}
        subset_index = self._obj.index[start_idx:stop_idx]
        
        return DataFrame(subset_data, index=subset_index, columns=self._obj.columns.values)
    
    def _get_row_list(self, labels: List[Any]) -> DataFrame:
        """Get rows by list of labels"""
        indices = [self._obj.index.get_loc(label) for label in labels]
        subset_data = {col: [self._obj._data[col][i] for i in indices] for col in self._obj.columns.values}
        
        return DataFrame(subset_data, index=labels, columns=self._obj.columns.values)
    
    def __setitem__(self, key: Union[Any, Tuple[Any, Any]], value: Any) -> None:
        """Set items by label"""
        if isinstance(self._obj, Series):
            self._setitem_series(key, value)
        else:
            self._setitem_dataframe(key, value)
    
    def _setitem_series(self, key: Any, value: Any) -> None:
        """Set items in Series by label"""
        if isinstance(key, list):
            for label in key:
                idx = self._obj.index.get_loc(label)
                self._obj._data[idx] = value if not isinstance(value, list) else value[key.index(label)]
        else:
            idx = self._obj.index.get_loc(key)
            self._obj._data[idx] = value
    
    def _setitem_dataframe(self, key: Union[Any, Tuple[Any, Any]], value: Any) -> None:
        """Set items in DataFrame by label"""
        if isinstance(key, tuple):
            row_key, col_key = key
            
            # Get row indices
            if isinstance(row_key, list):
                row_indices = [self._obj.index.get_loc(label) for label in row_key]
            else:
                row_indices = [self._obj.index.get_loc(row_key)]
            
            # Get column names
            if isinstance(col_key, str):
                col_names = [col_key]
            elif isinstance(col_key, list):
                col_names = col_key
            else:
                raise ValueError(f"Invalid column key: {col_key}")
            
            # Set values
            for col in col_names:
                for i, row_idx in enumerate(row_indices):
                    if isinstance(value, (list, Series)):
                        self._obj._data[col][row_idx] = value[i] if len(value) > i else value[0]
                    else:
                        self._obj._data[col][row_idx] = value
        else:
            raise ValueError("DataFrame loc setitem requires (row, col) tuple")


# ============================================================================
# INTEGER LOCATION INDEXER (iloc)
# ============================================================================

class IntegerLocationIndexer:
    """
    Integer-based indexing for Series and DataFrame.
    
    Access rows and columns by integer position using .iloc accessor.
    """
    
    def __init__(self, obj: Union[Series, DataFrame]):
        """
        Initialize integer location indexer
        
        Args:
            obj: Series or DataFrame to index
        """
        self._obj = obj
    
    def __getitem__(self, key: Union[int, Tuple[int, int], slice, List[int]]) -> Union[Any, Series, DataFrame]:
        """
        Get items by integer position
        
        Args:
            key: Integer position, list of positions, slice, or (row, col) tuple
            
        Returns:
            Selected data
        """
        if isinstance(self._obj, Series):
            return self._getitem_series(key)
        else:
            return self._getitem_dataframe(key)
    
    def _getitem_series(self, key: Union[int, List[int], slice]) -> Union[Any, Series]:
        """Get items from Series by integer position"""
        if isinstance(key, int):
            # Single position
            if key < 0:
                key = len(self._obj) + key
            return self._obj.values[key]
        elif isinstance(key, list):
            # Multiple positions
            subset_data = [self._obj.values[i] for i in key]
            subset_index = [self._obj.index[i] for i in key]
            return Series(subset_data, index=subset_index, name=self._obj.name, dtype=self._obj.dtype)
        elif isinstance(key, slice):
            # Slice
            subset_data = self._obj.values[key]
            subset_index = self._obj.index[key]
            return Series(subset_data, index=subset_index, name=self._obj.name, dtype=self._obj.dtype)
        else:
            raise ValueError(f"Invalid key type: {type(key)}")
    
    def _getitem_dataframe(self, key: Union[int, Tuple[int, int], List[int], slice]) -> Union[Series, DataFrame, Any]:
        """Get items from DataFrame by integer position"""
        # Tuple indexing: (rows, columns)
        if isinstance(key, tuple):
            if len(key) != 2:
                raise ValueError("Invalid indexer")
            
            row_key, col_key = key
            
            # Get row data
            if isinstance(row_key, int):
                row_data = self._get_single_row_iloc(row_key)
            elif isinstance(row_key, slice):
                row_data = self._get_row_slice_iloc(row_key)
            elif isinstance(row_key, list):
                row_data = self._get_row_list_iloc(row_key)
            else:
                raise ValueError(f"Invalid row key: {row_key}")
            
            # Get column data
            if isinstance(col_key, int):
                if isinstance(row_data, DataFrame):
                    col_name = row_data.columns[col_key]
                    return row_data[col_name]
                else:
                    # Single row - return value at column position
                    return row_data.values[col_key]
            elif isinstance(col_key, list):
                if isinstance(row_data, DataFrame):
                    col_names = [row_data.columns[i] for i in col_key]
                    return row_data[col_names]
                else:
                    # Single row
                    subset_data = [row_data.values[i] for i in col_key]
                    subset_index = [row_data.index[i] for i in col_key]
                    return Series(subset_data, index=subset_index)
            elif isinstance(col_key, slice):
                if isinstance(row_data, DataFrame):
                    col_names = row_data.columns[col_key]
                    return row_data[col_names]
                else:
                    subset_data = row_data.values[col_key]
                    subset_index = row_data.index[col_key]
                    return Series(subset_data, index=subset_index)
            else:
                raise ValueError(f"Invalid column key: {col_key}")
        
        # Single key - get rows
        elif isinstance(key, int):
            return self._get_single_row_iloc(key)
        elif isinstance(key, slice):
            return self._get_row_slice_iloc(key)
        elif isinstance(key, list):
            return self._get_row_list_iloc(key)
        else:
            raise ValueError(f"Invalid key type: {type(key)}")
    
    def _get_single_row_iloc(self, position: int) -> Series:
        """Get single row by integer position"""
        if position < 0:
            position = len(self._obj) + position
        
        row_data = [self._obj._data[col][position] for col in self._obj.columns.values]
        return Series(row_data, index=self._obj.columns.values, name=self._obj.index[position])
    
    def _get_row_slice_iloc(self, key: slice) -> DataFrame:
        """Get rows by integer slice"""
        subset_data = {col: self._obj._data[col][key] for col in self._obj.columns.values}
        subset_index = self._obj.index[key]
        
        return DataFrame(subset_data, index=subset_index, columns=self._obj.columns.values)
    
    def _get_row_list_iloc(self, positions: List[int]) -> DataFrame:
        """Get rows by list of integer positions"""
        subset_data = {col: [self._obj._data[col][i] for i in positions] for col in self._obj.columns.values}
        subset_index = [self._obj.index[i] for i in positions]
        
        return DataFrame(subset_data, index=subset_index, columns=self._obj.columns.values)
    
    def __setitem__(self, key: Union[int, Tuple[int, int]], value: Any) -> None:
        """Set items by integer position"""
        if isinstance(self._obj, Series):
            self._setitem_series(key, value)
        else:
            self._setitem_dataframe(key, value)
    
    def _setitem_series(self, key: Union[int, List[int]], value: Any) -> None:
        """Set items in Series by integer position"""
        if isinstance(key, list):
            for i, pos in enumerate(key):
                if pos < 0:
                    pos = len(self._obj) + pos
                self._obj._data[pos] = value if not isinstance(value, list) else value[i]
        else:
            if key < 0:
                key = len(self._obj) + key
            self._obj._data[key] = value
    
    def _setitem_dataframe(self, key: Tuple[int, int], value: Any) -> None:
        """Set items in DataFrame by integer position"""
        if isinstance(key, tuple):
            row_key, col_key = key
            
            # Get row positions
            if isinstance(row_key, list):
                row_positions = row_key
            else:
                row_positions = [row_key]
            
            # Get column names
            if isinstance(col_key, int):
                col_names = [self._obj.columns[col_key]]
            elif isinstance(col_key, list):
                col_names = [self._obj.columns[i] for i in col_key]
            else:
                raise ValueError(f"Invalid column key: {col_key}")
            
            # Set values
            for col in col_names:
                for i, row_pos in enumerate(row_positions):
                    if isinstance(value, (list, Series)):
                        self._obj._data[col][row_pos] = value[i] if len(value) > i else value[0]
                    else:
                        self._obj._data[col][row_pos] = value
        else:
            raise ValueError("DataFrame iloc setitem requires (row, col) tuple")


# ============================================================================
# BOOLEAN INDEXER
# ============================================================================

class BooleanIndexer:
    """
    Boolean-based indexing for Series and DataFrame.
    
    Filter data using boolean conditions.
    """
    
    @staticmethod
    def filter_series(series: Series, mask: Union[List[bool], Series]) -> Series:
        """
        Filter Series using boolean mask
        
        Args:
            series: Series to filter
            mask: Boolean mask (list or Series of bools)
            
        Returns:
            Filtered Series
        """
        if isinstance(mask, Series):
            mask = mask.values
        
        if len(mask) != len(series):
            raise ValueError(f"Mask length ({len(mask)}) != Series length ({len(series)})")
        
        filtered_data = [series.values[i] for i in range(len(series)) if mask[i]]
        filtered_index = [series.index[i] for i in range(len(series)) if mask[i]]
        
        return Series(filtered_data, index=filtered_index, name=series.name, dtype=series.dtype)
    
    @staticmethod
    def filter_dataframe(df: DataFrame, mask: Union[List[bool], Series]) -> DataFrame:
        """
        Filter DataFrame rows using boolean mask
        
        Args:
            df: DataFrame to filter
            mask: Boolean mask (list or Series of bools)
            
        Returns:
            Filtered DataFrame
        """
        if isinstance(mask, Series):
            mask = mask.values
        
        if len(mask) != len(df):
            raise ValueError(f"Mask length ({len(mask)}) != DataFrame length ({len(df)})")
        
        filtered_indices = [i for i in range(len(df)) if mask[i]]
        filtered_data = {col: [df._data[col][i] for i in filtered_indices] for col in df.columns.values}
        filtered_index = [df.index[i] for i in filtered_indices]
        
        return DataFrame(filtered_data, index=filtered_index, columns=df.columns.values)
    
    @staticmethod
    def create_mask(series: Series, condition: Callable[[Any], bool]) -> Series:
        """
        Create boolean mask from condition
        
        Args:
            series: Series to evaluate
            condition: Function that returns bool for each value
            
        Returns:
            Boolean Series
        """
        mask = [condition(val) for val in series.values]
        return Series(mask, index=series.index.copy(), name=f"{series.name}_mask")


# ============================================================================
# QUERY ENGINE
# ============================================================================

class QueryEngine:
    """
    Query engine for DataFrame filtering using expressions.
    
    Allows SQL-like querying of DataFrames.
    """
    
    def __init__(self, df: DataFrame):
        """
        Initialize query engine
        
        Args:
            df: DataFrame to query
        """
        self._df = df
    
    def query(self, expr: str) -> DataFrame:
        """
        Filter DataFrame using query expression
        
        Args:
            expr: Query expression (e.g., "column_a > 10 and column_b == 'value'")
            
        Returns:
            Filtered DataFrame
        """
        # Simple expression parser
        # Supports: column comparisons with and/or logic
        
        # Create namespace with column values
        namespace = {col: self._df[col].values for col in self._df.columns.values}
        
        # Evaluate expression for each row
        mask = []
        for i in range(len(self._df)):
            row_namespace = {col: self._df[col].values[i] for col in self._df.columns.values}
            try:
                result = eval(expr, {"__builtins__": {}}, row_namespace)
                mask.append(bool(result))
            except Exception:
                mask.append(False)
        
        # Filter using boolean indexer
        return BooleanIndexer.filter_dataframe(self._df, mask)
    
    def filter_column(self, column: str, condition: Callable[[Any], bool]) -> DataFrame:
        """
        Filter DataFrame based on column condition
        
        Args:
            column: Column name
            condition: Function that returns bool for each value
            
        Returns:
            Filtered DataFrame
        """
        if column not in self._df.columns:
            raise KeyError(f"Column '{column}' not found")
        
        series = self._df[column]
        mask = BooleanIndexer.create_mask(series, condition)
        return BooleanIndexer.filter_dataframe(self._df, mask)
    
    def filter_multiple(self, conditions: dict) -> DataFrame:
        """
        Filter DataFrame using multiple column conditions
        
        Args:
            conditions: Dict of {column: condition_function}
            
        Returns:
            Filtered DataFrame
        """
        # Start with all True mask
        mask = [True] * len(self._df)
        
        # Apply each condition
        for column, condition in conditions.items():
            if column not in self._df.columns:
                raise KeyError(f"Column '{column}' not found")
            
            series = self._df[column]
            col_mask = [condition(val) for val in series.values]
            
            # AND logic: combine masks
            mask = [mask[i] and col_mask[i] for i in range(len(mask))]
        
        return BooleanIndexer.filter_dataframe(self._df, mask)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def filter_by_condition(
    obj: Union[Series, DataFrame],
    condition: Callable[[Any], bool],
    column: Optional[str] = None
) -> Union[Series, DataFrame]:
    """
    Filter Series or DataFrame by condition
    
    Args:
        obj: Series or DataFrame to filter
        condition: Condition function
        column: Column name (for DataFrame)
        
    Returns:
        Filtered object
    """
    if isinstance(obj, Series):
        mask = BooleanIndexer.create_mask(obj, condition)
        return BooleanIndexer.filter_series(obj, mask)
    else:
        if column is None:
            raise ValueError("Column required for DataFrame filtering")
        engine = QueryEngine(obj)
        return engine.filter_column(column, condition)


def select_rows(
    df: DataFrame,
    row_labels: Union[Any, List[Any]]
) -> Union[Series, DataFrame]:
    """
    Select rows by label
    
    Args:
        df: DataFrame
        row_labels: Single label or list of labels
        
    Returns:
        Selected rows
    """
    loc = LocationIndexer(df)
    return loc[row_labels]


def select_columns(
    df: DataFrame,
    column_labels: Union[str, List[str]]
) -> Union[Series, DataFrame]:
    """
    Select columns by label
    
    Args:
        df: DataFrame
        column_labels: Single column or list of columns
        
    Returns:
        Selected columns
    """
    return df[column_labels]
