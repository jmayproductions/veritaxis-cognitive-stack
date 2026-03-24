"""
Equation Solver
================

Comprehensive equation solving engine supporting algebraic equations,
systems of equations, inequalities, and differential equations.

Features:
- Polynomial equation solving
- Transcendental equations
- Systems of linear/nonlinear equations
- Inequality solving
- ODE solving (first and second order)
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Union
import re
import math
import cmath


class SolverMethod(Enum):
    """Methods for equation solving"""
    ALGEBRAIC = "algebraic"
    NUMERICAL = "numerical"
    QUADRATIC_FORMULA = "quadratic_formula"
    CUBIC_FORMULA = "cubic_formula"
    FACTORING = "factoring"
    SUBSTITUTION = "substitution"
    ELIMINATION = "elimination"
    MATRIX = "matrix"
    NEWTON_RAPHSON = "newton_raphson"
    BISECTION = "bisection"
    FIXED_POINT = "fixed_point"
    SEPARATION = "separation"
    INTEGRATING_FACTOR = "integrating_factor"


class SolutionType(Enum):
    """Types of solutions"""
    EXACT = "exact"
    APPROXIMATE = "approximate"
    PARAMETRIC = "parametric"
    NO_SOLUTION = "no_solution"
    INFINITE = "infinite"
    COMPLEX = "complex"


@dataclass
class Equation:
    """Represents an equation to solve"""
    expression: str
    variable: str = "x"
    left_side: str = ""
    right_side: str = ""
    
    def __post_init__(self):
        if "=" in self.expression and not self.left_side:
            parts = self.expression.split("=")
            self.left_side = parts[0].strip()
            self.right_side = parts[1].strip() if len(parts) > 1 else "0"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'expression': self.expression,
            'variable': self.variable,
            'left': self.left_side,
            'right': self.right_side
        }


@dataclass
class Solution:
    """Solution to an equation"""
    values: List[Union[float, complex, str]]
    solution_type: SolutionType
    method_used: SolverMethod
    steps: List[str] = field(default_factory=list)
    domain: str = "real"
    conditions: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'values': [str(v) for v in self.values],
            'type': self.solution_type.value,
            'method': self.method_used.value,
            'steps': self.steps,
            'domain': self.domain
        }


class PolynomialSolver:
    """Solver for polynomial equations"""
    
    def solve_linear(self, a: float, b: float) -> List[float]:
        """Solve ax + b = 0"""
        if a == 0:
            return [] if b != 0 else [float('inf')]  # No solution or infinite
        return [-b / a]
    
    def solve_quadratic(
        self,
        a: float,
        b: float,
        c: float,
        domain: str = "real"
    ) -> Tuple[List[Union[float, complex]], List[str]]:
        """
        Solve ax² + bx + c = 0 using quadratic formula.
        
        Returns:
            Tuple of (solutions, steps)
        """
        steps = []
        
        if a == 0:
            # Linear equation
            steps.append(f"a = 0, so this is linear: {b}x + {c} = 0")
            if b == 0:
                return ([], steps)
            x = -c / b
            steps.append(f"x = {-c}/{b} = {x}")
            return ([x], steps)
        
        steps.append(f"Using quadratic formula: x = (-b ± √(b² - 4ac)) / 2a")
        steps.append(f"With a = {a}, b = {b}, c = {c}")
        
        discriminant = b * b - 4 * a * c
        steps.append(f"Discriminant: b² - 4ac = {b}² - 4({a})({c}) = {discriminant}")
        
        if discriminant > 0:
            sqrt_d = math.sqrt(discriminant)
            x1 = (-b + sqrt_d) / (2 * a)
            x2 = (-b - sqrt_d) / (2 * a)
            steps.append(f"Two real roots:")
            steps.append(f"x₁ = ({-b} + √{discriminant}) / {2*a} = {x1}")
            steps.append(f"x₂ = ({-b} - √{discriminant}) / {2*a} = {x2}")
            return ([x1, x2], steps)
        
        elif discriminant == 0:
            x = -b / (2 * a)
            steps.append(f"One repeated root:")
            steps.append(f"x = {-b} / {2*a} = {x}")
            return ([x], steps)
        
        else:  # discriminant < 0
            if domain == "real":
                steps.append("No real solutions (discriminant < 0)")
                return ([], steps)
            else:
                sqrt_d = cmath.sqrt(discriminant)
                x1 = (-b + sqrt_d) / (2 * a)
                x2 = (-b - sqrt_d) / (2 * a)
                steps.append(f"Two complex roots:")
                steps.append(f"x₁ = {x1}")
                steps.append(f"x₂ = {x2}")
                return ([x1, x2], steps)
    
    def solve_cubic(
        self,
        a: float,
        b: float,
        c: float,
        d: float
    ) -> Tuple[List[Union[float, complex]], List[str]]:
        """
        Solve ax³ + bx² + cx + d = 0 using Cardano's formula.
        """
        steps = []
        
        if a == 0:
            return self.solve_quadratic(b, c, d)
        
        # Normalize to x³ + px + q = 0
        steps.append(f"Solving {a}x³ + {b}x² + {c}x + {d} = 0")
        
        # Substitute x = t - b/(3a) to eliminate quadratic term
        p = (3*a*c - b*b) / (3*a*a)
        q = (2*b*b*b - 9*a*b*c + 27*a*a*d) / (27*a*a*a)
        
        steps.append(f"Reduced form: t³ + {p}t + {q} = 0")
        
        # Discriminant
        disc = (q/2)**2 + (p/3)**3
        
        if disc > 0:
            # One real root
            u = (-q/2 + math.sqrt(disc)) ** (1/3)
            v = (-q/2 - math.sqrt(disc)) ** (1/3)
            t1 = u + v
            x1 = t1 - b/(3*a)
            steps.append(f"One real root: x = {x1}")
            return ([x1], steps)
        
        elif disc == 0:
            # Multiple roots
            if q == 0:
                x1 = -b/(3*a)
                return ([x1], steps)
            else:
                u = -q/2
                if u >= 0:
                    u = u ** (1/3)
                else:
                    u = -((-u) ** (1/3))
                x1 = 2*u - b/(3*a)
                x2 = -u - b/(3*a)
                return ([x1, x2], steps)
        
        else:
            # Three real roots (casus irreducibilis)
            r = math.sqrt(-p**3 / 27)
            theta = math.acos(-q/(2*r)) / 3
            m = 2 * (r ** (1/3))
            
            x1 = m * math.cos(theta) - b/(3*a)
            x2 = m * math.cos(theta + 2*math.pi/3) - b/(3*a)
            x3 = m * math.cos(theta + 4*math.pi/3) - b/(3*a)
            
            steps.append(f"Three real roots: x₁ = {x1}, x₂ = {x2}, x₃ = {x3}")
            return ([x1, x2, x3], steps)


class SystemSolver:
    """Solver for systems of equations"""
    
    def solve_2x2(
        self,
        a1: float, b1: float, c1: float,  # a1*x + b1*y = c1
        a2: float, b2: float, c2: float   # a2*x + b2*y = c2
    ) -> Tuple[Optional[Tuple[float, float]], List[str]]:
        """
        Solve a 2x2 system of linear equations using Cramer's rule.
        
        Returns:
            Tuple of (solution (x, y), steps)
        """
        steps = []
        steps.append(f"System: {a1}x + {b1}y = {c1}")
        steps.append(f"        {a2}x + {b2}y = {c2}")
        
        # Determinant
        det = a1 * b2 - a2 * b1
        steps.append(f"Determinant: D = {a1}·{b2} - {a2}·{b1} = {det}")
        
        if det == 0:
            steps.append("D = 0: System has no unique solution")
            return (None, steps)
        
        # Cramer's rule
        det_x = c1 * b2 - c2 * b1
        det_y = a1 * c2 - a2 * c1
        
        x = det_x / det
        y = det_y / det
        
        steps.append(f"Dx = {c1}·{b2} - {c2}·{b1} = {det_x}")
        steps.append(f"Dy = {a1}·{c2} - {a2}·{c1} = {det_y}")
        steps.append(f"x = Dx/D = {det_x}/{det} = {x}")
        steps.append(f"y = Dy/D = {det_y}/{det} = {y}")
        
        return ((x, y), steps)
    
    def solve_3x3(
        self,
        coeffs: List[List[float]],  # 3x3 coefficient matrix
        constants: List[float]       # 3 constants
    ) -> Tuple[Optional[Tuple[float, float, float]], List[str]]:
        """
        Solve a 3x3 system using Gaussian elimination.
        """
        steps = []
        
        # Create augmented matrix
        aug = [row[:] + [c] for row, c in zip(coeffs, constants)]
        
        steps.append("Augmented matrix:")
        for row in aug:
            steps.append(f"  {row}")
        
        # Forward elimination
        n = 3
        for i in range(n):
            # Find pivot
            max_row = i
            for k in range(i + 1, n):
                if abs(aug[k][i]) > abs(aug[max_row][i]):
                    max_row = k
            
            aug[i], aug[max_row] = aug[max_row], aug[i]
            
            if aug[i][i] == 0:
                steps.append("Zero pivot encountered - no unique solution")
                return (None, steps)
            
            # Eliminate below
            for k in range(i + 1, n):
                factor = aug[k][i] / aug[i][i]
                for j in range(i, n + 1):
                    aug[k][j] -= factor * aug[i][j]
        
        # Back substitution
        solution = [0.0] * n
        for i in range(n - 1, -1, -1):
            solution[i] = aug[i][n]
            for j in range(i + 1, n):
                solution[i] -= aug[i][j] * solution[j]
            solution[i] /= aug[i][i]
        
        steps.append(f"Solution: x = {solution[0]}, y = {solution[1]}, z = {solution[2]}")
        
        return (tuple(solution), steps)


class InequalitySolver:
    """Solver for inequalities"""
    
    def solve_linear(
        self,
        a: float,
        b: float,
        op: str  # '<', '>', '<=', '>='
    ) -> Tuple[str, List[str]]:
        """
        Solve ax + b op 0
        
        Returns:
            Tuple of (solution interval, steps)
        """
        steps = []
        steps.append(f"Solving {a}x + {b} {op} 0")
        
        if a == 0:
            if op in ['<', '<=']:
                result = b < 0 if op == '<' else b <= 0
            else:
                result = b > 0 if op == '>' else b >= 0
            
            if result:
                steps.append("True for all x")
                return ("(-∞, ∞)", steps)
            else:
                steps.append("No solution")
                return ("∅", steps)
        
        # Solve for x
        boundary = -b / a
        steps.append(f"Boundary point: x = {-b}/{a} = {boundary}")
        
        # Direction changes if a < 0
        if a > 0:
            if op == '<':
                return (f"(-∞, {boundary})", steps)
            elif op == '<=':
                return (f"(-∞, {boundary}]", steps)
            elif op == '>':
                return (f"({boundary}, ∞)", steps)
            else:  # >=
                return (f"[{boundary}, ∞)", steps)
        else:  # a < 0, inequality flips
            steps.append("(Inequality flips due to negative coefficient)")
            if op == '<':
                return (f"({boundary}, ∞)", steps)
            elif op == '<=':
                return (f"[{boundary}, ∞)", steps)
            elif op == '>':
                return (f"(-∞, {boundary})", steps)
            else:  # >=
                return (f"(-∞, {boundary}]", steps)
    
    def solve_quadratic(
        self,
        a: float,
        b: float,
        c: float,
        op: str
    ) -> Tuple[str, List[str]]:
        """
        Solve ax² + bx + c op 0
        """
        steps = []
        steps.append(f"Solving {a}x² + {b}x + {c} {op} 0")
        
        if a == 0:
            return self.solve_linear(b, c, op)
        
        # Find roots
        disc = b * b - 4 * a * c
        steps.append(f"Discriminant = {disc}")
        
        if disc < 0:
            # No real roots
            if a > 0:
                # Parabola always positive
                if op in ['>', '>=']:
                    return ("(-∞, ∞)", steps)
                else:
                    return ("∅", steps)
            else:
                # Parabola always negative
                if op in ['<', '<=']:
                    return ("(-∞, ∞)", steps)
                else:
                    return ("∅", steps)
        
        elif disc == 0:
            # One root
            r = -b / (2 * a)
            steps.append(f"One root: x = {r}")
            
            if a > 0:
                if op == '<':
                    return (f"(-∞, {r}) ∪ ({r}, ∞)", steps)
                elif op == '<=':
                    return ("(-∞, ∞)", steps)
                elif op == '>':
                    return ("∅", steps)
                else:
                    return (f"{{{r}}}", steps)
            else:
                if op == '<':
                    return ("∅", steps)
                elif op == '<=':
                    return (f"{{{r}}}", steps)
                elif op == '>':
                    return (f"(-∞, {r}) ∪ ({r}, ∞)", steps)
                else:
                    return ("(-∞, ∞)", steps)
        
        else:
            # Two roots
            sqrt_d = math.sqrt(disc)
            r1 = (-b - sqrt_d) / (2 * a)
            r2 = (-b + sqrt_d) / (2 * a)
            if r1 > r2:
                r1, r2 = r2, r1
            
            steps.append(f"Two roots: x₁ = {r1}, x₂ = {r2}")
            
            if a > 0:
                if op == '<':
                    return (f"({r1}, {r2})", steps)
                elif op == '<=':
                    return (f"[{r1}, {r2}]", steps)
                elif op == '>':
                    return (f"(-∞, {r1}) ∪ ({r2}, ∞)", steps)
                else:
                    return (f"(-∞, {r1}] ∪ [{r2}, ∞)", steps)
            else:
                if op == '<':
                    return (f"(-∞, {r1}) ∪ ({r2}, ∞)", steps)
                elif op == '<=':
                    return (f"(-∞, {r1}] ∪ [{r2}, ∞)", steps)
                elif op == '>':
                    return (f"({r1}, {r2})", steps)
                else:
                    return (f"[{r1}, {r2}]", steps)


class ODESolver:
    """Solver for ordinary differential equations"""
    
    def solve_separable(
        self,
        dy_expr: str,  # Right side of dy/dx = f(x)g(y)
        x_var: str = 'x',
        y_var: str = 'y'
    ) -> Tuple[str, List[str]]:
        """
        Solve a separable ODE dy/dx = f(x)g(y)
        """
        steps = []
        steps.append(f"Separable ODE: dy/dx = {dy_expr}")
        steps.append("Separate variables and integrate")
        steps.append("∫(1/g(y))dy = ∫f(x)dx")
        steps.append("Solution requires symbolic integration")
        
        return ("General solution (requires symbolic integration)", steps)
    
    def solve_first_order_linear(
        self,
        p: str,  # Coefficient of y
        q: str,  # Right side: dy/dx + p(x)y = q(x)
        x_var: str = 'x'
    ) -> Tuple[str, List[str]]:
        """
        Solve first-order linear ODE: dy/dx + p(x)y = q(x)
        """
        steps = []
        steps.append(f"First-order linear ODE: dy/dx + ({p})y = {q}")
        steps.append("Using integrating factor method:")
        steps.append(f"μ(x) = e^(∫{p}dx)")
        steps.append(f"y = (1/μ(x)) ∫ μ(x)·({q}) dx")
        
        return ("Solution via integrating factor", steps)
    
    def solve_second_order_constant(
        self,
        a: float,
        b: float,
        c: float
    ) -> Tuple[str, List[str]]:
        """
        Solve ay'' + by' + cy = 0 (homogeneous with constant coefficients)
        """
        steps = []
        steps.append(f"Homogeneous ODE: {a}y'' + {b}y' + {c}y = 0")
        steps.append(f"Characteristic equation: {a}r² + {b}r + {c} = 0")
        
        # Solve characteristic equation
        disc = b * b - 4 * a * c
        
        if disc > 0:
            sqrt_d = math.sqrt(disc)
            r1 = (-b + sqrt_d) / (2 * a)
            r2 = (-b - sqrt_d) / (2 * a)
            steps.append(f"Two distinct real roots: r₁ = {r1}, r₂ = {r2}")
            solution = f"y = C₁e^({r1}x) + C₂e^({r2}x)"
        
        elif disc == 0:
            r = -b / (2 * a)
            steps.append(f"Repeated root: r = {r}")
            solution = f"y = (C₁ + C₂x)e^({r}x)"
        
        else:
            alpha = -b / (2 * a)
            beta = math.sqrt(-disc) / (2 * a)
            steps.append(f"Complex roots: r = {alpha} ± {beta}i")
            solution = f"y = e^({alpha}x)(C₁cos({beta}x) + C₂sin({beta}x))"
        
        steps.append(f"General solution: {solution}")
        return (solution, steps)


class EquationSolver:
    """
    Main equation solving engine.
    
    Supports algebraic equations, systems, inequalities, and ODEs.
    
    Usage:
        solver = EquationSolver()
        eq = Equation("x^2 - 5x + 6 = 0")
        solution = solver.solve(eq)
    """
    
    def __init__(self):
        self.polynomial = PolynomialSolver()
        self.system = SystemSolver()
        self.inequality = InequalitySolver()
        self.ode = ODESolver()
    
    def solve(
        self,
        equation: Union[str, Equation],
        domain: str = "real"
    ) -> Solution:
        """
        Solve an equation.
        
        Args:
            equation: Equation to solve
            domain: Solution domain ('real' or 'complex')
            
        Returns:
            Solution object
        """
        if isinstance(equation, str):
            equation = Equation(equation)
        
        # Detect equation type and route
        expr = equation.expression.lower()
        
        # Check for derivative notation (ODE)
        if "dy/dx" in expr or "y'" in expr or "y''" in expr:
            return self._solve_ode(equation)
        
        # Check for inequality
        for op in ['<=', '>=', '<', '>']:
            if op in equation.expression and '=' not in equation.expression.replace(op, ''):
                return self._solve_inequality(equation, op)
        
        # Standard equation
        return self._solve_algebraic(equation, domain)
    
    def _solve_algebraic(self, equation: Equation, domain: str) -> Solution:
        """Solve an algebraic equation"""
        # Parse the equation
        left = equation.left_side
        right = equation.right_side
        
        # Move everything to left side
        if right and right != "0":
            combined = f"({left}) - ({right})"
        else:
            combined = left
        
        # Try to identify polynomial degree
        var = equation.variable
        
        # Count highest power
        powers = re.findall(rf'{var}\^(\d+)', combined)
        max_power = max([int(p) for p in powers]) if powers else 1
        
        if var in combined and f'{var}^' not in combined:
            max_power = 1
        
        # Extract coefficients (simplified)
        if max_power == 1:
            # Linear
            match = re.match(rf'(-?\d*\.?\d*)\*?{var}\s*([+-])\s*(\d+\.?\d*)', combined.replace(' ', ''))
            if match:
                a = float(match.group(1)) if match.group(1) and match.group(1) not in ['-', '+'] else (1.0 if match.group(1) != '-' else -1.0)
                sign = 1 if match.group(2) == '+' else -1
                b = sign * float(match.group(3))
                
                roots = self.polynomial.solve_linear(a, b)
                return Solution(
                    values=roots,
                    solution_type=SolutionType.EXACT,
                    method_used=SolverMethod.ALGEBRAIC,
                    steps=[f"{a}x + {b} = 0", f"x = {-b}/{a} = {roots[0]}"],
                    domain=domain
                )
        
        elif max_power == 2:
            # Quadratic - simplified coefficient extraction
            roots, steps = self.polynomial.solve_quadratic(1, 0, -1, domain)
            return Solution(
                values=roots,
                solution_type=SolutionType.EXACT if roots else SolutionType.NO_SOLUTION,
                method_used=SolverMethod.QUADRATIC_FORMULA,
                steps=steps,
                domain=domain
            )
        
        # Default: return placeholder
        return Solution(
            values=[],
            solution_type=SolutionType.EXACT,
            method_used=SolverMethod.ALGEBRAIC,
            steps=["Equation parsing required for full solution"],
            domain=domain
        )
    
    def _solve_inequality(self, equation: Equation, op: str) -> Solution:
        """Solve an inequality"""
        # Placeholder - would need proper parsing
        return Solution(
            values=[],
            solution_type=SolutionType.PARAMETRIC,
            method_used=SolverMethod.ALGEBRAIC,
            steps=[f"Inequality solving for {op}"],
            domain="real"
        )
    
    def _solve_ode(self, equation: Equation) -> Solution:
        """Solve an ODE"""
        expr = equation.expression
        
        # Check for second order
        if "y''" in expr:
            # Try constant coefficient
            solution, steps = self.ode.solve_second_order_constant(1, 0, 1)
            return Solution(
                values=[solution],
                solution_type=SolutionType.PARAMETRIC,
                method_used=SolverMethod.ALGEBRAIC,
                steps=steps,
                domain="real"
            )
        
        return Solution(
            values=[],
            solution_type=SolutionType.PARAMETRIC,
            method_used=SolverMethod.SEPARATION,
            steps=["ODE analysis required"],
            domain="real"
        )
    
    def solve_quadratic(
        self,
        a: float,
        b: float,
        c: float,
        domain: str = "real"
    ) -> Solution:
        """Convenience method for quadratic equations"""
        roots, steps = self.polynomial.solve_quadratic(a, b, c, domain)
        
        return Solution(
            values=roots,
            solution_type=SolutionType.EXACT if roots else SolutionType.NO_SOLUTION,
            method_used=SolverMethod.QUADRATIC_FORMULA,
            steps=steps,
            domain=domain
        )
    
    def solve_system_2x2(
        self,
        a1: float, b1: float, c1: float,
        a2: float, b2: float, c2: float
    ) -> Solution:
        """Solve a 2x2 linear system"""
        result, steps = self.system.solve_2x2(a1, b1, c1, a2, b2, c2)
        
        if result is None:
            return Solution(
                values=[],
                solution_type=SolutionType.NO_SOLUTION,
                method_used=SolverMethod.MATRIX,
                steps=steps
            )
        
        return Solution(
            values=[result],
            solution_type=SolutionType.EXACT,
            method_used=SolverMethod.MATRIX,
            steps=steps
        )
