"""
YES_CHEF — INVESTOR & PITCH DECK GENERATOR
Concept → Capital-Ready Story

Converts food concepts into defensible investor narratives:
- Menu → Pitch deck structure
- Concept → Investment thesis
- Dish → Fundable story

Philosophy: If the food logic is sound, the story writes itself.
Output: Boardroom-safe language, no hype, operator credibility.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import List, Dict, Optional
import sys
import os

# Import menu scoring for validation
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    from menu_scoring_engine import MenuConcept, MenuScoringEngine, DishConcept
    SCORING_AVAILABLE = True
except ImportError:
    SCORING_AVAILABLE = False
    MenuConcept = None
    DishConcept = None


class TargetAudience(Enum):
    SEED = "seed"                       # Early-stage investors
    ANGEL = "angel"                     # Angel investors
    STRATEGIC = "strategic_partner"     # Strategic partners
    LANDLORD = "landlord"               # Landlord pitch
    BANK = "bank"                       # Bank loan


class ScalePath(Enum):
    MULTI_UNIT = "multi_unit"
    GHOST_KITCHEN = "ghost_kitchen"
    LICENSING = "licensing"
    BRAND_EXTENSION = "brand_extension"
    NONE = "single_location_only"


@dataclass
class ConceptInputs:
    """Lightweight inputs for pitch generation"""
    concept_name: str
    cuisine_anchor: str
    service_style: str
    seat_count: Optional[int] = 40
    avg_ticket: Optional[float] = 28.0
    city: Optional[str] = None
    target_audience: TargetAudience = TargetAudience.SEED
    menu: Optional[MenuConcept] = None
    concept_thesis: Optional[str] = None


@dataclass
class PitchSlide:
    """Single slide in pitch deck"""
    title: str
    content: List[str]
    speaker_notes: Optional[str] = None


@dataclass
class PitchDeck:
    """Complete investor pitch deck"""
    concept_name: str
    slides: List[PitchSlide] = field(default_factory=list)
    one_pager: Optional[str] = None
    validation_passed: bool = True
    validation_issues: List[str] = field(default_factory=list)
    
    def print_deck(self, include_speaker_notes: bool = False):
        """Print full deck with optional speaker notes"""
        print("\n" + "="*70)
        print(f"INVESTOR PITCH DECK: {self.concept_name}")
        print("="*70)
        
        if not self.validation_passed:
            print("\n⚠ VALIDATION ISSUES:")
            for issue in self.validation_issues:
                print(f"  ✗ {issue}")
            print("\nDeck generated with caution flags.\n")
        
        for i, slide in enumerate(self.slides, 1):
            print(f"\n{'='*70}")
            print(f"SLIDE {i}: {slide.title.upper()}")
            print("="*70)
            for line in slide.content:
                print(f"  {line}")
            
            if include_speaker_notes and slide.speaker_notes:
                print(f"\n  SPEAKER NOTES:")
                print(f"  {slide.speaker_notes}")
        
        print("\n" + "="*70)
    
    def print_one_pager(self):
        """Print condensed one-page summary"""
        if self.one_pager:
            print("\n" + "="*70)
            print(f"ONE-PAGER: {self.concept_name}")
            print("="*70)
            print(self.one_pager)
            print("="*70)


class InvestorPitchEngine:
    """
    Converts food concepts into investment-ready narratives
    
    9-Slide Structure:
    1. Title / Concept Snapshot
    2. The Problem (Market Gap)
    3. The Solution (Food System)
    4. The Menu (Proof)
    5. Operations & Execution
    6. Unit Economics (Logic-Level)
    7. Differentiation
    8. Scale Path (Optional)
    9. The Ask
    """
    
    def __init__(self):
        if SCORING_AVAILABLE:
            self.scoring_engine = MenuScoringEngine()
        else:
            self.scoring_engine = None
    
    def generate_pitch_deck(self, inputs: ConceptInputs) -> PitchDeck:
        """
        Generate complete pitch deck from concept
        Validates menu first if available
        """
        deck = PitchDeck(concept_name=inputs.concept_name)
        
        # Validate if menu provided and scoring available
        if inputs.menu and SCORING_AVAILABLE:
            validation = self._validate_concept(inputs.menu)
            deck.validation_passed = validation["passed"]
            deck.validation_issues = validation["issues"]
        
        # Generate slides
        deck.slides.append(self._slide_1_title(inputs))
        deck.slides.append(self._slide_2_problem(inputs))
        deck.slides.append(self._slide_3_solution(inputs))
        
        if inputs.menu:
            deck.slides.append(self._slide_4_menu(inputs))
            deck.slides.append(self._slide_5_operations(inputs))
            deck.slides.append(self._slide_6_economics(inputs))
            deck.slides.append(self._slide_7_differentiation(inputs))
        
        # Scale path (optional)
        scale_slide = self._slide_8_scale_path(inputs)
        if scale_slide:
            deck.slides.append(scale_slide)
        
        deck.slides.append(self._slide_9_ask(inputs))
        
        # Generate one-pager
        deck.one_pager = self._generate_one_pager(inputs)
        
        return deck
    
    def _validate_concept(self, menu: MenuConcept) -> Dict:
        """
        Pre-flight validation before deck generation
        Returns: {"passed": bool, "issues": []}
        """
        issues = []
        
        if not self.scoring_engine:
            return {"passed": True, "issues": []}
        
        # Score the menu
        score = self.scoring_engine.score_menu(menu)
        
        # Check minimum score
        if score.total_score < 75:
            issues.append(f"Menu score {score.total_score}/100 - below 75 threshold")
        
        # Check for execution red flags
        exec_dim = score.dimensions.get(
            __import__('menu_scoring_engine').ScoreCategory.EXECUTION_FEASIBILITY
        )
        if exec_dim and exec_dim.weaknesses:
            issues.extend([f"Execution risk: {w}" for w in exec_dim.weaknesses])
        
        # Check for identity clarity
        cohesion_dim = score.dimensions.get(
            __import__('menu_scoring_engine').ScoreCategory.MENU_COHESION
        )
        if cohesion_dim and "identity" in " ".join(cohesion_dim.flags).lower():
            issues.append("Menu identity unclear")
        
        return {
            "passed": len(issues) == 0,
            "issues": issues
        }
    
    def _slide_1_title(self, inputs: ConceptInputs) -> PitchSlide:
        """
        Slide 1: Title / Concept Snapshot
        Goal: Immediate clarity
        """
        content = [
            f"Concept: {inputs.concept_name}",
            f"Cuisine: {inputs.cuisine_anchor}",
            f"Service: {inputs.service_style}",
        ]
        
        if inputs.seat_count:
            content.append(f"Seats: {inputs.seat_count}")
        if inputs.avg_ticket:
            content.append(f"Avg Ticket: ${inputs.avg_ticket:.0f}")
        if inputs.city:
            content.append(f"Location: {inputs.city}")
        
        # One-line thesis
        thesis = inputs.concept_thesis or self._generate_thesis(inputs)
        content.append(f"\n\"{thesis}\"")
        
        return PitchSlide(
            title="Concept Snapshot",
            content=content,
            speaker_notes="Start with clarity. No buzzwords. Cuisine anchor + service style + economics."
        )
    
    def _slide_2_problem(self, inputs: ConceptInputs) -> PitchSlide:
        """
        Slide 2: The Problem (Market Gap)
        Goal: Why this exists now
        """
        # Generate market gap based on service style
        problems = []
        
        if "casual" in inputs.service_style.lower():
            problems = [
                "Market Gap:",
                "• Casual dining plagued by menu fatigue",
                "• Guests want quality without fine-dining friction",
                "• Most concepts over-engineer or under-deliver",
                "",
                "Operator Pain:",
                "• Complex menus = high labor costs",
                "• Low repeat visits from predictable offerings",
                "• Inconsistent execution from technique overreach"
            ]
        elif "fine" in inputs.service_style.lower():
            problems = [
                "Market Gap:",
                "• Fine dining perceived as inaccessible",
                "• Technique-forward food often lacks warmth",
                "• Tasting menus becoming formulaic",
                "",
                "Operator Pain:",
                "• High skill ceiling = staffing challenges",
                "• Tight margins on labor-intensive dishes",
                "• Guest turnover limits revenue potential"
            ]
        else:
            problems = [
                "Market Gap:",
                "• Category overcrowded with similar offerings",
                "• Execution failures from operational complexity",
                "• Guests seeking clarity and consistency",
                "",
                "Operator Pain:",
                "• Menu complexity drives up costs",
                "• Low differentiation = price competition",
                "• Staff training extends ramp-up time"
            ]
        
        return PitchSlide(
            title="The Problem",
            content=problems,
            speaker_notes="Frame operational pain, not trends. Investors trust operators who see the broken systems."
        )
    
    def _slide_3_solution(self, inputs: ConceptInputs) -> PitchSlide:
        """
        Slide 3: The Solution (Food System)
        Goal: Prove it's engineered, not improvised
        """
        content = [
            "Food System Design:",
            f"• Built around {inputs.cuisine_anchor} canon",
            "• Menu designed for prep overlap",
            "• Balanced for repeat ordering",
            "• Technique ceiling matched to staff skill",
            "",
            "Guest Value:",
            "• Clarity without dumbing down",
            "• Consistency without boredom",
            "• Quality without fine-dining friction",
            "",
            "Why This Works:",
            "• Discipline beats creativity in operations",
            "• Balance prevents menu fatigue",
            "• Engineered for repeat visits"
        ]
        
        return PitchSlide(
            title="The Solution",
            content=content,
            speaker_notes="This is where you prove you're an operator. Use words like 'system', 'balance', 'engineered'."
        )
    
    def _slide_4_menu(self, inputs: ConceptInputs) -> PitchSlide:
        """
        Slide 4: The Menu (Proof)
        Goal: Show discipline
        """
        if not inputs.menu:
            return PitchSlide(
                title="The Menu",
                content=["Menu details pending"],
                speaker_notes="Include curated menu with role tags"
            )
        
        content = [
            f"Menu Size: {len(inputs.menu.dishes)} dishes",
            "",
            "Curated Selections:"
        ]
        
        # Show top dishes with role tags
        for dish in inputs.menu.dishes[:5]:  # Show first 5
            role_tag = dish.role.value.upper().replace("_", " ")
            cost_tag = dish.cost_level.value.upper()
            content.append(
                f"  • {dish.name} [{role_tag}] [{cost_tag} COST]"
            )
            content.append(f"    Technique: {dish.technique}")
        
        if len(inputs.menu.dishes) > 5:
            content.append(f"  ... +{len(inputs.menu.dishes) - 5} more")
        
        content.extend([
            "",
            "Menu Logic:",
            "• Each dish has defined role (anchor/margin/reset)",
            "• Cost levels distributed for margin protection",
            "• Techniques chosen for station balance"
        ])
        
        return PitchSlide(
            title="The Menu",
            content=content,
            speaker_notes="This slide screams operator brain. Role tags + cost logic + technique = credibility."
        )
    
    def _slide_5_operations(self, inputs: ConceptInputs) -> PitchSlide:
        """
        Slide 5: Operations & Execution
        Goal: Kill the biggest investor fear
        """
        if not inputs.menu:
            return PitchSlide(
                title="Operations",
                content=["Operations profile pending"],
                speaker_notes="Include station breakdown and risk assessment"
            )
        
        # Analyze stations
        station_counts = {}
        for dish in inputs.menu.dishes:
            station = dish.station
            station_counts[station] = station_counts.get(station, 0) + 1
        
        # Calculate risk items
        high_risk = sum(1 for d in inputs.menu.dishes 
                       if d.prep_time_minutes > 60 or d.service_time_seconds > 180)
        
        # Average service time
        avg_service = sum(d.service_time_seconds for d in inputs.menu.dishes) / len(inputs.menu.dishes)
        
        content = [
            "Execution Profile:",
            f"• Stations: {len(station_counts)}",
            f"• High-risk items: {high_risk}",
            f"• Avg pickup time: {int(avg_service)}s",
            "",
            "Station Breakdown:"
        ]
        
        for station, count in sorted(station_counts.items(), key=lambda x: -x[1]):
            content.append(f"  • {station}: {count} dishes")
        
        content.extend([
            "",
            "Risk Mitigation:",
            "• Station load balanced",
            "• Prep overlap maximized",
            "• Technique ceiling controlled",
            "• Training time: Short to moderate"
        ])
        
        return PitchSlide(
            title="Operations & Execution",
            content=content,
            speaker_notes="This is where you kill fear. Show you've thought through the service bottlenecks."
        )
    
    def _slide_6_economics(self, inputs: ConceptInputs) -> PitchSlide:
        """
        Slide 6: Unit Economics (Logic-Level)
        Goal: Plausibility, not fantasy
        """
        if not inputs.menu:
            return PitchSlide(
                title="Unit Economics",
                content=["Economics analysis pending"],
                speaker_notes="Show margin logic without exact numbers"
            )
        
        # Analyze cost distribution
        from menu_scoring_engine import CostLevel
        cost_levels = [d.cost_level for d in inputs.menu.dishes]
        high_cost = sum(1 for c in cost_levels if c == CostLevel.HIGH)
        med_cost = sum(1 for c in cost_levels if c == CostLevel.MEDIUM)
        low_cost = sum(1 for c in cost_levels if c == CostLevel.LOW)
        
        # Identify margin anchors
        from menu_scoring_engine import DishRole
        margin_drivers = [d.name for d in inputs.menu.dishes 
                         if d.role == DishRole.MARGIN]
        
        content = [
            "Cost Distribution:",
            f"• High-cost dishes: {high_cost}",
            f"• Medium-cost dishes: {med_cost}",
            f"• Low-cost dishes: {low_cost}",
            "",
            "Margin Strategy:"
        ]
        
        if margin_drivers:
            content.append(f"• Margin anchors: {', '.join(margin_drivers[:3])}")
        else:
            content.append("• Margin anchors: Balanced across menu")
        
        content.extend([
            "• High-cost items drive prestige",
            "• Low-cost items protect margin",
            "• Mix optimized for repeat ordering",
            "",
            "Throughput Logic:",
            f"• Avg ticket: ${inputs.avg_ticket:.0f}",
            f"• Seats: {inputs.seat_count}",
            "• Target turns: 2-3x per service",
            f"• Revenue potential: ${int(inputs.avg_ticket * inputs.seat_count * 2.5)}/service"
        ])
        
        return PitchSlide(
            title="Unit Economics",
            content=content,
            speaker_notes="Logic-level only. No spreadsheets yet. Show you understand margin mechanics."
        )
    
    def _slide_7_differentiation(self, inputs: ConceptInputs) -> PitchSlide:
        """
        Slide 7: Differentiation
        Goal: Why this wins
        """
        content = [
            "What Competitors Miss:",
            "• Balance over novelty",
            "• System over hero dishes",
            "• Repeatability over one-time wow",
            "",
            "What We Do Better:",
            f"• {inputs.cuisine_anchor} executed with discipline",
            "• Menu engineered for consistency",
            "• Operations designed to scale",
            "",
            "What's Hard to Copy:",
            "• Culinary canon as operating system",
            "• Balance logic in every dish",
            "• Operator mindset from day one"
        ]
        
        # Add menu score if available
        if inputs.menu and SCORING_AVAILABLE:
            score = self.scoring_engine.score_menu(inputs.menu)
            content.extend([
                "",
                f"Menu Score: {score.total_score}/100",
                f"Verdict: {score.verdict}"
            ])
        
        return PitchSlide(
            title="Differentiation",
            content=content,
            speaker_notes="Pulled from menu scoring. This is objective, not ego."
        )
    
    def _slide_8_scale_path(self, inputs: ConceptInputs) -> Optional[PitchSlide]:
        """
        Slide 8: Scale Path (Optional)
        Goal: Optional upside
        Only shown if logic supports it
        """
        # Only show for certain audiences
        if inputs.target_audience in [TargetAudience.LANDLORD, TargetAudience.BANK]:
            return None
        
        content = [
            "Growth Options:",
            "",
            "Multi-Unit:",
            "• Replicable station design",
            "• Standardized prep systems",
            "• Transferable training",
            "",
            "Ghost Kitchen:",
            "• Menu survives delivery",
            "• Low overhead expansion",
            "• Market testing rapid",
            "",
            "Licensing / Brand:",
            "• Strong identity foundation",
            "• Teachable technique ceiling",
            "• Canon-based consistency",
            "",
            "Timeline: Prove unit 1 first"
        ]
        
        return PitchSlide(
            title="Scale Path",
            content=content,
            speaker_notes="Optional upside only. Don't lead with scale. Prove unit 1."
        )
    
    def _slide_9_ask(self, inputs: ConceptInputs) -> PitchSlide:
        """
        Slide 9: The Ask
        Goal: Confidence, not desperation
        """
        # Calculate ask based on seat count
        buildout = inputs.seat_count * 1000  # $1k/seat rough estimate
        working_capital = buildout * 0.3
        total_ask = buildout + working_capital
        
        content = [
            f"Raise Target: ${int(total_ask/1000)}K",
            "",
            "Use of Funds:",
            f"• Buildout: ${int(buildout/1000)}K",
            f"• Working capital: ${int(working_capital/1000)}K",
            "• Pre-opening operations",
            "",
            "Timeline:",
            "• 90 days to open",
            "• 6 months to operational profitability",
            "• 12 months to evaluate scale path",
            "",
            "Success Metrics:",
            "• 2.5x turns per service",
            "• 30%+ repeat guest rate",
            "• Positive unit economics by month 6"
        ]
        
        return PitchSlide(
            title="The Ask",
            content=content,
            speaker_notes="Sober, confident. No hype. Clear milestones."
        )
    
    def _generate_thesis(self, inputs: ConceptInputs) -> str:
        """Generate one-line concept thesis"""
        return (
            f"A {inputs.cuisine_anchor} {inputs.service_style} built for "
            f"speed, clarity, and repeat visits."
        )
    
    def _generate_one_pager(self, inputs: ConceptInputs) -> str:
        """Generate condensed one-page summary"""
        thesis = inputs.concept_thesis or self._generate_thesis(inputs)
        
        menu_summary = ""
        if inputs.menu:
            menu_summary = f"{len(inputs.menu.dishes)} dishes, station-balanced, margin-protected"
        
        one_pager = f"""
{inputs.concept_name}
{thesis}

SERVICE: {inputs.service_style} | SEATS: {inputs.seat_count} | AVG TICKET: ${inputs.avg_ticket:.0f}

THE OPPORTUNITY:
Market gap in {inputs.cuisine_anchor} executed with operational discipline. 
Current category suffers from menu fatigue and execution failure.

THE SOLUTION:
Food system designed around prep overlap, station balance, and repeat ordering.
Canon-based cuisine prevents shortcuts that break quality.
{menu_summary}

DIFFERENTIATION:
- Balance over novelty
- System over hero dishes  
- Operator mindset from day one

ECONOMICS:
Target 2.5x turns per service = ${int(inputs.avg_ticket * inputs.seat_count * 2.5)}/service revenue potential
Path to operational profitability: 6 months

THE ASK:
${int((inputs.seat_count * 1000 * 1.3)/1000)}K for buildout + working capital
Timeline: 90 days to open, 6 months to profitability
"""
        return one_pager.strip()


def demo():
    """Demo investor pitch generation"""
    
    print("\n" + "="*70)
    print("SCENARIO 1: Pitch Deck from Menu")
    print("="*70)
    
    # Build sample menu (simplified for demo)
    if SCORING_AVAILABLE:
        from menu_scoring_engine import (
            DishConcept, MenuConcept, ServiceStyle, 
            DishRole, CuisineAnchor, TasteVector, CostLevel
        )
        
        dishes = [
            DishConcept(
                name="Charred Octopus",
                role=DishRole.SIGNATURE,
                cuisine_anchor=CuisineAnchor.GREEK,
                taste_vector=TasteVector(acid=7, salt=6, umami=7, fat=4),
                technique="grill + braise",
                cost_level=CostLevel.HIGH,
                station="grill",
                prep_time_minutes=90,
                service_time_seconds=180
            ),
            DishConcept(
                name="Lemon Chicken",
                role=DishRole.CROWD,
                cuisine_anchor=CuisineAnchor.GREEK,
                taste_vector=TasteVector(acid=6, salt=5, umami=5, fat=5),
                technique="roast",
                cost_level=CostLevel.MEDIUM,
                station="oven",
                prep_time_minutes=30,
                service_time_seconds=120
            ),
            DishConcept(
                name="Cucumber Salad",
                role=DishRole.RESET,
                cuisine_anchor=CuisineAnchor.GREEK,
                taste_vector=TasteVector(acid=8, salt=4, fat=3),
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
                taste_vector=TasteVector(acid=5, salt=5, umami=6, fat=6),
                technique="blend",
                cost_level=CostLevel.LOW,
                station="cold",
                prep_time_minutes=30,
                service_time_seconds=90
            )
        ]
        
        menu = MenuConcept(
            name="Fire & Herb Mediterranean",
            service_style=ServiceStyle.SHAREABLE,
            dishes=dishes,
            avg_ticket=32.0,
            cuisine_identity="Greek-Turkish fusion"
        )
        
        inputs = ConceptInputs(
            concept_name="Fire & Herb Mediterranean",
            cuisine_anchor="Greek-Turkish",
            service_style="Shareable casual",
            seat_count=50,
            avg_ticket=32.0,
            city="Austin, TX",
            target_audience=TargetAudience.SEED,
            menu=menu,
            concept_thesis="Mediterranean grill built for speed, clarity, and repeat visits"
        )
        
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(inputs)
        deck.print_deck(include_speaker_notes=False)
        
        print("\n\n" + "="*70)
        print("SCENARIO 2: One-Pager Summary")
        print("="*70)
        deck.print_one_pager()
    
    else:
        print("Menu scoring not available - demo limited")
    
    print("\n" + "="*70)
    print("KEY FEATURES")
    print("="*70)
    print("""
✓ 9-slide structure with validation
✓ Auto-generates from menu concept
✓ Boardroom-safe language (no hype)
✓ Operator credibility emphasized
✓ Menu score integration
✓ Station/execution analysis
✓ Logic-level economics (no fantasy numbers)
✓ One-pager summary generation
✓ Audience-specific formatting

This turns CHEFS into OPERATORS and OPERATORS into STRATEGISTS.
""")


if __name__ == "__main__":
    demo()
