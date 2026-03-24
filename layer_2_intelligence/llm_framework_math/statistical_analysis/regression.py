"""
Module 171: Regression Analysis

Provides linear, multiple, and polynomial regression capabilities for the Veritaxis
data science framework. Includes regression diagnostics and prediction intervals.

Author: Veritaxis Team
Date: 2025
"""

from typing import List, Optional, Tuple, Union, Dict
from dataclasses import dataclass
import sys
import os
import math

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from core.intelligence.data_manipulation.data_structures import Series
from core.intelligence.statistical_analysis.descriptive_stats import mean, variance, std
from core.intelligence.statistical_analysis.hypothesis_testing import TDistribution
from core.intelligence.numerical_computing.array_operations import Array
from core.intelligence.numerical_computing.linear_algebra import Matrix


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class RegressionResult:
    """Results from a regression analysis."""
    
    coefficients: List[float]  # Regression coefficients (intercept, slopes)
    residuals: List[float]  # Residuals (actual - predicted)
    r_squared: float  # Coefficient of determination
    adjusted_r_squared: float  # Adjusted R²
    standard_error: float  # Standard error of the estimate
    f_statistic: float  # F-statistic for model significance
    f_pvalue: float  # P-value for F-statistic
    coefficient_stderr: List[float]  # Standard errors for coefficients
    coefficient_tvalues: List[float]  # t-statistics for coefficients
    coefficient_pvalues: List[float]  # p-values for coefficients
    predictions: Optional[List[float]] = None  # Predicted values


@dataclass
class PredictionInterval:
    """Prediction interval for regression."""
    
    point_estimate: float  # Predicted value
    lower_bound: float  # Lower bound of interval
    upper_bound: float  # Upper bound of interval
    confidence_level: float  # Confidence level (e.g., 0.95)


# ============================================================================
# SIMPLE LINEAR REGRESSION
# ============================================================================

class SimpleLinearRegression:
    """
    Simple linear regression using least squares.
    
    Fits a line: y = β₀ + β₁x
    """
    
    def __init__(self):
        self.slope: Optional[float] = None
        self.intercept: Optional[float] = None
        self.r_squared: Optional[float] = None
        self.se: Optional[float] = None  # Standard error
        
    def fit(
        self,
        x: Union[List[float], Series],
        y: Union[List[float], Series]
    ) -> 'SimpleLinearRegression':
        """
        Fit simple linear regression model.
        
        Args:
            x: Independent variable
            y: Dependent variable
            
        Returns:
            Self for chaining
        """
        x_vals = x.values if isinstance(x, Series) else x
        y_vals = y.values if isinstance(y, Series) else y
        
        n = len(x_vals)
        if n != len(y_vals):
            raise ValueError("x and y must have same length")
        
        # Calculate means
        x_mean = mean(x_vals)
        y_mean = mean(y_vals)
        
        # Calculate slope using least squares
        numerator = sum((x_vals[i] - x_mean) * (y_vals[i] - y_mean) for i in range(n))
        denominator = sum((x_vals[i] - x_mean) ** 2 for i in range(n))
        
        if denominator == 0:
            raise ValueError("Cannot fit regression: x has zero variance")
        
        self.slope = numerator / denominator
        self.intercept = y_mean - self.slope * x_mean
        
        # Calculate R²
        predictions = [self.intercept + self.slope * x_i for x_i in x_vals]
        ss_total = sum((y_vals[i] - y_mean) ** 2 for i in range(n))
        ss_residual = sum((y_vals[i] - predictions[i]) ** 2 for i in range(n))
        
        self.r_squared = 1 - (ss_residual / ss_total) if ss_total > 0 else 0.0
        
        # Calculate standard error
        self.se = math.sqrt(ss_residual / (n - 2)) if n > 2 else 0.0
        
        return self
    
    def predict(
        self,
        x: Union[float, List[float], Series]
    ) -> Union[float, List[float]]:
        """
        Make predictions using fitted model.
        
        Args:
            x: Values to predict for
            
        Returns:
            Predicted values
        """
        if self.slope is None or self.intercept is None:
            raise ValueError("Model not fitted yet")
        
        if isinstance(x, (int, float)):
            return self.intercept + self.slope * x
        
        x_vals = x.values if isinstance(x, Series) else x
        return [self.intercept + self.slope * x_i for x_i in x_vals]
    
    def get_result(
        self,
        x: Union[List[float], Series],
        y: Union[List[float], Series]
    ) -> RegressionResult:
        """
        Get detailed regression results.
        
        Args:
            x: Independent variable
            y: Dependent variable
            
        Returns:
            Detailed regression results
        """
        if self.slope is None or self.intercept is None:
            raise ValueError("Model not fitted yet")
        
        x_vals = x.values if isinstance(x, Series) else x
        y_vals = y.values if isinstance(y, Series) else y
        
        n = len(x_vals)
        predictions = self.predict(x_vals)
        residuals = [y_vals[i] - predictions[i] for i in range(n)]
        
        # Calculate statistics
        y_mean = mean(y_vals)
        ss_total = sum((y_i - y_mean) ** 2 for y_i in y_vals)
        ss_residual = sum(r ** 2 for r in residuals)
        ss_regression = ss_total - ss_residual
        
        # Degrees of freedom
        df_model = 1  # One predictor
        df_residual = n - 2
        df_total = n - 1
        
        # Mean squares
        ms_regression = ss_regression / df_model if df_model > 0 else 0
        ms_residual = ss_residual / df_residual if df_residual > 0 else 0
        
        # F-statistic
        f_stat = ms_regression / ms_residual if ms_residual > 0 else 0
        
        # F p-value (approximation using F-distribution relationship to t-distribution)
        # For simple linear regression: F = t²
        t_stat = math.sqrt(f_stat) if f_stat > 0 else 0
        f_pvalue = 2 * (1 - TDistribution.cdf(abs(t_stat), df_residual)) if df_residual > 0 else 1.0
        
        # Adjusted R²
        adj_r2 = 1 - (ss_residual / df_residual) / (ss_total / df_total) if ss_total > 0 else 0
        
        # Coefficient standard errors
        x_mean = mean(x_vals)
        x_var = sum((x_i - x_mean) ** 2 for x_i in x_vals)
        
        se_slope = self.se / math.sqrt(x_var) if x_var > 0 else 0
        se_intercept = self.se * math.sqrt(1/n + x_mean**2 / x_var) if x_var > 0 else 0
        
        # t-statistics and p-values
        t_intercept = self.intercept / se_intercept if se_intercept > 0 else 0
        t_slope = self.slope / se_slope if se_slope > 0 else 0
        
        p_intercept = 2 * (1 - TDistribution.cdf(abs(t_intercept), df_residual)) if df_residual > 0 else 1.0
        p_slope = 2 * (1 - TDistribution.cdf(abs(t_slope), df_residual)) if df_residual > 0 else 1.0
        
        return RegressionResult(
            coefficients=[self.intercept, self.slope],
            residuals=residuals,
            r_squared=self.r_squared,
            adjusted_r_squared=adj_r2,
            standard_error=self.se,
            f_statistic=f_stat,
            f_pvalue=f_pvalue,
            coefficient_stderr=[se_intercept, se_slope],
            coefficient_tvalues=[t_intercept, t_slope],
            coefficient_pvalues=[p_intercept, p_slope],
            predictions=predictions
        )
    
    def prediction_interval(
        self,
        x_new: float,
        x: Union[List[float], Series],
        confidence_level: float = 0.95
    ) -> PredictionInterval:
        """
        Calculate prediction interval for a new observation.
        
        Args:
            x_new: New x value to predict for
            x: Original x data
            confidence_level: Confidence level (default 0.95)
            
        Returns:
            Prediction interval
        """
        if self.slope is None or self.intercept is None:
            raise ValueError("Model not fitted yet")
        
        x_vals = x.values if isinstance(x, Series) else x
        n = len(x_vals)
        
        # Point estimate
        y_pred = self.intercept + self.slope * x_new
        
        # Calculate standard error of prediction
        x_mean = mean(x_vals)
        x_var = sum((x_i - x_mean) ** 2 for x_i in x_vals)
        
        # SE for prediction includes error in estimate + variation in new observation
        se_pred = self.se * math.sqrt(1 + 1/n + (x_new - x_mean)**2 / x_var)
        
        # Critical t-value
        alpha = 1 - confidence_level
        t_critical = TDistribution.quantile(1 - alpha/2, n - 2)
        
        # Prediction interval
        margin = t_critical * se_pred
        
        return PredictionInterval(
            point_estimate=y_pred,
            lower_bound=y_pred - margin,
            upper_bound=y_pred + margin,
            confidence_level=confidence_level
        )


# ============================================================================
# MULTIPLE LINEAR REGRESSION
# ============================================================================

class MultipleLinearRegression:
    """
    Multiple linear regression using matrix methods.
    
    Fits: y = β₀ + β₁x₁ + β₂x₂ + ... + βₖxₖ
    """
    
    def __init__(self):
        self.coefficients: Optional[List[float]] = None
        self.r_squared: Optional[float] = None
        self.se: Optional[float] = None
        
    def fit(
        self,
        X: Union[List[List[float]], Matrix],
        y: Union[List[float], Series]
    ) -> 'MultipleLinearRegression':
        """
        Fit multiple regression model using normal equations.
        
        Args:
            X: Design matrix (n × k) - predictors
            y: Response vector (n × 1)
            
        Returns:
            Self for chaining
        """
        # Convert inputs
        if isinstance(X, Matrix):
            X_vals = X.data
        else:
            X_vals = X
        
        y_vals = y.values if isinstance(y, Series) else y
        
        n = len(y_vals)
        k = len(X_vals[0]) if X_vals else 0
        
        # Add intercept column (column of ones)
        X_with_intercept = [[1.0] + row for row in X_vals]
        
        # Convert to matrices
        X_matrix = Matrix(X_with_intercept)
        y_matrix = Matrix([[y_i] for y_i in y_vals])
        
        # Normal equations: β = (X'X)⁻¹X'y
        X_transpose = X_matrix.transpose()
        XtX = X_transpose.multiply(X_matrix)
        Xty = X_transpose.multiply(y_matrix)
        
        # Solve for coefficients
        try:
            XtX_inv = XtX.inverse()
            beta_matrix = XtX_inv.multiply(Xty)
            self.coefficients = [beta_matrix.data[i][0] for i in range(len(beta_matrix.data))]
        except:
            raise ValueError("Cannot solve regression: X'X is singular")
        
        # Calculate predictions and R²
        predictions = self.predict(X_vals)
        y_mean = mean(y_vals)
        
        ss_total = sum((y_vals[i] - y_mean) ** 2 for i in range(n))
        ss_residual = sum((y_vals[i] - predictions[i]) ** 2 for i in range(n))
        
        self.r_squared = 1 - (ss_residual / ss_total) if ss_total > 0 else 0.0
        
        # Standard error
        df_residual = n - (k + 1)  # n - (number of predictors + intercept)
        self.se = math.sqrt(ss_residual / df_residual) if df_residual > 0 else 0.0
        
        return self
    
    def predict(
        self,
        X: Union[List[List[float]], Matrix]
    ) -> List[float]:
        """
        Make predictions using fitted model.
        
        Args:
            X: Predictor values
            
        Returns:
            Predicted values
        """
        if self.coefficients is None:
            raise ValueError("Model not fitted yet")
        
        # Convert inputs
        if isinstance(X, Matrix):
            X_vals = X.data
        else:
            X_vals = X
        
        # Make predictions: y = β₀ + β₁x₁ + ... + βₖxₖ
        predictions = []
        for row in X_vals:
            pred = self.coefficients[0]  # Intercept
            for i, x_val in enumerate(row):
                pred += self.coefficients[i + 1] * x_val
            predictions.append(pred)
        
        return predictions
    
    def get_result(
        self,
        X: Union[List[List[float]], Matrix],
        y: Union[List[float], Series]
    ) -> RegressionResult:
        """
        Get detailed regression results.
        
        Args:
            X: Design matrix
            y: Response vector
            
        Returns:
            Detailed regression results
        """
        if self.coefficients is None:
            raise ValueError("Model not fitted yet")
        
        # Convert inputs
        if isinstance(X, Matrix):
            X_vals = X.data
        else:
            X_vals = X
        
        y_vals = y.values if isinstance(y, Series) else y
        
        n = len(y_vals)
        k = len(X_vals[0]) if X_vals else 0
        
        predictions = self.predict(X_vals)
        residuals = [y_vals[i] - predictions[i] for i in range(n)]
        
        # Calculate statistics
        y_mean = mean(y_vals)
        ss_total = sum((y_i - y_mean) ** 2 for y_i in y_vals)
        ss_residual = sum(r ** 2 for r in residuals)
        ss_regression = ss_total - ss_residual
        
        # Degrees of freedom
        df_model = k
        df_residual = n - k - 1
        df_total = n - 1
        
        # Mean squares
        ms_regression = ss_regression / df_model if df_model > 0 else 0
        ms_residual = ss_residual / df_residual if df_residual > 0 else 0
        
        # F-statistic
        f_stat = ms_regression / ms_residual if ms_residual > 0 else 0
        
        # F p-value (approximation)
        # Use relationship between F and t distributions
        t_equivalent = math.sqrt(f_stat * df_model) if f_stat > 0 else 0
        f_pvalue = 2 * (1 - TDistribution.cdf(abs(t_equivalent), df_residual)) if df_residual > 0 else 1.0
        
        # Adjusted R²
        adj_r2 = 1 - (ss_residual / df_residual) / (ss_total / df_total) if ss_total > 0 else 0
        
        # Coefficient standard errors (using diagonal of (X'X)⁻¹)
        # For simplicity, use simplified approximation
        # In practice, need diagonal elements of (X'X)⁻¹
        X_with_intercept = [[1.0] + row for row in X_vals]
        X_matrix = Matrix(X_with_intercept)
        X_transpose = X_matrix.transpose()
        XtX = X_transpose.multiply(X_matrix)
        
        try:
            XtX_inv = XtX.inverse()
            # Diagonal elements of (X'X)⁻¹
            se_coeffs = []
            t_values = []
            p_values = []
            
            for i in range(len(self.coefficients)):
                var_beta_i = XtX_inv.data[i][i] * (self.se ** 2)
                se_i = math.sqrt(var_beta_i) if var_beta_i > 0 else 0
                se_coeffs.append(se_i)
                
                t_i = self.coefficients[i] / se_i if se_i > 0 else 0
                t_values.append(t_i)
                
                p_i = 2 * (1 - TDistribution.cdf(abs(t_i), df_residual)) if df_residual > 0 else 1.0
                p_values.append(p_i)
        except:
            # Fallback if matrix inversion fails
            se_coeffs = [0.0] * len(self.coefficients)
            t_values = [0.0] * len(self.coefficients)
            p_values = [1.0] * len(self.coefficients)
        
        return RegressionResult(
            coefficients=self.coefficients,
            residuals=residuals,
            r_squared=self.r_squared,
            adjusted_r_squared=adj_r2,
            standard_error=self.se,
            f_statistic=f_stat,
            f_pvalue=f_pvalue,
            coefficient_stderr=se_coeffs,
            coefficient_tvalues=t_values,
            coefficient_pvalues=p_values,
            predictions=predictions
        )


# ============================================================================
# POLYNOMIAL REGRESSION
# ============================================================================

class PolynomialRegression:
    """
    Polynomial regression using least squares.
    
    Fits: y = β₀ + β₁x + β₂x² + ... + βₖxᵏ
    """
    
    def __init__(self, degree: int):
        """
        Initialize polynomial regression.
        
        Args:
            degree: Polynomial degree
        """
        if degree < 1:
            raise ValueError("Degree must be at least 1")
        
        self.degree = degree
        self.model = MultipleLinearRegression()
        
    def _create_polynomial_features(
        self,
        x: Union[List[float], Series]
    ) -> List[List[float]]:
        """Create polynomial features from x."""
        x_vals = x.values if isinstance(x, Series) else x
        
        # Create x, x², x³, ..., xᵏ
        features = []
        for x_i in x_vals:
            row = [x_i ** deg for deg in range(1, self.degree + 1)]
            features.append(row)
        
        return features
    
    def fit(
        self,
        x: Union[List[float], Series],
        y: Union[List[float], Series]
    ) -> 'PolynomialRegression':
        """
        Fit polynomial regression model.
        
        Args:
            x: Independent variable
            y: Dependent variable
            
        Returns:
            Self for chaining
        """
        X_poly = self._create_polynomial_features(x)
        self.model.fit(X_poly, y)
        return self
    
    def predict(
        self,
        x: Union[float, List[float], Series]
    ) -> Union[float, List[float]]:
        """
        Make predictions using fitted model.
        
        Args:
            x: Values to predict for
            
        Returns:
            Predicted values
        """
        if isinstance(x, (int, float)):
            x = [x]
            single = True
        else:
            single = False
        
        X_poly = self._create_polynomial_features(x)
        predictions = self.model.predict(X_poly)
        
        return predictions[0] if single else predictions
    
    def get_result(
        self,
        x: Union[List[float], Series],
        y: Union[List[float], Series]
    ) -> RegressionResult:
        """
        Get detailed regression results.
        
        Args:
            x: Independent variable
            y: Dependent variable
            
        Returns:
            Detailed regression results
        """
        X_poly = self._create_polynomial_features(x)
        return self.model.get_result(X_poly, y)


# ============================================================================
# REGRESSION DIAGNOSTICS
# ============================================================================

class RegressionDiagnostics:
    """Diagnostic tools for regression analysis."""
    
    @staticmethod
    def durbin_watson(residuals: List[float]) -> float:
        """
        Calculate Durbin-Watson statistic for autocorrelation.
        
        DW ≈ 2(1 - ρ) where ρ is autocorrelation.
        Values near 2 indicate no autocorrelation.
        
        Args:
            residuals: Regression residuals
            
        Returns:
            Durbin-Watson statistic
        """
        n = len(residuals)
        if n < 2:
            return 2.0
        
        numerator = sum((residuals[i] - residuals[i-1])**2 for i in range(1, n))
        denominator = sum(r**2 for r in residuals)
        
        return numerator / denominator if denominator > 0 else 2.0
    
    @staticmethod
    def vif(X: List[List[float]], variable_index: int) -> float:
        """
        Calculate Variance Inflation Factor for multicollinearity.
        
        VIF = 1 / (1 - R²_j) where R²_j is R² from regressing
        variable j on all other variables.
        
        Args:
            X: Design matrix
            variable_index: Index of variable to check
            
        Returns:
            VIF value (>10 indicates high multicollinearity)
        """
        n = len(X)
        k = len(X[0])
        
        if variable_index >= k:
            raise ValueError("Variable index out of range")
        
        # Extract target variable and other predictors
        y = [row[variable_index] for row in X]
        X_others = [[X[i][j] for j in range(k) if j != variable_index] for i in range(n)]
        
        if not X_others[0]:  # No other predictors
            return 1.0
        
        # Fit regression of this variable on others
        try:
            model = MultipleLinearRegression()
            model.fit(X_others, y)
            r_squared = model.r_squared
            
            # VIF = 1 / (1 - R²)
            vif_val = 1 / (1 - r_squared) if r_squared < 0.999 else float('inf')
            return vif_val
        except:
            return float('inf')
    
    @staticmethod
    def cook_distance(
        residuals: List[float],
        predictions: List[float],
        se: float,
        k: int
    ) -> List[float]:
        """
        Calculate Cook's distance for influential observations.
        
        Large values (>1) indicate influential points.
        
        Args:
            residuals: Regression residuals
            predictions: Predicted values
            se: Standard error of regression
            k: Number of parameters
            
        Returns:
            Cook's distance for each observation
        """
        n = len(residuals)
        
        # Simplified Cook's distance calculation
        # D_i = (e_i² / (k × MSE)) × (h_ii / (1 - h_ii)²)
        # For simplicity, use standardized residuals approximation
        
        cook_d = []
        for i in range(n):
            # Standardized residual
            std_resid = residuals[i] / se if se > 0 else 0
            
            # Approximate leverage (simplified)
            # In practice, need hat matrix diagonal
            h_approx = (k + 1) / n
            
            # Cook's distance approximation
            d_i = (std_resid ** 2 / k) * (h_approx / (1 - h_approx) ** 2) if h_approx < 1 else 0
            cook_d.append(d_i)
        
        return cook_d


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def linear_regression(
    x: Union[List[float], Series],
    y: Union[List[float], Series]
) -> Tuple[float, float, float]:
    """
    Quick linear regression.
    
    Args:
        x: Independent variable
        y: Dependent variable
        
    Returns:
        Tuple of (slope, intercept, r_squared)
    """
    model = SimpleLinearRegression()
    model.fit(x, y)
    return model.slope, model.intercept, model.r_squared


def polynomial_fit(
    x: Union[List[float], Series],
    y: Union[List[float], Series],
    degree: int
) -> List[float]:
    """
    Quick polynomial regression.
    
    Args:
        x: Independent variable
        y: Dependent variable
        degree: Polynomial degree
        
    Returns:
        List of coefficients [β₀, β₁, β₂, ..., βₖ]
    """
    model = PolynomialRegression(degree)
    model.fit(x, y)
    return model.model.coefficients
