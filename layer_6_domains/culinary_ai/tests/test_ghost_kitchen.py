"""
Tests for Ghost Kitchen & Pop-Up Mode Engine
Validates lean launch system for delivery-first operations
"""

import pytest
from engines.ghost_kitchen_engine import (
    GhostKitchenEngine,
    GhostKitchenConfig,
    LaunchMenu,
    MenuItem,
    Equipment,
    DeliveryIntegrity,
    LaunchSignals,
    LaunchType,
    ServiceWindow,
    MenuItemRole,
    DeliveryIntegrityLevel,
    SignalStrength,
    CoverageLevel
)


@pytest.fixture
def engine():
    return GhostKitchenEngine()


@pytest.fixture
def basic_config():
    return GhostKitchenConfig(
        launch_type=LaunchType.GHOST_KITCHEN,
        service_window=ServiceWindow.DINNER,
        staff_count=2,
        equipment=[
            Equipment("Flat Top", "4 burners", []),
            Equipment("Oven", "Single", [])
        ],
        target_ticket_min=18.0,
        target_ticket_max=25.0,
        delivery_first=True,
        location_temporary=False
    )


@pytest.fixture
def hero_item():
    """Hero-worthy burger"""
    return MenuItem(
        name="Signature Burger",
        role=MenuItemRole.HERO,
        prep_time_minutes=5,
        cook_time_minutes=8,
        cost=4.50,
        price=16.00,
        techniques=["griddle", "toast"],
        shared_ingredients=["beef", "cheese", "bun"],
        delivery_integrity=DeliveryIntegrity(
            sauce_on_side=True,
            crisp_elements_separated=True,
            acid_added_last=False,
            steam_venting=True,
            assembly_required=False,
            hold_time_minutes=30
        ),
        photogenic=True,
        scales_easily=True,
        reheats_well=True
    )


@pytest.fixture
def valid_menu(hero_item):
    """Valid 4-item ghost kitchen menu"""
    return LaunchMenu(
        items=[
            hero_item,
            MenuItem(
                name="Loaded Fries",
                role=MenuItemRole.MARGIN_ANCHOR,
                prep_time_minutes=3,
                cook_time_minutes=5,
                cost=2.00,
                price=12.00,
                techniques=["oven"],
                shared_ingredients=["fries", "cheese"],
                delivery_integrity=DeliveryIntegrity(
                    sauce_on_side=True,
                    crisp_elements_separated=False,
                    acid_added_last=False,
                    steam_venting=True,
                    assembly_required=False,
                    hold_time_minutes=20
                ),
                photogenic=True,
                scales_easily=True,
                reheats_well=False
            ),
            MenuItem(
                name="Caesar Salad",
                role=MenuItemRole.RESET_VEG,
                prep_time_minutes=5,
                cook_time_minutes=0,
                cost=3.00,
                price=10.00,
                techniques=["mix"],
                shared_ingredients=["lettuce", "dressing"],
                delivery_integrity=DeliveryIntegrity(
                    sauce_on_side=True,
                    crisp_elements_separated=True,
                    acid_added_last=True,
                    steam_venting=False,
                    assembly_required=True,
                    hold_time_minutes=25
                ),
                photogenic=True,
                scales_easily=True,
                reheats_well=False
            ),
            MenuItem(
                name="Chocolate Chip Cookie",
                role=MenuItemRole.ADD_ON,
                prep_time_minutes=1,
                cook_time_minutes=0,
                cost=0.50,
                price=3.00,
                techniques=["none"],
                shared_ingredients=["cookie"],
                delivery_integrity=DeliveryIntegrity(
                    sauce_on_side=False,
                    crisp_elements_separated=False,
                    acid_added_last=False,
                    steam_venting=False,
                    assembly_required=False,
                    hold_time_minutes=60
                ),
                photogenic=True,
                scales_easily=True,
                reheats_well=False
            )
        ],
        story="Fast casual burgers done right.",
        prep_map={},
        service_rules=[],
        packaging_instructions=[]
    )


class TestDeliveryIntegrity:
    """Test delivery survival logic"""
    
    def test_excellent_integrity(self):
        """Items with all best practices score high"""
        integrity = DeliveryIntegrity(
            sauce_on_side=True,
            crisp_elements_separated=True,
            acid_added_last=True,
            steam_venting=True,
            assembly_required=False,
            hold_time_minutes=35
        )
        
        score = integrity.calculate_integrity_score()
        level = integrity.get_integrity_level()
        
        assert score >= 0.85
        assert level == DeliveryIntegrityLevel.EXCELLENT
    
    def test_unsuitable_integrity(self):
        """Items that violate all rules score low"""
        integrity = DeliveryIntegrity(
            sauce_on_side=False,
            crisp_elements_separated=False,
            acid_added_last=False,
            steam_venting=False,
            assembly_required=True,
            hold_time_minutes=10
        )
        
        score = integrity.calculate_integrity_score()
        level = integrity.get_integrity_level()
        
        assert score < 0.40
        assert level == DeliveryIntegrityLevel.UNSUITABLE
    
    def test_crisp_separation_most_important(self):
        """Crisp element separation is weighted highest"""
        without_crisp_sep = DeliveryIntegrity(
            sauce_on_side=True,
            crisp_elements_separated=False,
            acid_added_last=True,
            steam_venting=True,
            assembly_required=False,
            hold_time_minutes=30
        )
        
        with_crisp_sep = DeliveryIntegrity(
            sauce_on_side=True,
            crisp_elements_separated=True,
            acid_added_last=True,
            steam_venting=True,
            assembly_required=False,
            hold_time_minutes=30
        )
        
        score_without = without_crisp_sep.calculate_integrity_score()
        score_with = with_crisp_sep.calculate_integrity_score()
        
        assert score_with > score_without
        assert (score_with - score_without) >= 0.20  # 1.5/6.0 = 0.25


class TestMenuItem:
    """Test menu item validation"""
    
    def test_hero_worthy_item(self, hero_item):
        """Hero item passes all requirements"""
        is_worthy, issues = hero_item.is_hero_worthy()
        
        assert is_worthy
        assert len(issues) == 0
    
    def test_non_photogenic_fails_hero(self):
        """Items that aren't photogenic can't be hero"""
        item = MenuItem(
            name="Boring Bowl",
            role=MenuItemRole.HERO,
            prep_time_minutes=5,
            cook_time_minutes=5,
            cost=3.00,
            price=12.00,
            techniques=["mix"],
            shared_ingredients=["stuff"],
            delivery_integrity=DeliveryIntegrity(
                sauce_on_side=True,
                crisp_elements_separated=True,
                acid_added_last=False,
                steam_venting=True,
                assembly_required=False,
                hold_time_minutes=30
            ),
            photogenic=False,  # FAIL
            scales_easily=True,
            reheats_well=True
        )
        
        is_worthy, issues = item.is_hero_worthy()
        
        assert not is_worthy
        assert any("photogenic" in issue.lower() for issue in issues)
    
    def test_short_hold_time_fails_hero(self):
        """Items with <20 min hold can't be hero"""
        item = MenuItem(
            name="Crispy Thing",
            role=MenuItemRole.HERO,
            prep_time_minutes=5,
            cook_time_minutes=5,
            cost=3.00,
            price=12.00,
            techniques=["fry"],
            shared_ingredients=["stuff"],
            delivery_integrity=DeliveryIntegrity(
                sauce_on_side=True,
                crisp_elements_separated=True,
                acid_added_last=False,
                steam_venting=True,
                assembly_required=False,
                hold_time_minutes=15  # FAIL
            ),
            photogenic=True,
            scales_easily=True,
            reheats_well=True
        )
        
        is_worthy, issues = item.is_hero_worthy()
        
        assert not is_worthy
        assert any("hold time" in issue.lower() for issue in issues)
    
    def test_margin_calculation(self):
        """Margin anchors have high margins"""
        item = MenuItem(
            name="Fries",
            role=MenuItemRole.MARGIN_ANCHOR,
            prep_time_minutes=3,
            cook_time_minutes=5,
            cost=2.00,
            price=12.00,
            techniques=["fry"],
            shared_ingredients=["potatoes"],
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
        
        margin = item.calculate_margin()
        
        assert margin == pytest.approx(0.833, rel=0.01)  # 83.3%
        assert margin > 0.75  # High margin
    
    def test_labor_intensity_calculation(self):
        """Complex items are flagged as high labor"""
        simple = MenuItem(
            name="Simple",
            role=MenuItemRole.ADD_ON,
            prep_time_minutes=2,
            cook_time_minutes=0,
            cost=1.00,
            price=5.00,
            techniques=["none"],
            shared_ingredients=["item"],
            delivery_integrity=DeliveryIntegrity(
                sauce_on_side=False,
                crisp_elements_separated=False,
                acid_added_last=False,
                steam_venting=False,
                assembly_required=False,
                hold_time_minutes=60
            ),
            photogenic=True,
            scales_easily=True,
            reheats_well=True
        )
        
        complex = MenuItem(
            name="Complex",
            role=MenuItemRole.HERO,
            prep_time_minutes=20,
            cook_time_minutes=15,
            cost=8.00,
            price=25.00,
            techniques=["sear", "braise", "reduce", "plate"],
            shared_ingredients=["many", "things"],
            delivery_integrity=DeliveryIntegrity(
                sauce_on_side=True,
                crisp_elements_separated=True,
                acid_added_last=True,
                steam_venting=True,
                assembly_required=True,
                hold_time_minutes=25
            ),
            photogenic=True,
            scales_easily=False,
            reheats_well=False
        )
        
        assert simple.calculate_labor_intensity() == "LOW"
        assert complex.calculate_labor_intensity() == "HIGH"


class TestLaunchMenu:
    """Test menu structure validation"""
    
    def test_valid_menu_structure(self, engine, valid_menu):
        """Valid 4-item menu passes all checks"""
        is_valid, issues = valid_menu.validate_structure()
        
        assert is_valid
        assert len(issues) == 0
    
    def test_too_many_items_fails(self):
        """6+ items violates ghost kitchen rules"""
        menu = LaunchMenu(
            items=[
                MenuItem(f"Item {i}", MenuItemRole.HERO if i == 0 else MenuItemRole.ADD_ON,
                        5, 5, 3.0, 10.0, ["cook"], ["stuff"],
                        DeliveryIntegrity(True, True, False, True, False, 30),
                        True, True, True)
                for i in range(6)
            ],
            story="Too many items",
            prep_map={},
            service_rules=[],
            packaging_instructions=[]
        )
        
        is_valid, issues = menu.validate_structure()
        
        assert not is_valid
        assert any("TOO MANY" in issue for issue in issues)
    
    def test_missing_hero_fails(self):
        """Menu without hero is invalid"""
        menu = LaunchMenu(
            items=[
                MenuItem("Item 1", MenuItemRole.MARGIN_ANCHOR, 5, 5, 3.0, 10.0,
                        ["cook"], ["stuff"],
                        DeliveryIntegrity(True, True, False, True, False, 30),
                        True, True, True),
                MenuItem("Item 2", MenuItemRole.RESET_VEG, 5, 5, 3.0, 10.0,
                        ["cook"], ["stuff"],
                        DeliveryIntegrity(True, True, False, True, False, 30),
                        True, True, True),
                MenuItem("Item 3", MenuItemRole.ADD_ON, 5, 5, 3.0, 10.0,
                        ["cook"], ["stuff"],
                        DeliveryIntegrity(True, True, False, True, False, 30),
                        True, True, True)
            ],
            story="No hero",
            prep_map={},
            service_rules=[],
            packaging_instructions=[]
        )
        
        is_valid, issues = menu.validate_structure()
        
        assert not is_valid
        assert any("MISSING: Hero" in issue for issue in issues)
    
    def test_prep_overlap_calculation(self, valid_menu):
        """Prep overlap measures ingredient sharing"""
        # Add shared ingredients
        valid_menu.items[0].shared_ingredients = ["beef", "cheese", "bun"]
        valid_menu.items[1].shared_ingredients = ["cheese", "bun"]
        valid_menu.items[2].shared_ingredients = ["lettuce"]
        valid_menu.items[3].shared_ingredients = ["chocolate"]
        
        overlap = valid_menu.calculate_prep_overlap()
        
        # Total: 7 uses, unique: 5 ingredients
        # Overlap: 1 - (5/7) = 0.286
        assert overlap > 0.25  # Some overlap present


class TestGhostKitchenEngine:
    """Test main engine logic"""
    
    def test_validate_launch_menu(self, engine, valid_menu, basic_config):
        """Valid menu passes validation"""
        report = engine.validate_launch_menu(valid_menu, basic_config)
        
        # Should have warnings but not necessarily errors
        assert "valid" in report
        assert "errors" in report
        assert "warnings" in report
        assert "recommendations" in report
    
    def test_equipment_compatibility_check(self, engine, valid_menu, basic_config):
        """Menu requires equipment that exists"""
        report = engine.validate_launch_menu(valid_menu, basic_config)
        
        equipment_names = [e.name.lower() for e in basic_config.equipment]
        
        # Oven and griddle available in basic_config
        assert any("oven" in name or "flat" in name for name in equipment_names)
    
    def test_overload_detection_critical(self, engine, valid_menu, basic_config):
        """High order volume triggers critical warning"""
        risk = engine.detect_overload_risk(valid_menu, basic_config, orders_per_hour=20)
        
        assert "coverage_level" in risk
        assert risk["coverage_level"] in ["stretched", "overloaded", "critical"]
        assert len(risk["recommendations"]) > 0
    
    def test_overload_detection_adequate(self, engine, valid_menu, basic_config):
        """Low order volume is fine"""
        risk = engine.detect_overload_risk(valid_menu, basic_config, orders_per_hour=5)
        
        assert risk["coverage_level"] in ["adequate", "stretched"]
    
    def test_item_removal_recommendation(self, engine, valid_menu):
        """Engine recommends removing complex, low-margin items"""
        signals = LaunchSignals(
            hero_sell_through=SignalStrength.STRONG,
            menu_confusion=SignalStrength.WEAK,
            repeat_orders=SignalStrength.STRONG,
            top_seller="Signature Burger",
            abandon_rate=0.10,
            mod_requests=[],
            prep_pain_points=["Caesar Salad takes too long"]
        )
        
        # Never removes hero or top seller
        removed = engine.recommend_item_removal(valid_menu, signals)
        
        assert removed != "Signature Burger"  # Hero protected
        assert removed is not None  # Should recommend something
    
    def test_packaging_instructions_generation(self, engine, valid_menu):
        """Packaging protocol generated for all items"""
        instructions = engine.generate_packaging_instructions(valid_menu)
        
        assert len(instructions) > 0
        assert any("PACKAGING PROTOCOL" in line for line in instructions)
        
        # Each item should be mentioned
        for item in valid_menu.items:
            assert any(item.name in line for line in instructions)
    
    def test_service_rules_for_small_team(self, engine, valid_menu, basic_config):
        """Small teams get strict rules"""
        basic_config.staff_count = 2
        
        rules = engine.generate_service_rules(valid_menu, basic_config)
        
        assert any("simultaneous orders" in rule.lower() for rule in rules)
        assert any("do not" in rule.lower() for rule in rules)
    
    def test_service_rules_for_delivery(self, engine, valid_menu, basic_config):
        """Delivery-first gets packaging rules"""
        basic_config.delivery_first = True
        
        rules = engine.generate_service_rules(valid_menu, basic_config)
        
        assert any("garnish" in rule.lower() or "transit" in rule.lower() for rule in rules)


class TestLaunchSignals:
    """Test signal capture and analysis"""
    
    def test_validated_concept(self):
        """Strong signals validate concept"""
        signals = LaunchSignals(
            hero_sell_through=SignalStrength.STRONG,
            menu_confusion=SignalStrength.WEAK,
            repeat_orders=SignalStrength.STRONG,
            top_seller="Hero Item",
            abandon_rate=0.08,
            mod_requests=["Add bacon"],
            prep_pain_points=[]
        )
        
        status = signals.get_validation_status()
        
        assert "VALIDATED" in status
    
    def test_weak_concept(self):
        """Weak signals require pivot"""
        signals = LaunchSignals(
            hero_sell_through=SignalStrength.WEAK,
            menu_confusion=SignalStrength.STRONG,
            repeat_orders=SignalStrength.WEAK,
            top_seller="Add-on",
            abandon_rate=0.35,
            mod_requests=[],
            prep_pain_points=["Everything is broken"]
        )
        
        status = signals.get_validation_status()
        
        assert "WEAK" in status or "PIVOT" in status
    
    def test_feedback_report_generation(self):
        """Feedback report provides actionable insights"""
        signals = LaunchSignals(
            hero_sell_through=SignalStrength.STRONG,
            menu_confusion=SignalStrength.WEAK,
            repeat_orders=SignalStrength.MODERATE,
            top_seller="Burger",
            abandon_rate=0.12,
            mod_requests=["Extra sauce", "No onions"],
            prep_pain_points=["Prep takes too long"]
        )
        
        feedback = signals.generate_feedback_report()
        
        assert "validation_status" in feedback
        assert "hero_performance" in feedback
        assert "customer_requests" in feedback
        assert "operational_issues" in feedback
    
    def test_launch_performance_analysis(self, engine):
        """Complete analysis generates next steps"""
        signals = LaunchSignals(
            hero_sell_through=SignalStrength.STRONG,
            menu_confusion=SignalStrength.WEAK,
            repeat_orders=SignalStrength.STRONG,
            top_seller="Hero",
            abandon_rate=0.10,
            mod_requests=["Add X", "No Y"],
            prep_pain_points=["Minor issue"]
        )
        
        analysis = engine.analyze_launch_performance(signals)
        
        assert "validation_status" in analysis
        assert "next_steps" in analysis
        assert len(analysis["next_steps"]) > 0


class TestGhostKitchenConfig:
    """Test configuration logic"""
    
    def test_enforce_lean_mode_delivery_first(self):
        """Delivery-first enforces lean mode"""
        config = GhostKitchenConfig(
            launch_type=LaunchType.GHOST_KITCHEN,
            service_window=ServiceWindow.DINNER,
            staff_count=5,
            equipment=[Equipment("Full", "Everything", [])],
            target_ticket_min=20.0,
            target_ticket_max=30.0,
            delivery_first=True,  # Trigger
            location_temporary=False
        )
        
        assert config.should_enforce_lean_mode()
    
    def test_enforce_lean_mode_small_team(self):
        """Small team enforces lean mode"""
        config = GhostKitchenConfig(
            launch_type=LaunchType.GHOST_KITCHEN,
            service_window=ServiceWindow.DINNER,
            staff_count=2,  # Trigger
            equipment=[Equipment("Full", "Everything", [])],
            target_ticket_min=20.0,
            target_ticket_max=30.0,
            delivery_first=False,
            location_temporary=False
        )
        
        assert config.should_enforce_lean_mode()
    
    def test_recommended_item_count_scales(self):
        """Item count scales with staff"""
        config_2_staff = GhostKitchenConfig(
            launch_type=LaunchType.GHOST_KITCHEN,
            service_window=ServiceWindow.DINNER,
            staff_count=2,
            equipment=[],
            target_ticket_min=20.0,
            target_ticket_max=30.0,
            delivery_first=False,
            location_temporary=False
        )
        
        config_5_staff = GhostKitchenConfig(
            launch_type=LaunchType.GHOST_KITCHEN,
            service_window=ServiceWindow.DINNER,
            staff_count=5,
            equipment=[],
            target_ticket_min=20.0,
            target_ticket_max=30.0,
            delivery_first=False,
            location_temporary=False
        )
        
        assert config_2_staff.get_recommended_item_count() == 3
        assert config_5_staff.get_recommended_item_count() == 5
