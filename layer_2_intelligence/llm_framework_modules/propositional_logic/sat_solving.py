"""
SAT Solving
===========

Algorithms for satisfiability checking.
"""

from typing import Dict, List, Set, Optional, Any, Tuple
from dataclasses import dataclass, field
import uuid


@dataclass
class UnitPropagation:
    """
    Unit propagation
    
    If clause contains single literal, assign it true
    """
    
    unit_id: str
    
    def __post_init__(self):
        if not self.unit_id:
            self.unit_id = f"unit_{uuid.uuid4().hex[:8]}"
    
    def find_unit_clause(self, clauses: List[Any], assignment: Dict[str, bool]) -> Optional[Tuple[str, bool]]:
        """
        Find unit clause under partial assignment
        
        Returns (atom, value) to assign
        """
        for clause in clauses:
            if not hasattr(clause, 'literals'):
                continue
            
            unassigned = []
            satisfied = False
            
            for lit in clause.literals:
                atom = lit.atom
                if atom in assignment:
                    # Check if literal is satisfied
                    if (not lit.negated and assignment[atom]) or (lit.negated and not assignment[atom]):
                        satisfied = True
                        break
                else:
                    unassigned.append(lit)
            
            # Unit clause: exactly one unassigned literal, not satisfied
            if not satisfied and len(unassigned) == 1:
                lit = unassigned[0]
                return (lit.atom, not lit.negated)
        
        return None
    
    def propagate(self, clauses: List[Any], assignment: Dict[str, bool]) -> Dict[str, bool]:
        """
        Repeatedly apply unit propagation
        """
        result = assignment.copy()
        
        while True:
            unit = self.find_unit_clause(clauses, result)
            if unit is None:
                break
            atom, value = unit
            result[atom] = value
        
        return result


@dataclass
class PureLiteralElimination:
    """
    Pure literal elimination
    
    If literal appears only positive or only negative, assign it
    """
    
    pure_id: str
    
    def __post_init__(self):
        if not self.pure_id:
            self.pure_id = f"pure_{uuid.uuid4().hex[:8]}"
    
    def find_pure_literal(self, clauses: List[Any], assignment: Dict[str, bool]) -> Optional[Tuple[str, bool]]:
        """
        Find pure literal
        
        Returns (atom, value) if pure literal exists
        """
        atom_polarities: Dict[str, Set[bool]] = {}
        
        for clause in clauses:
            if not hasattr(clause, 'literals'):
                continue
            
            for lit in clause.literals:
                atom = lit.atom
                if atom not in assignment:
                    if atom not in atom_polarities:
                        atom_polarities[atom] = set()
                    atom_polarities[atom].add(lit.negated)
        
        # Find atoms with single polarity
        for atom, polarities in atom_polarities.items():
            if len(polarities) == 1:
                negated = list(polarities)[0]
                return (atom, not negated)
        
        return None


@dataclass
class Backtracking:
    """
    Backtracking search
    
    Try assignments and backtrack on conflicts
    """
    
    backtrack_id: str
    
    # Decision stack
    decisions: List[Tuple[str, bool]] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.backtrack_id:
            self.backtrack_id = f"backtrack_{uuid.uuid4().hex[:8]}"
    
    def choose_variable(self, clauses: List[Any], assignment: Dict[str, bool]) -> Optional[str]:
        """
        Choose unassigned variable (heuristic)
        """
        for clause in clauses:
            if not hasattr(clause, 'literals'):
                continue
            for lit in clause.literals:
                if lit.atom not in assignment:
                    return lit.atom
        return None
    
    def backtrack(self) -> Optional[Dict[str, bool]]:
        """
        Backtrack to last decision point
        """
        if not self.decisions:
            return None
        
        # Remove decisions until we find one we can flip
        while self.decisions:
            atom, value = self.decisions.pop()
            if value:  # Was True, try False
                self.decisions.append((atom, False))
                return dict(self.decisions)
        
        return None


@dataclass
class DPLLAlgorithm:
    """
    DPLL algorithm for SAT
    
    Backtracking with unit propagation and pure literal elimination
    """
    
    dpll_id: str
    
    unit_prop: UnitPropagation = None
    pure_elim: PureLiteralElimination = None
    
    def __post_init__(self):
        if not self.dpll_id:
            self.dpll_id = f"dpll_{uuid.uuid4().hex[:8]}"
        if not self.unit_prop:
            self.unit_prop = UnitPropagation(unit_id="")
        if not self.pure_elim:
            self.pure_elim = PureLiteralElimination(pure_id="")
    
    def check_satisfied(self, clauses: List[Any], assignment: Dict[str, bool]) -> bool:
        """Check if all clauses satisfied"""
        for clause in clauses:
            if not hasattr(clause, 'literals'):
                continue
            
            satisfied = False
            for lit in clause.literals:
                atom = lit.atom
                if atom in assignment:
                    if (not lit.negated and assignment[atom]) or (lit.negated and not assignment[atom]):
                        satisfied = True
                        break
            
            if not satisfied:
                return False
        
        return True
    
    def has_conflict(self, clauses: List[Any], assignment: Dict[str, bool]) -> bool:
        """Check if assignment causes conflict (empty clause)"""
        for clause in clauses:
            if not hasattr(clause, 'literals'):
                continue
            
            all_false = True
            has_unassigned = False
            
            for lit in clause.literals:
                atom = lit.atom
                if atom not in assignment:
                    has_unassigned = True
                    all_false = False
                    break
                else:
                    # Check if literal is true
                    if (not lit.negated and assignment[atom]) or (lit.negated and not assignment[atom]):
                        all_false = False
                        break
            
            # Conflict: all literals assigned false
            if all_false and not has_unassigned:
                return True
        
        return False
    
    def solve(self, clauses: List[Any]) -> Optional[Dict[str, bool]]:
        """
        DPLL SAT solver
        
        Returns satisfying assignment or None
        """
        return self._dpll_recursive(clauses, {})
    
    def _dpll_recursive(self, clauses: List[Any], assignment: Dict[str, bool]) -> Optional[Dict[str, bool]]:
        """Recursive DPLL"""
        
        # Unit propagation
        assignment = self.unit_prop.propagate(clauses, assignment)
        
        # Check for conflicts
        if self.has_conflict(clauses, assignment):
            return None
        
        # Check if satisfied
        if self.check_satisfied(clauses, assignment):
            return assignment
        
        # Pure literal elimination
        pure = self.pure_elim.find_pure_literal(clauses, assignment)
        if pure:
            atom, value = pure
            new_assignment = assignment.copy()
            new_assignment[atom] = value
            return self._dpll_recursive(clauses, new_assignment)
        
        # Choose variable
        var = self._choose_variable(clauses, assignment)
        if var is None:
            return assignment  # All assigned
        
        # Try True
        new_assignment = assignment.copy()
        new_assignment[var] = True
        result = self._dpll_recursive(clauses, new_assignment)
        if result is not None:
            return result
        
        # Try False
        new_assignment = assignment.copy()
        new_assignment[var] = False
        return self._dpll_recursive(clauses, new_assignment)
    
    def _choose_variable(self, clauses: List[Any], assignment: Dict[str, bool]) -> Optional[str]:
        """Choose unassigned variable"""
        for clause in clauses:
            if not hasattr(clause, 'literals'):
                continue
            for lit in clause.literals:
                if lit.atom not in assignment:
                    return lit.atom
        return None


@dataclass
class CDCLSolver:
    """
    Conflict-Driven Clause Learning
    
    Modern SAT solver with learned clauses
    """
    
    cdcl_id: str
    
    # Learned clauses
    learned_clauses: List[Any] = field(default_factory=list)
    
    # Decision level tracking
    decision_level: int = 0
    
    def __post_init__(self):
        if not self.cdcl_id:
            self.cdcl_id = f"cdcl_{uuid.uuid4().hex[:8]}"
    
    def analyze_conflict(self, conflict_clause: Any) -> Any:
        """
        Analyze conflict and derive learned clause
        """
        # Simplified - would implement full conflict analysis
        return conflict_clause
    
    def backjump(self, learned_clause: Any) -> int:
        """
        Determine backjump level
        """
        # Simplified - would compute proper backjump level
        return max(0, self.decision_level - 1)


@dataclass
class SATSolver:
    """
    General SAT solver interface
    """
    
    solver_id: str
    algorithm: str = "DPLL"  # DPLL or CDCL
    
    def __post_init__(self):
        if not self.solver_id:
            self.solver_id = f"solver_{uuid.uuid4().hex[:8]}"
    
    def solve(self, cnf: Any) -> Optional[Dict[str, bool]]:
        """
        Solve SAT instance
        
        Returns satisfying assignment or None if UNSAT
        """
        if self.algorithm == "DPLL":
            dpll = DPLLAlgorithm(dpll_id="")
            return dpll.solve(cnf.clauses if hasattr(cnf, 'clauses') else [])
        else:
            # Would use CDCL
            return None


__all__ = [
    'SATSolver',
    'DPLLAlgorithm',
    'CDCLSolver',
    'UnitPropagation',
    'PureLiteralElimination',
    'Backtracking',
]
