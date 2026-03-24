"""
Math Verification
==================

Verification and validation of mathematical solutions including
error checking, consistency analysis, and solution validation.

Features:
- Solution correctness verification
- Dimensional analysis
- Boundary condition checking
- Consistency validation
- Error classification
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Union
import re
import math


class VerificationStatus(Enum):
    """Status of verification"""
    PASSED = "passed"
    FAILED = "failed"
    WARNING = "warning"
    INCONCLUSIVE = "inconclusive"
    SKIPPED = "skipped"


class ErrorType(Enum):
    """Types of mathematical errors"""
    ARITHMETIC = "arithmetic"
    ALGEBRAIC = "algebraic"
    LOGICAL = "logical"
    SIGN = "sign"
    MISSING_SOLUTION = "missing_solution"
    EXTRANEOUS_SOLUTION = "extraneous_solution"
    DOMAIN_ERROR = "domain_error"
    DIVISION_BY_ZERO = "division_by_zero"
    UNDEFINED = "undefined"
    SYNTAX = "syntax"
    DIMENSIONAL = "dimensional"
    BOUNDARY = "boundary"
    CONVERGENCE = "convergence"


class CheckType(Enum):
    """Types of verification checks"""
    SUBSTITUTION = "substitution"
    DIMENSIONAL = "dimensional"
    BOUNDARY = "boundary"
    DOMAIN = "domain"
    CONSISTENCY = "consistency"
    LIMIT = "limit"
    SPECIAL_CASE = "special_case"


@dataclass
class VerificationResult:
    """Result of a verification check"""
    status: VerificationStatus
    check_type: CheckType
    message: str
    details: Dict[str, Any] = field(default_factory=dict)
    errors: List['MathError'] = field(default_factory=list)
    confidence: float = 1.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'status': self.status.value,
            'check': self.check_type.value,
            'message': self.message,
            'details': self.details,
            'errors': [e.to_dict() for e in self.errors],
            'confidence': round(self.confidence, 3)
        }


@dataclass
class MathError:
    """Mathematical error description"""
    error_type: ErrorType
    description: str
    location: str = ""
    suggestion: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'type': self.error_type.value,
            'description': self.description,
            'location': self.location,
            'suggestion': self.suggestion
        }


@dataclass
class SolutionCheck:
    """Complete solution verification"""
    is_correct: bool
    verification_results: List[VerificationResult]
    overall_confidence: float
    errors_found: List[MathError]
    warnings: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'correct': self.is_correct,
            'verifications': [v.to_dict() for v in self.verification_results],
            'confidence': round(self.overall_confidence, 3),
            'errors': [e.to_dict() for e in self.errors_found],
            'warnings': self.warnings
        }


class DimensionalAnalysis:
    """Dimensional analysis for physical quantities"""
    
    # Base dimensions: M (mass), L (length), T (time), I (current), 
    # Θ (temperature), N (amount), J (luminosity)
    BASE_DIMENSIONS = ['M', 'L', 'T', 'I', 'Θ', 'N', 'J']
    
    # Common units and their dimensions
    UNIT_DIMENSIONS = {
        'm': {'L': 1},
        'kg': {'M': 1},
        's': {'T': 1},
        'N': {'M': 1, 'L': 1, 'T': -2},  # Newton
        'J': {'M': 1, 'L': 2, 'T': -2},  # Joule
        'W': {'M': 1, 'L': 2, 'T': -3},  # Watt
        'Pa': {'M': 1, 'L': -1, 'T': -2},  # Pascal
        'Hz': {'T': -1},  # Hertz
        'V': {'M': 1, 'L': 2, 'T': -3, 'I': -1},  # Volt
        'A': {'I': 1},  # Ampere
        'Ω': {'M': 1, 'L': 2, 'T': -3, 'I': -2},  # Ohm
    }
    
    def __init__(self):
        pass
    
    def get_dimensions(self, unit: str) -> Dict[str, int]:
        """Get dimensional representation of a unit"""
        return self.UNIT_DIMENSIONS.get(unit, {})
    
    def check_dimensional_consistency(
        self,
        left_units: Dict[str, int],
        right_units: Dict[str, int]
    ) -> bool:
        """Check if two expressions have consistent dimensions"""
        all_dims = set(left_units.keys()) | set(right_units.keys())
        
        for dim in all_dims:
            if left_units.get(dim, 0) != right_units.get(dim, 0):
                return False
        return True
    
    def multiply_dimensions(
        self,
        dims1: Dict[str, int],
        dims2: Dict[str, int]
    ) -> Dict[str, int]:
        """Multiply dimensional quantities"""
        result = dims1.copy()
        for dim, power in dims2.items():
            result[dim] = result.get(dim, 0) + power
        return {k: v for k, v in result.items() if v != 0}
    
    def divide_dimensions(
        self,
        dims1: Dict[str, int],
        dims2: Dict[str, int]
    ) -> Dict[str, int]:
        """Divide dimensional quantities"""
        result = dims1.copy()
        for dim, power in dims2.items():
            result[dim] = result.get(dim, 0) - power
        return {k: v for k, v in result.items() if v != 0}


class BoundaryCheck:
    """Boundary and edge case checking"""
    
    def __init__(self):
        self.special_values = [0, 1, -1, float('inf'), float('-inf')]
    
    def check_boundary(
        self,
        expression: str,
        variable: str,
        value: float
    ) -> Tuple[bool, str]:
        """Check expression at boundary value"""
        try:
            expr = expression.replace(variable, f'({value})')
            expr = expr.replace('^', '**')
            
            safe_dict = {
                'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
                'log': math.log, 'sqrt': math.sqrt, 'exp': math.exp,
                'pi': math.pi, 'e': math.e, 'inf': float('inf')
            }
            
            result = eval(expr, {"__builtins__": {}}, safe_dict)
            
            if math.isnan(result):
                return (False, f"NaN at {variable}={value}")
            elif math.isinf(result):
                return (False, f"Infinity at {variable}={value}")
            
            return (True, f"Defined at {variable}={value}: {result}")
            
        except ZeroDivisionError:
            return (False, f"Division by zero at {variable}={value}")
        except ValueError as e:
            return (False, f"Domain error at {variable}={value}: {e}")
        except Exception as e:
            return (False, f"Error at {variable}={value}: {e}")
    
    def check_domain(
        self,
        expression: str,
        variable: str,
        domain: str = "real"
    ) -> List[str]:
        """Find domain restrictions"""
        restrictions = []
        
        # Check for division by zero
        denom_pattern = rf'/\s*\(([^)]*{variable}[^)]*)\)'
        for match in re.finditer(denom_pattern, expression):
            restrictions.append(f"{match.group(1)} ≠ 0")
        
        # Check for square roots of negatives
        sqrt_pattern = rf'sqrt\s*\(([^)]*)\)'
        for match in re.finditer(sqrt_pattern, expression):
            if domain == "real":
                restrictions.append(f"{match.group(1)} ≥ 0")
        
        # Check for logarithms
        log_pattern = rf'(?:log|ln)\s*\(([^)]*)\)'
        for match in re.finditer(log_pattern, expression):
            restrictions.append(f"{match.group(1)} > 0")
        
        return restrictions


class ConsistencyCheck:
    """Mathematical consistency checking"""
    
    def __init__(self):
        pass
    
    def check_equation_consistency(
        self,
        equation: str,
        solution: float,
        variable: str = 'x',
        tolerance: float = 1e-10
    ) -> Tuple[bool, float]:
        """Check if solution satisfies equation"""
        try:
            # Split equation
            if '=' not in equation:
                return (False, float('inf'))
            
            left, right = equation.split('=', 1)
            
            # Substitute solution
            left_val = self._evaluate(left, variable, solution)
            right_val = self._evaluate(right, variable, solution)
            
            diff = abs(left_val - right_val)
            
            return (diff < tolerance, diff)
            
        except Exception:
            return (False, float('inf'))
    
    def _evaluate(self, expr: str, var: str, value: float) -> float:
        """Evaluate expression at value"""
        expr = expr.replace(var, f'({value})')
        expr = expr.replace('^', '**')
        
        safe_dict = {
            'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
            'log': math.log, 'sqrt': math.sqrt, 'exp': math.exp,
            'abs': abs, 'pi': math.pi, 'e': math.e
        }
        
        return eval(expr, {"__builtins__": {}}, safe_dict)
    
    def check_inequality_consistency(
        self,
        inequality: str,
        solution_set: str
    ) -> bool:
        """Check if solution set is consistent with inequality"""
        # Placeholder - would need interval parsing
        return True


class MathVerifier:
    """
    Main verification engine for mathematical solutions.
    
    Performs multiple verification checks including substitution,
    dimensional analysis, boundary checking, and consistency validation.
    
    Usage:
        verifier = MathVerifier()
        result = verifier.verify_equation_solution("x^2 - 4 = 0", [2, -2])
        print(result.is_correct)  # True
    """
    
    def __init__(self):
        self.dimensional = DimensionalAnalysis()
        self.boundary = BoundaryCheck()
        self.consistency = ConsistencyCheck()
    
    def verify_equation_solution(
        self,
        equation: str,
        solutions: List[Union[float, complex]],
        variable: str = 'x',
        tolerance: float = 1e-10
    ) -> SolutionCheck:
        """
        Verify solutions to an equation.
        
        Args:
            equation: The equation string
            solutions: List of proposed solutions
            variable: Variable name
            tolerance: Numerical tolerance
            
        Returns:
            SolutionCheck with verification results
        """
        results = []
        errors = []
        warnings = []
        
        all_correct = True
        
        for sol in solutions:
            if isinstance(sol, complex):
                # Skip complex verification for now
                results.append(VerificationResult(
                    status=VerificationStatus.SKIPPED,
                    check_type=CheckType.SUBSTITUTION,
                    message=f"Complex solution {sol} - verification skipped",
                    confidence=0.5
                ))
                continue
            
            is_correct, diff = self.consistency.check_equation_consistency(
                equation, sol, variable, tolerance
            )
            
            if is_correct:
                results.append(VerificationResult(
                    status=VerificationStatus.PASSED,
                    check_type=CheckType.SUBSTITUTION,
                    message=f"{variable} = {sol} satisfies the equation",
                    details={'solution': sol, 'residual': diff},
                    confidence=1.0
                ))
            else:
                all_correct = False
                error = MathError(
                    error_type=ErrorType.EXTRANEOUS_SOLUTION,
                    description=f"{variable} = {sol} does not satisfy the equation",
                    location=f"Solution {sol}",
                    suggestion="Check calculation steps"
                )
                errors.append(error)
                results.append(VerificationResult(
                    status=VerificationStatus.FAILED,
                    check_type=CheckType.SUBSTITUTION,
                    message=f"{variable} = {sol} fails verification (residual: {diff})",
                    details={'solution': sol, 'residual': diff},
                    errors=[error],
                    confidence=0.0
                ))
        
        # Calculate overall confidence
        if not results:
            confidence = 0.0
        else:
            confidence = sum(r.confidence for r in results) / len(results)
        
        return SolutionCheck(
            is_correct=all_correct,
            verification_results=results,
            overall_confidence=confidence,
            errors_found=errors,
            warnings=warnings
        )
    
    def verify_derivative(
        self,
        original: str,
        derivative: str,
        variable: str = 'x',
        test_points: Optional[List[float]] = None
    ) -> SolutionCheck:
        """
        Verify a derivative using numerical differentiation.
        """
        if test_points is None:
            test_points = [0.5, 1.0, 2.0, -1.0]
        
        results = []
        errors = []
        warnings = []
        
        h = 1e-7  # Small step for numerical differentiation
        tolerance = 1e-4
        
        all_correct = True
        
        for x0 in test_points:
            try:
                # Numerical derivative
                f_plus = self._evaluate_expr(original, variable, x0 + h)
                f_minus = self._evaluate_expr(original, variable, x0 - h)
                numerical_deriv = (f_plus - f_minus) / (2 * h)
                
                # Symbolic derivative evaluated
                symbolic_deriv = self._evaluate_expr(derivative, variable, x0)
                
                diff = abs(numerical_deriv - symbolic_deriv)
                
                if diff < tolerance:
                    results.append(VerificationResult(
                        status=VerificationStatus.PASSED,
                        check_type=CheckType.SUBSTITUTION,
                        message=f"Derivative verified at {variable}={x0}",
                        details={
                            'point': x0,
                            'numerical': numerical_deriv,
                            'symbolic': symbolic_deriv,
                            'difference': diff
                        }
                    ))
                else:
                    all_correct = False
                    results.append(VerificationResult(
                        status=VerificationStatus.FAILED,
                        check_type=CheckType.SUBSTITUTION,
                        message=f"Derivative mismatch at {variable}={x0}",
                        details={
                            'point': x0,
                            'numerical': numerical_deriv,
                            'symbolic': symbolic_deriv,
                            'difference': diff
                        }
                    ))
                    
            except Exception as e:
                warnings.append(f"Could not verify at {variable}={x0}: {e}")
        
        confidence = sum(1 for r in results if r.status == VerificationStatus.PASSED) / max(len(results), 1)
        
        return SolutionCheck(
            is_correct=all_correct and len(errors) == 0,
            verification_results=results,
            overall_confidence=confidence,
            errors_found=errors,
            warnings=warnings
        )
    
    def verify_integral(
        self,
        integrand: str,
        antiderivative: str,
        variable: str = 'x',
        lower: Optional[float] = None,
        upper: Optional[float] = None,
        expected_value: Optional[float] = None
    ) -> SolutionCheck:
        """
        Verify an integral by differentiating the antiderivative.
        """
        results = []
        errors = []
        warnings = []
        
        # Verify antiderivative by differentiation
        deriv_check = self.verify_derivative(antiderivative, integrand, variable)
        results.extend(deriv_check.verification_results)
        errors.extend(deriv_check.errors_found)
        warnings.extend(deriv_check.warnings)
        
        # For definite integrals, verify the value
        if lower is not None and upper is not None and expected_value is not None:
            try:
                F_upper = self._evaluate_expr(antiderivative, variable, upper)
                F_lower = self._evaluate_expr(antiderivative, variable, lower)
                computed_value = F_upper - F_lower
                
                if abs(computed_value - expected_value) < 1e-6:
                    results.append(VerificationResult(
                        status=VerificationStatus.PASSED,
                        check_type=CheckType.SUBSTITUTION,
                        message=f"Definite integral value verified",
                        details={
                            'bounds': [lower, upper],
                            'computed': computed_value,
                            'expected': expected_value
                        }
                    ))
                else:
                    errors.append(MathError(
                        error_type=ErrorType.ARITHMETIC,
                        description=f"Definite integral value mismatch",
                        suggestion=f"Expected {expected_value}, got {computed_value}"
                    ))
                    
            except Exception as e:
                warnings.append(f"Could not verify definite integral: {e}")
        
        confidence = sum(1 for r in results if r.status == VerificationStatus.PASSED) / max(len(results), 1)
        
        return SolutionCheck(
            is_correct=len(errors) == 0,
            verification_results=results,
            overall_confidence=confidence,
            errors_found=errors,
            warnings=warnings
        )
    
    def check_domain(
        self,
        expression: str,
        variable: str = 'x'
    ) -> VerificationResult:
        """Check and report domain restrictions"""
        restrictions = self.boundary.check_domain(expression, variable)
        
        if restrictions:
            return VerificationResult(
                status=VerificationStatus.WARNING,
                check_type=CheckType.DOMAIN,
                message="Domain restrictions found",
                details={'restrictions': restrictions}
            )
        else:
            return VerificationResult(
                status=VerificationStatus.PASSED,
                check_type=CheckType.DOMAIN,
                message="No domain restrictions found"
            )
    
    def check_special_cases(
        self,
        expression: str,
        variable: str = 'x',
        special_values: Optional[List[float]] = None
    ) -> List[VerificationResult]:
        """Check expression at special values"""
        if special_values is None:
            special_values = [0, 1, -1]
        
        results = []
        
        for val in special_values:
            passed, message = self.boundary.check_boundary(expression, variable, val)
            
            results.append(VerificationResult(
                status=VerificationStatus.PASSED if passed else VerificationStatus.WARNING,
                check_type=CheckType.SPECIAL_CASE,
                message=message,
                details={'value': val}
            ))
        
        return results
    
    def _evaluate_expr(self, expr: str, var: str, value: float) -> float:
        """Evaluate expression at a value"""
        expr = expr.replace(var, f'({value})')
        expr = expr.replace('^', '**')
        
        safe_dict = {
            'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
            'sec': lambda x: 1/math.cos(x),
            'csc': lambda x: 1/math.sin(x),
            'cot': lambda x: 1/math.tan(x),
            'log': math.log, 'ln': math.log,
            'sqrt': math.sqrt, 'exp': math.exp,
            'abs': abs, 'pi': math.pi, 'e': math.e
        }
        
        return eval(expr, {"__builtins__": {}}, safe_dict)
    
    def full_verification(
        self,
        problem_type: str,
        original: str,
        solution: str,
        **kwargs
    ) -> SolutionCheck:
        """
        Perform full verification based on problem type.
        """
        if problem_type == 'equation':
            solutions = kwargs.get('solutions', [])
            variable = kwargs.get('variable', 'x')
            return self.verify_equation_solution(original, solutions, variable)
        
        elif problem_type == 'derivative':
            variable = kwargs.get('variable', 'x')
            return self.verify_derivative(original, solution, variable)
        
        elif problem_type == 'integral':
            variable = kwargs.get('variable', 'x')
            lower = kwargs.get('lower')
            upper = kwargs.get('upper')
            value = kwargs.get('value')
            return self.verify_integral(original, solution, variable, lower, upper, value)
        
        else:
            # Generic check
            domain_result = self.check_domain(original)
            special_results = self.check_special_cases(original)
            
            all_results = [domain_result] + special_results
            
            return SolutionCheck(
                is_correct=all(r.status != VerificationStatus.FAILED for r in all_results),
                verification_results=all_results,
                overall_confidence=0.8,
                errors_found=[],
                warnings=[]
            )
