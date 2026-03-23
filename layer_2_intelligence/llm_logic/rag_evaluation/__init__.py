"""
RAG Evaluation Module

Comprehensive evaluation framework for RAG systems:
- Retrieval quality metrics (precision, recall, MRR, NDCG)
- Answer quality evaluation (correctness, relevance, completeness)
- End-to-end system evaluation
- Ground truth comparison
- A/B testing support
- Performance benchmarking
- Automated evaluation pipelines

Components:
- RAGEvaluator: Main orchestrator for evaluation
- RetrievalMetrics: Retrieval quality metrics
- AnswerMetrics: Answer quality metrics
- GroundTruthManager: Manage evaluation datasets
- BenchmarkRunner: Run benchmarks and comparisons
- EvaluationReport: Detailed evaluation reports

Architecture:
    Test Dataset → RAG System → Retrieved Chunks + Generated Answer
          ↓
    Ground Truth Comparison
          ↓
    Retrieval Metrics (Precision, Recall, MRR, NDCG)
          ↓
    Answer Metrics (Correctness, Relevance, Completeness)
          ↓
    Evaluation Report with Scores and Recommendations

Benefits:
- Measure retrieval quality objectively
- Validate answer accuracy
- Compare different configurations
- Track performance over time
- Identify improvement opportunities
"""

from .core import (
    RAGEvaluator,
    EvaluationConfig,
    EvaluationResult,
    EvaluationMode,
    MetricType,
)

from .retrieval_metrics import (
    RetrievalMetrics,
    RetrievalScore,
    PrecisionRecall,
    MRRScore,
    NDCGScore,
    RelevanceJudgment,
)

from .answer_metrics import (
    AnswerMetrics,
    AnswerScore,
    CorrectnessScore,
    RelevanceScore,
    CompletenessScore,
    FluencyScore,
)

from .ground_truth import (
    GroundTruthManager,
    GroundTruthItem,
    QueryAnswerPair,
    RelevanceLabel,
    GroundTruthDataset,
)

from .benchmark import (
    BenchmarkRunner,
    BenchmarkConfig,
    BenchmarkResult,
    ComparisonResult,
    PerformanceProfile,
)

from .report import (
    EvaluationReport,
    ReportFormat,
    MetricSummary,
    RecommendationEngine,
    Recommendation,
)

__all__ = [
    # Core
    'RAGEvaluator',
    'EvaluationConfig',
    'EvaluationResult',
    'EvaluationMode',
    'MetricType',
    
    # Retrieval Metrics
    'RetrievalMetrics',
    'RetrievalScore',
    'PrecisionRecall',
    'MRRScore',
    'NDCGScore',
    'RelevanceJudgment',
    
    # Answer Metrics
    'AnswerMetrics',
    'AnswerScore',
    'CorrectnessScore',
    'RelevanceScore',
    'CompletenessScore',
    'FluencyScore',
    
    # Ground Truth
    'GroundTruthManager',
    'GroundTruthItem',
    'QueryAnswerPair',
    'RelevanceLabel',
    'GroundTruthDataset',
    
    # Benchmark
    'BenchmarkRunner',
    'BenchmarkConfig',
    'BenchmarkResult',
    'ComparisonResult',
    'PerformanceProfile',
    
    # Report
    'EvaluationReport',
    'ReportFormat',
    'MetricSummary',
    'RecommendationEngine',
    'Recommendation',
]
