"""
Module 166: Data Cleaning

Provides data cleaning and validation capabilities including:
- Missing value (NaN/None) handling
- Duplicate detection and removal
- Data validation
- Type conversion and casting

Clinical-grade implementation following Pandas methodology.
"""

from typing import List, Union, Any, Optional, Callable, Dict
from dataclasses import dataclass
from enum import Enum
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_manipulation.data_structures import Series, DataFrame, Index, DataType


# ============================================================================
# ENUMERATIONS
# ============================================================================

class FillMethod(Enum):
    """Methods for filling missing values"""
    FORWARD = "forward"  # Forward fill (propagate last valid value)
    BACKWARD = "backward"  # Backward fill (use next valid value)
    MEAN = "mean"  # Fill with column mean
    MEDIAN = "median"  # Fill with column median
    MODE = "mode"  # Fill with most common value
    CONSTANT = "constant"  # Fill with specified constant


class ValidationLevel(Enum):
    """Validation strictness levels"""
    STRICT = "strict"  # Raise errors on violations
    WARN = "warn"  # Log warnings but continue
    SILENT = "silent"  # No warnings, just mark violations


class DuplicateKeep(Enum):
    """Which duplicates to keep"""
    FIRST = "first"  # Keep first occurrence
    LAST = "last"  # Keep last occurrence
    NONE = "none"  # Remove all duplicates


# ============================================================================
# NAN HANDLER
# ============================================================================

class NaNHandler:
    """
    Handle missing values (None/NaN) in Series and DataFrame.
    
    Provides detection, removal, and filling of missing values.
    """
    
    @staticmethod
    def isna(obj: Union[Series, DataFrame]) -> Union[Series, DataFrame]:
        """
        Detect missing values
        
        Args:
            obj: Series or DataFrame to check
            
        Returns:
            Boolean Series/DataFrame indicating missing values
        """
        if isinstance(obj, Series):
            mask = [val is None for val in obj.values]
            return Series(mask, index=obj.index.copy(), name=f"{obj.name}_isna")
        else:
            # DataFrame
            data = {}
            for col in obj.columns.values:
                data[col] = [val is None for val in obj[col].values]
            return DataFrame(data, index=obj.index.copy(), columns=obj.columns.values)
    
    @staticmethod
    def notna(obj: Union[Series, DataFrame]) -> Union[Series, DataFrame]:
        """
        Detect non-missing values
        
        Args:
            obj: Series or DataFrame to check
            
        Returns:
            Boolean Series/DataFrame indicating non-missing values
        """
        if isinstance(obj, Series):
            mask = [val is not None for val in obj.values]
            return Series(mask, index=obj.index.copy(), name=f"{obj.name}_notna")
        else:
            # DataFrame
            data = {}
            for col in obj.columns.values:
                data[col] = [val is not None for val in obj[col].values]
            return DataFrame(data, index=obj.index.copy(), columns=obj.columns.values)
    
    @staticmethod
    def dropna(
        obj: Union[Series, DataFrame],
        axis: int = 0,
        how: str = "any"
    ) -> Union[Series, DataFrame]:
        """
        Remove missing values
        
        Args:
            obj: Series or DataFrame to clean
            axis: 0 for rows, 1 for columns (DataFrame only)
            how: 'any' to drop if any NA, 'all' to drop if all NA
            
        Returns:
            Object with missing values removed
        """
        if isinstance(obj, Series):
            # Remove None values
            non_na_indices = [i for i, val in enumerate(obj.values) if val is not None]
            if not non_na_indices:
                return Series([], index=[], name=obj.name)
            
            clean_data = [obj.values[i] for i in non_na_indices]
            clean_index = [obj.index[i] for i in non_na_indices]
            return Series(clean_data, index=clean_index, name=obj.name, dtype=obj.dtype)
        else:
            # DataFrame
            if axis == 0:
                # Drop rows
                keep_rows = []
                for i in range(len(obj)):
                    row_values = [obj._data[col][i] for col in obj.columns.values]
                    
                    if how == "any":
                        # Keep if no NaN values
                        if all(val is not None for val in row_values):
                            keep_rows.append(i)
                    else:  # how == "all"
                        # Keep if at least one non-NaN value
                        if any(val is not None for val in row_values):
                            keep_rows.append(i)
                
                if not keep_rows:
                    return DataFrame({col: [] for col in obj.columns.values})
                
                clean_data = {col: [obj._data[col][i] for i in keep_rows] for col in obj.columns.values}
                clean_index = [obj.index[i] for i in keep_rows]
                return DataFrame(clean_data, index=clean_index, columns=obj.columns.values)
            else:
                # Drop columns
                keep_cols = []
                for col in obj.columns.values:
                    col_values = obj[col].values
                    
                    if how == "any":
                        # Keep if no NaN values
                        if all(val is not None for val in col_values):
                            keep_cols.append(col)
                    else:  # how == "all"
                        # Keep if at least one non-NaN value
                        if any(val is not None for val in col_values):
                            keep_cols.append(col)
                
                if not keep_cols:
                    return DataFrame({})
                
                clean_data = {col: obj[col].values.copy() for col in keep_cols}
                return DataFrame(clean_data, index=obj.index.copy(), columns=keep_cols)
    
    @staticmethod
    def fillna(
        obj: Union[Series, DataFrame],
        value: Any = None,
        method: Optional[Union[str, FillMethod]] = None
    ) -> Union[Series, DataFrame]:
        """
        Fill missing values
        
        Args:
            obj: Series or DataFrame to fill
            value: Value to use for filling (if method is None)
            method: Fill method (forward, backward, mean, median, mode)
            
        Returns:
            Object with missing values filled
        """
        if isinstance(obj, Series):
            return NaNHandler._fillna_series(obj, value, method)
        else:
            # DataFrame - apply to each column
            filled_data = {}
            for col in obj.columns.values:
                series = obj[col]
                filled_series = NaNHandler._fillna_series(series, value, method)
                filled_data[col] = filled_series.values
            
            return DataFrame(filled_data, index=obj.index.copy(), columns=obj.columns.values)
    
    @staticmethod
    def _fillna_series(
        series: Series,
        value: Any = None,
        method: Optional[Union[str, FillMethod]] = None
    ) -> Series:
        """Fill missing values in a Series"""
        filled_values = series.values.copy()
        
        if method is not None:
            method_str = method.value if isinstance(method, FillMethod) else method
            
            if method_str == "forward":
                # Forward fill
                last_valid = None
                for i in range(len(filled_values)):
                    if filled_values[i] is not None:
                        last_valid = filled_values[i]
                    elif last_valid is not None:
                        filled_values[i] = last_valid
            
            elif method_str == "backward":
                # Backward fill
                next_valid = None
                for i in range(len(filled_values) - 1, -1, -1):
                    if filled_values[i] is not None:
                        next_valid = filled_values[i]
                    elif next_valid is not None:
                        filled_values[i] = next_valid
            
            elif method_str == "mean":
                # Fill with mean
                valid_values = [v for v in filled_values if v is not None and isinstance(v, (int, float))]
                if valid_values:
                    mean_val = sum(valid_values) / len(valid_values)
                    filled_values = [mean_val if v is None else v for v in filled_values]
            
            elif method_str == "median":
                # Fill with median
                valid_values = [v for v in filled_values if v is not None and isinstance(v, (int, float))]
                if valid_values:
                    sorted_vals = sorted(valid_values)
                    n = len(sorted_vals)
                    median_val = sorted_vals[n // 2] if n % 2 == 1 else (sorted_vals[n//2 - 1] + sorted_vals[n//2]) / 2
                    filled_values = [median_val if v is None else v for v in filled_values]
            
            elif method_str == "mode":
                # Fill with mode (most common value)
                valid_values = [v for v in filled_values if v is not None]
                if valid_values:
                    from collections import Counter
                    mode_val = Counter(valid_values).most_common(1)[0][0]
                    filled_values = [mode_val if v is None else v for v in filled_values]
        
        else:
            # Fill with constant value
            if value is not None:
                filled_values = [value if v is None else v for v in filled_values]
        
        return Series(filled_values, index=series.index.copy(), name=series.name, dtype=series.dtype)


# ============================================================================
# DUPLICATE HANDLER
# ============================================================================

class DuplicateHandler:
    """
    Handle duplicate rows in DataFrame.
    
    Provides detection and removal of duplicate records.
    """
    
    @staticmethod
    def duplicated(
        df: DataFrame,
        subset: Optional[List[str]] = None,
        keep: Union[str, DuplicateKeep] = DuplicateKeep.FIRST
    ) -> Series:
        """
        Identify duplicate rows
        
        Args:
            df: DataFrame to check
            subset: Columns to consider (None for all columns)
            keep: Which duplicates to mark as False
            
        Returns:
            Boolean Series indicating duplicate rows
        """
        columns = subset if subset else df.columns.values
        keep_str = keep.value if isinstance(keep, DuplicateKeep) else keep
        
        # Track seen combinations
        seen = {}
        marks = []
        
        for i in range(len(df)):
            # Create key from row values
            key = tuple(df[col].values[i] for col in columns)
            
            if key in seen:
                # Duplicate found
                if keep_str == "first":
                    marks.append(True)  # Mark current as duplicate
                elif keep_str == "last":
                    # Mark previous as duplicate, current as not
                    prev_idx = seen[key]
                    marks[prev_idx] = True
                    marks.append(False)
                    seen[key] = i
                else:  # keep == "none"
                    marks.append(True)
            else:
                # First occurrence
                seen[key] = i
                marks.append(False)
        
        # If keep="none", mark all occurrences as duplicates
        if keep_str == "none":
            final_marks = []
            key_counts = {}
            
            # Count occurrences
            for i in range(len(df)):
                key = tuple(df[col].values[i] for col in columns)
                key_counts[key] = key_counts.get(key, 0) + 1
            
            # Mark all if count > 1
            for i in range(len(df)):
                key = tuple(df[col].values[i] for col in columns)
                final_marks.append(key_counts[key] > 1)
            
            marks = final_marks
        
        return Series(marks, index=df.index.copy(), name='duplicated')
    
    @staticmethod
    def drop_duplicates(
        df: DataFrame,
        subset: Optional[List[str]] = None,
        keep: Union[str, DuplicateKeep] = DuplicateKeep.FIRST
    ) -> DataFrame:
        """
        Remove duplicate rows
        
        Args:
            df: DataFrame to clean
            subset: Columns to consider (None for all columns)
            keep: Which duplicates to keep
            
        Returns:
            DataFrame with duplicates removed
        """
        is_duplicate = DuplicateHandler.duplicated(df, subset, keep)
        
        # Keep non-duplicate rows
        keep_indices = [i for i in range(len(df)) if not is_duplicate.values[i]]
        
        if not keep_indices:
            return DataFrame({col: [] for col in df.columns.values})
        
        clean_data = {col: [df._data[col][i] for i in keep_indices] for col in df.columns.values}
        clean_index = [df.index[i] for i in keep_indices]
        
        return DataFrame(clean_data, index=clean_index, columns=df.columns.values)


# ============================================================================
# VALIDATOR
# ============================================================================

@dataclass
class ValidationRule:
    """Data validation rule"""
    name: str
    condition: Callable[[Any], bool]
    message: str
    column: Optional[str] = None


@dataclass
class ValidationResult:
    """Validation result"""
    valid: bool
    violations: List[Dict[str, Any]]
    total_checked: int
    
    @property
    def violation_count(self) -> int:
        return len(self.violations)
    
    @property
    def pass_rate(self) -> float:
        if self.total_checked == 0:
            return 1.0
        return (self.total_checked - self.violation_count) / self.total_checked


class Validator:
    """
    Data validation framework.
    
    Apply validation rules and collect violations.
    """
    
    def __init__(self, level: ValidationLevel = ValidationLevel.WARN):
        """
        Initialize validator
        
        Args:
            level: Validation strictness level
        """
        self.level = level
        self.rules: List[ValidationRule] = []
    
    def add_rule(
        self,
        name: str,
        condition: Callable[[Any], bool],
        message: str,
        column: Optional[str] = None
    ) -> None:
        """
        Add validation rule
        
        Args:
            name: Rule name
            condition: Validation function
            message: Error message
            column: Column to apply to (None for all)
        """
        self.rules.append(ValidationRule(name, condition, message, column))
    
    def validate_series(self, series: Series) -> ValidationResult:
        """
        Validate a Series
        
        Args:
            series: Series to validate
            
        Returns:
            ValidationResult
        """
        violations = []
        total = len(series)
        
        for rule in self.rules:
            if rule.column and rule.column != series.name:
                continue
            
            for i, val in enumerate(series.values):
                try:
                    if not rule.condition(val):
                        violations.append({
                            'rule': rule.name,
                            'index': series.index[i],
                            'value': val,
                            'message': rule.message
                        })
                except Exception as e:
                    violations.append({
                        'rule': rule.name,
                        'index': series.index[i],
                        'value': val,
                        'message': f"Validation error: {str(e)}"
                    })
        
        valid = len(violations) == 0
        
        if not valid and self.level == ValidationLevel.STRICT:
            raise ValueError(f"Validation failed: {len(violations)} violations found")
        
        return ValidationResult(valid, violations, total)
    
    def validate_dataframe(self, df: DataFrame) -> ValidationResult:
        """
        Validate a DataFrame
        
        Args:
            df: DataFrame to validate
            
        Returns:
            ValidationResult
        """
        violations = []
        total = 0
        
        for col in df.columns.values:
            series = df[col]
            total += len(series)
            
            for rule in self.rules:
                if rule.column and rule.column != col:
                    continue
                
                for i, val in enumerate(series.values):
                    try:
                        if not rule.condition(val):
                            violations.append({
                                'rule': rule.name,
                                'column': col,
                                'index': df.index[i],
                                'value': val,
                                'message': rule.message
                            })
                    except Exception as e:
                        violations.append({
                            'rule': rule.name,
                            'column': col,
                            'index': df.index[i],
                            'value': val,
                            'message': f"Validation error: {str(e)}"
                        })
        
        valid = len(violations) == 0
        
        if not valid and self.level == ValidationLevel.STRICT:
            raise ValueError(f"Validation failed: {len(violations)} violations found")
        
        return ValidationResult(valid, violations, total)


# ============================================================================
# TYPE CONVERTER
# ============================================================================

class TypeConverter:
    """
    Data type conversion utilities.
    
    Convert between types with error handling.
    """
    
    @staticmethod
    def astype(obj: Union[Series, DataFrame], dtype: Union[DataType, str, Dict[str, DataType]]) -> Union[Series, DataFrame]:
        """
        Convert data type
        
        Args:
            obj: Series or DataFrame to convert
            dtype: Target data type(s)
            
        Returns:
            Converted object
        """
        if isinstance(obj, Series):
            target_type = dtype.value if isinstance(dtype, DataType) else dtype
            converted = TypeConverter._convert_series(obj, target_type)
            return Series(converted, index=obj.index.copy(), name=obj.name)
        else:
            # DataFrame
            if isinstance(dtype, dict):
                # Different type for each column
                converted_data = {}
                for col in obj.columns.values:
                    if col in dtype:
                        target = dtype[col].value if isinstance(dtype[col], DataType) else dtype[col]
                        converted_data[col] = TypeConverter._convert_series(obj[col], target)
                    else:
                        converted_data[col] = obj[col].values.copy()
                
                return DataFrame(converted_data, index=obj.index.copy(), columns=obj.columns.values)
            else:
                # Same type for all columns
                target_type = dtype.value if isinstance(dtype, DataType) else dtype
                converted_data = {}
                for col in obj.columns.values:
                    converted_data[col] = TypeConverter._convert_series(obj[col], target_type)
                
                return DataFrame(converted_data, index=obj.index.copy(), columns=obj.columns.values)
    
    @staticmethod
    def _convert_series(series: Series, target_type: str) -> List[Any]:
        """Convert Series values to target type"""
        converted = []
        
        for val in series.values:
            if val is None:
                converted.append(None)
                continue
            
            try:
                if target_type in ('int', 'INT'):
                    converted.append(int(val))
                elif target_type in ('float', 'FLOAT'):
                    converted.append(float(val))
                elif target_type in ('str', 'string', 'STRING'):
                    converted.append(str(val))
                elif target_type in ('bool', 'BOOL'):
                    converted.append(bool(val))
                else:
                    converted.append(val)
            except (ValueError, TypeError):
                # Keep original value if conversion fails
                converted.append(val)
        
        return converted
    
    @staticmethod
    def to_numeric(series: Series, errors: str = 'coerce') -> Series:
        """
        Convert Series to numeric type
        
        Args:
            series: Series to convert
            errors: 'raise', 'coerce' (to None), or 'ignore'
            
        Returns:
            Numeric Series
        """
        converted = []
        
        for val in series.values:
            if val is None:
                converted.append(None)
                continue
            
            try:
                # Try int first
                if isinstance(val, (int, float)):
                    converted.append(val)
                elif isinstance(val, str):
                    # Try parsing
                    if '.' in val:
                        converted.append(float(val))
                    else:
                        converted.append(int(val))
                else:
                    converted.append(float(val))
            except (ValueError, TypeError) as e:
                if errors == 'raise':
                    raise ValueError(f"Cannot convert '{val}' to numeric") from e
                elif errors == 'coerce':
                    converted.append(None)
                else:  # errors == 'ignore'
                    converted.append(val)
        
        return Series(converted, index=series.index.copy(), name=series.name)
    
    @staticmethod
    def to_datetime(series: Series, format: Optional[str] = None) -> Series:
        """
        Convert Series to datetime strings
        
        Args:
            series: Series to convert
            format: Date format (not implemented - placeholder)
            
        Returns:
            Series with datetime strings
        """
        # Simplified datetime conversion (just converts to string)
        converted = [str(val) if val is not None else None for val in series.values]
        return Series(converted, index=series.index.copy(), name=series.name)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def isna(obj: Union[Series, DataFrame]) -> Union[Series, DataFrame]:
    """Check for missing values"""
    return NaNHandler.isna(obj)


def notna(obj: Union[Series, DataFrame]) -> Union[Series, DataFrame]:
    """Check for non-missing values"""
    return NaNHandler.notna(obj)


def dropna(obj: Union[Series, DataFrame], axis: int = 0, how: str = "any") -> Union[Series, DataFrame]:
    """Remove missing values"""
    return NaNHandler.dropna(obj, axis, how)


def fillna(obj: Union[Series, DataFrame], value: Any = None, method: Optional[str] = None) -> Union[Series, DataFrame]:
    """Fill missing values"""
    return NaNHandler.fillna(obj, value, method)


def drop_duplicates(df: DataFrame, subset: Optional[List[str]] = None, keep: str = "first") -> DataFrame:
    """Remove duplicate rows"""
    return DuplicateHandler.drop_duplicates(df, subset, keep)
