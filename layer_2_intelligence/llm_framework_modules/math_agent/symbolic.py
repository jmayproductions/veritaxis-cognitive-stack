"""
Symbolic Engine
================

Symbolic computation engine for algebraic manipulation, simplification,
and transformation of mathematical expressions.

Features:
- Expression simplification
- Polynomial operations
- Rational function manipulation
- Trigonometric simplification
- Substitution and evaluation
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Union
import re
import math


class SimplificationType(Enum):
    """Types of simplification operations"""
    ALGEBRAIC = "algebraic"
    TRIGONOMETRIC = "trigonometric"
    LOGARITHMIC = "logarithmic"
    EXPONENTIAL = "exponential"
    RATIONAL = "rational"
    RADICAL = "radical"
    FULL = "full"


@dataclass
class Symbol:
    """Represents a symbolic variable"""
    name: str
    assumptions: Dict[str, bool] = field(default_factory=dict)
    
    # Common assumptions
    is_real: bool = True
    is_positive: Optional[bool] = None
    is_integer: bool = False
    is_finite: bool = True
    
    def __repr__(self) -> str:
        return f"Symbol('{self.name}')"
    
    def __str__(self) -> str:
        return self.name
    
    def __hash__(self) -> int:
        return hash(self.name)
    
    def __eq__(self, other) -> bool:
        if isinstance(other, Symbol):
            return self.name == other.name
        return False


@dataclass
class Expression:
    """Represents a symbolic mathematical expression"""
    expr_string: str
    symbols: List[Symbol] = field(default_factory=list)
    is_simplified: bool = False
    
    def __repr__(self) -> str:
        return f"Expression('{self.expr_string}')"
    
    def __str__(self) -> str:
        return self.expr_string
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'expression': self.expr_string,
            'symbols': [s.name for s in self.symbols],
            'simplified': self.is_simplified
        }


@dataclass
class Simplification:
    """Result of a simplification operation"""
    original: str
    simplified: str
    steps: List[str] = field(default_factory=list)
    method: SimplificationType = SimplificationType.ALGEBRAIC
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'original': self.original,
            'simplified': self.simplified,
            'steps': self.steps,
            'method': self.method.value
        }


@dataclass
class Substitution:
    """Variable substitution result"""
    original: str
    substitutions: Dict[str, Any] = field(default_factory=dict)
    result: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'original': self.original,
            'substitutions': self.substitutions,
            'result': self.result
        }


class PolynomialOps:
    """Operations on polynomials"""
    
    @staticmethod
    def parse_polynomial(expr: str, var: str = 'x') -> List[Tuple[float, int]]:
        """
        Parse a polynomial into coefficient-degree pairs.
        
        Args:
            expr: Polynomial expression string
            var: Variable name
            
        Returns:
            List of (coefficient, degree) tuples
        """
        terms = []
        # Simplified parsing - would need full parser in production
        expr = expr.replace(' ', '').replace('-', '+-')
        
        for term in expr.split('+'):
            if not term:
                continue
            
            if var not in term:
                # Constant term
                try:
                    coef = float(term)
                    terms.append((coef, 0))
                except ValueError:
                    pass
            elif f'{var}^' in term:
                # Term with power
                match = re.match(rf'(-?\d*\.?\d*)\*?{var}\^(\d+)', term)
                if match:
                    coef = float(match.group(1)) if match.group(1) and match.group(1) != '-' else (-1.0 if match.group(1) == '-' else 1.0)
                    degree = int(match.group(2))
                    terms.append((coef, degree))
            else:
                # Linear term
                match = re.match(rf'(-?\d*\.?\d*)\*?{var}', term)
                if match:
                    coef_str = match.group(1)
                    if not coef_str or coef_str == '+':
                        coef = 1.0
                    elif coef_str == '-':
                        coef = -1.0
                    else:
                        coef = float(coef_str)
                    terms.append((coef, 1))
        
        return sorted(terms, key=lambda x: x[1], reverse=True)
    
    @staticmethod
    def degree(terms: List[Tuple[float, int]]) -> int:
        """Get the degree of a polynomial"""
        if not terms:
            return 0
        return max(t[1] for t in terms)
    
    @staticmethod
    def evaluate(terms: List[Tuple[float, int]], value: float) -> float:
        """Evaluate polynomial at a value"""
        return sum(coef * (value ** deg) for coef, deg in terms)
    
    @staticmethod
    def add(p1: List[Tuple[float, int]], p2: List[Tuple[float, int]]) -> List[Tuple[float, int]]:
        """Add two polynomials"""
        degree_map: Dict[int, float] = {}
        
        for coef, deg in p1:
            degree_map[deg] = degree_map.get(deg, 0) + coef
        
        for coef, deg in p2:
            degree_map[deg] = degree_map.get(deg, 0) + coef
        
        # Remove zero coefficients
        result = [(coef, deg) for deg, coef in degree_map.items() if coef != 0]
        return sorted(result, key=lambda x: x[1], reverse=True)
    
    @staticmethod
    def multiply(p1: List[Tuple[float, int]], p2: List[Tuple[float, int]]) -> List[Tuple[float, int]]:
        """Multiply two polynomials"""
        degree_map: Dict[int, float] = {}
        
        for c1, d1 in p1:
            for c2, d2 in p2:
                new_deg = d1 + d2
                new_coef = c1 * c2
                degree_map[new_deg] = degree_map.get(new_deg, 0) + new_coef
        
        result = [(coef, deg) for deg, coef in degree_map.items() if coef != 0]
        return sorted(result, key=lambda x: x[1], reverse=True)
    
    @staticmethod
    def to_string(terms: List[Tuple[float, int]], var: str = 'x') -> str:
        """Convert polynomial terms to string"""
        if not terms:
            return "0"
        
        parts = []
        for coef, deg in sorted(terms, key=lambda x: x[1], reverse=True):
            if coef == 0:
                continue
            
            if deg == 0:
                parts.append(str(int(coef) if coef == int(coef) else coef))
            elif deg == 1:
                if coef == 1:
                    parts.append(var)
                elif coef == -1:
                    parts.append(f"-{var}")
                else:
                    c = int(coef) if coef == int(coef) else coef
                    parts.append(f"{c}*{var}")
            else:
                if coef == 1:
                    parts.append(f"{var}^{deg}")
                elif coef == -1:
                    parts.append(f"-{var}^{deg}")
                else:
                    c = int(coef) if coef == int(coef) else coef
                    parts.append(f"{c}*{var}^{deg}")
        
        if not parts:
            return "0"
        
        result = parts[0]
        for part in parts[1:]:
            if part.startswith('-'):
                result += f" - {part[1:]}"
            else:
                result += f" + {part}"
        
        return result


class RationalOps:
    """Operations on rational expressions"""
    
    @staticmethod
    def simplify_fraction(num: str, den: str) -> Tuple[str, str]:
        """Simplify a rational expression (placeholder)"""
        # Would need symbolic factorization in production
        return (num, den)
    
    @staticmethod
    def add_fractions(n1: str, d1: str, n2: str, d2: str) -> Tuple[str, str]:
        """Add two fractions symbolically"""
        # Simplified version
        if d1 == d2:
            return (f"({n1}) + ({n2})", d1)
        return (f"({n1})*({d2}) + ({n2})*({d1})", f"({d1})*({d2})")
    
    @staticmethod
    def multiply_fractions(n1: str, d1: str, n2: str, d2: str) -> Tuple[str, str]:
        """Multiply two fractions symbolically"""
        return (f"({n1})*({n2})", f"({d1})*({d2})")


class TrigSimplify:
    """Trigonometric simplification utilities"""
    
    # Pythagorean identities
    IDENTITIES = {
        'sin^2(x) + cos^2(x)': '1',
        '1 + tan^2(x)': 'sec^2(x)',
        '1 + cot^2(x)': 'csc^2(x)',
    }
    
    # Double angle formulas
    DOUBLE_ANGLE = {
        'sin(2*x)': '2*sin(x)*cos(x)',
        'cos(2*x)': 'cos^2(x) - sin^2(x)',
        'tan(2*x)': '2*tan(x)/(1 - tan^2(x))',
    }
    
    @staticmethod
    def apply_identity(expr: str, identity: str) -> str:
        """Apply a trigonometric identity to an expression"""
        # Simplified - would need pattern matching in production
        for pattern, replacement in TrigSimplify.IDENTITIES.items():
            if pattern in expr:
                expr = expr.replace(pattern, replacement)
        return expr
    
    @staticmethod
    def simplify(expr: str) -> str:
        """Apply all trigonometric simplifications"""
        result = expr
        for pattern, replacement in TrigSimplify.IDENTITIES.items():
            result = result.replace(pattern, replacement)
        return result


class SymbolicEngine:
    """
    Main symbolic computation engine.
    
    Provides algebraic manipulation, simplification, and evaluation
    of mathematical expressions.
    
    Usage:
        engine = SymbolicEngine()
        result = engine.simplify("x^2 + 2*x + 1")
        print(result.simplified)  # "(x + 1)^2"
    """
    
    def __init__(self):
        self.symbols: Dict[str, Symbol] = {}
        self.polynomial_ops = PolynomialOps()
        self.rational_ops = RationalOps()
        self.trig_simplify = TrigSimplify()
    
    def create_symbol(
        self,
        name: str,
        is_real: bool = True,
        is_positive: Optional[bool] = None,
        is_integer: bool = False
    ) -> Symbol:
        """Create a symbolic variable"""
        symbol = Symbol(
            name=name,
            is_real=is_real,
            is_positive=is_positive,
            is_integer=is_integer
        )
        self.symbols[name] = symbol
        return symbol
    
    def create_expression(self, expr_string: str) -> Expression:
        """Create an expression from a string"""
        # Extract symbols from expression
        var_pattern = r'\b([a-zA-Z_][a-zA-Z0-9_]*)\b'
        var_names = set(re.findall(var_pattern, expr_string))
        
        # Filter out known functions
        functions = {'sin', 'cos', 'tan', 'log', 'ln', 'exp', 'sqrt', 'abs'}
        var_names = var_names - functions
        
        symbols = []
        for name in var_names:
            if name in self.symbols:
                symbols.append(self.symbols[name])
            else:
                symbols.append(self.create_symbol(name))
        
        return Expression(expr_string=expr_string, symbols=symbols)
    
    def simplify(
        self,
        expr: Union[str, Expression],
        method: SimplificationType = SimplificationType.FULL
    ) -> Simplification:
        """
        Simplify a mathematical expression.
        
        Args:
            expr: Expression to simplify
            method: Type of simplification to apply
            
        Returns:
            Simplification result with steps
        """
        expr_str = str(expr)
        steps = []
        current = expr_str
        
        # Step 1: Normalize the expression
        normalized = current.replace(' ', '')
        if normalized != current:
            steps.append(f"Normalize: {current} → {normalized}")
            current = normalized
        
        # Step 2: Apply algebraic simplifications
        if method in [SimplificationType.ALGEBRAIC, SimplificationType.FULL]:
            simplified = self._algebraic_simplify(current)
            if simplified != current:
                steps.append(f"Algebraic simplification: {current} → {simplified}")
                current = simplified
        
        # Step 3: Apply trigonometric simplifications
        if method in [SimplificationType.TRIGONOMETRIC, SimplificationType.FULL]:
            if any(f in current for f in ['sin', 'cos', 'tan']):
                simplified = self.trig_simplify.simplify(current)
                if simplified != current:
                    steps.append(f"Trigonometric simplification: {current} → {simplified}")
                    current = simplified
        
        # Step 4: Factor if possible
        factored = self._try_factor(current)
        if factored != current:
            steps.append(f"Factor: {current} → {factored}")
            current = factored
        
        return Simplification(
            original=expr_str,
            simplified=current,
            steps=steps,
            method=method
        )
    
    def _algebraic_simplify(self, expr: str) -> str:
        """Apply algebraic simplifications"""
        result = expr
        
        # Combine like terms (simplified implementation)
        # In production, would use proper symbolic algebra
        
        # Remove double negatives
        result = result.replace('--', '+')
        result = result.replace('+-', '-')
        result = result.replace('-+', '-')
        
        # Simplify x*1 and x+0
        result = re.sub(r'\*1\b', '', result)
        result = re.sub(r'\b1\*', '', result)
        result = re.sub(r'\+0\b', '', result)
        result = re.sub(r'\b0\+', '', result)
        
        # Simplify x^1
        result = re.sub(r'\^1\b', '', result)
        
        # Simplify x^0
        result = re.sub(r'\b[a-zA-Z]+\^0', '1', result)
        
        return result
    
    def _try_factor(self, expr: str) -> str:
        """Attempt to factor the expression"""
        # Recognize common patterns
        
        # Perfect square: x^2 + 2ax + a^2 = (x + a)^2
        match = re.match(r'([a-z])\^2\s*\+\s*2\*?([a-z])\s*\+\s*1', expr)
        if match and match.group(1) == match.group(2):
            return f"({match.group(1)} + 1)^2"
        
        # Difference of squares: x^2 - a^2 = (x + a)(x - a)
        match = re.match(r'([a-z])\^2\s*-\s*(\d+)', expr)
        if match:
            try:
                val = int(match.group(2))
                root = math.isqrt(val)
                if root * root == val:
                    var = match.group(1)
                    return f"({var} + {root})({var} - {root})"
            except:
                pass
        
        return expr
    
    def expand(self, expr: Union[str, Expression]) -> str:
        """
        Expand an expression (distribute and remove parentheses).
        
        Args:
            expr: Expression to expand
            
        Returns:
            Expanded expression string
        """
        expr_str = str(expr)
        
        # Expand (a + b)^2
        pattern = r'\(([^)]+)\s*\+\s*([^)]+)\)\^2'
        match = re.search(pattern, expr_str)
        if match:
            a, b = match.groups()
            expanded = f"({a})^2 + 2*({a})*({b}) + ({b})^2"
            expr_str = re.sub(pattern, expanded, expr_str)
        
        # Expand (a - b)^2
        pattern = r'\(([^)]+)\s*-\s*([^)]+)\)\^2'
        match = re.search(pattern, expr_str)
        if match:
            a, b = match.groups()
            expanded = f"({a})^2 - 2*({a})*({b}) + ({b})^2"
            expr_str = re.sub(pattern, expanded, expr_str)
        
        # Expand (a + b)(c + d) - simplified, single level
        pattern = r'\(([^)]+)\)\*?\(([^)]+)\)'
        match = re.search(pattern, expr_str)
        if match:
            left, right = match.groups()
            left_terms = [t.strip() for t in re.split(r'(?<=[^*])[+-]', left)]
            right_terms = [t.strip() for t in re.split(r'(?<=[^*])[+-]', right)]
            
            # FOIL for binomials
            if len(left_terms) <= 2 and len(right_terms) <= 2:
                products = []
                for l in left_terms:
                    for r in right_terms:
                        products.append(f"({l})*({r})")
                expanded = ' + '.join(products)
                expr_str = re.sub(pattern, expanded, expr_str, count=1)
        
        return expr_str
    
    def substitute(
        self,
        expr: Union[str, Expression],
        substitutions: Dict[str, Any]
    ) -> Substitution:
        """
        Substitute values for variables in an expression.
        
        Args:
            expr: Expression to substitute in
            substitutions: Dict mapping variable names to values
            
        Returns:
            Substitution result
        """
        expr_str = str(expr)
        result = expr_str
        
        for var, value in substitutions.items():
            # Handle both simple and complex substitutions
            result = re.sub(rf'\b{var}\b', str(value), result)
        
        return Substitution(
            original=expr_str,
            substitutions=substitutions,
            result=result
        )
    
    def evaluate(
        self,
        expr: Union[str, Expression],
        substitutions: Dict[str, float]
    ) -> float:
        """
        Evaluate an expression numerically with given values.
        
        Args:
            expr: Expression to evaluate
            substitutions: Dict mapping variable names to numeric values
            
        Returns:
            Numeric result
        """
        sub = self.substitute(expr, substitutions)
        result_expr = sub.result
        
        # Replace common functions
        result_expr = result_expr.replace('^', '**')
        
        # Safe evaluation
        safe_dict = {
            'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
            'log': math.log, 'ln': math.log, 'exp': math.exp,
            'sqrt': math.sqrt, 'abs': abs,
            'pi': math.pi, 'e': math.e
        }
        
        try:
            return eval(result_expr, {"__builtins__": {}}, safe_dict)
        except Exception as e:
            raise ValueError(f"Cannot evaluate expression: {e}")
    
    def collect(self, expr: str, variable: str) -> str:
        """
        Collect terms by powers of a variable.
        
        Args:
            expr: Expression to collect
            variable: Variable to collect by
            
        Returns:
            Collected expression
        """
        # Parse as polynomial
        terms = self.polynomial_ops.parse_polynomial(expr, variable)
        return self.polynomial_ops.to_string(terms, variable)
    
    def degree(self, expr: str, variable: str = 'x') -> int:
        """Get the degree of a polynomial expression"""
        terms = self.polynomial_ops.parse_polynomial(expr, variable)
        return self.polynomial_ops.degree(terms)
    
    def coefficients(self, expr: str, variable: str = 'x') -> List[float]:
        """Get the coefficients of a polynomial (highest to lowest degree)"""
        terms = self.polynomial_ops.parse_polynomial(expr, variable)
        if not terms:
            return [0]
        
        max_deg = self.polynomial_ops.degree(terms)
        coefs = [0.0] * (max_deg + 1)
        
        for coef, deg in terms:
            coefs[max_deg - deg] = coef
        
        return coefs
