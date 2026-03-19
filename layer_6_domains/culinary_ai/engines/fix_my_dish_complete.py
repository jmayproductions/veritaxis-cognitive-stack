"""
YES_CHEF Complete Fix My Dish Diagnostic System
Standalone interactive diagnostic engine with full hierarchy
Technique → Balance → Texture → Aroma → Seasoning
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from enum import Enum
import json


class FailureType(Enum):
    """Types of dish failures in diagnostic hierarchy"""
    TECHNIQUE = "technique"  # Highest priority
    BALANCE = "balance"
    TEXTURE = "texture"
    AROMA = "aroma"
    SEASONING = "seasoning"  # Lowest priority


class Symptom(Enum):
    """User-facing symptoms"""
    FLAT = "flat"
    HEAVY = "heavy"
    SHARP = "sharp"
    MUDDY = "muddy"
    DRY = "dry"
    BORING = "boring"
    BITTER = "bitter"
    MUSHY = "mushy"
    TOUGH = "tough"
    BLAND = "bland"
    CLOYING = "cloying"


class CookLevel(Enum):
    """Cooking doneness assessment"""
    UNDERCOOKED = "undercooked"
    OVERCOOKED = "overcooked"
    COOKED_RIGHT = "cooked_right"


@dataclass
class DiagnosticContext:
    """Context for diagnosis"""
    cuisine: str
    dish_type: str  # protein, vegetable, sauce, soup, grain
    technique_used: str
    dominant_taste: Optional[str] = None  # fat, acid, heat, sweet
    ingredients_available: List[str] = field(default_factory=list)


@dataclass
class DiagnosticResult:
    """Complete diagnostic output"""
    failure_type: FailureType
    root_cause: str
    why_failed: str
    primary_fix: str
    why_this_works: str
    do_not: str
    optional_fix: Optional[str] = None
    canon_note: Optional[str] = None
    severity: str = "moderate"  # minor, moderate, critical
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'failure_type': self.failure_type.value,
            'root_cause': self.root_cause,
            'why_failed': self.why_failed,
            'primary_fix': self.primary_fix,
            'why_this_works': self.why_this_works,
            'do_not': self.do_not,
            'optional_fix': self.optional_fix,
            'canon_note': self.canon_note,
            'severity': self.severity
        }


class CompleteDiagnosticEngine:
    """
    Complete diagnostic system following strict hierarchy.
    Never fixes flavor before identifying root cause.
    """
    
    # Diagnostic decision tree
    DIAGNOSTIC_TREE = {
        # Level 1: Technique (highest priority)
        CookLevel.UNDERCOOKED: {
            'protein': {
                'cause': 'Proteins not denatured, connective tissue not broken down',
                'fix': 'Continue cooking at appropriate temperature until proper doneness',
                'do_not': 'Add seasoning to mask rawness',
                'severity': 'critical'
            },
            'vegetable': {
                'cause': 'Cell walls intact, starches not gelatinized',
                'fix': 'Continue cooking until tender, may need more liquid',
                'do_not': 'Season to hide crunch',
                'severity': 'moderate'
            }
        },
        CookLevel.OVERCOOKED: {
            'protein': {
                'cause': 'Proteins over-tightened, moisture expelled',
                'fix': 'Cannot undo - slice thin, serve with sauce, or repurpose',
                'do_not': 'Try to re-cook or add water directly',
                'severity': 'critical'
            },
            'vegetable': {
                'cause': 'Cell structure collapsed into mush',
                'fix': 'Cannot undo - repurpose into purée, soup, or sauce',
                'do_not': 'Attempt to restore texture',
                'severity': 'moderate'
            }
        },
        
        # Level 2: Balance (after technique confirmed OK)
        Symptom.HEAVY: {
            'cause': 'Fat dominance without acid counterweight',
            'fix': 'Add acid (lemon, vinegar) in micro-amounts - 2-3 drops at a time',
            'why': 'Acid sharpens fat and restores clarity without adding weight',
            'do_not': 'Add salt or more fat',
            'optional': 'Fresh herbs for additional lift'
        },
        Symptom.FLAT: {
            'cause': 'No flavor focus - all tastes muted or absent',
            'fix': 'Add acid first, then assess aromatic intensity',
            'why': 'Acid provides focus and wakes up dormant flavors',
            'do_not': 'Add salt as first move',
            'optional': 'Increase aromatics (garlic, herbs, spices)'
        },
        Symptom.SHARP: {
            'cause': 'Acid excess without fat or sweet buffer',
            'fix': 'Add fat (oil, butter, cream) or slight sweetness',
            'why': 'Fat and sweet buffer acid and create smoothness',
            'do_not': 'Add more acid or salt',
            'optional': 'Dilute with more base ingredient'
        },
        Symptom.CLOYING: {
            'cause': 'Sweetness excess without acid or bitter counterweight',
            'fix': 'Add acid (citrus, vinegar) or bitter element',
            'why': 'Acid and bitter counterbalance sweetness and prevent palate fatigue',
            'do_not': 'Add more sweetness or salt alone',
            'optional': 'Add salt AFTER acid adjustment'
        },
        Symptom.BITTER: {
            'cause': 'Burnt elements, over-extracted, or excessive cruciferous vegetables',
            'fix': 'Add fat and slight sweetness to mask bitterness',
            'why': 'Fat and sweet buffer bitter compounds on palate',
            'do_not': 'Add acid - will amplify bitterness',
            'optional': 'Dilute with more base ingredient'
        },
        
        # Level 3: Texture
        Symptom.MUSHY: {
            'cause': 'Overcooked or no textural contrast present',
            'fix': 'Add crisp element (toasted nuts, croutons, raw vegetables)',
            'why': 'Cannot undo mushiness - add contrast instead',
            'do_not': 'Try to firm up mushy element',
            'optional': 'Serve on crisp base'
        },
        Symptom.DRY: {
            'cause': 'Moisture lost from overcooking or insufficient fat/liquid',
            'fix': 'Add sauce, oil, or liquid to rehydrate surface',
            'why': 'Prevention better than cure - moisture carrier needed',
            'do_not': 'Add water directly without fat',
            'optional': 'Serve with generous sauce'
        },
        
        # Level 4: Aroma
        Symptom.BORING: {
            'cause': 'Insufficient aromatic compounds or lost during cooking',
            'fix': 'Add fresh aromatics (herbs, citrus zest, bloomed spices)',
            'why': 'Aromatics added late preserve volatile compounds',
            'do_not': 'Add salt hoping it will help',
            'optional': 'Finish with aromatic oil'
        },
        Symptom.MUDDY: {
            'cause': 'Too many competing aromatics or stale/burnt spices',
            'fix': 'Add single bright element (citrus or fresh herb) to clarify',
            'why': 'Focus better than more clutter',
            'do_not': 'Add more spices',
            'optional': 'Start fresh with cleaner base'
        }
    }
    
    # Cuisine-specific constraints
    CUISINE_CANON = {
        'thai': {
            'acid_required': True,
            'acid_removal_allowed': False,
            'note': 'Thai cuisine REQUIRES acid - can soften expression but never remove'
        },
        'french': {
            'technique_first': True,
            'note': 'Fix technique before addressing flavor - French rules are strict'
        },
        'italian': {
            'simplicity_required': True,
            'note': 'Italian cuisine prefers subtraction over addition'
        },
        'mexican': {
            'acid_required': True,
            'complexity_via_process': True,
            'note': 'Complexity comes from process, not ingredient count'
        },
        'greek': {
            'acid_required': True,
            'note': 'Lemon is structural in Greek cuisine, not optional'
        }
    }
    
    def __init__(self):
        self.diagnostic_history = []
    
    def diagnose(self,
                symptom: Symptom,
                context: DiagnosticContext,
                cook_level: CookLevel = CookLevel.COOKED_RIGHT) -> DiagnosticResult:
        """
        Main diagnostic entry point.
        Follows strict hierarchy: Technique → Balance → Texture → Aroma → Seasoning
        """
        
        print(f"\n{'='*70}")
        print(f"DIAGNOSING: {symptom.value.upper()}".center(70))
        print(f"Cuisine: {context.cuisine} | Type: {context.dish_type}".center(70))
        print(f"{'='*70}\n")
        
        # STEP 1: Check technique FIRST (highest priority)
        if cook_level != CookLevel.COOKED_RIGHT:
            return self._diagnose_technique(cook_level, context)
        
        # STEP 2: Check balance failures
        if symptom in [Symptom.HEAVY, Symptom.FLAT, Symptom.SHARP, 
                      Symptom.CLOYING, Symptom.BITTER]:
            return self._diagnose_balance(symptom, context)
        
        # STEP 3: Check texture failures
        if symptom in [Symptom.MUSHY, Symptom.DRY]:
            return self._diagnose_texture(symptom, context)
        
        # STEP 4: Check aroma failures  
        if symptom in [Symptom.BORING, Symptom.MUDDY]:
            return self._diagnose_aroma(symptom, context)
        
        # STEP 5: Seasoning (last resort)
        return self._diagnose_seasoning(symptom, context)
    
    def _diagnose_technique(self, cook_level: CookLevel, 
                           context: DiagnosticContext) -> DiagnosticResult:
        """Diagnose technique failures"""
        
        failure_data = self.DIAGNOSTIC_TREE[cook_level].get(
            context.dish_type,
            self.DIAGNOSTIC_TREE[cook_level]['protein']  # Default
        )
        
        print(f"✗ TECHNIQUE FAILURE: {cook_level.value}")
        print(f"  Root: {failure_data['cause']}")
        print(f"  Fix: {failure_data['fix']}\n")
        
        return DiagnosticResult(
            failure_type=FailureType.TECHNIQUE,
            root_cause=cook_level.value,
            why_failed=failure_data['cause'],
            primary_fix=failure_data['fix'],
            why_this_works='Technique must be correct before flavor can be addressed',
            do_not=failure_data['do_not'],
            severity=failure_data['severity'],
            canon_note='FIX TECHNIQUE FIRST - no flavor fixes will work until this is corrected'
        )
    
    def _diagnose_balance(self, symptom: Symptom,
                         context: DiagnosticContext) -> DiagnosticResult:
        """Diagnose balance failures"""
        
        failure_data = self.DIAGNOSTIC_TREE[symptom]
        
        # Check cuisine constraints
        canon_note = self._check_canon(context.cuisine, failure_data['fix'])
        
        print(f"⚖ BALANCE FAILURE: {symptom.value}")
        print(f"  Root: {failure_data['cause']}")
        print(f"  Fix: {failure_data['fix']}")
        print(f"  Do NOT: {failure_data['do_not']}\n")
        
        return DiagnosticResult(
            failure_type=FailureType.BALANCE,
            root_cause=failure_data['cause'],
            why_failed=failure_data['cause'],
            primary_fix=failure_data['fix'],
            why_this_works=failure_data['why'],
            do_not=failure_data['do_not'],
            optional_fix=failure_data.get('optional'),
            canon_note=canon_note,
            severity='moderate'
        )
    
    def _diagnose_texture(self, symptom: Symptom,
                         context: DiagnosticContext) -> DiagnosticResult:
        """Diagnose texture failures"""
        
        failure_data = self.DIAGNOSTIC_TREE[symptom]
        
        print(f"🔳 TEXTURE FAILURE: {symptom.value}")
        print(f"  Root: {failure_data['cause']}")
        print(f"  Fix: {failure_data['fix']}\n")
        
        return DiagnosticResult(
            failure_type=FailureType.TEXTURE,
            root_cause=failure_data['cause'],
            why_failed=failure_data['cause'],
            primary_fix=failure_data['fix'],
            why_this_works=failure_data['why'],
            do_not=failure_data['do_not'],
            optional_fix=failure_data.get('optional'),
            severity='minor'
        )
    
    def _diagnose_aroma(self, symptom: Symptom,
                       context: DiagnosticContext) -> DiagnosticResult:
        """Diagnose aroma failures"""
        
        failure_data = self.DIAGNOSTIC_TREE[symptom]
        
        print(f"👃 AROMA FAILURE: {symptom.value}")
        print(f"  Root: {failure_data['cause']}")
        print(f"  Fix: {failure_data['fix']}\n")
        
        return DiagnosticResult(
            failure_type=FailureType.AROMA,
            root_cause=failure_data['cause'],
            why_failed=failure_data['cause'],
            primary_fix=failure_data['fix'],
            why_this_works=failure_data['why'],
            do_not=failure_data['do_not'],
            optional_fix=failure_data.get('optional'),
            severity='minor',
            canon_note='Aroma fixes are late-stage only'
        )
    
    def _diagnose_seasoning(self, symptom: Symptom,
                           context: DiagnosticContext) -> DiagnosticResult:
        """Diagnose seasoning failures (last resort)"""
        
        print(f"🧂 SEASONING ISSUE: {symptom.value}")
        print(f"  Fix: Add salt incrementally\n")
        
        return DiagnosticResult(
            failure_type=FailureType.SEASONING,
            root_cause='Underseasoned',
            why_failed='Insufficient salt to enhance existing flavors',
            primary_fix='Add salt incrementally - taste between each addition',
            why_this_works='Salt enhances existing flavors by suppressing bitter and amplifying sweet/umami',
            do_not='Add salt in bulk without tasting',
            severity='minor',
            canon_note="If salt 'fixes everything', the dish was underbuilt from the start"
        )
    
    def _check_canon(self, cuisine: str, proposed_fix: str) -> Optional[str]:
        """Check if fix violates cuisine canon"""
        
        cuisine_lower = cuisine.lower()
        if cuisine_lower not in self.CUISINE_CANON:
            return None
        
        canon = self.CUISINE_CANON[cuisine_lower]
        
        # Check acid removal
        if canon.get('acid_required') and 'remove acid' in proposed_fix.lower():
            return f"{cuisine.title()}: {canon['note']}"
        
        # Check simplicity
        if canon.get('simplicity_required') and 'add' in proposed_fix.lower():
            return f"{cuisine.title()}: Consider subtraction before addition"
        
        return canon.get('note')
    
    def print_result(self, result: DiagnosticResult):
        """Pretty print diagnostic result"""
        
        print(f"\n{'='*70}")
        print(f"DIAGNOSTIC RESULT".center(70))
        print(f"{'='*70}\n")
        
        print(f"Failure Type: {result.failure_type.value.upper()} ({result.severity})")
        print(f"Root Cause: {result.root_cause}\n")
        
        print(f"{'─'*70}")
        print(f"PRIMARY FIX")
        print(f"{'─'*70}")
        print(f"→ {result.primary_fix}")
        print(f"  Why: {result.why_this_works}\n")
        
        print(f"⚠ DO NOT: {result.do_not}\n")
        
        if result.optional_fix:
            print(f"{'─'*70}")
            print(f"OPTIONAL")
            print(f"{'─'*70}")
            print(f"→ {result.optional_fix}\n")
        
        if result.canon_note:
            print(f"{'─'*70}")
            print(f"CANON NOTE")
            print(f"{'─'*70}")
            print(f"⚖ {result.canon_note}\n")
        
        print(f"{'='*70}\n")


def demo():
    """Demonstrate complete diagnostic system"""
    
    print("\n" + "="*70)
    print("YES_CHEF COMPLETE DIAGNOSTIC SYSTEM".center(70))
    print("="*70 + "\n")
    
    engine = CompleteDiagnosticEngine()
    
    # Scenario 1: Heavy dish (balance)
    print("SCENARIO 1: Braised Pork Belly Tastes Too Heavy")
    print("-" * 70)
    
    result1 = engine.diagnose(
        symptom=Symptom.HEAVY,
        context=DiagnosticContext(
            cuisine='italian',
            dish_type='protein',
            technique_used='braise'
        )
    )
    engine.print_result(result1)
    
    # Scenario 2: Overcooked protein (technique)
    print("\nSCENARIO 2: Chicken Breast Is Dry")
    print("-" * 70)
    
    result2 = engine.diagnose(
        symptom=Symptom.DRY,
        context=DiagnosticContext(
            cuisine='french',
            dish_type='protein',
            technique_used='sauté'
        ),
        cook_level=CookLevel.OVERCOOKED
    )
    engine.print_result(result2)
    
    # Scenario 3: Flat Thai curry (balance + canon constraint)
    print("\nSCENARIO 3: Thai Curry Tastes Flat")
    print("-" * 70)
    
    result3 = engine.diagnose(
        symptom=Symptom.FLAT,
        context=DiagnosticContext(
            cuisine='thai',
            dish_type='soup',
            technique_used='simmer'
        )
    )
    engine.print_result(result3)
    
    # Scenario 4: Boring vegetables (aroma)
    print("\nSCENARIO 4: Roasted Vegetables Taste Boring")
    print("-" * 70)
    
    result4 = engine.diagnose(
        symptom=Symptom.BORING,
        context=DiagnosticContext(
            cuisine='mediterranean',
            dish_type='vegetable',
            technique_used='roast'
        )
    )
    engine.print_result(result4)
    
    print("\n" + "="*70)
    print("KEY PRINCIPLES".center(70))
    print("="*70 + "\n")
    print("✓ HIERARCHY: Technique → Balance → Texture → Aroma → Seasoning")
    print("✓ Never fix flavor before identifying root cause")
    print("✓ Salt is NEVER the first fix for balance problems")
    print("✓ Technique failures halt all other diagnosis")
    print("✓ Cuisine canon constraints are enforced")
    print("✓ Fixes are surgical, not generic\n")
    print("This is DIAGNOSTIC INTELLIGENCE, not guesswork.")


if __name__ == "__main__":
    demo()
