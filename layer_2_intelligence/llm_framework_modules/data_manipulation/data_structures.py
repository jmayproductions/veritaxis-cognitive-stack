"""
Module 162: Data Structures

Provides core data structures for data manipulation including:
- Series: One-dimensional labeled array
- DataFrame: Two-dimensional labeled data structure
- Index: Immutable sequence used for axis labels

Clinical-grade implementation following Pandas methodology.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Union, Tuple, Callable
from enum import Enum
import copy


# ============================================================================
# ENUMERATIONS
# ============================================================================

class DataType(Enum):
    """Supported data types"""
    INT = "int"
    FLOAT = "float"
    STRING = "string"
    BOOL = "bool"
    OBJECT = "object"
    DATETIME = "datetime"


class Axis(Enum):
    """Axis specification"""
    INDEX = 0
    COLUMNS = 1
    ROWS = 0
    COLS = 1


# ============================================================================
# INDEX CLASS
# ============================================================================

class Index:
    """
    Immutable sequence used for indexing and alignment.
    
    Provides labeled axis for Series and DataFrame objects.
    """
    
    def __init__(self, data: List[Any], name: Optional[str] = None):
        """
        Initialize Index
        
        Args:
            data: Index values
            name: Optional name for the index
        """
        self._data = list(data)
        self.name = name
    
    @property
    def values(self) -> List[Any]:
        """Get index values"""
        return self._data.copy()
    
    @property
    def size(self) -> int:
        """Number of elements in the index"""
        return len(self._data)
    
    def __len__(self) -> int:
        """Length of index"""
        return len(self._data)
    
    def __getitem__(self, key: Union[int, slice]) -> Any:
        """Get item by position"""
        return self._data[key]
    
    def __contains__(self, item: Any) -> bool:
        """Check if item is in index"""
        return item in self._data
    
    def get_loc(self, key: Any) -> int:
        """
        Get integer location for requested label
        
        Args:
            key: Label to find
            
        Returns:
            Integer position
            
        Raises:
            KeyError: If label not found
        """
        try:
            return self._data.index(key)
        except ValueError:
            raise KeyError(f"Label '{key}' not found in index")
    
    def get_indexer(self, target: List[Any]) -> List[int]:
        """
        Compute indexer and mask for new index given the current index
        
        Args:
            target: Target labels
            
        Returns:
            List of integer positions (-1 for missing labels)
        """
        indexer = []
        for label in target:
            try:
                indexer.append(self.get_loc(label))
            except KeyError:
                indexer.append(-1)
        return indexer
    
    def to_list(self) -> List[Any]:
        """Convert index to list"""
        return self._data.copy()
    
    def copy(self) -> 'Index':
        """Create a copy of the index"""
        return Index(self._data.copy(), name=self.name)
    
    def __repr__(self) -> str:
        """String representation"""
        name_str = f", name='{self.name}'" if self.name else ""
        return f"Index({self._data}{name_str})"


# ============================================================================
# SERIES CLASS
# ============================================================================

class Series:
    """
    One-dimensional labeled array capable of holding any data type.
    
    The primary pandas data structure.
    """
    
    def __init__(
        self,
        data: Union[List[Any], Dict[Any, Any]],
        index: Optional[Union[List[Any], Index]] = None,
        name: Optional[str] = None,
        dtype: Optional[DataType] = None
    ):
        """
        Initialize Series
        
        Args:
            data: Series values (list or dict)
            index: Index labels
            name: Series name
            dtype: Data type
        """
        # Handle dict input
        if isinstance(data, dict):
            if index is None:
                index = list(data.keys())
            self._data = [data.get(idx) for idx in index]
        else:
            self._data = list(data)
        
        # Create index
        if index is None:
            self.index = Index(list(range(len(self._data))))
        elif isinstance(index, Index):
            self.index = index
        else:
            self.index = Index(index)
        
        # Validate length
        if len(self._data) != len(self.index):
            raise ValueError(f"Length mismatch: data has {len(self._data)} elements, index has {len(self.index)}")
        
        self.name = name
        self._dtype = dtype or self._infer_dtype()
    
    def _infer_dtype(self) -> DataType:
        """Infer data type from values"""
        if not self._data:
            return DataType.OBJECT
        
        sample = self._data[0]
        if isinstance(sample, int):
            return DataType.INT
        elif isinstance(sample, float):
            return DataType.FLOAT
        elif isinstance(sample, str):
            return DataType.STRING
        elif isinstance(sample, bool):
            return DataType.BOOL
        else:
            return DataType.OBJECT
    
    @property
    def values(self) -> List[Any]:
        """Return Series values as list"""
        return self._data.copy()
    
    @property
    def dtype(self) -> DataType:
        """Return the dtype of the Series"""
        return self._dtype
    
    @property
    def shape(self) -> Tuple[int]:
        """Return tuple of shape (n,)"""
        return (len(self._data),)
    
    @property
    def size(self) -> int:
        """Return number of elements"""
        return len(self._data)
    
    def __len__(self) -> int:
        """Length of Series"""
        return len(self._data)
    
    def __getitem__(self, key: Union[int, Any, List[Any], slice]) -> Union[Any, 'Series']:
        """
        Get item(s) by key
        
        Supports integer indexing, label indexing, and slicing
        """
        # Integer indexing
        if isinstance(key, int):
            if key < 0:
                key = len(self._data) + key
            if 0 <= key < len(self._data):
                return self._data[key]
            raise IndexError(f"Index {key} out of range")
        
        # Slice
        elif isinstance(key, slice):
            sliced_data = self._data[key]
            sliced_index = self.index[key]
            return Series(sliced_data, index=sliced_index, name=self.name, dtype=self._dtype)
        
        # List of labels
        elif isinstance(key, list):
            indices = [self.index.get_loc(k) for k in key]
            subset_data = [self._data[i] for i in indices]
            return Series(subset_data, index=key, name=self.name, dtype=self._dtype)
        
        # Single label
        else:
            idx = self.index.get_loc(key)
            return self._data[idx]
    
    def __setitem__(self, key: Union[int, Any], value: Any) -> None:
        """Set value by key"""
        if isinstance(key, int):
            if key < 0:
                key = len(self._data) + key
            self._data[key] = value
        else:
            idx = self.index.get_loc(key)
            self._data[idx] = value
    
    def head(self, n: int = 5) -> 'Series':
        """Return first n rows"""
        return self[:n]
    
    def tail(self, n: int = 5) -> 'Series':
        """Return last n rows"""
        return self[-n:]
    
    def copy(self) -> 'Series':
        """Make a deep copy of the Series"""
        return Series(
            self._data.copy(),
            index=self.index.copy(),
            name=self.name,
            dtype=self._dtype
        )
    
    def to_dict(self) -> Dict[Any, Any]:
        """Convert Series to dictionary"""
        return {self.index[i]: self._data[i] for i in range(len(self._data))}
    
    def to_list(self) -> List[Any]:
        """Convert Series to list"""
        return self._data.copy()
    
    def __repr__(self) -> str:
        """String representation"""
        lines = []
        for i in range(min(len(self._data), 10)):
            lines.append(f"{self.index[i]:<10} {self._data[i]}")
        
        if len(self._data) > 10:
            lines.append("...")
        
        name_str = f"Name: {self.name}, " if self.name else ""
        lines.append(f"{name_str}dtype: {self._dtype.value}")
        return "\n".join(lines)


# ============================================================================
# DATAFRAME CLASS
# ============================================================================

class DataFrame:
    """
    Two-dimensional, size-mutable, potentially heterogeneous tabular data.
    
    Data structure with labeled axes (rows and columns).
    """
    
    def __init__(
        self,
        data: Optional[Union[Dict[str, List[Any]], List[List[Any]], List[Dict[str, Any]]]] = None,
        index: Optional[Union[List[Any], Index]] = None,
        columns: Optional[Union[List[str], Index]] = None
    ):
        """
        Initialize DataFrame
        
        Args:
            data: DataFrame data (dict of lists, list of lists, or list of dicts)
            index: Row labels
            columns: Column labels
        """
        if data is None:
            data = {}
        
        # Handle different data input formats
        if isinstance(data, dict):
            # Dict of lists
            self._init_from_dict(data, index, columns)
        elif isinstance(data, list):
            if data and isinstance(data[0], dict):
                # List of dicts (records)
                self._init_from_records(data, index, columns)
            else:
                # List of lists
                self._init_from_lists(data, index, columns)
        else:
            raise ValueError("Unsupported data type")
    
    def _init_from_dict(
        self,
        data: Dict[str, List[Any]],
        index: Optional[Union[List[Any], Index]],
        columns: Optional[Union[List[str], Index]]
    ):
        """Initialize from dictionary of lists"""
        # Get column names
        col_names = columns if columns is not None else list(data.keys())
        
        # Validate all lists have same length
        if data:
            lengths = [len(data[col]) for col in col_names if col in data]
            if lengths and not all(length == lengths[0] for length in lengths):
                raise ValueError("All columns must have same length")
            nrows = lengths[0] if lengths else 0
        else:
            nrows = 0
        
        # Create index
        if index is None:
            self.index = Index(list(range(nrows)))
        elif isinstance(index, Index):
            self.index = index
        else:
            self.index = Index(index)
        
        # Create columns index
        if isinstance(columns, Index):
            self.columns = columns
        else:
            self.columns = Index(col_names)
        
        # Store data as dict of lists
        self._data = {}
        for col in self.columns.values:
            if col in data:
                self._data[col] = list(data[col])
            else:
                self._data[col] = [None] * nrows
    
    def _init_from_lists(
        self,
        data: List[List[Any]],
        index: Optional[Union[List[Any], Index]],
        columns: Optional[Union[List[str], Index]]
    ):
        """Initialize from list of lists (rows)"""
        if not data:
            nrows = 0
            ncols = 0
        else:
            nrows = len(data)
            ncols = len(data[0]) if data else 0
        
        # Create index
        if index is None:
            self.index = Index(list(range(nrows)))
        elif isinstance(index, Index):
            self.index = index
        else:
            self.index = Index(index)
        
        # Create columns
        if columns is None:
            col_names = [f"col_{i}" for i in range(ncols)]
        else:
            col_names = columns if not isinstance(columns, Index) else columns.values
        
        self.columns = Index(col_names)
        
        # Convert to column-oriented storage
        self._data = {}
        for i, col in enumerate(self.columns.values):
            self._data[col] = [row[i] if i < len(row) else None for row in data]
    
    def _init_from_records(
        self,
        data: List[Dict[str, Any]],
        index: Optional[Union[List[Any], Index]],
        columns: Optional[Union[List[str], Index]]
    ):
        """Initialize from list of dicts (records)"""
        if not data:
            nrows = 0
            col_names = columns if columns is not None else []
        else:
            nrows = len(data)
            # Get all unique keys from records
            all_keys = set()
            for record in data:
                all_keys.update(record.keys())
            col_names = columns if columns is not None else sorted(all_keys)
        
        # Create index
        if index is None:
            self.index = Index(list(range(nrows)))
        elif isinstance(index, Index):
            self.index = index
        else:
            self.index = Index(index)
        
        self.columns = Index(col_names)
        
        # Convert to column-oriented storage
        self._data = {}
        for col in self.columns.values:
            self._data[col] = [record.get(col) for record in data]
    
    @property
    def shape(self) -> Tuple[int, int]:
        """Return tuple of (nrows, ncols)"""
        return (len(self.index), len(self.columns))
    
    @property
    def size(self) -> int:
        """Return total number of elements"""
        return self.shape[0] * self.shape[1]
    
    @property
    def dtypes(self) -> Dict[str, DataType]:
        """Return data types of each column"""
        dtypes = {}
        for col in self.columns.values:
            series = self[col]
            dtypes[col] = series.dtype
        return dtypes
    
    @property
    def values(self) -> List[List[Any]]:
        """Return DataFrame values as list of lists (rows)"""
        rows = []
        for i in range(len(self.index)):
            row = [self._data[col][i] for col in self.columns.values]
            rows.append(row)
        return rows
    
    def __len__(self) -> int:
        """Number of rows"""
        return len(self.index)
    
    def __getitem__(self, key: Union[str, List[str]]) -> Union[Series, 'DataFrame']:
        """
        Get column(s) by name
        
        Args:
            key: Column name or list of column names
            
        Returns:
            Series for single column, DataFrame for multiple columns
        """
        if isinstance(key, str):
            # Single column - return Series
            if key not in self.columns:
                raise KeyError(f"Column '{key}' not found")
            return Series(
                self._data[key],
                index=self.index.copy(),
                name=key
            )
        elif isinstance(key, list):
            # Multiple columns - return DataFrame
            subset_data = {col: self._data[col] for col in key}
            return DataFrame(subset_data, index=self.index.copy(), columns=key)
        else:
            raise TypeError(f"Invalid key type: {type(key)}")
    
    def __setitem__(self, key: str, value: Union[List[Any], Series, Any]) -> None:
        """
        Set column values
        
        Args:
            key: Column name
            value: New values (list, Series, or scalar)
        """
        # Handle scalar value
        if not isinstance(value, (list, Series)):
            value = [value] * len(self.index)
        
        # Handle Series
        if isinstance(value, Series):
            value = value.values
        
        # Validate length
        if len(value) != len(self.index):
            raise ValueError(f"Length mismatch: expected {len(self.index)}, got {len(value)}")
        
        # Add column if it doesn't exist
        if key not in self.columns:
            new_cols = self.columns.values + [key]
            self.columns = Index(new_cols)
        
        self._data[key] = list(value)
    
    def head(self, n: int = 5) -> 'DataFrame':
        """Return first n rows"""
        subset_data = {col: self._data[col][:n] for col in self.columns.values}
        return DataFrame(subset_data, index=self.index[:n], columns=self.columns.values)
    
    def tail(self, n: int = 5) -> 'DataFrame':
        """Return last n rows"""
        subset_data = {col: self._data[col][-n:] for col in self.columns.values}
        return DataFrame(subset_data, index=self.index[-n:], columns=self.columns.values)
    
    def copy(self) -> 'DataFrame':
        """Make a deep copy of the DataFrame"""
        data_copy = {col: self._data[col].copy() for col in self.columns.values}
        return DataFrame(
            data_copy,
            index=self.index.copy(),
            columns=self.columns.copy()
        )
    
    def to_dict(self, orient: str = 'dict') -> Union[Dict, List]:
        """
        Convert DataFrame to dictionary
        
        Args:
            orient: Format of returned dict
                - 'dict': {column -> {index -> value}}
                - 'list': {column -> [values]}
                - 'records': [{column -> value}, ...]
                
        Returns:
            Dictionary in specified format
        """
        if orient == 'dict':
            result = {}
            for col in self.columns.values:
                result[col] = {self.index[i]: self._data[col][i] for i in range(len(self.index))}
            return result
        elif orient == 'list':
            return {col: self._data[col].copy() for col in self.columns.values}
        elif orient == 'records':
            records = []
            for i in range(len(self.index)):
                record = {col: self._data[col][i] for col in self.columns.values}
                records.append(record)
            return records
        else:
            raise ValueError(f"Invalid orient: {orient}")
    
    def __repr__(self) -> str:
        """String representation"""
        lines = []
        
        # Header
        header = "    " + "  ".join(f"{col:<12}" for col in self.columns.values)
        lines.append(header)
        
        # Rows (limit to 10)
        for i in range(min(len(self.index), 10)):
            row_data = [str(self._data[col][i])[:12] for col in self.columns.values]
            row = f"{str(self.index[i]):<4}" + "  ".join(f"{val:<12}" for val in row_data)
            lines.append(row)
        
        if len(self.index) > 10:
            lines.append("...")
        
        lines.append(f"\n[{len(self.index)} rows x {len(self.columns)} columns]")
        return "\n".join(lines)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def series(
    data: Union[List[Any], Dict[Any, Any]],
    index: Optional[List[Any]] = None,
    name: Optional[str] = None,
    dtype: Optional[DataType] = None
) -> Series:
    """
    Create a Series
    
    Args:
        data: Series values
        index: Index labels
        name: Series name
        dtype: Data type
        
    Returns:
        Series object
    """
    return Series(data, index=index, name=name, dtype=dtype)


def dataframe(
    data: Optional[Union[Dict[str, List[Any]], List[List[Any]], List[Dict[str, Any]]]] = None,
    index: Optional[List[Any]] = None,
    columns: Optional[List[str]] = None
) -> DataFrame:
    """
    Create a DataFrame
    
    Args:
        data: DataFrame data
        index: Row labels
        columns: Column labels
        
    Returns:
        DataFrame object
    """
    return DataFrame(data, index=index, columns=columns)
