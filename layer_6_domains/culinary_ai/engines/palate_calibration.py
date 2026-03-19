"""
YES_CHEF Palate Calibration Engine
Cuisine-aware taste preference profiling system
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
from enum import Enum
import json
from pathlib import Path


class TasteAxis(Enum):
    """Core taste axes for calibration"""
    ACID = "acid"
    SWEET = "sweet"
    SALT = "salt"
    HEAT = "heat"
    UMAMI = "umami"
    FAT = "fat"
    BITTER = "bitter"
    AROMATIC_INTENSITY = "aromatic_intensity"
    FUNK = "funk"
    TEXTURE_CONTRAST = "texture_contrast"


class CuisineType(Enum):
    """Supported cuisines for context-aware calibration"""
    FRENCH = "french"
    ITALIAN = "italian"
    CHINESE = "chinese"
    MEXICAN = "mexican"
    THAI = "thai"
    GREEK = "greek"
    TURKISH = "turkish"
    JAPANESE = "japanese"
    INDIAN = "indian"
    GENERAL = "general"


@dataclass
class TastePreference:
    """Individual taste axis preference"""
    axis: TasteAxis
    preference_score: float  # 0-10, where 5 is neutral
    tolerance_min: float  # Minimum acceptable (0-10)
    tolerance_max: float  # Maximum acceptable (0-10)
    notes: Optional[str] = None
    
    def is_within_tolerance(self, value: float) -> bool:
        """Check if a value is within tolerance range"""
        return self.tolerance_min <= value <= self.tolerance_max
    
    def get_adjustment_direction(self, current_value: float) -> str:
        """Determine if adjustment needed and direction"""
        if current_value < self.tolerance_min:
            return "increase"
        elif current_value > self.tolerance_max:
            return "decrease"
        else:
            return "acceptable"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'axis': self.axis.value,
            'preference_score': self.preference_score,
            'tolerance_min': self.tolerance_min,
            'tolerance_max': self.tolerance_max,
            'notes': self.notes
        }


@dataclass
class CuisineAcidProfile:
    """How acid works in a specific cuisine"""
    required: bool
    expression_options: List[str]
    softening_methods: List[str]
    removal_allowed: bool
    role: str  # "structural", "brightener", "contrast", etc.
    late_stage: bool = False  # Added late in cooking


@dataclass
class CuisineTasteRules:
    """Taste rules for a specific cuisine"""
    cuisine: CuisineType
    acid_profile: CuisineAcidProfile
    heat_required: bool
    heat_character_required: bool
    fat_role: str  # "binder", "flavor_carrier", "texture"
    balance_philosophy: str  # "simultaneous", "layered", "restraint"
    technique_priority: bool
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'cuisine': self.cuisine.value,
            'acid_profile': {
                'required': self.acid_profile.required,
                'expression_options': self.acid_profile.expression_options,
                'softening_methods': self.acid_profile.softening_methods,
                'removal_allowed': self.acid_profile.removal_allowed,
                'role': self.acid_profile.role,
                'late_stage': self.acid_profile.late_stage
            },
            'heat_required': self.heat_required,
            'heat_character_required': self.heat_character_required,
            'fat_role': self.fat_role,
            'balance_philosophy': self.balance_philosophy,
            'technique_priority': self.technique_priority
        }


@dataclass
class PalateProfile:
    """Complete palate profile for a user"""
    profile_id: str
    taste_preferences: Dict[TasteAxis, TastePreference]
    comfort_vs_adventure: float  # 0-10, where 0 is comfort, 10 is adventure
    balance_tolerance: str  # "tight", "moderate", "chaotic"
    style_preference: str  # "clean", "indulgent", "rustic", "refined"
    cuisine_experience: Dict[CuisineType, str]  # "novice", "familiar", "expert"
    
    def get_preference(self, axis: TasteAxis) -> Optional[TastePreference]:
        """Get preference for a taste axis"""
        return self.taste_preferences.get(axis)
    
    def get_cuisine_adjusted_preference(self, axis: TasteAxis, 
                                       cuisine: CuisineType,
                                       cuisine_rules: CuisineTasteRules) -> Dict[str, Any]:
        """
        Get preference adjusted for cuisine context.
        This is the MAGIC - same person, different cuisine rules.
        """
        base_pref = self.get_preference(axis)
        if not base_pref:
            return {'error': 'No preference found for axis'}
        
        # Check if cuisine requires this taste element
        adjustment = {
            'base_preference': base_pref.preference_score,
            'tolerance_range': [base_pref.tolerance_min, base_pref.tolerance_max],
            'cuisine': cuisine.value,
            'adjustment_needed': False,
            'strategy': 'use_as_is'
        }
        
        # Special handling for acid (most common conflict point)
        if axis == TasteAxis.ACID:
            acid_profile = cuisine_rules.acid_profile
            
            if acid_profile.required:
                if base_pref.preference_score < 5:  # User dislikes acid
                    adjustment['adjustment_needed'] = True
                    adjustment['strategy'] = 'soften_expression'
                    adjustment['explanation'] = (
                        f"This cuisine requires acid, but we'll use "
                        f"{', '.join(acid_profile.expression_options[:2])} "
                        f"and balance with {', '.join(acid_profile.softening_methods[:2])}"
                    )
                    adjustment['softening_methods'] = acid_profile.softening_methods
                else:
                    adjustment['strategy'] = 'full_expression'
                    adjustment['explanation'] = f"Use {', '.join(acid_profile.expression_options[:2])}"
            else:
                # Acid is optional
                if base_pref.preference_score < 4:
                    adjustment['strategy'] = 'minimize'
                    adjustment['explanation'] = "Acid is optional here, keeping it minimal"
        
        # Heat handling
        elif axis == TasteAxis.HEAT:
            if cuisine_rules.heat_required:
                if base_pref.preference_score < 4:
                    adjustment['adjustment_needed'] = True
                    adjustment['strategy'] = 'mild_aromatics'
                    adjustment['explanation'] = (
                        "Heat is important here, using aromatic chilis for "
                        "flavor without intensity"
                    )
                elif cuisine_rules.heat_character_required:
                    adjustment['strategy'] = 'character_focus'
                    adjustment['explanation'] = (
                        "Using chilis for character (smoky, fruity, earthy) "
                        "more than pure heat"
                    )
        
        return adjustment
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'profile_id': self.profile_id,
            'taste_preferences': {
                axis.value: pref.to_dict() 
                for axis, pref in self.taste_preferences.items()
            },
            'comfort_vs_adventure': self.comfort_vs_adventure,
            'balance_tolerance': self.balance_tolerance,
            'style_preference': self.style_preference,
            'cuisine_experience': {
                cuisine.value: exp 
                for cuisine, exp in self.cuisine_experience.items()
            }
        }


class CalibrationQuestion:
    """A calibration question for palate profiling"""
    
    def __init__(self, question_id: str, question_text: str,
                 question_type: str, options: List[str],
                 target_axis: TasteAxis):
        self.question_id = question_id
        self.question_text = question_text
        self.question_type = question_type  # "forced_choice", "scale", "multi_select"
        self.options = options
        self.target_axis = target_axis
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'question_id': self.question_id,
            'question_text': self.question_text,
            'question_type': self.question_type,
            'options': self.options,
            'target_axis': self.target_axis.value
        }


class PalateCalibrationEngine:
    """
    Main calibration engine for palate profiling.
    Builds taste preferences and applies cuisine-aware interpretation.
    """
    
    def __init__(self):
        self.cuisine_rules = self._initialize_cuisine_rules()
        self.calibration_questions = self._initialize_questions()
        self.profiles: Dict[str, PalateProfile] = {}
    
    def _initialize_cuisine_rules(self) -> Dict[CuisineType, CuisineTasteRules]:
        """Initialize cuisine-specific taste rules"""
        return {
            CuisineType.THAI: CuisineTasteRules(
                cuisine=CuisineType.THAI,
                acid_profile=CuisineAcidProfile(
                    required=True,
                    expression_options=["lime", "tamarind", "green_mango", "fermentation"],
                    softening_methods=["sweetness", "herbs", "coconut_milk"],
                    removal_allowed=False,
                    role="structural",
                    late_stage=True
                ),
                heat_required=True,
                heat_character_required=True,
                fat_role="texture",
                balance_philosophy="simultaneous",
                technique_priority=False
            ),
            
            CuisineType.FRENCH: CuisineTasteRules(
                cuisine=CuisineType.FRENCH,
                acid_profile=CuisineAcidProfile(
                    required=False,  # Conditional
                    expression_options=["wine", "vinegar", "lemon"],
                    softening_methods=["reduction", "emulsion", "butter"],
                    removal_allowed=False,
                    role="brightener",
                    late_stage=False
                ),
                heat_required=False,
                heat_character_required=False,
                fat_role="binder",
                balance_philosophy="restraint",
                technique_priority=True
            ),
            
            CuisineType.ITALIAN: CuisineTasteRules(
                cuisine=CuisineType.ITALIAN,
                acid_profile=CuisineAcidProfile(
                    required=False,  # Conditional
                    expression_options=["tomato", "wine", "citrus"],
                    softening_methods=["time", "fat", "herbs"],
                    removal_allowed=False,
                    role="clarity",
                    late_stage=False
                ),
                heat_required=False,
                heat_character_required=False,
                fat_role="flavor_carrier",
                balance_philosophy="restraint",
                technique_priority=False
            ),
            
            CuisineType.MEXICAN: CuisineTasteRules(
                cuisine=CuisineType.MEXICAN,
                acid_profile=CuisineAcidProfile(
                    required=True,
                    expression_options=["lime", "vinegar", "tomatillo", "fermentation"],
                    softening_methods=["time", "fat", "masa"],
                    removal_allowed=False,
                    role="structural",
                    late_stage=True
                ),
                heat_required=True,
                heat_character_required=True,
                fat_role="texture",
                balance_philosophy="layered",
                technique_priority=False
            ),
            
            CuisineType.CHINESE: CuisineTasteRules(
                cuisine=CuisineType.CHINESE,
                acid_profile=CuisineAcidProfile(
                    required=False,
                    expression_options=["black_vinegar", "rice_vinegar", "citrus"],
                    softening_methods=["aromatics", "sugar", "soy"],
                    removal_allowed=True,
                    role="contrast",
                    late_stage=False
                ),
                heat_required=False,
                heat_character_required=False,
                fat_role="heat_transfer",
                balance_philosophy="layered",
                technique_priority=True
            ),
            
            CuisineType.GREEK: CuisineTasteRules(
                cuisine=CuisineType.GREEK,
                acid_profile=CuisineAcidProfile(
                    required=True,
                    expression_options=["lemon"],
                    softening_methods=["olive_oil", "herbs"],
                    removal_allowed=False,
                    role="structural",
                    late_stage=True
                ),
                heat_required=False,
                heat_character_required=False,
                fat_role="flavor_carrier",
                balance_philosophy="restraint",
                technique_priority=False
            ),
            
            CuisineType.TURKISH: CuisineTasteRules(
                cuisine=CuisineType.TURKISH,
                acid_profile=CuisineAcidProfile(
                    required=False,
                    expression_options=["sumac", "yogurt", "pomegranate"],
                    softening_methods=["yogurt", "tahini"],
                    removal_allowed=True,
                    role="cooling",
                    late_stage=False
                ),
                heat_required=False,
                heat_character_required=False,
                fat_role="flavor_carrier",
                balance_philosophy="layered",
                technique_priority=False
            )
        }
    
    def _initialize_questions(self) -> List[CalibrationQuestion]:
        """Initialize calibration questions"""
        return [
            # Acid questions
            CalibrationQuestion(
                "acid_01",
                "Which do you enjoy more?",
                "forced_choice",
                ["Lemon vinaigrette", "Cream-based dressing"],
                TasteAxis.ACID
            ),
            CalibrationQuestion(
                "acid_02",
                "Rate pickled vegetables (0=dislike, 10=love)",
                "scale",
                [],
                TasteAxis.ACID
            ),
            CalibrationQuestion(
                "acid_03",
                "How do you feel about dishes with lime or lemon squeezed on top?",
                "forced_choice",
                ["Essential", "Nice sometimes", "Can skip it", "Prefer without"],
                TasteAxis.ACID
            ),
            
            # Heat questions
            CalibrationQuestion(
                "heat_01",
                "Your spice tolerance:",
                "scale",
                [],
                TasteAxis.HEAT
            ),
            CalibrationQuestion(
                "heat_02",
                "When food has chili, you prefer:",
                "forced_choice",
                ["Just flavor, minimal heat", "Noticeable warmth", "Proper burn", "Challenge level"],
                TasteAxis.HEAT
            ),
            
            # Fat questions
            CalibrationQuestion(
                "fat_01",
                "Rich, butter-heavy sauces:",
                "forced_choice",
                ["Love them", "Enjoy in moderation", "Too heavy", "Avoid"],
                TasteAxis.FAT
            ),
            
            # Umami questions
            CalibrationQuestion(
                "umami_01",
                "Rate: Parmesan cheese, soy sauce, mushrooms, anchovies",
                "scale",
                [],
                TasteAxis.UMAMI
            ),
            
            # General tolerance
            CalibrationQuestion(
                "tolerance_01",
                "When food feels 'too much,' what's usually the problem?",
                "multi_select",
                ["Acid/sourness", "Fat/richness", "Heat/spice", "Sweetness", "Salt"],
                TasteAxis.SALT  # General question
            )
        ]
    
    def start_calibration(self, profile_id: str) -> List[Dict[str, Any]]:
        """Start calibration process, return first batch of questions"""
        return [q.to_dict() for q in self.calibration_questions[:5]]
    
    def process_responses(self, profile_id: str, 
                         responses: Dict[str, Any]) -> PalateProfile:
        """Process calibration responses and create palate profile"""
        
        # Initialize taste preferences
        taste_preferences = {}
        
        # Process acid responses
        acid_score = self._calculate_axis_score(responses, TasteAxis.ACID)
        taste_preferences[TasteAxis.ACID] = TastePreference(
            axis=TasteAxis.ACID,
            preference_score=acid_score,
            tolerance_min=max(0, acid_score - 2),
            tolerance_max=min(10, acid_score + 2)
        )
        
        # Process heat responses
        heat_score = self._calculate_axis_score(responses, TasteAxis.HEAT)
        taste_preferences[TasteAxis.HEAT] = TastePreference(
            axis=TasteAxis.HEAT,
            preference_score=heat_score,
            tolerance_min=max(0, heat_score - 1.5),
            tolerance_max=min(10, heat_score + 2.5)
        )
        
        # Process fat responses
        fat_score = self._calculate_axis_score(responses, TasteAxis.FAT)
        taste_preferences[TasteAxis.FAT] = TastePreference(
            axis=TasteAxis.FAT,
            preference_score=fat_score,
            tolerance_min=max(0, fat_score - 2),
            tolerance_max=min(10, fat_score + 2)
        )
        
        # Create profile
        profile = PalateProfile(
            profile_id=profile_id,
            taste_preferences=taste_preferences,
            comfort_vs_adventure=5.0,  # Default, can be calibrated later
            balance_tolerance="moderate",
            style_preference="clean",
            cuisine_experience={}
        )
        
        self.profiles[profile_id] = profile
        return profile
    
    def _calculate_axis_score(self, responses: Dict[str, Any], 
                             axis: TasteAxis) -> float:
        """Calculate preference score for an axis from responses"""
        # Simple scoring logic - in production this would be more sophisticated
        axis_responses = [
            v for k, v in responses.items() 
            if k.startswith(axis.value)
        ]
        
        if not axis_responses:
            return 5.0  # Neutral default
        
        # Average the responses (assuming 0-10 scale)
        numeric_responses = []
        for response in axis_responses:
            if isinstance(response, (int, float)):
                numeric_responses.append(response)
            elif isinstance(response, str):
                # Map text responses to scores
                mapping = {
                    "love them": 9,
                    "enjoy in moderation": 6,
                    "too heavy": 3,
                    "avoid": 1,
                    "essential": 9,
                    "nice sometimes": 6,
                    "can skip it": 4,
                    "prefer without": 2
                }
                numeric_responses.append(mapping.get(response.lower(), 5))
        
        return sum(numeric_responses) / len(numeric_responses) if numeric_responses else 5.0
    
    def get_cuisine_adjusted_recommendation(self, profile_id: str,
                                           cuisine: CuisineType,
                                           dish_characteristics: Dict[str, float]) -> Dict[str, Any]:
        """
        Get recommendations adjusted for cuisine and user preferences.
        This is where the magic happens.
        """
        profile = self.profiles.get(profile_id)
        if not profile:
            return {'error': 'Profile not found'}
        
        cuisine_rules = self.cuisine_rules.get(cuisine)
        if not cuisine_rules:
            return {'error': 'Cuisine not supported'}
        
        recommendations = {
            'cuisine': cuisine.value,
            'adjustments': {},
            'explanation': []
        }
        
        # Check each taste axis
        for axis, current_value in dish_characteristics.items():
            axis_enum = TasteAxis(axis)
            adjustment = profile.get_cuisine_adjusted_preference(
                axis_enum, cuisine, cuisine_rules
            )
            recommendations['adjustments'][axis] = adjustment
            
            if adjustment.get('explanation'):
                recommendations['explanation'].append(adjustment['explanation'])
        
        return recommendations
    
    def save_profile(self, profile_id: str, file_path: str):
        """Save palate profile to JSON"""
        profile = self.profiles.get(profile_id)
        if not profile:
            raise ValueError(f"Profile {profile_id} not found")
        
        with open(file_path, 'w') as f:
            json.dump(profile.to_dict(), f, indent=2)
    
    def load_profile(self, file_path: str) -> PalateProfile:
        """Load palate profile from JSON"""
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        # Reconstruct profile (simplified)
        taste_preferences = {}
        for axis_name, pref_data in data['taste_preferences'].items():
            axis = TasteAxis(axis_name)
            taste_preferences[axis] = TastePreference(
                axis=axis,
                preference_score=pref_data['preference_score'],
                tolerance_min=pref_data['tolerance_min'],
                tolerance_max=pref_data['tolerance_max'],
                notes=pref_data.get('notes')
            )
        
        profile = PalateProfile(
            profile_id=data['profile_id'],
            taste_preferences=taste_preferences,
            comfort_vs_adventure=data['comfort_vs_adventure'],
            balance_tolerance=data['balance_tolerance'],
            style_preference=data['style_preference'],
            cuisine_experience={
                CuisineType(k): v 
                for k, v in data['cuisine_experience'].items()
            }
        )
        
        self.profiles[profile.profile_id] = profile
        return profile


def demo_calibration():
    """Demonstrate palate calibration"""
    print("\n" + "="*70)
    print("YES_CHEF PALATE CALIBRATION ENGINE DEMO".center(70))
    print("="*70 + "\n")
    
    engine = PalateCalibrationEngine()
    
    # Simulate calibration
    print("Starting calibration for user 'chef_demo'...")
    questions = engine.start_calibration("chef_demo")
    
    print(f"\nFirst 3 calibration questions:")
    for i, q in enumerate(questions[:3], 1):
        print(f"\n{i}. {q['question_text']}")
        if q['options']:
            for opt in q['options']:
                print(f"   - {opt}")
        print(f"   (Target axis: {q['target_axis']})")
    
    # Simulate responses
    print("\n" + "="*70)
    print("Processing simulated responses...")
    responses = {
        'acid_01': 'cream-based dressing',  # Lower acid preference
        'acid_02': 4,  # Low-moderate
        'acid_03': 'can skip it',
        'heat_01': 6,  # Moderate heat tolerance
        'heat_02': 'noticeable warmth',
        'fat_01': 'enjoy in moderation'
    }
    
    profile = engine.process_responses("chef_demo", responses)
    
    print("\nPalate Profile Created:")
    print(f"Profile ID: {profile.profile_id}")
    print(f"\nTaste Preferences:")
    for axis, pref in profile.taste_preferences.items():
        print(f"  {axis.value}:")
        print(f"    Preference: {pref.preference_score:.1f}/10")
        print(f"    Tolerance: {pref.tolerance_min:.1f} - {pref.tolerance_max:.1f}")
    
    # Test cuisine-aware adjustment
    print("\n" + "="*70)
    print("CUISINE-AWARE ADJUSTMENT TEST".center(70))
    print("="*70 + "\n")
    
    print("User has LOW acid preference (4/10)")
    print("\nTesting Thai cuisine (requires acid):")
    
    dish_chars = {
        'acid': 7.0,  # High acid dish
        'heat': 6.0,
        'fat': 5.0
    }
    
    recommendations = engine.get_cuisine_adjusted_recommendation(
        "chef_demo",
        CuisineType.THAI,
        dish_chars
    )
    
    print(f"\nRecommendations:")
    for explanation in recommendations['explanation']:
        print(f"  • {explanation}")
    
    print("\n" + "="*70)
    print("KEY INSIGHT:".center(70))
    print("="*70 + "\n")
    print("Same user preference, different cuisine rules = intelligent adjustment")
    print("User's low acid preference is RESPECTED but not blindly applied.")
    print("Thai cuisine REQUIRES acid, so we SOFTEN the expression, not remove it.")
    print("\nThis is how yes_chef teaches and guides, like a real chef.")


if __name__ == "__main__":
    demo_calibration()
