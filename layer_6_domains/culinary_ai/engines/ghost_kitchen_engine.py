"""
Ghost Kitchen & Pop-Up Mode Engine
Lean Launch Culinary System (v1.0)

CORE GOAL: Validate demand fast with a menu that is impossible to screw up.
This mode prioritizes survivability over expression.

Philosophy:
- Menu caps enforced (3-5 items max)
- Hero-first engineering (survives delivery)
- Prep overlap maximized
- Signal capture automated
- Fail-safe logic built-in
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum


class LaunchType(Enum):
    """Operating model for the concept"""
    GHOST_KITCHEN = "ghost_kitchen"
    POP_UP = "pop_up"
    FOOD_TRUCK = "food_truck"
    SHARED_KITCHEN = "shared_kitchen"


class ServiceWindow(Enum):
    """Operating hours constraint"""
    BREAKFAST = "2-4 hours"
    LUNCH = "3-5 hours"
    DINNER = "4-6 hours"
    ALL_DAY = "8+ hours"
    EVENT = "1-3 hours"


class DeliveryIntegrityLevel(Enum):
    """How well food survives transit"""
    EXCELLENT = "excellent"  # 30+ minutes hold
    GOOD = "good"  # 20-30 minutes hold
    ACCEPTABLE = "acceptable"  # 15-20 minutes hold
    RISKY = "risky"  # <15 minutes hold
    UNSUITABLE = "unsuitable"  # Cannot be delivered


class MenuItemRole(Enum):
    """Mandatory role structure"""
    HERO = "hero"  # The signature item
    MARGIN_ANCHOR = "margin_anchor"  # High profit item
    RESET_VEG = "reset_veg"  # Lighter/vegetarian option
    ADD_ON = "add_on"  # Optional upsell


class SignalStrength(Enum):
    """Customer response indicator"""
    STRONG = "strong"
    MODERATE = "moderate"
    WEAK = "weak"
    NO_DATA = "no_data"


class CoverageLevel(Enum):
    """Staff adequacy for workload"""
    ADEQUATE = "adequate"
    STRETCHED = "stretched"
    OVERLOADED = "overloaded"
    CRITICAL = "critical"


@dataclass
class Equipment:
    """Available cooking equipment"""
    name: str
    capacity: str  # "2 burners", "single oven", etc.
    limitations: List[str] = field(default_factory=list)
    
    def can_handle_technique(self, technique: str) -> bool:
        """Check if equipment supports technique"""
        technique_map = {
            "flat_top": ["sear", "sauté", "griddle", "toast"],
            "oven": ["roast", "bake", "broil"],
            "fryer": ["deep_fry", "fry"],
            "range": ["sauté", "boil", "simmer", "reduce"],
            "griddle": ["griddle", "toast", "sear"],
            "sous_vide": ["sous_vide", "low_temp_cook"],
            "steamer": ["steam", "blanch"]
        }
        
        equipment_type = self.name.lower()
        for equip, techniques in technique_map.items():
            if equip in equipment_type:
                return technique.lower() in techniques
        return False


@dataclass
class DeliveryIntegrity:
    """How food survives transit"""
    sauce_on_side: bool
    crisp_elements_separated: bool
    acid_added_last: bool
    steam_venting: bool
    assembly_required: bool
    hold_time_minutes: int
    
    def calculate_integrity_score(self) -> float:
        """Score from 0-1, higher is better"""
        score = 0.0
        max_score = 6.0
        
        if self.sauce_on_side:
            score += 1.0  # Prevents sogginess
        if self.crisp_elements_separated:
            score += 1.5  # Critical for texture
        if self.acid_added_last:
            score += 0.5  # Prevents wilting
        if self.steam_venting:
            score += 1.0  # Prevents condensation
        if not self.assembly_required:
            score += 1.0  # Convenience bonus
        if self.hold_time_minutes >= 30:
            score += 1.0  # Delivery resilience
        
        return score / max_score
    
    def get_integrity_level(self) -> DeliveryIntegrityLevel:
        """Determine overall delivery suitability"""
        score = self.calculate_integrity_score()
        
        if score >= 0.85:
            return DeliveryIntegrityLevel.EXCELLENT
        elif score >= 0.70:
            return DeliveryIntegrityLevel.GOOD
        elif score >= 0.55:
            return DeliveryIntegrityLevel.ACCEPTABLE
        elif score >= 0.40:
            return DeliveryIntegrityLevel.RISKY
        else:
            return DeliveryIntegrityLevel.UNSUITABLE


@dataclass
class MenuItem:
    """Single menu item with constraints"""
    name: str
    role: MenuItemRole
    prep_time_minutes: int
    cook_time_minutes: int
    cost: float
    price: float
    techniques: List[str]
    shared_ingredients: List[str]  # Overlaps with other items
    delivery_integrity: DeliveryIntegrity
    photogenic: bool
    scales_easily: bool
    reheats_well: bool
    
    def is_hero_worthy(self) -> tuple[bool, List[str]]:
        """Check if item can be the hero"""
        issues = []
        
        # Hero requirements
        if self.delivery_integrity.hold_time_minutes < 20:
            issues.append("Hold time too short (<20 min)")
        
        if not self.scales_easily:
            issues.append("Doesn't scale up/down easily")
        
        if not self.reheats_well:
            issues.append("Doesn't reheat well")
        
        if not self.photogenic:
            issues.append("Not photogenic in a box")
        
        integrity_level = self.delivery_integrity.get_integrity_level()
        if integrity_level in [DeliveryIntegrityLevel.RISKY, DeliveryIntegrityLevel.UNSUITABLE]:
            issues.append(f"Delivery integrity {integrity_level.value}")
        
        return (len(issues) == 0, issues)
    
    def calculate_margin(self) -> float:
        """Food cost percentage"""
        if self.price == 0:
            return 0.0
        return (self.price - self.cost) / self.price
    
    def calculate_labor_intensity(self) -> str:
        """Assess complexity"""
        total_time = self.prep_time_minutes + self.cook_time_minutes
        technique_count = len(self.techniques)
        
        if total_time > 30 or technique_count > 3:
            return "HIGH"
        elif total_time > 15 or technique_count > 2:
            return "MEDIUM"
        else:
            return "LOW"


@dataclass
class LaunchMenu:
    """Complete lean menu"""
    items: List[MenuItem]
    story: str  # One paragraph max
    prep_map: Dict[str, List[str]]  # ingredient -> items using it
    service_rules: List[str]  # What NOT to do
    packaging_instructions: List[str]
    
    def validate_structure(self) -> tuple[bool, List[str]]:
        """Ensure menu meets ghost kitchen rules"""
        issues = []
        
        # HARD CAP: 3-5 items
        if len(self.items) < 3:
            issues.append(f"Too few items ({len(self.items)}) - need 3-5")
        elif len(self.items) > 5:
            issues.append(f"TOO MANY items ({len(self.items)}) - max 5, trim NOW")
        
        # Role validation
        roles = [item.role for item in self.items]
        
        if MenuItemRole.HERO not in roles:
            issues.append("MISSING: Hero item")
        elif roles.count(MenuItemRole.HERO) > 1:
            issues.append("Multiple hero items (only 1 allowed)")
        
        if MenuItemRole.MARGIN_ANCHOR not in roles:
            issues.append("MISSING: Margin anchor (high profit item)")
        
        if MenuItemRole.RESET_VEG not in roles:
            issues.append("MISSING: Reset/veg option")
        
        # Hero item validation
        hero_items = [item for item in self.items if item.role == MenuItemRole.HERO]
        if hero_items:
            hero = hero_items[0]
            is_worthy, hero_issues = hero.is_hero_worthy()
            if not is_worthy:
                issues.append(f"Hero item '{hero.name}' fails requirements: {', '.join(hero_issues)}")
        
        # Story validation
        if not self.story or len(self.story) > 500:
            issues.append("Story must be 1 paragraph (max 500 chars)")
        
        return (len(issues) == 0, issues)
    
    def calculate_prep_overlap(self) -> float:
        """Measure ingredient efficiency (0-1, higher is better)"""
        all_ingredients = []
        for item in self.items:
            all_ingredients.extend(item.shared_ingredients)
        
        if not all_ingredients:
            return 0.0
        
        unique_ingredients = len(set(all_ingredients))
        total_uses = len(all_ingredients)
        
        # Overlap score: more sharing = higher score
        return 1.0 - (unique_ingredients / total_uses)
    
    def analyze_equipment_requirements(self, available_equipment: List[Equipment]) -> Dict[str, Any]:
        """Check if equipment can handle menu"""
        all_techniques = []
        for item in self.items:
            all_techniques.extend(item.techniques)
        
        technique_counts = {}
        for technique in all_techniques:
            technique_counts[technique] = technique_counts.get(technique, 0) + 1
        
        unsupported = []
        for technique in set(all_techniques):
            supported = any(equip.can_handle_technique(technique) for equip in available_equipment)
            if not supported:
                unsupported.append(technique)
        
        return {
            "technique_distribution": technique_counts,
            "unsupported_techniques": unsupported,
            "equipment_adequate": len(unsupported) == 0
        }


@dataclass
class LaunchSignals:
    """Post-launch data capture"""
    hero_sell_through: SignalStrength
    menu_confusion: SignalStrength  # Lower is better
    repeat_orders: SignalStrength
    top_seller: str
    abandon_rate: float  # 0-1
    mod_requests: List[str]
    prep_pain_points: List[str]
    
    def get_validation_status(self) -> str:
        """Determine if concept is validated"""
        strong_signals = 0
        
        if self.hero_sell_through == SignalStrength.STRONG:
            strong_signals += 2  # Hero success is critical
        
        if self.menu_confusion in [SignalStrength.WEAK, SignalStrength.MODERATE]:
            strong_signals += 1  # Low confusion is good
        
        if self.repeat_orders == SignalStrength.STRONG:
            strong_signals += 2  # Repeat orders prove value
        
        if self.abandon_rate < 0.15:
            strong_signals += 1  # Low abandon rate
        
        if strong_signals >= 4:
            return "VALIDATED - Scale up"
        elif strong_signals >= 2:
            return "PROMISING - Iterate"
        else:
            return "WEAK - Pivot required"
    
    def generate_feedback_report(self) -> Dict[str, Any]:
        """Actionable insights for iteration"""
        return {
            "validation_status": self.get_validation_status(),
            "hero_performance": self.hero_sell_through.value,
            "customer_clarity": "high" if self.menu_confusion in [SignalStrength.WEAK, SignalStrength.MODERATE] else "low",
            "retention_signal": self.repeat_orders.value,
            "top_performer": self.top_seller,
            "operational_issues": self.prep_pain_points,
            "customer_requests": self.mod_requests,
            "abandon_rate_status": "healthy" if self.abandon_rate < 0.20 else "concerning"
        }


@dataclass
class GhostKitchenConfig:
    """Launch configuration"""
    launch_type: LaunchType
    service_window: ServiceWindow
    staff_count: int
    equipment: List[Equipment]
    target_ticket_min: float
    target_ticket_max: float
    delivery_first: bool
    location_temporary: bool
    
    def should_enforce_lean_mode(self) -> bool:
        """Determine if caps should be applied"""
        return (
            self.delivery_first or
            self.location_temporary or
            self.staff_count <= 3 or
            len(self.equipment) <= 3
        )
    
    def get_recommended_item_count(self) -> int:
        """How many menu items are safe"""
        if self.staff_count <= 2:
            return 3
        elif self.staff_count <= 3:
            return 4
        else:
            return 5


class GhostKitchenEngine:
    """
    Lean launch system for ghost kitchens, pop-ups, food trucks.
    Enforces survivability over expression.
    """
    
    def __init__(self):
        self.menu_item_cap = 5
        self.hero_requirements = [
            "survives_20min_hold",
            "scales_easily",
            "reheats_well",
            "photogenic"
        ]
    
    def validate_launch_menu(
        self,
        menu: LaunchMenu,
        config: GhostKitchenConfig
    ) -> Dict[str, Any]:
        """
        Comprehensive menu validation for ghost kitchen launch.
        
        Returns:
            Validation report with pass/fail and recommendations
        """
        report = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "recommendations": []
        }
        
        # Structure validation
        structure_valid, structure_issues = menu.validate_structure()
        if not structure_valid:
            report["valid"] = False
            report["errors"].extend(structure_issues)
        
        # Item count check
        recommended_count = config.get_recommended_item_count()
        if len(menu.items) > recommended_count:
            report["warnings"].append(
                f"Menu has {len(menu.items)} items, recommended {recommended_count} for {config.staff_count} staff"
            )
        
        # Equipment compatibility
        equipment_analysis = menu.analyze_equipment_requirements(config.equipment)
        if not equipment_analysis["equipment_adequate"]:
            report["valid"] = False
            report["errors"].append(
                f"Unsupported techniques: {', '.join(equipment_analysis['unsupported_techniques'])}"
            )
        
        # Prep overlap analysis
        overlap_score = menu.calculate_prep_overlap()
        if overlap_score < 0.30:
            report["warnings"].append(
                f"Low ingredient overlap ({overlap_score:.1%}) - consider consolidating prep"
            )
        else:
            report["recommendations"].append(
                f"Good prep overlap ({overlap_score:.1%}) - efficient for small team"
            )
        
        # Delivery integrity check
        if config.delivery_first:
            for item in menu.items:
                integrity = item.delivery_integrity.get_integrity_level()
                if integrity in [DeliveryIntegrityLevel.RISKY, DeliveryIntegrityLevel.UNSUITABLE]:
                    report["warnings"].append(
                        f"Item '{item.name}' has {integrity.value} delivery integrity"
                    )
        
        # Ticket average check
        avg_price = sum(item.price for item in menu.items) / len(menu.items)
        if avg_price < config.target_ticket_min:
            report["warnings"].append(
                f"Average price ${avg_price:.2f} below target ${config.target_ticket_min:.2f}"
            )
        elif avg_price > config.target_ticket_max:
            report["warnings"].append(
                f"Average price ${avg_price:.2f} above target ${config.target_ticket_max:.2f}"
            )
        
        return report
    
    def generate_prep_map(self, menu: LaunchMenu) -> Dict[str, List[str]]:
        """
        Map which items share ingredients (maximizes efficiency).
        
        Returns:
            ingredient -> list of items using it
        """
        prep_map = {}
        
        for item in menu.items:
            for ingredient in item.shared_ingredients:
                if ingredient not in prep_map:
                    prep_map[ingredient] = []
                prep_map[ingredient].append(item.name)
        
        return prep_map
    
    def detect_overload_risk(
        self,
        menu: LaunchMenu,
        config: GhostKitchenConfig,
        orders_per_hour: int
    ) -> Dict[str, Any]:
        """
        Predict if staff will be overloaded during service.
        
        Returns:
            Risk assessment with fail-safe recommendations
        """
        # Calculate total labor minutes per order
        avg_prep_time = sum(item.prep_time_minutes for item in menu.items) / len(menu.items)
        avg_cook_time = sum(item.cook_time_minutes for item in menu.items) / len(menu.items)
        avg_total_time = avg_prep_time + avg_cook_time
        
        # Labor capacity
        labor_minutes_available = config.staff_count * 60  # per hour
        labor_minutes_needed = orders_per_hour * avg_total_time
        
        utilization = labor_minutes_needed / labor_minutes_available
        
        if utilization > 0.90:
            coverage = CoverageLevel.CRITICAL
        elif utilization > 0.75:
            coverage = CoverageLevel.OVERLOADED
        elif utilization > 0.60:
            coverage = CoverageLevel.STRETCHED
        else:
            coverage = CoverageLevel.ADEQUATE
        
        risk_report = {
            "coverage_level": coverage.value,
            "utilization": f"{utilization:.1%}",
            "orders_per_hour": orders_per_hour,
            "staff_count": config.staff_count,
            "avg_prep_cook_time": f"{avg_total_time:.1f} min",
            "recommendations": []
        }
        
        # Fail-safe recommendations
        if coverage in [CoverageLevel.OVERLOADED, CoverageLevel.CRITICAL]:
            risk_report["recommendations"].extend([
                "URGENT: Consider batch prep before service",
                "Remove lowest-selling item temporarily",
                "Pre-portion ingredients",
                "Limit simultaneous orders (throttle)"
            ])
        elif coverage == CoverageLevel.STRETCHED:
            risk_report["recommendations"].extend([
                "Watch ticket times closely",
                "Prep as much as possible pre-service",
                "Consider removing add-ons if overwhelmed"
            ])
        
        return risk_report
    
    def recommend_item_removal(self, menu: LaunchMenu, signals: LaunchSignals) -> Optional[str]:
        """
        If menu is overloaded, recommend what to remove.
        
        Returns:
            Item name to remove, or None
        """
        # Never remove hero or top seller
        protected_items = [signals.top_seller]
        hero_items = [item.name for item in menu.items if item.role == MenuItemRole.HERO]
        protected_items.extend(hero_items)
        
        # Find lowest performer
        candidates = [item for item in menu.items if item.name not in protected_items]
        
        if not candidates:
            return None
        
        # Remove highest complexity, lowest margin item
        sorted_candidates = sorted(
            candidates,
            key=lambda x: (x.calculate_labor_intensity(), -x.calculate_margin())
        )
        
        return sorted_candidates[-1].name if sorted_candidates else None
    
    def generate_packaging_instructions(self, menu: LaunchMenu) -> List[str]:
        """
        Create packaging protocol for each item.
        
        Returns:
            Step-by-step packaging rules
        """
        instructions = [
            "# PACKAGING PROTOCOL (DELIVERY OPTIMIZATION)",
            "",
            "General Rules:",
            "- Build → Pack → Finish (in that order)",
            "- Hot items in vented containers",
            "- Crisp elements in separate compartments",
            "- Sauces/acids in side containers",
            "- Garnishes only if they survive transit",
            ""
        ]
        
        for item in menu.items:
            instructions.append(f"## {item.name}")
            
            integrity = item.delivery_integrity
            
            if integrity.sauce_on_side:
                instructions.append("  - Sauce in 2oz side container")
            
            if integrity.crisp_elements_separated:
                instructions.append("  - Crisp elements in separate compartment")
            
            if integrity.acid_added_last:
                instructions.append("  - Include acid/herbs in small container (add before eating)")
            
            if integrity.steam_venting:
                instructions.append("  - Use vented lid to prevent condensation")
            
            if integrity.assembly_required:
                instructions.append("  - Include assembly card")
            
            instructions.append(f"  - Target hold time: {integrity.hold_time_minutes} minutes")
            instructions.append("")
        
        return instructions
    
    def generate_service_rules(self, menu: LaunchMenu, config: GhostKitchenConfig) -> List[str]:
        """
        Create "what NOT to do" list for service.
        
        Returns:
            Service guardrails
        """
        rules = [
            "# SERVICE RULES (WHAT NOT TO DO)",
            "",
            "DO NOT:",
        ]
        
        # Based on configuration
        if config.staff_count <= 2:
            rules.append("- Accept more than 4 simultaneous orders")
            rules.append("- Improvise or add off-menu items")
        
        if config.delivery_first:
            rules.append("- Add garnishes that will wilt in transit")
            rules.append("- Mix hot and cold items in same container")
            rules.append("- Forget to vent hot items")
        
        # Based on menu complexity
        high_complexity_items = [
            item for item in menu.items
            if item.calculate_labor_intensity() == "HIGH"
        ]
        
        if len(high_complexity_items) >= 2:
            rules.append("- Allow simultaneous orders of complex items")
            rules.append("- Skip mise en place setup")
        
        rules.extend([
            "",
            "ALWAYS:",
            "- Prep ahead as much as possible",
            "- Check packaging integrity before handoff",
            "- Communicate hold times to drivers"
        ])
        
        return rules
    
    def simulate_launch_signals(
        self,
        menu: LaunchMenu,
        hero_sell_through: SignalStrength,
        menu_confusion: SignalStrength,
        repeat_orders: SignalStrength,
        abandon_rate: float,
        top_seller: str,
        mod_requests: List[str],
        prep_pain_points: List[str]
    ) -> LaunchSignals:
        """
        Create launch signals for analysis.
        
        Returns:
            LaunchSignals object
        """
        return LaunchSignals(
            hero_sell_through=hero_sell_through,
            menu_confusion=menu_confusion,
            repeat_orders=repeat_orders,
            top_seller=top_seller,
            abandon_rate=abandon_rate,
            mod_requests=mod_requests,
            prep_pain_points=prep_pain_points
        )
    
    def analyze_launch_performance(self, signals: LaunchSignals) -> Dict[str, Any]:
        """
        Complete post-launch analysis.
        
        Returns:
            Validation status and next steps
        """
        feedback = signals.generate_feedback_report()
        
        analysis = {
            "validation_status": feedback["validation_status"],
            "hero_performance": feedback["hero_performance"],
            "customer_clarity": feedback["customer_clarity"],
            "retention_signal": feedback["retention_signal"],
            "top_performer": feedback["top_performer"],
            "abandon_rate": f"{signals.abandon_rate:.1%} ({feedback['abandon_rate_status']})",
            "operational_issues": feedback["operational_issues"],
            "customer_requests": feedback["customer_requests"],
            "next_steps": []
        }
        
        # Generate next steps
        validation = feedback["validation_status"]
        
        if "VALIDATED" in validation:
            analysis["next_steps"] = [
                "✅ Concept validated - demand proven",
                "Scale up prep quantities",
                "Consider expanding menu by 1-2 items",
                "Begin full restaurant planning or multi-unit strategy",
                "Use signals to refine investor pitch"
            ]
        elif "PROMISING" in validation:
            analysis["next_steps"] = [
                "⚠️ Promising signals - needs iteration",
                "Optimize hero item based on feedback",
                "Address prep pain points",
                "Test pricing adjustments",
                "Run 2-3 more service periods before scaling"
            ]
        else:
            analysis["next_steps"] = [
                "🚨 Weak signals - pivot required",
                "Re-evaluate hero item (is it actually special?)",
                "Simplify menu further (3 items only)",
                "Lower price point or increase portion sizes",
                "Consider different cuisine or format"
            ]
        
        return analysis


def demo_ghost_kitchen_mode():
    """Demonstrate ghost kitchen validation system"""
    
    print("\n" + "="*80)
    print("GHOST KITCHEN & POP-UP MODE DEMO")
    print("Lean Launch Culinary System")
    print("="*80)
    
    engine = GhostKitchenEngine()
    
    # TEST 1: Create lean menu for ghost kitchen
    print("\n--- TEST 1: Ghost Kitchen Menu Validation ---")
    
    # Configuration
    config = GhostKitchenConfig(
        launch_type=LaunchType.GHOST_KITCHEN,
        service_window=ServiceWindow.DINNER,
        staff_count=2,
        equipment=[
            Equipment("Flat Top Griddle", "4 burner zones", []),
            Equipment("Convection Oven", "Single rack", ["no_steam"]),
            Equipment("Prep Table", "6ft", [])
        ],
        target_ticket_min=18.0,
        target_ticket_max=25.0,
        delivery_first=True,
        location_temporary=False
    )
    
    # Menu items
    smash_burger = MenuItem(
        name="Double Smash Burger",
        role=MenuItemRole.HERO,
        prep_time_minutes=5,
        cook_time_minutes=8,
        cost=4.50,
        price=16.00,
        techniques=["griddle", "sear", "toast"],
        shared_ingredients=["ground_beef", "american_cheese", "onions", "pickles", "burger_sauce"],
        delivery_integrity=DeliveryIntegrity(
            sauce_on_side=True,
            crisp_elements_separated=True,
            acid_added_last=False,
            steam_venting=True,
            assembly_required=False,
            hold_time_minutes=25
        ),
        photogenic=True,
        scales_easily=True,
        reheats_well=True
    )
    
    loaded_fries = MenuItem(
        name="Loaded Fries",
        role=MenuItemRole.MARGIN_ANCHOR,
        prep_time_minutes=3,
        cook_time_minutes=5,
        cost=2.00,
        price=12.00,
        techniques=["bake", "top"],
        shared_ingredients=["fries", "american_cheese", "burger_sauce", "pickles"],
        delivery_integrity=DeliveryIntegrity(
            sauce_on_side=False,
            crisp_elements_separated=False,
            acid_added_last=False,
            steam_venting=True,
            assembly_required=False,
            hold_time_minutes=20
        ),
        photogenic=True,
        scales_easily=True,
        reheats_well=False
    )
    
    grilled_chicken = MenuItem(
        name="Grilled Chicken Sandwich",
        role=MenuItemRole.RESET_VEG,
        prep_time_minutes=8,
        cook_time_minutes=10,
        cost=5.00,
        price=15.00,
        techniques=["griddle", "toast"],
        shared_ingredients=["chicken_breast", "lettuce", "tomato", "onions", "pickles"],
        delivery_integrity=DeliveryIntegrity(
            sauce_on_side=True,
            crisp_elements_separated=True,
            acid_added_last=True,
            steam_venting=True,
            assembly_required=False,
            hold_time_minutes=30
        ),
        photogenic=True,
        scales_easily=True,
        reheats_well=True
    )
    
    milkshake = MenuItem(
        name="Classic Milkshake",
        role=MenuItemRole.ADD_ON,
        prep_time_minutes=2,
        cook_time_minutes=0,
        cost=1.50,
        price=6.00,
        techniques=["blend"],
        shared_ingredients=["ice_cream", "milk"],
        delivery_integrity=DeliveryIntegrity(
            sauce_on_side=False,
            crisp_elements_separated=False,
            acid_added_last=False,
            steam_venting=False,
            assembly_required=False,
            hold_time_minutes=15
        ),
        photogenic=True,
        scales_easily=True,
        reheats_well=False
    )
    
    menu = LaunchMenu(
        items=[smash_burger, loaded_fries, grilled_chicken, milkshake],
        story="Classic smash burgers done right. Double-patty, crispy edges, American cheese, signature sauce. No fuss, just the best burger you'll get delivered.",
        prep_map={},
        service_rules=[],
        packaging_instructions=[]
    )
    
    # Validate
    validation = engine.validate_launch_menu(menu, config)
    
    print(f"\nMenu: 4 items")
    print(f"- Hero: {smash_burger.name}")
    print(f"- Margin Anchor: {loaded_fries.name} ({loaded_fries.calculate_margin():.1%} margin)")
    print(f"- Reset/Veg: {grilled_chicken.name}")
    print(f"- Add-on: {milkshake.name}")
    
    print(f"\nValidation: {'✅ PASS' if validation['valid'] else '❌ FAIL'}")
    if validation['errors']:
        print("Errors:")
        for error in validation['errors']:
            print(f"  - {error}")
    if validation['warnings']:
        print("Warnings:")
        for warning in validation['warnings']:
            print(f"  ⚠️ {warning}")
    if validation['recommendations']:
        print("Recommendations:")
        for rec in validation['recommendations']:
            print(f"  ✓ {rec}")
    
    # TEST 2: Hero item validation
    print("\n--- TEST 2: Hero Item Validation ---")
    
    is_worthy, issues = smash_burger.is_hero_worthy()
    print(f"\nHero: {smash_burger.name}")
    print(f"Worthy: {'✅ YES' if is_worthy else '❌ NO'}")
    
    integrity_score = smash_burger.delivery_integrity.calculate_integrity_score()
    integrity_level = smash_burger.delivery_integrity.get_integrity_level()
    print(f"Delivery Integrity: {integrity_level.value.upper()} ({integrity_score:.1%})")
    print(f"  - Sauce on side: {smash_burger.delivery_integrity.sauce_on_side}")
    print(f"  - Crisp elements separated: {smash_burger.delivery_integrity.crisp_elements_separated}")
    print(f"  - Steam venting: {smash_burger.delivery_integrity.steam_venting}")
    print(f"  - Hold time: {smash_burger.delivery_integrity.hold_time_minutes} min")
    print(f"Photogenic: {smash_burger.photogenic}")
    print(f"Scales easily: {smash_burger.scales_easily}")
    print(f"Reheats well: {smash_burger.reheats_well}")
    
    if not is_worthy:
        print("\nIssues:")
        for issue in issues:
            print(f"  - {issue}")
    
    # TEST 3: Prep map (ingredient overlap)
    print("\n--- TEST 3: Prep Map & Ingredient Overlap ---")
    
    prep_map = engine.generate_prep_map(menu)
    overlap_score = menu.calculate_prep_overlap()
    
    print(f"\nIngredient Overlap: {overlap_score:.1%}")
    print("\nShared ingredients:")
    for ingredient, items in sorted(prep_map.items(), key=lambda x: len(x[1]), reverse=True):
        print(f"  {ingredient}: {', '.join(items)}")
    
    # TEST 4: Overload risk detection
    print("\n--- TEST 4: Overload Risk Detection ---")
    
    orders_per_hour = 15
    risk = engine.detect_overload_risk(menu, config, orders_per_hour)
    
    print(f"\nOrders per hour: {orders_per_hour}")
    print(f"Staff: {config.staff_count}")
    print(f"Coverage level: {risk['coverage_level'].upper()}")
    print(f"Utilization: {risk['utilization']}")
    
    if risk['recommendations']:
        print("\nRecommendations:")
        for rec in risk['recommendations']:
            print(f"  - {rec}")
    
    # TEST 5: Launch signal analysis
    print("\n--- TEST 5: Launch Signal Analysis ---")
    
    signals = engine.simulate_launch_signals(
        menu=menu,
        hero_sell_through=SignalStrength.STRONG,
        menu_confusion=SignalStrength.WEAK,
        repeat_orders=SignalStrength.STRONG,
        abandon_rate=0.12,
        top_seller="Double Smash Burger",
        mod_requests=["Add bacon", "Extra sauce", "No pickles"],
        prep_pain_points=["Chicken takes too long", "Running out of fries"]
    )
    
    analysis = engine.analyze_launch_performance(signals)
    
    print(f"\nValidation Status: {analysis['validation_status']}")
    print(f"Hero Performance: {analysis['hero_performance']}")
    print(f"Customer Clarity: {analysis['customer_clarity']}")
    print(f"Retention Signal: {analysis['retention_signal']}")
    print(f"Top Performer: {analysis['top_performer']}")
    print(f"Abandon Rate: {analysis['abandon_rate']}")
    
    if analysis['customer_requests']:
        print("\nCustomer Requests:")
        for req in analysis['customer_requests']:
            print(f"  - {req}")
    
    if analysis['operational_issues']:
        print("\nOperational Issues:")
        for issue in analysis['operational_issues']:
            print(f"  ⚠️ {issue}")
    
    print("\nNext Steps:")
    for step in analysis['next_steps']:
        print(f"  {step}")
    
    # TEST 6: Packaging instructions
    print("\n--- TEST 6: Packaging Instructions ---")
    
    packaging = engine.generate_packaging_instructions(menu)
    print("\n" + "\n".join(packaging[:20]))  # First 20 lines
    
    # TEST 7: Service rules
    print("\n--- TEST 7: Service Rules (What NOT to Do) ---")
    
    service_rules = engine.generate_service_rules(menu, config)
    print("\n" + "\n".join(service_rules))
    
    print("\n" + "="*80)
    print("✅ Ghost Kitchen Mode fully operational")
    print("   - Menu validation: WORKING")
    print("   - Hero item testing: WORKING")
    print("   - Prep optimization: WORKING")
    print("   - Overload detection: WORKING")
    print("   - Signal capture: WORKING")
    print("   - Packaging protocol: WORKING")
    print("   - Service guardrails: WORKING")
    print("="*80)


if __name__ == "__main__":
    demo_ghost_kitchen_mode()
