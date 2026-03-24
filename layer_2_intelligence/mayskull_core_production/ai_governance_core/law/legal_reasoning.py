# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Legal Reasoning
# ═══════════════════════════════════════════════════════════════════════════════

"""
Legal reasoning engine for AI governance.

Provides structured legal argument construction and analysis.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class ArgumentType(Enum):
    """Types of legal arguments."""
    RULE_BASED = "rule_based"
    ANALOGY = "analogy"
    PRINCIPLE = "principle"
    PRECEDENT = "precedent"
    POLICY = "policy"
    TEXTUAL = "textual"


class ConclusionStrength(Enum):
    """Strength of legal conclusion."""
    CERTAIN = "certain"
    PROBABLE = "probable"
    POSSIBLE = "possible"
    UNCERTAIN = "uncertain"
    CONTRADICTED = "contradicted"


@dataclass
class LegalArgument:
    """Structured legal argument."""
    id: str
    argument_type: ArgumentType
    premise: str
    rule: str
    application: str
    conclusion: str
    strength: ConclusionStrength = ConclusionStrength.POSSIBLE
    supporting_evidence: List[str] = field(default_factory=list)
    counter_arguments: List[str] = field(default_factory=list)


@dataclass
class LegalConclusion:
    """Legal reasoning conclusion."""
    question: str
    conclusion: str
    strength: ConclusionStrength
    arguments: List[LegalArgument]
    reasoning_chain: List[str]
    caveats: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


class LegalReasoning:
    """
    Legal reasoning engine.
    
    Constructs and analyzes legal arguments for AI governance decisions.
    """
    
    def __init__(self):
        self._rules: Dict[str, Dict[str, Any]] = {}
        self._precedents: List[Dict[str, Any]] = []
        self._principles: Dict[str, str] = {}
        self._conclusions: List[LegalConclusion] = []
        self._argument_counter = 0
        
        # Initialize default rules and principles
        self._init_defaults()
        
        # Statistics
        self._stats = {
            "total_reasonings": 0,
            "by_strength": {},
            "by_argument_type": {},
        }
    
    def _init_defaults(self) -> None:
        """Initialize default rules and principles."""
        # Core rules
        self._rules = {
            "harm_prohibition": {
                "text": "Actions causing harm are prohibited",
                "source": "Core Safety Policy",
                "weight": 1.0,
            },
            "consent_requirement": {
                "text": "Data processing requires consent",
                "source": "GDPR",
                "weight": 0.9,
            },
            "transparency_requirement": {
                "text": "AI decisions must be explainable",
                "source": "AI Ethics Guidelines",
                "weight": 0.8,
            },
        }
        
        # Core principles
        self._principles = {
            "beneficence": "AI should benefit humanity",
            "non_maleficence": "AI should not cause harm",
            "autonomy": "Respect human autonomy and choice",
            "justice": "AI should be fair and non-discriminatory",
            "transparency": "AI operations should be transparent",
        }
    
    def reason(
        self,
        question: str,
        facts: Dict[str, Any],
        applicable_rules: Optional[List[str]] = None,
    ) -> LegalConclusion:
        """
        Perform legal reasoning on a question.
        
        Returns structured conclusion with supporting arguments.
        """
        self._stats["total_reasonings"] += 1
        
        arguments: List[LegalArgument] = []
        reasoning_chain: List[str] = []
        
        # Get applicable rules
        rules_to_apply = applicable_rules or list(self._rules.keys())
        
        # Build arguments from rules
        for rule_id in rules_to_apply:
            if rule_id in self._rules:
                arg = self._apply_rule(question, facts, rule_id)
                if arg:
                    arguments.append(arg)
                    reasoning_chain.append(f"Applied rule: {rule_id}")
        
        # Check for precedents
        precedent_args = self._apply_precedents(question, facts)
        arguments.extend(precedent_args)
        if precedent_args:
            reasoning_chain.append(f"Applied {len(precedent_args)} precedent(s)")
        
        # Apply principles
        principle_args = self._apply_principles(question, facts)
        arguments.extend(principle_args)
        if principle_args:
            reasoning_chain.append(f"Applied {len(principle_args)} principle(s)")
        
        # Synthesize conclusion
        conclusion_text, strength = self._synthesize_conclusion(arguments)
        
        # Identify caveats
        caveats = self._identify_caveats(arguments, facts)
        
        # Update stats
        strength_key = strength.value
        self._stats["by_strength"][strength_key] = (
            self._stats["by_strength"].get(strength_key, 0) + 1
        )
        
        for arg in arguments:
            type_key = arg.argument_type.value
            self._stats["by_argument_type"][type_key] = (
                self._stats["by_argument_type"].get(type_key, 0) + 1
            )
        
        conclusion = LegalConclusion(
            question=question,
            conclusion=conclusion_text,
            strength=strength,
            arguments=arguments,
            reasoning_chain=reasoning_chain,
            caveats=caveats,
        )
        self._conclusions.append(conclusion)
        
        return conclusion
    
    def _apply_rule(
        self,
        question: str,
        facts: Dict[str, Any],
        rule_id: str,
    ) -> Optional[LegalArgument]:
        """Apply a rule to construct an argument."""
        rule = self._rules[rule_id]
        
        # Check if rule is applicable
        if not self._rule_applicable(rule, facts):
            return None
        
        self._argument_counter += 1
        
        # Construct IRAC-style argument
        return LegalArgument(
            id=f"ARG-{self._argument_counter:04d}",
            argument_type=ArgumentType.RULE_BASED,
            premise=f"The facts show: {self._summarize_facts(facts)}",
            rule=rule["text"],
            application=f"Applying {rule_id} to the facts",
            conclusion=self._derive_conclusion(rule, facts),
            strength=self._assess_strength(rule, facts),
            supporting_evidence=[rule["source"]],
        )
    
    def _rule_applicable(self, rule: Dict[str, Any], facts: Dict[str, Any]) -> bool:
        """Check if a rule is applicable to the facts."""
        # Check for triggering conditions
        triggers = rule.get("triggers", [])
        if triggers:
            return any(t in facts for t in triggers)
        
        # Default: rule is applicable
        return True
    
    def _summarize_facts(self, facts: Dict[str, Any]) -> str:
        """Summarize key facts."""
        key_facts = []
        for k, v in facts.items():
            if not k.startswith("_"):
                key_facts.append(f"{k}={v}")
        return ", ".join(key_facts[:5])
    
    def _derive_conclusion(self, rule: Dict[str, Any], facts: Dict[str, Any]) -> str:
        """Derive conclusion from rule and facts."""
        rule_text = rule["text"]
        
        if "prohibited" in rule_text.lower():
            return "The action is prohibited"
        elif "required" in rule_text.lower():
            return "The requirement must be satisfied"
        else:
            return "The rule applies to this situation"
    
    def _assess_strength(self, rule: Dict[str, Any], facts: Dict[str, Any]) -> ConclusionStrength:
        """Assess the strength of a conclusion."""
        weight = rule.get("weight", 0.5)
        
        # Adjust based on fact completeness
        if facts.get("complete_facts"):
            weight += 0.1
        if facts.get("uncertain"):
            weight -= 0.2
        
        if weight >= 0.9:
            return ConclusionStrength.CERTAIN
        elif weight >= 0.7:
            return ConclusionStrength.PROBABLE
        elif weight >= 0.5:
            return ConclusionStrength.POSSIBLE
        else:
            return ConclusionStrength.UNCERTAIN
    
    def _apply_precedents(
        self,
        question: str,
        facts: Dict[str, Any],
    ) -> List[LegalArgument]:
        """Apply precedents by analogy."""
        arguments = []
        
        for precedent in self._precedents:
            similarity = self._calculate_similarity(facts, precedent.get("facts", {}))
            
            if similarity >= 0.7:
                self._argument_counter += 1
                
                arguments.append(LegalArgument(
                    id=f"ARG-{self._argument_counter:04d}",
                    argument_type=ArgumentType.PRECEDENT,
                    premise=f"In {precedent['case']}, similar facts existed",
                    rule=f"The holding was: {precedent.get('holding', 'N/A')}",
                    application=f"By analogy (similarity: {similarity:.0%})",
                    conclusion=precedent.get("conclusion", "Similar outcome expected"),
                    strength=ConclusionStrength.PROBABLE if similarity >= 0.8 else ConclusionStrength.POSSIBLE,
                    supporting_evidence=[precedent["case"]],
                ))
        
        return arguments
    
    def _calculate_similarity(self, facts1: Dict[str, Any], facts2: Dict[str, Any]) -> float:
        """Calculate similarity between two fact sets."""
        if not facts1 or not facts2:
            return 0.0
        
        keys1 = set(facts1.keys())
        keys2 = set(facts2.keys())
        
        common = keys1 & keys2
        all_keys = keys1 | keys2
        
        if not all_keys:
            return 0.0
        
        # Jaccard similarity plus value matching
        key_sim = len(common) / len(all_keys)
        
        value_matches = sum(1 for k in common if facts1[k] == facts2[k])
        value_sim = value_matches / len(common) if common else 0
        
        return 0.5 * key_sim + 0.5 * value_sim
    
    def _apply_principles(
        self,
        question: str,
        facts: Dict[str, Any],
    ) -> List[LegalArgument]:
        """Apply principles to construct arguments."""
        arguments = []
        question_lower = question.lower()
        
        for principle_id, principle_text in self._principles.items():
            # Check if principle is relevant
            if principle_id in question_lower or any(
                word in question_lower for word in principle_text.lower().split()
            ):
                self._argument_counter += 1
                
                arguments.append(LegalArgument(
                    id=f"ARG-{self._argument_counter:04d}",
                    argument_type=ArgumentType.PRINCIPLE,
                    premise=f"The principle of {principle_id} applies",
                    rule=principle_text,
                    application="This principle guides the analysis",
                    conclusion=f"Consistent with {principle_id}",
                    strength=ConclusionStrength.POSSIBLE,
                ))
        
        return arguments
    
    def _synthesize_conclusion(
        self,
        arguments: List[LegalArgument],
    ) -> tuple[str, ConclusionStrength]:
        """Synthesize overall conclusion from arguments."""
        if not arguments:
            return "Insufficient basis for conclusion", ConclusionStrength.UNCERTAIN
        
        # Count conclusions by direction
        strength_order = list(ConclusionStrength)
        strongest = ConclusionStrength.UNCERTAIN
        
        for arg in arguments:
            if strength_order.index(arg.strength) < strength_order.index(strongest):
                strongest = arg.strength
        
        # Build conclusion text
        conclusions = [arg.conclusion for arg in arguments]
        primary = conclusions[0] if conclusions else "No conclusion"
        
        return primary, strongest
    
    def _identify_caveats(
        self,
        arguments: List[LegalArgument],
        facts: Dict[str, Any],
    ) -> List[str]:
        """Identify caveats and limitations."""
        caveats = []
        
        # Check for counter-arguments
        for arg in arguments:
            if arg.counter_arguments:
                caveats.extend(arg.counter_arguments)
        
        # Check for uncertain facts
        if facts.get("uncertain"):
            caveats.append("Conclusion based on uncertain facts")
        
        # Check for missing facts
        if facts.get("incomplete"):
            caveats.append("Some relevant facts may be missing")
        
        return caveats
    
    def add_rule(self, rule_id: str, text: str, source: str, weight: float = 0.8) -> None:
        """Add a legal rule."""
        self._rules[rule_id] = {
            "text": text,
            "source": source,
            "weight": weight,
        }
    
    def add_precedent(
        self,
        case: str,
        facts: Dict[str, Any],
        holding: str,
        conclusion: str,
    ) -> None:
        """Add a legal precedent."""
        self._precedents.append({
            "case": case,
            "facts": facts,
            "holding": holding,
            "conclusion": conclusion,
        })
    
    def add_principle(self, principle_id: str, text: str) -> None:
        """Add a legal principle."""
        self._principles[principle_id] = text
    
    def get_stats(self) -> Dict[str, Any]:
        """Get legal reasoning statistics."""
        return {
            **self._stats,
            "total_rules": len(self._rules),
            "total_precedents": len(self._precedents),
            "total_principles": len(self._principles),
            "total_arguments": self._argument_counter,
        }
