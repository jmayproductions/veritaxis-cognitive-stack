"""
YES_CHEF Decision Trees - Fix My Dish (Savory)
Deterministic diagnostic logic for savory dish failures.
"""

from typing import List, Dict, Optional
from core.schemas.recipe import Diagnosis, FixAction, FixRecommendation
from core.schemas.canon import FixHierarchyLayer, CuisineAnchor, Technique
from core.schemas.errors import FailureSeverity
from core.canon.interpretations import get_taste_interpretation


class SavoryDishDiagnosisTree:
    """
    Implements the 5-tier diagnosis hierarchy for savory dishes:
    TECHNIQUE → BALANCE → TEXTURE → AROMA → SEASONING
    """
    
    def __init__(self):
        """Initialize diagnosis tree."""
        self.current_diagnosis = None
    
    def diagnose(
        self,
        symptom_set: List[str],
        cuisine_anchor: CuisineAnchor,
        cooking_method: Optional[Technique] = None,
        available_ingredients: Optional[List[str]] = None
    ) -> FixRecommendation:
        """
        Run full diagnostic tree evaluation.
        
        Args:
            symptom_set: List of symptoms (flat, too_heavy, too_sharp, muddy, dry, boring)
            cuisine_anchor: Cuisine context for interpretation
            cooking_method: Optional cooking technique used
            available_ingredients: Optional list of available ingredients
        
        Returns:
            Complete fix recommendation with diagnosis and actions
        """
        
        if not symptom_set:
            raise ValueError("symptom_set cannot be empty")
        
        # Stage 1: Technique Check
        result = self._check_technique(symptom_set, cooking_method)
        if result:
            return result
        
        # Stage 2: Balance Check
        result = self._check_balance(symptom_set, cuisine_anchor)
        if result:
            return result
        
        # Stage 3: Texture Check
        result = self._check_texture(symptom_set)
        if result:
            return result
        
        # Stage 4: Aroma Check
        result = self._check_aroma(symptom_set)
        if result:
            return result
        
        # Stage 5: Seasoning Check
        return self._check_seasoning(symptom_set)
    
    def _check_technique(
        self,
        symptom_set: List[str],
        cooking_method: Optional[Technique]
    ) -> Optional[FixRecommendation]:
        """Stage 1: Check for technique failures."""
        
        if "undercooked" in symptom_set:
            return FixRecommendation(
                diagnosis=Diagnosis(
                    failure_layer="technique",
                    failure_type="undercooked",
                    root_cause="insufficient_heat_or_time",
                    investigation_complete=True
                ),
                primary_fix=FixAction(
                    action_type="adjust_technique",
                    target="continue_cooking",
                    specific_options=["until_internal_temp_reached"],
                    dosage="until_done",
                    urgency="immediate"
                ),
                forbidden_actions=["add_salt", "add_sauce", "add_seasoning"],
                explanation="Technique failure must be fixed before addressing flavor. Continue cooking to proper temperature.",
                canon_rationale="Technique precedes all other fixes in the hierarchy"
            )
        
        if "overcooked" in symptom_set:
            return FixRecommendation(
                diagnosis=Diagnosis(
                    failure_layer="technique",
                    failure_type="overcooked",
                    root_cause="excess_heat_or_time",
                    investigation_complete=True
                ),
                primary_fix=FixAction(
                    action_type="add",
                    target="moisture_or_fat",
                    specific_options=["pan_sauce", "broth_splash", "compound_butter"],
                    dosage="moderate",
                    urgency="immediate"
                ),
                forbidden_actions=["continue_cooking", "add_salt"],
                explanation="Overcooked protein needs moisture restoration. Add liquid/fat to compensate for moisture loss.",
                canon_rationale="Rehydration addresses structural damage from overcooking"
            )
        
        # Check for browning issues with applicable techniques
        if {"flat", "boring"}.intersection(set(symptom_set)) and cooking_method:
            if cooking_method in [Technique.SAUTE, Technique.GRILL, Technique.ROAST, Technique.PAN_FRY]:
                return FixRecommendation(
                    diagnosis=Diagnosis(
                        failure_layer="technique",
                        failure_type="wrong_method",
                        root_cause="insufficient_browning",
                        investigation_complete=True
                    ),
                    primary_fix=FixAction(
                        action_type="adjust_technique",
                        target="increase_heat_or_sear_time",
                        specific_options=["increase_heat", "extend_sear"],
                        urgency="immediate"
                    ),
                    forbidden_actions=["add_salt", "add_sauce"],
                    explanation="Flavor is missing because Maillard reaction didn't occur. Increase heat or sear time.",
                    canon_rationale="Browning creates depth that cannot be added afterwards"
                )
        
        return None
    
    def _check_balance(
        self,
        symptom_set: List[str],
        cuisine_anchor: CuisineAnchor
    ) -> Optional[FixRecommendation]:
        """Stage 2: Check for balance failures."""
        
        if "flat" in symptom_set:
            # Cuisine-specific acid recommendations
            if cuisine_anchor == CuisineAnchor.THAI:
                acid_options = ["lime", "tamarind"]
            elif cuisine_anchor == CuisineAnchor.MEXICAN:
                acid_options = ["lime", "vinegar", "tomatillo"]
            elif cuisine_anchor == CuisineAnchor.GREEK:
                acid_options = ["lemon"]
            else:
                acid_options = ["lemon", "vinegar", "wine"]
            
            return FixRecommendation(
                diagnosis=Diagnosis(
                    failure_layer="balance",
                    failure_type="too_flat",
                    root_cause="missing_acid_or_bitter",
                    investigation_complete=True
                ),
                primary_fix=FixAction(
                    action_type="add",
                    target="acid",
                    specific_options=acid_options,
                    dosage="micro",
                    urgency="immediate"
                ),
                secondary_fix=FixAction(
                    action_type="add",
                    target="bitter",
                    specific_options=["herbs", "greens"],
                    dosage="small"
                ),
                forbidden_actions=["add_salt_first", "add_fat", "add_sugar"],
                explanation="Flatness comes from missing acid or bitter. Add acid in micro amounts to lift the dish.",
                canon_rationale=f"{cuisine_anchor.value} cuisine uses acid to create clarity and brightness"
            )
        
        if "too_heavy" in symptom_set:
            return FixRecommendation(
                diagnosis=Diagnosis(
                    failure_layer="balance",
                    failure_type="too_heavy",
                    root_cause="excess_fat_or_umami",
                    investigation_complete=True
                ),
                primary_fix=FixAction(
                    action_type="add",
                    target="acid",
                    specific_options=["citrus", "vinegar", "pickle"],
                    dosage="small",
                    urgency="immediate"
                ),
                secondary_fix=FixAction(
                    action_type="add",
                    target="freshness",
                    specific_options=["raw_herbs", "crisp_vegetable"],
                    dosage="moderate"
                ),
                forbidden_actions=["add_fat", "add_salt", "add_cream", "add_cheese"],
                explanation="Acid cuts through fat and restores balance. Add brightness without adding more richness.",
                canon_rationale="Italian and French canon: subtract or counterbalance before adding"
            )
        
        if "too_sharp" in symptom_set:
            return FixRecommendation(
                diagnosis=Diagnosis(
                    failure_layer="balance",
                    failure_type="too_sharp",
                    root_cause="acid_or_heat_dominance",
                    investigation_complete=True
                ),
                primary_fix=FixAction(
                    action_type="add",
                    target="fat",
                    specific_options=["butter", "cream", "olive_oil"],
                    dosage="small",
                    urgency="immediate"
                ),
                secondary_fix=FixAction(
                    action_type="add",
                    target="sweet",
                    specific_options=["honey", "sugar_pinch"],
                    dosage="micro"
                ),
                forbidden_actions=["add_acid", "add_vinegar", "add_citrus"],
                explanation="Fat softens sharpness. Add in small amounts to round out aggressive flavors.",
                canon_rationale="Fat bridges and mellows sharp elements"
            )
        
        if "unbalanced" in symptom_set or "muddy" in symptom_set:
            return FixRecommendation(
                diagnosis=Diagnosis(
                    failure_layer="balance",
                    failure_type="unbalanced",
                    root_cause="single_axis_dominance",
                    investigation_complete=True
                ),
                primary_fix=FixAction(
                    action_type="add",
                    target="counterweight",
                    specific_options=["identify_dominant_axis_and_counter"],
                    urgency="normal"
                ),
                forbidden_actions=["add_more_of_dominant_axis"],
                explanation="Dish has one dominant flavor that needs counterbalancing. Add opposite on taste spectrum.",
                canon_rationale="Balance requires opposition, not amplification"
            )
        
        return None
    
    def _check_texture(
        self,
        symptom_set: List[str]
    ) -> Optional[FixRecommendation]:
        """Stage 3: Check for texture failures."""
        
        if "mushy" in symptom_set or "one_note" in symptom_set:
            return FixRecommendation(
                diagnosis=Diagnosis(
                    failure_layer="texture",
                    failure_type="mushy" if "mushy" in symptom_set else "one_note",
                    root_cause="no_structural_contrast",
                    investigation_complete=True
                ),
                primary_fix=FixAction(
                    action_type="add",
                    target="crisp_element",
                    specific_options=["toasted_nuts", "crispy_shallots", "breadcrumbs", "raw_vegetable"],
                    dosage="moderate",
                    urgency="normal"
                ),
                forbidden_actions=["add_more_sauce", "add_liquid"],
                explanation="Add textural contrast with crisp or crunchy element. Texture contrast is as important as flavor.",
                canon_rationale="Chinese canon emphasizes texture; contrast creates interest"
            )
        
        if "dry" in symptom_set:
            return FixRecommendation(
                diagnosis=Diagnosis(
                    failure_layer="texture",
                    failure_type="dry_mouthfeel",
                    root_cause="insufficient_lubrication",
                    investigation_complete=True
                ),
                primary_fix=FixAction(
                    action_type="add",
                    target="fat_or_liquid",
                    specific_options=["sauce", "broth", "oil_drizzle"],
                    dosage="moderate",
                    urgency="immediate"
                ),
                forbidden_actions=["add_salt_without_liquid"],
                explanation="Dry mouthfeel needs lubrication. Add sauce or oil to coat and moisten.",
                canon_rationale="Fat provides mouthfeel and carries flavor"
            )
        
        return None
    
    def _check_aroma(
        self,
        symptom_set: List[str]
    ) -> Optional[FixRecommendation]:
        """Stage 4: Check for aroma failures."""
        
        if "boring" in symptom_set:
            return FixRecommendation(
                diagnosis=Diagnosis(
                    failure_layer="aroma",
                    failure_type="boring",
                    root_cause="missing_aromatic_finish",
                    investigation_complete=True
                ),
                primary_fix=FixAction(
                    action_type="add",
                    target="aromatics_late",
                    specific_options=["fresh_herbs", "citrus_zest", "spice_bloom"],
                    dosage="small",
                    urgency="normal"
                ),
                forbidden_actions=["add_dried_herbs_now", "overcook_aromatics"],
                explanation="Aromatics added at finish provide lift and interest. Add fresh herbs or citrus zest.",
                canon_rationale="Thai and Mexican canon: fresh aromatics at end preserve brightness"
            )
        
        if "harsh" in symptom_set:
            return FixRecommendation(
                diagnosis=Diagnosis(
                    failure_layer="aroma",
                    failure_type="harsh",
                    root_cause="aromatic_imbalance",
                    investigation_complete=True
                ),
                primary_fix=FixAction(
                    action_type="add",
                    target="fat_or_time",
                    specific_options=["butter", "simmer_longer"],
                    dosage="small"
                ),
                forbidden_actions=["add_more_spice", "add_raw_aromatics"],
                explanation="Harsh aromatics need mellowing. Add fat or simmer longer to round out.",
                canon_rationale="Time and fat integrate harsh aromatics"
            )
        
        return None
    
    def _check_seasoning(
        self,
        symptom_set: List[str]
    ) -> FixRecommendation:
        """Stage 5: Final check for seasoning (only reached if all other stages passed)."""
        
        return FixRecommendation(
            diagnosis=Diagnosis(
                failure_layer="seasoning",
                failure_type="underseasoned",
                root_cause="final_salt_or_pepper_missing",
                investigation_complete=True
            ),
            primary_fix=FixAction(
                action_type="add",
                target="finishing_salt",
                specific_options=["flaky_salt", "finishing_brine"],
                dosage="micro",
                urgency="normal"
            ),
            forbidden_actions=["oversalt", "table_salt_dump"],
            explanation="All other elements are correct, needs final seasoning adjustment. Add finishing salt in micro amounts.",
            canon_rationale="Seasoning is the final layer, never the first fix"
        )
