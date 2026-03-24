"""
DataFrame Operations Module
==========================

Pandas DataFrame operations from Veritaxis Chapter 2.
Includes merging, concatenation, groupby operations, and time series handling.
"""

from typing import Any, Dict, List, Optional, Union
import pandas as pd
import numpy as np
from ..base_module import BaseModule

class DataFrameOpsModule(BaseModule):
    """Comprehensive DataFrame operations and manipulations"""
    
    def __init__(self):
        super().__init__(
            name="dataframe_operations",
            version="1.0.0",
            category="data_science"
        )
        self.description = "Advanced DataFrame operations: merge, concat, groupby, time series"
        self.required_inputs = ["operation", "data"]
        self.dependencies = ["pandas", "numpy"]
        self.tags = ["dataframe", "pandas", "merge", "groupby", "timeseries"]
        
        # Supported operations
        self.operations = {
            "merge": self._operation_merge,
            "concat": self._operation_concat,
            "groupby": self._operation_groupby,
            "timeseries_setup": self._operation_timeseries_setup,
            "data_cleaning": self._operation_data_cleaning,
            "auto_merge": self._operation_auto_merge,
            "score_group": self._operation_score_group
        }
        
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute DataFrame operation"""
        try:
            operation = inputs["operation"]
            data = inputs["data"]
            config = config or {}
            
            if operation not in self.operations:
                raise ValueError(f"Operation '{operation}' not supported. Available: {list(self.operations.keys())}")
            
            # Execute the requested operation
            operation_func = self.operations[operation]
            result = operation_func(data, config)
            
            output = {
                "operation": operation,
                "result": result,
                "operation_metadata": self._get_operation_metadata(operation, data, result),
                "config_used": config
            }
            
            self.log_execution(inputs, output, True)
            return self.format_output(output)
            
        except Exception as e:
            error_output = {"error": str(e), "operation": inputs.get("operation", "unknown")}
            self.log_execution(inputs, error_output, False)
            return self.format_output(error_output, "error")
    
    def _operation_merge(self, data: Dict[str, pd.DataFrame], config: Dict) -> pd.DataFrame:
        """Merge two DataFrames"""
        df1 = data.get("df1")
        df2 = data.get("df2")
        
        if df1 is None or df2 is None:
            raise ValueError("Merge operation requires 'df1' and 'df2' in data")
        
        merge_key = config.get("on", "id")
        how = config.get("how", "inner")
        
        return pd.merge(df1, df2, on=merge_key, how=how)
    
    def _operation_concat(self, data: Union[List[pd.DataFrame], Dict], config: Dict) -> pd.DataFrame:
        """Concatenate DataFrames"""
        if isinstance(data, dict):
            dfs = list(data.values())
        else:
            dfs = data
            
        axis = config.get("axis", 0)
        ignore_index = config.get("ignore_index", True)
        
        return pd.concat(dfs, axis=axis, ignore_index=ignore_index)
    
    def _operation_groupby(self, data: pd.DataFrame, config: Dict) -> Union[pd.DataFrame, Dict]:
        """GroupBy operations"""
        group_by = config.get("group_by", config.get("group_col"))
        if not group_by:
            raise ValueError("GroupBy operation requires 'group_by' or 'group_col' in config")
        
        agg_func = config.get("agg_func", "mean")
        agg_col = config.get("agg_col")
        
        grouped = data.groupby(group_by)
        
        if agg_col:
            # Specific column aggregation
            result = grouped[agg_col].agg(agg_func)
            if config.get("sort_values", True):
                result = result.sort_values(ascending=config.get("ascending", False))
        else:
            # All columns aggregation
            if agg_func == "describe":
                result = grouped.describe()
            else:
                result = grouped.agg(agg_func)
        
        return result
    
    def _operation_timeseries_setup(self, data: Union[pd.DataFrame, Dict], config: Dict) -> pd.DataFrame:
        """Set up time series data"""
        if isinstance(data, dict):
            # Create time series from config
            start_date = config.get("start", "2022-01-01")
            periods = config.get("periods", 100)
            freq = config.get("freq", "D")
            
            dates = pd.date_range(start=start_date, periods=periods, freq=freq)
            
            if "values" in data:
                values = data["values"]
            else:
                # Generate random values
                values = np.random.randn(periods).cumsum()
            
            df = pd.DataFrame({"Date": dates, "Value": values})
        else:
            df = data.copy()
            
        # Set date index
        date_col = config.get("date_column", "Date")
        if date_col in df.columns:
            df[date_col] = pd.to_datetime(df[date_col])
            df.set_index(date_col, inplace=True)
        
        return df
    
    def _operation_data_cleaning(self, data: pd.DataFrame, config: Dict) -> pd.DataFrame:
        """Clean DataFrame data"""
        df = data.copy()
        
        # Drop missing values
        if config.get("drop_na", False):
            df.dropna(inplace=True)
        
        # Fill missing values
        if config.get("fill_na", True):
            fill_method = config.get("fill_method", "mean")
            for col in df.select_dtypes(include=[np.number]).columns:
                if fill_method == "mean":
                    df[col].fillna(df[col].mean(), inplace=True)
                elif fill_method == "median":
                    df[col].fillna(df[col].median(), inplace=True)
                elif fill_method == "zero":
                    df[col].fillna(0, inplace=True)
        
        # Remove duplicates
        if config.get("drop_duplicates", True):
            df.drop_duplicates(inplace=True)
        
        # Handle specific columns
        if "column_transforms" in config:
            for col, transform in config["column_transforms"].items():
                if col in df.columns:
                    if transform == "normalize":
                        df[col] = (df[col] - df[col].mean()) / df[col].std()
                    elif transform == "log":
                        df[col] = np.log1p(df[col])
                    elif transform == "sqrt":
                        df[col] = np.sqrt(df[col])
        
        return df
    
    def _operation_auto_merge(self, data: Dict[str, pd.DataFrame], config: Dict) -> pd.DataFrame:
        """Auto-merge logic block from Veritaxis documentation"""
        df1 = data.get("df1")
        df2 = data.get("df2")
        
        if df1 is None or df2 is None:
            raise ValueError("Auto-merge requires 'df1' and 'df2' in data")
        
        key = config.get("key", "id")
        how = config.get("how", "outer")
        
        return pd.merge(df1, df2, on=key, how=how)
    
    def _operation_score_group(self, data: pd.DataFrame, config: Dict) -> pd.Series:
        """Group & rank operation for scoring from Veritaxis documentation"""
        group_col = config.get("group_col")
        score_col = config.get("score_col")
        
        if not group_col or not score_col:
            raise ValueError("Score group requires 'group_col' and 'score_col' in config")
        
        return data.groupby(group_col)[score_col].mean().sort_values(ascending=False)
    
    def _get_operation_metadata(self, operation: str, input_data: Any, result: Any) -> Dict[str, Any]:
        """Generate metadata about the operation"""
        metadata = {
            "operation": operation,
            "input_type": type(input_data).__name__,
            "result_type": type(result).__name__
        }
        
        # Add input data info
        if isinstance(input_data, pd.DataFrame):
            metadata["input_shape"] = input_data.shape
        elif isinstance(input_data, dict):
            metadata["input_keys"] = list(input_data.keys())
            metadata["input_dataframes"] = {k: v.shape for k, v in input_data.items() if isinstance(v, pd.DataFrame)}
        
        # Add result info
        if isinstance(result, pd.DataFrame):
            metadata["result_shape"] = result.shape
            metadata["result_columns"] = list(result.columns)
        elif isinstance(result, pd.Series):
            metadata["result_length"] = len(result)
            metadata["result_name"] = result.name
        
        return metadata
    
    def list_operations(self) -> List[str]:
        """List all available operations"""
        return list(self.operations.keys())
    
    def get_operation_help(self, operation: str) -> Dict[str, Any]:
        """Get help for a specific operation"""
        operation_docs = {
            "merge": {
                "description": "Merge two DataFrames",
                "required_data": {"df1": "First DataFrame", "df2": "Second DataFrame"},
                "config_options": {
                    "on": "Column(s) to merge on (default: 'id')",
                    "how": "Type of merge: inner, outer, left, right (default: 'inner')"
                }
            },
            "concat": {
                "description": "Concatenate multiple DataFrames",
                "required_data": "List of DataFrames or dict of DataFrames",
                "config_options": {
                    "axis": "Axis to concatenate along: 0=rows, 1=columns (default: 0)",
                    "ignore_index": "Reset index (default: True)"
                }
            },
            "groupby": {
                "description": "Group data and apply aggregation",
                "required_data": "Single DataFrame",
                "config_options": {
                    "group_by": "Column(s) to group by",
                    "agg_func": "Aggregation function: mean, sum, count, etc. (default: 'mean')",
                    "agg_col": "Specific column to aggregate (optional)",
                    "sort_values": "Sort results (default: True)"
                }
            }
        }
        
        return operation_docs.get(operation, {"description": "Operation help not available"})
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define expected output structure"""
        return {
            "type": "object",
            "properties": {
                "operation": {"type": "string"},
                "result": {"type": "any"},
                "operation_metadata": {"type": "object"},
                "config_used": {"type": "object"}
            },
            "required": ["operation", "result", "operation_metadata"]
        }