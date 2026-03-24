"""
Logic Systems
=============

Logic-based reasoning and inference.
"""

from typing import Dict, List, Optional, Any, Set, Callable
from dataclasses import dataclass, field
from enum import Enum
import uuid


class LogicType(Enum):
    """Types of logic"""
    PROPOSITIONAL = "propositional"  # Propositional logic
    FIRST_ORDER = "first_order"  # First-order logic
    MODAL = "modal"  # Modal logic
    TEMPORAL = "temporal"  # Temporal logic
    FUZZY = "fuzzy"  # Fuzzy logic
    DEONTIC = "deontic"  # Deontic logic (obligations)


class LogicalOperator(Enum):
    """Logical operators"""
    AND = "and"
    OR = "or"
    NOT = "not"
    IMPLIES = "implies"
    IFF = "iff"  # If and only if
    XOR = "xor"  # Exclusive or


@dataclass
class Proposition:
    """Logical proposition"""
    prop_id: str
    statement: str
    
    # Truth value
    value: Optional[bool] = None
    
    # Metadata
    variables: Set[str] = field(default_factory=set)
    
    def evaluate(self, bindings: Optional[Dict[str, bool]] = None) -> Optional[bool]:
        """Evaluate proposition with variable bindings"""
        if self.value is not None:
            return self.value
        
        # Would need expression parser for complex evaluation
        return None
    
    def negate(self) -> 'Proposition':
        """Create negation of proposition"""
        return Proposition(
            prop_id=f"not_{self.prop_id}",
            statement=f"NOT ({self.statement})",
            value=not self.value if self.value is not None else None
        )


@dataclass
class Predicate:
    """First-order predicate"""
    predicate_id: str
    name: str
    
    # Arguments
    arity: int = 0  # Number of arguments
    
    # Variable bindings
    bindings: Dict[str, Any] = field(default_factory=dict)
    
    # Truth function
    truth_function: Optional[Callable] = None
    
    def apply(self, *args) -> bool:
        """Apply predicate to arguments"""
        if len(args) != self.arity:
            raise ValueError(f"Expected {self.arity} arguments, got {len(args)}")
        
        if self.truth_function:
            return self.truth_function(*args)
        
        return False
    
    def bind(self, variable: str, value: Any):
        """Bind variable to value"""
        self.bindings[variable] = value


@dataclass
class InferenceRule:
    """Inference rule"""
    rule_id: str
    name: str
    
    # Premises and conclusion
    premises: List[str] = field(default_factory=list)  # Proposition IDs
    conclusion: str = ""  # Proposition ID
    
    # Validity
    is_valid: bool = True
    
    def to_text(self) -> str:
        """Convert to text representation"""
        premises_str = ", ".join(self.premises)
        return f"{premises_str} ⊢ {self.conclusion}"


class Reasoner:
    """
    Logical reasoner
    
    Performs logical inference
    """
    
    def __init__(self, logic_type: LogicType = LogicType.PROPOSITIONAL):
        self.logic_type = logic_type
        
        # Knowledge base
        self.propositions: Dict[str, Proposition] = {}
        self.predicates: Dict[str, Predicate] = {}
        self.rules: Dict[str, InferenceRule] = {}
        
        # Derived propositions
        self.derived: Set[str] = set()
        
        # Statistics
        self.stats = {
            'total_propositions': 0,
            'total_predicates': 0,
            'total_rules': 0,
            'total_inferences': 0
        }
    
    def add_proposition(self, proposition: Proposition) -> str:
        """Add proposition"""
        self.propositions[proposition.prop_id] = proposition
        
        self.stats['total_propositions'] = len(self.propositions)
        
        return proposition.prop_id
    
    def add_predicate(self, predicate: Predicate) -> str:
        """Add predicate"""
        self.predicates[predicate.predicate_id] = predicate
        
        self.stats['total_predicates'] = len(self.predicates)
        
        return predicate.predicate_id
    
    def add_rule(self, rule: InferenceRule) -> str:
        """Add inference rule"""
        self.rules[rule.rule_id] = rule
        
        self.stats['total_rules'] = len(self.rules)
        
        return rule.rule_id
    
    def apply_rule(self, rule_id: str) -> Optional[str]:
        """Apply inference rule"""
        rule = self.rules.get(rule_id)
        
        if not rule or not rule.is_valid:
            return None
        
        # Check if all premises are true
        all_true = True
        for premise_id in rule.premises:
            premise = self.propositions.get(premise_id)
            
            if not premise or premise.value is not True:
                all_true = False
                break
        
        if all_true:
            # Derive conclusion
            conclusion = self.propositions.get(rule.conclusion)
            
            if conclusion:
                conclusion.value = True
                self.derived.add(rule.conclusion)
                self.stats['total_inferences'] += 1
                
                return rule.conclusion
        
        return None
    
    def forward_chaining(self) -> Set[str]:
        """
        Forward chaining inference
        
        Apply rules until no new conclusions
        """
        previous_derived = set()
        
        while True:
            # Try all rules
            for rule_id in self.rules.keys():
                self.apply_rule(rule_id)
            
            # Check if new conclusions derived
            if self.derived == previous_derived:
                break
            
            previous_derived = self.derived.copy()
        
        return self.derived
    
    def backward_chaining(self, goal_id: str) -> bool:
        """
        Backward chaining inference
        
        Try to prove goal proposition
        """
        goal = self.propositions.get(goal_id)
        
        if not goal:
            return False
        
        # Already known
        if goal.value is True:
            return True
        
        # Find rules that conclude goal
        for rule in self.rules.values():
            if rule.conclusion == goal_id:
                # Try to prove all premises
                all_proven = True
                
                for premise_id in rule.premises:
                    if not self.backward_chaining(premise_id):
                        all_proven = False
                        break
                
                if all_proven:
                    goal.value = True
                    self.derived.add(goal_id)
                    self.stats['total_inferences'] += 1
                    return True
        
        return False
    
    def apply_operator(
        self,
        operator: LogicalOperator,
        *prop_ids: str
    ) -> Optional[Proposition]:
        """Apply logical operator to propositions"""
        propositions = [self.propositions.get(pid) for pid in prop_ids]
        
        if any(p is None for p in propositions):
            return None
        
        # Evaluate based on operator
        if operator == LogicalOperator.AND:
            value = all(p.value for p in propositions if p.value is not None)
            statement = f"({' AND '.join(p.statement for p in propositions)})"
        
        elif operator == LogicalOperator.OR:
            value = any(p.value for p in propositions if p.value is not None)
            statement = f"({' OR '.join(p.statement for p in propositions)})"
        
        elif operator == LogicalOperator.NOT:
            if len(propositions) != 1:
                return None
            value = not propositions[0].value if propositions[0].value is not None else None
            statement = f"NOT ({propositions[0].statement})"
        
        elif operator == LogicalOperator.IMPLIES:
            if len(propositions) != 2:
                return None
            # A implies B = not A or B
            p1_val = propositions[0].value
            p2_val = propositions[1].value
            if p1_val is not None and p2_val is not None:
                value = (not p1_val) or p2_val
            else:
                value = None
            statement = f"({propositions[0].statement} ⇒ {propositions[1].statement})"
        
        elif operator == LogicalOperator.IFF:
            if len(propositions) != 2:
                return None
            p1_val = propositions[0].value
            p2_val = propositions[1].value
            if p1_val is not None and p2_val is not None:
                value = p1_val == p2_val
            else:
                value = None
            statement = f"({propositions[0].statement} ⇔ {propositions[1].statement})"
        
        else:
            return None
        
        # Create result proposition
        result = Proposition(
            prop_id=f"prop_{uuid.uuid4().hex[:8]}",
            statement=statement,
            value=value
        )
        
        return result
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get reasoner statistics"""
        return self.stats.copy()


class LogicSystem:
    """
    Logic system
    
    Manages logical reasoning
    """
    
    def __init__(self, logic_type: LogicType = LogicType.PROPOSITIONAL):
        self.logic_type = logic_type
        
        # Reasoners
        self.reasoners: Dict[str, Reasoner] = {}
        self.default_reasoner = Reasoner(logic_type)
        self.reasoners["default"] = self.default_reasoner
        
        # Statistics
        self.stats = {
            'total_reasoners': 1,
            'total_inferences': 0
        }
    
    def create_reasoner(
        self,
        name: str,
        logic_type: Optional[LogicType] = None
    ) -> Reasoner:
        """Create new reasoner"""
        if logic_type is None:
            logic_type = self.logic_type
        
        reasoner = Reasoner(logic_type)
        self.reasoners[name] = reasoner
        
        self.stats['total_reasoners'] = len(self.reasoners)
        
        return reasoner
    
    def get_reasoner(self, name: str = "default") -> Optional[Reasoner]:
        """Get reasoner by name"""
        return self.reasoners.get(name)
    
    def assert_proposition(
        self,
        statement: str,
        value: bool,
        reasoner_name: str = "default"
    ) -> str:
        """Assert proposition in reasoner"""
        reasoner = self.reasoners.get(reasoner_name, self.default_reasoner)
        
        proposition = Proposition(
            prop_id=f"prop_{uuid.uuid4().hex[:8]}",
            statement=statement,
            value=value
        )
        
        return reasoner.add_proposition(proposition)
    
    def infer(
        self,
        method: str = "forward",
        goal: Optional[str] = None,
        reasoner_name: str = "default"
    ) -> Set[str]:
        """Perform inference"""
        reasoner = self.reasoners.get(reasoner_name, self.default_reasoner)
        
        if method == "forward":
            derived = reasoner.forward_chaining()
        elif method == "backward" and goal:
            success = reasoner.backward_chaining(goal)
            derived = {goal} if success else set()
        else:
            derived = set()
        
        self.stats['total_inferences'] += len(derived)
        
        return derived
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get system statistics"""
        return self.stats.copy()
