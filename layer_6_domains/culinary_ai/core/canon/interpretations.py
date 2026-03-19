"""
YES_CHEF Canon Enforcement - Taste Axis Interpretation
How taste axes are expressed and interpreted within each cuisine.
"""

from typing import Dict, List
from core.schemas.canon import CuisineAnchor, CuisineTasteInterpretation
from core.schemas.taste import TasteAxis


# French Taste Interpretations
FRENCH_INTERPRETATIONS: List[CuisineTasteInterpretation] = [
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.FRENCH,
        axis=TasteAxis.ACID,
        required=False,
        removal_allowed=True,
        expression_options=["wine", "vinegar", "lemon", "verjus"],
        softening_methods=["add to reduction", "temper with butter", "use sparingly"],
        intensity_default=4
    ),
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.FRENCH,
        axis=TasteAxis.FAT,
        required=True,
        removal_allowed=False,
        expression_options=["butter", "cream", "duck fat", "olive oil"],
        softening_methods=[],
        intensity_default=7
    ),
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.FRENCH,
        axis=TasteAxis.UMAMI,
        required=True,
        removal_allowed=False,
        expression_options=["stock", "reduction", "mushrooms", "aged cheese"],
        softening_methods=["dilute stock", "use lighter reduction"],
        intensity_default=6
    ),
]

# Italian Taste Interpretations
ITALIAN_INTERPRETATIONS: List[CuisineTasteInterpretation] = [
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.ITALIAN,
        axis=TasteAxis.ACID,
        required=False,
        removal_allowed=True,
        expression_options=["tomato", "lemon", "wine", "vinegar"],
        softening_methods=["cook tomatoes longer", "use less lemon"],
        intensity_default=5
    ),
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.ITALIAN,
        axis=TasteAxis.FAT,
        required=True,
        removal_allowed=False,
        expression_options=["olive oil", "butter", "guanciale", "parmigiano"],
        softening_methods=["reduce olive oil", "use less cheese"],
        intensity_default=6
    ),
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.ITALIAN,
        axis=TasteAxis.AROMATIC_INTENSITY,
        required=True,
        removal_allowed=False,
        expression_options=["garlic", "basil", "rosemary", "sage"],
        softening_methods=["use whole garlic cloves", "add herbs at end"],
        intensity_default=5
    ),
]

# Thai Taste Interpretations
THAI_INTERPRETATIONS: List[CuisineTasteInterpretation] = [
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.THAI,
        axis=TasteAxis.ACID,
        required=True,
        removal_allowed=False,
        expression_options=["lime", "tamarind", "vinegar"],
        softening_methods=["reduce lime juice", "dilute tamarind"],
        intensity_default=8
    ),
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.THAI,
        axis=TasteAxis.SWEET,
        required=True,
        removal_allowed=False,
        expression_options=["palm sugar", "coconut sugar", "white sugar"],
        softening_methods=["reduce sugar gradually"],
        intensity_default=6
    ),
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.THAI,
        axis=TasteAxis.SALT,
        required=True,
        removal_allowed=False,
        expression_options=["fish sauce", "soy sauce", "salt"],
        softening_methods=["use less fish sauce", "dilute"],
        intensity_default=7
    ),
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.THAI,
        axis=TasteAxis.HEAT,
        required=True,
        removal_allowed=False,
        expression_options=["Thai chiles", "bird's eye chiles", "chile paste"],
        softening_methods=["remove seeds", "use fewer chiles", "add coconut milk"],
        intensity_default=7
    ),
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.THAI,
        axis=TasteAxis.AROMATIC_INTENSITY,
        required=True,
        removal_allowed=False,
        expression_options=["lemongrass", "galangal", "kaffir lime", "Thai basil"],
        softening_methods=["use less lemongrass", "remove aromatics before serving"],
        intensity_default=8
    ),
]

# Mexican Taste Interpretations
MEXICAN_INTERPRETATIONS: List[CuisineTasteInterpretation] = [
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.MEXICAN,
        axis=TasteAxis.ACID,
        required=True,
        removal_allowed=False,
        expression_options=["lime", "tomatillo", "pickled jalapeños", "vinegar"],
        softening_methods=["reduce lime", "cook tomatillos longer"],
        intensity_default=7
    ),
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.MEXICAN,
        axis=TasteAxis.HEAT,
        required=True,
        removal_allowed=False,
        expression_options=["jalapeño", "serrano", "habanero", "chipotle", "dried chiles"],
        softening_methods=["remove seeds", "use milder chiles", "balance with dairy"],
        intensity_default=6
    ),
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.MEXICAN,
        axis=TasteAxis.UMAMI,
        required=True,
        removal_allowed=False,
        expression_options=["dried chiles", "tomatoes", "stock", "aged cheese"],
        softening_methods=["reduce chile quantity", "use lighter stock"],
        intensity_default=6
    ),
]

# Chinese Taste Interpretations
CHINESE_INTERPRETATIONS: List[CuisineTasteInterpretation] = [
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.CHINESE,
        axis=TasteAxis.UMAMI,
        required=True,
        removal_allowed=False,
        expression_options=["soy sauce", "oyster sauce", "mushrooms", "stock"],
        softening_methods=["use light soy sauce", "dilute"],
        intensity_default=8
    ),
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.CHINESE,
        axis=TasteAxis.AROMATIC_INTENSITY,
        required=True,
        removal_allowed=False,
        expression_options=["ginger", "garlic", "scallions", "star anise"],
        softening_methods=["use less ginger", "add aromatics later"],
        intensity_default=7
    ),
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.CHINESE,
        axis=TasteAxis.TEXTURE_CONTRAST,
        required=True,
        removal_allowed=False,
        expression_options=["crisp vegetables", "tender protein", "nuts", "water chestnuts"],
        softening_methods=["reduce crunch elements"],
        intensity_default=7
    ),
]

# Turkish Taste Interpretations
TURKISH_INTERPRETATIONS: List[CuisineTasteInterpretation] = [
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.TURKISH,
        axis=TasteAxis.FAT,
        required=True,
        removal_allowed=False,
        expression_options=["olive oil", "butter", "rendered fat from meats"],
        softening_methods=["drain excess fat", "use less oil"],
        intensity_default=7
    ),
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.TURKISH,
        axis=TasteAxis.AROMATIC_INTENSITY,
        required=True,
        removal_allowed=False,
        expression_options=["cumin", "sumac", "mint", "parsley"],
        softening_methods=["use less spice", "toast spices lightly"],
        intensity_default=6
    ),
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.TURKISH,
        axis=TasteAxis.ACID,
        required=False,
        removal_allowed=True,
        expression_options=["sumac", "lemon", "yogurt", "pickles"],
        softening_methods=["reduce sumac", "use less lemon"],
        intensity_default=5
    ),
]

# Greek Taste Interpretations
GREEK_INTERPRETATIONS: List[CuisineTasteInterpretation] = [
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.GREEK,
        axis=TasteAxis.ACID,
        required=True,
        removal_allowed=False,
        expression_options=["lemon", "vinegar"],
        softening_methods=["use less lemon", "dilute"],
        intensity_default=8
    ),
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.GREEK,
        axis=TasteAxis.FAT,
        required=True,
        removal_allowed=False,
        expression_options=["olive oil", "feta", "yogurt"],
        softening_methods=["use less olive oil", "reduce cheese"],
        intensity_default=7
    ),
    CuisineTasteInterpretation(
        cuisine_anchor=CuisineAnchor.GREEK,
        axis=TasteAxis.AROMATIC_INTENSITY,
        required=True,
        removal_allowed=False,
        expression_options=["oregano", "dill", "mint", "garlic"],
        softening_methods=["use fresh instead of dried", "reduce garlic"],
        intensity_default=6
    ),
]

# Consolidated Interpretation Database
INTERPRETATION_DATABASE: Dict[CuisineAnchor, List[CuisineTasteInterpretation]] = {
    CuisineAnchor.FRENCH: FRENCH_INTERPRETATIONS,
    CuisineAnchor.ITALIAN: ITALIAN_INTERPRETATIONS,
    CuisineAnchor.THAI: THAI_INTERPRETATIONS,
    CuisineAnchor.MEXICAN: MEXICAN_INTERPRETATIONS,
    CuisineAnchor.CHINESE: CHINESE_INTERPRETATIONS,
    CuisineAnchor.TURKISH: TURKISH_INTERPRETATIONS,
    CuisineAnchor.GREEK: GREEK_INTERPRETATIONS,
}


def get_taste_interpretation(cuisine: CuisineAnchor, axis: TasteAxis) -> CuisineTasteInterpretation:
    """Get interpretation for a specific taste axis in a cuisine."""
    interpretations = INTERPRETATION_DATABASE.get(cuisine, [])
    for interp in interpretations:
        if interp.axis == axis:
            return interp
    
    # Return default if not found
    return CuisineTasteInterpretation(
        cuisine_anchor=cuisine,
        axis=axis,
        required=False,
        removal_allowed=True,
        expression_options=[],
        softening_methods=[],
        intensity_default=5
    )


def get_all_interpretations(cuisine: CuisineAnchor) -> List[CuisineTasteInterpretation]:
    """Get all taste interpretations for a cuisine."""
    return INTERPRETATION_DATABASE.get(cuisine, [])


def is_axis_required(cuisine: CuisineAnchor, axis: TasteAxis) -> bool:
    """Check if a taste axis is required for a cuisine."""
    interp = get_taste_interpretation(cuisine, axis)
    return interp.required
