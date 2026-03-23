"""
Natural Language Explanations
==============================

Convert explanations to human-readable natural language.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import uuid


class TemplateType(Enum):
    """Types of explanation templates"""
    FEATURE_BASED = "feature_based"  # Based on feature importance
    RULE_BASED = "rule_based"  # Based on rules
    EXAMPLE_BASED = "example_based"  # Based on examples
    CAUSAL = "causal"  # Causal reasoning
    CONTRASTIVE = "contrastive"  # Why X not Y
    STEP_BY_STEP = "step_by_step"  # Sequential decisions
    SUMMARY = "summary"  # High-level overview


class ExplanationStyle(Enum):
    """Styles for explanation generation"""
    SIMPLE = "simple"  # Simple language
    TECHNICAL = "technical"  # Technical details
    NARRATIVE = "narrative"  # Story-like
    BULLETED = "bulleted"  # Bullet points
    CONVERSATIONAL = "conversational"  # Dialogue-like


@dataclass
class ExplanationTemplate:
    """Template for generating explanations"""
    template_id: str
    template_type: TemplateType
    
    # Template structure
    pattern: str  # Template pattern with placeholders
    required_fields: List[str] = field(default_factory=list)
    optional_fields: List[str] = field(default_factory=list)
    
    # Style
    style: ExplanationStyle = ExplanationStyle.SIMPLE
    
    def fill(self, **kwargs) -> str:
        """Fill template with values"""
        text = self.pattern
        
        # Check required fields
        for field in self.required_fields:
            if field not in kwargs:
                raise ValueError(f"Missing required field: {field}")
        
        # Fill placeholders
        for key, value in kwargs.items():
            placeholder = f"{{{key}}}"
            if placeholder in text:
                text = text.replace(placeholder, str(value))
        
        return text


class Simplifier:
    """Simplify technical explanations"""
    
    def __init__(self):
        # Technical to simple mappings
        self.simplifications = {
            'probability': 'chance',
            'confidence': 'certainty',
            'feature': 'factor',
            'attribution': 'contribution',
            'prediction': 'outcome',
            'correlation': 'relationship',
            'linear': 'straightforward',
            'gradient': 'change',
            'magnitude': 'size',
            'threshold': 'cutoff point'
        }
        
        # Statistics
        self.stats = {
            'total_simplified': 0,
            'avg_reduction': 0.0  # Character reduction
        }
    
    def simplify(self, text: str, target_level: str = "simple") -> str:
        """Simplify text to target reading level"""
        original_len = len(text)
        simplified = text
        
        if target_level in ["simple", "moderate"]:
            # Replace technical terms
            for technical, simple in self.simplifications.items():
                simplified = simplified.replace(technical, simple)
            
            # Shorten sentences
            simplified = self._shorten_sentences(simplified)
        
        # Update statistics
        self.stats['total_simplified'] += 1
        reduction = (original_len - len(simplified)) / original_len
        n = self.stats['total_simplified']
        prev_avg = self.stats['avg_reduction']
        self.stats['avg_reduction'] = (prev_avg * (n - 1) + reduction) / n
        
        return simplified
    
    def _shorten_sentences(self, text: str) -> str:
        """Break long sentences into shorter ones"""
        # Simple implementation
        sentences = text.split('. ')
        
        shortened = []
        for sentence in sentences:
            if len(sentence) > 100:
                # Try to split on conjunctions
                for conj in [', and', ', but', ', or', ', so']:
                    if conj in sentence:
                        parts = sentence.split(conj, 1)
                        shortened.extend([parts[0], parts[1].strip()])
                        break
                else:
                    shortened.append(sentence)
            else:
                shortened.append(sentence)
        
        return '. '.join(shortened)


class TextGenerator:
    """Generate explanation text"""
    
    def __init__(self):
        self.templates: Dict[TemplateType, List[ExplanationTemplate]] = {}
        
        # Initialize default templates
        self._initialize_templates()
        
        # Statistics
        self.stats = {
            'total_generated': 0,
            'by_type': {}
        }
    
    def _initialize_templates(self):
        """Initialize default templates"""
        # Feature-based templates
        self.add_template(ExplanationTemplate(
            template_id="feature_simple",
            template_type=TemplateType.FEATURE_BASED,
            pattern="The {decision} was made primarily because of {top_feature}.",
            required_fields=['decision', 'top_feature'],
            style=ExplanationStyle.SIMPLE
        ))
        
        self.add_template(ExplanationTemplate(
            template_id="feature_detailed",
            template_type=TemplateType.FEATURE_BASED,
            pattern=(
                "The {decision} was determined by analyzing {n_features} factors. "
                "The most important was {top_feature}, which contributed {importance}% "
                "to the final outcome."
            ),
            required_fields=['decision', 'n_features', 'top_feature', 'importance'],
            style=ExplanationStyle.TECHNICAL
        ))
        
        # Rule-based templates
        self.add_template(ExplanationTemplate(
            template_id="rule_simple",
            template_type=TemplateType.RULE_BASED,
            pattern="The rule '{rule}' was applied, resulting in {outcome}.",
            required_fields=['rule', 'outcome'],
            style=ExplanationStyle.SIMPLE
        ))
        
        # Contrastive templates
        self.add_template(ExplanationTemplate(
            template_id="contrast_simple",
            template_type=TemplateType.CONTRASTIVE,
            pattern=(
                "The outcome is {actual} rather than {alternative} "
                "because {reason}."
            ),
            required_fields=['actual', 'alternative', 'reason'],
            style=ExplanationStyle.SIMPLE
        ))
        
        # Step-by-step templates
        self.add_template(ExplanationTemplate(
            template_id="steps_narrative",
            template_type=TemplateType.STEP_BY_STEP,
            pattern=(
                "First, {step1}. Then, {step2}. Finally, {step3}, "
                "leading to {outcome}."
            ),
            required_fields=['step1', 'step2', 'step3', 'outcome'],
            style=ExplanationStyle.NARRATIVE
        ))
    
    def add_template(self, template: ExplanationTemplate):
        """Add explanation template"""
        if template.template_type not in self.templates:
            self.templates[template.template_type] = []
        
        self.templates[template.template_type].append(template)
    
    def generate(
        self,
        template_type: TemplateType,
        style: Optional[ExplanationStyle] = None,
        **kwargs
    ) -> str:
        """Generate explanation text"""
        # Find matching template
        templates = self.templates.get(template_type, [])
        
        if not templates:
            return f"No template for {template_type}"
        
        # Filter by style if specified
        if style:
            templates = [t for t in templates if t.style == style]
        
        if not templates:
            templates = self.templates[template_type]
        
        # Use first matching template
        template = templates[0]
        
        try:
            text = template.fill(**kwargs)
            
            # Update statistics
            self.stats['total_generated'] += 1
            type_key = template_type.value
            self.stats['by_type'][type_key] = (
                self.stats['by_type'].get(type_key, 0) + 1
            )
            
            return text
        except ValueError as e:
            return f"Error generating explanation: {e}"
    
    def generate_list(self, items: List[str], connector: str = "and") -> str:
        """Generate natural list from items"""
        if not items:
            return ""
        
        if len(items) == 1:
            return items[0]
        
        if len(items) == 2:
            return f"{items[0]} {connector} {items[1]}"
        
        # 3 or more items
        return f"{', '.join(items[:-1])}, {connector} {items[-1]}"


class NaturalLanguageExplainer:
    """
    Convert explanations to natural language
    
    Generates human-readable explanations
    """
    
    def __init__(self):
        self.generator = TextGenerator()
        self.simplifier = Simplifier()
        
        # Generated explanations
        self.explanations: Dict[str, str] = {}
        
        # Statistics
        self.stats = {
            'total_generated': 0,
            'by_style': {}
        }
    
    def explain_features(
        self,
        decision: str,
        features: List[Dict[str, Any]],
        style: ExplanationStyle = ExplanationStyle.SIMPLE
    ) -> str:
        """Explain decision based on features"""
        if not features:
            return f"The decision '{decision}' was made with no clear features."
        
        # Get top feature
        top_feature = features[0]
        
        if style == ExplanationStyle.SIMPLE:
            text = self.generator.generate(
                TemplateType.FEATURE_BASED,
                style=ExplanationStyle.SIMPLE,
                decision=decision,
                top_feature=top_feature['name']
            )
        elif style == ExplanationStyle.TECHNICAL:
            text = self.generator.generate(
                TemplateType.FEATURE_BASED,
                style=ExplanationStyle.TECHNICAL,
                decision=decision,
                n_features=len(features),
                top_feature=top_feature['name'],
                importance=int(top_feature.get('importance', 0) * 100)
            )
        else:
            # Narrative style
            feature_names = [f['name'] for f in features[:3]]
            feature_list = self.generator.generate_list(feature_names)
            
            text = (
                f"Let me explain the decision '{decision}'. "
                f"Several factors were considered: {feature_list}. "
                f"The most significant was {top_feature['name']}, "
                f"which strongly influenced the outcome."
            )
        
        # Store and return
        explanation_id = f"explain_{uuid.uuid4().hex[:8]}"
        self.explanations[explanation_id] = text
        
        self._update_stats(style)
        
        return text
    
    def explain_rules(
        self,
        rules: List[str],
        outcome: str,
        style: ExplanationStyle = ExplanationStyle.SIMPLE
    ) -> str:
        """Explain decision based on rules"""
        if not rules:
            return f"No rules were applied to reach '{outcome}'."
        
        if style == ExplanationStyle.SIMPLE:
            text = self.generator.generate(
                TemplateType.RULE_BASED,
                rule=rules[0],
                outcome=outcome
            )
        elif style == ExplanationStyle.BULLETED:
            text = f"The outcome '{outcome}' resulted from:\n"
            for i, rule in enumerate(rules, 1):
                text += f"{i}. {rule}\n"
        else:
            # Narrative
            rule_list = self.generator.generate_list(rules)
            text = (
                f"To reach the outcome '{outcome}', "
                f"the following rules were applied: {rule_list}."
            )
        
        self._update_stats(style)
        return text
    
    def explain_contrast(
        self,
        actual: str,
        alternative: str,
        reason: str,
        style: ExplanationStyle = ExplanationStyle.SIMPLE
    ) -> str:
        """Explain why actual outcome instead of alternative"""
        text = self.generator.generate(
            TemplateType.CONTRASTIVE,
            actual=actual,
            alternative=alternative,
            reason=reason
        )
        
        if style == ExplanationStyle.CONVERSATIONAL:
            text = (
                f"You might wonder why the outcome is '{actual}' "
                f"and not '{alternative}'. Well, {reason}."
            )
        
        self._update_stats(style)
        return text
    
    def explain_steps(
        self,
        steps: List[str],
        outcome: str,
        style: ExplanationStyle = ExplanationStyle.SIMPLE
    ) -> str:
        """Explain decision process step by step"""
        if not steps:
            return f"The outcome '{outcome}' was reached directly."
        
        if style == ExplanationStyle.NARRATIVE and len(steps) >= 3:
            text = self.generator.generate(
                TemplateType.STEP_BY_STEP,
                step1=steps[0],
                step2=steps[1],
                step3=steps[2],
                outcome=outcome
            )
        elif style == ExplanationStyle.BULLETED:
            text = f"Steps leading to '{outcome}':\n"
            for i, step in enumerate(steps, 1):
                text += f"{i}. {step}\n"
        else:
            # Simple sequential
            step_text = " Then, ".join(steps)
            text = f"{step_text}, resulting in {outcome}."
        
        self._update_stats(style)
        return text
    
    def simplify_explanation(
        self,
        explanation: str,
        target_level: str = "simple"
    ) -> str:
        """Simplify explanation to target reading level"""
        return self.simplifier.simplify(explanation, target_level)
    
    def _update_stats(self, style: ExplanationStyle):
        """Update statistics"""
        self.stats['total_generated'] += 1
        
        style_key = style.value
        self.stats['by_style'][style_key] = (
            self.stats['by_style'].get(style_key, 0) + 1
        )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get generation statistics"""
        return {
            **self.stats,
            'generator': self.generator.stats,
            'simplifier': self.simplifier.stats
        }
