"""
Multiple Testing Correction Module
===================================

Methods for controlling error rates in multiple hypothesis tests.
"""

from typing import List, Tuple
from dataclasses import dataclass


@dataclass
class MultipleTesting:
    """
    Framework for multiple testing correction.
    
    Controls error rates when conducting multiple hypothesis tests.
    """
    n_tests: int
    alpha: float = 0.05
    
    @property
    def bonferroni_alpha(self) -> float:
        """Bonferroni-corrected alpha"""
        return self.alpha / self.n_tests
    
    @property
    def sidak_alpha(self) -> float:
        """Šidák-corrected alpha"""
        return 1 - (1 - self.alpha) ** (1 / self.n_tests)


class BonferroniCorrection:
    """
    Bonferroni correction for multiple comparisons.
    
    Controls family-wise error rate (FWER).
    Most conservative correction method.
    """
    
    @staticmethod
    def adjust_pvalues(p_values: List[float], alpha: float = 0.05) -> List[float]:
        """
        Adjust p-values using Bonferroni correction.
        
        Args:
            p_values: List of p-values
            alpha: Significance level
            
        Returns:
            Adjusted p-values
        """
        n = len(p_values)
        return [min(p * n, 1.0) for p in p_values]
    
    @staticmethod
    def reject_decisions(p_values: List[float], alpha: float = 0.05) -> List[bool]:
        """
        Make rejection decisions.
        
        Args:
            p_values: List of p-values
            alpha: Significance level
            
        Returns:
            List of rejection decisions
        """
        n = len(p_values)
        corrected_alpha = alpha / n
        return [p < corrected_alpha for p in p_values]


class FDRControl:
    """
    False Discovery Rate (FDR) control.
    
    Less conservative than FWER, controls proportion of false discoveries.
    """
    
    @staticmethod
    def compute_fdr(
        true_positives: int,
        false_positives: int
    ) -> float:
        """
        Compute false discovery rate.
        
        Args:
            true_positives: Number of true positives
            false_positives: Number of false positives
            
        Returns:
            FDR value
        """
        total_discoveries = true_positives + false_positives
        if total_discoveries == 0:
            return 0.0
        return false_positives / total_discoveries


class BenjaminiHochberg:
    """
    Benjamini-Hochberg procedure for FDR control.
    
    Controls expected proportion of false discoveries.
    Less conservative than Bonferroni.
    """
    
    @staticmethod
    def adjust_pvalues(
        p_values: List[float],
        fdr_level: float = 0.05
    ) -> Tuple[List[float], List[bool]]:
        """
        Apply Benjamini-Hochberg procedure.
        
        Args:
            p_values: List of p-values
            fdr_level: Desired FDR level (q-value)
            
        Returns:
            Adjusted p-values and rejection decisions
        """
        n = len(p_values)
        
        # Sort p-values with indices
        indexed_pvalues = sorted(enumerate(p_values), key=lambda x: x[1])
        
        # Find critical value
        critical_values = [(i + 1) / n * fdr_level for i in range(n)]
        
        # Find largest i where p[i] <= critical_value[i]
        reject = [False] * n
        adjusted = [1.0] * n
        
        for i in range(n - 1, -1, -1):
            idx, p = indexed_pvalues[i]
            if p <= critical_values[i]:
                # Reject this and all smaller p-values
                for j in range(i + 1):
                    reject[indexed_pvalues[j][0]] = True
                break
            
            # Adjust p-values
            adjusted[idx] = min(p * n / (i + 1), 1.0)
        
        return adjusted, reject


class FamilyWiseErrorRate:
    """
    Family-Wise Error Rate (FWER).
    
    Probability of making at least one Type I error
    in a family of hypothesis tests.
    """
    
    @staticmethod
    def compute(alpha: float, n_tests: int, method: str = "bonferroni") -> float:
        """
        Compute FWER.
        
        Args:
            alpha: Per-test significance level
            n_tests: Number of tests
            method: Correction method
            
        Returns:
            FWER value
        """
        if method == "bonferroni":
            # Upper bound on FWER
            return min(alpha * n_tests, 1.0)
        elif method == "sidak":
            # Exact FWER for independent tests
            return 1 - (1 - alpha) ** n_tests
        else:
            return min(alpha * n_tests, 1.0)


class PerComparisonErrorRate:
    """
    Per-Comparison Error Rate (PCER).
    
    Expected proportion of Type I errors per comparison.
    """
    
    @staticmethod
    def compute(n_rejections: int, n_tests: int) -> float:
        """
        Compute PCER.
        
        Args:
            n_rejections: Number of rejections
            n_tests: Total number of tests
            
        Returns:
            PCER value
        """
        if n_tests == 0:
            return 0.0
        return n_rejections / n_tests
