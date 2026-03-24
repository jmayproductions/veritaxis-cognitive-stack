"""
Document Grading & Relevance Checking

Grade documents for relevance, quality, and suitability.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class GradingCriteria(Enum):
    """Document grading criteria"""
    RELEVANCE = "relevance"
    COMPLETENESS = "completeness"
    ACCURACY = "accuracy"
    CLARITY = "clarity"
    RECENCY = "recency"
    AUTHORITY = "authority"
    COVERAGE = "coverage"
    SPECIFICITY = "specificity"


class RelevanceLevel(Enum):
    """Relevance levels"""
    NOT_RELEVANT = 0
    MARGINALLY_RELEVANT = 1
    SOMEWHAT_RELEVANT = 2
    RELEVANT = 3
    HIGHLY_RELEVANT = 4


@dataclass
class RelevanceScore:
    """Relevance scoring result"""
    document_id: str
    query: str
    relevance_level: RelevanceLevel
    score: float
    reasoning: str = ""
    confidence: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class QualityMetrics:
    """Document quality metrics"""
    document_id: str
    completeness_score: float = 0.0
    accuracy_score: float = 0.0
    clarity_score: float = 0.0
    recency_score: float = 0.0
    authority_score: float = 0.0
    overall_score: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def compute_overall(self) -> float:
        """Compute overall quality score"""
        scores = [
            self.completeness_score,
            self.accuracy_score,
            self.clarity_score,
            self.recency_score,
            self.authority_score
        ]
        valid_scores = [s for s in scores if s > 0]
        self.overall_score = sum(valid_scores) / len(valid_scores) if valid_scores else 0.0
        return self.overall_score


@dataclass
class GradingResult:
    """Comprehensive grading result"""
    document_id: str
    query: Optional[str] = None
    relevance: Optional[RelevanceScore] = None
    quality: Optional[QualityMetrics] = None
    passed: bool = False
    grade: str = "F"
    recommendations: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)
    
    def compute_grade(self) -> str:
        """Compute letter grade"""
        score = 0.0
        
        if self.relevance:
            score += self.relevance.score * 0.4
        
        if self.quality:
            score += self.quality.overall_score * 0.6
        
        # Convert to letter grade
        if score >= 0.9:
            self.grade = "A"
            self.passed = True
        elif score >= 0.8:
            self.grade = "B"
            self.passed = True
        elif score >= 0.7:
            self.grade = "C"
            self.passed = True
        elif score >= 0.6:
            self.grade = "D"
            self.passed = False
        else:
            self.grade = "F"
            self.passed = False
        
        return self.grade


class DocumentGrader:
    """
    Document grading and relevance scoring.
    
    Features:
    - Relevance scoring against queries
    - Quality metrics calculation
    - Multi-criteria grading
    - Threshold-based filtering
    """
    
    def __init__(self, min_relevance: float = 0.5, min_quality: float = 0.6):
        self.min_relevance = min_relevance
        self.min_quality = min_quality
        self.grading_history: List[GradingResult] = []
    
    def score_relevance(
        self,
        document_id: str,
        document_content: str,
        query: str,
        use_llm: bool = False
    ) -> RelevanceScore:
        """Score document relevance to query"""
        # Simple keyword-based relevance (in production, use LLM or embedding similarity)
        query_terms = set(query.lower().split())
        doc_terms = set(document_content.lower().split())
        
        # Calculate overlap
        overlap = query_terms.intersection(doc_terms)
        overlap_ratio = len(overlap) / len(query_terms) if query_terms else 0.0
        
        # Determine relevance level
        if overlap_ratio >= 0.8:
            level = RelevanceLevel.HIGHLY_RELEVANT
        elif overlap_ratio >= 0.6:
            level = RelevanceLevel.RELEVANT
        elif overlap_ratio >= 0.4:
            level = RelevanceLevel.SOMEWHAT_RELEVANT
        elif overlap_ratio >= 0.2:
            level = RelevanceLevel.MARGINALLY_RELEVANT
        else:
            level = RelevanceLevel.NOT_RELEVANT
        
        score = RelevanceScore(
            document_id=document_id,
            query=query,
            relevance_level=level,
            score=overlap_ratio,
            reasoning=f"Found {len(overlap)} matching terms out of {len(query_terms)}",
            confidence=0.7  # Higher with LLM grading
        )
        
        return score
    
    def compute_quality_metrics(
        self,
        document_id: str,
        document_content: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> QualityMetrics:
        """Compute document quality metrics"""
        metrics = QualityMetrics(document_id=document_id, metadata=metadata or {})
        
        # Completeness - check document length and structure
        content_length = len(document_content)
        if content_length > 1000:
            metrics.completeness_score = 1.0
        elif content_length > 500:
            metrics.completeness_score = 0.8
        elif content_length > 200:
            metrics.completeness_score = 0.6
        else:
            metrics.completeness_score = 0.4
        
        # Clarity - check readability (simplified)
        sentences = document_content.split('.')
        avg_sentence_length = content_length / max(len(sentences), 1)
        if 10 <= avg_sentence_length <= 25:
            metrics.clarity_score = 1.0
        elif avg_sentence_length < 10 or avg_sentence_length > 40:
            metrics.clarity_score = 0.6
        else:
            metrics.clarity_score = 0.8
        
        # Authority - check metadata for source credibility
        if metadata:
            source = metadata.get('source', '').lower()
            if any(term in source for term in ['official', 'research', 'academic', 'peer-reviewed']):
                metrics.authority_score = 1.0
            elif any(term in source for term in ['news', 'article', 'publication']):
                metrics.authority_score = 0.7
            else:
                metrics.authority_score = 0.5
        else:
            metrics.authority_score = 0.5
        
        # Recency - check publication date
        if metadata and 'date' in metadata:
            pub_date = metadata.get('date')
            # Simplified - in production, parse date and compare
            metrics.recency_score = 0.8
        else:
            metrics.recency_score = 0.5
        
        # Accuracy - would require fact-checking (default to neutral)
        metrics.accuracy_score = 0.7
        
        # Compute overall
        metrics.compute_overall()
        
        return metrics
    
    def grade_document(
        self,
        document_id: str,
        document_content: str,
        query: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> GradingResult:
        """Comprehensive document grading"""
        result = GradingResult(document_id=document_id, query=query)
        
        # Score relevance if query provided
        if query:
            result.relevance = self.score_relevance(
                document_id,
                document_content,
                query
            )
        
        # Compute quality metrics
        result.quality = self.compute_quality_metrics(
            document_id,
            document_content,
            metadata
        )
        
        # Compute grade
        result.compute_grade()
        
        # Generate recommendations
        if result.relevance and result.relevance.score < self.min_relevance:
            result.recommendations.append("Document may not be relevant to query")
        
        if result.quality and result.quality.completeness_score < 0.6:
            result.recommendations.append("Document appears incomplete")
        
        if result.quality and result.quality.clarity_score < 0.6:
            result.recommendations.append("Document clarity could be improved")
        
        # Store in history
        self.grading_history.append(result)
        
        return result
    
    def filter_by_grade(
        self,
        documents: List[Dict[str, Any]],
        query: str,
        min_grade: str = "C"
    ) -> List[Dict[str, Any]]:
        """Filter documents by minimum grade"""
        grade_order = {"A": 4, "B": 3, "C": 2, "D": 1, "F": 0}
        min_grade_value = grade_order.get(min_grade, 0)
        
        filtered = []
        
        for doc in documents:
            doc_id = doc.get('id', str(hash(str(doc))))
            content = doc.get('content', '')
            
            result = self.grade_document(doc_id, content, query, doc.get('metadata'))
            
            if grade_order.get(result.grade, 0) >= min_grade_value:
                filtered.append(doc)
        
        return filtered
    
    def get_top_documents(
        self,
        documents: List[Dict[str, Any]],
        query: str,
        top_k: int = 5
    ) -> List[tuple]:
        """Get top-k documents by grade"""
        graded_docs = []
        
        for doc in documents:
            doc_id = doc.get('id', str(hash(str(doc))))
            content = doc.get('content', '')
            
            result = self.grade_document(doc_id, content, query, doc.get('metadata'))
            
            # Compute numeric score for sorting
            score = 0.0
            if result.relevance:
                score += result.relevance.score * 0.4
            if result.quality:
                score += result.quality.overall_score * 0.6
            
            graded_docs.append((doc, result, score))
        
        # Sort by score descending
        graded_docs.sort(key=lambda x: x[2], reverse=True)
        
        return graded_docs[:top_k]


class DocumentValidator:
    """
    Document validation for RAG pipelines.
    
    Features:
    - Pre-retrieval validation
    - Post-retrieval quality checks
    - Relevance filtering
    - Quality assurance
    """
    
    def __init__(self, grader: Optional[DocumentGrader] = None):
        self.grader = grader or DocumentGrader()
        self.validation_stats = {
            'total_validated': 0,
            'passed': 0,
            'failed': 0,
            'filtered_out': 0
        }
    
    def validate_retrieved_documents(
        self,
        documents: List[Dict[str, Any]],
        query: str,
        min_relevance: float = 0.5,
        min_quality: float = 0.6
    ) -> Dict[str, Any]:
        """Validate retrieved documents"""
        valid_docs = []
        invalid_docs = []
        
        for doc in documents:
            doc_id = doc.get('id', str(hash(str(doc))))
            content = doc.get('content', '')
            
            # Grade document
            result = self.grader.grade_document(doc_id, content, query, doc.get('metadata'))
            
            # Check thresholds
            is_valid = True
            
            if result.relevance and result.relevance.score < min_relevance:
                is_valid = False
            
            if result.quality and result.quality.overall_score < min_quality:
                is_valid = False
            
            if is_valid:
                valid_docs.append({
                    'document': doc,
                    'grading': result
                })
                self.validation_stats['passed'] += 1
            else:
                invalid_docs.append({
                    'document': doc,
                    'grading': result,
                    'reasons': result.recommendations
                })
                self.validation_stats['failed'] += 1
            
            self.validation_stats['total_validated'] += 1
        
        self.validation_stats['filtered_out'] = len(invalid_docs)
        
        return {
            'valid_documents': valid_docs,
            'invalid_documents': invalid_docs,
            'pass_rate': len(valid_docs) / len(documents) if documents else 0.0,
            'statistics': self.validation_stats
        }
    
    def validate_for_generation(
        self,
        documents: List[Dict[str, Any]],
        query: str,
        min_docs: int = 1
    ) -> Dict[str, Any]:
        """Validate documents are suitable for generation"""
        validation_result = self.validate_retrieved_documents(documents, query)
        
        valid_count = len(validation_result['valid_documents'])
        
        # Check if enough valid documents
        is_ready = valid_count >= min_docs
        
        return {
            'is_ready_for_generation': is_ready,
            'valid_document_count': valid_count,
            'required_minimum': min_docs,
            'validation_result': validation_result,
            'recommendation': 'Proceed with generation' if is_ready else 'Retrieve more documents'
        }
