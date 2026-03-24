"""
Data Science Module Collection
=============================

Modular data science components extracted from Veritaxis documentation.
Includes data manipulation, preprocessing, and analysis workflows.
"""

from .workflow_pipeline import DataScienceWorkflowModule
from .data_preprocessing import DataPreprocessingModule
from .dataframe_operations import DataFrameOpsModule
from .array_operations import ArrayOpsModule

__all__ = [
    'DataScienceWorkflowModule',
    'DataPreprocessingModule', 
    'DataFrameOpsModule',
    'ArrayOpsModule'
]