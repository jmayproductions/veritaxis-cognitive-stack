"""
YES_CHEF Engine - Menu Scoring
Quantifies menu quality across 7 dimensions.
"""

from typing import List, Dict
from core.schemas.menu import Menu, MenuScore, MenuItem
from core.schemas.taste import TasteAxis
from core.schemas.canon import CuisineAnchor
from core.canon.tenets import get_canon_tenets


class MenuScoringEngine:
    """
    Scores menus across 7 dimensions:
    1. Culinary Integrity (0-15)
    2. Balance & Progression (0-15)
    3. Menu Cohesion (0-15)
    4. Execution Feasibility (0-15)
    5. Cost & Margin Logic (0-10)
    6. Distinctiveness (0-15)
    7. Guest Experience (0-15)
    """
    
    def score_menu(self, menu: Menu) -> MenuScore:
        """
        Score a complete menu.
        
        Args:
            menu: Menu to score
        
        Returns:
            Complete MenuScore with breakdown
        """
        
        # Calculate each dimension
        culinary_integrity = self._score_culinary_integrity(menu)
        balance_progression = self._score_balance_progression(menu)
        menu_cohesion = self._score_menu_cohesion(menu)
        execution_feasibility = self._score_execution_feasibility(menu)
        cost_margin = self._score_cost_margin(menu)
        distinctiveness = self._score_distinctiveness(menu)
        guest_experience = self._score_guest_experience(menu)
        
        # Calculate overall score
        overall = (
            culinary_integrity +
            balance_progression +
            menu_cohesion +
            execution_feasibility +
            cost_margin +
            distinctiveness +
            guest_experience
        )
        
        # Identify strengths and weaknesses
        scores_dict = {
            "culinary_integrity": culinary_integrity,
            "balance_progression": balance_progression,
            "menu_cohesion": menu_cohesion,
            "execution_feasibility": execution_feasibility,
            "cost_margin": cost_margin,
            "distinctiveness": distinctiveness,
            "guest_experience": guest_experience
        }
        
        strengths = [k for k, v in scores_dict.items() if v >= 12]
        weaknesses = [k for k, v in scores_dict.items() if v < 8]
        
        critical_issues = []
        if culinary_integrity < 10:
            critical_issues.append("canon_violations")
        if execution_feasibility < 8:
            critical_issues.append("execution_risk")
        if balance_progression < 8:
            critical_issues.append("balance_issues")
        
        return MenuScore(
            overall_score=overall,
            culinary_integrity=culinary_integrity,
            balance_progression=balance_progression,
            menu_cohesion=menu_cohesion,
            execution_feasibility=execution_feasibility,
            cost_margin_logic=cost_margin,
            distinctiveness=distinctiveness,
            guest_experience=guest_experience,
            strengths=strengths,
            weaknesses=weaknesses,
            critical_issues=critical_issues
        )
    
    def _score_culinary_integrity(self, menu: Menu) -> int:
        """Score culinary integrity (0-15)."""
        score = 15
        
        # Check canon compliance
        if not menu.canon_validated:
            score -= 5
        
        # Check technique legitimacy
        techniques = [item.recipe.technique for item in menu.items]
        if len(set(techniques)) < len(menu.items) / 2:
            score -= 2  # Too much technique repetition
        
        # Check cuisine coherence
        if len(menu.cuisine_anchors) > 2:
            score -= 3  # Too many cuisines
        
        return max(0, score)
    
    def _score_balance_progression(self, menu: Menu) -> int:
        """Score balance and progression (0-15)."""
        score = 15
        
        # Check taste axis distribution
        axis_coverage = self._analyze_axis_coverage(menu)
        missing_count = len(axis_coverage["missing"])
        score -= missing_count * 2
        
        # Check for progression logic
        if not menu.skeleton.reset_positions:
            score -= 3
        
        # Check for back-to-back heavy dishes
        heavy_count = 0
        for i in range(len(menu.items) - 1):
            current = menu.items[i].recipe.target_taste_vector.get_axis_value(TasteAxis.FAT)
            next_item = menu.items[i + 1].recipe.target_taste_vector.get_axis_value(TasteAxis.FAT)
            
            if current and next_item:
                if current.preference_score > 7 and next_item.preference_score > 7:
                    heavy_count += 1
        
        if heavy_count > 0:
            score -= heavy_count * 2
        
        return max(0, score)
    
    def _score_menu_cohesion(self, menu: Menu) -> int:
        """Score menu cohesion (0-15)."""
        score = 15
        
        # Check cuisine consistency
        cuisines = set()
        for item in menu.items:
            cuisines.add(item.recipe.cuisine_anchor)
        
        if len(cuisines) > 2:
            score -= 4
        
        # Check ingredient overlap
        all_ingredients = []
        for item in menu.items:
            all_ingredients.extend([ing.ingredient.name for ing in item.recipe.ingredients])
        
        unique_count = len(set(all_ingredients))
        total_count = len(all_ingredients)
        overlap_ratio = 1 - (unique_count / total_count) if total_count > 0 else 0
        
        if overlap_ratio < 0.3:
            score -= 3  # Not enough shared prep
        
        return max(0, score)
    
    def _score_execution_feasibility(self, menu: Menu) -> int:
        """Score execution feasibility (0-15)."""
        score = 15
        
        if menu.execution_score is not None:
            # Use pre-computed score if available
            normalized = (menu.execution_score / 100) * 15
            return int(normalized)
        
        # Simple heuristic based on item count and complexity
        if len(menu.items) > 12:
            score -= 3
        
        # Check for high-complexity techniques
        high_complexity = ["sous_vide", "molecular", "laminate"]
        complexity_count = sum(
            1 for item in menu.items
            if item.recipe.technique.value in high_complexity
        )
        score -= complexity_count * 2
        
        return max(0, score)
    
    def _score_cost_margin(self, menu: Menu) -> int:
        """Score cost and margin logic (0-10)."""
        score = 10
        
        # Check for margin anchor items
        margin_items = [item for item in menu.items if item.role == "margin_anchor"]
        if len(margin_items) < 1:
            score -= 3
        
        # Check cost tier distribution
        cost_tiers = [item.cost_tier for item in menu.items]
        if cost_tiers.count("high") > len(menu.items) / 2:
            score -= 2  # Too many expensive items
        
        if cost_tiers.count("low") == 0:
            score -= 1  # No accessible options
        
        return max(0, score)
    
    def _score_distinctiveness(self, menu: Menu) -> int:
        """Score distinctiveness (0-15)."""
        score = 15
        
        # Check for signature/hero items
        hero_items = [item for item in menu.items if item.role in ["hero", "anchor"]]
        if len(hero_items) < 1:
            score -= 5
        
        # Check technique variety
        techniques = [item.recipe.technique for item in menu.items]
        technique_variety = len(set(techniques)) / len(techniques) if techniques else 0
        
        if technique_variety < 0.5:
            score -= 4  # Not enough variety
        
        return max(0, score)
    
    def _score_guest_experience(self, menu: Menu) -> int:
        """Score guest experience (0-15)."""
        score = 15
        
        # Check for reset/palate cleanser
        reset_items = [item for item in menu.items if item.role == "reset"]
        if not reset_items:
            score -= 3
        
        # Check for vegetarian options
        veg_items = [item for item in menu.items if item.role == "veg_option"]
        if not veg_items and len(menu.items) > 6:
            score -= 2
        
        # Check menu length appropriateness
        if menu.operating_mode == "ghost_kitchen":
            if len(menu.items) > 5:
                score -= 4  # Too many items for ghost kitchen
        
        return max(0, score)
    
    def _analyze_axis_coverage(self, menu: Menu) -> Dict:
        """Analyze taste axis coverage across menu."""
        axis_counts = {axis: 0 for axis in TasteAxis}
        
        for item in menu.items:
            for axis_val in item.recipe.target_taste_vector.axes:
                if axis_val.preference_score >= 5:
                    axis_counts[axis_val.axis] += 1
        
        missing = [axis for axis, count in axis_counts.items() if count == 0]
        over_indexed = [axis for axis, count in axis_counts.items() if count > len(menu.items) / 2]
        
        return {
            "axis_counts": axis_counts,
            "missing": missing,
            "over_indexed": over_indexed
        }
