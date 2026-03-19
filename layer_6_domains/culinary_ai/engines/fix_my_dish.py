"""
YES_CHEF Engine - Fix My Dish
Orchestrates dish failure diagnosis and correction.
"""

from typing import List, Optional
from core.schemas.recipe import FixRecommendation
from core.schemas.canon import CuisineAnchor, Technique
from core.schemas.errors import ValidationError, ErrorCodes, FailureSeverity
from core.decision_trees.fix_savory import SavoryDishDiagnosisTree
from core.canon.enforcement import CanonEnforcementEngine


class FixMyDishEngine:
    """
    Orchestrates the dish failure diagnosis and correction flow.
    Routes through fault diagnosis, applies adjustment logic, returns prioritized fixes.
    """
    
    def __init__(self):
        """Initialize Fix My Dish engine."""
        self.savory_tree = SavoryDishDiagnosisTree()
        self.canon_engine = CanonEnforcementEngine()
    
    def diagnose_and_fix(
        self,
        symptoms: List[str],
        cuisine_anchor: CuisineAnchor,
        cooking_method: Optional[Technique] = None,
        available_ingredients: Optional[List[str]] = None,
        service_context: Optional[str] = None
    ) -> FixRecommendation:
        """
        Diagnose dish failure and provide fix recommendation.
        
        Args:
            symptoms: List of symptom strings
            cuisine_anchor: Cuisine context
            cooking_method: Optional cooking technique used
            available_ingredients: Optional list of available ingredients
            service_context: Optional context (prep, service, in_the_weeds)
        
        Returns:
            FixRecommendation with diagnosis and fixes
        
        Raises:
            ValidationError: If inputs are invalid
        """
        
        # Validate inputs
        self._validate_inputs(symptoms, cuisine_anchor)
        
        # Check for contradictory symptoms
        self._check_symptom_contradictions(symptoms)
        
        # Load canon for cuisine context
        self.canon_engine.load_canon(cuisine_anchor)
        
        # Run diagnostic tree
        recommendation = self.savory_tree.diagnose(
            symptom_set=symptoms,
            cuisine_anchor=cuisine_anchor,
            cooking_method=cooking_method,
            available_ingredients=available_ingredients
        )
        
        # Adjust recommendation based on service context
        if service_context == "in_the_weeds":
            # Simplify to most critical fix only
            recommendation.secondary_fix = None
            recommendation.primary_fix.urgency = "immediate"
        
        return recommendation
    
    def validate_proposed_fix(
        self,
        fix_action: str,
        cuisine_anchor: CuisineAnchor
    ) -> dict:
        """
        Validate a proposed fix before application.
        
        Args:
            fix_action: Proposed fix action
            cuisine_anchor: Cuisine context
        
        Returns:
            Dictionary with validation result and alternative if invalid
        """
        
        # Check against canon rules
        canon_tenets = self.canon_engine.load_canon(cuisine_anchor)
        
        # Check if fix violates fundamental rules
        violations = []
        
        # Salt-first check
        if "add_salt" in fix_action or "season" in fix_action:
            violations.append({
                "rule": "fix_hierarchy",
                "issue": "Salt should never be the first fix for balance failures",
                "severity": "hard"
            })
        
        # Cuisine-specific checks
        if cuisine_anchor == CuisineAnchor.THAI:
            if "remove_acid" in fix_action:
                violations.append({
                    "rule": "thai_acid_required",
                    "issue": "Thai cuisine requires acid, cannot be removed",
                    "severity": "hard",
                    "alternative": "Soften acid expression instead"
                })
        
        if cuisine_anchor == CuisineAnchor.ITALIAN:
            if "add_more_ingredients" in fix_action:
                violations.append({
                    "rule": "italian_simplicity",
                    "issue": "Italian cuisine prefers subtraction over addition",
                    "severity": "moderate",
                    "alternative": "Subtract before adding"
                })
        
        if violations:
            return {
                "valid": False,
                "violations": violations
            }
        
        return {
            "valid": True,
            "violations": []
        }
    
    def _validate_inputs(
        self,
        symptoms: List[str],
        cuisine_anchor: CuisineAnchor
    ) -> None:
        """Validate input parameters."""
        
        if not symptoms:
            raise ValidationError(
                error_code=ErrorCodes.MISSING_REQUIRED_FIELD,
                field_name="symptoms",
                message="Symptoms list cannot be empty",
                severity=FailureSeverity.HARD
            )
        
        valid_symptoms = [
            "flat", "too_heavy", "too_sharp", "muddy", "dry", "boring",
            "undercooked", "overcooked", "mushy", "one_note", "harsh", "unbalanced"
        ]
        
        invalid_symptoms = [s for s in symptoms if s not in valid_symptoms]
        if invalid_symptoms:
            raise ValidationError(
                error_code=ErrorCodes.INVALID_RECIPE_SCHEMA,
                field_name="symptoms",
                message=f"Invalid symptoms: {invalid_symptoms}. Valid options: {valid_symptoms}",
                severity=FailureSeverity.HARD
            )
    
    def _check_symptom_contradictions(self, symptoms: List[str]) -> None:
        """Check for mutually exclusive symptoms."""
        
        contradictions = [
            ("too_heavy", "too_light"),
            ("too_sharp", "flat"),
            ("undercooked", "overcooked"),
            ("dry", "too_wet")
        ]
        
        for sym1, sym2 in contradictions:
            if sym1 in symptoms and sym2 in symptoms:
                raise ValidationError(
                    error_code=ErrorCodes.CONTRADICTORY_SYMPTOMS,
                    message=f"Contradictory symptoms: {sym1} and {sym2}",
                    severity=FailureSeverity.HARD,
                    context={"contradictory_pair": [sym1, sym2]}
                )


# Example Usage
def example():
    """Example usage of Fix My Dish engine."""
    engine = FixMyDishEngine()
    
    # Example 1: Flat dish
    recommendation = engine.diagnose_and_fix(
        symptoms=["flat"],
        cuisine_anchor=CuisineAnchor.ITALIAN
    )
    
    print(f"Diagnosis: {recommendation.diagnosis.failure_type}")
    print(f"Fix: {recommendation.primary_fix.action_type} {recommendation.primary_fix.target}")
    print(f"Explanation: {recommendation.explanation}")
    
    # Example 2: Too heavy dish
    recommendation = engine.diagnose_and_fix(
        symptoms=["too_heavy"],
        cuisine_anchor=CuisineAnchor.FRENCH
    )
    
    print(f"\nDiagnosis: {recommendation.diagnosis.failure_type}")
    print(f"Fix: {recommendation.primary_fix.target}")
    print(f"Forbidden: {recommendation.forbidden_actions}")


if __name__ == "__main__":
    example()
