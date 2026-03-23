"""Script to add Module 58 exports to main __init__.py"""

# Read the main __init__.py
init_path = r"S:\dev\Veritaxis\logic\taxist\modules\llm_logic\__init__.py"

with open(init_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Module 58 imports
module58_imports = '''
# Module 58: Category Theory
from .category_theory import (
    # Core
    CategoryModule, Category, CategoryObject,
    Morphism, IdentityMorphism, ComposeMorphisms,
    # Functors
    Functor, FunctorType, Covariant,
    Contravariant, Bifunctor, FunctorComposition,
    # Natural Transformations
    NaturalTransformation, NaturalIsomorphism, ComponentMap,
    NaturalitySquare, VerticalComposition, HorizontalComposition,
    # Limits
    Limit, Colimit, Product,
    Coproduct, Equalizer, Coequalizer,
    # Adjunctions
    Adjunction, LeftAdjoint, RightAdjoint,
    Unit, Counit, AdjunctionTriangle,
    # Monads
    Monad, MonadStructure, Kleisli,
    EilenbergMoore, MonadLaws, MonadicComposition
)
'''

# Module 58 exports
module58_exports = [
    '# Module 58 (42 exports)',
    "'CategoryModule', 'Category', 'CategoryObject',",
    "'Morphism', 'IdentityMorphism', 'ComposeMorphisms',",
    "'Functor', 'FunctorType', 'Covariant',",
    "'Contravariant', 'Bifunctor', 'FunctorComposition',",
    "'NaturalTransformation', 'NaturalIsomorphism', 'ComponentMap',",
    "'NaturalitySquare', 'VerticalComposition', 'HorizontalComposition',",
    "'Limit', 'Colimit', 'Product',",
    "'Coproduct', 'Equalizer', 'Coequalizer',",
    "'Adjunction', 'LeftAdjoint', 'RightAdjoint',",
    "'Unit', 'Counit', 'AdjunctionTriangle',",
    "'Monad', 'MonadStructure', 'Kleisli',",
    "'EilenbergMoore', 'MonadLaws', 'MonadicComposition',"
]

# Find insertion point for imports (after Module 57)
import_marker = "# Module 57: Set Construction & Advanced Topics"
import_pos = content.find(import_marker)
if import_pos != -1:
    # Find end of Module 57 imports
    next_section = content.find("\n\n", import_pos)
    if next_section != -1:
        content = content[:next_section] + "\n" + module58_imports + content[next_section:]

# Find insertion point for __all__ (before closing bracket)
all_end = content.rfind("]")
if all_end != -1:
    # Add exports before closing bracket
    exports_text = "\n    " + "\n    ".join(module58_exports) + "\n"
    content = content[:all_end] + exports_text + content[all_end:]

# Write updated content
with open(init_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Module 58 successfully integrated into main __init__.py")
print("Added 42 exports from Category Theory module")
