"""
Symbolic Reasoning Engine
==========================

First-order logic and rule-based reasoning.
"""

from typing import Dict, List, Optional, Any, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime


class RuleType(Enum):
    """Types of logical rules"""
    IMPLICATION = "implication"  # A -> B
    CONJUNCTION = "conjunction"  # A AND B
    DISJUNCTION = "disjunction"  # A OR B
    NEGATION = "negation"  # NOT A
    BICONDITIONAL = "biconditional"  # A <-> B
    UNIVERSAL = "universal"  # For all X
    EXISTENTIAL = "existential"  # There exists X


@dataclass
class Predicate:
    """Logical predicate"""
    name: str
    arguments: List[Any]
    negated: bool = False
    
    def __str__(self) -> str:
        args_str = ', '.join(str(arg) for arg in self.arguments)
        neg = '¬' if self.negated else ''
        return f"{neg}{self.name}({args_str})"
    
    def __hash__(self):
        return hash((self.name, tuple(self.arguments), self.negated))


@dataclass
class Fact:
    """Atomic fact"""
    predicate: Predicate
    confidence: float = 1.0
    source: str = "system"
    timestamp: datetime = field(default_factory=datetime.now)
    
    def __str__(self) -> str:
        return str(self.predicate)


@dataclass
class LogicalRule:
    """Logical inference rule"""
    rule_id: str
    rule_type: RuleType
    
    # Antecedents (premises)
    antecedents: List[Predicate] = field(default_factory=list)
    
    # Consequent (conclusion)
    consequent: Predicate = None
    
    # Metadata
    confidence: float = 1.0
    priority: int = 0
    applications: int = 0
    
    def __str__(self) -> str:
        if not self.antecedents:
            return str(self.consequent)
        
        ants = ' ∧ '.join(str(a) for a in self.antecedents)
        return f"{ants} → {self.consequent}"


class UnificationEngine:
    """Unification for pattern matching"""
    
    def __init__(self):
        self.substitutions: Dict[str, Any] = {}
    
    def unify(
        self,
        pattern1: Predicate,
        pattern2: Predicate
    ) -> Optional[Dict[str, Any]]:
        """
        Attempt to unify two predicates
        
        Returns substitution mapping if successful, None otherwise
        """
        if pattern1.name != pattern2.name:
            return None
        
        if len(pattern1.arguments) != len(pattern2.arguments):
            return None
        
        substitution = {}
        
        for arg1, arg2 in zip(pattern1.arguments, pattern2.arguments):
            # Variable (starts with uppercase or ?)
            if isinstance(arg1, str) and (arg1[0].isupper() or arg1.startswith('?')):
                if arg1 in substitution:
                    # Check consistency
                    if substitution[arg1] != arg2:
                        return None
                else:
                    substitution[arg1] = arg2
            
            elif isinstance(arg2, str) and (arg2[0].isupper() or arg2.startswith('?')):
                if arg2 in substitution:
                    if substitution[arg2] != arg1:
                        return None
                else:
                    substitution[arg2] = arg1
            
            else:
                # Both constants - must match
                if arg1 != arg2:
                    return None
        
        return substitution
    
    def apply_substitution(
        self,
        predicate: Predicate,
        substitution: Dict[str, Any]
    ) -> Predicate:
        """Apply substitution to predicate"""
        new_args = []
        
        for arg in predicate.arguments:
            if isinstance(arg, str) and arg in substitution:
                new_args.append(substitution[arg])
            else:
                new_args.append(arg)
        
        return Predicate(
            name=predicate.name,
            arguments=new_args,
            negated=predicate.negated
        )


class ForwardChainer:
    """Forward chaining inference (data-driven)"""
    
    def __init__(self):
        self.facts: Set[Fact] = set()
        self.rules: List[LogicalRule] = []
        self.inferred_facts: Set[Fact] = set()
    
    def add_fact(self, fact: Fact):
        """Add fact to knowledge base"""
        self.facts.add(fact)
    
    def add_rule(self, rule: LogicalRule):
        """Add inference rule"""
        self.rules.append(rule)
    
    def infer(self, max_iterations: int = 100) -> List[Fact]:
        """
        Perform forward chaining inference
        
        Returns list of newly inferred facts
        """
        unifier = UnificationEngine()
        new_facts = []
        
        for iteration in range(max_iterations):
            iteration_facts = []
            
            for rule in self.rules:
                # Check if all antecedents are satisfied
                substitution = {}
                all_satisfied = True
                
                for antecedent in rule.antecedents:
                    # Try to unify with known facts
                    unified = False
                    
                    for fact in self.facts.union(self.inferred_facts):
                        sub = unifier.unify(antecedent, fact.predicate)
                        if sub is not None:
                            # Merge substitutions
                            substitution.update(sub)
                            unified = True
                            break
                    
                    if not unified:
                        all_satisfied = False
                        break
                
                # If all antecedents satisfied, infer consequent
                if all_satisfied and rule.consequent:
                    # Apply substitution to consequent
                    inferred_predicate = unifier.apply_substitution(
                        rule.consequent,
                        substitution
                    )
                    
                    inferred_fact = Fact(
                        predicate=inferred_predicate,
                        confidence=rule.confidence,
                        source=f"rule:{rule.rule_id}"
                    )
                    
                    # Check if new
                    if inferred_fact not in self.inferred_facts:
                        self.inferred_facts.add(inferred_fact)
                        iteration_facts.append(inferred_fact)
                        rule.applications += 1
            
            # No new facts - terminate
            if not iteration_facts:
                break
            
            new_facts.extend(iteration_facts)
        
        return new_facts


class BackwardChainer:
    """Backward chaining inference (goal-driven)"""
    
    def __init__(self):
        self.facts: Set[Fact] = set()
        self.rules: List[LogicalRule] = []
    
    def add_fact(self, fact: Fact):
        """Add fact to knowledge base"""
        self.facts.add(fact)
    
    def add_rule(self, rule: LogicalRule):
        """Add inference rule"""
        self.rules.append(rule)
    
    def prove(
        self,
        goal: Predicate,
        depth: int = 0,
        max_depth: int = 10
    ) -> Tuple[bool, List[str]]:
        """
        Attempt to prove goal using backward chaining
        
        Returns (success, proof_chain)
        """
        if depth > max_depth:
            return False, ["Max depth exceeded"]
        
        unifier = UnificationEngine()
        
        # Check if goal is a known fact
        for fact in self.facts:
            if unifier.unify(goal, fact.predicate) is not None:
                return True, [f"Known fact: {fact}"]
        
        # Try to prove via rules
        for rule in self.rules:
            if rule.consequent is None:
                continue
            
            # Try to unify goal with rule consequent
            substitution = unifier.unify(goal, rule.consequent)
            
            if substitution is not None:
                # Try to prove all antecedents
                proof_chain = [f"Applying rule: {rule}"]
                all_proven = True
                
                for antecedent in rule.antecedents:
                    # Apply substitution
                    instantiated = unifier.apply_substitution(antecedent, substitution)
                    
                    # Recursively prove
                    proven, sub_proof = self.prove(instantiated, depth + 1, max_depth)
                    
                    if proven:
                        proof_chain.extend([f"  {s}" for s in sub_proof])
                    else:
                        all_proven = False
                        break
                
                if all_proven:
                    rule.applications += 1
                    return True, proof_chain
        
        return False, ["Goal cannot be proven"]


class SymbolicReasoner:
    """
    Symbolic Reasoning Engine
    
    Supports:
    - First-order logic
    - Forward chaining (data-driven)
    - Backward chaining (goal-driven)
    - Unification
    - Rule-based inference
    """
    
    def __init__(self):
        self.forward_chainer = ForwardChainer()
        self.backward_chainer = BackwardChainer()
        
        # Statistics
        self.stats = {
            'total_facts': 0,
            'total_rules': 0,
            'inferences': 0,
            'proofs_attempted': 0,
            'proofs_successful': 0
        }
    
    def add_fact(
        self,
        predicate: Predicate,
        confidence: float = 1.0,
        source: str = "user"
    ):
        """Add fact to knowledge base"""
        fact = Fact(
            predicate=predicate,
            confidence=confidence,
            source=source
        )
        
        self.forward_chainer.add_fact(fact)
        self.backward_chainer.add_fact(fact)
        
        self.stats['total_facts'] += 1
    
    def add_rule(self, rule: LogicalRule):
        """Add inference rule"""
        self.forward_chainer.add_rule(rule)
        self.backward_chainer.add_rule(rule)
        
        self.stats['total_rules'] += 1
    
    def forward_infer(self, max_iterations: int = 100) -> List[Fact]:
        """Perform forward chaining inference"""
        new_facts = self.forward_chainer.infer(max_iterations)
        self.stats['inferences'] += len(new_facts)
        return new_facts
    
    def prove_goal(
        self,
        goal: Predicate,
        max_depth: int = 10
    ) -> Tuple[bool, List[str]]:
        """Attempt to prove goal using backward chaining"""
        self.stats['proofs_attempted'] += 1
        
        proven, proof_chain = self.backward_chainer.prove(goal, 0, max_depth)
        
        if proven:
            self.stats['proofs_successful'] += 1
        
        return proven, proof_chain
    
    def get_facts(self) -> Set[Fact]:
        """Get all known facts"""
        return self.forward_chainer.facts.union(
            self.forward_chainer.inferred_facts
        )
    
    def get_rules(self) -> List[LogicalRule]:
        """Get all rules"""
        return self.forward_chainer.rules
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get reasoning statistics"""
        return self.stats.copy()
