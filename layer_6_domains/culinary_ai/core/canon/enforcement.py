"""
YES_CHEF Canon Enforcement - Validation Engine
Core logic for enforcing culinary canon rules.
"""

from typing import List, Optional, Tuple
from core.schemas.canon import (
    CuisineAnchor,
    CuisineTenet,
    BalanceMethod,
    ConflictSeverity,
    ResolutionAction,
    ConflictResolution
)
from core.schemas.recipe import Recipe
from core.schemas.errors import CanonViolation, FailureSeverity
from core.schemas.taste import TasteVector, TasteAxis
from core.canon.tenets import get_canon_tenets, get_balance_method
from core.canon.interpretations import get_taste_interpretation, is_axis_required


class CanonEnforcementEngine:
    """
    Primary constraint layer for validating recipes and dishes against culinary canon.
    All generation and modification operations must pass through this engine.
    """
    
    def __init__(self):
        """Initialize canon enforcement engine."""
        self.loaded_cuisines = {}
    
    def load_canon(self, cuisine: CuisineAnchor) -> List[CuisineTenet]:
        """Load and cache canon tenets for a cuisine."""
        if cuisine not in self.loaded_cuisines:
            self.loaded_cuisines[cuisine] = get_canon_tenets(cuisine)
        return self.loaded_cuisines[cuisine]
    
    def validate_recipe(
        self,
        recipe: Recipe,
        fusion_secondary: Optional[CuisineAnchor] = None
    ) -> Tuple[bool, List[CanonViolation]]:
        """
        Validate a recipe against its cuisine's canon.
        
        Returns:
            (is_valid, list_of_violations)
        """
        violations = []
        
        # Load canon for primary cuisine
        tenets = self.load_canon(recipe.cuisine_anchor)
        
        # Check balance method matches cuisine
        expected_balance = get_balance_method(recipe.cuisine_anchor)
        if recipe.balance_method != expected_balance:
            violations.append(CanonViolation(
                cuisine=recipe.cuisine_anchor.value,
                tenet_id="balance_method",
                violation_type="balance_method_mismatch",
                description=f"Recipe uses {recipe.balance_method.value} but {recipe.cuisine_anchor.value} requires {expected_balance.value}",
                severity=FailureSeverity.HARD,
                alternative=f"Use {expected_balance.value} balance method",
                explanation=f"{recipe.cuisine_anchor.value} cuisine structurally requires {expected_balance.value} balance"
            ))
        
        # Validate against each hard tenet
        for tenet in tenets:
            if tenet.enforcement_level == "hard":
                violation = self._check_tenet_compliance(recipe, tenet)
                if violation:
                    violations.append(violation)
        
        # Check ingredient count for Italian cuisine
        if recipe.cuisine_anchor == CuisineAnchor.ITALIAN:
            if len(recipe.ingredients) > 6:
                violations.append(CanonViolation(
                    cuisine="italian",
                    tenet_id="italian_ingredient_truth",
                    violation_type="ingredient_creep",
                    description=f"Recipe has {len(recipe.ingredients)} ingredients, Italian canon recommends max 6",
                    severity=FailureSeverity.SOFT,
                    alternative="Reduce ingredient count or provide justification",
                    explanation="Italian cuisine values ingredient clarity over complexity"
                ))
        
        # Check required taste axes
        missing_axes = self._check_required_axes(recipe)
        if missing_axes:
            for axis in missing_axes:
                violations.append(CanonViolation(
                    cuisine=recipe.cuisine_anchor.value,
                    tenet_id="required_taste_axis",
                    violation_type="missing_required_axis",
                    description=f"Recipe missing required taste axis: {axis.value}",
                    severity=FailureSeverity.HARD,
                    alternative=f"Add {axis.value} expression",
                    explanation=f"{recipe.cuisine_anchor.value} cuisine requires {axis.value}"
                ))
        
        # Check fusion logic if secondary cuisine provided
        if fusion_secondary:
            fusion_check = self._validate_fusion(recipe.cuisine_anchor, fusion_secondary)
            if fusion_check:
                violations.append(fusion_check)
        
        is_valid = all(v.severity != FailureSeverity.HARD for v in violations)
        return is_valid, violations
    
    def _check_tenet_compliance(
        self,
        recipe: Recipe,
        tenet: CuisineTenet
    ) -> Optional[CanonViolation]:
        """Check if recipe complies with a specific tenet."""
        
        # French: sauce/binding required for composed dishes
        if tenet.tenet_id == "french_structural_base":
            # Check if recipe has sauce-related steps
            has_sauce = any(
                "sauce" in step.instruction.lower() or
                "reduction" in step.instruction.lower() or
                "beurre" in step.instruction.lower()
                for step in recipe.steps
            )
            if not has_sauce and len(recipe.ingredients) > 3:
                return CanonViolation(
                    cuisine="french",
                    tenet_id=tenet.tenet_id,
                    violation_type="missing_structural_element",
                    description="French composed dish requires sauce or binding element",
                    severity=FailureSeverity.HARD,
                    alternative="Add sauce or binding element",
                    explanation=tenet.description
                )
        
        # Thai: all primary tastes must be present
        if tenet.tenet_id == "thai_simultaneous_balance":
            required_axes = [TasteAxis.SWEET, TasteAxis.ACID, TasteAxis.SALT, TasteAxis.HEAT]
            for axis in required_axes:
                axis_value = recipe.target_taste_vector.get_axis_value(axis)
                if axis_value is None or axis_value.preference_score < 3:
                    return CanonViolation(
                        cuisine="thai",
                        tenet_id=tenet.tenet_id,
                        violation_type="missing_simultaneous_balance",
                        description=f"Thai dish missing required {axis.value} component",
                        severity=FailureSeverity.HARD,
                        alternative=f"Add {axis.value} expression",
                        explanation="Thai cuisine requires sweet, sour, salty, spicy all present"
                    )
        
        # Mexican: layered process cannot be skipped
        if tenet.tenet_id == "mexican_layered_process":
            # Check for process indicators in steps
            process_indicators = ["toast", "char", "blend", "simmer", "reduce"]
            process_count = sum(
                1 for step in recipe.steps
                if any(indicator in step.instruction.lower() for indicator in process_indicators)
            )
            if process_count < 2:
                return CanonViolation(
                    cuisine="mexican",
                    tenet_id=tenet.tenet_id,
                    violation_type="skipped_process",
                    description="Mexican dish appears to skip layered cooking process",
                    severity=FailureSeverity.HARD,
                    alternative="Add process steps: toast → blend → cook",
                    explanation="Mexican depth comes from layered process, not shortcuts"
                )
        
        return None
    
    def _check_required_axes(self, recipe: Recipe) -> List[TasteAxis]:
        """Check for missing required taste axes."""
        missing = []
        
        for axis in TasteAxis:
            if is_axis_required(recipe.cuisine_anchor, axis):
                axis_value = recipe.target_taste_vector.get_axis_value(axis)
                if axis_value is None or axis_value.preference_score < 2:
                    missing.append(axis)
        
        return missing
    
    def _validate_fusion(
        self,
        primary: CuisineAnchor,
        secondary: CuisineAnchor
    ) -> Optional[CanonViolation]:
        """Validate fusion logic."""
        # Fusion requires explicit primary anchor
        if primary == secondary:
            return CanonViolation(
                cuisine=primary.value,
                tenet_id="fusion_logic",
                violation_type="fusion_without_distinct_anchor",
                description="Fusion requires distinct primary and secondary cuisines",
                severity=FailureSeverity.HARD,
                alternative="Declare single cuisine or provide distinct secondary",
                explanation="Fusion must have clear primary anchor"
            )
        
        return None
    
    def resolve_preference_conflict(
        self,
        recipe: Recipe,
        user_preference: TasteVector,
        violated_tenet: CuisineTenet
    ) -> ConflictResolution:
        """
        Resolve conflict between user preference and canon.
        
        Hierarchy: culinary_canon > technique_integrity > balance_method > taste_preference
        """
        
        # Determine severity based on enforcement level
        if violated_tenet.enforcement_level == "hard":
            severity = ConflictSeverity.HARD
            action = ResolutionAction.REJECT_AND_REFRAME
            explanation = (
                f"Cannot proceed: {violated_tenet.description}. "
                f"This is a foundational rule for {recipe.cuisine_anchor.value} cuisine. "
                f"Violating it would produce food that is not authentically {recipe.cuisine_anchor.value}."
            )
            alternative = {
                "suggestion": "Choose a different cuisine or respect this tenet",
                "examples": violated_tenet.examples
            }
            
        elif violated_tenet.enforcement_level == "moderate":
            severity = ConflictSeverity.MODERATE
            action = ResolutionAction.REDIRECT_WITH_EXPLANATION
            explanation = (
                f"Your preference conflicts with {recipe.cuisine_anchor.value} canon: {violated_tenet.description}. "
                f"We can adjust, but the result may not align with traditional expectations."
            )
            alternative = {
                "suggestion": "Soften expression rather than remove",
                "examples": violated_tenet.examples
            }
            
        else:  # soft
            severity = ConflictSeverity.SOFT
            action = ResolutionAction.ALLOW_WITH_GUIDANCE
            explanation = (
                f"Note: {violated_tenet.description}. "
                f"Your preference is acceptable but strays from traditional {recipe.cuisine_anchor.value} approach."
            )
            alternative = {
                "suggestion": "Proceed with awareness",
                "examples": violated_tenet.examples
            }
        
        return ConflictResolution(
            conflict_severity=severity,
            resolution_action=action,
            explanation=explanation,
            alternative_path=alternative
        )
