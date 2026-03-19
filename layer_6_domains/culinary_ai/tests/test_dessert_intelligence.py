"""
Tests for Advanced Dessert Intelligence System v2.0
Function-driven pastry design and decision-making
"""

import pytest
from engines.dessert_intelligence_engine import (
    DessertIntelligenceEngine,
    DessertFunction,
    ServiceStyle,
    PrepComplexity,
    StructureClass,
    TemperatureRole,
    MemoryType,
    MenuContext,
    DessertConstraints,
    TextureSequence,
    DessertArchitecture,
    Counterweights,
    PastryRatio
)


@pytest.fixture
def engine():
    return DessertIntelligenceEngine()


@pytest.fixture
def basic_menu_context():
    return MenuContext(
        dominant_traits=["balanced"],
        cuisine_anchors=[],
        service_style=ServiceStyle.A_LA_CARTE
    )


@pytest.fixture
def basic_constraints():
    return DessertConstraints(
        prep_complexity=PrepComplexity.MEDIUM,
        hold_time_minutes=60,
        equipment=["oven", "freezer", "mixer"],
        dietary=[],
        delivery_safe=False
    )


class TestDessertFunction:
    """Test dessert function assignments"""
    
    def test_palate_reset_dessert(self, engine, basic_menu_context, basic_constraints):
        """Palate reset desserts are acid-forward and light"""
        dessert = engine.generate_dessert(
            function=DessertFunction.PALATE_RESET,
            menu_context=basic_menu_context,
            constraints=basic_constraints
        )
        
        assert dessert.function == DessertFunction.PALATE_RESET
        assert dessert.sweetness_target <= 4  # Low sweetness
        assert dessert.counterweights.acid  # Acid required
        assert TemperatureRole.COLD in dessert.temperature_roles
    
    def test_emotional_close_dessert(self, engine, basic_menu_context, basic_constraints):
        """Emotional close desserts are warm and comforting"""
        dessert = engine.generate_dessert(
            function=DessertFunction.EMOTIONAL_CLOSE,
            menu_context=basic_menu_context,
            constraints=basic_constraints
        )
        
        assert dessert.function == DessertFunction.EMOTIONAL_CLOSE
        assert dessert.sweetness_target <= 5
        assert dessert.memory_type == MemoryType.NOSTALGIA
    
    def test_textural_play_dessert(self, engine, basic_menu_context, basic_constraints):
        """Textural play desserts have distinct texture phases"""
        dessert = engine.generate_dessert(
            function=DessertFunction.TEXTURAL_PLAY,
            menu_context=basic_menu_context,
            constraints=basic_constraints
        )
        
        assert dessert.function == DessertFunction.TEXTURAL_PLAY
        
        # Texture phases must be distinct
        phases = [
            dessert.texture_sequence.initial_bite,
            dessert.texture_sequence.mid_chew,
            dessert.texture_sequence.finish
        ]
        assert len(phases) == len(set(phases))  # No duplicates
    
    def test_signature_memory_dessert(self, engine, basic_menu_context, basic_constraints):
        """Signature memory desserts are brand-defining"""
        dessert = engine.generate_dessert(
            function=DessertFunction.SIGNATURE_MEMORY,
            menu_context=basic_menu_context,
            constraints=basic_constraints
        )
        
        assert dessert.function == DessertFunction.SIGNATURE_MEMORY
        assert dessert.memory_type == MemoryType.SURPRISE


class TestSweetnessGovernance:
    """Test sweetness ceiling enforcement"""
    
    def test_sweetness_never_exceeds_6(self, engine, basic_menu_context, basic_constraints):
        """Sweetness is capped at 6"""
        dessert = engine.generate_dessert(
            function=DessertFunction.SIGNATURE_MEMORY,
            menu_context=basic_menu_context,
            constraints=basic_constraints,
            sweetness_ceiling=10  # Try to exceed
        )
        
        assert dessert.sweetness_target <= 6
    
    def test_high_sweetness_requires_bitter(self, engine, basic_menu_context, basic_constraints):
        """Sweetness >5 requires bitter counterweight"""
        dessert = engine.generate_dessert(
            function=DessertFunction.SIGNATURE_MEMORY,
            menu_context=basic_menu_context,
            constraints=basic_constraints,
            sweetness_ceiling=6
        )
        
        if dessert.sweetness_target > 5:
            assert dessert.counterweights.bitter is not None
    
    def test_counterweights_always_present(self, engine, basic_menu_context, basic_constraints):
        """Every dessert has acid and salt"""
        dessert = engine.generate_dessert(
            function=DessertFunction.PALATE_RESET,
            menu_context=basic_menu_context,
            constraints=basic_constraints
        )
        
        assert dessert.counterweights.acid
        assert dessert.counterweights.salt


class TestMenuCounterbalance:
    """Test menu response logic"""
    
    def test_rich_menu_lightens_dessert(self, engine, basic_constraints):
        """Rich menu triggers lightening"""
        menu_ctx = MenuContext(
            dominant_traits=["rich", "heavy"],
            cuisine_anchors=[],
            service_style=ServiceStyle.A_LA_CARTE
        )
        
        counterbalance = menu_ctx.determine_counterbalance()
        assert counterbalance == "lighten"
        
        dessert = engine.generate_dessert(
            function=DessertFunction.PALATE_RESET,
            menu_context=menu_ctx,
            constraints=basic_constraints
        )
        
        assert dessert.menu_counterbalance == "lighten"
        assert dessert.counterweights.fat == "minimal"
    
    def test_spicy_menu_cools_dessert(self, engine, basic_constraints):
        """Spicy menu triggers cooling"""
        menu_ctx = MenuContext(
            dominant_traits=["spicy", "fire"],
            cuisine_anchors=[],
            service_style=ServiceStyle.A_LA_CARTE
        )
        
        counterbalance = menu_ctx.determine_counterbalance()
        assert counterbalance == "cool"
        
        # Use palate reset function for guaranteed cold dessert
        dessert = engine.generate_dessert(
            function=DessertFunction.PALATE_RESET,  # Forces cold
            menu_context=menu_ctx,
            constraints=basic_constraints
        )
        
        assert dessert.menu_counterbalance == "cool"
        # Palate reset is always cold
        assert TemperatureRole.COLD in dessert.temperature_roles
    
    def test_acidic_menu_comforts_dessert(self, engine, basic_constraints):
        """Acidic menu triggers comforting dessert"""
        menu_ctx = MenuContext(
            dominant_traits=["acidic"],
            cuisine_anchors=[],
            service_style=ServiceStyle.A_LA_CARTE
        )
        
        counterbalance = menu_ctx.determine_counterbalance()
        assert counterbalance == "comfort"


class TestDessertArchitecture:
    """Test 5-layer stack model"""
    
    def test_architecture_completeness(self):
        """All 5 layers must be present"""
        complete = DessertArchitecture(
            base="shortcrust",
            core="custard",
            contrast="brittle",
            lift="citrus",
            finish="cold_dairy"
        )
        
        is_complete, issues = complete.is_complete()
        assert is_complete
        assert len(issues) == 0
    
    def test_incomplete_architecture_fails(self):
        """Missing layers are flagged"""
        incomplete = DessertArchitecture(
            base="shortcrust",
            core="",
            contrast="brittle",
            lift="",
            finish="cold_dairy"
        )
        
        is_complete, issues = incomplete.is_complete()
        assert not is_complete
        assert len(issues) >= 2  # core and lift missing


class TestTextureSequence:
    """Test texture phase validation"""
    
    def test_valid_texture_sequence(self):
        """Distinct phases pass validation"""
        texture = TextureSequence(
            initial_bite="crisp",
            mid_chew="creamy",
            finish="clean"
        )
        
        is_valid, issues = texture.validate_sequence()
        assert is_valid
        assert len(issues) == 0
    
    def test_duplicate_phases_fail(self):
        """Duplicate textures are rejected"""
        texture = TextureSequence(
            initial_bite="creamy",
            mid_chew="creamy",
            finish="clean"
        )
        
        is_valid, issues = texture.validate_sequence()
        assert not is_valid
        assert len(issues) > 0


class TestDeliveryConstraints:
    """Test delivery-safe dessert generation"""
    
    def test_delivery_filters_structures(self):
        """Delivery constraints limit structure choices"""
        constraints = DessertConstraints(
            prep_complexity=PrepComplexity.LOW,
            hold_time_minutes=30,
            equipment=["freezer"],
            dietary=[],
            delivery_safe=True
        )
        
        viable = constraints.filter_structures()
        
        # Delivery-safe structures only
        assert StructureClass.SET_CUSTARD in viable or StructureClass.GANACHE in viable
        
        # Laminated pastry not viable for delivery
        assert StructureClass.LAMINATED_PASTRY not in viable
    
    def test_delivery_dessert_generation(self, engine, basic_menu_context):
        """Delivery desserts survive transit"""
        delivery_constraints = DessertConstraints(
            prep_complexity=PrepComplexity.LOW,
            hold_time_minutes=30,
            equipment=["freezer"],
            dietary=[],
            delivery_safe=True
        )
        
        dessert = engine.generate_dessert(
            function=DessertFunction.SIGNATURE_MEMORY,
            menu_context=basic_menu_context,
            constraints=delivery_constraints
        )
        
        assert "DELIVERY SAFE" in " ".join(dessert.execution_notes)


class TestPastryRatios:
    """Test ratio validation"""
    
    def test_valid_custard_ratio(self, engine):
        """Canonical custard ratio passes"""
        ratio = {"liquid": 100, "egg": 10, "sugar": 15}
        validation = engine.validate_ratio(StructureClass.SET_CUSTARD, ratio)
        
        assert validation["valid"]
        assert len(validation["issues"]) == 0
    
    def test_invalid_custard_ratio(self, engine):
        """Out-of-tolerance custard fails"""
        ratio = {"liquid": 100, "egg": 25, "sugar": 15}  # Too much egg
        validation = engine.validate_ratio(StructureClass.SET_CUSTARD, ratio)
        
        assert not validation["valid"]
        assert len(validation["issues"]) > 0
        assert any("egg" in issue for issue in validation["issues"])
    
    def test_missing_component_fails(self, engine):
        """Missing required components flagged"""
        ratio = {"liquid": 100, "sugar": 15}  # Missing egg
        validation = engine.validate_ratio(StructureClass.SET_CUSTARD, ratio)
        
        assert not validation["valid"]
        assert any("egg" in issue.lower() for issue in validation["issues"])
    
    def test_shortcrust_ratio_validation(self, engine):
        """Shortcrust ratio validation works"""
        valid_ratio = {"flour": 100, "fat": 50, "liquid": 25}
        validation = engine.validate_ratio(StructureClass.SHORTCRUST_TART, valid_ratio)
        
        assert validation["valid"]


class TestFailureDiagnosis:
    """Test dessert failure diagnosis"""
    
    def test_grainy_custard_diagnosis(self, engine):
        """Grainy custard diagnosed as overheating"""
        diagnosis = engine.diagnose_dessert_failure("grainy", StructureClass.SET_CUSTARD)
        
        assert diagnosis["symptom"] == "grainy"
        assert diagnosis["likely_cause"] == "overheat"
        assert diagnosis["ratio_check_required"]
    
    def test_split_ganache_diagnosis(self, engine):
        """Split ganache diagnosed as temp mismatch"""
        diagnosis = engine.diagnose_dessert_failure("split", StructureClass.GANACHE)
        
        assert diagnosis["symptom"] == "split"
        assert "temp" in diagnosis["likely_cause"]
    
    def test_cloying_dessert_diagnosis(self, engine):
        """Cloying desserts need acid/bitter"""
        diagnosis = engine.diagnose_dessert_failure("cloying", StructureClass.GANACHE)
        
        assert diagnosis["likely_cause"] == "missing_acid_or_bitter"
        assert "acid" in diagnosis["fix"].lower() or "bitter" in diagnosis["fix"].lower()


class TestDessertScoring:
    """Test dessert scoring system"""
    
    def test_perfect_dessert_scores_high(self, engine, basic_menu_context, basic_constraints):
        """Well-designed dessert scores >70"""
        dessert = engine.generate_dessert(
            function=DessertFunction.PALATE_RESET,
            menu_context=basic_menu_context,
            constraints=basic_constraints
        )
        
        total_score = dessert.get_total_score()
        assert total_score >= 70
    
    def test_scoring_dimensions(self, engine, basic_menu_context, basic_constraints):
        """All 7 dimensions are scored"""
        dessert = engine.generate_dessert(
            function=DessertFunction.TEXTURAL_PLAY,
            menu_context=basic_menu_context,
            constraints=basic_constraints
        )
        
        scores = dessert.calculate_score()
        
        expected_dimensions = [
            "structure",
            "balance",
            "sweetness_restraint",
            "texture_sequence",
            "temperature_logic",
            "menu_fit",
            "memory_clarity"
        ]
        
        for dimension in expected_dimensions:
            assert dimension in scores
            assert 0 <= scores[dimension] <= 100
    
    def test_low_sweetness_scores_higher(self, engine, basic_menu_context, basic_constraints):
        """Lower sweetness scores higher on restraint"""
        dessert_low = engine.generate_dessert(
            function=DessertFunction.PALATE_RESET,  # Sweetness 4
            menu_context=basic_menu_context,
            constraints=basic_constraints
        )
        
        dessert_high = engine.generate_dessert(
            function=DessertFunction.SIGNATURE_MEMORY,  # Sweetness 6
            menu_context=basic_menu_context,
            constraints=basic_constraints
        )
        
        scores_low = dessert_low.calculate_score()
        scores_high = dessert_high.calculate_score()
        
        assert scores_low["sweetness_restraint"] >= scores_high["sweetness_restraint"]


class TestTemperatureLogic:
    """Test temperature role assignment"""
    
    def test_warm_requires_acid(self, engine):
        """Warm desserts must have acid"""
        menu_ctx = MenuContext(
            dominant_traits=["balanced"],
            cuisine_anchors=[],
            service_style=ServiceStyle.A_LA_CARTE
        )
        
        constraints = DessertConstraints(
            prep_complexity=PrepComplexity.MEDIUM,
            hold_time_minutes=60,
            equipment=["oven"],
            dietary=[],
            delivery_safe=False
        )
        
        dessert = engine.generate_dessert(
            function=DessertFunction.EMOTIONAL_CLOSE,  # Often warm
            menu_context=menu_ctx,
            constraints=constraints
        )
        
        if TemperatureRole.WARM in dessert.temperature_roles:
            assert dessert.counterweights.acid
    
    def test_cold_requires_aroma(self, engine, basic_menu_context, basic_constraints):
        """Cold desserts need aromatic elements"""
        dessert = engine.generate_dessert(
            function=DessertFunction.PALATE_RESET,  # Always cold
            menu_context=basic_menu_context,
            constraints=basic_constraints
        )
        
        assert TemperatureRole.COLD in dessert.temperature_roles
        # Aroma comes from acid (citrus) or finish layer
        assert dessert.counterweights.acid or dessert.architecture.lift


class TestEquipmentFiltering:
    """Test equipment constraint filtering"""
    
    def test_no_oven_filters_structures(self):
        """No oven removes baked structures"""
        constraints = DessertConstraints(
            prep_complexity=PrepComplexity.LOW,
            hold_time_minutes=60,
            equipment=["freezer"],  # No oven
            dietary=[],
            delivery_safe=False
        )
        
        viable = constraints.filter_structures()
        
        assert StructureClass.SHORTCRUST_TART not in viable
        assert StructureClass.CHOUX not in viable
    
    def test_no_freezer_removes_frozen(self):
        """No freezer removes frozen elements"""
        constraints = DessertConstraints(
            prep_complexity=PrepComplexity.LOW,
            hold_time_minutes=60,
            equipment=["oven"],  # No freezer
            dietary=[],
            delivery_safe=False
        )
        
        viable = constraints.filter_structures()
        
        assert StructureClass.FROZEN_ELEMENT not in viable


class TestComplexityFiltering:
    """Test prep complexity filtering"""
    
    def test_low_complexity_removes_laminated(self):
        """Low complexity removes laminated dough"""
        constraints = DessertConstraints(
            prep_complexity=PrepComplexity.LOW,
            hold_time_minutes=60,
            equipment=["oven", "freezer"],
            dietary=[],
            delivery_safe=False
        )
        
        viable = constraints.filter_structures()
        
        assert StructureClass.LAMINATED_PASTRY not in viable
