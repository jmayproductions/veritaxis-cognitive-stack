"""
LegitimacyAgent - Filters useful intelligence from noise
Separates authentic-but-irrelevant from actionable signals.
"""

from typing import List, Dict
from ..schemas import (
    SignalLegitimacy,
    LegitimacyAnalysis,
)


class LegitimacyAgent:
    """
    Evaluates signal legitimacy - filters useful from useless.
    Key insight: Not all authentic comments are useful intelligence.
    """
    
    def __init__(self, legitimacy_threshold: float = 0.5):
        self.legitimacy_threshold = legitimacy_threshold
    
    def evaluate_signal(
        self,
        signal_id: str,
        signal_text: str,
        relevance: float,
        information_density: float,
        novelty: float,
        actionability: float
    ) -> SignalLegitimacy:
        """
        Evaluate a single signal's legitimacy.
        
        Args:
            signal_id: Unique identifier
            signal_text: The actual signal content
            relevance: Relevance to query (0.0 to 1.0)
            information_density: Signal per word ratio
            novelty: How much new information this adds
            actionability: Can this inform decisions?
        
        Returns:
            SignalLegitimacy with scores
        """
        # Compute legitimacy score (weighted average)
        weights = {
            'relevance': 0.35,
            'density': 0.25,
            'novelty': 0.2,
            'actionability': 0.2
        }
        
        legitimacy_score = (
            relevance * weights['relevance'] +
            information_density * weights['density'] +
            novelty * weights['novelty'] +
            actionability * weights['actionability']
        )
        
        # Compute noise level (inverse of density + relevance)
        noise_level = 1.0 - ((information_density + relevance) / 2.0)
        
        # Classify signal
        if legitimacy_score >= 0.7 and actionability > 0.6:
            classification = "insight"
        elif legitimacy_score >= 0.5:
            classification = "useful_signal"
        elif relevance < 0.3:
            classification = "tangent"
        elif noise_level > 0.7:
            classification = "noise"
        else:
            classification = "borderline"
        
        return SignalLegitimacy(
            signal_id=signal_id,
            legitimacy_score=legitimacy_score,
            relevance_to_query=relevance,
            information_density=information_density,
            novelty_score=novelty,
            actionability=actionability,
            noise_level=noise_level,
            classification=classification
        )
    
    def analyze(
        self,
        signals: List[Dict[str, any]]
    ) -> LegitimacyAnalysis:
        """
        Analyze multiple signals and filter for legitimacy.
        
        Args:
            signals: List of dicts with keys: 'id', 'text', 'relevance',
                    'density', 'novelty', 'actionability'
        
        Returns:
            LegitimacyAnalysis with filtered signals
        """
        legitimate = []
        noise = []
        
        for sig in signals:
            sig_legitimacy = self.evaluate_signal(
                signal_id=sig.get('id', ''),
                signal_text=sig.get('text', ''),
                relevance=sig.get('relevance', 0.0),
                information_density=sig.get('density', 0.0),
                novelty=sig.get('novelty', 0.0),
                actionability=sig.get('actionability', 0.0)
            )
            
            if sig_legitimacy.legitimacy_score >= self.legitimacy_threshold:
                legitimate.append(sig_legitimacy)
            else:
                noise.append(sig_legitimacy)
        
        # Compute overall signal quality
        if signals:
            avg_legitimacy = sum(s.legitimacy_score for s in legitimate + noise) / len(signals)
        else:
            avg_legitimacy = 0.0
        
        # Build filtering summary
        filtering_summary = {
            'total': len(signals),
            'legitimate': len(legitimate),
            'noise': len(noise),
            'insight': sum(1 for s in legitimate if s.classification == 'insight'),
            'tangent': sum(1 for s in noise if s.classification == 'tangent'),
            'borderline': sum(1 for s in legitimate + noise if s.classification == 'borderline')
        }
        
        return LegitimacyAnalysis(
            total_signals=len(signals),
            legitimate_signals=legitimate,
            noise_signals=noise,
            overall_signal_quality=avg_legitimacy,
            filtering_summary=filtering_summary
        )
