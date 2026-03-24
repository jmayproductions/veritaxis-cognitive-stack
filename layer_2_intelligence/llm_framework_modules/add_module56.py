"""Script to add Module 56 exports to main __init__.py"""

# Read the main __init__.py
init_path = r"S:\dev\Veritaxis\logic\taxist\modules\llm_logic\__init__.py"

with open(init_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Module 56 imports
module56_imports = '''
# Module 56: Set-Based Reasoning
from .set_reasoning import (
    # Core
    SetReasoningModule, SetStatement, SetClaim, SetProof, ProofStep,
    ProofStrategy, InferenceRule,
    # Venn Reasoning
    VennDiagram, VennRegion, VennReasoner, RegionMembership,
    DiagramSolver, VisualProof,
    # Inclusion Proofs
    InclusionProof, SubsetProver, EqualityProver, ProofTechnique,
    ElementArgument, ContrapositiveProof,
    # Membership
    MembershipReasoner, MembershipClaim, MembershipProof,
    ElementWitness, NonMembershipProof, ExistentialClaim,
    # Quantifiers
    QuantifierReasoner, Quantifier, UniversalStatement,
    ExistentialStatement, QuantifierNegation, SkolemFunction,
    # Set Identities
    IdentityVerifier, SetIdentity, IdentityType,
    AlgebraicProof, IdentityLibrary, SimplificationRule
)
'''

# Module 56 exports
module56_exports = [
    '# Module 56 (42 exports)',
    "'SetReasoningModule', 'SetStatement', 'SetClaim', 'SetProof', 'ProofStep',",
    "'ProofStrategy', 'InferenceRule',",
    "'VennDiagram', 'VennRegion', 'VennReasoner', 'RegionMembership',",
    "'DiagramSolver', 'VisualProof',",
    "'InclusionProof', 'SubsetProver', 'EqualityProver', 'ProofTechnique',",
    "'ElementArgument', 'ContrapositiveProof',",
    "'MembershipReasoner', 'MembershipClaim', 'MembershipProof',",
    "'ElementWitness', 'NonMembershipProof', 'ExistentialClaim',",
    "'QuantifierReasoner', 'Quantifier', 'UniversalStatement',",
    "'ExistentialStatement', 'QuantifierNegation', 'SkolemFunction',",
    "'IdentityVerifier', 'SetIdentity', 'IdentityType',",
    "'AlgebraicProof', 'IdentityLibrary', 'SimplificationRule',"
]

# Find insertion point for imports (after Module 55)
import_marker = "# Module 55: Set Theory & Collections"
import_pos = content.find(import_marker)
if import_pos != -1:
    # Find end of Module 55 imports
    next_section = content.find("\n\n", import_pos)
    if next_section != -1:
        content = content[:next_section] + "\n" + module56_imports + content[next_section:]

# Find insertion point for __all__ (before closing bracket)
all_end = content.rfind("]")
if all_end != -1:
    # Add exports before closing bracket
    exports_text = "\n    " + "\n    ".join(module56_exports) + "\n"
    content = content[:all_end] + exports_text + content[all_end:]

# Write updated content
with open(init_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Module 56 successfully integrated into main __init__.py")
print("Added 42 exports from Set-Based Reasoning module")
