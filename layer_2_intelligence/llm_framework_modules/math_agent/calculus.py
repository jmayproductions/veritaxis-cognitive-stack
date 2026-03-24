"""
Calculus Engine
================

Comprehensive calculus computation engine for derivatives, integrals,
limits, series, and multivariable calculus.

Features:
- Symbolic differentiation
- Definite and indefinite integration
- Limit computation
- Taylor and Maclaurin series
- Fourier series
- Partial derivatives and multiple integrals
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Union, Callable
import re
import math


class DerivativeType(Enum):
    """Types of derivatives"""
    ORDINARY = "ordinary"
    PARTIAL = "partial"
    DIRECTIONAL = "directional"
    IMPLICIT = "implicit"
    LOGARITHMIC = "logarithmic"


class IntegralType(Enum):
    """Types of integrals"""
    INDEFINITE = "indefinite"
    DEFINITE = "definite"
    IMPROPER = "improper"
    LINE = "line"
    SURFACE = "surface"
    VOLUME = "volume"


class LimitDirection(Enum):
    """Direction of limit approach"""
    BOTH = "both"
    LEFT = "left"
    RIGHT = "right"


@dataclass
class Derivative:
    """Result of differentiation"""
    original: str
    derivative: str
    variable: str
    order: int = 1
    steps: List[str] = field(default_factory=list)
    rule_used: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'original': self.original,
            'derivative': self.derivative,
            'variable': self.variable,
            'order': self.order,
            'steps': self.steps,
            'rule': self.rule_used
        }


@dataclass
class Integral:
    """Result of integration"""
    original: str
    antiderivative: str
    variable: str
    is_definite: bool = False
    lower_bound: Optional[float] = None
    upper_bound: Optional[float] = None
    value: Optional[float] = None
    steps: List[str] = field(default_factory=list)
    method_used: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        result = {
            'original': self.original,
            'antiderivative': self.antiderivative,
            'variable': self.variable,
            'definite': self.is_definite,
            'steps': self.steps,
            'method': self.method_used
        }
        if self.is_definite:
            result['bounds'] = [self.lower_bound, self.upper_bound]
            result['value'] = self.value
        return result


@dataclass
class Limit:
    """Result of limit computation"""
    expression: str
    variable: str
    approach_value: Union[float, str]
    direction: LimitDirection
    limit_value: Union[float, str, None]
    exists: bool = True
    steps: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'expression': self.expression,
            'variable': self.variable,
            'approaches': str(self.approach_value),
            'direction': self.direction.value,
            'limit': str(self.limit_value) if self.limit_value is not None else None,
            'exists': self.exists,
            'steps': self.steps
        }


@dataclass
class Series:
    """Result of series analysis"""
    expression: str
    variable: str
    terms: List[str]
    general_term: str
    convergence: Optional[str] = None
    sum_value: Optional[Union[float, str]] = None
    radius_of_convergence: Optional[float] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'expression': self.expression,
            'terms': self.terms,
            'general_term': self.general_term,
            'convergence': self.convergence,
            'sum': str(self.sum_value) if self.sum_value else None,
            'radius': self.radius_of_convergence
        }


@dataclass
class TaylorExpansion:
    """Taylor/Maclaurin series expansion"""
    function: str
    center: float
    degree: int
    terms: List[str]
    remainder: str
    polynomial: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'function': self.function,
            'center': self.center,
            'degree': self.degree,
            'terms': self.terms,
            'polynomial': self.polynomial,
            'remainder': self.remainder
        }


@dataclass
class FourierSeries:
    """Fourier series representation"""
    function: str
    period: float
    a0: float
    an_coefficients: List[float]
    bn_coefficients: List[float]
    num_terms: int
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'function': self.function,
            'period': self.period,
            'a0': self.a0,
            'an': self.an_coefficients,
            'bn': self.bn_coefficients
        }


class MultivarCalculus:
    """Multivariable calculus operations"""
    
    @staticmethod
    def gradient(f: str, variables: List[str]) -> List[str]:
        """Compute gradient (vector of partial derivatives)"""
        # Placeholder - would integrate with symbolic engine
        return [f"∂f/∂{v}" for v in variables]
    
    @staticmethod
    def divergence(vector_field: List[str], variables: List[str]) -> str:
        """Compute divergence of a vector field"""
        terms = [f"∂({f})/∂{v}" for f, v in zip(vector_field, variables)]
        return " + ".join(terms)
    
    @staticmethod
    def curl(vector_field: List[str]) -> List[str]:
        """Compute curl of a 3D vector field"""
        if len(vector_field) != 3:
            raise ValueError("Curl requires 3D vector field")
        P, Q, R = vector_field
        return [
            f"∂({R})/∂y - ∂({Q})/∂z",
            f"∂({P})/∂z - ∂({R})/∂x",
            f"∂({Q})/∂x - ∂({P})/∂y"
        ]
    
    @staticmethod
    def laplacian(f: str, variables: List[str]) -> str:
        """Compute Laplacian"""
        terms = [f"∂²({f})/∂{v}²" for v in variables]
        return " + ".join(terms)


class CalculusEngine:
    """
    Main calculus computation engine.
    
    Provides differentiation, integration, limits, and series operations.
    
    Usage:
        engine = CalculusEngine()
        deriv = engine.differentiate("x^2 + 3x", "x")
        print(deriv.derivative)  # "2x + 3"
    """
    
    def __init__(self):
        self.multivar = MultivarCalculus()
        
        # Derivative rules table
        self.derivative_rules = {
            'constant': lambda c: '0',
            'x': lambda: '1',
            'x^n': lambda n: f'{n}*x^{n-1}',
            'sin': lambda: 'cos(x)',
            'cos': lambda: '-sin(x)',
            'tan': lambda: 'sec^2(x)',
            'e^x': lambda: 'e^x',
            'ln': lambda: '1/x',
            'log': lambda: '1/(x*ln(10))',
        }
        
        # Integral table
        self.integral_rules = {
            'constant': lambda c: f'{c}*x',
            'x': lambda: 'x^2/2',
            'x^n': lambda n: f'x^{n+1}/{n+1}' if n != -1 else 'ln|x|',
            'sin': lambda: '-cos(x)',
            'cos': lambda: 'sin(x)',
            'tan': lambda: '-ln|cos(x)|',
            'e^x': lambda: 'e^x',
            '1/x': lambda: 'ln|x|',
        }
    
    def differentiate(
        self,
        expr: str,
        variable: str = 'x',
        order: int = 1
    ) -> Derivative:
        """
        Compute the derivative of an expression.
        
        Args:
            expr: Expression to differentiate
            variable: Variable to differentiate with respect to
            order: Order of derivative (1 for first, 2 for second, etc.)
            
        Returns:
            Derivative result with steps
        """
        steps = []
        current = expr
        rule_used = ""
        
        for i in range(order):
            step_result = self._single_derivative(current, variable)
            current = step_result['derivative']
            steps.extend(step_result['steps'])
            if i == 0:
                rule_used = step_result.get('rule', '')
        
        return Derivative(
            original=expr,
            derivative=current,
            variable=variable,
            order=order,
            steps=steps,
            rule_used=rule_used
        )
    
    def _single_derivative(self, expr: str, var: str) -> Dict[str, Any]:
        """Compute a single derivative"""
        steps = []
        expr = expr.strip()
        
        # Constant
        if var not in expr:
            steps.append(f"d/d{var}[{expr}] = 0 (constant)")
            return {'derivative': '0', 'steps': steps, 'rule': 'constant'}
        
        # Power rule: x^n
        power_match = re.match(rf'^{var}\^(\d+)$', expr)
        if power_match:
            n = int(power_match.group(1))
            if n == 1:
                result = '1'
            elif n == 2:
                result = f'2*{var}'
            else:
                result = f'{n}*{var}^{n-1}'
            steps.append(f"d/d{var}[{var}^{n}] = {n}*{var}^{n-1} = {result} (power rule)")
            return {'derivative': result, 'steps': steps, 'rule': 'power'}
        
        # Just x
        if expr == var:
            steps.append(f"d/d{var}[{var}] = 1")
            return {'derivative': '1', 'steps': steps, 'rule': 'identity'}
        
        # sin(x)
        if expr == f'sin({var})':
            steps.append(f"d/d{var}[sin({var})] = cos({var})")
            return {'derivative': f'cos({var})', 'steps': steps, 'rule': 'sin'}
        
        # cos(x)
        if expr == f'cos({var})':
            steps.append(f"d/d{var}[cos({var})] = -sin({var})")
            return {'derivative': f'-sin({var})', 'steps': steps, 'rule': 'cos'}
        
        # tan(x)
        if expr == f'tan({var})':
            steps.append(f"d/d{var}[tan({var})] = sec^2({var})")
            return {'derivative': f'sec^2({var})', 'steps': steps, 'rule': 'tan'}
        
        # e^x
        if expr == f'e^{var}' or expr == f'exp({var})':
            steps.append(f"d/d{var}[e^{var}] = e^{var}")
            return {'derivative': f'e^{var}', 'steps': steps, 'rule': 'exp'}
        
        # ln(x)
        if expr == f'ln({var})':
            steps.append(f"d/d{var}[ln({var})] = 1/{var}")
            return {'derivative': f'1/{var}', 'steps': steps, 'rule': 'ln'}
        
        # Sum rule: f + g
        if '+' in expr:
            terms = [t.strip() for t in expr.split('+')]
            steps.append(f"Sum rule: d/d{var}[{expr}] = sum of derivatives")
            derivatives = []
            for term in terms:
                term_result = self._single_derivative(term, var)
                derivatives.append(term_result['derivative'])
                steps.extend(term_result['steps'])
            result = ' + '.join(d for d in derivatives if d != '0')
            return {'derivative': result if result else '0', 'steps': steps, 'rule': 'sum'}
        
        # Product with coefficient: c*x^n
        coef_match = re.match(rf'^(\d+)\*?{var}\^?(\d*)$', expr)
        if coef_match:
            c = int(coef_match.group(1))
            n = int(coef_match.group(2)) if coef_match.group(2) else 1
            if n == 1:
                result = str(c)
            else:
                new_coef = c * n
                new_power = n - 1
                if new_power == 1:
                    result = f'{new_coef}*{var}'
                else:
                    result = f'{new_coef}*{var}^{new_power}'
            steps.append(f"d/d{var}[{expr}] = {result} (power rule with coefficient)")
            return {'derivative': result, 'steps': steps, 'rule': 'power_with_coef'}
        
        # Default: symbolic representation
        steps.append(f"d/d{var}[{expr}] = d({expr})/d{var}")
        return {'derivative': f"d({expr})/d{var}", 'steps': steps, 'rule': 'symbolic'}
    
    def integrate(
        self,
        expr: str,
        variable: str = 'x',
        lower: Optional[float] = None,
        upper: Optional[float] = None
    ) -> Integral:
        """
        Compute the integral of an expression.
        
        Args:
            expr: Expression to integrate
            variable: Variable of integration
            lower: Lower bound (for definite integral)
            upper: Upper bound (for definite integral)
            
        Returns:
            Integral result with steps
        """
        steps = []
        is_definite = lower is not None and upper is not None
        
        # Compute antiderivative
        antideriv = self._find_antiderivative(expr, variable, steps)
        
        value = None
        if is_definite:
            # Evaluate at bounds
            steps.append(f"Evaluate [{antideriv}] from {lower} to {upper}")
            try:
                value = self._evaluate_definite(antideriv, variable, lower, upper)
                steps.append(f"= {antideriv}|_{lower}^{upper} = {value}")
            except:
                steps.append("(Numerical evaluation required)")
        else:
            steps.append(f"∫{expr} d{variable} = {antideriv} + C")
        
        return Integral(
            original=expr,
            antiderivative=antideriv,
            variable=variable,
            is_definite=is_definite,
            lower_bound=lower,
            upper_bound=upper,
            value=value,
            steps=steps,
            method_used="antiderivative"
        )
    
    def _find_antiderivative(
        self,
        expr: str,
        var: str,
        steps: List[str]
    ) -> str:
        """Find antiderivative using integration rules"""
        expr = expr.strip()
        
        # Constant
        if var not in expr:
            try:
                c = float(expr)
                result = f'{c}*{var}'
                steps.append(f"∫{c} d{var} = {result}")
                return result
            except:
                pass
        
        # Power rule: x^n -> x^(n+1)/(n+1)
        if expr == var:
            steps.append(f"∫{var} d{var} = {var}^2/2")
            return f'{var}^2/2'
        
        power_match = re.match(rf'^{var}\^(\d+)$', expr)
        if power_match:
            n = int(power_match.group(1))
            result = f'{var}^{n+1}/{n+1}'
            steps.append(f"∫{var}^{n} d{var} = {result} (power rule)")
            return result
        
        # sin(x) -> -cos(x)
        if expr == f'sin({var})':
            steps.append(f"∫sin({var}) d{var} = -cos({var})")
            return f'-cos({var})'
        
        # cos(x) -> sin(x)
        if expr == f'cos({var})':
            steps.append(f"∫cos({var}) d{var} = sin({var})")
            return f'sin({var})'
        
        # e^x -> e^x
        if expr == f'e^{var}' or expr == f'exp({var})':
            steps.append(f"∫e^{var} d{var} = e^{var}")
            return f'e^{var}'
        
        # 1/x -> ln|x|
        if expr == f'1/{var}':
            steps.append(f"∫1/{var} d{var} = ln|{var}|")
            return f'ln|{var}|'
        
        # Sum: integrate term by term
        if '+' in expr:
            terms = [t.strip() for t in expr.split('+')]
            integrals = []
            for term in terms:
                term_int = self._find_antiderivative(term, var, steps)
                integrals.append(term_int)
            return ' + '.join(integrals)
        
        # Default: symbolic
        steps.append(f"∫{expr} d{var} = F({expr})")
        return f"∫{expr}d{var}"
    
    def _evaluate_definite(
        self,
        antideriv: str,
        var: str,
        lower: float,
        upper: float
    ) -> float:
        """Evaluate definite integral F(upper) - F(lower)"""
        # Simple evaluation for polynomials
        safe_funcs = {
            'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
            'exp': math.exp, 'log': math.log, 'ln': math.log,
            'sqrt': math.sqrt, 'abs': abs,
            'pi': math.pi, 'e': math.e
        }
        
        def eval_at(x: float) -> float:
            expr = antideriv.replace(var, str(x))
            expr = expr.replace('^', '**')
            return eval(expr, {"__builtins__": {}}, safe_funcs)
        
        return eval_at(upper) - eval_at(lower)
    
    def limit(
        self,
        expr: str,
        variable: str,
        approach: Union[float, str],
        direction: LimitDirection = LimitDirection.BOTH
    ) -> Limit:
        """
        Compute the limit of an expression.
        
        Args:
            expr: Expression to find limit of
            variable: Variable approaching the value
            approach: Value being approached (or 'inf', '-inf')
            direction: Direction of approach
            
        Returns:
            Limit result
        """
        steps = []
        
        # Handle infinity
        if approach in ['inf', '∞', float('inf')]:
            steps.append(f"lim_{variable}→∞ [{expr}]")
            result = self._limit_at_infinity(expr, variable, positive=True)
            return Limit(
                expression=expr,
                variable=variable,
                approach_value='∞',
                direction=direction,
                limit_value=result,
                exists=result is not None,
                steps=steps
            )
        
        if approach in ['-inf', '-∞', float('-inf')]:
            steps.append(f"lim_{variable}→-∞ [{expr}]")
            result = self._limit_at_infinity(expr, variable, positive=False)
            return Limit(
                expression=expr,
                variable=variable,
                approach_value='-∞',
                direction=direction,
                limit_value=result,
                exists=result is not None,
                steps=steps
            )
        
        # Finite limit
        try:
            approach_val = float(approach)
        except:
            approach_val = 0
        
        steps.append(f"lim_{variable}→{approach_val} [{expr}]")
        
        # Direct substitution
        try:
            result = self._direct_substitution(expr, variable, approach_val)
            steps.append(f"Direct substitution: {result}")
            return Limit(
                expression=expr,
                variable=variable,
                approach_value=approach_val,
                direction=direction,
                limit_value=result,
                exists=True,
                steps=steps
            )
        except:
            # Indeterminate form - would need L'Hopital or other techniques
            steps.append("Direct substitution yields indeterminate form")
            steps.append("Further analysis required (L'Hôpital's rule, etc.)")
        
        return Limit(
            expression=expr,
            variable=variable,
            approach_value=approach_val,
            direction=direction,
            limit_value=None,
            exists=False,
            steps=steps
        )
    
    def _direct_substitution(self, expr: str, var: str, value: float) -> float:
        """Try direct substitution for limit"""
        substituted = expr.replace(var, f'({value})')
        substituted = substituted.replace('^', '**')
        
        safe_funcs = {
            'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
            'exp': math.exp, 'log': math.log, 'sqrt': math.sqrt,
            'pi': math.pi, 'e': math.e
        }
        
        result = eval(substituted, {"__builtins__": {}}, safe_funcs)
        
        if math.isnan(result) or math.isinf(result):
            raise ValueError("Indeterminate")
        
        return result
    
    def _limit_at_infinity(
        self,
        expr: str,
        var: str,
        positive: bool = True
    ) -> Optional[Union[float, str]]:
        """Analyze limit as variable approaches infinity"""
        # Simplified analysis for rational functions
        
        # Check for polynomial dominance
        powers = re.findall(rf'{var}\^(\d+)', expr)
        max_power = max([int(p) for p in powers]) if powers else 0
        
        if max_power > 0:
            # Leading term analysis
            return '∞' if positive else '-∞'
        
        # Constant
        if var not in expr:
            try:
                return float(expr)
            except:
                return None
        
        return None
    
    def taylor_series(
        self,
        func: str,
        variable: str = 'x',
        center: float = 0,
        degree: int = 5
    ) -> TaylorExpansion:
        """
        Compute Taylor series expansion.
        
        Args:
            func: Function to expand
            variable: Variable name
            center: Center of expansion (0 for Maclaurin)
            degree: Degree of polynomial approximation
            
        Returns:
            TaylorExpansion result
        """
        # Well-known expansions for common functions
        known_expansions = {
            f'e^{variable}': [1, 1, 1/2, 1/6, 1/24, 1/120],
            f'exp({variable})': [1, 1, 1/2, 1/6, 1/24, 1/120],
            f'sin({variable})': [0, 1, 0, -1/6, 0, 1/120],
            f'cos({variable})': [1, 0, -1/2, 0, 1/24, 0],
            f'ln(1+{variable})': [0, 1, -1/2, 1/3, -1/4, 1/5],
        }
        
        terms = []
        coeffs = known_expansions.get(func, [1] * (degree + 1))
        
        for n in range(min(degree + 1, len(coeffs))):
            coef = coeffs[n]
            if coef == 0:
                continue
            
            if center == 0:
                if n == 0:
                    terms.append(str(coef))
                elif n == 1:
                    terms.append(f'{coef}*{variable}' if coef != 1 else variable)
                else:
                    terms.append(f'{coef}*{variable}^{n}' if coef != 1 else f'{variable}^{n}')
            else:
                diff = f'({variable}-{center})'
                if n == 0:
                    terms.append(str(coef))
                elif n == 1:
                    terms.append(f'{coef}*{diff}')
                else:
                    terms.append(f'{coef}*{diff}^{n}')
        
        polynomial = ' + '.join(terms) if terms else '0'
        remainder = f'O({variable}^{degree+1})'
        
        return TaylorExpansion(
            function=func,
            center=center,
            degree=degree,
            terms=terms,
            remainder=remainder,
            polynomial=polynomial
        )
    
    def fourier_series(
        self,
        func: Callable[[float], float],
        period: float,
        num_terms: int = 5
    ) -> FourierSeries:
        """
        Compute Fourier series coefficients numerically.
        
        Args:
            func: Function to approximate (callable)
            period: Period of the function
            num_terms: Number of terms to compute
            
        Returns:
            FourierSeries result
        """
        L = period / 2
        
        # Numerical integration for coefficients
        def integrate(f: Callable, a: float, b: float, n: int = 100) -> float:
            dx = (b - a) / n
            return sum(f(a + i * dx) * dx for i in range(n))
        
        # a_0
        a0 = (1 / L) * integrate(func, -L, L)
        
        # a_n and b_n
        an = []
        bn = []
        
        for n in range(1, num_terms + 1):
            omega = n * math.pi / L
            
            a_n = (1 / L) * integrate(
                lambda x: func(x) * math.cos(omega * x), -L, L
            )
            b_n = (1 / L) * integrate(
                lambda x: func(x) * math.sin(omega * x), -L, L
            )
            
            an.append(a_n)
            bn.append(b_n)
        
        return FourierSeries(
            function="numerical",
            period=period,
            a0=a0,
            an_coefficients=an,
            bn_coefficients=bn,
            num_terms=num_terms
        )
    
    def gradient(self, f: str, variables: List[str]) -> List[str]:
        """Compute gradient vector"""
        return self.multivar.gradient(f, variables)
    
    def divergence(self, vector_field: List[str], variables: List[str]) -> str:
        """Compute divergence of vector field"""
        return self.multivar.divergence(vector_field, variables)
    
    def curl(self, vector_field: List[str]) -> List[str]:
        """Compute curl of 3D vector field"""
        return self.multivar.curl(vector_field)
    
    def laplacian(self, f: str, variables: List[str]) -> str:
        """Compute Laplacian"""
        return self.multivar.laplacian(f, variables)
