"""
Data Preprocessing Module
========================

Minimal preprocessing chains for data or prompt ingestion.
Extracted from Veritaxis Chapter 1 logic structures.
"""

from typing import Any, Dict, List, Optional, Callable
import pandas as pd
import numpy as np
from ..base_module import BaseModule

class DataPreprocessingModule(BaseModule):
    """Minimal preprocessing chain for data or prompt ingestion"""
    
    def __init__(self):
        super().__init__(
            name="data_preprocessing",
            version="1.0.0",
            category="data_science"
        )
        self.description = "Minimal preprocessing pipeline for data cleaning and feature extraction"
        self.required_inputs = ["data"]
        self.dependencies = ["pandas", "numpy"]
        self.tags = ["preprocessing", "cleaning", "pipeline"]
        
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute the preprocessing pipeline"""
        try:
            data = inputs["data"]
            config = config or {}
            
            # Apply preprocessing steps
            cleaned_data = self.clean(data, config.get("clean_config", {}))
            features = self.extract_features(cleaned_data, config.get("feature_config", {}))
            result = self.analyze(features, config.get("analysis_config", {}))
            
            output = {
                "original_data": data,
                "cleaned_data": cleaned_data,
                "extracted_features": features,
                "analysis_result": result,
                "preprocessing_steps": ["clean", "extract_features", "analyze"],
                "data_quality_score": self._calculate_quality_score(cleaned_data)
            }
            
            self.log_execution(inputs, output, True)
            return self.format_output(output)
            
        except Exception as e:
            error_output = {"error": str(e), "step": "preprocessing"}
            self.log_execution(inputs, error_output, False)
            return self.format_output(error_output, "error")
    
    def clean(self, data: Any, config: Dict = None) -> Any:
        """Clean the input data"""
        config = config or {}
        
        if isinstance(data, pd.DataFrame):
            cleaned = data.copy()
            
            # Handle missing values
            if config.get("drop_na", False):
                cleaned = cleaned.dropna()
            elif config.get("fill_na", True):
                # Fill numeric columns with mean, categorical with mode
                for col in cleaned.columns:
                    if cleaned[col].dtype in ['int64', 'float64']:
                        cleaned[col].fillna(cleaned[col].mean(), inplace=True)
                    else:
                        cleaned[col].fillna(cleaned[col].mode().iloc[0] if not cleaned[col].mode().empty else 'unknown', inplace=True)
            
            # Remove duplicates
            if config.get("remove_duplicates", True):
                cleaned = cleaned.drop_duplicates()
                
            # Remove outliers (basic IQR method)
            if config.get("remove_outliers", False):
                numeric_cols = cleaned.select_dtypes(include=[np.number]).columns
                for col in numeric_cols:
                    Q1 = cleaned[col].quantile(0.25)
                    Q3 = cleaned[col].quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    cleaned = cleaned[(cleaned[col] >= lower_bound) & (cleaned[col] <= upper_bound)]
            
            return cleaned
            
        elif isinstance(data, (list, np.ndarray)):
            # Clean array-like data
            if isinstance(data, list):
                data = np.array(data)
            
            # Remove NaN values
            if config.get("remove_nan", True):
                data = data[~np.isnan(data)]
                
            return data
            
        elif isinstance(data, str):
            # Clean text data
            cleaned = data.strip()
            if config.get("lowercase", True):
                cleaned = cleaned.lower()
            if config.get("remove_special_chars", False):
                import re
                cleaned = re.sub(r'[^a-zA-Z0-9\s]', '', cleaned)
            return cleaned
            
        else:
            return data
    
    def extract_features(self, data: Any, config: Dict = None) -> Dict[str, Any]:
        """Extract features from cleaned data"""
        config = config or {}
        features = {}
        
        if isinstance(data, pd.DataFrame):
            # Basic statistical features
            features["shape"] = data.shape
            features["column_count"] = len(data.columns)
            features["row_count"] = len(data)
            
            # Numeric features
            numeric_data = data.select_dtypes(include=[np.number])
            if not numeric_data.empty:
                features["numeric_columns"] = list(numeric_data.columns)
                features["numeric_stats"] = {
                    "mean": numeric_data.mean().to_dict(),
                    "std": numeric_data.std().to_dict(),
                    "min": numeric_data.min().to_dict(),
                    "max": numeric_data.max().to_dict()
                }
            
            # Categorical features
            categorical_data = data.select_dtypes(include=['object', 'category'])
            if not categorical_data.empty:
                features["categorical_columns"] = list(categorical_data.columns)
                features["unique_counts"] = categorical_data.nunique().to_dict()
                
            # Missing value patterns
            features["missing_values"] = data.isnull().sum().to_dict()
            features["missing_percentage"] = (data.isnull().sum() / len(data) * 100).to_dict()
            
        elif isinstance(data, np.ndarray):
            features["array_shape"] = data.shape
            features["data_type"] = str(data.dtype)
            if data.dtype in [np.float64, np.int64]:
                features["statistics"] = {
                    "mean": float(np.mean(data)),
                    "std": float(np.std(data)),
                    "min": float(np.min(data)),
                    "max": float(np.max(data))
                }
                
        elif isinstance(data, str):
            features["text_length"] = len(data)
            features["word_count"] = len(data.split())
            features["character_count"] = len(data.replace(' ', ''))
            
        else:
            features["data_type"] = type(data).__name__
            features["has_length"] = hasattr(data, '__len__')
            if hasattr(data, '__len__'):
                features["length"] = len(data)
        
        return features
    
    def analyze(self, features: Dict[str, Any], config: Dict = None) -> Dict[str, Any]:
        """Analyze extracted features"""
        config = config or {}
        analysis = {}
        
        # Data quality analysis
        if "missing_percentage" in features:
            max_missing = max(features["missing_percentage"].values()) if features["missing_percentage"] else 0
            analysis["data_quality"] = {
                "max_missing_percentage": max_missing,
                "quality_level": "high" if max_missing < 5 else "medium" if max_missing < 20 else "low"
            }
        
        # Dimensionality analysis
        if "shape" in features:
            rows, cols = features["shape"]
            analysis["dimensionality"] = {
                "aspect_ratio": rows / cols if cols > 0 else 0,
                "size_category": "small" if rows * cols < 1000 else "medium" if rows * cols < 100000 else "large"
            }
        
        # Feature complexity
        if "numeric_columns" in features and "categorical_columns" in features:
            analysis["feature_complexity"] = {
                "numeric_ratio": len(features["numeric_columns"]) / (len(features["numeric_columns"]) + len(features["categorical_columns"])),
                "mixed_types": True
            }
        
        # Custom analysis based on config
        if config.get("custom_analysis", False):
            analysis["custom"] = self._custom_analysis(features, config)
        
        return analysis
    
    def _custom_analysis(self, features: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Custom analysis based on configuration"""
        custom = {}
        
        # Add custom analysis logic here based on specific needs
        if config.get("analyze_distributions", False) and "numeric_stats" in features:
            # Analyze distribution characteristics
            for col, stats in features["numeric_stats"]["std"].items():
                mean_val = features["numeric_stats"]["mean"][col]
                std_val = stats
                cv = std_val / mean_val if mean_val != 0 else float('inf')
                custom[f"{col}_variability"] = "high" if cv > 0.5 else "medium" if cv > 0.2 else "low"
        
        return custom
    
    def _calculate_quality_score(self, data: Any) -> float:
        """Calculate a data quality score (0-100)"""
        if isinstance(data, pd.DataFrame):
            # Base score
            score = 100.0
            
            # Penalize missing values
            missing_ratio = data.isnull().sum().sum() / (data.shape[0] * data.shape[1])
            score -= missing_ratio * 50
            
            # Penalize duplicate rows
            if data.duplicated().any():
                duplicate_ratio = data.duplicated().sum() / len(data)
                score -= duplicate_ratio * 30
            
            # Bonus for consistent data types
            if len(data.dtypes.unique()) <= len(data.columns) * 0.5:
                score += 10
            
            return max(0.0, min(100.0, score))
        
        return 85.0  # Default score for non-DataFrame data
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define expected output structure"""
        return {
            "type": "object",
            "properties": {
                "original_data": {"type": "any"},
                "cleaned_data": {"type": "any"},
                "extracted_features": {"type": "object"},
                "analysis_result": {"type": "object"},
                "preprocessing_steps": {"type": "array", "items": {"type": "string"}},
                "data_quality_score": {"type": "number", "minimum": 0, "maximum": 100}
            },
            "required": ["cleaned_data", "extracted_features", "analysis_result", "data_quality_score"]
        }