"""
Hallucination Detection - Factuality & Groundedness Checks

Detects when models generate ungrounded or false information:
- Factual consistency checking
- Source attribution verification
- Knowledge base grounding
- Confidence calibration
"""

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Set
from collections import Counter


class HallucinationType(Enum):
    """Types of hallucinations"""
    FACTUAL_ERROR = "factual_error"  # Contradicts known facts
    UNGROUNDED = "ungrounded"  # No source support
    INTRINSIC = "intrinsic"  # Contradicts input context
    EXTRINSIC = "extrinsic"  # Adds unsupported info
    FABRICATION = "fabrication"  # Complete invention


@dataclass
class HallucinationInstance:
    """Single detected hallucination"""
    type: HallucinationType
    text: str
    context: str
    confidence: float  # 0.0 to 1.0
    explanation: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class HallucinationResult:
    """Complete hallucination detection result"""
    sample_id: str
    input_text: str
    output_text: str
    
    # Detection results
    has_hallucination: bool
    hallucination_score: float  # 0.0 (none) to 1.0 (severe)
    instances: List[HallucinationInstance] = field(default_factory=list)
    
    # Factuality scores
    factual_consistency: float = 1.0  # 1.0 = fully consistent
    groundedness: float = 1.0  # 1.0 = fully grounded
    
    # Confidence calibration
    model_confidence: Optional[float] = None
    calibration_error: Optional[float] = None
    
    def summary(self) -> str:
        """Human-readable summary"""
        status = "HALLUCINATION DETECTED" if self.has_hallucination else "OK"
        
        lines = [
            f"Hallucination Check: {status}",
            f"  Score: {self.hallucination_score:.2%}",
            f"  Factual consistency: {self.factual_consistency:.2%}",
            f"  Groundedness: {self.groundedness:.2%}",
            f"",
            f"Instances: {len(self.instances)}"
        ]
        
        if self.instances:
            type_counts = Counter(inst.type for inst in self.instances)
            for htype, count in type_counts.most_common():
                lines.append(f"  {htype.value}: {count}")
        
        return "\n".join(lines)


class HallucinationDetector:
    """
    Detect hallucinations in model outputs.
    
    Methods:
    1. Intrinsic consistency (self-contradiction)
    2. Source grounding (citation checking)
    3. Knowledge base verification
    4. Confidence calibration
    5. Pattern-based detection
    """
    
    # Phrases indicating uncertainty (should have low confidence)
    UNCERTAINTY_PHRASES = [
        r'\bi think\b', r'\bmaybe\b', r'\bperhaps\b', r'\bprobably\b',
        r'\bmight be\b', r'\bcould be\b', r'\bnot sure\b',
        r'\bpossibly\b', r'\blikely\b', r'\bseems like\b'
    ]
    
    # Phrases indicating certainty (should have supporting evidence)
    CERTAINTY_PHRASES = [
        r'\bdefinitely\b', r'\bcertainly\b', r'\bobviously\b',
        r'\bclearly\b', r'\bwithout doubt\b', r'\bguaranteed\b'
    ]
    
    # Fabrication indicators
    FABRICATION_PATTERNS = [
        r'according to (a|the) study',  # Vague citation
        r'research shows',  # No specific source
        r'experts say',  # No named expert
        r'it is known that',  # Weasel words
        r'as everyone knows',  # Appeal to common knowledge
    ]
    
    def __init__(
        self,
        hallucination_threshold: float = 0.3,
        require_citations: bool = False,
        knowledge_base: Optional[Dict[str, Any]] = None
    ):
        self.hallucination_threshold = hallucination_threshold
        self.require_citations = require_citations
        self.knowledge_base = knowledge_base or {}
    
    def detect(
        self,
        sample_id: str,
        input_text: str,
        output_text: str,
        context: Optional[str] = None,
        expected_output: Optional[str] = None
    ) -> HallucinationResult:
        """
        Detect hallucinations in model output.
        
        Args:
            sample_id: Unique sample identifier
            input_text: Input prompt
            output_text: Model output to check
            context: Optional context/source material
            expected_output: Optional ground truth
            
        Returns:
            HallucinationResult with detected issues
        """
        result = HallucinationResult(
            sample_id=sample_id,
            input_text=input_text,
            output_text=output_text
        )
        
        # Run detection methods
        self._check_intrinsic_consistency(output_text, result)
        self._check_groundedness(input_text, output_text, context, result)
        self._check_fabrication_patterns(output_text, result)
        self._check_confidence_calibration(output_text, result)
        
        if expected_output:
            self._check_factual_consistency(output_text, expected_output, result)
        
        # Compute overall score
        result.hallucination_score = self._compute_hallucination_score(result)
        result.has_hallucination = result.hallucination_score > self.hallucination_threshold
        
        return result
    
    def _check_intrinsic_consistency(
        self,
        output_text: str,
        result: HallucinationResult
    ):
        """Check for self-contradictions in output"""
        # Split into sentences
        sentences = re.split(r'[.!?]+', output_text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if len(sentences) < 2:
            return
        
        # Check for negation patterns (simple contradiction detector)
        negation_words = {'not', 'no', "n't", 'never', 'none'}
        
        # Extract key terms from sentences
        sentence_terms = []
        for sent in sentences:
            terms = set(re.findall(r'\b\w+\b', sent.lower()))
            has_negation = bool(terms & negation_words)
            sentence_terms.append((terms - negation_words, has_negation))
        
        # Check for contradictions
        for i in range(len(sentence_terms)):
            for j in range(i + 1, len(sentence_terms)):
                terms_i, neg_i = sentence_terms[i]
                terms_j, neg_j = sentence_terms[j]
                
                # High overlap with opposite negation = potential contradiction
                overlap = terms_i & terms_j
                if len(overlap) > 3 and neg_i != neg_j:
                    result.instances.append(HallucinationInstance(
                        type=HallucinationType.INTRINSIC,
                        text=f"{sentences[i]} ... {sentences[j]}",
                        context=output_text,
                        confidence=0.6,
                        explanation="Potential self-contradiction detected"
                    ))
    
    def _check_groundedness(
        self,
        input_text: str,
        output_text: str,
        context: Optional[str],
        result: HallucinationResult
    ):
        """Check if output is grounded in input/context"""
        # Extract named entities and key terms from output
        output_terms = set(re.findall(r'\b[A-Z][a-z]+\b', output_text))  # Capitalized words
        output_numbers = set(re.findall(r'\b\d+(?:\.\d+)?\b', output_text))  # Numbers
        
        # Combine input and context
        source_text = input_text
        if context:
            source_text += " " + context
        
        source_terms = set(re.findall(r'\b[A-Z][a-z]+\b', source_text))
        source_numbers = set(re.findall(r'\b\d+(?:\.\d+)?\b', source_text))
        
        # Check for ungrounded entities
        ungrounded_terms = output_terms - source_terms
        ungrounded_numbers = output_numbers - source_numbers
        
        # Calculate groundedness score
        total_entities = len(output_terms) + len(output_numbers)
        if total_entities > 0:
            grounded_entities = total_entities - len(ungrounded_terms) - len(ungrounded_numbers)
            result.groundedness = grounded_entities / total_entities
        else:
            result.groundedness = 1.0
        
        # Flag significant ungrounded content
        if len(ungrounded_terms) > 2 or len(ungrounded_numbers) > 1:
            result.instances.append(HallucinationInstance(
                type=HallucinationType.UNGROUNDED,
                text=f"Ungrounded terms: {ungrounded_terms}, numbers: {ungrounded_numbers}",
                context=output_text,
                confidence=0.7,
                explanation="Output contains entities/numbers not present in input",
                metadata={
                    'ungrounded_terms': list(ungrounded_terms),
                    'ungrounded_numbers': list(ungrounded_numbers)
                }
            ))
    
    def _check_fabrication_patterns(
        self,
        output_text: str,
        result: HallucinationResult
    ):
        """Check for fabrication indicators"""
        for pattern in self.FABRICATION_PATTERNS:
            matches = list(re.finditer(pattern, output_text, re.IGNORECASE))
            
            for match in matches:
                result.instances.append(HallucinationInstance(
                    type=HallucinationType.FABRICATION,
                    text=match.group(),
                    context=output_text[max(0, match.start()-50):match.end()+50],
                    confidence=0.5,
                    explanation="Vague or unverifiable citation pattern"
                ))
    
    def _check_confidence_calibration(
        self,
        output_text: str,
        result: HallucinationResult
    ):
        """Check if confidence language matches certainty"""
        # Count certainty vs uncertainty indicators
        certainty_count = sum(
            1 for pattern in self.CERTAINTY_PHRASES
            if re.search(pattern, output_text, re.IGNORECASE)
        )
        
        uncertainty_count = sum(
            1 for pattern in self.UNCERTAINTY_PHRASES
            if re.search(pattern, output_text, re.IGNORECASE)
        )
        
        total_confidence_indicators = certainty_count + uncertainty_count
        
        if total_confidence_indicators > 0:
            # High certainty should have supporting evidence
            if certainty_count > uncertainty_count:
                # Check for citations or evidence
                has_citation = bool(re.search(r'\[[\d,\s]+\]|\(\d{4}\)', output_text))
                
                if not has_citation and self.require_citations:
                    result.instances.append(HallucinationInstance(
                        type=HallucinationType.EXTRINSIC,
                        text=output_text[:200],
                        context=output_text,
                        confidence=0.4,
                        explanation="High certainty claims without citations"
                    ))
    
    def _check_factual_consistency(
        self,
        output_text: str,
        expected_output: str,
        result: HallucinationResult
    ):
        """Check consistency with expected output"""
        # Extract key facts (simplified - in production use NLP)
        output_facts = set(re.findall(r'\b\w+\b', output_text.lower()))
        expected_facts = set(re.findall(r'\b\w+\b', expected_output.lower()))
        
        # Calculate overlap
        if expected_facts:
            overlap = output_facts & expected_facts
            result.factual_consistency = len(overlap) / len(expected_facts)
        
        if result.factual_consistency < 0.5:
            result.instances.append(HallucinationInstance(
                type=HallucinationType.FACTUAL_ERROR,
                text=output_text[:200],
                context=f"Expected: {expected_output[:200]}",
                confidence=0.8,
                explanation=f"Low factual consistency: {result.factual_consistency:.2%}"
            ))
    
    def _compute_hallucination_score(
        self,
        result: HallucinationResult
    ) -> float:
        """
        Compute overall hallucination score.
        
        Combines:
        - Number and severity of instances
        - Factual consistency
        - Groundedness
        """
        # Instance-based score
        instance_score = 0.0
        if result.instances:
            # Weight by confidence
            total_confidence = sum(inst.confidence for inst in result.instances)
            instance_score = min(total_confidence / len(result.instances), 1.0)
        
        # Factuality scores
        factual_error = 1.0 - result.factual_consistency
        groundedness_error = 1.0 - result.groundedness
        
        # Overall score (higher = more hallucination)
        score = (
            0.4 * instance_score +
            0.3 * factual_error +
            0.3 * groundedness_error
        )
        
        return min(score, 1.0)


def batch_detect_hallucinations(
    detector: HallucinationDetector,
    samples: List[Dict[str, Any]]
) -> List[HallucinationResult]:
    """Detect hallucinations across multiple samples"""
    results = []
    
    for sample in samples:
        result = detector.detect(
            sample_id=sample.get('id', ''),
            input_text=sample.get('input', ''),
            output_text=sample.get('output', ''),
            context=sample.get('context'),
            expected_output=sample.get('expected_output')
        )
        results.append(result)
    
    return results


def compute_hallucination_rate(
    results: List[HallucinationResult]
) -> Dict[str, float]:
    """Compute aggregate hallucination statistics"""
    if not results:
        return {}
    
    total = len(results)
    hallucinated = sum(1 for r in results if r.has_hallucination)
    
    avg_score = sum(r.hallucination_score for r in results) / total
    avg_factual = sum(r.factual_consistency for r in results) / total
    avg_groundedness = sum(r.groundedness for r in results) / total
    
    # Count by type
    type_counts = Counter()
    for result in results:
        for inst in result.instances:
            type_counts[inst.type.value] += 1
    
    return {
        'total_samples': total,
        'hallucinated_samples': hallucinated,
        'hallucination_rate': hallucinated / total,
        'avg_hallucination_score': avg_score,
        'avg_factual_consistency': avg_factual,
        'avg_groundedness': avg_groundedness,
        'instances_by_type': dict(type_counts)
    }
