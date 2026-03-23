"""
RAG Evaluation Core

Main orchestrator for RAG system evaluation.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Callable
from enum import Enum
from datetime import datetime


class EvaluationMode(Enum):
    """Evaluation modes"""
    RETRIEVAL_ONLY = "retrieval_only"  # Only evaluate retrieval
    ANSWER_ONLY = "answer_only"  # Only evaluate answers
    END_TO_END = "end_to_end"  # Full pipeline evaluation
    ABLATION = "ablation"  # Component ablation study


class MetricType(Enum):
    """Types of metrics"""
    RETRIEVAL = "retrieval"
    ANSWER = "answer"
    LATENCY = "latency"
    COST = "cost"
    QUALITY = "quality"


@dataclass
class EvaluationConfig:
    """Configuration for evaluation"""
    mode: EvaluationMode = EvaluationMode.END_TO_END
    
    # Retrieval metrics
    calculate_precision: bool = True
    calculate_recall: bool = True
    calculate_mrr: bool = True
    calculate_ndcg: bool = True
    relevance_threshold: float = 0.5
    
    # Answer metrics
    calculate_correctness: bool = True
    calculate_relevance: bool = True
    calculate_completeness: bool = True
    calculate_fluency: bool = True
    
    # Performance metrics
    track_latency: bool = True
    track_cost: bool = True
    
    # Comparison
    compare_to_baseline: bool = False
    baseline_name: Optional[str] = None


@dataclass
class EvaluationResult:
    """Complete evaluation result"""
    # Retrieval metrics
    retrieval_precision: float = 0.0
    retrieval_recall: float = 0.0
    mrr: float = 0.0
    ndcg: float = 0.0
    
    # Answer metrics
    answer_correctness: float = 0.0
    answer_relevance: float = 0.0
    answer_completeness: float = 0.0
    answer_fluency: float = 0.0
    
    # Performance
    avg_latency_ms: float = 0.0
    total_cost: float = 0.0
    
    # Metadata
    num_queries: int = 0
    timestamp: datetime = field(default_factory=datetime.now)
    config: Optional[EvaluationConfig] = None
    
    def overall_score(self) -> float:
        """Calculate overall score (0-1)"""
        scores = []
        
        if self.retrieval_precision > 0:
            scores.append(self.retrieval_precision)
        if self.retrieval_recall > 0:
            scores.append(self.retrieval_recall)
        if self.answer_correctness > 0:
            scores.append(self.answer_correctness)
        if self.answer_relevance > 0:
            scores.append(self.answer_relevance)
        
        return sum(scores) / len(scores) if scores else 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'retrieval': {
                'precision': self.retrieval_precision,
                'recall': self.retrieval_recall,
                'mrr': self.mrr,
                'ndcg': self.ndcg,
            },
            'answer': {
                'correctness': self.answer_correctness,
                'relevance': self.answer_relevance,
                'completeness': self.answer_completeness,
                'fluency': self.answer_fluency,
            },
            'performance': {
                'avg_latency_ms': self.avg_latency_ms,
                'total_cost': self.total_cost,
            },
            'overall': self.overall_score(),
            'num_queries': self.num_queries,
            'timestamp': self.timestamp.isoformat(),
        }


class RAGEvaluator:
    """
    Main orchestrator for RAG evaluation.
    
    Evaluates retrieval quality, answer quality, and overall
    system performance against ground truth data.
    
    Example:
        evaluator = RAGEvaluator()
        
        # Load ground truth
        dataset = ground_truth_manager.load_dataset("eval_set.json")
        
        # Evaluate RAG system
        result = evaluator.evaluate(
            rag_system=my_rag_system,
            dataset=dataset
        )
        
        print(f"Precision: {result.retrieval_precision:.1%}")
        print(f"Recall: {result.retrieval_recall:.1%}")
        print(f"Answer Correctness: {result.answer_correctness:.1%}")
        print(f"Overall Score: {result.overall_score():.1%}")
    """
    
    def __init__(self, config: Optional[EvaluationConfig] = None):
        """
        Initialize RAG evaluator.
        
        Args:
            config: Evaluation configuration
        """
        self.config = config or EvaluationConfig()
        
        # Lazy-load components
        self._retrieval_metrics = None
        self._answer_metrics = None
    
    @property
    def retrieval_metrics(self):
        """Lazy-load retrieval metrics"""
        if self._retrieval_metrics is None:
            from .retrieval_metrics import RetrievalMetrics
            self._retrieval_metrics = RetrievalMetrics()
        return self._retrieval_metrics
    
    @property
    def answer_metrics(self):
        """Lazy-load answer metrics"""
        if self._answer_metrics is None:
            from .answer_metrics import AnswerMetrics
            self._answer_metrics = AnswerMetrics()
        return self._answer_metrics
    
    def evaluate(
        self,
        rag_system: Any,
        dataset: 'GroundTruthDataset',
        verbose: bool = False
    ) -> EvaluationResult:
        """
        Evaluate RAG system on dataset.
        
        Args:
            rag_system: RAG system to evaluate (must have query() method)
            dataset: Ground truth dataset
            verbose: Print progress
            
        Returns:
            Evaluation result
        """
        import time
        
        result = EvaluationResult(config=self.config)
        
        # Track metrics across queries
        retrieval_scores = []
        answer_scores = []
        latencies = []
        costs = []
        
        for i, item in enumerate(dataset.items):
            if verbose and i % 10 == 0:
                print(f"Evaluating {i+1}/{len(dataset.items)}...")
            
            # Run query
            start = time.time()
            try:
                response = rag_system.query(item.query)
                latency = (time.time() - start) * 1000
            except Exception as e:
                if verbose:
                    print(f"Error on query '{item.query}': {e}")
                continue
            
            # Extract results
            retrieved_docs = self._extract_retrieved_docs(response)
            generated_answer = self._extract_answer(response)
            
            # Evaluate retrieval
            if self.config.mode in [EvaluationMode.RETRIEVAL_ONLY, EvaluationMode.END_TO_END]:
                ret_score = self.retrieval_metrics.evaluate(
                    query=item.query,
                    retrieved_docs=retrieved_docs,
                    relevant_docs=item.relevant_docs,
                    config=self.config
                )
                retrieval_scores.append(ret_score)
            
            # Evaluate answer
            if self.config.mode in [EvaluationMode.ANSWER_ONLY, EvaluationMode.END_TO_END]:
                ans_score = self.answer_metrics.evaluate(
                    query=item.query,
                    generated_answer=generated_answer,
                    reference_answer=item.reference_answer,
                    config=self.config
                )
                answer_scores.append(ans_score)
            
            # Track performance
            if self.config.track_latency:
                latencies.append(latency)
            
            if self.config.track_cost:
                cost = self._estimate_cost(response)
                costs.append(cost)
        
        # Aggregate results
        result.num_queries = len(dataset.items)
        
        if retrieval_scores:
            result.retrieval_precision = sum(s.precision for s in retrieval_scores) / len(retrieval_scores)
            result.retrieval_recall = sum(s.recall for s in retrieval_scores) / len(retrieval_scores)
            result.mrr = sum(s.mrr for s in retrieval_scores) / len(retrieval_scores)
            result.ndcg = sum(s.ndcg for s in retrieval_scores) / len(retrieval_scores)
        
        if answer_scores:
            result.answer_correctness = sum(s.correctness for s in answer_scores) / len(answer_scores)
            result.answer_relevance = sum(s.relevance for s in answer_scores) / len(answer_scores)
            result.answer_completeness = sum(s.completeness for s in answer_scores) / len(answer_scores)
            result.answer_fluency = sum(s.fluency for s in answer_scores) / len(answer_scores)
        
        if latencies:
            result.avg_latency_ms = sum(latencies) / len(latencies)
        
        if costs:
            result.total_cost = sum(costs)
        
        return result
    
    def evaluate_single(
        self,
        query: str,
        retrieved_docs: List[Any],
        generated_answer: str,
        ground_truth: 'GroundTruthItem'
    ) -> Dict[str, float]:
        """
        Evaluate a single query.
        
        Args:
            query: Query string
            retrieved_docs: Retrieved documents
            generated_answer: Generated answer
            ground_truth: Ground truth for comparison
            
        Returns:
            Dictionary of metric scores
        """
        scores = {}
        
        # Retrieval metrics
        if self.config.mode in [EvaluationMode.RETRIEVAL_ONLY, EvaluationMode.END_TO_END]:
            ret_score = self.retrieval_metrics.evaluate(
                query=query,
                retrieved_docs=retrieved_docs,
                relevant_docs=ground_truth.relevant_docs,
                config=self.config
            )
            scores.update({
                'precision': ret_score.precision,
                'recall': ret_score.recall,
                'mrr': ret_score.mrr,
                'ndcg': ret_score.ndcg,
            })
        
        # Answer metrics
        if self.config.mode in [EvaluationMode.ANSWER_ONLY, EvaluationMode.END_TO_END]:
            ans_score = self.answer_metrics.evaluate(
                query=query,
                generated_answer=generated_answer,
                reference_answer=ground_truth.reference_answer,
                config=self.config
            )
            scores.update({
                'correctness': ans_score.correctness,
                'relevance': ans_score.relevance,
                'completeness': ans_score.completeness,
                'fluency': ans_score.fluency,
            })
        
        return scores
    
    def _extract_retrieved_docs(self, response: Any) -> List[Any]:
        """Extract retrieved documents from response"""
        if isinstance(response, dict):
            return response.get('chunks', response.get('documents', []))
        elif hasattr(response, 'chunks'):
            return response.chunks
        elif hasattr(response, 'documents'):
            return response.documents
        else:
            return []
    
    def _extract_answer(self, response: Any) -> str:
        """Extract answer from response"""
        if isinstance(response, dict):
            return response.get('answer', response.get('response', ''))
        elif hasattr(response, 'answer'):
            return response.answer
        elif hasattr(response, 'response'):
            return response.response
        elif isinstance(response, str):
            return response
        else:
            return str(response)
    
    def _estimate_cost(self, response: Any) -> float:
        """Estimate cost of query"""
        # Simple estimation based on token counts
        # In production, would use actual cost tracking
        
        if isinstance(response, dict):
            tokens = response.get('total_tokens', 0)
        elif hasattr(response, 'total_tokens'):
            tokens = response.total_tokens
        else:
            tokens = 0
        
        # Rough estimate: $0.002 per 1K tokens
        return (tokens / 1000.0) * 0.002
    
    def compare_systems(
        self,
        system_a: Any,
        system_b: Any,
        dataset: 'GroundTruthDataset',
        system_a_name: str = "System A",
        system_b_name: str = "System B"
    ) -> Dict[str, EvaluationResult]:
        """
        Compare two RAG systems.
        
        Args:
            system_a: First RAG system
            system_b: Second RAG system
            dataset: Evaluation dataset
            system_a_name: Name for first system
            system_b_name: Name for second system
            
        Returns:
            Dictionary with results for each system
        """
        print(f"Evaluating {system_a_name}...")
        result_a = self.evaluate(system_a, dataset, verbose=True)
        
        print(f"\nEvaluating {system_b_name}...")
        result_b = self.evaluate(system_b, dataset, verbose=True)
        
        return {
            system_a_name: result_a,
            system_b_name: result_b
        }
