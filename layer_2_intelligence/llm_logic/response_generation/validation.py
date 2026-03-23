"""
Answer Validation

Validate quality of generated answers.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Any
from enum import Enum
import re


class ValidationType(Enum):
    """Types of validation checks"""
    HALLUCINATION = "hallucination"  # Answer contains info not in sources
    INCOMPLETENESS = "incompleteness"  # Answer doesn't address query
    CONTRADICTION = "contradiction"  # Answer contradicts sources
    IRRELEVANCE = "irrelevance"  # Answer off-topic
    FORMATTING = "formatting"  # Poor formatting
    LENGTH = "length"  # Too short or too long


class IssueType(Enum):
    """Severity of validation issues"""
    CRITICAL = "critical"  # Must fix
    WARNING = "warning"  # Should fix
    INFO = "info"  # Nice to fix


@dataclass
class QualityIssue:
    """A quality issue found during validation"""
    issue_type: ValidationType
    severity: IssueType
    description: str
    suggestion: Optional[str] = None
    
    def __str__(self) -> str:
        prefix = "🔴" if self.severity == IssueType.CRITICAL else "⚠️" if self.severity == IssueType.WARNING else "ℹ️"
        msg = f"{prefix} {self.issue_type.value}: {self.description}"
        if self.suggestion:
            msg += f"\n   Suggestion: {self.suggestion}"
        return msg


@dataclass
class ValidationResult:
    """Result of answer validation"""
    is_valid: bool
    issues: List[QualityIssue] = field(default_factory=list)
    score: float = 1.0  # 0-1 quality score
    
    def has_critical_issues(self) -> bool:
        """Check if any critical issues"""
        return any(i.severity == IssueType.CRITICAL for i in self.issues)
    
    def has_warnings(self) -> bool:
        """Check if any warnings"""
        return any(i.severity == IssueType.WARNING for i in self.issues)
    
    def __str__(self) -> str:
        status = "✅ Valid" if self.is_valid else "❌ Invalid"
        lines = [f"{status} (score: {self.score:.1%})"]
        
        if self.issues:
            lines.append("\nIssues:")
            for issue in self.issues:
                lines.append(f"  {issue}")
        
        return "\n".join(lines)


class AnswerValidator:
    """
    Validate quality of generated answers.
    
    Checks for hallucination, incompleteness, contradictions, etc.
    
    Example:
        validator = AnswerValidator()
        
        result = validator.validate(
            query="What is Redis?",
            answer="Redis is a NoSQL database...",
            sources=retrieved_chunks
        )
        
        if result.is_valid:
            print("Answer is valid")
        else:
            for issue in result.issues:
                print(issue)
        # ⚠️ incompleteness: Answer doesn't mention in-memory aspect
    """
    
    def __init__(self):
        """Initialize answer validator"""
        self.min_length = 10  # Minimum words
        self.max_length = 1000  # Maximum words
    
    def validate(
        self,
        query: str,
        answer: str,
        sources: List[Any]
    ) -> ValidationResult:
        """
        Validate answer quality.
        
        Args:
            query: Original query
            answer: Generated answer
            sources: Source chunks used
            
        Returns:
            Validation result with issues
        """
        issues = []
        
        # Check for hallucination
        hallucination_issues = self._check_hallucination(answer, sources)
        issues.extend(hallucination_issues)
        
        # Check completeness
        completeness_issues = self._check_completeness(query, answer)
        issues.extend(completeness_issues)
        
        # Check contradictions
        contradiction_issues = self._check_contradictions(answer, sources)
        issues.extend(contradiction_issues)
        
        # Check relevance
        relevance_issues = self._check_relevance(query, answer)
        issues.extend(relevance_issues)
        
        # Check formatting
        formatting_issues = self._check_formatting(answer)
        issues.extend(formatting_issues)
        
        # Check length
        length_issues = self._check_length(answer)
        issues.extend(length_issues)
        
        # Calculate quality score
        score = self._calculate_quality_score(issues)
        
        # Determine if valid (no critical issues)
        is_valid = not any(i.severity == IssueType.CRITICAL for i in issues)
        
        return ValidationResult(
            is_valid=is_valid,
            issues=issues,
            score=score
        )
    
    def _check_hallucination(self, answer: str, sources: List[Any]) -> List[QualityIssue]:
        """Check for hallucinated information"""
        issues = []
        
        # Extract key claims from answer
        # In production, would use NER or semantic parsing
        # For now, simple heuristics
        
        if not sources:
            issues.append(QualityIssue(
                issue_type=ValidationType.HALLUCINATION,
                severity=IssueType.CRITICAL,
                description="No sources provided - cannot verify answer",
                suggestion="Provide source chunks to validate against"
            ))
            return issues
        
        # Check if answer mentions specific facts not in sources
        answer_words = set(answer.lower().split())
        source_words = set()
        
        for source in sources:
            text = self._get_text(source).lower()
            source_words.update(text.split())
        
        # Look for numbers/dates that might be hallucinated
        answer_numbers = re.findall(r'\b\d+(?:\.\d+)?\b', answer)
        source_text = ' '.join(self._get_text(s) for s in sources)
        
        for number in answer_numbers:
            if number not in source_text:
                issues.append(QualityIssue(
                    issue_type=ValidationType.HALLUCINATION,
                    severity=IssueType.WARNING,
                    description=f"Number '{number}' in answer not found in sources",
                    suggestion="Verify this number is accurate"
                ))
        
        return issues
    
    def _check_completeness(self, query: str, answer: str) -> List[QualityIssue]:
        """Check if answer addresses the query"""
        issues = []
        
        # Extract key question words
        question_words = ['what', 'how', 'why', 'when', 'where', 'who']
        query_lower = query.lower()
        
        # Check if answer addresses the question type
        if query_lower.startswith('how'):
            # Should include steps or methods
            if 'step' not in answer.lower() and 'method' not in answer.lower():
                issues.append(QualityIssue(
                    issue_type=ValidationType.INCOMPLETENESS,
                    severity=IssueType.WARNING,
                    description="'How' question but answer lacks steps/methods",
                    suggestion="Include procedural steps or methods"
                ))
        
        if query_lower.startswith('why'):
            # Should include reasons or explanations
            if 'because' not in answer.lower() and 'reason' not in answer.lower():
                issues.append(QualityIssue(
                    issue_type=ValidationType.INCOMPLETENESS,
                    severity=IssueType.WARNING,
                    description="'Why' question but answer lacks reasons",
                    suggestion="Include reasons or explanations"
                ))
        
        # Check if query keywords appear in answer
        query_words = set(query.lower().split())
        # Remove question words
        query_words -= set(question_words)
        
        answer_words = set(answer.lower().split())
        missing_words = query_words - answer_words
        
        # Filter out common words
        stopwords = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for'}
        missing_important = missing_words - stopwords
        
        if len(missing_important) > len(query_words) * 0.5:
            issues.append(QualityIssue(
                issue_type=ValidationType.INCOMPLETENESS,
                severity=IssueType.WARNING,
                description=f"Answer missing key query terms: {', '.join(list(missing_important)[:3])}",
                suggestion="Ensure answer addresses query keywords"
            ))
        
        return issues
    
    def _check_contradictions(self, answer: str, sources: List[Any]) -> List[QualityIssue]:
        """Check for contradictions"""
        issues = []
        
        # Look for contradiction indicators
        answer_lower = answer.lower()
        
        # Check for conflicting statements
        contradiction_phrases = [
            'however', 'but', 'although', 'despite',
            'on the other hand', 'contrary to'
        ]
        
        contradiction_count = sum(
            1 for phrase in contradiction_phrases 
            if phrase in answer_lower
        )
        
        if contradiction_count > 2:
            issues.append(QualityIssue(
                issue_type=ValidationType.CONTRADICTION,
                severity=IssueType.WARNING,
                description="Answer contains multiple contradictory statements",
                suggestion="Reconcile conflicting information"
            ))
        
        return issues
    
    def _check_relevance(self, query: str, answer: str) -> List[QualityIssue]:
        """Check if answer is relevant to query"""
        issues = []
        
        # Calculate word overlap
        query_words = set(query.lower().split())
        answer_words = set(answer.lower().split())
        
        overlap = len(query_words & answer_words)
        relevance = overlap / len(query_words) if query_words else 0.0
        
        if relevance < 0.2:
            issues.append(QualityIssue(
                issue_type=ValidationType.IRRELEVANCE,
                severity=IssueType.CRITICAL,
                description="Answer appears unrelated to query",
                suggestion="Ensure answer addresses the question"
            ))
        elif relevance < 0.4:
            issues.append(QualityIssue(
                issue_type=ValidationType.IRRELEVANCE,
                severity=IssueType.WARNING,
                description="Answer may not fully address query",
                suggestion="Check answer relevance"
            ))
        
        return issues
    
    def _check_formatting(self, answer: str) -> List[QualityIssue]:
        """Check answer formatting"""
        issues = []
        
        # Check for basic formatting issues
        
        # Multiple consecutive spaces
        if '  ' in answer:
            issues.append(QualityIssue(
                issue_type=ValidationType.FORMATTING,
                severity=IssueType.INFO,
                description="Answer contains multiple consecutive spaces",
                suggestion="Clean up spacing"
            ))
        
        # No punctuation at end
        if answer and not answer[-1] in '.!?':
            issues.append(QualityIssue(
                issue_type=ValidationType.FORMATTING,
                severity=IssueType.INFO,
                description="Answer doesn't end with punctuation",
                suggestion="Add period at end"
            ))
        
        # All caps (shouting)
        if answer.isupper() and len(answer) > 20:
            issues.append(QualityIssue(
                issue_type=ValidationType.FORMATTING,
                severity=IssueType.WARNING,
                description="Answer is all caps",
                suggestion="Use proper capitalization"
            ))
        
        return issues
    
    def _check_length(self, answer: str) -> List[QualityIssue]:
        """Check answer length"""
        issues = []
        
        word_count = len(answer.split())
        
        if word_count < self.min_length:
            issues.append(QualityIssue(
                issue_type=ValidationType.LENGTH,
                severity=IssueType.WARNING,
                description=f"Answer too short ({word_count} words, minimum {self.min_length})",
                suggestion="Provide more detail"
            ))
        
        if word_count > self.max_length:
            issues.append(QualityIssue(
                issue_type=ValidationType.LENGTH,
                severity=IssueType.WARNING,
                description=f"Answer too long ({word_count} words, maximum {self.max_length})",
                suggestion="Condense answer"
            ))
        
        return issues
    
    def _calculate_quality_score(self, issues: List[QualityIssue]) -> float:
        """Calculate overall quality score"""
        if not issues:
            return 1.0
        
        # Deduct based on severity
        score = 1.0
        
        for issue in issues:
            if issue.severity == IssueType.CRITICAL:
                score -= 0.3
            elif issue.severity == IssueType.WARNING:
                score -= 0.1
            else:  # INFO
                score -= 0.05
        
        return max(0.0, score)
    
    def _get_text(self, source: Any) -> str:
        """Extract text from source"""
        if isinstance(source, dict):
            return source.get('text', source.get('content', ''))
        elif hasattr(source, 'text'):
            return source.text
        elif hasattr(source, 'content'):
            return source.content
        return str(source)
