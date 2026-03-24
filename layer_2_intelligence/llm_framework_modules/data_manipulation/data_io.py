"""
Module 165: Data I/O

Provides data input/output capabilities including:
- CSV reading and writing
- JSON import/export
- Database connectivity (SQLite)
- File format detection

Clinical-grade implementation following Pandas methodology.
"""

from typing import List, Union, Any, Optional, Dict, TextIO
from dataclasses import dataclass
from enum import Enum
import json
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_manipulation.data_structures import Series, DataFrame, Index, DataType


# ============================================================================
# ENUMERATIONS
# ============================================================================

class FileFormat(Enum):
    """Supported file formats"""
    CSV = "csv"
    JSON = "json"
    SQLITE = "sqlite"
    UNKNOWN = "unknown"


class CSVDelimiter(Enum):
    """Common CSV delimiters"""
    COMMA = ","
    TAB = "\t"
    SEMICOLON = ";"
    PIPE = "|"


class JSONOrientation(Enum):
    """JSON data orientation"""
    RECORDS = "records"  # [{col: val}, {col: val}]
    COLUMNS = "columns"  # {col: [val1, val2]}
    VALUES = "values"    # [[val1, val2], [val3, val4]]
    INDEX = "index"      # {index: {col: val}}


# ============================================================================
# CSV READER
# ============================================================================

class CSVReader:
    """
    CSV file reader with automatic type inference.
    
    Reads CSV files into DataFrame format.
    """
    
    def __init__(
        self,
        delimiter: str = ",",
        has_header: bool = True,
        skip_rows: int = 0,
        encoding: str = "utf-8"
    ):
        """
        Initialize CSV reader
        
        Args:
            delimiter: Field delimiter
            has_header: Whether first row is header
            skip_rows: Number of rows to skip at start
            encoding: File encoding
        """
        self.delimiter = delimiter
        self.has_header = has_header
        self.skip_rows = skip_rows
        self.encoding = encoding
    
    def read(self, filepath: str) -> DataFrame:
        """
        Read CSV file into DataFrame
        
        Args:
            filepath: Path to CSV file
            
        Returns:
            DataFrame with CSV data
        """
        with open(filepath, 'r', encoding=self.encoding) as f:
            return self.read_file(f)
    
    def read_file(self, file: TextIO) -> DataFrame:
        """
        Read CSV from file object
        
        Args:
            file: File-like object
            
        Returns:
            DataFrame with CSV data
        """
        lines = file.readlines()
        
        # Skip initial rows
        lines = lines[self.skip_rows:]
        
        if not lines:
            return DataFrame({})
        
        # Parse header
        if self.has_header:
            header_line = lines[0].strip()
            columns = self._parse_line(header_line)
            data_lines = lines[1:]
        else:
            # Auto-generate column names
            first_line = lines[0].strip()
            num_cols = len(self._parse_line(first_line))
            columns = [f"col_{i}" for i in range(num_cols)]
            data_lines = lines
        
        # Parse data
        data = {col: [] for col in columns}
        
        for line in data_lines:
            line = line.strip()
            if not line:
                continue
            
            values = self._parse_line(line)
            
            # Ensure we have the right number of values
            if len(values) != len(columns):
                # Pad or truncate as needed
                values = values[:len(columns)] + [''] * (len(columns) - len(values))
            
            for col, val in zip(columns, values):
                data[col].append(self._infer_value(val))
        
        return DataFrame(data, columns=columns)
    
    def _parse_line(self, line: str) -> List[str]:
        """Parse a CSV line into fields"""
        # Simple CSV parsing (doesn't handle quoted fields with delimiters)
        fields = line.split(self.delimiter)
        return [field.strip() for field in fields]
    
    def _infer_value(self, value: str) -> Any:
        """Infer and convert value type"""
        value = value.strip()
        
        if not value:
            return None
        
        # Try int
        try:
            return int(value)
        except ValueError:
            pass
        
        # Try float
        try:
            return float(value)
        except ValueError:
            pass
        
        # Return as string
        return value


# ============================================================================
# CSV WRITER
# ============================================================================

class CSVWriter:
    """
    CSV file writer.
    
    Writes DataFrame to CSV format.
    """
    
    def __init__(
        self,
        delimiter: str = ",",
        include_header: bool = True,
        include_index: bool = False,
        encoding: str = "utf-8"
    ):
        """
        Initialize CSV writer
        
        Args:
            delimiter: Field delimiter
            include_header: Whether to write header row
            include_index: Whether to write index column
            encoding: File encoding
        """
        self.delimiter = delimiter
        self.include_header = include_header
        self.include_index = include_index
        self.encoding = encoding
    
    def write(self, df: DataFrame, filepath: str) -> None:
        """
        Write DataFrame to CSV file
        
        Args:
            df: DataFrame to write
            filepath: Output file path
        """
        with open(filepath, 'w', encoding=self.encoding) as f:
            self.write_file(df, f)
    
    def write_file(self, df: DataFrame, file: TextIO) -> None:
        """
        Write DataFrame to file object
        
        Args:
            df: DataFrame to write
            file: File-like object
        """
        # Write header
        if self.include_header:
            columns = df.columns.values
            if self.include_index:
                file.write(f"index{self.delimiter}")
            file.write(self.delimiter.join(str(col) for col in columns))
            file.write("\n")
        
        # Write data
        for i in range(len(df)):
            if self.include_index:
                file.write(f"{df.index[i]}{self.delimiter}")
            
            row_values = [df._data[col][i] for col in df.columns.values]
            file.write(self.delimiter.join(str(val) if val is not None else '' for val in row_values))
            file.write("\n")
    
    def to_string(self, df: DataFrame) -> str:
        """
        Convert DataFrame to CSV string
        
        Args:
            df: DataFrame to convert
            
        Returns:
            CSV string
        """
        lines = []
        
        # Header
        if self.include_header:
            if self.include_index:
                lines.append(f"index{self.delimiter}")
            lines.append(self.delimiter.join(str(col) for col in df.columns.values))
        
        # Data
        for i in range(len(df)):
            row_parts = []
            if self.include_index:
                row_parts.append(str(df.index[i]))
            
            row_parts.extend(str(df._data[col][i]) if df._data[col][i] is not None else '' 
                           for col in df.columns.values)
            lines.append(self.delimiter.join(row_parts))
        
        return "\n".join(lines)


# ============================================================================
# JSON HANDLER
# ============================================================================

class JSONHandler:
    """
    JSON import/export handler.
    
    Handles JSON reading and writing with multiple orientations.
    """
    
    @staticmethod
    def read_json(
        filepath: str,
        orient: Union[str, JSONOrientation] = JSONOrientation.RECORDS,
        encoding: str = "utf-8"
    ) -> DataFrame:
        """
        Read JSON file into DataFrame
        
        Args:
            filepath: Path to JSON file
            orient: JSON data orientation
            encoding: File encoding
            
        Returns:
            DataFrame with JSON data
        """
        with open(filepath, 'r', encoding=encoding) as f:
            data = json.load(f)
        
        return JSONHandler.from_dict(data, orient)
    
    @staticmethod
    def from_dict(
        data: Union[Dict, List],
        orient: Union[str, JSONOrientation] = JSONOrientation.RECORDS
    ) -> DataFrame:
        """
        Create DataFrame from dictionary/list
        
        Args:
            data: JSON data structure
            orient: Data orientation
            
        Returns:
            DataFrame
        """
        orient_val = orient.value if isinstance(orient, JSONOrientation) else orient
        
        if orient_val == 'records':
            # [{col: val}, {col: val}]
            if not data:
                return DataFrame({})
            
            # Get all columns
            all_cols = set()
            for record in data:
                all_cols.update(record.keys())
            all_cols = sorted(all_cols)
            
            # Build column data
            df_data = {col: [] for col in all_cols}
            for record in data:
                for col in all_cols:
                    df_data[col].append(record.get(col))
            
            return DataFrame(df_data)
        
        elif orient_val == 'columns':
            # {col: [val1, val2]}
            return DataFrame(data)
        
        elif orient_val == 'values':
            # [[val1, val2], [val3, val4]]
            if not data or not data[0]:
                return DataFrame({})
            
            num_cols = len(data[0])
            columns = [f"col_{i}" for i in range(num_cols)]
            df_data = {col: [] for col in columns}
            
            for row in data:
                for i, val in enumerate(row):
                    df_data[columns[i]].append(val)
            
            return DataFrame(df_data, columns=columns)
        
        elif orient_val == 'index':
            # {index: {col: val}}
            if not data:
                return DataFrame({})
            
            indices = list(data.keys())
            first_record = data[indices[0]]
            columns = list(first_record.keys())
            
            df_data = {col: [] for col in columns}
            for idx in indices:
                record = data[idx]
                for col in columns:
                    df_data[col].append(record.get(col))
            
            return DataFrame(df_data, index=indices, columns=columns)
        
        else:
            raise ValueError(f"Unknown orientation: {orient_val}")
    
    @staticmethod
    def write_json(
        df: DataFrame,
        filepath: str,
        orient: Union[str, JSONOrientation] = JSONOrientation.RECORDS,
        indent: Optional[int] = 2,
        encoding: str = "utf-8"
    ) -> None:
        """
        Write DataFrame to JSON file
        
        Args:
            df: DataFrame to write
            filepath: Output file path
            orient: JSON data orientation
            indent: JSON indentation (None for compact)
            encoding: File encoding
        """
        data = JSONHandler.to_dict(df, orient)
        
        with open(filepath, 'w', encoding=encoding) as f:
            json.dump(data, f, indent=indent)
    
    @staticmethod
    def to_dict(
        df: DataFrame,
        orient: Union[str, JSONOrientation] = JSONOrientation.RECORDS
    ) -> Union[Dict, List]:
        """
        Convert DataFrame to dictionary/list
        
        Args:
            df: DataFrame to convert
            orient: Data orientation
            
        Returns:
            Dictionary or list representation
        """
        orient_val = orient.value if isinstance(orient, JSONOrientation) else orient
        
        if orient_val == 'records':
            # [{col: val}, {col: val}]
            return df.to_dict(orient='records')
        
        elif orient_val == 'columns':
            # {col: [val1, val2]}
            return df.to_dict(orient='list')
        
        elif orient_val == 'values':
            # [[val1, val2], [val3, val4]]
            return df.values
        
        elif orient_val == 'index':
            # {index: {col: val}}
            result = {}
            for i in range(len(df)):
                idx = df.index[i]
                result[idx] = {col: df._data[col][i] for col in df.columns.values}
            return result
        
        else:
            raise ValueError(f"Unknown orientation: {orient_val}")


# ============================================================================
# DATABASE CONNECTOR
# ============================================================================

class DatabaseConnector:
    """
    Simple SQLite database connector.
    
    Provides basic SQL query and table operations.
    """
    
    def __init__(self, database_path: str):
        """
        Initialize database connector
        
        Args:
            database_path: Path to SQLite database file
        """
        self.database_path = database_path
        self._connection = None
    
    def connect(self) -> None:
        """Establish database connection"""
        try:
            import sqlite3
            self._connection = sqlite3.connect(self.database_path)
        except ImportError:
            raise ImportError("sqlite3 module not available")
    
    def close(self) -> None:
        """Close database connection"""
        if self._connection:
            self._connection.close()
            self._connection = None
    
    def execute_query(self, query: str) -> DataFrame:
        """
        Execute SQL query and return results
        
        Args:
            query: SQL query string
            
        Returns:
            DataFrame with query results
        """
        if not self._connection:
            self.connect()
        
        cursor = self._connection.cursor()
        cursor.execute(query)
        
        # Get column names
        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        
        # Fetch all rows
        rows = cursor.fetchall()
        
        if not rows:
            return DataFrame({col: [] for col in columns})
        
        # Convert to DataFrame
        data = {col: [] for col in columns}
        for row in rows:
            for col, val in zip(columns, row):
                data[col].append(val)
        
        return DataFrame(data, columns=columns)
    
    def write_table(
        self,
        df: DataFrame,
        table_name: str,
        if_exists: str = 'replace'
    ) -> None:
        """
        Write DataFrame to database table
        
        Args:
            df: DataFrame to write
            table_name: Name of table
            if_exists: 'replace', 'append', or 'fail'
        """
        if not self._connection:
            self.connect()
        
        cursor = self._connection.cursor()
        
        # Handle existing table
        if if_exists == 'replace':
            cursor.execute(f"DROP TABLE IF EXISTS {table_name}")
        elif if_exists == 'fail':
            # Check if table exists
            cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table_name}'")
            if cursor.fetchone():
                raise ValueError(f"Table '{table_name}' already exists")
        
        # Create table if needed
        if if_exists in ('replace', 'fail'):
            columns = df.columns.values
            col_defs = []
            
            for col in columns:
                # Infer SQL type from first non-None value
                col_data = df[col].values
                sample_val = next((v for v in col_data if v is not None), None)
                
                if sample_val is None:
                    sql_type = "TEXT"
                elif isinstance(sample_val, int):
                    sql_type = "INTEGER"
                elif isinstance(sample_val, float):
                    sql_type = "REAL"
                else:
                    sql_type = "TEXT"
                
                col_defs.append(f"{col} {sql_type}")
            
            create_query = f"CREATE TABLE {table_name} ({', '.join(col_defs)})"
            cursor.execute(create_query)
        
        # Insert data
        columns = df.columns.values
        placeholders = ', '.join(['?' for _ in columns])
        insert_query = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})"
        
        for i in range(len(df)):
            row_values = tuple(df._data[col][i] for col in columns)
            cursor.execute(insert_query, row_values)
        
        self._connection.commit()
    
    def read_table(self, table_name: str) -> DataFrame:
        """
        Read entire table into DataFrame
        
        Args:
            table_name: Name of table
            
        Returns:
            DataFrame with table data
        """
        return self.execute_query(f"SELECT * FROM {table_name}")
    
    def list_tables(self) -> List[str]:
        """
        List all tables in database
        
        Returns:
            List of table names
        """
        if not self._connection:
            self.connect()
        
        cursor = self._connection.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        return [row[0] for row in cursor.fetchall()]


# ============================================================================
# FILE FORMAT DETECTOR
# ============================================================================

class FileFormatDetector:
    """Detect file format from extension or content"""
    
    @staticmethod
    def detect_from_path(filepath: str) -> FileFormat:
        """
        Detect format from file extension
        
        Args:
            filepath: File path
            
        Returns:
            Detected file format
        """
        ext = os.path.splitext(filepath)[1].lower()
        
        if ext in ('.csv', '.txt'):
            return FileFormat.CSV
        elif ext == '.json':
            return FileFormat.JSON
        elif ext in ('.db', '.sqlite', '.sqlite3'):
            return FileFormat.SQLITE
        else:
            return FileFormat.UNKNOWN
    
    @staticmethod
    def detect_csv_delimiter(filepath: str, sample_lines: int = 5) -> str:
        """
        Detect CSV delimiter by analyzing file
        
        Args:
            filepath: Path to CSV file
            sample_lines: Number of lines to sample
            
        Returns:
            Detected delimiter
        """
        with open(filepath, 'r') as f:
            lines = [f.readline() for _ in range(sample_lines)]
        
        # Count occurrences of common delimiters
        delimiters = [',', '\t', ';', '|']
        counts = {delim: 0 for delim in delimiters}
        
        for line in lines:
            for delim in delimiters:
                counts[delim] += line.count(delim)
        
        # Return most common
        return max(counts, key=counts.get)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def read_csv(
    filepath: str,
    delimiter: str = ",",
    has_header: bool = True,
    encoding: str = "utf-8"
) -> DataFrame:
    """
    Read CSV file into DataFrame
    
    Args:
        filepath: Path to CSV file
        delimiter: Field delimiter
        has_header: Whether first row is header
        encoding: File encoding
        
    Returns:
        DataFrame with CSV data
    """
    reader = CSVReader(delimiter=delimiter, has_header=has_header, encoding=encoding)
    return reader.read(filepath)


def to_csv(
    df: DataFrame,
    filepath: str,
    delimiter: str = ",",
    include_header: bool = True,
    include_index: bool = False,
    encoding: str = "utf-8"
) -> None:
    """
    Write DataFrame to CSV file
    
    Args:
        df: DataFrame to write
        filepath: Output file path
        delimiter: Field delimiter
        include_header: Whether to write header row
        include_index: Whether to write index column
        encoding: File encoding
    """
    writer = CSVWriter(
        delimiter=delimiter,
        include_header=include_header,
        include_index=include_index,
        encoding=encoding
    )
    writer.write(df, filepath)


def read_json(
    filepath: str,
    orient: str = "records",
    encoding: str = "utf-8"
) -> DataFrame:
    """
    Read JSON file into DataFrame
    
    Args:
        filepath: Path to JSON file
        orient: JSON data orientation
        encoding: File encoding
        
    Returns:
        DataFrame with JSON data
    """
    return JSONHandler.read_json(filepath, orient, encoding)


def to_json(
    df: DataFrame,
    filepath: str,
    orient: str = "records",
    indent: Optional[int] = 2,
    encoding: str = "utf-8"
) -> None:
    """
    Write DataFrame to JSON file
    
    Args:
        df: DataFrame to write
        filepath: Output file path
        orient: JSON data orientation
        indent: JSON indentation
        encoding: File encoding
    """
    JSONHandler.write_json(df, filepath, orient, indent, encoding)


def read_sql(
    query: str,
    database_path: str
) -> DataFrame:
    """
    Execute SQL query and return DataFrame
    
    Args:
        query: SQL query string
        database_path: Path to SQLite database
        
    Returns:
        DataFrame with query results
    """
    connector = DatabaseConnector(database_path)
    try:
        return connector.execute_query(query)
    finally:
        connector.close()


def to_sql(
    df: DataFrame,
    table_name: str,
    database_path: str,
    if_exists: str = 'replace'
) -> None:
    """
    Write DataFrame to SQL table
    
    Args:
        df: DataFrame to write
        table_name: Name of table
        database_path: Path to SQLite database
        if_exists: 'replace', 'append', or 'fail'
    """
    connector = DatabaseConnector(database_path)
    try:
        connector.write_table(df, table_name, if_exists)
    finally:
        connector.close()
