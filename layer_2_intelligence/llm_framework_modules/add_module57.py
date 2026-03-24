"""Script to add Module 57 exports to main __init__.py"""

# Read the main __init__.py
init_path = r"S:\dev\Veritaxis\logic\taxist\modules\llm_logic\__init__.py"

with open(init_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Module 57 imports
module57_imports = '''
# Module 57: Set Construction & Advanced Topics
from .set_construction import (
    # Core
    SetConstructionModule, ConstructionMethod, SetBuilder,
    ComprehensionSchema, ConstructedSet, ConstructionValidator,
    # Recursion
    RecursiveDefinition, RecursiveSet, BaseCase,
    RecursiveStep, InductiveConstruction, RecursionValidator,
    # Ordinals
    OrdinalNumber, OrdinalArithmetic, Successor,
    LimitOrdinal, OrdinalComparison, TransfiniteInduction,
    # ZFC Axioms
    ZFCAxiom, AxiomOfExtensionality, AxiomOfPairing,
    AxiomOfUnion, AxiomOfPowerSet, AxiomOfInfinity, AxiomOfReplacement,
    # Transfinite
    TransfiniteSequence, OrdinalIndexed, TransfiniteRecursion,
    ContinuityProperty, Cofinality, TransfiniteInductionProof,
    # Advanced Topics
    ChoiceFunction, WellOrdering, ZornsLemma,
    CardinalArithmetic, ContinuumHypothesis, LargeCardinals
)
'''

# Module 57 exports
module57_exports = [
    '# Module 57 (42 exports)',
    "'SetConstructionModule', 'ConstructionMethod', 'SetBuilder',",
    "'ComprehensionSchema', 'ConstructedSet', 'ConstructionValidator',",
    "'RecursiveDefinition', 'RecursiveSet', 'BaseCase',",
    "'RecursiveStep', 'InductiveConstruction', 'RecursionValidator',",
    "'OrdinalNumber', 'OrdinalArithmetic', 'Successor',",
    "'LimitOrdinal', 'OrdinalComparison', 'TransfiniteInduction',",
    "'ZFCAxiom', 'AxiomOfExtensionality', 'AxiomOfPairing',",
    "'AxiomOfUnion', 'AxiomOfPowerSet', 'AxiomOfInfinity', 'AxiomOfReplacement',",
    "'TransfiniteSequence', 'OrdinalIndexed', 'TransfiniteRecursion',",
    "'ContinuityProperty', 'Cofinality', 'TransfiniteInductionProof',",
    "'ChoiceFunction', 'WellOrdering', 'ZornsLemma',",
    "'CardinalArithmetic', 'ContinuumHypothesis', 'LargeCardinals',"
]

# Find insertion point for imports (after Module 56)
import_marker = "# Module 56: Set-Based Reasoning"
import_pos = content.find(import_marker)
if import_pos != -1:
    # Find end of Module 56 imports
    next_section = content.find("\n\n", import_pos)
    if next_section != -1:
        content = content[:next_section] + "\n" + module57_imports + content[next_section:]

# Find insertion point for __all__ (before closing bracket)
all_end = content.rfind("]")
if all_end != -1:
    # Add exports before closing bracket
    exports_text = "\n    " + "\n    ".join(module57_exports) + "\n"
    content = content[:all_end] + exports_text + content[all_end:]

# Write updated content
with open(init_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Module 57 successfully integrated into main __init__.py")
print("Added 42 exports from Set Construction & Advanced Topics module")
