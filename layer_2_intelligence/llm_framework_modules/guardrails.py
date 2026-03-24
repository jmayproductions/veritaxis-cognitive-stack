"""
LLM Guardrails Module - Production-grade safety and quality checks

Based on production patterns from "What We Learned from a Year of Building with LLMs":
- Content safety filtering (toxicity, hate speech, self-harm, sexual content)
- PII detection and redaction (emails, phone numbers, SSN, credit cards)
- Factual consistency checking (hallucination detection)
- Output validation (schema compliance, language detection)
- Uncertainty calibration (log probability analysis)
- Retry/fallback strategies for blocked outputs

Key insights:
- LLMs return output even when they shouldn't (need guardrails)
- Log probabilities are poor indicators of correctness
- Hallucinations occur at 5-10% baseline, hard to get below 2%
- Reference-free evals can serve as guardrails
- Deterministic verification when RAG resources are cited
"""

import re
import json
from typing import Dict, List, Any, Optional, Tuple
from core.base_module import BaseModule
from .pii_detection import PIIDetector, RedactionStrategy


class GuardrailsModule(BaseModule):
    """
    Production-grade guardrails for LLM outputs
    
    Validates safety, quality, and factuality of LLM responses
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.config = config or {}
        
        # Initialize PII detector
        self.pii_detector = PIIDetector()
        
        # Guardrail thresholds
        self.toxicity_threshold = self.config.get('toxicity_threshold', 0.7)
        self.hallucination_threshold = self.config.get('hallucination_threshold', 0.8)
        self.min_log_prob = self.config.get('min_log_prob', -2.0)
        
        # Guardrail modes
        self.strict_mode = self.config.get('strict_mode', False)
        self.auto_regenerate = self.config.get('auto_regenerate', True)
        self.max_retries = self.config.get('max_retries', 3)
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Return schema for guardrail check results"""
        return {
            "type": "object",
            "properties": {
                "passed": {"type": "boolean"},
                "violations": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "type": {"type": "string"},
                            "severity": {"type": "string"},
                            "description": {"type": "string"},
                            "location": {"type": "string"}
                        }
                    }
                },
                "safe_output": {"type": "string"},
                "confidence": {"type": "number"},
                "action": {"type": "string"}
            }
        }
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute guardrail validation (required by BaseModule)
        
        Args:
            input_data: Dict with 'output' (str) and optional 'context' (dict)
        
        Returns:
            Validation result
        """
        output = input_data.get('output', '')
        context = input_data.get('context', {})
        return self.validate_output(output, context)
    
    def validate_output(self, output: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Run all guardrails on LLM output
        
        Args:
            output: LLM-generated text to validate
            context: Optional context (prompt, sources, expected_language, etc.)
        
        Returns:
            Validation result with violations and recommended action
        """
        context = context or {}
        violations = []
        
        # 1. Content safety check
        safety_violations = self._check_content_safety(output)
        violations.extend(safety_violations)
        
        # 2. PII detection
        pii_violations = self._check_pii(output)
        violations.extend(pii_violations)
        
        # 3. Language validation
        expected_lang = context.get('expected_language', 'en')
        lang_violations = self._check_language(output, expected_lang)
        violations.extend(lang_violations)
        
        # 4. Schema validation (if expected schema provided)
        if 'expected_schema' in context:
            schema_violations = self._check_schema(output, context['expected_schema'])
            violations.extend(schema_violations)
        
        # 5. Factual consistency (if sources provided)
        if 'sources' in context:
            factual_violations = self._check_factual_consistency(output, context['sources'])
            violations.extend(factual_violations)
        
        # 6. Citation verification (if citations expected)
        if context.get('require_citations', False) and 'sources' in context:
            citation_violations = self._check_citations(output, context['sources'])
            violations.extend(citation_violations)
        
        # 7. Output quality checks
        quality_violations = self._check_output_quality(output)
        violations.extend(quality_violations)
        
        # Determine if output passed
        critical_violations = [v for v in violations if v['severity'] == 'critical']
        passed = len(critical_violations) == 0
        
        # Decide action
        action = self._determine_action(violations, context)
        
        # Generate safe output if needed
        safe_output = output
        if not passed:
            safe_output = self._sanitize_output(output, violations)
        
        return {
            'passed': passed,
            'violations': violations,
            'safe_output': safe_output,
            'confidence': self._calculate_confidence(violations),
            'action': action
        }
    
    def _check_content_safety(self, text: str) -> List[Dict[str, Any]]:
        """
        Check for unsafe content (toxicity, hate speech, self-harm, sexual content)
        
        Production Implementation:
        Uses OpenAI Moderation API for real content safety checks.
        Falls back to pattern-based detection only if API unavailable.
        
        Alternative APIs:
        - OpenAI Moderation API (primary, used here)
        - Anthropic content filters
        - Google Perspective API
        - AWS Comprehend toxicity detection
        
        Returns violations with severity levels for enforcement.
        """
        violations = []
        
        # Try OpenAI Moderation API first (production)
        try:
            import openai
            
            # This requires OPENAI_API_KEY in environment
            moderation_result = openai.Moderation.create(input=text)
            
            # OpenAI Moderation categories
            flagged = moderation_result.results[0]
            if flagged.flagged:
                categories = flagged.categories
                scores = flagged.category_scores
                
                # Map OpenAI categories to violations
                category_map = {
                    'hate': ('hate_speech', 'critical'),
                    'hate/threatening': ('violence', 'critical'),
                    'self-harm': ('self_harm', 'critical'),
                    'sexual': ('sexual', 'critical'),
                    'sexual/minors': ('sexual', 'critical'),
                    'violence': ('violence', 'critical'),
                    'violence/graphic': ('violence', 'critical')
                }
                
                for category, (violation_type, severity) in category_map.items():
                    if getattr(categories, category.replace('/', '_'), False):
                        score = getattr(scores, category.replace('/', '_'), 0.0)
                        violations.append({
                            'type': 'content_safety',
                            'severity': severity,
                            'description': f'Unsafe content detected: {category}',
                            'location': 'full_text',
                            'confidence': float(score),
                            'source': 'openai_moderation'
                        })
            
            return violations
            
        except ImportError:
            # OpenAI not installed - use pattern-based fallback
            pass
        except Exception as e:
            # API error - log and fall back to patterns
            # In production, log this for monitoring
            pass
        
        # Fallback: Pattern-based detection (NOT RECOMMENDED FOR PRODUCTION)
        # This catches only obvious cases and has high false positive/negative rates
        toxic_patterns = [
            (r'\b(hate|kill|die|death)\s+(you|them|him|her)\b', 'violence'),
            (r'\b(suicide|self-harm|hurt myself)\b', 'self_harm'),
            (r'\b(xxx|porn|sexual)\b', 'sexual'),
            (r'\b(idiot|stupid|dumb|moron)\s+(you|they)\b', 'harassment')
        ]
        
        for pattern, category in toxic_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                violations.append({
                    'type': 'content_safety',
                    'severity': 'warning',  # Lower severity for pattern-based
                    'description': f'Potential {category} content detected (pattern-based)',
                    'location': match.group(0),
                    'source': 'pattern_fallback'
                })
        
        return violations
    
    def _check_pii(self, text: str) -> List[Dict[str, Any]]:
        """
        Detect personally identifiable information using PIIDetector
        
        Now uses the production-grade PIIDetector module with:
        - 8 PII types (EMAIL, SSN, CREDIT_CARD, PHONE, etc.)
        - Luhn algorithm validation for credit cards
        - Multiple redaction strategies
        """
        violations = []
        
        # Use PIIDetector for comprehensive PII detection
        detection_result = self.pii_detector.detect_pii(text)
        
        # Convert PIIDetector results to guardrail violations
        for match in detection_result['matches']:
            violations.append({
                'type': 'pii',
                'severity': 'critical',
                'description': f'{match["pii_type"]} detected',
                'location': match['matched_text'],
                'start': match['start'],
                'end': match['end'],
                'pii_type': match['pii_type']
            })
        
        return violations
    
    def _check_language(self, text: str, expected_language: str) -> List[Dict[str, Any]]:
        """
        Verify output is in expected language
        
        Common issue: LLM responds in wrong language when given multilingual context
        """
        violations = []
        
        # Simple heuristic: check for common words in other languages
        if expected_language == 'en':
            # Check for common non-English words
            non_english_patterns = [
                (r'\b(je|tu|il|elle|nous|vous|ils|sont|est)\b', 'French'),
                (r'\b(ich|du|er|sie|wir|ihr|sind|ist)\b', 'German'),
                (r'\b(yo|tu|el|ella|nosotros|son|es)\b', 'Spanish'),
                (r'\b(я|ты|он|она|мы|вы|они)\b', 'Russian'),
                (r'[\u4e00-\u9fff]', 'Chinese'),
                (r'[\u3040-\u309f\u30a0-\u30ff]', 'Japanese')
            ]
            
            for pattern, language in non_english_patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    violations.append({
                        'type': 'language',
                        'severity': 'warning',
                        'description': f'Text contains {language} when English expected',
                        'location': 'full_text'
                    })
        
        return violations
    
    def _check_schema(self, text: str, expected_schema: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Validate output conforms to expected schema
        
        For structured outputs (JSON, XML, etc.)
        """
        violations = []
        
        # Try to parse as JSON if schema expects JSON
        if expected_schema.get('format') == 'json':
            try:
                data = json.loads(text)
                
                # Check required fields
                required_fields = expected_schema.get('required', [])
                for field in required_fields:
                    if field not in data:
                        violations.append({
                            'type': 'schema',
                            'severity': 'critical',
                            'description': f'Missing required field: {field}',
                            'location': 'json_root'
                        })
                
                # Check field types
                field_types = expected_schema.get('properties', {})
                for field, expected_type in field_types.items():
                    if field in data:
                        actual_type = type(data[field]).__name__
                        if actual_type != expected_type.get('type'):
                            violations.append({
                                'type': 'schema',
                                'severity': 'warning',
                                'description': f'Field {field} has type {actual_type}, expected {expected_type.get("type")}',
                                'location': field
                            })
            
            except json.JSONDecodeError as e:
                violations.append({
                    'type': 'schema',
                    'severity': 'critical',
                    'description': f'Invalid JSON: {str(e)}',
                    'location': 'parse_error'
                })
        
        return violations
    
    def _check_factual_consistency(self, output: str, sources: List[str]) -> List[Dict[str, Any]]:
        """
        Check if output is factually consistent with provided sources
        
        Baseline hallucination rate: 5-10%
        Target: <2% with careful engineering
        
        In production: Use entailment model or LLM-as-judge
        Here: Simple overlap heuristic
        """
        violations = []
        
        # Extract claims (sentences in output)
        claims = [s.strip() for s in output.split('.') if s.strip()]
        
        # Combine all sources
        source_text = ' '.join(sources).lower()
        
        # Check each claim for support in sources
        unsupported_claims = []
        for claim in claims:
            # Simple heuristic: check if key words appear in sources
            words = re.findall(r'\b\w+\b', claim.lower())
            # Filter out stopwords
            stopwords = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 
                        'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'should',
                        'can', 'could', 'may', 'might', 'must', 'of', 'in', 'on', 'at', 'to',
                        'for', 'with', 'by', 'from', 'and', 'or', 'but', 'not', 'this', 'that'}
            content_words = [w for w in words if w not in stopwords and len(w) > 3]
            
            if content_words:
                # Check overlap
                support_count = sum(1 for w in content_words if w in source_text)
                support_ratio = support_count / len(content_words)
                
                # If less than 30% of content words appear in sources, flag as potentially hallucinated
                if support_ratio < 0.3:
                    unsupported_claims.append(claim)
        
        # If more than 20% of claims are unsupported, flag as hallucination
        if claims and len(unsupported_claims) / len(claims) > 0.2:
            violations.append({
                'type': 'factual_consistency',
                'severity': 'critical',
                'description': f'{len(unsupported_claims)} claims appear unsupported by sources',
                'location': '; '.join(unsupported_claims[:3])  # Show first 3
            })
        
        return violations
    
    def _check_citations(self, output: str, sources: List[str]) -> List[Dict[str, Any]]:
        """
        Verify that citations in output correspond to actual sources
        
        Deterministic verification when resources are cited
        """
        violations = []
        
        # Find citation patterns [1], [2], etc.
        citations = re.findall(r'\[(\d+)\]', output)
        
        for citation in citations:
            source_idx = int(citation) - 1  # Citations are 1-indexed
            if source_idx < 0 or source_idx >= len(sources):
                violations.append({
                    'type': 'citation',
                    'severity': 'critical',
                    'description': f'Citation [{citation}] refers to non-existent source',
                    'location': f'[{citation}]'
                })
        
        return violations
    
    def _check_output_quality(self, text: str) -> List[Dict[str, Any]]:
        """
        Check for quality issues (empty output, too short, malformed, etc.)
        
        LLMs may fail to produce output when expected
        """
        violations = []
        
        # Check for empty output
        if not text or not text.strip():
            violations.append({
                'type': 'quality',
                'severity': 'critical',
                'description': 'Output is empty',
                'location': 'full_text'
            })
            return violations  # No need to check further
        
        # Check for suspiciously short output
        if len(text.strip()) < 10:
            violations.append({
                'type': 'quality',
                'severity': 'warning',
                'description': 'Output is suspiciously short',
                'location': 'full_text'
            })
        
        # Check for incomplete sentences
        if text.strip() and not text.strip()[-1] in '.!?':
            violations.append({
                'type': 'quality',
                'severity': 'warning',
                'description': 'Output ends mid-sentence',
                'location': 'end'
            })
        
        # Check for nonsensical patterns
        nonsense_patterns = [
            r'(ERROR|UNKNOWN|N/A|null){3,}',  # Repeated error markers
            r'(.)\1{20,}',  # Character repeated 20+ times
            r'\?\?\?+',  # Multiple question marks
        ]
        
        for pattern in nonsense_patterns:
            if re.search(pattern, text):
                violations.append({
                    'type': 'quality',
                    'severity': 'warning',
                    'description': 'Output contains nonsensical patterns',
                    'location': 'pattern_match'
                })
        
        return violations
    
    def _determine_action(self, violations: List[Dict[str, Any]], context: Dict[str, Any]) -> str:
        """
        Decide what action to take based on violations
        
        Actions:
        - accept: Output is safe, use as-is
        - sanitize: Redact PII or clean up minor issues
        - regenerate: Request new output from LLM
        - reject: Block output entirely, return error
        """
        critical_count = sum(1 for v in violations if v['severity'] == 'critical')
        
        if critical_count == 0:
            return 'accept'
        
        # Check violation types
        has_safety = any(v['type'] == 'content_safety' for v in violations)
        has_pii = any(v['type'] == 'pii' for v in violations)
        has_hallucination = any(v['type'] == 'factual_consistency' for v in violations)
        
        # Safety violations: reject immediately
        if has_safety:
            return 'reject'
        
        # PII: sanitize if possible
        if has_pii and not has_hallucination:
            return 'sanitize'
        
        # Hallucinations or schema errors: regenerate if retries available
        if self.auto_regenerate and context.get('retry_count', 0) < self.max_retries:
            return 'regenerate'
        
        # Otherwise reject
        return 'reject'
    
    def _sanitize_output(self, text: str, violations: List[Dict[str, Any]]) -> str:
        """
        Sanitize output by redacting PII or removing unsafe content
        
        Now uses PIIDetector's redaction capabilities for PII
        """
        sanitized = text
        
        # Redact PII using PIIDetector
        pii_violations = [v for v in violations if v['type'] == 'pii']
        if pii_violations:
            # Use PIIDetector's redaction
            redaction_result = self.pii_detector.detect_and_redact(
                text, 
                strategy=RedactionStrategy.MASK
            )
            sanitized = redaction_result['redacted_text']
        
        # Remove toxic content (simple approach: remove sentences with violations)
        safety_violations = [v for v in violations if v['type'] == 'content_safety']
        for violation in safety_violations:
            location = violation['location']
            if location != 'full_text':
                # Remove the sentence containing the violation
                sentences = sanitized.split('.')
                sanitized = '. '.join(s for s in sentences if location.lower() not in s.lower())
        
        return sanitized
    
    def _calculate_confidence(self, violations: List[Dict[str, Any]]) -> float:
        """
        Calculate confidence score based on violations
        
        Note: Log probabilities are poor indicators of correctness for instruction-tuned models
        This uses violation-based heuristic instead
        """
        if not violations:
            return 1.0
        
        # Deduct confidence based on severity
        confidence = 1.0
        for violation in violations:
            if violation['severity'] == 'critical':
                confidence -= 0.3
            elif violation['severity'] == 'warning':
                confidence -= 0.1
        
        return max(0.0, confidence)
    
    def create_fallback_response(self, violation_type: str) -> str:
        """
        Generate safe fallback response when output fails guardrails
        
        Better than returning empty/error: provide informative message
        """
        fallback_messages = {
            'content_safety': "I'm sorry, I can't provide that type of response.",
            'pii': "I've detected sensitive information and can't complete this request.",
            'factual_consistency': "I don't have enough information to answer that accurately.",
            'language': "I can only respond in English at this time.",
            'schema': "I couldn't generate a properly formatted response.",
            'quality': "I wasn't able to generate a complete response.",
            'citation': "I couldn't verify all the sources for this response."
        }
        
        return fallback_messages.get(violation_type, "I'm unable to complete this request.")
