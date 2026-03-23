"""
Rule Engine
===========

Rule-based reasoning and execution.
"""

from typing import Dict, List, Optional, Any, Callable, Set
from dataclasses import dataclass, field
from enum import Enum
import uuid


class RuleType(Enum):
    """Types of rules"""
    PRODUCTION = "production"  # If-then production rules
    CONSTRAINT = "constraint"  # Constraint rules
    TRANSFORMATION = "transformation"  # Data transformation
    VALIDATION = "validation"  # Validation rules
    DERIVATION = "derivation"  # Derive new facts
    REACTION = "reaction"  # Event-condition-action


@dataclass
class Condition:
    """Rule condition"""
    condition_id: str
    
    # Condition expression
    expression: str
    
    # Variables referenced
    variables: Set[str] = field(default_factory=set)
    
    # Evaluation function
    evaluator: Optional[Callable] = None
    
    def evaluate(self, context: Dict[str, Any]) -> bool:
        """Evaluate condition with context"""
        if self.evaluator:
            try:
                return self.evaluator(context)
            except:
                return False
        
        # Simple evaluation (would need expression parser)
        return False


@dataclass
class Action:
    """Rule action"""
    action_id: str
    
    # Action to perform
    action_type: str  # assert, retract, modify, execute
    
    # Target
    target: str = ""
    
    # Parameters
    parameters: Dict[str, Any] = field(default_factory=dict)
    
    # Execution function
    executor: Optional[Callable] = None
    
    def execute(self, context: Dict[str, Any]) -> Any:
        """Execute action with context"""
        if self.executor:
            try:
                return self.executor(context)
            except Exception as e:
                return f"Error: {e}"
        
        return None


@dataclass
class Rule:
    """Rule with conditions and actions"""
    rule_id: str
    name: str
    rule_type: RuleType = RuleType.PRODUCTION
    
    # Conditions (all must be true)
    conditions: List[Condition] = field(default_factory=list)
    
    # Actions (executed in order)
    actions: List[Action] = field(default_factory=list)
    
    # Priority
    priority: int = 0  # Higher = more important
    salience: int = 0  # Another term for priority
    
    # Metadata
    enabled: bool = True
    description: str = ""
    
    # Statistics
    times_fired: int = 0
    
    def add_condition(self, condition: Condition):
        """Add condition to rule"""
        self.conditions.append(condition)
    
    def add_action(self, action: Action):
        """Add action to rule"""
        self.actions.append(action)
    
    def evaluate_conditions(self, context: Dict[str, Any]) -> bool:
        """Evaluate all conditions"""
        if not self.enabled:
            return False
        
        for condition in self.conditions:
            if not condition.evaluate(context):
                return False
        
        return True
    
    def fire(self, context: Dict[str, Any]) -> List[Any]:
        """Fire rule (execute actions)"""
        results = []
        
        for action in self.actions:
            result = action.execute(context)
            results.append(result)
        
        self.times_fired += 1
        
        return results


class RuleEvaluator:
    """
    Evaluate rules against context
    
    Determines which rules should fire
    """
    
    def __init__(self):
        # Evaluation strategy
        self.strategy = "first"  # first, all, priority
        
        # Statistics
        self.stats = {
            'total_evaluations': 0,
            'total_matches': 0
        }
    
    def evaluate(
        self,
        rules: List[Rule],
        context: Dict[str, Any]
    ) -> List[Rule]:
        """Evaluate rules and return matching ones"""
        matching = []
        
        for rule in rules:
            if rule.evaluate_conditions(context):
                matching.append(rule)
                self.stats['total_matches'] += 1
        
        self.stats['total_evaluations'] += len(rules)
        
        # Sort by priority
        matching.sort(key=lambda r: (r.priority, r.salience), reverse=True)
        
        # Apply strategy
        if self.strategy == "first" and matching:
            return [matching[0]]
        elif self.strategy == "all":
            return matching
        elif self.strategy == "priority":
            # Return highest priority rules
            if matching:
                max_priority = matching[0].priority
                return [r for r in matching if r.priority == max_priority]
        
        return matching
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get evaluation statistics"""
        return self.stats.copy()


class ConflictResolver:
    """
    Resolve conflicts when multiple rules match
    
    Selects which rule(s) to fire
    """
    
    def __init__(self):
        # Resolution strategy
        self.strategy = "priority"  # priority, specificity, recent
        
        # Statistics
        self.stats = {
            'total_conflicts': 0,
            'total_resolutions': 0
        }
    
    def resolve(self, rules: List[Rule]) -> List[Rule]:
        """Resolve conflicts among matching rules"""
        if len(rules) <= 1:
            return rules
        
        self.stats['total_conflicts'] += 1
        
        if self.strategy == "priority":
            # Highest priority
            max_priority = max(r.priority for r in rules)
            selected = [r for r in rules if r.priority == max_priority]
        
        elif self.strategy == "specificity":
            # Most specific (most conditions)
            max_conditions = max(len(r.conditions) for r in rules)
            selected = [r for r in rules if len(r.conditions) == max_conditions]
        
        elif self.strategy == "recent":
            # Least fired
            min_fired = min(r.times_fired for r in rules)
            selected = [r for r in rules if r.times_fired == min_fired]
        
        else:
            selected = [rules[0]]
        
        self.stats['total_resolutions'] += 1
        
        return selected
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get resolver statistics"""
        return self.stats.copy()


class RuleEngine:
    """
    Rule engine
    
    Manages and executes rules
    """
    
    def __init__(self):
        # Rules
        self.rules: Dict[str, Rule] = {}
        
        # Components
        self.evaluator = RuleEvaluator()
        self.resolver = ConflictResolver()
        
        # Working memory (facts)
        self.working_memory: Dict[str, Any] = {}
        
        # Execution control
        self.max_iterations = 100
        
        # Statistics
        self.stats = {
            'total_rules': 0,
            'total_executions': 0,
            'total_fired': 0,
            'by_rule_type': {}
        }
    
    def add_rule(self, rule: Rule) -> str:
        """Add rule to engine"""
        self.rules[rule.rule_id] = rule
        
        self.stats['total_rules'] = len(self.rules)
        
        type_key = rule.rule_type.value
        self.stats['by_rule_type'][type_key] = (
            self.stats['by_rule_type'].get(type_key, 0) + 1
        )
        
        return rule.rule_id
    
    def remove_rule(self, rule_id: str) -> bool:
        """Remove rule from engine"""
        if rule_id in self.rules:
            rule = self.rules[rule_id]
            del self.rules[rule_id]
            
            self.stats['total_rules'] = len(self.rules)
            
            type_key = rule.rule_type.value
            self.stats['by_rule_type'][type_key] = (
                self.stats['by_rule_type'].get(type_key, 0) - 1
            )
            
            return True
        
        return False
    
    def assert_fact(self, key: str, value: Any):
        """Assert fact into working memory"""
        self.working_memory[key] = value
    
    def retract_fact(self, key: str):
        """Retract fact from working memory"""
        if key in self.working_memory:
            del self.working_memory[key]
    
    def get_fact(self, key: str) -> Optional[Any]:
        """Get fact from working memory"""
        return self.working_memory.get(key)
    
    def run(self, context: Optional[Dict[str, Any]] = None) -> List[Rule]:
        """
        Run rule engine
        
        Execute rules until no more match
        """
        if context is None:
            context = self.working_memory.copy()
        else:
            # Merge with working memory
            context = {**self.working_memory, **context}
        
        fired_rules = []
        
        for iteration in range(self.max_iterations):
            # Evaluate all rules
            matching = self.evaluator.evaluate(list(self.rules.values()), context)
            
            if not matching:
                break
            
            # Resolve conflicts
            to_fire = self.resolver.resolve(matching)
            
            if not to_fire:
                break
            
            # Fire rules
            for rule in to_fire:
                rule.fire(context)
                fired_rules.append(rule)
                self.stats['total_fired'] += 1
        
        self.stats['total_executions'] += 1
        
        return fired_rules
    
    def run_once(self, context: Optional[Dict[str, Any]] = None) -> Optional[Rule]:
        """Run engine for one cycle"""
        if context is None:
            context = self.working_memory.copy()
        else:
            context = {**self.working_memory, **context}
        
        # Evaluate all rules
        matching = self.evaluator.evaluate(list(self.rules.values()), context)
        
        if not matching:
            return None
        
        # Resolve conflicts
        to_fire = self.resolver.resolve(matching)
        
        if to_fire:
            rule = to_fire[0]
            rule.fire(context)
            self.stats['total_fired'] += 1
            return rule
        
        return None
    
    def get_matching_rules(
        self,
        context: Optional[Dict[str, Any]] = None
    ) -> List[Rule]:
        """Get rules that match current context"""
        if context is None:
            context = self.working_memory.copy()
        
        return self.evaluator.evaluate(list(self.rules.values()), context)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get engine statistics"""
        return {
            **self.stats,
            'evaluator': self.evaluator.get_statistics(),
            'resolver': self.resolver.get_statistics()
        }
