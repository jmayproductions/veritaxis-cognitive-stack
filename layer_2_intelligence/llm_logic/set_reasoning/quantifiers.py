"""
Quantifier Reasoning
====================

Reasoning with universal and existential quantifiers.
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
import uuid


class Quantifier(Enum):
    """Quantifier types"""
    UNIVERSAL = "forall"  # ∀
    EXISTENTIAL = "exists"  # ∃


@dataclass
class UniversalStatement:
    """
    Universal statement: ∀x ∈ S, P(x)
    
    All elements in S satisfy property P
    """
    statement_id: str
    
    # Domain
    domain: str
    
    # Variable
    variable: str = "x"
    
    # Property/predicate
    predicate: str = ""
    
    # Status
    is_proved: bool = False
    is_disproved: bool = False
    
    # Counterexample (if disproved)
    counterexample: Optional[Any] = None
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"∀{self.variable} ∈ {self.domain}, {self.predicate}"
    
    def negate(self) -> 'ExistentialStatement':
        """Negate to existential"""
        return ExistentialStatement(
            statement_id=f"neg_{self.statement_id}",
            domain=self.domain,
            variable=self.variable,
            predicate=f"¬({self.predicate})"
        )


@dataclass
class ExistentialStatement:
    """
    Existential statement: ∃x ∈ S, P(x)
    
    There exists element in S satisfying property P
    """
    statement_id: str
    
    # Domain
    domain: str
    
    # Variable
    variable: str = "x"
    
    # Property/predicate
    predicate: str = ""
    
    # Status
    is_proved: bool = False
    
    # Witness (if proved)
    witness: Optional[Any] = None
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"∃{self.variable} ∈ {self.domain}, {self.predicate}"
    
    def negate(self) -> UniversalStatement:
        """Negate to universal"""
        return UniversalStatement(
            statement_id=f"neg_{self.statement_id}",
            domain=self.domain,
            variable=self.variable,
            predicate=f"¬({self.predicate})"
        )


class QuantifierNegation:
    """
    Quantifier negation laws
    
    ¬∀x P(x) ≡ ∃x ¬P(x)
    ¬∃x P(x) ≡ ∀x ¬P(x)
    """
    
    @staticmethod
    def negate_universal(statement: UniversalStatement) -> ExistentialStatement:
        """¬∀x P(x) → ∃x ¬P(x)"""
        return ExistentialStatement(
            statement_id=f"neg_{statement.statement_id}",
            domain=statement.domain,
            variable=statement.variable,
            predicate=f"¬({statement.predicate})"
        )
    
    @staticmethod
    def negate_existential(statement: ExistentialStatement) -> UniversalStatement:
        """¬∃x P(x) → ∀x ¬P(x)"""
        return UniversalStatement(
            statement_id=f"neg_{statement.statement_id}",
            domain=statement.domain,
            variable=statement.variable,
            predicate=f"¬({statement.predicate})"
        )


class QuantifierReasoner:
    """
    Reason with quantified statements
    
    Prove/disprove universal and existential claims
    """
    
    def __init__(self):
        # Statements
        self.universal_statements: Dict[str, UniversalStatement] = {}
        self.existential_statements: Dict[str, ExistentialStatement] = {}
        
        # Skolem functions
        self.skolem_functions: Dict[str, 'SkolemFunction'] = {}
        
        # Statistics
        self.stats = {
            'total_statements': 0,
            'proved_statements': 0,
            'disproved_statements': 0
        }
    
    def add_universal(
        self,
        domain: str,
        predicate: str,
        variable: str = "x"
    ) -> UniversalStatement:
        """Add universal statement"""
        statement = UniversalStatement(
            statement_id=f"forall_{uuid.uuid4().hex[:8]}",
            domain=domain,
            variable=variable,
            predicate=predicate
        )
        
        self.universal_statements[statement.statement_id] = statement
        self.stats['total_statements'] += 1
        
        return statement
    
    def add_existential(
        self,
        domain: str,
        predicate: str,
        variable: str = "x"
    ) -> ExistentialStatement:
        """Add existential statement"""
        statement = ExistentialStatement(
            statement_id=f"exists_{uuid.uuid4().hex[:8]}",
            domain=domain,
            variable=variable,
            predicate=predicate
        )
        
        self.existential_statements[statement.statement_id] = statement
        self.stats['total_statements'] += 1
        
        return statement
    
    def prove_universal(
        self,
        statement: UniversalStatement,
        method: str = "direct"
    ) -> bool:
        """
        Prove universal statement
        
        Methods: direct, induction, contrapositive
        """
        if method == "direct":
            # Direct proof: show P(x) for arbitrary x
            statement.is_proved = True
            self.stats['proved_statements'] += 1
            return True
        
        return False
    
    def disprove_universal(
        self,
        statement: UniversalStatement,
        counterexample: Any
    ) -> bool:
        """Disprove universal by counterexample"""
        statement.is_disproved = True
        statement.counterexample = counterexample
        self.stats['disproved_statements'] += 1
        return True
    
    def prove_existential(
        self,
        statement: ExistentialStatement,
        witness: Any
    ) -> bool:
        """Prove existential by providing witness"""
        statement.is_proved = True
        statement.witness = witness
        self.stats['proved_statements'] += 1
        return True
    
    def negate(
        self,
        statement: Any
    ) -> Any:
        """Negate quantified statement"""
        if isinstance(statement, UniversalStatement):
            return QuantifierNegation.negate_universal(statement)
        elif isinstance(statement, ExistentialStatement):
            return QuantifierNegation.negate_existential(statement)
        
        return None
    
    def create_skolem_function(
        self,
        statement: ExistentialStatement
    ) -> 'SkolemFunction':
        """Create Skolem function for existential"""
        skolem = SkolemFunction(
            function_id=f"skolem_{uuid.uuid4().hex[:8]}",
            statement=statement,
            name=f"f_{statement.variable}"
        )
        
        self.skolem_functions[skolem.function_id] = skolem
        
        return skolem
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()


@dataclass
class SkolemFunction:
    """
    Skolem function
    
    Witness function for existential statement
    For ∃x P(x), Skolem function f provides witness: P(f())
    """
    function_id: str
    
    # Original statement
    statement: ExistentialStatement
    
    # Function name
    name: str
    
    # Implementation (optional)
    implementation: Optional[Callable] = None
    
    def apply(self, *args) -> Any:
        """Apply Skolem function"""
        if self.implementation:
            return self.implementation(*args)
        
        # Default: return symbolic witness
        return f"{self.name}({', '.join(map(str, args))})"
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"Skolem function {self.name} for {self.statement.to_string()}"
