"""
YES_CHEF Canon Enforcement - Culinary Tenets Database
Canonical rules for each supported cuisine tradition.
"""

from typing import Dict, List
from core.schemas.canon import (
    CuisineAnchor,
    CuisineTenet,
    BalanceMethod,
    FixHierarchyLayer,
    CuisineTasteInterpretation
)
from core.schemas.taste import TasteAxis


# French Cuisine Canon
FRENCH_TENETS: List[CuisineTenet] = [
    CuisineTenet(
        tenet_id="french_structural_base",
        cuisine_anchor=CuisineAnchor.FRENCH,
        description="Composed dishes require sauce or binding element",
        enforcement_level="hard",
        required=True,
        violation_consequence="Dish lacks French structural logic",
        examples=["velouté", "hollandaise", "beurre blanc", "reduction"]
    ),
    CuisineTenet(
        tenet_id="french_technique_first",
        cuisine_anchor=CuisineAnchor.FRENCH,
        description="Technique defines the dish, ingredients support technique",
        enforcement_level="hard",
        required=True,
        violation_consequence="Loses French identity",
        examples=["braising defines daube", "poaching defines quenelle"]
    ),
    CuisineTenet(
        tenet_id="french_sequential_balance",
        cuisine_anchor=CuisineAnchor.FRENCH,
        description="Balance achieved through ordered layering",
        enforcement_level="moderate",
        required=True,
        violation_consequence="Taste progression unclear",
        examples=["fond → sauce → finish", "base → enrich → adjust"]
    ),
    CuisineTenet(
        tenet_id="french_mother_sauce_foundation",
        cuisine_anchor=CuisineAnchor.FRENCH,
        description="Sauces derive from classical foundations",
        enforcement_level="soft",
        required=False,
        violation_consequence="Modern interpretation acceptable if technique sound",
        examples=["béchamel", "velouté", "espagnole", "hollandaise", "tomato"]
    ),
]

# Italian Cuisine Canon
ITALIAN_TENETS: List[CuisineTenet] = [
    CuisineTenet(
        tenet_id="italian_ingredient_truth",
        cuisine_anchor=CuisineAnchor.ITALIAN,
        description="Ingredients speak for themselves, maximum 6 core ingredients unless justified",
        enforcement_level="hard",
        required=True,
        violation_consequence="Becomes confusion, not Italian food",
        examples=["cacio e pepe: 3 ingredients", "carbonara: 5 ingredients"]
    ),
    CuisineTenet(
        tenet_id="italian_simplicity",
        cuisine_anchor=CuisineAnchor.ITALIAN,
        description="Complexity through technique, not component count",
        enforcement_level="hard",
        required=True,
        violation_consequence="Violates Italian philosophy",
        examples=["perfect pasta water starch", "properly emulsified sauce"]
    ),
    CuisineTenet(
        tenet_id="italian_subtract_first",
        cuisine_anchor=CuisineAnchor.ITALIAN,
        description="If unbalanced, subtract before adding",
        enforcement_level="moderate",
        required=True,
        violation_consequence="Muddles clarity",
        examples=["too rich: add acid, not more richness", "too heavy: lighten, don't pile on"]
    ),
    CuisineTenet(
        tenet_id="italian_regional_integrity",
        cuisine_anchor=CuisineAnchor.ITALIAN,
        description="Regional dishes maintain regional logic",
        enforcement_level="soft",
        required=False,
        violation_consequence="Fusion acceptable if openly declared",
        examples=["Neapolitan pizza rules", "Bolognese sauce composition"]
    ),
]

# Chinese Cuisine Canon
CHINESE_TENETS: List[CuisineTenet] = [
    CuisineTenet(
        tenet_id="chinese_wok_hei",
        cuisine_anchor=CuisineAnchor.CHINESE,
        description="High-heat stir-frying creates essential breath-of-the-wok",
        enforcement_level="hard",
        required=True,
        violation_consequence="Loses defining characteristic",
        examples=["stir-fried greens", "fried rice", "chow mein"]
    ),
    CuisineTenet(
        tenet_id="chinese_dynamic_balance",
        cuisine_anchor=CuisineAnchor.CHINESE,
        description="Balance through motion and timing, not static composition",
        enforcement_level="hard",
        required=True,
        violation_consequence="Becomes generic stir-fry",
        examples=["aromatics bloomed first", "vegetables by cooking time", "sauce at end"]
    ),
    CuisineTenet(
        tenet_id="chinese_texture_critical",
        cuisine_anchor=CuisineAnchor.CHINESE,
        description="Texture contrast is as important as flavor",
        enforcement_level="moderate",
        required=True,
        violation_consequence="Misses core element",
        examples=["crisp vegetables with tender protein", "slippery with crunchy"]
    ),
    CuisineTenet(
        tenet_id="chinese_aromatics_foundation",
        cuisine_anchor=CuisineAnchor.CHINESE,
        description="Ginger, garlic, scallions form aromatic base",
        enforcement_level="soft",
        required=False,
        violation_consequence="Regional variations exist",
        examples=["holy trinity of Chinese cooking"]
    ),
]

# Mexican Cuisine Canon
MEXICAN_TENETS: List[CuisineTenet] = [
    CuisineTenet(
        tenet_id="mexican_layered_process",
        cuisine_anchor=CuisineAnchor.MEXICAN,
        description="Depth through layered cooking process, cannot be skipped",
        enforcement_level="hard",
        required=True,
        violation_consequence="Loses complexity and depth",
        examples=["toast → soak → blend → cook", "char → peel → blend", "salsa cooking stages"]
    ),
    CuisineTenet(
        tenet_id="mexican_chile_architecture",
        cuisine_anchor=CuisineAnchor.MEXICAN,
        description="Chiles provide structure, not just heat",
        enforcement_level="hard",
        required=True,
        violation_consequence="Missing architectural element",
        examples=["poblano for depth", "guajillo for color and moderate heat", "chile de árbol for brightness"]
    ),
    CuisineTenet(
        tenet_id="mexican_acid_essential",
        cuisine_anchor=CuisineAnchor.MEXICAN,
        description="Acid is structural, not garnish",
        enforcement_level="moderate",
        required=True,
        violation_consequence="Unbalanced and flat",
        examples=["lime", "tomatillo", "pickled elements"]
    ),
    CuisineTenet(
        tenet_id="mexican_time_transforms",
        cuisine_anchor=CuisineAnchor.MEXICAN,
        description="Time is an ingredient: carnitas, barbacoa, mole",
        enforcement_level="soft",
        required=False,
        violation_consequence="Shortcuts acceptable if process respected",
        examples=["slow-braised meats", "mole development"]
    ),
]

# Thai Cuisine Canon
THAI_TENETS: List[CuisineTenet] = [
    CuisineTenet(
        tenet_id="thai_simultaneous_balance",
        cuisine_anchor=CuisineAnchor.THAI,
        description="Sweet, sour, salty, spicy must all be present simultaneously",
        enforcement_level="hard",
        required=True,
        violation_consequence="Not Thai food",
        examples=["pad thai", "tom yum", "som tam", "curries"]
    ),
    CuisineTenet(
        tenet_id="thai_acid_required",
        cuisine_anchor=CuisineAnchor.THAI,
        description="Acid is non-negotiable, can soften but not remove",
        enforcement_level="hard",
        required=True,
        violation_consequence="Structural failure",
        examples=["lime", "tamarind", "vinegar"]
    ),
    CuisineTenet(
        tenet_id="thai_fresh_herbs_finish",
        cuisine_anchor=CuisineAnchor.THAI,
        description="Fresh herbs added at finish, not cooked out",
        enforcement_level="moderate",
        required=True,
        violation_consequence="Loses brightness",
        examples=["Thai basil", "cilantro", "mint", "saw leaf coriander"]
    ),
    CuisineTenet(
        tenet_id="thai_coconut_or_stock",
        cuisine_anchor=CuisineAnchor.THAI,
        description="Liquid base is coconut milk or stock, defines curry type",
        enforcement_level="moderate",
        required=False,
        violation_consequence="Curry classification matters",
        examples=["red/green curry: coconut", "jungle curry: stock"]
    ),
]

# Turkish Cuisine Canon
TURKISH_TENETS: List[CuisineTenet] = [
    CuisineTenet(
        tenet_id="turkish_fire_mastery",
        cuisine_anchor=CuisineAnchor.TURKISH,
        description="Fire defines flavor: grill, char, smoke essential",
        enforcement_level="hard",
        required=True,
        violation_consequence="Loses Turkish identity",
        examples=["kebabs over charcoal", "smoked eggplant", "charred peppers"]
    ),
    CuisineTenet(
        tenet_id="turkish_generous_portions",
        cuisine_anchor=CuisineAnchor.TURKISH,
        description="Hospitality through abundance, not minimalism",
        enforcement_level="moderate",
        required=True,
        violation_consequence="Violates cultural expression",
        examples=["meze spreads", "mixed grills", "layered dishes"]
    ),
    CuisineTenet(
        tenet_id="turkish_distributed_balance",
        cuisine_anchor=CuisineAnchor.TURKISH,
        description="Balance across multiple dishes, not within single dish",
        enforcement_level="moderate",
        required=True,
        violation_consequence="Meze logic lost",
        examples=["yogurt cools", "pickles cut richness", "salads refresh"]
    ),
    CuisineTenet(
        tenet_id="turkish_yogurt_bridge",
        cuisine_anchor=CuisineAnchor.TURKISH,
        description="Yogurt bridges rich and acidic elements",
        enforcement_level="soft",
        required=False,
        violation_consequence="Traditional but not mandatory",
        examples=["served with grilled meats", "in sauces", "as garnish"]
    ),
]

# Greek Cuisine Canon
GREEK_TENETS: List[CuisineTenet] = [
    CuisineTenet(
        tenet_id="greek_acid_clarity",
        cuisine_anchor=CuisineAnchor.GREEK,
        description="Lemon provides clarity and lift, defining characteristic",
        enforcement_level="hard",
        required=True,
        violation_consequence="Loses Greek brightness",
        examples=["lemon potatoes", "avgolemono", "grilled fish with lemon"]
    ),
    CuisineTenet(
        tenet_id="greek_olive_oil_generosity",
        cuisine_anchor=CuisineAnchor.GREEK,
        description="High-quality olive oil used generously, not sparingly",
        enforcement_level="moderate",
        required=True,
        violation_consequence="Misses richness",
        examples=["finishing oil on vegetables", "horiatiki dressing", "bread dipping"]
    ),
    CuisineTenet(
        tenet_id="greek_simplicity_showcase",
        cuisine_anchor=CuisineAnchor.GREEK,
        description="Ingredient quality over technique complexity",
        enforcement_level="moderate",
        required=True,
        violation_consequence="Overcomplication",
        examples=["tomato and feta salad", "grilled octopus", "fresh fish"]
    ),
    CuisineTenet(
        tenet_id="greek_herb_aromatics",
        cuisine_anchor=CuisineAnchor.GREEK,
        description="Oregano, dill, mint define aromatic profile",
        enforcement_level="soft",
        required=False,
        violation_consequence="Regional variations acceptable",
        examples=["oregano on grilled meats", "dill in yogurt sauce", "mint in dolmades"]
    ),
]

# Consolidated Canon Database
CANON_DATABASE: Dict[CuisineAnchor, List[CuisineTenet]] = {
    CuisineAnchor.FRENCH: FRENCH_TENETS,
    CuisineAnchor.ITALIAN: ITALIAN_TENETS,
    CuisineAnchor.CHINESE: CHINESE_TENETS,
    CuisineAnchor.MEXICAN: MEXICAN_TENETS,
    CuisineAnchor.THAI: THAI_TENETS,
    CuisineAnchor.TURKISH: TURKISH_TENETS,
    CuisineAnchor.GREEK: GREEK_TENETS,
}

# Balance Methods per Cuisine
CUISINE_BALANCE_METHODS: Dict[CuisineAnchor, BalanceMethod] = {
    CuisineAnchor.FRENCH: BalanceMethod.SEQUENTIAL,
    CuisineAnchor.ITALIAN: BalanceMethod.SEQUENTIAL,
    CuisineAnchor.CHINESE: BalanceMethod.DYNAMIC,
    CuisineAnchor.MEXICAN: BalanceMethod.SIMULTANEOUS,
    CuisineAnchor.THAI: BalanceMethod.SIMULTANEOUS,
    CuisineAnchor.TURKISH: BalanceMethod.DISTRIBUTED,
    CuisineAnchor.GREEK: BalanceMethod.SEQUENTIAL,
}


def get_canon_tenets(cuisine: CuisineAnchor) -> List[CuisineTenet]:
    """Retrieve all tenets for a specific cuisine."""
    return CANON_DATABASE.get(cuisine, [])


def get_balance_method(cuisine: CuisineAnchor) -> BalanceMethod:
    """Get the balance method for a cuisine."""
    return CUISINE_BALANCE_METHODS.get(cuisine, BalanceMethod.SEQUENTIAL)


def get_tenet_by_id(cuisine: CuisineAnchor, tenet_id: str) -> CuisineTenet:
    """Retrieve a specific tenet by ID."""
    tenets = get_canon_tenets(cuisine)
    for tenet in tenets:
        if tenet.tenet_id == tenet_id:
            return tenet
    raise ValueError(f"Tenet {tenet_id} not found for cuisine {cuisine.value}")
