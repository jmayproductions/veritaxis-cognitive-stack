"""
Prompt Processor Module
======================

LLM prompt processing and transformation chains from Veritaxis documentation.
Implements minimal preprocessing pipeline for prompt ingestion and cleaning.
"""

from typing import Any, Dict, List, Optional, Union, Callable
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

class PromptProcessorModule(BaseModule):
    """Prompt processing and transformation pipeline"""
    
    def __init__(self):
        super().__init__(
            name="prompt_processor",
            version="1.0.0",
            category="llm_logic"
        )
        self.description = "Prompt preprocessing pipeline for LLM input optimization"
        self.required_inputs = ["prompt"]
        self.dependencies = []
        self.tags = ["prompt", "preprocessing", "llm", "text-processing"]
        
        # Processing steps registry
        self.processing_steps = {
            "clean": self._step_clean,
            "extract_features": self._step_extract_features,
            "analyze": self._step_analyze,
            "validate": self._step_validate,
            "transform": self._step_transform,
            "optimize": self._step_optimize
        }
        
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute prompt processing pipeline"""
        try:
            prompt = inputs["prompt"]
            config = config or {}
            
            # Define processing pipeline
            pipeline_steps = config.get("steps", ["clean", "extract_features", "analyze"])
            
            # Initialize processing state
            processing_state = {
                "original_prompt": prompt,
                "current_prompt": prompt,
                "step_results": {},
                "metadata": {}
            }
            
            # Execute pipeline steps
            for step in pipeline_steps:
                if step in self.processing_steps:
                    step_result = self.processing_steps[step](
                        processing_state["current_prompt"], 
                        config.get(step, {}),
                        processing_state
                    )
                    processing_state["step_results"][step] = step_result
                    
                    # Update current prompt if step provides transformed version
                    if isinstance(step_result, dict) and "transformed_prompt" in step_result:
                        processing_state["current_prompt"] = step_result["transformed_prompt"]
            
            # Generate final output
            output = {
                "original_prompt": prompt,
                "processed_prompt": processing_state["current_prompt"],
                "processing_steps": pipeline_steps,
                "step_results": processing_state["step_results"],
                "metadata": processing_state["metadata"],
                "quality_score": self._calculate_quality_score(processing_state),
                "ready_for_llm": self._is_ready_for_llm(processing_state)
            }
            
            self.log_execution(inputs, output, True)
            return self.format_output(output)
            
        except Exception as e:
            error_output = {"error": str(e), "step": "prompt_processing"}
            self.log_execution(inputs, error_output, False)
            return self.format_output(error_output, "error")
    
    def _step_clean(self, prompt: str, config: Dict, state: Dict) -> Dict[str, Any]:
        """Clean prompt text"""
        cleaned_prompt = prompt.strip()
        
        # Remove excessive whitespace
        if config.get("normalize_whitespace", True):
            cleaned_prompt = re.sub(r'\s+', ' ', cleaned_prompt)
        
        # Remove special characters if requested
        if config.get("remove_special_chars", False):
            cleaned_prompt = re.sub(r'[^\w\s\.\,\?\!\-\:]', '', cleaned_prompt)
        
        # Convert to lowercase if requested
        if config.get("lowercase", False):
            cleaned_prompt = cleaned_prompt.lower()
        
        # Remove URLs if requested
        if config.get("remove_urls", False):
            cleaned_prompt = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', cleaned_prompt)
        
        # Handle encoding issues
        if config.get("fix_encoding", True):
            try:
                cleaned_prompt = cleaned_prompt.encode('utf-8').decode('utf-8')
            except UnicodeError:
                pass
        
        return {
            "transformed_prompt": cleaned_prompt,
            "cleaning_operations": list(config.keys()),
            "characters_removed": len(prompt) - len(cleaned_prompt),
            "original_length": len(prompt),
            "cleaned_length": len(cleaned_prompt)
        }
    
    def _step_extract_features(self, prompt: str, config: Dict, state: Dict) -> Dict[str, Any]:
        """Extract features from prompt"""
        features = {}
        
        # Basic text features
        features["length"] = len(prompt)
        features["word_count"] = len(prompt.split())
        features["sentence_count"] = len(re.split(r'[.!?]+', prompt))
        features["paragraph_count"] = len(prompt.split('\n\n'))
        
        # Character analysis
        features["character_distribution"] = {
            "alphabetic": sum(c.isalpha() for c in prompt),
            "numeric": sum(c.isdigit() for c in prompt),
            "whitespace": sum(c.isspace() for c in prompt),
            "punctuation": sum(not c.isalnum() and not c.isspace() for c in prompt)
        }
        
        # Language patterns
        features["language_indicators"] = {
            "question_marks": prompt.count('?'),
            "exclamation_marks": prompt.count('!'),
            "periods": prompt.count('.'),
            "commas": prompt.count(','),
            "uppercase_ratio": sum(c.isupper() for c in prompt) / len(prompt) if prompt else 0
        }
        
        # Complexity metrics
        words = prompt.split()
        if words:
            features["complexity"] = {
                "avg_word_length": sum(len(word) for word in words) / len(words),
                "unique_words": len(set(words)),
                "vocabulary_richness": len(set(words)) / len(words),
                "long_words": sum(1 for word in words if len(word) > 6)
            }
        
        # Content analysis
        if config.get("analyze_content", True):
            features["content_analysis"] = self._analyze_content(prompt)
        
        # Intent indicators
        if config.get("detect_intent", True):
            features["intent_indicators"] = self._detect_intent_indicators(prompt)
        
        return {
            "features": features,
            "feature_count": len(features),
            "extraction_config": config
        }
    
    def _step_analyze(self, prompt: str, config: Dict, state: Dict) -> Dict[str, Any]:
        """Analyze prompt characteristics"""
        analysis = {}
        
        # Get features from previous step
        features = state["step_results"].get("extract_features", {}).get("features", {})
        
        # Quality analysis
        analysis["quality_indicators"] = {
            "length_appropriate": 10 <= len(prompt) <= 2000,
            "has_clear_intent": bool(features.get("intent_indicators", {}).get("intent_keywords", 0) > 0),
            "well_structured": features.get("sentence_count", 0) > 0,
            "complexity_level": self._assess_complexity(features)
        }
        
        # Readability assessment
        if features.get("complexity"):
            complexity = features["complexity"]
            analysis["readability"] = {
                "vocabulary_level": "simple" if complexity["avg_word_length"] < 5 else "complex",
                "sentence_structure": "simple" if features.get("sentence_count", 0) < 5 else "complex",
                "overall_readability": self._calculate_readability_score(features)
            }
        
        # LLM compatibility
        analysis["llm_compatibility"] = {
            "token_estimate": len(prompt.split()) * 1.3,  # Rough token estimate
            "context_appropriate": len(prompt) < 4000,  # Most LLMs handle this well
            "format_issues": self._detect_format_issues(prompt),
            "special_handling_needed": self._needs_special_handling(prompt)
        }
        
        # Prompt type classification
        analysis["prompt_classification"] = self._classify_prompt_type(prompt, features)
        
        return {
            "analysis": analysis,
            "analysis_summary": self._create_analysis_summary(analysis),
            "recommendations": self._generate_recommendations(analysis)
        }
    
    def _step_validate(self, prompt: str, config: Dict, state: Dict) -> Dict[str, Any]:
        """Validate prompt for LLM use"""
        validation_results = {
            "is_valid": True,
            "validation_checks": {},
            "warnings": [],
            "errors": []
        }
        
        # Length validation
        min_length = config.get("min_length", 5)
        max_length = config.get("max_length", 5000)
        
        if len(prompt) < min_length:
            validation_results["errors"].append(f"Prompt too short (min: {min_length})")
            validation_results["is_valid"] = False
        elif len(prompt) > max_length:
            validation_results["warnings"].append(f"Prompt very long (max recommended: {max_length})")
        
        validation_results["validation_checks"]["length"] = min_length <= len(prompt) <= max_length
        
        # Content validation
        if not prompt.strip():
            validation_results["errors"].append("Prompt is empty or whitespace only")
            validation_results["is_valid"] = False
        
        validation_results["validation_checks"]["has_content"] = bool(prompt.strip())
        
        # Character encoding validation
        try:
            prompt.encode('utf-8')
            validation_results["validation_checks"]["encoding"] = True
        except UnicodeEncodeError:
            validation_results["warnings"].append("Prompt contains problematic characters")
            validation_results["validation_checks"]["encoding"] = False
        
        # Injection attack detection
        suspicious_patterns = [
            r'</.*?>',  # HTML tags
            r'<script.*?</script>',  # Script tags
            r'javascript:',  # JavaScript protocols
            r'data:',  # Data URLs
        ]
        
        for pattern in suspicious_patterns:
            if re.search(pattern, prompt, re.IGNORECASE):
                validation_results["warnings"].append(f"Suspicious pattern detected: {pattern}")
        
        validation_results["validation_checks"]["security"] = not any(
            re.search(pattern, prompt, re.IGNORECASE) for pattern in suspicious_patterns
        )
        
        return validation_results
    
    def _step_transform(self, prompt: str, config: Dict, state: Dict) -> Dict[str, Any]:
        """Transform prompt for optimal LLM use"""
        transformed_prompt = prompt
        transformations_applied = []
        
        # Add role instruction if specified
        if config.get("add_role"):
            role = config["add_role"]
            transformed_prompt = f"You are a {role}. {transformed_prompt}"
            transformations_applied.append("role_addition")
        
        # Add output format instruction
        if config.get("output_format"):
            format_instruction = config["output_format"]
            transformed_prompt += f"\n\nPlease provide your response in the following format: {format_instruction}"
            transformations_applied.append("format_instruction")
        
        # Add context if provided
        if config.get("context"):
            context = config["context"]
            transformed_prompt = f"Context: {context}\n\n{transformed_prompt}"
            transformations_applied.append("context_addition")
        
        # Add examples if provided
        if config.get("examples"):
            examples = config["examples"]
            example_text = "\n".join([f"Example {i+1}: {ex}" for i, ex in enumerate(examples)])
            transformed_prompt = f"{transformed_prompt}\n\nExamples:\n{example_text}"
            transformations_applied.append("examples_addition")
        
        # Apply custom transformations
        if config.get("custom_transformations"):
            for transformation in config["custom_transformations"]:
                if callable(transformation):
                    transformed_prompt = transformation(transformed_prompt)
                    transformations_applied.append("custom")
        
        return {
            "transformed_prompt": transformed_prompt,
            "transformations_applied": transformations_applied,
            "original_length": len(prompt),
            "transformed_length": len(transformed_prompt)
        }
    
    def _step_optimize(self, prompt: str, config: Dict, state: Dict) -> Dict[str, Any]:
        """Optimize prompt for better LLM performance"""
        optimized_prompt = prompt
        optimizations = []
        
        # Token optimization
        if config.get("optimize_tokens", True):
            # Remove redundant words
            optimized_prompt = re.sub(r'\b(very|really|quite|extremely)\s+', '', optimized_prompt)
            optimizations.append("redundant_word_removal")
            
            # Simplify phrases
            replacements = {
                r'in order to': 'to',
                r'due to the fact that': 'because',
                r'at this point in time': 'now',
                r'a large number of': 'many'
            }
            
            for pattern, replacement in replacements.items():
                if re.search(pattern, optimized_prompt, re.IGNORECASE):
                    optimized_prompt = re.sub(pattern, replacement, optimized_prompt, flags=re.IGNORECASE)
                    optimizations.append("phrase_simplification")
        
        # Clarity optimization
        if config.get("optimize_clarity", True):
            # Ensure questions end with question marks
            if '?' not in optimized_prompt and any(word in optimized_prompt.lower() for word in ['what', 'how', 'why', 'when', 'where', 'who']):
                optimized_prompt = optimized_prompt.rstrip('.') + '?'
                optimizations.append("question_formatting")
        
        # Structure optimization
        if config.get("optimize_structure", True):
            # Add clear task separation
            if '\n' not in optimized_prompt and len(optimized_prompt) > 100:
                # Try to split long sentences
                optimized_prompt = re.sub(r'(\. )([A-Z])', r'\1\n\2', optimized_prompt)
                optimizations.append("structure_improvement")
        
        return {
            "optimized_prompt": optimized_prompt,
            "optimizations_applied": optimizations,
            "optimization_score": self._calculate_optimization_score(prompt, optimized_prompt),
            "token_savings": len(prompt.split()) - len(optimized_prompt.split())
        }
    
    def _analyze_content(self, prompt: str) -> Dict[str, Any]:
        """Analyze content characteristics"""
        content_analysis = {}
        
        # Topic indicators
        technical_keywords = ['algorithm', 'data', 'function', 'method', 'system', 'process']
        creative_keywords = ['story', 'creative', 'imagine', 'write', 'design', 'art']
        analytical_keywords = ['analyze', 'compare', 'evaluate', 'assess', 'examine']
        
        content_analysis["topic_indicators"] = {
            "technical": sum(keyword in prompt.lower() for keyword in technical_keywords),
            "creative": sum(keyword in prompt.lower() for keyword in creative_keywords),
            "analytical": sum(keyword in prompt.lower() for keyword in analytical_keywords)
        }
        
        # Question types
        question_starters = ['what', 'how', 'why', 'when', 'where', 'who', 'which']
        content_analysis["question_types"] = {
            starter: prompt.lower().count(starter) for starter in question_starters
        }
        
        return content_analysis
    
    def _detect_intent_indicators(self, prompt: str) -> Dict[str, Any]:
        """Detect intent indicators in prompt"""
        intent_indicators = {}
        
        # Action words
        action_words = ['create', 'generate', 'write', 'analyze', 'explain', 'compare', 'list', 'describe']
        intent_indicators["action_words"] = {
            word: prompt.lower().count(word) for word in action_words if word in prompt.lower()
        }
        
        # Intent keywords
        intent_keywords = len([word for word in action_words if word in prompt.lower()])
        intent_indicators["intent_keywords"] = intent_keywords
        
        # Clarity indicators
        intent_indicators["has_clear_request"] = bool(intent_keywords > 0)
        intent_indicators["has_question"] = '?' in prompt
        intent_indicators["has_instruction"] = any(word in prompt.lower() for word in ['please', 'can you', 'could you'])
        
        return intent_indicators
    
    def _assess_complexity(self, features: Dict) -> str:
        """Assess complexity level"""
        if not features.get("complexity"):
            return "unknown"
        
        complexity = features["complexity"]
        
        # Simple scoring system
        score = 0
        if complexity["avg_word_length"] > 6:
            score += 1
        if complexity["vocabulary_richness"] > 0.7:
            score += 1
        if complexity["long_words"] > 5:
            score += 1
        
        if score >= 2:
            return "high"
        elif score == 1:
            return "medium"
        else:
            return "low"
    
    def _calculate_readability_score(self, features: Dict) -> float:
        """Calculate readability score (0-100)"""
        if not features.get("complexity"):
            return 50.0
        
        complexity = features["complexity"]
        
        # Simple readability formula
        avg_word_length = complexity.get("avg_word_length", 5)
        vocab_richness = complexity.get("vocabulary_richness", 0.5)
        
        # Lower scores for higher complexity
        score = 100 - (avg_word_length * 10) - (vocab_richness * 30)
        
        return max(0.0, min(100.0, score))
    
    def _detect_format_issues(self, prompt: str) -> List[str]:
        """Detect formatting issues"""
        issues = []
        
        if prompt != prompt.strip():
            issues.append("leading_trailing_whitespace")
        
        if re.search(r'\s{2,}', prompt):
            issues.append("excessive_whitespace")
        
        if re.search(r'[^\x00-\x7F]', prompt):
            issues.append("non_ascii_characters")
        
        return issues
    
    def _needs_special_handling(self, prompt: str) -> bool:
        """Check if prompt needs special handling"""
        # Very long prompts
        if len(prompt) > 2000:
            return True
        
        # Contains code
        if re.search(r'```|`[^`]+`', prompt):
            return True
        
        # Contains structured data
        if re.search(r'\{.*\}|\[.*\]', prompt):
            return True
        
        return False
    
    def _classify_prompt_type(self, prompt: str, features: Dict) -> Dict[str, Any]:
        """Classify prompt type"""
        classification = {
            "primary_type": "general",
            "confidence": 0.5,
            "secondary_types": []
        }
        
        prompt_lower = prompt.lower()
        
        # Question
        if '?' in prompt or any(word in prompt_lower for word in ['what', 'how', 'why']):
            classification["primary_type"] = "question"
            classification["confidence"] = 0.8
        
        # Instruction
        elif any(word in prompt_lower for word in ['create', 'write', 'generate', 'make']):
            classification["primary_type"] = "instruction"
            classification["confidence"] = 0.7
        
        # Analysis request
        elif any(word in prompt_lower for word in ['analyze', 'compare', 'evaluate']):
            classification["primary_type"] = "analysis"
            classification["confidence"] = 0.7
        
        return classification
    
    def _create_analysis_summary(self, analysis: Dict) -> str:
        """Create summary of analysis"""
        summary_parts = []
        
        if analysis.get("prompt_classification"):
            prompt_type = analysis["prompt_classification"]["primary_type"]
            summary_parts.append(f"Classified as {prompt_type} prompt")
        
        if analysis.get("quality_indicators"):
            quality = analysis["quality_indicators"]
            if quality.get("length_appropriate"):
                summary_parts.append("appropriate length")
            if quality.get("has_clear_intent"):
                summary_parts.append("clear intent")
        
        return ". ".join(summary_parts) + "." if summary_parts else "Basic prompt analysis completed."
    
    def _generate_recommendations(self, analysis: Dict) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []
        
        if analysis.get("quality_indicators"):
            quality = analysis["quality_indicators"]
            
            if not quality.get("length_appropriate"):
                recommendations.append("Consider adjusting prompt length")
            
            if not quality.get("has_clear_intent"):
                recommendations.append("Add clearer action words or instructions")
            
            if quality.get("complexity_level") == "high":
                recommendations.append("Simplify language for better LLM understanding")
        
        if analysis.get("llm_compatibility", {}).get("special_handling_needed"):
            recommendations.append("Consider breaking into smaller prompts")
        
        return recommendations
    
    def _calculate_quality_score(self, state: Dict) -> float:
        """Calculate overall quality score"""
        score = 100.0
        
        # Check if validation passed
        validation = state["step_results"].get("validate", {})
        if not validation.get("is_valid", True):
            score -= 30
        
        # Factor in analysis results
        analysis = state["step_results"].get("analyze", {}).get("analysis", {})
        if analysis.get("quality_indicators"):
            quality = analysis["quality_indicators"]
            if not quality.get("length_appropriate"):
                score -= 10
            if not quality.get("has_clear_intent"):
                score -= 15
            if not quality.get("well_structured"):
                score -= 10
        
        return max(0.0, min(100.0, score))
    
    def _is_ready_for_llm(self, state: Dict) -> bool:
        """Check if prompt is ready for LLM use"""
        validation = state["step_results"].get("validate", {})
        return validation.get("is_valid", True)
    
    def _calculate_optimization_score(self, original: str, optimized: str) -> float:
        """Calculate optimization improvement score"""
        if len(original) == 0:
            return 0.0
        
        # Token reduction score
        token_reduction = (len(original.split()) - len(optimized.split())) / len(original.split())
        
        # Length efficiency score
        length_efficiency = min(len(optimized) / len(original), 1.0)
        
        # Combined score
        score = (token_reduction * 30 + length_efficiency * 70)
        
        return max(0.0, min(100.0, score))
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define expected output structure"""
        return {
            "type": "object",
            "properties": {
                "original_prompt": {"type": "string"},
                "processed_prompt": {"type": "string"},
                "processing_steps": {"type": "array", "items": {"type": "string"}},
                "step_results": {"type": "object"},
                "metadata": {"type": "object"},
                "quality_score": {"type": "number", "minimum": 0, "maximum": 100},
                "ready_for_llm": {"type": "boolean"}
            },
            "required": ["original_prompt", "processed_prompt", "quality_score", "ready_for_llm"]
        }