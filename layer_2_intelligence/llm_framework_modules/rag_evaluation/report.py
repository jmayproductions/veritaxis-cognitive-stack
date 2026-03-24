"""
Evaluation Reporting

Generate evaluation reports in multiple formats with recommendations.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from enum import Enum
import json


class ReportFormat(Enum):
    """Report output formats"""
    JSON = "json"
    HTML = "html"
    MARKDOWN = "markdown"
    TEXT = "text"


@dataclass
class MetricSummary:
    """
    Summary of a single metric.
    
    Includes value, interpretation, and comparison to baseline.
    """
    name: str
    value: float
    unit: str = ""  # e.g., "%", "ms", "$"
    
    # Interpretation
    status: str = "unknown"  # "excellent", "good", "fair", "poor"
    interpretation: str = ""
    
    # Comparison
    baseline_value: Optional[float] = None
    improvement: Optional[float] = None  # % change from baseline


@dataclass
class Recommendation:
    """
    Actionable recommendation for improvement.
    
    Based on metric analysis.
    """
    priority: str  # "high", "medium", "low"
    category: str  # "retrieval", "answer", "performance", "cost"
    title: str
    description: str
    impact: str  # Expected impact
    effort: str  # Implementation effort
    
    def __str__(self) -> str:
        return f"[{self.priority.upper()}] {self.title}"


class RecommendationEngine:
    """
    Generate recommendations based on evaluation results.
    
    Analyzes metrics and suggests improvements.
    
    Example:
        engine = RecommendationEngine()
        
        recommendations = engine.generate(
            result=evaluation_result,
            thresholds={
                'min_precision': 0.7,
                'min_recall': 0.6,
                'max_latency': 1000  # ms
            }
        )
        
        for rec in recommendations:
            print(f"{rec.priority}: {rec.title}")
            print(f"  Impact: {rec.impact}")
            print(f"  Effort: {rec.effort}")
    """
    
    def __init__(self):
        """Initialize recommendation engine"""
        pass
    
    def generate(
        self,
        result: Any,
        thresholds: Optional[Dict[str, float]] = None
    ) -> List[Recommendation]:
        """
        Generate recommendations from evaluation result.
        
        Args:
            result: Evaluation result
            thresholds: Performance thresholds
            
        Returns:
            List of recommendations
        """
        recommendations = []
        thresholds = thresholds or {}
        
        # Check retrieval metrics
        if hasattr(result, 'retrieval_metrics'):
            recommendations.extend(
                self._check_retrieval(result.retrieval_metrics, thresholds)
            )
        
        # Check answer metrics
        if hasattr(result, 'answer_metrics'):
            recommendations.extend(
                self._check_answer(result.answer_metrics, thresholds)
            )
        
        # Check performance
        if hasattr(result, 'performance_metrics'):
            recommendations.extend(
                self._check_performance(result.performance_metrics, thresholds)
            )
        
        # Sort by priority
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        recommendations.sort(key=lambda r: priority_order.get(r.priority, 3))
        
        return recommendations
    
    def _check_retrieval(
        self,
        metrics: Any,
        thresholds: Dict[str, float]
    ) -> List[Recommendation]:
        """Check retrieval metrics"""
        recommendations = []
        
        # Low precision
        min_precision = thresholds.get('min_precision', 0.7)
        if metrics.precision < min_precision:
            recommendations.append(Recommendation(
                priority="high",
                category="retrieval",
                title="Improve retrieval precision",
                description=f"Precision is {metrics.precision:.1%}, below threshold of {min_precision:.1%}. "
                           f"System is returning too many irrelevant documents.",
                impact="Better precision reduces noise and improves answer quality",
                effort="Medium - consider tuning similarity threshold or improving embeddings"
            ))
        
        # Low recall
        min_recall = thresholds.get('min_recall', 0.6)
        if metrics.recall < min_recall:
            recommendations.append(Recommendation(
                priority="high",
                category="retrieval",
                title="Improve retrieval recall",
                description=f"Recall is {metrics.recall:.1%}, below threshold of {min_recall:.1%}. "
                           f"System is missing relevant documents.",
                impact="Better recall ensures all relevant information is retrieved",
                effort="Medium - consider retrieving more documents or using hybrid search"
            ))
        
        # Low MRR
        min_mrr = thresholds.get('min_mrr', 0.5)
        if metrics.mrr < min_mrr:
            recommendations.append(Recommendation(
                priority="medium",
                category="retrieval",
                title="Improve ranking quality",
                description=f"MRR is {metrics.mrr:.3f}, below threshold of {min_mrr:.3f}. "
                           f"Relevant documents are not ranked highly enough.",
                impact="Better ranking puts most relevant documents first",
                effort="Medium - implement re-ranking or improve similarity scoring"
            ))
        
        return recommendations
    
    def _check_answer(
        self,
        metrics: Any,
        thresholds: Dict[str, float]
    ) -> List[Recommendation]:
        """Check answer metrics"""
        recommendations = []
        
        # Low correctness
        min_correctness = thresholds.get('min_correctness', 0.8)
        if metrics.correctness < min_correctness:
            recommendations.append(Recommendation(
                priority="high",
                category="answer",
                title="Improve answer correctness",
                description=f"Correctness is {metrics.correctness:.1%}, below threshold of {min_correctness:.1%}. "
                           f"Answers contain factual errors or hallucinations.",
                impact="Critical for user trust and system reliability",
                effort="High - improve prompt engineering, add fact checking, or upgrade LLM"
            ))
        
        # Low relevance
        min_relevance = thresholds.get('min_relevance', 0.7)
        if metrics.relevance < min_relevance:
            recommendations.append(Recommendation(
                priority="medium",
                category="answer",
                title="Improve answer relevance",
                description=f"Relevance is {metrics.relevance:.1%}, below threshold of {min_relevance:.1%}. "
                           f"Answers are not addressing the query well.",
                impact="More relevant answers improve user satisfaction",
                effort="Medium - improve query understanding or answer synthesis"
            ))
        
        # Low completeness
        min_completeness = thresholds.get('min_completeness', 0.7)
        if metrics.completeness < min_completeness:
            recommendations.append(Recommendation(
                priority="medium",
                category="answer",
                title="Improve answer completeness",
                description=f"Completeness is {metrics.completeness:.1%}, below threshold of {min_completeness:.1%}. "
                           f"Answers are missing important information.",
                impact="Complete answers provide better user experience",
                effort="Low - adjust max response length or improve source fusion"
            ))
        
        return recommendations
    
    def _check_performance(
        self,
        metrics: Any,
        thresholds: Dict[str, float]
    ) -> List[Recommendation]:
        """Check performance metrics"""
        recommendations = []
        
        # High latency
        max_latency = thresholds.get('max_latency', 2000)  # ms
        if metrics.latency_ms > max_latency:
            recommendations.append(Recommendation(
                priority="high",
                category="performance",
                title="Reduce query latency",
                description=f"Latency is {metrics.latency_ms:.0f}ms, above threshold of {max_latency:.0f}ms. "
                           f"Queries are taking too long.",
                impact="Lower latency improves user experience",
                effort="Medium - add caching, optimize retrieval, or use faster embeddings"
            ))
        
        # High cost
        max_cost = thresholds.get('max_cost_per_query', 0.10)  # $
        if hasattr(metrics, 'cost') and metrics.cost > max_cost:
            recommendations.append(Recommendation(
                priority="medium",
                category="cost",
                title="Reduce query cost",
                description=f"Cost per query is ${metrics.cost:.4f}, above threshold of ${max_cost:.4f}. "
                           f"System is expensive to run.",
                impact="Lower costs improve ROI",
                effort="Low - implement semantic caching or use smaller LLM"
            ))
        
        return recommendations


@dataclass
class EvaluationReport:
    """
    Complete evaluation report.
    
    Includes:
    - Metric summaries
    - Visualizations
    - Recommendations
    - Exportable in multiple formats
    """
    title: str
    timestamp: str
    
    # Metrics
    metric_summaries: List[MetricSummary] = field(default_factory=list)
    
    # Recommendations
    recommendations: List[Recommendation] = field(default_factory=list)
    
    # Raw data
    raw_results: Optional[Any] = None
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_json(self) -> str:
        """Export as JSON"""
        data = {
            'title': self.title,
            'timestamp': self.timestamp,
            'metrics': [
                {
                    'name': m.name,
                    'value': m.value,
                    'unit': m.unit,
                    'status': m.status,
                    'interpretation': m.interpretation
                }
                for m in self.metric_summaries
            ],
            'recommendations': [
                {
                    'priority': r.priority,
                    'category': r.category,
                    'title': r.title,
                    'description': r.description,
                    'impact': r.impact,
                    'effort': r.effort
                }
                for r in self.recommendations
            ],
            'metadata': self.metadata
        }
        return json.dumps(data, indent=2)
    
    def to_markdown(self) -> str:
        """Export as Markdown"""
        lines = [
            f"# {self.title}",
            "",
            f"**Generated:** {self.timestamp}",
            "",
            "## Metrics",
            ""
        ]
        
        # Metrics table
        lines.append("| Metric | Value | Status |")
        lines.append("|--------|-------|--------|")
        for m in self.metric_summaries:
            value_str = f"{m.value:.1%}" if m.unit == "%" else f"{m.value:.2f}{m.unit}"
            lines.append(f"| {m.name} | {value_str} | {m.status} |")
        
        # Recommendations
        if self.recommendations:
            lines.extend([
                "",
                "## Recommendations",
                ""
            ])
            
            for rec in self.recommendations:
                lines.extend([
                    f"### {rec.title}",
                    "",
                    f"**Priority:** {rec.priority.upper()}",
                    f"**Category:** {rec.category}",
                    "",
                    rec.description,
                    "",
                    f"- **Impact:** {rec.impact}",
                    f"- **Effort:** {rec.effort}",
                    ""
                ])
        
        return "\n".join(lines)
    
    def to_html(self) -> str:
        """Export as HTML"""
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>{self.title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        h1 {{ color: #333; }}
        table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
        th {{ background-color: #4CAF50; color: white; }}
        .excellent {{ color: green; }}
        .good {{ color: blue; }}
        .fair {{ color: orange; }}
        .poor {{ color: red; }}
        .recommendation {{ margin: 20px 0; padding: 15px; border-left: 4px solid #4CAF50; background: #f9f9f9; }}
        .high {{ border-left-color: red; }}
        .medium {{ border-left-color: orange; }}
        .low {{ border-left-color: blue; }}
    </style>
</head>
<body>
    <h1>{self.title}</h1>
    <p><strong>Generated:</strong> {self.timestamp}</p>
    
    <h2>Metrics</h2>
    <table>
        <tr>
            <th>Metric</th>
            <th>Value</th>
            <th>Status</th>
        </tr>
"""
        
        for m in self.metric_summaries:
            value_str = f"{m.value:.1%}" if m.unit == "%" else f"{m.value:.2f}{m.unit}"
            html += f"""
        <tr>
            <td>{m.name}</td>
            <td>{value_str}</td>
            <td class="{m.status}">{m.status}</td>
        </tr>
"""
        
        html += """
    </table>
"""
        
        if self.recommendations:
            html += """
    <h2>Recommendations</h2>
"""
            for rec in self.recommendations:
                html += f"""
    <div class="recommendation {rec.priority}">
        <h3>{rec.title}</h3>
        <p><strong>Priority:</strong> {rec.priority.upper()} | <strong>Category:</strong> {rec.category}</p>
        <p>{rec.description}</p>
        <ul>
            <li><strong>Impact:</strong> {rec.impact}</li>
            <li><strong>Effort:</strong> {rec.effort}</li>
        </ul>
    </div>
"""
        
        html += """
</body>
</html>
"""
        return html
    
    def to_text(self) -> str:
        """Export as plain text"""
        lines = [
            "=" * 80,
            self.title.center(80),
            "=" * 80,
            "",
            f"Generated: {self.timestamp}",
            "",
            "METRICS",
            "-" * 80
        ]
        
        for m in self.metric_summaries:
            value_str = f"{m.value:.1%}" if m.unit == "%" else f"{m.value:.2f}{m.unit}"
            lines.append(f"{m.name:30} {value_str:>15} [{m.status}]")
        
        if self.recommendations:
            lines.extend([
                "",
                "RECOMMENDATIONS",
                "-" * 80
            ])
            
            for i, rec in enumerate(self.recommendations, 1):
                lines.extend([
                    "",
                    f"{i}. {rec.title}",
                    f"   Priority: {rec.priority.upper()} | Category: {rec.category}",
                    f"   {rec.description}",
                    f"   Impact: {rec.impact}",
                    f"   Effort: {rec.effort}"
                ])
        
        lines.extend(["", "=" * 80])
        return "\n".join(lines)
    
    def save(self, filepath: str, format: ReportFormat = ReportFormat.MARKDOWN):
        """
        Save report to file.
        
        Args:
            filepath: Output file path
            format: Report format
        """
        if format == ReportFormat.JSON:
            content = self.to_json()
        elif format == ReportFormat.HTML:
            content = self.to_html()
        elif format == ReportFormat.MARKDOWN:
            content = self.to_markdown()
        else:
            content = self.to_text()
        
        from pathlib import Path
        Path(filepath).write_text(content)
