"""
InsightAgent - Extracts rare high-value signals
Finds the "1 comment that matters in 10,000"
"""

from typing import List, Dict
from ..schemas import (
    InsightDensity,
    InsightExtraction,
    InsightQuality,
)


class InsightAgent:
    """
    Extracts rare high-value insights: deep analysis, first-hand experience,
    technical knowledge, insider-level signals.
    """
    
    def __init__(self, insight_threshold: float = 0.7):
        self.insight_threshold = insight_threshold
    
    def evaluate_insight(
        self,
        comment_id: str,
        comment_text: str,
        expertise_signals: List[str],
        first_hand_signals: List[str],
        technical_depth: float,
        novelty: float,
        actionable: bool = False
    ) -> InsightDensity:
        """
        Evaluate a single comment's insight density.
        
        Args:
            comment_id: Unique identifier
            comment_text: The comment content
            expertise_signals: Detected expertise indicators
            first_hand_signals: First-hand experience markers
            technical_depth: Technical sophistication (0.0 to 1.0)
            novelty: Novelty score (0.0 to 1.0)
            actionable: Whether this provides actionable intelligence
        
        Returns:
            InsightDensity with quality rating
        """
        # Compute density score
        expertise_score = min(1.0, len(expertise_signals) / 5.0)
        first_hand_score = min(1.0, len(first_hand_signals) / 3.0)
        
        density_score = (
            expertise_score * 0.3 +
            first_hand_score * 0.3 +
            technical_depth * 0.2 +
            novelty * 0.2
        )
        
        # Determine quality tier
        if density_score >= 0.85 and (expertise_score > 0.7 or first_hand_score > 0.7):
            quality = InsightQuality.ELITE
        elif density_score >= 0.65:
            quality = InsightQuality.HIGH
        elif density_score >= 0.45:
            quality = InsightQuality.MEDIUM
        else:
            quality = InsightQuality.LOW
        
        # Confidence based on signal strength
        confidence = min(1.0, (expertise_score + first_hand_score + technical_depth) / 2.5)
        
        return InsightDensity(
            comment_id=comment_id,
            density_score=density_score,
            insight_quality=quality,
            expertise_indicators=expertise_signals,
            first_hand_signals=first_hand_signals,
            technical_depth=technical_depth,
            novelty=novelty,
            actionable_intelligence=actionable,
            extraction_confidence=confidence
        )
    
    def extract(
        self,
        comments: List[Dict[str, any]],
        max_insights: int = 100
    ) -> InsightExtraction:
        """
        Extract high-value insights from comment stream.
        
        Args:
            comments: List of dicts with keys: 'id', 'text', 'expertise_signals',
                     'first_hand_signals', 'technical_depth', 'novelty', 'actionable'
            max_insights: Maximum insights to extract
        
        Returns:
            InsightExtraction with elite and high-value insights
        """
        all_insights = []
        
        for comment in comments:
            insight = self.evaluate_insight(
                comment_id=comment.get('id', ''),
                comment_text=comment.get('text', ''),
                expertise_signals=comment.get('expertise_signals', []),
                first_hand_signals=comment.get('first_hand_signals', []),
                technical_depth=comment.get('technical_depth', 0.0),
                novelty=comment.get('novelty', 0.0),
                actionable=comment.get('actionable', False)
            )
            
            # Only keep above threshold
            if insight.density_score >= self.insight_threshold:
                all_insights.append(insight)
        
        # Sort by density score
        all_insights.sort(key=lambda x: x.density_score, reverse=True)
        
        # Limit extraction
        all_insights = all_insights[:max_insights]
        
        # Separate by quality
        elite = [i for i in all_insights if i.insight_quality == InsightQuality.ELITE]
        high_value = [i for i in all_insights if i.insight_quality == InsightQuality.HIGH]
        
        # Compute efficiency
        total_analyzed = len(comments)
        extraction_efficiency = len(all_insights) / total_analyzed if total_analyzed > 0 else 0.0
        
        return InsightExtraction(
            elite_insights=elite,
            high_value_insights=high_value,
            total_comments_analyzed=total_analyzed,
            extraction_efficiency=extraction_efficiency
        )
    
    def find_insider_signals(
        self,
        insights: List[InsightDensity]
    ) -> List[InsightDensity]:
        """
        Find insights with insider-level signals.
        
        Args:
            insights: List of InsightDensity objects
        
        Returns:
            Filtered list with insider indicators
        """
        insider_keywords = [
            'internal', 'inside', 'worked there', 'employee',
            'confidential', 'unreported', 'behind the scenes'
        ]
        
        insiders = []
        for insight in insights:
            # Check if any first-hand signals contain insider keywords
            has_insider = any(
                keyword in ' '.join(insight.first_hand_signals).lower()
                for keyword in insider_keywords
            )
            
            if has_insider:
                insiders.append(insight)
        
        return insiders
