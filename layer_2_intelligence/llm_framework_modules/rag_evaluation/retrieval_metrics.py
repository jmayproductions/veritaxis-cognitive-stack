"""
Retrieval Metrics

Calculate retrieval quality metrics: Precision, Recall, MRR, NDCG.
"""

from dataclasses import dataclass
from typing import List, Any, Dict, Optional
from enum import Enum
import math


class RelevanceJudgment(Enum):
    """Relevance levels for documents"""
    NOT_RELEVANT = 0
    PARTIALLY_RELEVANT = 1
    RELEVANT = 2
    HIGHLY_RELEVANT = 3


@dataclass
class PrecisionRecall:
    """Precision and recall scores"""
    precision: float  # TP / (TP + FP)
    recall: float  # TP / (TP + FN)
    f1: float  # Harmonic mean
    
    def __str__(self) -> str:
        return f"P: {self.precision:.1%}, R: {self.recall:.1%}, F1: {self.f1:.1%}"


@dataclass
class MRRScore:
    """Mean Reciprocal Rank"""
    mrr: float  # 1 / rank_of_first_relevant
    first_relevant_rank: Optional[int] = None
    
    def __str__(self) -> str:
        if self.first_relevant_rank:
            return f"MRR: {self.mrr:.3f} (first relevant at rank {self.first_relevant_rank})"
        return f"MRR: {self.mrr:.3f}"


@dataclass
class NDCGScore:
    """Normalized Discounted Cumulative Gain"""
    ndcg: float  # Normalized DCG
    dcg: float  # Actual DCG
    idcg: float  # Ideal DCG
    k: int  # Top-k considered
    
    def __str__(self) -> str:
        return f"NDCG@{self.k}: {self.ndcg:.3f}"


@dataclass
class RetrievalScore:
    """Complete retrieval evaluation"""
    precision: float
    recall: float
    f1: float
    mrr: float
    ndcg: float
    
    num_retrieved: int = 0
    num_relevant: int = 0
    num_relevant_retrieved: int = 0


class RetrievalMetrics:
    """
    Calculate retrieval quality metrics.
    
    Implements standard IR metrics:
    - Precision@K
    - Recall@K  
    - F1 Score
    - Mean Reciprocal Rank (MRR)
    - Normalized Discounted Cumulative Gain (NDCG)
    
    Example:
        metrics = RetrievalMetrics()
        
        retrieved = [doc1, doc2, doc3, doc4, doc5]
        relevant = [doc1, doc3, doc6]  # doc6 not retrieved
        
        score = metrics.evaluate(
            query="What is Redis?",
            retrieved_docs=retrieved,
            relevant_docs=relevant
        )
        
        print(f"Precision: {score.precision:.1%}")  # 2/5 = 40%
        print(f"Recall: {score.recall:.1%}")  # 2/3 = 67%
        print(f"F1: {score.f1:.1%}")
        print(f"MRR: {score.mrr:.3f}")
        print(f"NDCG: {score.ndcg:.3f}")
    """
    
    def __init__(self):
        """Initialize retrieval metrics"""
        pass
    
    def evaluate(
        self,
        query: str,
        retrieved_docs: List[Any],
        relevant_docs: List[Any],
        config: Optional[Any] = None
    ) -> RetrievalScore:
        """
        Evaluate retrieval quality.
        
        Args:
            query: Query string
            retrieved_docs: Documents retrieved by system
            relevant_docs: Ground truth relevant documents
            config: Evaluation config (optional)
            
        Returns:
            Complete retrieval score
        """
        # Extract doc IDs
        retrieved_ids = [self._get_doc_id(d) for d in retrieved_docs]
        relevant_ids = [self._get_doc_id(d) for d in relevant_docs]
        
        # Calculate precision/recall
        pr = self.precision_recall(retrieved_ids, relevant_ids)
        
        # Calculate MRR
        mrr_score = self.mrr(retrieved_ids, relevant_ids)
        
        # Calculate NDCG
        relevance_scores = self._get_relevance_scores(retrieved_ids, relevant_ids)
        ndcg_score = self.ndcg(relevance_scores, k=len(retrieved_ids))
        
        return RetrievalScore(
            precision=pr.precision,
            recall=pr.recall,
            f1=pr.f1,
            mrr=mrr_score.mrr,
            ndcg=ndcg_score.ndcg,
            num_retrieved=len(retrieved_ids),
            num_relevant=len(relevant_ids),
            num_relevant_retrieved=len(set(retrieved_ids) & set(relevant_ids))
        )
    
    def precision_recall(
        self,
        retrieved: List[str],
        relevant: List[str]
    ) -> PrecisionRecall:
        """
        Calculate precision and recall.
        
        Args:
            retrieved: Retrieved document IDs
            relevant: Relevant document IDs
            
        Returns:
            Precision/Recall scores
        """
        if not retrieved:
            return PrecisionRecall(precision=0.0, recall=0.0, f1=0.0)
        
        if not relevant:
            return PrecisionRecall(precision=0.0, recall=0.0, f1=0.0)
        
        # True positives: retrieved AND relevant
        tp = len(set(retrieved) & set(relevant))
        
        # Precision: TP / (TP + FP) = TP / retrieved
        precision = tp / len(retrieved)
        
        # Recall: TP / (TP + FN) = TP / relevant
        recall = tp / len(relevant)
        
        # F1: harmonic mean
        if precision + recall > 0:
            f1 = 2 * (precision * recall) / (precision + recall)
        else:
            f1 = 0.0
        
        return PrecisionRecall(
            precision=precision,
            recall=recall,
            f1=f1
        )
    
    def mrr(
        self,
        retrieved: List[str],
        relevant: List[str]
    ) -> MRRScore:
        """
        Calculate Mean Reciprocal Rank.
        
        MRR = 1 / rank of first relevant document
        
        Args:
            retrieved: Retrieved document IDs (in rank order)
            relevant: Relevant document IDs
            
        Returns:
            MRR score
        """
        relevant_set = set(relevant)
        
        for rank, doc_id in enumerate(retrieved, start=1):
            if doc_id in relevant_set:
                return MRRScore(
                    mrr=1.0 / rank,
                    first_relevant_rank=rank
                )
        
        # No relevant documents found
        return MRRScore(mrr=0.0, first_relevant_rank=None)
    
    def ndcg(
        self,
        relevance_scores: List[float],
        k: Optional[int] = None
    ) -> NDCGScore:
        """
        Calculate Normalized Discounted Cumulative Gain.
        
        NDCG@k = DCG@k / IDCG@k
        DCG@k = sum(rel_i / log2(i+1))
        
        Args:
            relevance_scores: Relevance scores for retrieved docs (in rank order)
            k: Top-k to consider (None = all)
            
        Returns:
            NDCG score
        """
        if not relevance_scores:
            return NDCGScore(ndcg=0.0, dcg=0.0, idcg=0.0, k=0)
        
        k = k or len(relevance_scores)
        scores = relevance_scores[:k]
        
        # Calculate DCG
        dcg = self._calculate_dcg(scores)
        
        # Calculate IDCG (ideal DCG with perfect ranking)
        ideal_scores = sorted(scores, reverse=True)
        idcg = self._calculate_dcg(ideal_scores)
        
        # Normalize
        ndcg = dcg / idcg if idcg > 0 else 0.0
        
        return NDCGScore(
            ndcg=ndcg,
            dcg=dcg,
            idcg=idcg,
            k=k
        )
    
    def _calculate_dcg(self, scores: List[float]) -> float:
        """Calculate DCG from relevance scores"""
        dcg = 0.0
        for i, score in enumerate(scores, start=1):
            # DCG = sum(score / log2(i+1))
            dcg += score / math.log2(i + 1)
        return dcg
    
    def _get_doc_id(self, doc: Any) -> str:
        """Extract document ID"""
        if isinstance(doc, dict):
            return doc.get('id', doc.get('doc_id', str(hash(str(doc)))[:8]))
        elif hasattr(doc, 'id'):
            return doc.id
        elif hasattr(doc, 'doc_id'):
            return doc.doc_id
        else:
            return str(hash(str(doc)))[:8]
    
    def _get_relevance_scores(
        self,
        retrieved_ids: List[str],
        relevant_ids: List[str]
    ) -> List[float]:
        """Get binary relevance scores (0 or 1)"""
        relevant_set = set(relevant_ids)
        return [1.0 if doc_id in relevant_set else 0.0 for doc_id in retrieved_ids]
    
    def precision_at_k(
        self,
        retrieved: List[str],
        relevant: List[str],
        k: int
    ) -> float:
        """Calculate Precision@k"""
        retrieved_k = retrieved[:k]
        tp = len(set(retrieved_k) & set(relevant))
        return tp / k if k > 0 else 0.0
    
    def recall_at_k(
        self,
        retrieved: List[str],
        relevant: List[str],
        k: int
    ) -> float:
        """Calculate Recall@k"""
        retrieved_k = retrieved[:k]
        tp = len(set(retrieved_k) & set(relevant))
        return tp / len(relevant) if relevant else 0.0
    
    def average_precision(
        self,
        retrieved: List[str],
        relevant: List[str]
    ) -> float:
        """
        Calculate Average Precision (AP).
        
        AP = sum(P@k * rel(k)) / num_relevant
        """
        if not relevant:
            return 0.0
        
        relevant_set = set(relevant)
        precisions = []
        num_relevant_seen = 0
        
        for k, doc_id in enumerate(retrieved, start=1):
            if doc_id in relevant_set:
                num_relevant_seen += 1
                precision_at_k = num_relevant_seen / k
                precisions.append(precision_at_k)
        
        if not precisions:
            return 0.0
        
        return sum(precisions) / len(relevant)
