"""
Data Manipulation Module System
=================================

Comprehensive data manipulation framework providing:
- Advanced data structures (Series, DataFrame, Index)
- Data access and indexing (.loc, .iloc, boolean indexing)
- Data cleaning (missing values, duplicates, validation)
- Data transformation (GroupBy, pivot, aggregation)
- Data I/O (CSV, JSON, SQL, Excel)

Clinical-grade implementation following Pandas methodology.

Modules (5):
1. data_structures - Core data structures (Series, DataFrame, Index)
2. data_access - Label and integer-based indexing
3. data_cleaning - Missing values, duplicates, validation
4. data_transformation - GroupBy, pivot, aggregation
5. data_io - File I/O in multiple formats

Author: Veritaxis Framework
Date: November 2, 2025
"""

# Core data structures
from .data_structures import (
    Series,
    DataFrame,
    Index,
    DataType
)

# Data access
from .data_access import (
    LocationIndexer,
    IntegerLocationIndexer,
    BooleanIndexer,
    QueryEngine
)

# Data cleaning
from .data_cleaning import (
    NaNHandler,
    DuplicateHandler,
    Validator,
    TypeConverter,
    FillMethod,
    ValidationLevel,
    DuplicateKeep
)

# Data transformation
from .data_transformation import (
    GroupBy,
    Pivot,
    Aggregator,
    Reshaper,
    AggregateFunction,
    PivotFillMethod
)

# Data I/O
from .data_io import (
    CSVReader,
    CSVWriter,
    JSONHandler,
    DatabaseConnector,
    FileFormatDetector,
    FileFormat,
    CSVDelimiter,
    JSONOrientation
)

__all__ = [
    # Data structures
    "Series",
    "DataFrame",
    "Index",
    "DataType",
    
    # Data access
    "LocationIndexer",
    "IntegerLocationIndexer",
    "BooleanIndexer",
    "QueryEngine",
    
    # Data cleaning
    "NaNHandler",
    "DuplicateHandler",
    "Validator",
    "TypeConverter",
    "FillMethod",
    "ValidationLevel",
    "DuplicateKeep",
    
    # Data transformation
    "GroupBy",
    "Pivot",
    "Aggregator",
    "Reshaper",
    "AggregateFunction",
    "PivotFillMethod",
    
    # Data I/O
    "CSVReader",
    "CSVWriter",
    "JSONHandler",
    "DatabaseConnector",
    "FileFormatDetector",
    "FileFormat",
    "CSVDelimiter",
    "JSONOrientation",
]
