"""
YES_CHEF — MENU SCORING & COMPARISON ENGINE
Quantified Culinary Evaluation System

Turns menus into measurable systems for:
- Menu iteration
- Concept comparison
- Investor conversations
- Chef debates without ego

Scoring Philosophy:
- Multi-axis evaluation (7 dimensions)
- Balance + progression + execution
- Objective metrics, not vibes
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
import json


class ScoreCategory(Enum):
    CULINARY_INTEGRITY = "culinary_integrity"
    BALANCE_PROGRESSION = "balance_and_progression"
    MENU_COHESION = "menu_cohesion"
    EXECUTION_FEASIBILITY = "execution_feasibility"
    COST_MARGIN_LOGIC = "cost_and_margin_logic"
    DISTINCTIVENESS = "distinctiveness"
    GUEST_EXPERIENCE = "guest_experience_flow"


class DishRole(Enum):
    ANCHOR = "anchor"           # Signature, draws attention
    MARGIN = "margin_driver"    # High profit
    CROWD = "crowd_pleaser"     # Safe, repeatable
    RESET = "reset"            # Acid-forward, palate cleanser
    SIGNATURE = "signature"     # Identity dish
    SUPPORTING = "supporting"   # Fills gaps


class CuisineAnchor(Enum):
    FRENCH = "french"
    ITALIAN = "italian"
    CHINESE = "chinese"
    MEXICAN = "mexican"
    THAI = "thai"
    TURKISH = "turkish"
    GREEK = "greek"
    FUSION = "fusion"


class ServiceStyle(Enum):
    FINE_DINING = "fine_dining"
    CASUAL = "casual"
    FAST_CASUAL = "fast_casual"
    SHAREABLE = "shareable"
    TASTING = "tasting_menu"


class CostLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class TasteVector:
    """10-axis taste profile"""
    acid: int = 5           # 0-10
    sweet: int = 5
    salt: int = 5
    heat: int = 5
    umami: int = 5
    fat: int = 5
    bitter: int = 3
    aromatic: int = 5
    funk: int = 2
    texture_contrast: int = 5
    
    def intensity(self) -> float:
        """Overall intensity score"""
        return sum([self.acid, self.sweet, self.salt, self.heat, 
                   self.umami, self.fat, self.bitter, self.aromatic, 
                   self.funk, self.texture_contrast]) / 100.0


@dataclass
class DishConcept:
    """Single dish with scoring metadata"""
    name: str
    role: DishRole
    cuisine_anchor: CuisineAnchor
    taste_vector: TasteVector
    technique: str
    cost_level: CostLevel
    station: str                    # grill, sauté, cold, pastry
    prep_time_minutes: int = 30
    service_time_seconds: int = 120
    canon_compliant: bool = True
    description: Optional[str] = None


@dataclass
class MenuConcept:
    """Complete menu for evaluation"""
    name: str
    service_style: ServiceStyle
    dishes: List[DishConcept]
    avg_ticket: Optional[float] = None
    seat_count: Optional[int] = None
    cuisine_identity: Optional[str] = None


@dataclass
class ScoreDimension:
    """Single scoring dimension with details"""
    category: ScoreCategory
    score: int              # 0-max_points
    max_points: int
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    flags: List[str] = field(default_factory=list)


@dataclass
class MenuScore:
    """Complete evaluation of a menu"""
    menu_name: str
    total_score: int        # 0-100
    dimensions: Dict[ScoreCategory, ScoreDimension] = field(default_factory=dict)
    executive_summary: str = ""
    verdict: str = ""
    
    def print_report(self):
        """Boardroom-safe output"""
        print("\n" + "="*70)
        print(f"MENU EVALUATION: {self.menu_name}")
        print("="*70)
        print(f"\nTOTAL SCORE: {self.total_score}/100")
        print(f"\n{self.verdict}")
        
        print(f"\n{self.executive_summary}")
        
        print("\nDIMENSION BREAKDOWN:\n")
        for cat, dim in self.dimensions.items():
            print(f"  {cat.value.upper().replace('_', ' ')}: {dim.score}/{dim.max_points}")
            if dim.strengths:
                print(f"    ✓ {', '.join(dim.strengths)}")
            if dim.weaknesses:
                print(f"    ✗ {', '.join(dim.weaknesses)}")
            if dim.flags:
                print(f"    ⚠ {', '.join(dim.flags)}")


@dataclass
class MenuComparison:
    """Head-to-head menu comparison"""
    menu_a_name: str
    menu_b_name: str
    winner: str
    reason: List[str]
    score_a: int
    score_b: int
    menu_a_weaknesses: List[str]
    menu_b_weaknesses: List[str]
    tradeoffs: Dict[str, str]
    
    def print_comparison(self):
        """No-ego comparison output"""
        print("\n" + "="*70)
        print("MENU COMPARISON")
        print("="*70)
        
        print(f"\n{self.menu_a_name}: {self.score_a}/100")
        print(f"{self.menu_b_name}: {self.score_b}/100")
        
        print(f"\nWINNER: {self.winner}")
        print("\nREASONS:")
        for r in self.reason:
            print(f"  • {r}")
        
        if self.menu_a_weaknesses:
            print(f"\n{self.menu_a_name.upper()} WEAKNESSES:")
            for w in self.menu_a_weaknesses:
                print(f"  ✗ {w}")
        
        if self.menu_b_weaknesses:
            print(f"\n{self.menu_b_name.upper()} WEAKNESSES:")
            for w in self.menu_b_weaknesses:
                print(f"  ✗ {w}")
        
        if self.tradeoffs:
            print("\nTRADEOFFS:")
            for key, val in self.tradeoffs.items():
                print(f"  {key}: {val}")


class MenuScoringEngine:
    """
    Objective menu evaluation system
    
    Scores across 7 dimensions:
    1. Culinary Integrity (0-15)
    2. Balance & Progression (0-15)
    3. Menu Cohesion (0-15)
    4. Execution Feasibility (0-15)
    5. Cost & Margin Logic (0-15)
    6. Distinctiveness (0-15)
    7. Guest Experience Flow (0-10)
    """
    
    def score_menu(self, menu: MenuConcept) -> MenuScore:
        """
        Full menu evaluation
        Returns MenuScore with dimension breakdown
        """
        dimensions = {}
        
        # 1. Culinary Integrity (0-15)
        dimensions[ScoreCategory.CULINARY_INTEGRITY] = self._score_culinary_integrity(menu)
        
        # 2. Balance & Progression (0-15)
        dimensions[ScoreCategory.BALANCE_PROGRESSION] = self._score_balance_progression(menu)
        
        # 3. Menu Cohesion (0-15)
        dimensions[ScoreCategory.MENU_COHESION] = self._score_menu_cohesion(menu)
        
        # 4. Execution Feasibility (0-15)
        dimensions[ScoreCategory.EXECUTION_FEASIBILITY] = self._score_execution_feasibility(menu)
        
        # 5. Cost & Margin Logic (0-15)
        dimensions[ScoreCategory.COST_MARGIN_LOGIC] = self._score_cost_margin_logic(menu)
        
        # 6. Distinctiveness (0-15)
        dimensions[ScoreCategory.DISTINCTIVENESS] = self._score_distinctiveness(menu)
        
        # 7. Guest Experience Flow (0-10)
        dimensions[ScoreCategory.GUEST_EXPERIENCE] = self._score_guest_experience(menu)
        
        # Calculate total
        total = sum(d.score for d in dimensions.values())
        
        # Generate verdict
        verdict = self._generate_verdict(total)
        summary = self._generate_executive_summary(dimensions)
        
        return MenuScore(
            menu_name=menu.name,
            total_score=total,
            dimensions=dimensions,
            executive_summary=summary,
            verdict=verdict
        )
    
    def _score_culinary_integrity(self, menu: MenuConcept) -> ScoreDimension:
        """
        Checks: canon compliance, technique legitimacy, cultural coherence
        Penalties: vibes-only fusion, technique shortcuts, redundant dishes
        """
        score = 15
        strengths = []
        weaknesses = []
        flags = []
        
        # Check canon compliance
        canon_compliant_count = sum(1 for d in menu.dishes if d.canon_compliant)
        if canon_compliant_count == len(menu.dishes):
            strengths.append("All dishes canon-compliant")
        elif canon_compliant_count < len(menu.dishes) * 0.7:
            score -= 5
            weaknesses.append("Multiple canon violations")
        
        # Check technique declaration
        techniques = [d.technique for d in menu.dishes if d.technique]
        if len(techniques) == len(menu.dishes):
            strengths.append("All techniques declared")
        else:
            score -= 2
            flags.append(f"{len(menu.dishes) - len(techniques)} dishes lack technique clarity")
        
        # Check cuisine coherence
        cuisines = [d.cuisine_anchor for d in menu.dishes]
        unique_cuisines = set(cuisines)
        if len(unique_cuisines) == 1:
            strengths.append("Single cuisine anchor - clear identity")
        elif len(unique_cuisines) <= 3:
            strengths.append("Controlled fusion - intentional")
        else:
            score -= 3
            weaknesses.append("Too many cuisine anchors - identity unclear")
        
        # Check for redundant dishes (same technique + cost level)
        technique_cost_pairs = [(d.technique, d.cost_level) for d in menu.dishes]
        if len(technique_cost_pairs) != len(set(technique_cost_pairs)):
            score -= 2
            flags.append("Redundant technique/cost combinations")
        
        return ScoreDimension(
            category=ScoreCategory.CULINARY_INTEGRITY,
            score=max(0, score),
            max_points=15,
            strengths=strengths,
            weaknesses=weaknesses,
            flags=flags
        )
    
    def _score_balance_progression(self, menu: MenuConcept) -> ScoreDimension:
        """
        Checks: acid/fat/heat distribution, heavy-light sequencing, reset dishes
        Auto-fail: back-to-back heavy mains, no high-acid dish, dessert overwhelms
        """
        score = 15
        strengths = []
        weaknesses = []
        flags = []
        
        # Check for high-acid dish (reset dish)
        has_acid_reset = any(d.taste_vector.acid >= 7 and d.role == DishRole.RESET 
                            for d in menu.dishes)
        if has_acid_reset:
            strengths.append("Acid reset dish present")
        else:
            score -= 5
            weaknesses.append("No acid reset dish - menu will feel heavy")
        
        # Check fat distribution
        avg_fat = sum(d.taste_vector.fat for d in menu.dishes) / len(menu.dishes)
        if 4 <= avg_fat <= 6:
            strengths.append("Fat distribution balanced")
        elif avg_fat > 7:
            score -= 3
            weaknesses.append("Menu over-indexes on fat")
        
        # Check for progression logic (intensity should vary)
        intensities = [d.taste_vector.intensity() for d in menu.dishes]
        if max(intensities) - min(intensities) >= 0.3:
            strengths.append("Good intensity progression")
        else:
            score -= 2
            flags.append("Limited intensity range - menu may feel flat")
        
        # Check for heat balance
        high_heat_count = sum(1 for d in menu.dishes if d.taste_vector.heat >= 7)
        if high_heat_count <= len(menu.dishes) * 0.3:
            strengths.append("Heat distribution controlled")
        else:
            score -= 2
            flags.append("Too many high-heat dishes")
        
        # Check umami distribution (avoid umami fatigue)
        avg_umami = sum(d.taste_vector.umami for d in menu.dishes) / len(menu.dishes)
        if avg_umami > 7:
            score -= 2
            weaknesses.append("Umami overload - palate will fatigue")
        
        return ScoreDimension(
            category=ScoreCategory.BALANCE_PROGRESSION,
            score=max(0, score),
            max_points=15,
            strengths=strengths,
            weaknesses=weaknesses,
            flags=flags
        )
    
    def _score_menu_cohesion(self, menu: MenuConcept) -> ScoreDimension:
        """
        Checks: shared mise, repeated techniques (intentional), clear identity
        Penalties: ingredient creep, one-off dishes, conflicting cuisines
        """
        score = 15
        strengths = []
        weaknesses = []
        flags = []
        
        # Check technique repetition (good for efficiency)
        techniques = [d.technique for d in menu.dishes]
        technique_counts = {}
        for t in techniques:
            technique_counts[t] = technique_counts.get(t, 0) + 1
        
        repeated_techniques = [t for t, c in technique_counts.items() if c > 1]
        if repeated_techniques:
            strengths.append(f"Technique overlap: {', '.join(repeated_techniques[:3])}")
        else:
            score -= 2
            flags.append("No technique overlap - prep inefficiency")
        
        # Check cuisine identity
        if menu.cuisine_identity:
            strengths.append(f"Clear identity: {menu.cuisine_identity}")
        else:
            score -= 1
            flags.append("No declared cuisine identity")
        
        # Check for one-off dishes (dishes with unique technique + station)
        station_technique_pairs = [(d.station, d.technique) for d in menu.dishes]
        one_offs = [pair for pair in station_technique_pairs 
                   if station_technique_pairs.count(pair) == 1]
        if len(one_offs) > len(menu.dishes) * 0.4:
            score -= 3
            weaknesses.append(f"{len(one_offs)} one-off dishes - prep complexity high")
        
        # Check role distribution
        roles = [d.role for d in menu.dishes]
        has_anchor = DishRole.ANCHOR in roles or DishRole.SIGNATURE in roles
        has_margin = DishRole.MARGIN in roles
        has_reset = DishRole.RESET in roles
        
        if has_anchor and has_margin and has_reset:
            strengths.append("Complete role distribution")
        else:
            missing = []
            if not has_anchor: missing.append("anchor")
            if not has_margin: missing.append("margin driver")
            if not has_reset: missing.append("reset dish")
            score -= len(missing)
            flags.append(f"Missing roles: {', '.join(missing)}")
        
        return ScoreDimension(
            category=ScoreCategory.MENU_COHESION,
            score=max(0, score),
            max_points=15,
            strengths=strengths,
            weaknesses=weaknesses,
            flags=flags
        )
    
    def _score_execution_feasibility(self, menu: MenuConcept) -> ScoreDimension:
        """
        Checks: station load balance, prep overlap, service-time realism
        Menus that break service lose points immediately
        """
        score = 15
        strengths = []
        weaknesses = []
        flags = []
        
        # Station load analysis
        station_loads = {}
        for dish in menu.dishes:
            station = dish.station
            station_loads[station] = station_loads.get(station, 0) + 1
        
        # Check for station overload (>40% of menu on one station)
        max_load = max(station_loads.values())
        if max_load > len(menu.dishes) * 0.4:
            overloaded_stations = [s for s, l in station_loads.items() 
                                  if l == max_load]
            score -= 5
            weaknesses.append(f"Station overload: {', '.join(overloaded_stations)}")
        else:
            strengths.append("Station load balanced")
        
        # Check service time realism
        avg_service_time = sum(d.service_time_seconds for d in menu.dishes) / len(menu.dishes)
        if avg_service_time <= 180:  # 3 minutes
            strengths.append("Realistic pickup times")
        else:
            score -= 3
            flags.append(f"Average pickup time {int(avg_service_time)}s - service risk")
        
        # Check prep time distribution
        avg_prep = sum(d.prep_time_minutes for d in menu.dishes) / len(menu.dishes)
        if avg_prep <= 45:
            strengths.append("Manageable prep windows")
        else:
            score -= 2
            flags.append("High prep time - staffing risk")
        
        # Check for high-risk dishes (complex + slow)
        high_risk = [d for d in menu.dishes 
                    if d.prep_time_minutes > 60 and d.service_time_seconds > 180]
        if high_risk:
            score -= 3
            weaknesses.append(f"{len(high_risk)} high-risk dishes")
        
        return ScoreDimension(
            category=ScoreCategory.EXECUTION_FEASIBILITY,
            score=max(0, score),
            max_points=15,
            strengths=strengths,
            weaknesses=weaknesses,
            flags=flags
        )
    
    def _score_cost_margin_logic(self, menu: MenuConcept) -> ScoreDimension:
        """
        Checks: protein redundancy, high-cost clustering, margin anchors
        Does NOT require exact pricing - just logic
        """
        score = 15
        strengths = []
        weaknesses = []
        flags = []
        
        # Check cost level distribution
        cost_levels = [d.cost_level for d in menu.dishes]
        high_cost_count = sum(1 for c in cost_levels if c == CostLevel.HIGH)
        low_cost_count = sum(1 for c in cost_levels if c == CostLevel.LOW)
        
        # Check for margin anchors (low cost dishes)
        if low_cost_count >= 1:
            strengths.append(f"{low_cost_count} low-cost anchor(s)")
        else:
            score -= 3
            weaknesses.append("No low-cost margin anchor")
        
        # Check for high-cost clustering (too many expensive dishes)
        if high_cost_count > len(menu.dishes) * 0.4:
            score -= 4
            weaknesses.append("High-cost clustering - margin risk")
        else:
            strengths.append("Cost distribution balanced")
        
        # Check for intentional loss leaders (high cost + crowd pleaser)
        loss_leaders = [d for d in menu.dishes 
                       if d.cost_level == CostLevel.HIGH and d.role == DishRole.CROWD]
        if loss_leaders:
            flags.append(f"{len(loss_leaders)} potential loss leader(s)")
        
        # Check role-cost alignment
        margin_drivers = [d for d in menu.dishes if d.role == DishRole.MARGIN]
        if margin_drivers:
            avg_margin_cost = sum(1 for d in margin_drivers 
                                 if d.cost_level in [CostLevel.LOW, CostLevel.MEDIUM])
            if avg_margin_cost == len(margin_drivers):
                strengths.append("Margin drivers properly costed")
            else:
                score -= 2
                flags.append("Margin drivers have high input costs")
        
        return ScoreDimension(
            category=ScoreCategory.COST_MARGIN_LOGIC,
            score=max(0, score),
            max_points=15,
            strengths=strengths,
            weaknesses=weaknesses,
            flags=flags
        )
    
    def _score_distinctiveness(self, menu: MenuConcept) -> ScoreDimension:
        """
        Checks: signature logic, memory hooks, market differentiation
        Penalties: generic crowd-pleasing, trend chasing without POV
        """
        score = 15
        strengths = []
        weaknesses = []
        flags = []
        
        # Check for signature dishes
        signature_count = sum(1 for d in menu.dishes 
                            if d.role in [DishRole.SIGNATURE, DishRole.ANCHOR])
        if signature_count >= 1:
            strengths.append(f"{signature_count} signature dish(es)")
        else:
            score -= 5
            weaknesses.append("No signature dish - no memory hook")
        
        # Check crowd pleaser ratio (too many = generic)
        crowd_count = sum(1 for d in menu.dishes if d.role == DishRole.CROWD)
        if crowd_count > len(menu.dishes) * 0.5:
            score -= 4
            weaknesses.append("Over-indexed on crowd pleasers - no POV")
        else:
            strengths.append("Balanced signature vs accessible")
        
        # Check technique diversity (too simple = generic)
        unique_techniques = set(d.technique for d in menu.dishes)
        if len(unique_techniques) >= len(menu.dishes) * 0.6:
            strengths.append("Good technique diversity")
        else:
            score -= 2
            flags.append("Limited technique range")
        
        # Check cuisine identity strength
        cuisines = [d.cuisine_anchor for d in menu.dishes]
        unique_cuisines = set(cuisines)
        if len(unique_cuisines) == 1:
            strengths.append("Strong single-cuisine identity")
        elif CuisineAnchor.FUSION in unique_cuisines:
            flags.append("Fusion approach - needs clear rationale")
        
        return ScoreDimension(
            category=ScoreCategory.DISTINCTIVENESS,
            score=max(0, score),
            max_points=15,
            strengths=strengths,
            weaknesses=weaknesses,
            flags=flags
        )
    
    def _score_guest_experience(self, menu: MenuConcept) -> ScoreDimension:
        """
        Checks: cognitive load, ordering confidence, shareability logic
        This is where humans, not chefs, are considered
        """
        score = 10
        strengths = []
        weaknesses = []
        flags = []
        
        # Check menu size (cognitive load)
        dish_count = len(menu.dishes)
        if 5 <= dish_count <= 12:
            strengths.append("Optimal menu size")
        elif dish_count < 5:
            score -= 2
            flags.append("Limited choice - may frustrate guests")
        else:
            score -= 2
            flags.append("Large menu - decision fatigue risk")
        
        # Check shareability logic for shareable service
        if menu.service_style == ServiceStyle.SHAREABLE:
            shareable_count = sum(1 for d in menu.dishes 
                                 if d.taste_vector.texture_contrast >= 5)
            if shareable_count >= len(menu.dishes) * 0.6:
                strengths.append("Good shareability design")
            else:
                score -= 2
                flags.append("Shareable service but dishes lack contrast")
        
        # Check ordering confidence (clear roles)
        has_clear_anchor = any(d.role in [DishRole.ANCHOR, DishRole.SIGNATURE] 
                              for d in menu.dishes)
        has_safe_option = any(d.role == DishRole.CROWD for d in menu.dishes)
        if has_clear_anchor and has_safe_option:
            strengths.append("Clear ordering signals")
        else:
            score -= 1
            flags.append("Unclear ordering hierarchy")
        
        # Check for guest-friendly progression
        if menu.service_style == ServiceStyle.TASTING:
            # Tasting menus need clear arc
            intensities = [d.taste_vector.intensity() for d in menu.dishes]
            if intensities[0] < intensities[-1]:
                strengths.append("Good tasting progression")
            else:
                score -= 2
                flags.append("Tasting progression unclear")
        
        return ScoreDimension(
            category=ScoreCategory.GUEST_EXPERIENCE,
            score=max(0, score),
            max_points=10,
            strengths=strengths,
            weaknesses=weaknesses,
            flags=flags
        )
    
    def _generate_verdict(self, total_score: int) -> str:
        """Boardroom-safe verdict"""
        if total_score >= 85:
            return "STRONG MENU - Ready for execution"
        elif total_score >= 75:
            return "SOLID MENU - Minor refinements needed"
        elif total_score >= 65:
            return "WORKABLE MENU - Significant issues to address"
        elif total_score >= 50:
            return "WEAK MENU - Major restructuring required"
        else:
            return "FAILED MENU - Fundamental redesign needed"
    
    def _generate_executive_summary(self, 
                                   dimensions: Dict[ScoreCategory, ScoreDimension]) -> str:
        """Bullet point summary"""
        all_strengths = []
        all_weaknesses = []
        
        for dim in dimensions.values():
            all_strengths.extend(dim.strengths[:2])  # Top 2 per dimension
            all_weaknesses.extend(dim.weaknesses[:2])
        
        summary_parts = []
        if all_strengths:
            summary_parts.append("STRENGTHS: " + ", ".join(all_strengths[:3]))
        if all_weaknesses:
            summary_parts.append("CRITICAL ISSUES: " + ", ".join(all_weaknesses[:3]))
        
        return " | ".join(summary_parts) if summary_parts else "Balanced menu with no critical issues"
    
    def compare_menus(self, menu_a: MenuConcept, menu_b: MenuConcept) -> MenuComparison:
        """
        Head-to-head menu comparison
        No ego, just facts
        """
        score_a = self.score_menu(menu_a)
        score_b = self.score_menu(menu_b)
        
        # Determine winner
        if score_a.total_score > score_b.total_score:
            winner = menu_a.name
            winner_score = score_a
            loser_score = score_b
        else:
            winner = menu_b.name
            winner_score = score_b
            loser_score = score_a
        
        # Extract reasons
        reasons = []
        for cat, dim in winner_score.dimensions.items():
            other_dim = loser_score.dimensions[cat]
            if dim.score > other_dim.score:
                reasons.append(f"Stronger {cat.value.replace('_', ' ')}")
        
        # Get weaknesses
        a_weaknesses = []
        b_weaknesses = []
        for cat, dim in score_a.dimensions.items():
            a_weaknesses.extend(dim.weaknesses)
        for cat, dim in score_b.dimensions.items():
            b_weaknesses.extend(dim.weaknesses)
        
        # Identify tradeoffs
        tradeoffs = {}
        if score_a.total_score - score_b.total_score < 10:
            tradeoffs["margin"] = "Scores very close - consider operational preferences"
        
        return MenuComparison(
            menu_a_name=menu_a.name,
            menu_b_name=menu_b.name,
            winner=winner,
            reason=reasons[:3],  # Top 3 reasons
            score_a=score_a.total_score,
            score_b=score_b.total_score,
            menu_a_weaknesses=a_weaknesses[:3],
            menu_b_weaknesses=b_weaknesses[:3],
            tradeoffs=tradeoffs
        )


def demo():
    """Demo menu scoring and comparison"""
    
    # SCENARIO 1: Mediterranean Casual Menu
    print("\n" + "="*70)
    print("SCENARIO 1: Mediterranean Casual Menu")
    print("="*70)
    
    med_dishes = [
        DishConcept(
            name="Charred Octopus",
            role=DishRole.SIGNATURE,
            cuisine_anchor=CuisineAnchor.GREEK,
            taste_vector=TasteVector(acid=7, salt=6, umami=7, fat=4, bitter=3, aromatic=6),
            technique="grill + braise",
            cost_level=CostLevel.HIGH,
            station="grill",
            prep_time_minutes=90,
            service_time_seconds=180
        ),
        DishConcept(
            name="Lemon Herb Chicken",
            role=DishRole.CROWD,
            cuisine_anchor=CuisineAnchor.GREEK,
            taste_vector=TasteVector(acid=6, salt=5, umami=5, fat=5, aromatic=7),
            technique="roast",
            cost_level=CostLevel.MEDIUM,
            station="oven",
            prep_time_minutes=30,
            service_time_seconds=120
        ),
        DishConcept(
            name="Grilled Lamb Kofta",
            role=DishRole.ANCHOR,
            cuisine_anchor=CuisineAnchor.TURKISH,
            taste_vector=TasteVector(acid=4, salt=6, heat=5, umami=7, fat=7, aromatic=8),
            technique="grill",
            cost_level=CostLevel.MEDIUM,
            station="grill",
            prep_time_minutes=45,
            service_time_seconds=180
        ),
        DishConcept(
            name="Cucumber Salad",
            role=DishRole.RESET,
            cuisine_anchor=CuisineAnchor.GREEK,
            taste_vector=TasteVector(acid=8, salt=4, fat=3, aromatic=5, texture_contrast=7),
            technique="cold prep",
            cost_level=CostLevel.LOW,
            station="cold",
            prep_time_minutes=15,
            service_time_seconds=60
        ),
        DishConcept(
            name="Hummus Trio",
            role=DishRole.MARGIN,
            cuisine_anchor=CuisineAnchor.TURKISH,
            taste_vector=TasteVector(acid=5, salt=5, umami=6, fat=6, aromatic=6),
            technique="blend + garnish",
            cost_level=CostLevel.LOW,
            station="cold",
            prep_time_minutes=30,
            service_time_seconds=90
        )
    ]
    
    med_menu = MenuConcept(
        name="Fire & Herb Mediterranean",
        service_style=ServiceStyle.SHAREABLE,
        dishes=med_dishes,
        avg_ticket=32.0,
        seat_count=50,
        cuisine_identity="Greek-Turkish fusion with fire focus"
    )
    
    engine = MenuScoringEngine()
    med_score = engine.score_menu(med_menu)
    med_score.print_report()
    
    # SCENARIO 2: Thai Casual Menu (for comparison)
    print("\n\n" + "="*70)
    print("SCENARIO 2: Thai Casual Menu")
    print("="*70)
    
    thai_dishes = [
        DishConcept(
            name="Green Papaya Salad",
            role=DishRole.RESET,
            cuisine_anchor=CuisineAnchor.THAI,
            taste_vector=TasteVector(acid=9, salt=5, heat=6, sweet=4, umami=6, texture_contrast=8),
            technique="pound + dress",
            cost_level=CostLevel.LOW,
            station="cold",
            prep_time_minutes=20,
            service_time_seconds=90
        ),
        DishConcept(
            name="Pad Thai",
            role=DishRole.CROWD,
            cuisine_anchor=CuisineAnchor.THAI,
            taste_vector=TasteVector(acid=6, sweet=6, salt=6, umami=7, fat=5, aromatic=7),
            technique="wok stir-fry",
            cost_level=CostLevel.MEDIUM,
            station="wok",
            prep_time_minutes=40,
            service_time_seconds=180
        ),
        DishConcept(
            name="Massaman Curry",
            role=DishRole.ANCHOR,
            cuisine_anchor=CuisineAnchor.THAI,
            taste_vector=TasteVector(acid=5, sweet=5, salt=6, heat=5, umami=7, fat=8, aromatic=9),
            technique="braise + bloom spices",
            cost_level=CostLevel.MEDIUM,
            station="stove",
            prep_time_minutes=60,
            service_time_seconds=120
        ),
        DishConcept(
            name="Larb Gai",
            role=DishRole.SIGNATURE,
            cuisine_anchor=CuisineAnchor.THAI,
            taste_vector=TasteVector(acid=8, salt=6, heat=7, umami=8, fat=4, aromatic=9),
            technique="sauté + herb finish",
            cost_level=CostLevel.LOW,
            station="wok",
            prep_time_minutes=30,
            service_time_seconds=120
        )
    ]
    
    thai_menu = MenuConcept(
        name="Bangkok Street Kitchen",
        service_style=ServiceStyle.CASUAL,
        dishes=thai_dishes,
        avg_ticket=26.0,
        seat_count=40,
        cuisine_identity="Thai street food with acid-forward balance"
    )
    
    thai_score = engine.score_menu(thai_menu)
    thai_score.print_report()
    
    # SCENARIO 3: Menu Comparison
    print("\n\n" + "="*70)
    print("SCENARIO 3: Head-to-Head Comparison")
    print("="*70)
    
    comparison = engine.compare_menus(med_menu, thai_menu)
    comparison.print_comparison()
    
    print("\n" + "="*70)
    print("KEY FEATURES")
    print("="*70)
    print("""
✓ Multi-axis scoring (7 dimensions, 100 points total)
✓ Objective evaluation without vibes
✓ Station load analysis
✓ Balance & progression enforcement
✓ Cost logic validation
✓ Head-to-head comparison
✓ Boardroom-safe language
✓ Clear verdicts with reasoning

This is DECISION INFRASTRUCTURE, not inspiration.
""")


if __name__ == "__main__":
    demo()
