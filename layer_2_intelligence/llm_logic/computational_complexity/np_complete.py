"""
NP-Complete Problems
====================

Classic NP-complete problems and Cook-Levin theorem.
"""

from typing import Dict, List, Set, Optional, Tuple, Any
from dataclasses import dataclass, field
import uuid
from .core import DecisionProblem


@dataclass
class SAT(DecisionProblem):
    """
    Boolean Satisfiability (SAT)
    
    First NP-complete problem (Cook-Levin)
    """
    
    def __post_init__(self):
        super().__post_init__()
        self.name = "SAT"
        self.instance_description = "Boolean formula φ in CNF"
        self.solution_description = "Assignment satisfying φ"
    
    def is_satisfiable(self, formula: Any) -> bool:
        """
        Check if formula is satisfiable
        
        ∃ assignment making φ true
        """
        return False  # Simplified
    
    def cnf_representation(self) -> str:
        """
        Conjunctive Normal Form
        
        φ = C₁ ∧ C₂ ∧ ... ∧ Cₘ
        where each Cᵢ is clause (disjunction of literals)
        """
        return "CNF: conjunction of clauses"
    
    def npc_proof_sketch(self) -> str:
        """
        SAT is NP-complete (Cook-Levin)
        
        Simulate nondeterministic TM with Boolean formula
        """
        return "Encode TM computation as Boolean formula"


@dataclass
class ThreeSAT(DecisionProblem):
    """
    3-SAT
    
    SAT where each clause has exactly 3 literals
    """
    
    def __post_init__(self):
        super().__post_init__()
        self.name = "3-SAT"
        self.instance_description = "3-CNF formula φ"
        self.solution_description = "Satisfying assignment"
    
    def clause_form(self) -> str:
        """
        Each clause: (ℓ₁ ∨ ℓ₂ ∨ ℓ₃)
        
        Exactly 3 literals per clause
        """
        return "3 literals per clause"
    
    def reduction_from_sat(self) -> str:
        """
        SAT ≤_p 3-SAT
        
        Convert clauses to 3-literal clauses
        """
        return "Introduce auxiliary variables"
    
    def npc_status(self) -> str:
        """
        3-SAT is NP-complete
        """
        return "NP-complete (reduced from SAT)"


@dataclass
class CLIQUE(DecisionProblem):
    """
    CLIQUE problem
    
    Does graph have clique of size k?
    """
    
    def __post_init__(self):
        super().__post_init__()
        self.name = "CLIQUE"
        self.instance_description = "Graph G, integer k"
        self.solution_description = "Clique of size k"
    
    def definition(self) -> str:
        """
        Clique: complete subgraph
        
        All vertices pairwise adjacent
        """
        return "K ⊆ V with all edges present"
    
    def reduction_from_3sat(self) -> str:
        """
        3-SAT ≤_p CLIQUE
        
        Construct graph from formula
        """
        return "Vertex per literal, edges for compatible assignments"
    
    def npc_status(self) -> str:
        """
        CLIQUE is NP-complete
        """
        return "NP-complete (Karp's 21 problems)"


@dataclass
class VertexCover(DecisionProblem):
    """
    Vertex Cover
    
    Does graph have vertex cover of size k?
    """
    
    def __post_init__(self):
        super().__post_init__()
        self.name = "Vertex Cover"
        self.instance_description = "Graph G, integer k"
        self.solution_description = "Vertex cover of size k"
    
    def definition(self) -> str:
        """
        Vertex cover: C ⊆ V such that every edge
        has at least one endpoint in C
        """
        return "Every edge covered by vertex in C"
    
    def complement_of_independent_set(self) -> str:
        """
        C is vertex cover ⟺ V \ C is independent set
        """
        return "Complement of independent set"
    
    def reduction_from_clique(self) -> str:
        """
        CLIQUE ≤_p Vertex Cover
        
        Use complement graph
        """
        return "G has k-clique ⟺ Ḡ has (n-k)-vertex-cover"
    
    def npc_status(self) -> str:
        """
        Vertex Cover is NP-complete
        """
        return "NP-complete"
    
    def approximation(self) -> str:
        """
        2-approximation algorithm exists
        
        Greedily select edges
        """
        return "2-approximation in polynomial time"


@dataclass
class HamiltonianCycle(DecisionProblem):
    """
    Hamiltonian Cycle
    
    Does graph have cycle visiting each vertex once?
    """
    
    def __post_init__(self):
        super().__post_init__()
        self.name = "Hamiltonian Cycle"
        self.instance_description = "Graph G"
        self.solution_description = "Cycle visiting all vertices"
    
    def definition(self) -> str:
        """
        Hamiltonian cycle: cycle visiting each vertex exactly once
        """
        return "Cycle through all vertices"
    
    def vs_eulerian_cycle(self) -> str:
        """
        Hamiltonian: vertices once
        Eulerian: edges once (polynomial-time solvable!)
        """
        return "Hamiltonian (NPC) vs Eulerian (P)"
    
    def reduction_from_vertex_cover(self) -> str:
        """
        Vertex Cover ≤_p Hamiltonian Cycle
        
        Gadget construction
        """
        return "Complex gadget reduction"
    
    def npc_status(self) -> str:
        """
        Hamiltonian Cycle is NP-complete
        """
        return "NP-complete"


@dataclass
class CookLevinTheorem:
    """
    Cook-Levin Theorem
    
    SAT is NP-complete
    """
    
    theorem_id: str
    
    def __post_init__(self):
        if not self.theorem_id:
            self.theorem_id = f"cook_levin_{uuid.uuid4().hex[:8]}"
    
    def statement(self) -> str:
        """
        SAT is NP-complete
        
        Every NP problem reduces to SAT
        """
        return "SAT is NP-complete"
    
    def proof_idea(self) -> str:
        """
        Encode TM computation as Boolean formula
        
        1. Variables for tape, state, head position
        2. Clauses enforce valid computation
        3. Accept state reachable ⟺ formula satisfiable
        """
        return "Encode NTM tableau as CNF formula"
    
    def significance(self) -> str:
        """
        First NP-complete problem
        
        Opened field of NP-completeness
        """
        return "Foundational result (Cook 1971, Levin 1973)"
    
    def implications(self) -> str:
        """
        Thousands of NP-complete problems discovered
        
        Common reduction source
        """
        return "Launched study of computational intractability"
    
    def tableau_encoding(self) -> str:
        """
        Computation tableau
        
        Rows = configurations, columns = time steps
        """
        return "Boolean variables encode TM configurations"


__all__ = [
    'SAT',
    'ThreeSAT',
    'CLIQUE',
    'VertexCover',
    'HamiltonianCycle',
    'CookLevinTheorem',
]
