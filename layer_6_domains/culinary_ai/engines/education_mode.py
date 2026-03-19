"""
YES_CHEF Education Mode
Progressive skill building with technique mastery tracking
Teaches cooking as a system, not recipes
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Set
from enum import Enum
import json
from datetime import datetime


class SkillLevel(Enum):
    """Learner skill levels"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class TechniqueCategory(Enum):
    """Core technique categories"""
    HEAT_CONTROL = "heat_control"
    KNIFE_SKILLS = "knife_skills"
    SEASONING = "seasoning"
    SAUCE_WORK = "sauce_work"
    PROTEIN_COOKING = "protein_cooking"
    VEGETABLE_PREP = "vegetable_prep"
    FLAVOR_BUILDING = "flavor_building"
    PLATING = "plating"


class MasteryLevel(Enum):
    """Mastery progression"""
    UNKNOWN = 0
    EXPOSED = 1  # Seen it
    ATTEMPTED = 2  # Tried once
    PRACTICING = 3  # Inconsistent
    COMPETENT = 4  # Consistent
    MASTERED = 5  # Can teach others


@dataclass
class Technique:
    """A culinary technique"""
    name: str
    category: TechniqueCategory
    required_level: SkillLevel
    description: str
    key_principles: List[str]
    common_mistakes: List[str]
    success_indicators: List[str]
    prerequisites: List[str] = field(default_factory=list)
    practice_exercises: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'category': self.category.value,
            'required_level': self.required_level.value,
            'description': self.description,
            'key_principles': self.key_principles,
            'common_mistakes': self.common_mistakes,
            'success_indicators': self.success_indicators,
            'prerequisites': self.prerequisites,
            'practice_exercises': self.practice_exercises
        }


@dataclass
class LearnerProfile:
    """Tracks learner's progress"""
    name: str
    current_level: SkillLevel
    technique_mastery: Dict[str, MasteryLevel] = field(default_factory=dict)
    completed_exercises: List[str] = field(default_factory=list)
    common_failures: List[str] = field(default_factory=list)
    focus_areas: List[str] = field(default_factory=list)
    sessions_logged: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'current_level': self.current_level.value,
            'technique_mastery': {k: v.value for k, v in self.technique_mastery.items()},
            'completed_exercises': self.completed_exercises,
            'common_failures': self.common_failures,
            'focus_areas': self.focus_areas,
            'sessions_logged': self.sessions_logged
        }


@dataclass
class LearningPath:
    """Personalized learning sequence"""
    current_technique: str
    next_techniques: List[str]
    prerequisites_needed: List[str]
    estimated_sessions: int
    rationale: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'current_technique': self.current_technique,
            'next_techniques': self.next_techniques,
            'prerequisites_needed': self.prerequisites_needed,
            'estimated_sessions': self.estimated_sessions,
            'rationale': self.rationale
        }


class EducationEngine:
    """
    Progressive skill building system.
    Tracks mastery, identifies gaps, builds learning paths.
    """
    
    # Core technique library
    TECHNIQUE_LIBRARY = {
        'knife_grip': Technique(
            name='Proper Knife Grip',
            category=TechniqueCategory.KNIFE_SKILLS,
            required_level=SkillLevel.BEGINNER,
            description='Foundation of all knife work - pinch grip on blade',
            key_principles=[
                'Pinch blade between thumb and forefinger',
                'Remaining fingers wrap handle',
                'Control from the blade, not the handle',
                'Knife becomes extension of hand'
            ],
            common_mistakes=[
                'Holding only the handle',
                'Death grip - tension in hand',
                'Wrist does the work instead of elbow'
            ],
            success_indicators=[
                'Comfortable for 10+ minutes',
                'Blade tip stays on board',
                'Clean, consistent cuts'
            ],
            practice_exercises=[
                'Dice onions for 15 minutes',
                'Julienne carrots',
                'Chiffonade herbs'
            ]
        ),
        
        'pan_heat_control': Technique(
            name='Pan Heat Control',
            category=TechniqueCategory.HEAT_CONTROL,
            required_level=SkillLevel.BEGINNER,
            description='Managing heat zones and temperature',
            key_principles=[
                'Preheat pan fully before adding fat',
                'Fat should shimmer, not smoke',
                'Heat follows: low → medium → high',
                'Adjust heat before food burns, not after'
            ],
            common_mistakes=[
                'Adding food to cold pan',
                'Heat too high from start',
                'Not adjusting heat during cooking',
                'Smoking oil'
            ],
            success_indicators=[
                'Even browning without burning',
                'Food releases naturally when ready',
                'Consistent results'
            ],
            practice_exercises=[
                'Sauté mushrooms until golden',
                'Pan-fry chicken breast to even color',
                'Cook onions to three stages: translucent, golden, caramelized'
            ]
        ),
        
        'salt_layering': Technique(
            name='Salt Layering',
            category=TechniqueCategory.SEASONING,
            required_level=SkillLevel.BEGINNER,
            description='Seasoning throughout cooking, not just at end',
            key_principles=[
                'Salt at each stage of cooking',
                'Salt draws moisture and concentrates flavor',
                'Undersalt early stages, adjust at end',
                'Salt enhances, not dominates'
            ],
            common_mistakes=[
                'All salt at the end',
                'Over-salting early',
                'Not tasting between additions',
                'Using salt to fix bad cooking'
            ],
            success_indicators=[
                'Food tastes complete, not salty',
                'Flavors are distinct and clear',
                'No flat spots in dish'
            ],
            prerequisites=['pan_heat_control'],
            practice_exercises=[
                'Salt pasta water, taste progression',
                'Build a tomato sauce salting at each step',
                'Compare salted vs unsalted at each stage'
            ]
        ),
        
        'emulsification': Technique(
            name='Emulsification',
            category=TechniqueCategory.SAUCE_WORK,
            required_level=SkillLevel.INTERMEDIATE,
            description='Combining fat and liquid into stable mixture',
            key_principles=[
                'Temperature control prevents breaking',
                'Add fat slowly with constant agitation',
                'Emulsifiers (egg, mustard) stabilize',
                'Off heat for delicate emulsions'
            ],
            common_mistakes=[
                'Adding fat too fast',
                'Heat too high - breaks emulsion',
                'No emulsifier present',
                'Not whisking constantly'
            ],
            success_indicators=[
                'Smooth, glossy texture',
                'No separation visible',
                'Coats spoon evenly'
            ],
            prerequisites=['pan_heat_control', 'salt_layering'],
            practice_exercises=[
                'Vinaigrette: temporary emulsion',
                'Mayonnaise: permanent emulsion',
                'Pan sauce with butter mounting',
                'Hollandaise: heat-sensitive emulsion'
            ]
        ),
        
        'protein_doneness': Technique(
            name='Protein Doneness Judgment',
            category=TechniqueCategory.PROTEIN_COOKING,
            required_level=SkillLevel.INTERMEDIATE,
            description='Determining doneness by touch and visual cues',
            key_principles=[
                'Firmness increases with doneness',
                'Juices run clear when done',
                'Carryover cooking raises temp 5-10°F',
                'Rest before cutting'
            ],
            common_mistakes=[
                'Cutting to check doneness',
                'Overcooking - no carryover consideration',
                'Not resting',
                'Relying only on time'
            ],
            success_indicators=[
                'Consistent doneness without thermometer',
                'Juicy results',
                'Correct texture'
            ],
            prerequisites=['pan_heat_control'],
            practice_exercises=[
                'Cook chicken breasts to temp, check by touch',
                'Pan-sear steaks to medium-rare by feel',
                'Roast whole chicken judging by leg wiggle'
            ]
        ),
        
        'maillard_reaction': Technique(
            name='Maillard Reaction Control',
            category=TechniqueCategory.FLAVOR_BUILDING,
            required_level=SkillLevel.INTERMEDIATE,
            description='Controlled browning for flavor development',
            key_principles=[
                'Dry surface browns better',
                'Medium-high heat, not scorching',
                'Don\'t move food too soon',
                'Fond (brown bits) is flavor gold'
            ],
            common_mistakes=[
                'Wet surface - steams instead of browns',
                'Moving food too early',
                'Heat too low - no browning',
                'Heat too high - burnt, not brown'
            ],
            success_indicators=[
                'Deep golden-brown color',
                'Rich, complex aroma',
                'Even browning across surface',
                'Fond develops without burning'
            ],
            prerequisites=['pan_heat_control', 'protein_doneness'],
            practice_exercises=[
                'Sear scallops to golden crust',
                'Brown mirepoix for stock',
                'Develop fond for pan sauce',
                'Caramelize onions'
            ]
        ),
        
        'knife_brunoise': Technique(
            name='Brunoise (Fine Dice)',
            category=TechniqueCategory.KNIFE_SKILLS,
            required_level=SkillLevel.ADVANCED,
            description='Precise 1-2mm dice for even cooking and presentation',
            key_principles=[
                'Consistent size = even cooking',
                'Julienne first, then crosscut',
                'Knife tip stays down',
                'Speed comes from rhythm, not force'
            ],
            common_mistakes=[
                'Inconsistent sizing',
                'Lifting knife completely',
                'Rushing - sacrifices precision',
                'Poor initial julienne'
            ],
            success_indicators=[
                '90% of pieces within 1mm variance',
                'Smooth, rhythmic motion',
                'Clean cuts, not crushed'
            ],
            prerequisites=['knife_grip'],
            practice_exercises=[
                'Brunoise carrots - 2 cups in 10 minutes',
                'Brunoise onions without tears',
                'Mixed vegetable brunoise for garnish'
            ]
        )
    }
    
    def __init__(self):
        self.learner_profiles: Dict[str, LearnerProfile] = {}
    
    def create_learner(self, name: str, 
                      starting_level: SkillLevel = SkillLevel.BEGINNER) -> LearnerProfile:
        """Create new learner profile"""
        
        profile = LearnerProfile(
            name=name,
            current_level=starting_level
        )
        
        self.learner_profiles[name] = profile
        
        print(f"\n{'='*70}")
        print(f"LEARNER CREATED: {name}".center(70))
        print(f"{'='*70}\n")
        print(f"Starting Level: {starting_level.value}")
        print(f"Focus: Building foundational techniques\n")
        
        return profile
    
    def assess_technique(self, learner_name: str, 
                        technique_name: str,
                        success: bool,
                        notes: Optional[str] = None) -> MasteryLevel:
        """Assess technique attempt and update mastery"""
        
        profile = self.learner_profiles[learner_name]
        current_mastery = profile.technique_mastery.get(
            technique_name, 
            MasteryLevel.UNKNOWN
        )
        
        # Update mastery based on success
        if success:
            if current_mastery == MasteryLevel.UNKNOWN:
                new_mastery = MasteryLevel.EXPOSED
            elif current_mastery == MasteryLevel.EXPOSED:
                new_mastery = MasteryLevel.ATTEMPTED
            elif current_mastery == MasteryLevel.ATTEMPTED:
                new_mastery = MasteryLevel.PRACTICING
            elif current_mastery == MasteryLevel.PRACTICING:
                new_mastery = MasteryLevel.COMPETENT
            elif current_mastery == MasteryLevel.COMPETENT:
                new_mastery = MasteryLevel.MASTERED
            else:
                new_mastery = current_mastery
        else:
            # Failure doesn't decrease mastery, but notes the gap
            new_mastery = current_mastery
            if notes:
                profile.common_failures.append(f"{technique_name}: {notes}")
        
        profile.technique_mastery[technique_name] = new_mastery
        profile.sessions_logged += 1
        
        print(f"\n{'='*70}")
        print(f"TECHNIQUE ASSESSMENT".center(70))
        print(f"{'='*70}\n")
        print(f"Learner: {learner_name}")
        print(f"Technique: {technique_name}")
        print(f"Result: {'SUCCESS' if success else 'NEEDS PRACTICE'}")
        print(f"Mastery: {current_mastery.name} → {new_mastery.name}")
        if notes:
            print(f"Notes: {notes}")
        print()
        
        return new_mastery
    
    def generate_learning_path(self, learner_name: str) -> LearningPath:
        """Generate personalized learning path"""
        
        profile = self.learner_profiles[learner_name]
        
        # Find techniques at learner's level
        available_techniques = [
            name for name, tech in self.TECHNIQUE_LIBRARY.items()
            if tech.required_level.value == profile.current_level.value
        ]
        
        # Filter by prerequisites met
        ready_techniques = []
        for tech_name in available_techniques:
            tech = self.TECHNIQUE_LIBRARY[tech_name]
            prereqs_met = all(
                profile.technique_mastery.get(prereq, MasteryLevel.UNKNOWN).value >= MasteryLevel.COMPETENT.value
                for prereq in tech.prerequisites
            )
            if prereqs_met:
                ready_techniques.append(tech_name)
        
        # Find what needs prerequisites
        needs_prereqs = []
        for tech_name in available_techniques:
            tech = self.TECHNIQUE_LIBRARY[tech_name]
            missing = [
                prereq for prereq in tech.prerequisites
                if profile.technique_mastery.get(prereq, MasteryLevel.UNKNOWN).value < MasteryLevel.COMPETENT.value
            ]
            if missing:
                needs_prereqs.extend(missing)
        
        # Choose next technique
        if ready_techniques:
            # Prioritize least practiced
            next_tech = min(
                ready_techniques,
                key=lambda t: profile.technique_mastery.get(t, MasteryLevel.UNKNOWN).value
            )
        elif needs_prereqs:
            next_tech = needs_prereqs[0]
        else:
            next_tech = available_techniques[0] if available_techniques else 'knife_grip'
        
        # Build path
        path = LearningPath(
            current_technique=next_tech,
            next_techniques=ready_techniques[:3] if ready_techniques else [],
            prerequisites_needed=list(set(needs_prereqs)),
            estimated_sessions=self._estimate_sessions(profile, next_tech),
            rationale=self._explain_choice(profile, next_tech)
        )
        
        return path
    
    def _estimate_sessions(self, profile: LearnerProfile, technique_name: str) -> int:
        """Estimate sessions to mastery"""
        
        current_mastery = profile.technique_mastery.get(
            technique_name,
            MasteryLevel.UNKNOWN
        )
        
        sessions_to_mastery = {
            MasteryLevel.UNKNOWN: 8,
            MasteryLevel.EXPOSED: 6,
            MasteryLevel.ATTEMPTED: 5,
            MasteryLevel.PRACTICING: 3,
            MasteryLevel.COMPETENT: 2
        }
        
        return sessions_to_mastery.get(current_mastery, 8)
    
    def _explain_choice(self, profile: LearnerProfile, technique_name: str) -> str:
        """Explain why this technique was chosen"""
        
        tech = self.TECHNIQUE_LIBRARY[technique_name]
        current_mastery = profile.technique_mastery.get(
            technique_name,
            MasteryLevel.UNKNOWN
        )
        
        if current_mastery == MasteryLevel.UNKNOWN:
            return f"Foundation technique in {tech.category.value} - must master before advancing"
        elif current_mastery.value < MasteryLevel.COMPETENT.value:
            return f"Continue practicing {technique_name} - consistency needed before moving on"
        else:
            return f"Build on {technique_name} mastery with related techniques"
    
    def get_technique_lesson(self, technique_name: str) -> Technique:
        """Get full technique lesson"""
        return self.TECHNIQUE_LIBRARY[technique_name]
    
    def print_learning_path(self, path: LearningPath):
        """Print personalized learning path"""
        
        print(f"\n{'='*70}")
        print(f"PERSONALIZED LEARNING PATH".center(70))
        print(f"{'='*70}\n")
        
        print(f"CURRENT FOCUS: {path.current_technique}")
        print(f"Rationale: {path.rationale}")
        print(f"Estimated Sessions to Mastery: {path.estimated_sessions}\n")
        
        if path.prerequisites_needed:
            print("Prerequisites Needed:")
            for prereq in path.prerequisites_needed:
                print(f"  • {prereq}")
            print()
        
        if path.next_techniques:
            print("Coming Next:")
            for i, tech in enumerate(path.next_techniques, 1):
                print(f"  {i}. {tech}")
            print()
        
        print(f"{'='*70}\n")
    
    def print_technique_lesson(self, technique: Technique):
        """Print complete technique lesson"""
        
        print(f"\n{'='*70}")
        print(f"{technique.name.upper()}".center(70))
        print(f"{'='*70}\n")
        
        print(f"Category: {technique.category.value}")
        print(f"Level: {technique.required_level.value}")
        print(f"\n{technique.description}\n")
        
        print("KEY PRINCIPLES:")
        for i, principle in enumerate(technique.key_principles, 1):
            print(f"  {i}. {principle}")
        print()
        
        print("⚠ COMMON MISTAKES:")
        for mistake in technique.common_mistakes:
            print(f"  • {mistake}")
        print()
        
        print("✓ SUCCESS INDICATORS:")
        for indicator in technique.success_indicators:
            print(f"  • {indicator}")
        print()
        
        if technique.prerequisites:
            print("Prerequisites:")
            for prereq in technique.prerequisites:
                print(f"  → {prereq}")
            print()
        
        print("PRACTICE EXERCISES:")
        for i, exercise in enumerate(technique.practice_exercises, 1):
            print(f"  {i}. {exercise}")
        
        print(f"\n{'='*70}\n")
    
    def print_learner_progress(self, learner_name: str):
        """Print learner's overall progress"""
        
        profile = self.learner_profiles[learner_name]
        
        print(f"\n{'='*70}")
        print(f"PROGRESS REPORT: {learner_name}".center(70))
        print(f"{'='*70}\n")
        
        print(f"Current Level: {profile.current_level.value}")
        print(f"Sessions Logged: {profile.sessions_logged}\n")
        
        if profile.technique_mastery:
            print("TECHNIQUE MASTERY:")
            
            # Group by mastery level
            by_level = {}
            for tech, mastery in profile.technique_mastery.items():
                level_name = mastery.name
                if level_name not in by_level:
                    by_level[level_name] = []
                by_level[level_name].append(tech)
            
            for level in [MasteryLevel.MASTERED, MasteryLevel.COMPETENT, 
                         MasteryLevel.PRACTICING, MasteryLevel.ATTEMPTED, 
                         MasteryLevel.EXPOSED]:
                if level.name in by_level:
                    print(f"\n  {level.name}:")
                    for tech in by_level[level.name]:
                        print(f"    • {tech}")
        
        if profile.common_failures:
            print(f"\n\nAREAS FOR IMPROVEMENT:")
            for failure in profile.common_failures[-3:]:  # Last 3
                print(f"  • {failure}")
        
        print(f"\n{'='*70}\n")


def demo_education_mode():
    """Demonstrate education mode"""
    
    print("\n" + "="*70)
    print("YES_CHEF EDUCATION MODE".center(70))
    print("="*70 + "\n")
    
    engine = EducationEngine()
    
    # Create learner
    print("SCENARIO 1: New Learner Profile")
    print("-" * 70)
    
    learner = engine.create_learner("Alex", SkillLevel.BEGINNER)
    
    # Generate initial path
    print("\nSCENARIO 2: Initial Learning Path")
    print("-" * 70)
    
    path = engine.generate_learning_path("Alex")
    engine.print_learning_path(path)
    
    # Get lesson
    print("\nSCENARIO 3: Technique Lesson")
    print("-" * 70)
    
    lesson = engine.get_technique_lesson(path.current_technique)
    engine.print_technique_lesson(lesson)
    
    # Practice sessions
    print("\nSCENARIO 4: Practice Sessions")
    print("-" * 70)
    
    # Session 1 - Success
    engine.assess_technique("Alex", "knife_grip", True, "Good progress on pinch grip")
    
    # Session 2 - Success
    engine.assess_technique("Alex", "knife_grip", True, "Maintaining for 15 minutes now")
    
    # Session 3 - Failure
    engine.assess_technique("Alex", "knife_grip", False, "Still lifting knife too much")
    
    # Session 4 - Success
    engine.assess_technique("Alex", "knife_grip", True, "Consistent cuts achieved")
    
    # Start new technique
    engine.assess_technique("Alex", "pan_heat_control", True, "First attempt at sautéing")
    
    # Progress report
    print("\nSCENARIO 5: Progress Report")
    print("-" * 70)
    
    engine.print_learner_progress("Alex")
    
    # Updated learning path
    print("\nSCENARIO 6: Updated Learning Path")
    print("-" * 70)
    
    new_path = engine.generate_learning_path("Alex")
    engine.print_learning_path(new_path)
    
    print("\n" + "="*70)
    print("KEY FEATURES".center(70))
    print("="*70 + "\n")
    print("✓ Progressive skill building (5 mastery levels)")
    print("✓ Prerequisite tracking and enforcement")
    print("✓ Personalized learning paths")
    print("✓ Technique library with principles, not just steps")
    print("✓ Common mistakes identified")
    print("✓ Success indicators defined")
    print("✓ Practice exercises provided")
    print("✓ Progress tracking across sessions")
    print("\nThis is SKILL DEVELOPMENT, not recipe following.")


if __name__ == "__main__":
    demo_education_mode()
