"""Script to add Module 59 exports to main __init__.py"""

# Read the main __init__.py
init_path = r"S:\dev\Veritaxis\logic\taxist\modules\llm_logic\__init__.py"

with open(init_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Module 59 imports
module59_imports = '''
# Module 59: Type Theory
from .type_theory import (
    # Core
    TypeTheoryModule, Type, TypeContext,
    TypeJudgment, TypeRule, TypeDerivation,
    # Simple Types
    SimpleType, BaseType, FunctionType,
    ProductType, SumType, TypeInference,
    # Dependent Types
    DependentType, PiType, SigmaType,
    DependentFunction, DependentPair, TypeFamily,
    # Lambda Calculus
    LambdaTerm, Variable, Abstraction,
    Application, BetaReduction, Substitution,
    # Equality
    PropositionalEquality, JudgmentalEquality, EqualityType,
    IdentityType, Refl, PathInduction,
    # Universes
    Universe, TypeUniverse, UniverseHierarchy,
    Cumulative, Impredicative, Predicative
)
'''

# Module 59 exports
module59_exports = [
    '# Module 59 (42 exports)',
    "'TypeTheoryModule', 'Type', 'TypeContext',",
    "'TypeJudgment', 'TypeRule', 'TypeDerivation',",
    "'SimpleType', 'BaseType', 'FunctionType',",
    "'ProductType', 'SumType', 'TypeInference',",
    "'DependentType', 'PiType', 'SigmaType',",
    "'DependentFunction', 'DependentPair', 'TypeFamily',",
    "'LambdaTerm', 'Variable', 'Abstraction',",
    "'Application', 'BetaReduction', 'Substitution',",
    "'PropositionalEquality', 'JudgmentalEquality', 'EqualityType',",
    "'IdentityType', 'Refl', 'PathInduction',",
    "'Universe', 'TypeUniverse', 'UniverseHierarchy',",
    "'Cumulative', 'Impredicative', 'Predicative',"
]

# Find insertion point for imports (after Module 58)
import_marker = "# Module 58: Category Theory"
import_pos = content.find(import_marker)
if import_pos != -1:
    # Find end of Module 58 imports
    next_section = content.find("\n\n", import_pos)
    if next_section != -1:
        content = content[:next_section] + "\n" + module59_imports + content[next_section:]

# Find insertion point for __all__ (before closing bracket)
all_end = content.rfind("]")
if all_end != -1:
    # Add exports before closing bracket
    exports_text = "\n    " + "\n    ".join(module59_exports) + "\n"
    content = content[:all_end] + exports_text + content[all_end:]

# Write updated content
with open(init_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Module 59 successfully integrated into main __init__.py")
print("Added 42 exports from Type Theory module")
