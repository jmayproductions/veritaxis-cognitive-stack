"""
YES_CHEF Recipe Analysis Engine
Validates user-submitted recipes against culinary canon and provides improvement suggestions.
"""

from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
from enum import Enum

from core.schemas.recipe import Recipe, IngredientWithAmount
from core.schemas.taste import TasteAxis, TasteVector
from core.schemas.canon import CuisineAnchor, BalanceMethod, Technique
from core.schemas.errors import CanonViolation
from core.canon.enforcement import CanonEnforcementEngine
from core.canon.tenets import get_canon_tenets, get_balance_method
from core.canon.interpretations import is_axis_required


@dataclass
class CanonValidationResult:
    """Wrapper for canon validation results"""
    is_valid: bool
    violations: List[CanonViolation]
    adjustment_notes: List[str]


class AnalysisIssue(Enum):
    """Types of issues found in recipe analysis"""
    TECHNIQUE_INVALID = "technique_invalid"
    TECHNIQUE_INAPPROPRIATE = "technique_inappropriate"
    BALANCE_MISSING = "balance_missing"
    BALANCE_DOMINATED = "balance_dominated"
    TEXTURE_FLAT = "texture_flat"
    INGREDIENT_CLUTTER = "ingredient_clutter"
    ACID_MISSING = "acid_missing"
    NO_COUNTERWEIGHT = "no_counterweight"
    CANON_VIOLATION = "canon_violation"
    PROGRESSION_BROKEN = "progression_broken"


class IssueSeverity(Enum):
    """Severity levels for analysis issues"""
    CRITICAL = "critical"  # Breaks culinary canon
    MAJOR = "major"      # Significantly impacts quality
    MINOR = "minor"      # Improvement opportunity


@dataclass
class RecipeIssue:
    """A single issue found in recipe analysis"""
    issue_type: AnalysisIssue
    severity: IssueSeverity
    description: str
    fix_suggestion: str
    canon_reference: Optional[str] = None


@dataclass
class BalanceAssessment:
    """Assessment of recipe taste balance"""
    dominant_axes: List[TasteAxis]
    missing_axes: List[TasteAxis]
    balance_method: BalanceMethod
    balance_score: int  # 0-10
    issues: List[str]
    suggestions: List[str]


@dataclass
class RecipeAnalysisResult:
    """Complete analysis result for a recipe"""
    recipe_name: str
    cuisine_anchor: CuisineAnchor
    canon_compliant: bool
    overall_score: int  # 0-100
    
    # Detailed assessments
    canon_result: CanonValidationResult
    balance_assessment: BalanceAssessment
    issues: List[RecipeIssue]
    
    # Improvement guidance
    priority_fixes: List[str]
    improvement_notes: List[str]
    
    # Scores by category
    technique_score: int  # 0-100
    balance_score: int    # 0-100
    coherence_score: int  # 0-100


class RecipeAnalyzer:
    """
    Analyzes user-submitted recipes for canon compliance, balance, and quality.
    Provides surgical improvement suggestions following fix hierarchy.
    """
    
    def __init__(self):
        self.canon_engine = CanonEnforcementEngine()
        
        # Acid sources for detection
        self.acid_ingredients = {
            'lemon', 'lime', 'vinegar', 'wine', 'citrus', 'orange',
            'tamarind', 'pomegranate', 'yogurt', 'buttermilk', 'tomato'
        }
        
        # Fat sources
        self.fat_ingredients = {
            'butter', 'oil', 'cream', 'cheese', 'fat', 'lard',
            'coconut milk', 'tahini', 'avocado'
        }
        
        # Heat sources
        self.heat_ingredients = {
            'chili', 'pepper', 'jalapeño', 'cayenne', 'paprika',
            'hot sauce', 'harissa', 'gochugaru'
        }
    
    def analyze_recipe(
        self,
        recipe: Recipe,
        cuisine_anchor: CuisineAnchor,
        target_taste_vector: Optional[TasteVector] = None
    ) -> RecipeAnalysisResult:
        """
        Perform complete recipe analysis.
        
        Args:
            recipe: Recipe to analyze
            cuisine_anchor: Primary cuisine anchor
            target_taste_vector: Optional target taste profile
            
        Returns:
            Complete analysis with issues and suggestions
        """
        issues: List[RecipeIssue] = []
        
        # 1. Canon validation (critical)
        is_valid, violations = self.canon_engine.validate_recipe(recipe, cuisine_anchor)
        
        # Wrap in result object
        adjustment_notes = [v.alternative for v in violations if v.alternative]
        canon_result = CanonValidationResult(
            is_valid=is_valid,
            violations=violations,
            adjustment_notes=adjustment_notes
        )
        
        if not canon_result.is_valid:
            for violation in canon_result.violations:
                issues.append(RecipeIssue(
                    issue_type=AnalysisIssue.CANON_VIOLATION,
                    severity=IssueSeverity.CRITICAL,
                    description=violation,
                    fix_suggestion=canon_result.adjustment_notes[0] if canon_result.adjustment_notes else "Review canon requirements",
                    canon_reference=cuisine_anchor.value
                ))
        
        # 2. Technique validation
        technique_score, technique_issues = self._analyze_technique(recipe, cuisine_anchor)
        issues.extend(technique_issues)
        
        # 3. Balance assessment
        balance_assessment = self._analyze_balance(recipe, cuisine_anchor, target_taste_vector)
        balance_score = balance_assessment.balance_score * 10  # Convert to 0-100
        
        # Convert balance issues to RecipeIssue objects
        for issue_desc in balance_assessment.issues:
            severity = IssueSeverity.MAJOR if 'missing' in issue_desc.lower() else IssueSeverity.MINOR
            issues.append(RecipeIssue(
                issue_type=AnalysisIssue.BALANCE_MISSING if 'missing' in issue_desc.lower() else AnalysisIssue.BALANCE_DOMINATED,
                severity=severity,
                description=issue_desc,
                fix_suggestion=balance_assessment.suggestions[0] if balance_assessment.suggestions else "Adjust balance"
            ))
        
        # 4. Ingredient coherence
        coherence_score, coherence_issues = self._analyze_coherence(recipe, cuisine_anchor)
        issues.extend(coherence_issues)
        
        # 5. Calculate overall score
        overall_score = self._calculate_overall_score(
            canon_result.is_valid,
            technique_score,
            balance_score,
            coherence_score,
            len(issues)
        )
        
        # 6. Generate priority fixes (follow fix hierarchy)
        priority_fixes = self._generate_priority_fixes(issues, balance_assessment)
        
        # 7. Generate improvement notes
        improvement_notes = self._generate_improvement_notes(
            recipe, cuisine_anchor, canon_result, balance_assessment
        )
        
        return RecipeAnalysisResult(
            recipe_name=recipe.name,
            cuisine_anchor=cuisine_anchor,
            canon_compliant=canon_result.is_valid,
            overall_score=overall_score,
            canon_result=canon_result,
            balance_assessment=balance_assessment,
            issues=issues,
            priority_fixes=priority_fixes,
            improvement_notes=improvement_notes,
            technique_score=technique_score,
            balance_score=balance_score,
            coherence_score=coherence_score
        )
    
    def _analyze_technique(
        self,
        recipe: Recipe,
        cuisine_anchor: CuisineAnchor
    ) -> Tuple[int, List[RecipeIssue]]:
        """Validate technique appropriateness and execution"""
        issues: List[RecipeIssue] = []
        score = 100
        
        # Check if techniques are defined
        if not recipe.technique:
            issues.append(RecipeIssue(
                issue_type=AnalysisIssue.TECHNIQUE_INVALID,
                severity=IssueSeverity.MAJOR,
                description="No cooking technique specified",
                fix_suggestion="Define primary cooking technique"
            ))
            score -= 30
        
        # Validate technique against cuisine canon (skip for now - would need technique database)
        # This is a minor issue and doesn't break the recipe
        pass
        
        return score, issues
    
    def _analyze_balance(
        self,
        recipe: Recipe,
        cuisine_anchor: CuisineAnchor,
        target_taste_vector: Optional[TasteVector]
    ) -> BalanceAssessment:
        """Analyze taste balance and identify issues"""
        issues: List[str] = []
        suggestions: List[str] = []
        
        # Detect present taste elements from ingredients
        detected_axes = self._detect_taste_axes(recipe)
        
        # Check for missing required axes
        missing_required = []
        for axis in TasteAxis:
            if is_axis_required(cuisine_anchor, axis) and axis not in detected_axes:
                missing_required.append(axis)
                issues.append(f"Missing required {axis.value} for {cuisine_anchor.value} cuisine")
        
        # Check for dominant axes (no counterweight)
        dominant_axes = []
        if TasteAxis.FAT in detected_axes and TasteAxis.ACID not in detected_axes:
            dominant_axes.append(TasteAxis.FAT)
            issues.append("Fat dominance without acid counterweight")
            suggestions.append("Add acid (lemon, vinegar, or citrus) to cut richness")
        
        if TasteAxis.SWEET in detected_axes and TasteAxis.ACID not in detected_axes:
            dominant_axes.append(TasteAxis.SWEET)
            issues.append("Sweetness without acid balance")
            suggestions.append("Add acid to prevent cloying finish")
        
        # Calculate balance score
        balance_score = 10
        balance_score -= len(missing_required) * 2
        balance_score -= len(dominant_axes) * 1.5
        balance_score = max(0, min(10, balance_score))
        
        # Get balance method for cuisine
        balance_method = get_balance_method(cuisine_anchor)
        
        return BalanceAssessment(
            dominant_axes=dominant_axes,
            missing_axes=missing_required,
            balance_method=balance_method,
            balance_score=int(balance_score),
            issues=issues,
            suggestions=suggestions
        )
    
    def _detect_taste_axes(self, recipe: Recipe) -> List[TasteAxis]:
        """Detect present taste axes from ingredient list"""
        detected = set()
        
        for ingredient_amount in recipe.ingredients:
            ingredient_name = self._get_ingredient_name(ingredient_amount).lower()
            
            # Check for acid
            if any(acid in ingredient_name for acid in self.acid_ingredients):
                detected.add(TasteAxis.ACID)
            
            # Check for fat
            if any(fat in ingredient_name for fat in self.fat_ingredients):
                detected.add(TasteAxis.FAT)
            
            # Check for heat
            if any(heat in ingredient_name for heat in self.heat_ingredients):
                detected.add(TasteAxis.HEAT)
            
            # Common patterns
            if 'sugar' in ingredient_name or 'honey' in ingredient_name:
                detected.add(TasteAxis.SWEET)
            if 'salt' in ingredient_name or 'soy' in ingredient_name:
                detected.add(TasteAxis.SALT)
            if 'fish sauce' in ingredient_name or 'parmesan' in ingredient_name or 'mushroom' in ingredient_name:
                detected.add(TasteAxis.UMAMI)
        
        return list(detected)
    
    def _get_ingredient_name(self, ingredient_amount: IngredientWithAmount) -> str:
        """Extract ingredient name from IngredientWithAmount"""
        if isinstance(ingredient_amount.ingredient, str):
            return ingredient_amount.ingredient
        return ingredient_amount.ingredient.name
    
    def _analyze_coherence(
        self,
        recipe: Recipe,
        cuisine_anchor: CuisineAnchor
    ) -> Tuple[int, List[RecipeIssue]]:
        """Analyze ingredient coherence and clutter"""
        issues: List[RecipeIssue] = []
        score = 100
        
        ingredient_count = len(recipe.ingredients)
        
        # Italian/Greek rule: >6 ingredients requires justification
        if cuisine_anchor in [CuisineAnchor.ITALIAN, CuisineAnchor.GREEK]:
            if ingredient_count > 6:
                issues.append(RecipeIssue(
                    issue_type=AnalysisIssue.INGREDIENT_CLUTTER,
                    severity=IssueSeverity.MINOR,
                    description=f"{ingredient_count} ingredients violates {cuisine_anchor.value} minimalism principle",
                    fix_suggestion="Reduce to 6 or fewer core ingredients",
                    canon_reference=cuisine_anchor.value
                ))
                score -= 15
        
        # General clutter check (>12 ingredients)
        if ingredient_count > 12:
            issues.append(RecipeIssue(
                issue_type=AnalysisIssue.INGREDIENT_CLUTTER,
                severity=IssueSeverity.MAJOR,
                description=f"{ingredient_count} ingredients suggests lack of focus",
                fix_suggestion="Consolidate to core flavors, remove redundant ingredients"
            ))
            score -= 25
        
        return score, issues
    
    def _calculate_overall_score(
        self,
        canon_valid: bool,
        technique_score: int,
        balance_score: int,
        coherence_score: int,
        issue_count: int
    ) -> int:
        """Calculate overall recipe score (0-100)"""
        if not canon_valid:
            # Canon violations cap score at 60
            base_score = 60
        else:
            base_score = 100
        
        # Weight the sub-scores
        weighted = (
            technique_score * 0.3 +
            balance_score * 0.4 +
            coherence_score * 0.3
        )
        
        # Apply penalties for issues
        penalty = min(issue_count * 5, 30)
        
        final_score = int(min(base_score, weighted - penalty))
        return max(0, final_score)
    
    def _generate_priority_fixes(
        self,
        issues: List[RecipeIssue],
        balance_assessment: BalanceAssessment
    ) -> List[str]:
        """Generate priority-ordered fix list following hierarchy"""
        fixes = []
        
        # 1. Technique fixes first (highest priority)
        technique_issues = [i for i in issues if i.issue_type in [
            AnalysisIssue.TECHNIQUE_INVALID,
            AnalysisIssue.TECHNIQUE_INAPPROPRIATE
        ]]
        for issue in technique_issues:
            if issue.severity == IssueSeverity.CRITICAL:
                fixes.append(f"CRITICAL: {issue.fix_suggestion}")
        
        # 2. Balance fixes second
        for suggestion in balance_assessment.suggestions[:2]:  # Top 2 balance fixes
            fixes.append(f"Balance: {suggestion}")
        
        # 3. Canon violations
        canon_issues = [i for i in issues if i.issue_type == AnalysisIssue.CANON_VIOLATION]
        for issue in canon_issues[:2]:
            fixes.append(f"Canon: {issue.fix_suggestion}")
        
        # 4. Other major issues
        other_major = [i for i in issues if i.severity == IssueSeverity.MAJOR and i not in technique_issues + canon_issues]
        for issue in other_major[:2]:
            fixes.append(issue.fix_suggestion)
        
        return fixes[:5]  # Top 5 priority fixes
    
    def _generate_improvement_notes(
        self,
        recipe: Recipe,
        cuisine_anchor: CuisineAnchor,
        canon_result: CanonValidationResult,
        balance_assessment: BalanceAssessment
    ) -> List[str]:
        """Generate educational improvement notes"""
        notes = []
        
        # Add canon guidance
        if canon_result.adjustment_notes:
            notes.extend(canon_result.adjustment_notes[:2])
        
        # Add balance guidance
        if balance_assessment.dominant_axes:
            for axis in balance_assessment.dominant_axes:
                notes.append(f"{axis.value.capitalize()} dominance detected - counterweight needed")
        
        # Add cuisine-specific wisdom
        balance_method = get_balance_method(cuisine_anchor)
        if balance_method == BalanceMethod.SEQUENTIAL:
            notes.append(f"{cuisine_anchor.value.capitalize()} technique: Build flavors in stages")
        elif balance_method == BalanceMethod.SIMULTANEOUS:
            notes.append(f"{cuisine_anchor.value.capitalize()} technique: All tastes present at once")
        
        return notes[:5]  # Top 5 notes
