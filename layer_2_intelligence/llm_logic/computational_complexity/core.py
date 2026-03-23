"""
Core Computational Complexity Concepts
=======================================

Complexity classes, problems, and resources.
"""

from typing import Dict, List, Set, Optional, Callable, Any
from dataclasses import dataclass, field
from enum import Enum
import uuid


class ResourceType(Enum):
    """Type of computational resource"""
    TIME = "time"
    SPACE = "space"
    NONDETERMINISM = "nondeterminism"
    RANDOMNESS = "randomness"


@dataclass
class Problem:
    """
    Computational problem
    
    Maps instances to solutions
    """
    
    problem_id: str
    name: str
    
    # Instance description
    instance_description: str = ""
    
    # Solution description
    solution_description: str = ""
    
    # Problem metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.problem_id:
            self.problem_id = f"problem_{uuid.uuid4().hex[:8]}"
    
    def is_instance(self, x: Any) -> bool:
        """Check if x is valid instance"""
        return True  # Simplified


@dataclass
class DecisionProblem(Problem):
    """
    Decision problem
    
    Answer is YES or NO for each instance
    """
    
    # Language: set of YES instances
    language: Set = field(default_factory=set)
    
    def decide(self, x: Any) -> bool:
        """
        Decide if x ∈ L
        """
        return x in self.language
    
    def complement(self) -> 'DecisionProblem':
        """
        Complement problem L̄ = {x : x ∉ L}
        """
        comp = DecisionProblem(
            problem_id="",
            name=f"co-{self.name}",
            instance_description=self.instance_description,
        )
        return comp


@dataclass
class SearchProblem(Problem):
    """
    Search problem
    
    Find solution satisfying constraints
    """
    
    # Verification function
    verifier: Optional[Callable] = None
    
    def verify(self, instance: Any, solution: Any) -> bool:
        """
        Verify solution for instance
        """
        if self.verifier:
            return self.verifier(instance, solution)
        return False


@dataclass
class TimeComplexity:
    """
    Time complexity measure
    
    T(n) = worst-case time on inputs of size n
    """
    
    complexity_id: str
    
    # Complexity function
    function: str  # e.g., "O(n²)", "O(2^n)"
    
    # Actual function if known
    time_function: Optional[Callable] = None
    
    def __post_init__(self):
        if not self.complexity_id:
            self.complexity_id = f"time_{uuid.uuid4().hex[:8]}"
    
    def is_polynomial(self) -> bool:
        """
        Check if polynomial time
        
        T(n) = O(n^k) for some constant k
        """
        poly_indicators = ["O(n", "O(log", "Θ(n", "Θ(log"]
        return any(self.function.startswith(ind) for ind in poly_indicators)
    
    def is_exponential(self) -> bool:
        """
        Check if exponential time
        
        T(n) = O(2^n) or similar
        """
        exp_indicators = ["O(2^", "Θ(2^", "O(c^n)"]
        return any(ind in self.function for ind in exp_indicators)
    
    def asymptotic_bound(self) -> str:
        """
        Return asymptotic bound
        """
        return self.function


@dataclass
class SpaceComplexity:
    """
    Space complexity measure
    
    S(n) = worst-case space on inputs of size n
    """
    
    complexity_id: str
    
    # Complexity function
    function: str  # e.g., "O(log n)", "O(n)"
    
    # Space function
    space_function: Optional[Callable] = None
    
    def __post_init__(self):
        if not self.complexity_id:
            self.complexity_id = f"space_{uuid.uuid4().hex[:8]}"
    
    def is_logarithmic(self) -> bool:
        """
        Check if logarithmic space
        
        S(n) = O(log n)
        """
        return "log" in self.function.lower()
    
    def is_polynomial(self) -> bool:
        """
        Check if polynomial space
        
        S(n) = O(n^k)
        """
        poly_indicators = ["O(n", "Θ(n"]
        return any(self.function.startswith(ind) for ind in poly_indicators)


@dataclass
class ComplexityClass:
    """
    Complexity class
    
    Set of problems solvable with given resources
    """
    
    class_id: str
    name: str
    
    # Resource bounds
    time_bound: Optional[TimeComplexity] = None
    space_bound: Optional[SpaceComplexity] = None
    
    # Computational model
    model: str = "deterministic Turing machine"
    
    # Problems in class
    problems: Set = field(default_factory=set)
    
    # Relationships
    contains: Set = field(default_factory=set)  # C ⊆ this
    contained_in: Set = field(default_factory=set)  # this ⊆ C
    
    def __post_init__(self):
        if not self.class_id:
            self.class_id = f"class_{uuid.uuid4().hex[:8]}"
    
    def add_problem(self, problem: Problem):
        """Add problem to class"""
        self.problems.add(problem)
    
    def is_subset_of(self, other: 'ComplexityClass') -> bool:
        """
        Check if this ⊆ other
        """
        return other in self.contained_in
    
    def is_superset_of(self, other: 'ComplexityClass') -> bool:
        """
        Check if other ⊆ this
        """
        return other in self.contains
    
    def definition(self) -> str:
        """
        Formal definition of class
        """
        parts = [f"Class {self.name}"]
        
        if self.time_bound:
            parts.append(f"Time: {self.time_bound.function}")
        
        if self.space_bound:
            parts.append(f"Space: {self.space_bound.function}")
        
        parts.append(f"Model: {self.model}")
        
        return ", ".join(parts)


@dataclass
class ComputationalComplexityModule:
    """
    Computational Complexity Theory Module
    
    Study of computational resources required to solve problems
    """
    
    module_id: str
    
    # Complexity classes
    classes: Dict[str, ComplexityClass] = field(default_factory=dict)
    
    # Problems
    problems: Dict[str, Problem] = field(default_factory=dict)
    
    # Time complexities
    time_complexities: Dict[str, TimeComplexity] = field(default_factory=dict)
    
    # Space complexities
    space_complexities: Dict[str, SpaceComplexity] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.module_id:
            self.module_id = f"comp_complexity_{uuid.uuid4().hex[:8]}"
    
    def create_complexity_class(
        self,
        name: str,
        time_bound: Optional[str] = None,
        space_bound: Optional[str] = None,
        model: str = "deterministic Turing machine"
    ) -> ComplexityClass:
        """
        Create new complexity class
        """
        time_comp = None
        if time_bound:
            time_comp = TimeComplexity(
                complexity_id="",
                function=time_bound
            )
        
        space_comp = None
        if space_bound:
            space_comp = SpaceComplexity(
                complexity_id="",
                function=space_bound
            )
        
        cls = ComplexityClass(
            class_id="",
            name=name,
            time_bound=time_comp,
            space_bound=space_comp,
            model=model
        )
        
        self.classes[name] = cls
        return cls
    
    def create_decision_problem(
        self,
        name: str,
        description: str = ""
    ) -> DecisionProblem:
        """
        Create decision problem
        """
        problem = DecisionProblem(
            problem_id="",
            name=name,
            instance_description=description
        )
        
        self.problems[name] = problem
        return problem
    
    def create_search_problem(
        self,
        name: str,
        description: str = ""
    ) -> SearchProblem:
        """
        Create search problem
        """
        problem = SearchProblem(
            problem_id="",
            name=name,
            instance_description=description
        )
        
        self.problems[name] = problem
        return problem
    
    def add_inclusion(self, subset: str, superset: str):
        """
        Record that subset ⊆ superset
        """
        if subset in self.classes and superset in self.classes:
            sub_class = self.classes[subset]
            super_class = self.classes[superset]
            
            sub_class.contained_in.add(super_class)
            super_class.contains.add(sub_class)
    
    def complexity_hierarchy(self) -> List[str]:
        """
        Return known complexity hierarchy
        
        L ⊆ NL ⊆ P ⊆ NP ⊆ PSPACE ⊆ EXPTIME
        """
        return [
            "L (log space)",
            "NL (nondeterministic log space)",
            "P (polynomial time)",
            "NP (nondeterministic polynomial time)",
            "coNP (complement of NP)",
            "PSPACE (polynomial space)",
            "EXPTIME (exponential time)",
            "NEXPTIME (nondeterministic exponential time)",
        ]
    
    def statistics(self) -> Dict[str, int]:
        """
        Module statistics
        """
        return {
            'classes': len(self.classes),
            'problems': len(self.problems),
            'time_complexities': len(self.time_complexities),
            'space_complexities': len(self.space_complexities),
        }


__all__ = [
    'ComputationalComplexityModule',
    'ComplexityClass',
    'TimeComplexity',
    'SpaceComplexity',
    'Problem',
    'DecisionProblem',
    'SearchProblem',
]
