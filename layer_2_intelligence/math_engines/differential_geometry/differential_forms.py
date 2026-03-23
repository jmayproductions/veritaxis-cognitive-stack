"""
Module 187: Differential Forms
===============================

Implements exterior algebra and differential forms on manifolds.

Mathematical Foundation:
- k-forms: Alternating multilinear maps
- Wedge product: Exterior product of forms
- Exterior derivative: d operator
- Integration on manifolds
- Stokes' theorem
- Closed and exact forms

Key Components:
1. DifferentialForm: k-form representation
2. ExteriorAlgebra: Wedge product operations
3. ExteriorDerivative: d operator
4. Integration: Forms over chains
5. Cohomology: Closed/exact form analysis

Author: Veritaxis Framework
Version: 1.0.0
Date: 2025-11-02
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import Callable, List, Tuple, Dict, Optional
from dataclasses import dataclass
import math
from itertools import combinations, permutations


@dataclass
class MultiIndex:
    """Represents an ordered multi-index for differential forms."""
    indices: Tuple[int, ...]
    
    def __post_init__(self):
        """Ensure indices are sorted and unique."""
        if len(self.indices) != len(set(self.indices)):
            raise ValueError("Multi-index must have unique indices")
        # Store as sorted tuple (canonical form)
        self.indices = tuple(sorted(self.indices))
    
    def __len__(self) -> int:
        return len(self.indices)
    
    def __hash__(self) -> int:
        return hash(self.indices)
    
    def __eq__(self, other) -> bool:
        return self.indices == other.indices
    
    def signature(self, other_indices: Tuple[int, ...]) -> int:
        """
        Compute signature of permutation from canonical form.
        Returns +1 for even permutation, -1 for odd, 0 if not a permutation.
        """
        if set(other_indices) != set(self.indices):
            return 0
        
        # Count inversions to determine parity
        inversions = 0
        n = len(other_indices)
        for i in range(n):
            for j in range(i + 1, n):
                if other_indices[i] > other_indices[j]:
                    inversions += 1
        
        return 1 if inversions % 2 == 0 else -1


class DifferentialForm:
    """
    Represents a differential k-form.
    
    A k-form ω is an alternating multilinear function on k vector fields.
    Represented as: ω = Σ f_I dx^I where I = (i₁,...,i_k)
    """
    
    def __init__(self, dimension: int, degree: int):
        """
        Initialize a k-form in n dimensions.
        
        Args:
            dimension: Dimension of the manifold (n)
            degree: Degree of the form (k)
        """
        self.dimension = dimension
        self.degree = degree
        # Coefficients: multi-index -> coefficient function
        self.coefficients: Dict[MultiIndex, Callable] = {}
    
    def add_term(self, indices: Tuple[int, ...], coefficient: Callable):
        """
        Add a term to the form.
        
        Args:
            indices: Multi-index (i₁,...,i_k)
            coefficient: Function of coordinates
        """
        if len(indices) != self.degree:
            raise ValueError(f"Index length {len(indices)} != degree {self.degree}")
        
        for idx in indices:
            if idx < 0 or idx >= self.dimension:
                raise ValueError(f"Index {idx} out of range [0, {self.dimension})")
        
        mi = MultiIndex(indices)
        self.coefficients[mi] = coefficient
    
    def evaluate(self, point: Tuple[float, ...]) -> Dict[MultiIndex, float]:
        """Evaluate form coefficients at a point."""
        if len(point) != self.dimension:
            raise ValueError(f"Point dimension {len(point)} != {self.dimension}")
        
        result = {}
        for mi, coeff_fn in self.coefficients.items():
            result[mi] = coeff_fn(*point)
        
        return result
    
    def __call__(self, point: Tuple[float, ...]) -> Dict[MultiIndex, float]:
        """Shorthand for evaluate."""
        return self.evaluate(point)
    
    def __add__(self, other: 'DifferentialForm') -> 'DifferentialForm':
        """Add two forms of the same degree."""
        if self.dimension != other.dimension or self.degree != other.degree:
            raise ValueError("Forms must have same dimension and degree")
        
        result = DifferentialForm(self.dimension, self.degree)
        
        # Add all terms from self
        for mi, coeff in self.coefficients.items():
            result.coefficients[mi] = coeff
        
        # Add terms from other
        for mi, coeff_other in other.coefficients.items():
            if mi in result.coefficients:
                # Combine coefficients
                coeff_self = result.coefficients[mi]
                result.coefficients[mi] = lambda *x, c1=coeff_self, c2=coeff_other: c1(*x) + c2(*x)
            else:
                result.coefficients[mi] = coeff_other
        
        return result
    
    def __mul__(self, scalar: float) -> 'DifferentialForm':
        """Scalar multiplication."""
        result = DifferentialForm(self.dimension, self.degree)
        
        for mi, coeff in self.coefficients.items():
            result.coefficients[mi] = lambda *x, c=coeff, s=scalar: s * c(*x)
        
        return result
    
    def __rmul__(self, scalar: float) -> 'DifferentialForm':
        return self.__mul__(scalar)


class ExteriorAlgebra:
    """Implements wedge product and exterior algebra operations."""
    
    @staticmethod
    def wedge(form1: DifferentialForm, form2: DifferentialForm) -> DifferentialForm:
        """
        Compute wedge product ω₁ ∧ ω₂.
        
        For k-form ω₁ and l-form ω₂:
        (ω₁ ∧ ω₂)(v₁,...,v_{k+l}) = (k!l!/(k+l)!) Alt(ω₁ ⊗ ω₂)
        
        Simplified: ω₁ ∧ ω₂ = Σ f_I g_J dx^I ∧ dx^J
        where dx^I ∧ dx^J = dx^{i₁} ∧ ... ∧ dx^{i_k} ∧ dx^{j₁} ∧ ... ∧ dx^{j_l}
        """
        if form1.dimension != form2.dimension:
            raise ValueError("Forms must be on same manifold")
        
        n = form1.dimension
        k = form1.degree
        l = form2.degree
        
        if k + l > n:
            # Wedge product is zero (too many indices)
            return DifferentialForm(n, k + l)
        
        result = DifferentialForm(n, k + l)
        
        # Compute wedge of each pair of basis forms
        for mi1, coeff1 in form1.coefficients.items():
            for mi2, coeff2 in form2.coefficients.items():
                # Check if indices overlap
                indices1 = set(mi1.indices)
                indices2 = set(mi2.indices)
                
                if indices1 & indices2:
                    # Overlapping indices -> zero (alternating property)
                    continue
                
                # Combine indices
                combined = mi1.indices + mi2.indices
                
                # Compute sign from sorting
                sign = ExteriorAlgebra._wedge_sign(mi1.indices, mi2.indices)
                
                # Create combined coefficient
                mi_result = MultiIndex(combined)
                
                def combined_coeff(*x, c1=coeff1, c2=coeff2, s=sign):
                    return s * c1(*x) * c2(*x)
                
                if mi_result in result.coefficients:
                    # Add to existing term
                    old_coeff = result.coefficients[mi_result]
                    result.coefficients[mi_result] = lambda *x, old=old_coeff, new=combined_coeff: old(*x) + new(*x)
                else:
                    result.coefficients[mi_result] = combined_coeff
        
        return result
    
    @staticmethod
    def _wedge_sign(indices1: Tuple[int, ...], indices2: Tuple[int, ...]) -> int:
        """
        Compute sign from wedge product of basis forms.
        
        dx^{i₁} ∧ ... ∧ dx^{i_k} ∧ dx^{j₁} ∧ ... ∧ dx^{j_l}
        = sign * dx^{sorted(i₁,...,i_k,j₁,...,j_l)}
        """
        combined = indices1 + indices2
        sorted_combined = tuple(sorted(combined))
        
        # Count transpositions needed to sort
        inversions = 0
        for i in range(len(combined)):
            for j in range(i + 1, len(combined)):
                if combined[i] > combined[j]:
                    inversions += 1
        
        return 1 if inversions % 2 == 0 else -1


class ExteriorDerivative:
    """
    Implements the exterior derivative operator d.
    
    Properties:
    - d(k-form) = (k+1)-form
    - d² = 0
    - d(ω ∧ η) = dω ∧ η + (-1)^k ω ∧ dη  (Leibniz rule)
    """
    
    @staticmethod
    def derivative(form: DifferentialForm, h: float = 1e-5) -> DifferentialForm:
        """
        Compute exterior derivative dω.
        
        For ω = Σ f_I dx^I:
        dω = Σ df_I ∧ dx^I
           = Σ (Σⱼ ∂f_I/∂xⱼ dxⱼ) ∧ dx^I
        
        Uses numerical differentiation for coefficient functions.
        """
        n = form.dimension
        k = form.degree
        
        if k >= n:
            # d of n-form in n dimensions is zero
            return DifferentialForm(n, k + 1)
        
        result = DifferentialForm(n, k + 1)
        
        # For each term f_I dx^I
        for mi, coeff_fn in form.coefficients.items():
            # Compute df_I = Σⱼ ∂f_I/∂xⱼ dxⱼ
            for j in range(n):
                # Check if j already in multi-index
                if j in mi.indices:
                    # dxⱼ ∧ dx^I = 0 (alternating)
                    continue
                
                # Create new multi-index (j, i₁, i₂, ..., i_k)
                new_indices = (j,) + mi.indices
                
                # Compute sign
                sign = ExteriorDerivative._derivative_sign(j, mi.indices)
                
                # Create partial derivative function
                def partial_j(*x, cf=coeff_fn, idx=j, hh=h):
                    """∂f/∂xⱼ via central difference."""
                    x_list = list(x)
                    x_plus = x_list.copy()
                    x_minus = x_list.copy()
                    x_plus[idx] += hh
                    x_minus[idx] -= hh
                    return (cf(*x_plus) - cf(*x_minus)) / (2 * hh)
                
                # Add term with sign
                mi_result = MultiIndex(new_indices)
                
                def new_coeff(*x, pj=partial_j, s=sign):
                    return s * pj(*x)
                
                if mi_result in result.coefficients:
                    old_coeff = result.coefficients[mi_result]
                    result.coefficients[mi_result] = lambda *x, old=old_coeff, new=new_coeff: old(*x) + new(*x)
                else:
                    result.coefficients[mi_result] = new_coeff
        
        return result
    
    @staticmethod
    def _derivative_sign(j: int, indices: Tuple[int, ...]) -> int:
        """
        Compute sign for dxⱼ ∧ dx^{i₁,...,i_k}.
        
        Need to move dxⱼ to its sorted position.
        """
        new_indices = (j,) + indices
        sorted_indices = tuple(sorted(new_indices))
        
        # Count transpositions
        inversions = 0
        for i in range(len(new_indices)):
            for k in range(i + 1, len(new_indices)):
                if new_indices[i] > new_indices[k]:
                    inversions += 1
        
        return 1 if inversions % 2 == 0 else -1
    
    @staticmethod
    def is_closed(form: DifferentialForm, points: List[Tuple[float, ...]], tol: float = 1e-4) -> bool:
        """
        Check if dω = 0 (closed form).
        
        Tests at multiple points.
        """
        d_form = ExteriorDerivative.derivative(form)
        
        for point in points:
            coeffs = d_form.evaluate(point)
            for value in coeffs.values():
                if abs(value) > tol:
                    return False
        
        return True


class FormIntegration:
    """Integration of differential forms over chains."""
    
    @staticmethod
    def integrate_1form_over_curve(
        form: DifferentialForm,
        curve: Callable[[float], Tuple[float, ...]],
        t_start: float,
        t_end: float,
        n_points: int = 100
    ) -> float:
        """
        Integrate 1-form over a curve.
        
        ∫_γ ω = ∫_a^b ω(γ(t)) · γ'(t) dt
        
        For ω = Σ fᵢ dxⁱ:
        ∫_γ ω = ∫_a^b Σ fᵢ(γ(t)) · dγⁱ/dt dt
        """
        if form.degree != 1:
            raise ValueError("Form must be 1-form")
        
        h = 1e-5
        dt = (t_end - t_start) / n_points
        integral = 0.0
        
        for i in range(n_points):
            t = t_start + (i + 0.5) * dt
            
            # Evaluate curve and derivative at t
            point = curve(t)
            
            # Numerical derivative of curve
            point_plus = curve(t + h)
            point_minus = curve(t - h)
            curve_deriv = tuple((point_plus[j] - point_minus[j]) / (2 * h) 
                               for j in range(len(point)))
            
            # Evaluate form coefficients at point
            coeffs = form.evaluate(point)
            
            # Compute ω(γ(t)) · γ'(t)
            integrand = 0.0
            for mi, value in coeffs.items():
                # mi should have single index for 1-form
                idx = mi.indices[0]
                integrand += value * curve_deriv[idx]
            
            integral += integrand * dt
        
        return integral
    
    @staticmethod
    def integrate_2form_over_surface(
        form: DifferentialForm,
        surface: Callable[[float, float], Tuple[float, ...]],
        u_range: Tuple[float, float],
        v_range: Tuple[float, float],
        n_points: int = 50
    ) -> float:
        """
        Integrate 2-form over a surface.
        
        ∫_S ω = ∫∫ ω(S(u,v)) · (∂S/∂u × ∂S/∂v) du dv
        
        For ω = Σ f_{ij} dxⁱ ∧ dxⱼ in 3D.
        """
        if form.degree != 2:
            raise ValueError("Form must be 2-form")
        
        h = 1e-5
        u_start, u_end = u_range
        v_start, v_end = v_range
        du = (u_end - u_start) / n_points
        dv = (v_end - v_start) / n_points
        
        integral = 0.0
        
        for i in range(n_points):
            for j in range(n_points):
                u = u_start + (i + 0.5) * du
                v = v_start + (j + 0.5) * dv
                
                # Evaluate surface
                point = surface(u, v)
                
                # Compute partials ∂S/∂u, ∂S/∂v
                S_u_plus = surface(u + h, v)
                S_u_minus = surface(u - h, v)
                S_u = tuple((S_u_plus[k] - S_u_minus[k]) / (2 * h) 
                           for k in range(len(point)))
                
                S_v_plus = surface(u, v + h)
                S_v_minus = surface(u, v - h)
                S_v = tuple((S_v_plus[k] - S_v_minus[k]) / (2 * h) 
                           for k in range(len(point)))
                
                # Evaluate form coefficients
                coeffs = form.evaluate(point)
                
                # Compute pullback
                integrand = FormIntegration._pullback_2form(coeffs, S_u, S_v)
                
                integral += integrand * du * dv
        
        return integral
    
    @staticmethod
    def _pullback_2form(
        coeffs: Dict[MultiIndex, float],
        S_u: Tuple[float, ...],
        S_v: Tuple[float, ...]
    ) -> float:
        """
        Compute pullback of 2-form.
        
        For ω = Σ f_{ij} dxⁱ ∧ dxⱼ:
        S*ω = Σ f_{ij}(S) (∂Sⁱ/∂u ∂Sⱼ/∂v - ∂Sⁱ/∂v ∂Sⱼ/∂u) du ∧ dv
        """
        result = 0.0
        
        for mi, value in coeffs.items():
            if len(mi.indices) != 2:
                continue
            
            i, j = mi.indices
            
            # Wedge product of pulled-back 1-forms
            # dxⁱ → (∂Sⁱ/∂u)du + (∂Sⁱ/∂v)dv
            # dxⱼ → (∂Sⱼ/∂u)du + (∂Sⱼ/∂v)dv
            # dxⁱ ∧ dxⱼ → (∂Sⁱ/∂u ∂Sⱼ/∂v - ∂Sⁱ/∂v ∂Sⱼ/∂u) du ∧ dv
            
            determinant = S_u[i] * S_v[j] - S_u[j] * S_v[i]
            result += value * determinant
        
        return result


class Cohomology:
    """Analysis of closed and exact forms."""
    
    @staticmethod
    def is_exact(
        form: DifferentialForm,
        primitive_guess: Optional[DifferentialForm] = None,
        points: List[Tuple[float, ...]] = None,
        tol: float = 1e-4
    ) -> Tuple[bool, Optional[DifferentialForm]]:
        """
        Check if ω = dη for some (k-1)-form η (exact form).
        
        Returns (is_exact, primitive) where primitive is η if found.
        
        Note: This is a heuristic check. In general, determining exactness
        requires topological information about the manifold.
        """
        if form.degree == 0:
            # 0-forms are exact iff constant
            return False, None
        
        # First check: closed is necessary for exact
        if points is None:
            points = [tuple(0.5 for _ in range(form.dimension))]
        
        if not ExteriorDerivative.is_closed(form, points, tol):
            return False, None
        
        # If primitive_guess provided, verify dη = ω
        if primitive_guess is not None:
            d_primitive = ExteriorDerivative.derivative(primitive_guess)
            
            # Check if forms are equal at test points
            for point in points:
                coeffs_form = form.evaluate(point)
                coeffs_d_primitive = d_primitive.evaluate(point)
                
                # Compare coefficient dictionaries
                all_indices = set(coeffs_form.keys()) | set(coeffs_d_primitive.keys())
                
                for mi in all_indices:
                    val1 = coeffs_form.get(mi, 0.0)
                    val2 = coeffs_d_primitive.get(mi, 0.0)
                    
                    if abs(val1 - val2) > tol:
                        return False, None
            
            return True, primitive_guess
        
        # Without primitive guess, return uncertain
        # (closed but exactness requires more information)
        return None, None


# Convenience functions for creating common forms

def create_1form(dimension: int, coefficients: Dict[int, Callable]) -> DifferentialForm:
    """
    Create 1-form ω = Σ fᵢ dxⁱ.
    
    Args:
        dimension: Manifold dimension
        coefficients: Map from index i to function fᵢ
    """
    form = DifferentialForm(dimension, 1)
    
    for i, coeff in coefficients.items():
        form.add_term((i,), coeff)
    
    return form


def create_2form(dimension: int, coefficients: Dict[Tuple[int, int], Callable]) -> DifferentialForm:
    """
    Create 2-form ω = Σ f_{ij} dxⁱ ∧ dxⱼ.
    
    Args:
        dimension: Manifold dimension
        coefficients: Map from (i,j) to function f_{ij}
    """
    form = DifferentialForm(dimension, 2)
    
    for (i, j), coeff in coefficients.items():
        if i < j:  # Only need i < j due to antisymmetry
            form.add_term((i, j), coeff)
    
    return form


def dx(i: int, dimension: int) -> DifferentialForm:
    """Create basis 1-form dxⁱ."""
    form = DifferentialForm(dimension, 1)
    form.add_term((i,), lambda *x: 1.0)
    return form


# Example: Standard forms in R³

def standard_forms_R3():
    """Create standard differential forms in R³."""
    
    # 1-forms
    dx0 = dx(0, 3)  # dx
    dx1 = dx(1, 3)  # dy
    dx2 = dx(2, 3)  # dz
    
    # Example: ω = x dy + y dz
    omega_1 = create_1form(3, {
        1: lambda x, y, z: x,
        2: lambda x, y, z: y
    })
    
    # Example: η = x dy ∧ dz
    eta_2 = create_2form(3, {
        (1, 2): lambda x, y, z: x
    })
    
    return omega_1, eta_2


if __name__ == "__main__":
    print("Module 187: Differential Forms")
    print("=" * 50)
    print("\nDifferential forms implementation ready.")
    print("\nKey features:")
    print("- DifferentialForm: k-form representation")
    print("- ExteriorAlgebra: Wedge product ∧")
    print("- ExteriorDerivative: d operator")
    print("- FormIntegration: Integration over manifolds")
    print("- Cohomology: Closed/exact form analysis")
    print("\nExample usage:")
    
    # Create 1-form in R³
    omega = create_1form(3, {
        0: lambda x, y, z: y,    # y dx
        1: lambda x, y, z: x     # x dy
    })
    
    print(f"\nω = y dx + x dy")
    point = (1.0, 2.0, 0.0)
    coeffs = omega.evaluate(point)
    print(f"At (1,2,0): {[(mi.indices, val) for mi, val in coeffs.items()]}")
    
    # Compute exterior derivative
    d_omega = ExteriorDerivative.derivative(omega)
    print(f"\ndω has {len(d_omega.coefficients)} terms")
    
    print("\n✓ Module 187 operational")
