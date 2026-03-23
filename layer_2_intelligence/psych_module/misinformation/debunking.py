"""
Debunking Strategies - Evidence-based approaches to countering misinformation.

Based on research from psychology of misinformation and correction studies.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable
from enum import Enum
from datetime import datetime
import re

from ..core.base import PsychModel


class DebunkingStrategy(Enum):
    """Types of debunking strategies."""
    SIMPLE_DENIAL = "simple_denial"  # Just say it's false
    FACTUAL_CORRECTION = "factual_correction"  # Provide correct facts
    DETAILED_REFUTATION = "detailed_refutation"  # Explain why it's wrong
    INOCULATION = "inoculation"  # Pre-emptive warning
    NARRATIVE_REPLACEMENT = "narrative_replacement"  # Replace the story
    HUMOR = "humor"  # Mock the claim
    EMPATHY_FIRST = "empathy_first"  # Acknowledge then correct
    SOURCE_ATTACK = "source_attack"  # Discredit the source


class CorrectionTiming(Enum):
    """When correction is delivered relative to misinformation."""
    PRE_EXPOSURE = "pre_exposure"  # Before they see misinfo (inoculation)
    IMMEDIATE = "immediate"  # Right after exposure
    DELAYED = "delayed"  # Hours to days later
    REPEATED = "repeated"  # Multiple corrections over time


@dataclass
class DebunkingTemplate:
    """Template for constructing debunking messages."""
    name: str
    strategy: DebunkingStrategy
    structure: List[str]
    effectiveness_rating: float
    best_for: List[str]
    avoid_for: List[str]


class TruthSandwich(PsychModel):
    """
    The Truth Sandwich technique for debunking.
    
    Structure:
    1. Start with the TRUTH
    2. Warn about the myth (without repeating it fully)
    3. Explain the fallacy
    4. End with the TRUTH again
    
    Based on George Lakoff's framing research.
    """
    
    def __init__(self):
        super().__init__()
        self.templates = {
            "standard": [
                "The truth is: {truth}",
                "Some false claims suggest {myth_reference}, but this is incorrect.",
                "This claim is wrong because: {explanation}",
                "Remember: {truth}"
            ],
            "detailed": [
                "Here's what we know: {truth}",
                "You may have heard claims that {myth_reference}.",
                "These claims fail because: {explanation}",
                "The misleading claim relies on: {fallacy}",
                "The evidence actually shows: {evidence}",
                "So the truth remains: {truth}"
            ],
        }
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a truth sandwich correction."""
        truth = data.get("truth", "")
        myth = data.get("myth", "")
        explanation = data.get("explanation", "")
        evidence = data.get("evidence", "")
        fallacy = data.get("fallacy", "")
        template_type = data.get("template", "standard")
        
        # Generate myth reference without full repetition
        myth_reference = self._create_myth_reference(myth)
        
        # Build the sandwich
        template = self.templates.get(template_type, self.templates["standard"])
        
        sandwich = []
        for line in template:
            filled = line.format(
                truth=truth,
                myth_reference=myth_reference,
                explanation=explanation,
                evidence=evidence,
                fallacy=fallacy,
            )
            if filled and not any(("{" + f + "}") in filled for f in ["truth", "myth", "explanation"]):
                sandwich.append(filled)
        
        result = {
            "correction_message": "\n\n".join(sandwich),
            "structure": sandwich,
            "strategy": "truth_sandwich",
            "truth_repetitions": 2,
            "myth_repetitions": 0,  # Key: never repeat the myth fully
            "effectiveness_estimate": self._estimate_effectiveness(data),
        }
        
        self._record_analysis(result)
        return result
    
    def _create_myth_reference(self, myth: str) -> str:
        """Create a vague reference to the myth without repeating it."""
        # Reduce specificity to avoid reinforcement
        words = myth.split()
        if len(words) > 10:
            return f"claims about {words[1]} and {words[-2]}"
        else:
            return f"this type of claim"
    
    def _estimate_effectiveness(self, data: Dict[str, Any]) -> float:
        """Estimate effectiveness based on completeness."""
        score = 0.5
        if data.get("truth"):
            score += 0.15
        if data.get("explanation"):
            score += 0.15
        if data.get("evidence"):
            score += 0.1
        if data.get("fallacy"):
            score += 0.1
        return min(score, 1.0)


class InoculationTheory(PsychModel):
    """
    Pre-emptive inoculation against misinformation.
    
    Like a vaccine, expose people to weakened forms of misinformation
    along with refutations BEFORE they encounter the full strength version.
    
    Based on McGuire's inoculation theory.
    """
    
    def __init__(self):
        super().__init__()
        self.inoculation_types = {
            "logic_based": {
                "focus": "Flawed reasoning patterns",
                "effectiveness": 0.75,
                "persistence": "Long-lasting",
            },
            "source_based": {
                "focus": "Unreliable sources and motivations",
                "effectiveness": 0.70,
                "persistence": "Moderate",
            },
            "emotional": {
                "focus": "Emotional manipulation tactics",
                "effectiveness": 0.65,
                "persistence": "Variable",
            },
            "technique_based": {
                "focus": "Common manipulation techniques",
                "effectiveness": 0.80,
                "persistence": "Long-lasting",
            },
        }
        
        self.manipulation_techniques = {
            "false_experts": "Using fake or unqualified experts",
            "cherry_picking": "Selecting only supporting evidence",
            "conspiracy": "Claiming hidden conspiracies",
            "impossible_expectations": "Setting unrealistic proof standards",
            "misrepresentation": "Distorting opposing views",
            "false_equivalence": "Treating unequal things as equal",
            "ad_hominem": "Attacking the person not the argument",
            "emotional_appeal": "Using fear/anger over facts",
        }
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate inoculation message."""
        topic = data.get("topic", "")
        expected_misinfo = data.get("expected_misinformation", [])
        inoculation_type = data.get("type", "technique_based")
        audience = data.get("audience", "general")
        
        # Identify techniques likely to be used
        techniques_to_warn = data.get("techniques", list(self.manipulation_techniques.keys())[:3])
        
        # Build inoculation message
        components = {
            "warning": self._create_warning(topic, inoculation_type),
            "technique_exposure": [
                f"Watch out for {t}: {self.manipulation_techniques.get(t, 'manipulation tactic')}"
                for t in techniques_to_warn
            ],
            "weakened_example": self._create_weakened_example(expected_misinfo),
            "refutation": self._create_preemptive_refutation(expected_misinfo),
            "reinforcement": f"You now have tools to recognize manipulation about {topic}",
        }
        
        # Expected effectiveness
        type_info = self.inoculation_types.get(inoculation_type, self.inoculation_types["technique_based"])
        
        result = {
            "inoculation_message": components,
            "type": inoculation_type,
            "effectiveness_estimate": type_info["effectiveness"],
            "persistence": type_info["persistence"],
            "techniques_covered": techniques_to_warn,
            "booster_recommended_days": 30,  # Re-inoculate after 30 days
            "audience_adaptation": self._adapt_for_audience(audience),
        }
        
        self._record_analysis(result)
        return result
    
    def _create_warning(self, topic: str, inoculation_type: str) -> str:
        """Create forewarning message."""
        return (
            f"You may encounter misleading information about {topic}. "
            f"Here's how to recognize and resist manipulation attempts."
        )
    
    def _create_weakened_example(self, expected_misinfo: List[str]) -> str:
        """Create weakened version of expected misinformation."""
        if not expected_misinfo:
            return "Some may claim things that sound convincing but lack evidence."
        
        # Take first example and weaken it
        example = expected_misinfo[0]
        return f"For example, you might see claims like '{example[:50]}...' - this uses known manipulation tactics."
    
    def _create_preemptive_refutation(self, expected_misinfo: List[str]) -> List[str]:
        """Create refutations ready to deploy."""
        refutations = [
            "Always check: What's the source? Are they qualified?",
            "Look for: Is only one side of evidence shown?",
            "Ask: Is this trying to make me angry or afraid?",
            "Consider: What do multiple independent sources say?",
        ]
        return refutations
    
    def _adapt_for_audience(self, audience: str) -> Dict[str, str]:
        """Adapt messaging for specific audience."""
        adaptations = {
            "general": {"tone": "neutral", "complexity": "moderate"},
            "youth": {"tone": "casual", "complexity": "simple"},
            "elderly": {"tone": "respectful", "complexity": "clear"},
            "professional": {"tone": "formal", "complexity": "detailed"},
            "skeptical": {"tone": "evidence-heavy", "complexity": "comprehensive"},
        }
        return adaptations.get(audience, adaptations["general"])


class NarrativeReplacement(PsychModel):
    """
    Replace misinformation narratives with alternative explanations.
    
    People need explanations - simply removing a false explanation
    leaves a gap that gets filled. Provide a better story.
    """
    
    def __init__(self):
        super().__init__()
        self.narrative_elements = [
            "who",  # Characters/actors
            "what",  # Events/actions
            "why",   # Motivations
            "how",   # Mechanisms
            "when",  # Timeline
            "consequences",  # Outcomes
        ]
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate replacement narrative."""
        false_narrative = data.get("false_narrative", {})
        true_facts = data.get("true_facts", {})
        
        # Analyze what the false narrative provides
        false_elements = self._extract_elements(false_narrative)
        
        # Build replacement narrative that fills same needs
        replacement = {}
        gaps = []
        
        for element in self.narrative_elements:
            if element in false_elements:
                if element in true_facts:
                    replacement[element] = true_facts[element]
                else:
                    gaps.append(element)
                    replacement[element] = f"[Need true explanation for: {element}]"
        
        # Assess narrative completeness
        completeness = (len(self.narrative_elements) - len(gaps)) / len(self.narrative_elements)
        
        # Generate narrative text
        narrative_text = self._compose_narrative(replacement)
        
        result = {
            "replacement_narrative": replacement,
            "narrative_text": narrative_text,
            "gaps": gaps,
            "completeness": completeness,
            "effectiveness_estimate": completeness * 0.9,
            "false_elements_addressed": list(false_elements.keys()),
            "recommendations": self._get_recommendations(gaps),
        }
        
        self._record_analysis(result)
        return result
    
    def _extract_elements(self, narrative: Dict) -> Dict[str, Any]:
        """Extract narrative elements from a story."""
        elements = {}
        for element in self.narrative_elements:
            if element in narrative:
                elements[element] = narrative[element]
        return elements
    
    def _compose_narrative(self, elements: Dict[str, str]) -> str:
        """Compose elements into coherent narrative."""
        parts = []
        
        if elements.get("who"):
            parts.append(f"{elements['who']}")
        if elements.get("what"):
            parts.append(f"did {elements['what']}")
        if elements.get("when"):
            parts.append(f"during {elements['when']}")
        if elements.get("why"):
            parts.append(f"because {elements['why']}")
        if elements.get("how"):
            parts.append(f"by {elements['how']}")
        if elements.get("consequences"):
            parts.append(f"resulting in {elements['consequences']}")
        
        return " ".join(parts) + "." if parts else ""
    
    def _get_recommendations(self, gaps: List[str]) -> List[str]:
        """Recommendations for filling narrative gaps."""
        recs = []
        for gap in gaps:
            recs.append(f"Find true explanation for '{gap}' - gap weakens replacement narrative")
        
        if not gaps:
            recs.append("Narrative complete - ready for deployment")
        
        return recs


class EmpathyFirstCorrection(PsychModel):
    """
    Lead with empathy before correction.
    
    Acknowledge why the misinformation is appealing before
    providing the correction. Reduces defensive reactions.
    """
    
    def __init__(self):
        super().__init__()
        self.empathy_templates = {
            "fear_based": "It's natural to be worried about {topic}. Many people share these concerns.",
            "identity_based": "I understand this connects to values you care about, like {values}.",
            "complexity": "This is a complicated topic, and it's understandable to look for clear answers.",
            "distrust": "Given past events, it makes sense to be skeptical of {institution}.",
            "social": "I know people you trust have shared this view.",
        }
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate empathy-first correction."""
        misinformation_type = data.get("misinformation_type", "complexity")
        topic = data.get("topic", "this issue")
        values = data.get("shared_values", "safety and truth")
        institution = data.get("distrusted_institution", "authorities")
        correction = data.get("correction", "")
        
        # Select appropriate empathy opener
        template = self.empathy_templates.get(misinformation_type, self.empathy_templates["complexity"])
        empathy_statement = template.format(
            topic=topic,
            values=values,
            institution=institution,
        )
        
        # Build full message
        message_parts = [
            empathy_statement,
            "That said, looking at the evidence more closely...",
            correction,
            f"We can still {values.split(' and ')[0] if ' and ' in values else values} while understanding the full picture.",
        ]
        
        result = {
            "correction_message": "\n\n".join(message_parts),
            "empathy_type": misinformation_type,
            "empathy_statement": empathy_statement,
            "defensive_reaction_risk": self._assess_defensive_risk(data),
            "relationship_preservation": "high",
            "effectiveness_vs_direct": "+20-30% for identity-related topics",
        }
        
        self._record_analysis(result)
        return result
    
    def _assess_defensive_risk(self, data: Dict[str, Any]) -> str:
        """Assess risk of defensive reaction."""
        identity_involvement = data.get("identity_involvement", 0.5)
        emotional_investment = data.get("emotional_investment", 0.5)
        
        risk = (identity_involvement + emotional_investment) / 2
        
        if risk > 0.7:
            return "High - empathy approach strongly recommended"
        elif risk > 0.4:
            return "Moderate - empathy approach helpful"
        else:
            return "Low - direct correction may work"


class DebunkingStrategySelector(PsychModel):
    """
    Select optimal debunking strategy based on context.
    """
    
    def __init__(self):
        super().__init__()
        self.strategies = {
            DebunkingStrategy.TRUTH_SANDWICH: TruthSandwich(),
            DebunkingStrategy.INOCULATION: InoculationTheory(),
            DebunkingStrategy.NARRATIVE_REPLACEMENT: NarrativeReplacement(),
            DebunkingStrategy.EMPATHY_FIRST: EmpathyFirstCorrection(),
        }
        
        self.strategy_conditions = {
            DebunkingStrategy.SIMPLE_DENIAL: {
                "when": ["low_stakes", "simple_claim", "trusted_source"],
                "effectiveness": 0.3,
            },
            DebunkingStrategy.FACTUAL_CORRECTION: {
                "when": ["factual_error", "not_identity_related", "clear_evidence"],
                "effectiveness": 0.5,
            },
            DebunkingStrategy.DETAILED_REFUTATION: {
                "when": ["complex_claim", "engaged_audience", "has_evidence"],
                "effectiveness": 0.6,
            },
            DebunkingStrategy.INOCULATION: {
                "when": ["before_exposure", "known_threat", "captive_audience"],
                "effectiveness": 0.8,
            },
            DebunkingStrategy.NARRATIVE_REPLACEMENT: {
                "when": ["causal_claim", "needs_explanation", "has_alternative"],
                "effectiveness": 0.7,
            },
            DebunkingStrategy.EMPATHY_FIRST: {
                "when": ["identity_related", "emotional_topic", "relationship_matters"],
                "effectiveness": 0.75,
            },
        }
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Select optimal strategy."""
        conditions = data.get("conditions", [])
        timing = data.get("timing", CorrectionTiming.IMMEDIATE)
        
        # Score each strategy
        strategy_scores = {}
        for strategy, config in self.strategy_conditions.items():
            match_count = sum(1 for c in conditions if c in config["when"])
            score = (match_count / max(len(config["when"]), 1)) * config["effectiveness"]
            strategy_scores[strategy] = score
        
        # Select best strategy
        best_strategy = max(strategy_scores, key=strategy_scores.get)
        
        # Handle timing
        if timing == CorrectionTiming.PRE_EXPOSURE:
            best_strategy = DebunkingStrategy.INOCULATION
        
        result = {
            "recommended_strategy": best_strategy.value,
            "strategy_scores": {k.value: v for k, v in strategy_scores.items()},
            "conditions_matched": conditions,
            "timing": timing.value,
            "expected_effectiveness": strategy_scores[best_strategy],
            "implementation_notes": self._get_implementation_notes(best_strategy),
        }
        
        self._record_analysis(result)
        return result
    
    def _get_implementation_notes(self, strategy: DebunkingStrategy) -> List[str]:
        """Get implementation notes for strategy."""
        notes = {
            DebunkingStrategy.SIMPLE_DENIAL: [
                "Keep it short",
                "Requires high source credibility",
            ],
            DebunkingStrategy.INOCULATION: [
                "Must be delivered BEFORE exposure",
                "Include examples of manipulation techniques",
                "Plan for booster messages",
            ],
            DebunkingStrategy.NARRATIVE_REPLACEMENT: [
                "Must explain all elements the false narrative explained",
                "Causal explanations are essential",
            ],
            DebunkingStrategy.EMPATHY_FIRST: [
                "Acknowledge legitimate concerns first",
                "Find shared values to reference",
                "Maintain relationship focus",
            ],
        }
        return notes.get(strategy, ["Customize based on specific context"])


# Add missing enum value for truth sandwich
DebunkingStrategy.TRUTH_SANDWICH = "truth_sandwich"
