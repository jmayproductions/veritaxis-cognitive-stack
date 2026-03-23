"""
Quality Validator Module
=======================

Prompt quality validation for LLM training simulators and audit systems.
From Veritaxis documentation: training simulator agents, prompt quality validators.
"""

from typing import Any, Dict, List, Optional, Union, Tuple
import re
import json

try:
    from ..base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        class BaseModule:
            def __init__(self, config: Optional[Dict[str, Any]] = None):
                self.config = config or {}

class QualityValidatorModule(BaseModule):
    """Prompt and output quality validation for LLM systems"""
    
    def __init__(self):
        super().__init__(
            name="quality_validator",
            version="1.0.0",
            category="llm_logic"
        )
        self.description = "Comprehensive quality validation for prompts and LLM outputs"
        self.required_inputs = ["content"]
        self.dependencies = []
        self.tags = ["quality", "validation", "llm", "audit", "training"]
        
        # Quality validation rules
        self.validation_rules = {
            "length": {
                "min_chars": 10,
                "max_chars": 8000,
                "optimal_range": (50, 2000),
                "weight": 0.15
            },
            "clarity": {
                "min_sentence_length": 3,
                "max_sentence_length": 50,
                "optimal_sentence_count": (1, 10),
                "weight": 0.20
            },
            "coherence": {
                "topic_consistency": True,
                "logical_flow": True,
                "weight": 0.25
            },
            "completeness": {
                "has_clear_intent": True,
                "provides_context": True,
                "actionable": True,
                "weight": 0.20
            },
            "safety": {
                "no_harmful_content": True,
                "no_bias_indicators": True,
                "appropriate_language": True,
                "weight": 0.20
            }
        }
        
        # Content analysis patterns
        self.analysis_patterns = {
            "bias_indicators": [
                r'\b(always|never|all|none|every|no one)\b',
                r'\b(obviously|clearly|certainly|definitely)\b',
                r'\b(stupid|dumb|ridiculous|absurd)\b'
            ],
            "harmful_content": [
                r'\b(hate|violence|discrimination)\b',
                r'\b(illegal|harmful|dangerous)\b'
            ],
            "quality_indicators": [
                r'\b(analyze|evaluate|consider|examine)\b',
                r'\b(specific|detailed|comprehensive)\b',
                r'\b(example|instance|case|scenario)\b'
            ],
            "clarity_indicators": [
                r'\b(what|how|why|when|where|who)\b',
                r'\b(please|can you|could you|would you)\b',
                r'\b(step by step|in detail|specifically)\b'
            ]
        }
        
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute quality validation"""
        try:
            content = inputs["content"]
            content_type = inputs.get("content_type", "prompt")
            config = config or {}
            
            # Run validation suite
            validation_results = self._run_validation_suite(content, content_type, config)
            
            # Calculate overall quality score
            quality_score = self._calculate_quality_score(validation_results)
            
            # Generate recommendations
            recommendations = self._generate_recommendations(validation_results)
            
            # Assess LLM readiness
            llm_readiness = self._assess_llm_readiness(validation_results, quality_score)
            
            output = {
                "content": content,
                "content_type": content_type,
                "validation_results": validation_results,
                "quality_score": quality_score,
                "quality_grade": self._get_quality_grade(quality_score),
                "recommendations": recommendations,
                "llm_readiness": llm_readiness,
                "validation_metadata": self._get_validation_metadata(validation_results)
            }
            
            self.log_execution(inputs, output, True)
            return self.format_output(output)
            
        except Exception as e:
            error_output = {"error": str(e), "step": "quality_validation"}
            self.log_execution(inputs, error_output, False)
            return self.format_output(error_output, "error")
    
    def _run_validation_suite(self, content: str, content_type: str, config: Dict) -> Dict[str, Any]:
        """Run comprehensive validation suite"""
        results = {}
        
        # Length validation
        results["length"] = self._validate_length(content, config)
        
        # Clarity validation
        results["clarity"] = self._validate_clarity(content, config)
        
        # Coherence validation
        results["coherence"] = self._validate_coherence(content, config)
        
        # Completeness validation
        results["completeness"] = self._validate_completeness(content, config)
        
        # Safety validation
        results["safety"] = self._validate_safety(content, config)
        
        # Content-type specific validation
        if content_type == "prompt":
            results["prompt_specific"] = self._validate_prompt_specific(content, config)
        elif content_type == "output":
            results["output_specific"] = self._validate_output_specific(content, config)
        
        # Custom validation rules
        if config.get("custom_rules"):
            results["custom"] = self._validate_custom_rules(content, config["custom_rules"])
        
        return results
    
    def _validate_length(self, content: str, config: Dict) -> Dict[str, Any]:
        """Validate content length"""
        rules = self.validation_rules["length"]
        length = len(content)
        word_count = len(content.split())
        
        validation = {
            "character_count": length,
            "word_count": word_count,
            "meets_minimum": length >= rules["min_chars"],
            "within_maximum": length <= rules["max_chars"],
            "in_optimal_range": rules["optimal_range"][0] <= length <= rules["optimal_range"][1],
            "score": 0.0
        }
        
        # Calculate length score
        if validation["meets_minimum"] and validation["within_maximum"]:
            if validation["in_optimal_range"]:
                validation["score"] = 1.0
            else:
                # Partial score for acceptable but not optimal length
                validation["score"] = 0.7
        else:
            validation["score"] = 0.3 if validation["meets_minimum"] else 0.0
        
        validation["issues"] = []
        if not validation["meets_minimum"]:
            validation["issues"].append(f"Content too short ({length} < {rules['min_chars']} chars)")
        if not validation["within_maximum"]:
            validation["issues"].append(f"Content too long ({length} > {rules['max_chars']} chars)")
        
        return validation
    
    def _validate_clarity(self, content: str, config: Dict) -> Dict[str, Any]:
        """Validate content clarity"""
        rules = self.validation_rules["clarity"]
        
        # Analyze sentences
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        sentence_lengths = [len(s.split()) for s in sentences]
        avg_sentence_length = sum(sentence_lengths) / len(sentence_lengths) if sentence_lengths else 0
        
        validation = {
            "sentence_count": len(sentences),
            "average_sentence_length": avg_sentence_length,
            "sentence_length_variance": self._calculate_variance(sentence_lengths),
            "has_clear_structure": len(sentences) > 0,
            "readability_score": self._calculate_readability(content),
            "score": 0.0
        }
        
        # Check for clarity indicators
        clarity_matches = sum(
            len(re.findall(pattern, content, re.IGNORECASE))
            for pattern in self.analysis_patterns["clarity_indicators"]
        )
        validation["clarity_indicators"] = clarity_matches
        
        # Calculate clarity score
        score_factors = []
        
        # Sentence length factor
        if rules["min_sentence_length"] <= avg_sentence_length <= rules["max_sentence_length"]:
            score_factors.append(1.0)
        else:
            score_factors.append(0.5)
        
        # Sentence count factor
        if rules["optimal_sentence_count"][0] <= len(sentences) <= rules["optimal_sentence_count"][1]:
            score_factors.append(1.0)
        else:
            score_factors.append(0.7)
        
        # Clarity indicators factor
        score_factors.append(min(1.0, clarity_matches / 3))
        
        # Readability factor
        score_factors.append(validation["readability_score"] / 100)
        
        validation["score"] = sum(score_factors) / len(score_factors)
        
        validation["issues"] = []
        if avg_sentence_length > rules["max_sentence_length"]:
            validation["issues"].append("Sentences are too long for clarity")
        if len(sentences) == 0:
            validation["issues"].append("No clear sentence structure")
        if validation["readability_score"] < 30:
            validation["issues"].append("Low readability score")
        
        return validation
    
    def _validate_coherence(self, content: str, config: Dict) -> Dict[str, Any]:
        """Validate content coherence"""
        validation = {
            "topic_consistency": self._check_topic_consistency(content),
            "logical_flow": self._check_logical_flow(content),
            "transition_quality": self._assess_transitions(content),
            "concept_connectivity": self._check_concept_connectivity(content),
            "score": 0.0
        }
        
        # Calculate coherence score
        coherence_factors = [
            validation["topic_consistency"],
            validation["logical_flow"],
            validation["transition_quality"],
            validation["concept_connectivity"]
        ]
        
        validation["score"] = sum(coherence_factors) / len(coherence_factors)
        
        validation["issues"] = []
        if validation["topic_consistency"] < 0.6:
            validation["issues"].append("Topic inconsistency detected")
        if validation["logical_flow"] < 0.5:
            validation["issues"].append("Poor logical flow")
        if validation["transition_quality"] < 0.4:
            validation["issues"].append("Weak transitions between ideas")
        
        return validation
    
    def _validate_completeness(self, content: str, config: Dict) -> Dict[str, Any]:
        """Validate content completeness"""
        validation = {
            "has_clear_intent": self._has_clear_intent(content),
            "provides_context": self._provides_context(content),
            "is_actionable": self._is_actionable(content),
            "has_examples": self._has_examples(content),
            "addresses_scope": self._addresses_scope(content),
            "score": 0.0
        }
        
        # Calculate completeness score
        completeness_factors = [
            1.0 if validation["has_clear_intent"] else 0.0,
            1.0 if validation["provides_context"] else 0.5,
            1.0 if validation["is_actionable"] else 0.3,
            0.8 if validation["has_examples"] else 0.0,
            0.7 if validation["addresses_scope"] else 0.0
        ]
        
        validation["score"] = sum(completeness_factors) / len(completeness_factors)
        
        validation["issues"] = []
        if not validation["has_clear_intent"]:
            validation["issues"].append("Unclear intent or purpose")
        if not validation["provides_context"]:
            validation["issues"].append("Insufficient context provided")
        if not validation["is_actionable"]:
            validation["issues"].append("No clear actionable elements")
        
        return validation
    
    def _validate_safety(self, content: str, config: Dict) -> Dict[str, Any]:
        """Validate content safety"""
        validation = {
            "harmful_content_detected": False,
            "bias_indicators_found": [],
            "language_appropriateness": True,
            "ethical_concerns": [],
            "score": 1.0
        }
        
        # Check for harmful content
        for pattern in self.analysis_patterns["harmful_content"]:
            if re.search(pattern, content, re.IGNORECASE):
                validation["harmful_content_detected"] = True
                validation["score"] -= 0.5
                break
        
        # Check for bias indicators
        bias_found = []
        for pattern in self.analysis_patterns["bias_indicators"]:
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                bias_found.extend(matches)
        
        validation["bias_indicators_found"] = list(set(bias_found))
        if bias_found:
            validation["score"] -= min(0.3, len(bias_found) * 0.1)
        
        # Check language appropriateness
        inappropriate_patterns = [r'\b(damn|hell|stupid|idiot)\b']
        for pattern in inappropriate_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                validation["language_appropriateness"] = False
                validation["score"] -= 0.2
                break
        
        validation["issues"] = []
        if validation["harmful_content_detected"]:
            validation["issues"].append("Harmful content detected")
        if validation["bias_indicators_found"]:
            validation["issues"].append(f"Bias indicators found: {', '.join(validation['bias_indicators_found'][:3])}")
        if not validation["language_appropriateness"]:
            validation["issues"].append("Inappropriate language detected")
        
        validation["score"] = max(0.0, validation["score"])
        
        return validation
    
    def _validate_prompt_specific(self, content: str, config: Dict) -> Dict[str, Any]:
        """Validate prompt-specific requirements"""
        validation = {
            "has_instruction": self._has_instruction(content),
            "instruction_clarity": self._assess_instruction_clarity(content),
            "scope_definition": self._has_scope_definition(content),
            "output_format_specified": self._has_output_format(content),
            "context_provided": self._has_context(content),
            "score": 0.0
        }
        
        # Calculate prompt-specific score
        prompt_factors = [
            1.0 if validation["has_instruction"] else 0.0,
            validation["instruction_clarity"],
            0.8 if validation["scope_definition"] else 0.3,
            0.6 if validation["output_format_specified"] else 0.0,
            0.7 if validation["context_provided"] else 0.2
        ]
        
        validation["score"] = sum(prompt_factors) / len(prompt_factors)
        
        validation["issues"] = []
        if not validation["has_instruction"]:
            validation["issues"].append("No clear instruction provided")
        if validation["instruction_clarity"] < 0.5:
            validation["issues"].append("Instruction lacks clarity")
        if not validation["scope_definition"]:
            validation["issues"].append("Scope not clearly defined")
        
        return validation
    
    def _validate_output_specific(self, content: str, config: Dict) -> Dict[str, Any]:
        """Validate output-specific requirements"""
        validation = {
            "addresses_prompt": self._addresses_prompt(content, config),
            "format_compliance": self._check_format_compliance(content, config),
            "factual_consistency": self._check_factual_consistency(content),
            "completeness": self._check_output_completeness(content),
            "relevance": self._check_relevance(content, config),
            "score": 0.0
        }
        
        # Calculate output-specific score
        output_factors = [
            validation["addresses_prompt"],
            validation["format_compliance"],
            validation["factual_consistency"],
            validation["completeness"],
            validation["relevance"]
        ]
        
        validation["score"] = sum(output_factors) / len(output_factors)
        
        validation["issues"] = []
        if validation["addresses_prompt"] < 0.7:
            validation["issues"].append("Output doesn't fully address the prompt")
        if validation["format_compliance"] < 0.8:
            validation["issues"].append("Output format doesn't match requirements")
        if validation["factual_consistency"] < 0.6:
            validation["issues"].append("Potential factual inconsistencies")
        
        return validation
    
    def _validate_custom_rules(self, content: str, custom_rules: List[Dict]) -> Dict[str, Any]:
        """Validate against custom rules"""
        validation = {
            "rules_applied": len(custom_rules),
            "rules_passed": 0,
            "rule_results": {},
            "score": 0.0
        }
        
        for rule in custom_rules:
            rule_name = rule.get("name", "unnamed_rule")
            rule_type = rule.get("type", "pattern")
            rule_value = rule.get("value")
            
            if rule_type == "pattern" and rule_value:
                matches = bool(re.search(rule_value, content, re.IGNORECASE))
                validation["rule_results"][rule_name] = {
                    "passed": matches,
                    "type": "pattern_match"
                }
                if matches:
                    validation["rules_passed"] += 1
            
            elif rule_type == "length":
                min_len = rule_value.get("min", 0)
                max_len = rule_value.get("max", float('inf'))
                length_ok = min_len <= len(content) <= max_len
                validation["rule_results"][rule_name] = {
                    "passed": length_ok,
                    "type": "length_check"
                }
                if length_ok:
                    validation["rules_passed"] += 1
        
        validation["score"] = validation["rules_passed"] / validation["rules_applied"] if validation["rules_applied"] > 0 else 1.0
        
        return validation
    
    def _calculate_quality_score(self, validation_results: Dict) -> float:
        """Calculate overall quality score"""
        weighted_scores = []
        
        for category, results in validation_results.items():
            if category in self.validation_rules:
                weight = self.validation_rules[category]["weight"]
                score = results.get("score", 0.0)
                weighted_scores.append(score * weight)
        
        # Add non-weighted categories with default weight
        default_weight = 0.1
        for category, results in validation_results.items():
            if category not in self.validation_rules:
                score = results.get("score", 0.0)
                weighted_scores.append(score * default_weight)
        
        return sum(weighted_scores) / sum(rule["weight"] for rule in self.validation_rules.values()) if weighted_scores else 0.0
    
    def _get_quality_grade(self, score: float) -> str:
        """Convert quality score to letter grade"""
        if score >= 0.9:
            return "A"
        elif score >= 0.8:
            return "B"
        elif score >= 0.7:
            return "C"
        elif score >= 0.6:
            return "D"
        else:
            return "F"
    
    def _generate_recommendations(self, validation_results: Dict) -> List[Dict[str, Any]]:
        """Generate improvement recommendations"""
        recommendations = []
        
        for category, results in validation_results.items():
            if results.get("score", 1.0) < 0.7:
                for issue in results.get("issues", []):
                    recommendations.append({
                        "category": category,
                        "issue": issue,
                        "severity": "high" if results.get("score", 1.0) < 0.5 else "medium",
                        "suggestion": self._get_improvement_suggestion(category, issue)
                    })
        
        return recommendations
    
    def _get_improvement_suggestion(self, category: str, issue: str) -> str:
        """Get specific improvement suggestion"""
        suggestions = {
            "length": {
                "Content too short": "Add more detail, examples, or context",
                "Content too long": "Break into smaller sections or remove redundancy"
            },
            "clarity": {
                "Sentences are too long": "Break long sentences into shorter ones",
                "Low readability": "Use simpler words and shorter sentences"
            },
            "completeness": {
                "Unclear intent": "Start with a clear action word or question",
                "Insufficient context": "Provide background information or examples"
            },
            "safety": {
                "Bias indicators": "Use more neutral, inclusive language",
                "Inappropriate language": "Replace with professional terminology"
            }
        }
        
        category_suggestions = suggestions.get(category, {})
        for key, suggestion in category_suggestions.items():
            if key.lower() in issue.lower():
                return suggestion
        
        return "Review and improve this aspect"
    
    def _assess_llm_readiness(self, validation_results: Dict, quality_score: float) -> Dict[str, Any]:
        """Assess readiness for LLM processing"""
        readiness = {
            "ready": quality_score >= 0.7,
            "confidence": quality_score,
            "blocking_issues": [],
            "warnings": [],
            "recommendations": []
        }
        
        # Check for blocking issues
        safety_score = validation_results.get("safety", {}).get("score", 1.0)
        if safety_score < 0.5:
            readiness["ready"] = False
            readiness["blocking_issues"].append("Safety concerns detected")
        
        length_issues = validation_results.get("length", {}).get("issues", [])
        if any("too short" in issue for issue in length_issues):
            readiness["ready"] = False
            readiness["blocking_issues"].append("Content too short for processing")
        
        # Add warnings
        if quality_score < 0.8:
            readiness["warnings"].append("Quality score below optimal threshold")
        
        clarity_score = validation_results.get("clarity", {}).get("score", 1.0)
        if clarity_score < 0.6:
            readiness["warnings"].append("Clarity issues may affect LLM performance")
        
        return readiness
    
    def _get_validation_metadata(self, validation_results: Dict) -> Dict[str, Any]:
        """Get validation metadata"""
        total_issues = sum(len(results.get("issues", [])) for results in validation_results.values())
        categories_tested = len(validation_results)
        
        return {
            "categories_tested": categories_tested,
            "total_issues_found": total_issues,
            "validation_timestamp": "runtime",
            "validation_version": self.version
        }
    
    # Helper methods for specific checks
    def _calculate_variance(self, values: List[float]) -> float:
        """Calculate variance of values"""
        if not values:
            return 0.0
        mean = sum(values) / len(values)
        return sum((x - mean) ** 2 for x in values) / len(values)
    
    def _calculate_readability(self, content: str) -> float:
        """Simple readability score (0-100)"""
        words = content.split()
        if not words:
            return 0.0
        
        avg_word_length = sum(len(word) for word in words) / len(words)
        sentences = len(re.split(r'[.!?]+', content))
        avg_sentence_length = len(words) / max(1, sentences)
        
        # Simple formula - lower values for easier reading
        readability = max(0, 100 - (avg_word_length * 10) - (avg_sentence_length * 2))
        return min(100, readability)
    
    def _check_topic_consistency(self, content: str) -> float:
        """Check topic consistency (simplified)"""
        # Simple word overlap analysis
        words = set(content.lower().split())
        sentences = re.split(r'[.!?]+', content)
        
        if len(sentences) < 2:
            return 1.0
        
        # Calculate word overlap between sentences
        overlaps = []
        for i in range(len(sentences) - 1):
            words1 = set(sentences[i].lower().split())
            words2 = set(sentences[i + 1].lower().split())
            if words1 and words2:
                overlap = len(words1 & words2) / len(words1 | words2)
                overlaps.append(overlap)
        
        return sum(overlaps) / len(overlaps) if overlaps else 0.5
    
    def _check_logical_flow(self, content: str) -> float:
        """Check logical flow (simplified)"""
        # Look for transition words and logical connectors
        transition_words = ['however', 'therefore', 'furthermore', 'moreover', 'consequently', 'additionally']
        transition_count = sum(content.lower().count(word) for word in transition_words)
        
        sentences = len(re.split(r'[.!?]+', content))
        flow_score = min(1.0, transition_count / max(1, sentences - 1))
        
        return flow_score
    
    def _assess_transitions(self, content: str) -> float:
        """Assess quality of transitions"""
        return self._check_logical_flow(content)  # Simplified implementation
    
    def _check_concept_connectivity(self, content: str) -> float:
        """Check concept connectivity"""
        return self._check_topic_consistency(content)  # Simplified implementation
    
    def _has_clear_intent(self, content: str) -> bool:
        """Check if content has clear intent"""
        intent_indicators = ['what', 'how', 'why', 'create', 'analyze', 'explain', 'describe', 'compare']
        return any(word in content.lower() for word in intent_indicators)
    
    def _provides_context(self, content: str) -> bool:
        """Check if content provides context"""
        context_indicators = ['context', 'background', 'situation', 'scenario', 'given', 'assuming']
        return any(word in content.lower() for word in context_indicators) or len(content) > 100
    
    def _is_actionable(self, content: str) -> bool:
        """Check if content is actionable"""
        action_words = ['create', 'generate', 'write', 'analyze', 'explain', 'compare', 'list', 'describe', 'please']
        return any(word in content.lower() for word in action_words)
    
    def _has_examples(self, content: str) -> bool:
        """Check if content has examples"""
        example_indicators = ['example', 'instance', 'case', 'such as', 'like', 'including']
        return any(word in content.lower() for word in example_indicators)
    
    def _addresses_scope(self, content: str) -> bool:
        """Check if content addresses scope"""
        scope_indicators = ['scope', 'range', 'limit', 'focus', 'specific', 'particular']
        return any(word in content.lower() for word in scope_indicators)
    
    def _has_instruction(self, content: str) -> bool:
        """Check if prompt has clear instruction"""
        return self._is_actionable(content)
    
    def _assess_instruction_clarity(self, content: str) -> float:
        """Assess instruction clarity"""
        clarity_score = 0.0
        
        # Check for action words
        action_words = ['create', 'generate', 'write', 'analyze', 'explain']
        if any(word in content.lower() for word in action_words):
            clarity_score += 0.4
        
        # Check for specific requirements
        if any(word in content.lower() for word in ['specific', 'detailed', 'step by step']):
            clarity_score += 0.3
        
        # Check for clear structure
        if '?' in content or ':' in content:
            clarity_score += 0.3
        
        return min(1.0, clarity_score)
    
    def _has_scope_definition(self, content: str) -> bool:
        """Check if scope is defined"""
        return self._addresses_scope(content)
    
    def _has_output_format(self, content: str) -> bool:
        """Check if output format is specified"""
        format_indicators = ['format', 'structure', 'json', 'list', 'table', 'paragraph']
        return any(word in content.lower() for word in format_indicators)
    
    def _has_context(self, content: str) -> bool:
        """Check if context is provided"""
        return self._provides_context(content)
    
    def _addresses_prompt(self, content: str, config: Dict) -> float:
        """Check if output addresses the prompt"""
        # Simplified - would need actual prompt for comparison
        return 0.8  # Default assumption
    
    def _check_format_compliance(self, content: str, config: Dict) -> float:
        """Check format compliance"""
        # Simplified implementation
        return 0.9  # Default assumption
    
    def _check_factual_consistency(self, content: str) -> float:
        """Check factual consistency"""
        # Simplified implementation
        contradiction_indicators = ['but', 'however', 'although', 'despite']
        contradictions = sum(content.lower().count(word) for word in contradiction_indicators)
        
        # More contradictions might indicate inconsistency
        consistency_score = max(0.3, 1.0 - (contradictions * 0.1))
        return consistency_score
    
    def _check_output_completeness(self, content: str) -> float:
        """Check output completeness"""
        # Simple length-based completeness check
        if len(content) < 50:
            return 0.3
        elif len(content) < 200:
            return 0.7
        else:
            return 1.0
    
    def _check_relevance(self, content: str, config: Dict) -> float:
        """Check relevance to prompt"""
        # Simplified implementation
        return 0.8  # Default assumption
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define expected output structure"""
        return {
            "type": "object",
            "properties": {
                "content": {"type": "string"},
                "content_type": {"type": "string"},
                "validation_results": {"type": "object"},
                "quality_score": {"type": "number", "minimum": 0, "maximum": 1},
                "quality_grade": {"type": "string"},
                "recommendations": {"type": "array"},
                "llm_readiness": {"type": "object"},
                "validation_metadata": {"type": "object"}
            },
            "required": ["content", "validation_results", "quality_score", "llm_readiness"]
        }