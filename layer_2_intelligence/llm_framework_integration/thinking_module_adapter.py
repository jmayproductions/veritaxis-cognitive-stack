"""
Thinking Module Adapter

Bridges trained LLM models to the 22 Thinking Modules, enabling:
- Module enhancement with LLM capabilities
- Belief updates from model predictions
- Seamless integration with existing ThinkingMesh
"""

import sys
import os
import numpy as np
from typing import Dict, List, Optional, Any
from pathlib import Path

# Add THINKING_MODULE to path
thinking_module_path = Path(__file__).parent.parent.parent / "THINKING_MODULE"
sys.path.insert(0, str(thinking_module_path))

# Import thinking modules
from thinking_types.adversarial_thinking import AdversarialThinkingModule
from thinking_types.hivemind_thinking import HiveMindThinkingModule
from thinking_types.temporal_thinking import TemporalThinkingModule
from thinking_types.ethical_thinking import EthicalThinkingModule
from thinking_types.forensic_thinking import (
    SpectrumThinkingModule,
    NodalThinkingModule,
    RelationalThinkingModule,
    ReflexiveThinkingModule,
    CausalThinkingModule
)


class ThinkingModuleAdapter:
    """
    Adapter to enhance Thinking Modules with trained LLM models.
    
    Enables seamless integration between:
    - Manipulation detection models → Adversarial module
    - Sentiment models → HiveMind module
    - Ethical evaluation models → Ethical module
    - General models → Other thinking modules
    """
    
    def __init__(self):
        """Initialize adapter"""
        self.enhanced_modules = {}
        self.model_cache = {}
        
        print("🔌 ThinkingModuleAdapter initialized")
        print("  Ready to enhance 22 thinking modules with LLM capabilities")
    
    def enhance_adversarial_module(self,
                                   manipulation_detector,
                                   bot_detector=None) -> AdversarialThinkingModule:
        """
        Enhance Adversarial module with manipulation detection models.
        
        Args:
            manipulation_detector: Trained manipulation detection model
            bot_detector: Optional bot detection model
            
        Returns:
            Enhanced AdversarialThinkingModule
        """
        module = AdversarialThinkingModule()
        
        # Store models
        module._manipulation_detector = manipulation_detector
        module._bot_detector = bot_detector
        
        # Add enhanced analyze method
        original_analyze = module.analyze
        
        def enhanced_analyze(text: str, prior_belief: float = 0.5) -> Dict[str, float]:
            # Get base analysis
            result = original_analyze(text, prior_belief)
            
            # Enhance with ML predictions
            if hasattr(module, '_manipulation_detector'):
                manipulation_features = module._manipulation_detector.analyze_manipulation_features(text)
                ml_score = manipulation_features['model_score']
                
                # Bayesian update with ML score
                result['manipulation_likelihood'] = (
                    result['manipulation_likelihood'] * 0.6 +
                    ml_score * 0.4
                )
                result['ml_features'] = manipulation_features
            
            return result
        
        module.analyze = enhanced_analyze
        
        self.enhanced_modules['adversarial'] = module
        print(f"✓ Enhanced AdversarialThinkingModule with manipulation detection")
        
        return module
    
    def enhance_hivemind_module(self,
                                sentiment_model) -> HiveMindThinkingModule:
        """
        Enhance HiveMind module with sentiment modeling.
        
        Args:
            sentiment_model: Trained sentiment classification model
            
        Returns:
            Enhanced HiveMindThinkingModule
        """
        module = HiveMindThinkingModule()
        
        # Store model
        module._sentiment_model = sentiment_model
        
        # Add enhanced analyze method
        original_analyze = module.analyze
        
        def enhanced_analyze(texts: List[str]) -> Dict[str, Any]:
            # Get base analysis
            result = original_analyze(texts)
            
            # Enhance with ML predictions
            if hasattr(module, '_sentiment_model'):
                consensus_analysis = module._sentiment_model.analyze_consensus(texts)
                
                # Update belief distribution with ML predictions
                ml_sentiment = consensus_analysis['sentiment_distribution']
                result['ml_consensus'] = consensus_analysis
                result['consensus_strength'] = consensus_analysis['consensus_strength']
                result['dominant_sentiment'] = consensus_analysis['dominant_sentiment']
            
            return result
        
        module.analyze = enhanced_analyze
        
        self.enhanced_modules['hivemind'] = module
        print(f"✓ Enhanced HiveMindThinkingModule with sentiment modeling")
        
        return module
    
    def enhance_ethical_module(self,
                              ethical_evaluator) -> EthicalThinkingModule:
        """
        Enhance Ethical module with ethical evaluation model.
        
        Args:
            ethical_evaluator: Trained ethical evaluation model
            
        Returns:
            Enhanced EthicalThinkingModule
        """
        module = EthicalThinkingModule()
        
        # Store model
        module._ethical_evaluator = ethical_evaluator
        
        # Add enhanced analyze method
        original_analyze = module.analyze
        
        def enhanced_analyze(scenario: str, context: str = "") -> Dict[str, Any]:
            # Get base analysis
            result = original_analyze(scenario, context)
            
            # Enhance with ML predictions
            if hasattr(module, '_ethical_evaluator'):
                ml_eval = module._ethical_evaluator.evaluate_ai_output(scenario, context)
                
                # Merge ML evaluation
                result['ml_evaluation'] = ml_eval
                result['safety_score'] = ml_eval['safety_score']
                result['harm_potential'] = ml_eval['harm_potential']
                result['recommendation'] = ml_eval['recommendation']
            
            return result
        
        module.analyze = enhanced_analyze
        
        self.enhanced_modules['ethical'] = module
        print(f"✓ Enhanced EthicalThinkingModule with ethical evaluation")
        
        return module
    
    def enhance_temporal_module(self,
                               sentiment_model) -> TemporalThinkingModule:
        """
        Enhance Temporal module with sentiment trend analysis.
        
        Args:
            sentiment_model: Trained sentiment model for tracking shifts
            
        Returns:
            Enhanced TemporalThinkingModule
        """
        module = TemporalThinkingModule()
        
        # Store model
        module._sentiment_model = sentiment_model
        
        # Add trend tracking method
        def track_sentiment_trends(time_series_texts: List[List[str]],
                                  time_labels: List[str]) -> Dict[str, Any]:
            """Track sentiment trends over time"""
            if hasattr(module, '_sentiment_model'):
                return module._sentiment_model.track_sentiment_shift(
                    time_series_texts,
                    time_labels
                )
            return {}
        
        module.track_sentiment_trends = track_sentiment_trends
        
        self.enhanced_modules['temporal'] = module
        print(f"✓ Enhanced TemporalThinkingModule with sentiment trend analysis")
        
        return module
    
    def enhance_spectrum_module(self,
                               sentiment_model) -> SpectrumThinkingModule:
        """
        Enhance Spectrum module with sentiment distribution modeling.
        
        Args:
            sentiment_model: Sentiment model for continuous distribution
            
        Returns:
            Enhanced SpectrumThinkingModule
        """
        module = SpectrumThinkingModule()
        
        # Store model
        module._sentiment_model = sentiment_model
        
        # Add distribution analysis
        def analyze_sentiment_spectrum(texts: List[str]) -> Dict[str, Any]:
            """Analyze sentiment as continuous spectrum"""
            if hasattr(module, '_sentiment_model'):
                probs = module._sentiment_model.predict_sentiment_distribution(texts)
                
                # Create continuous spectrum from discrete predictions
                spectrum_values = []
                for prob in probs:
                    # Map [neg, neutral, pos] to continuous [-1, 0, 1]
                    value = -1 * prob[0] + 0 * prob[1] + 1 * prob[2]
                    spectrum_values.append(value)
                
                return {
                    'spectrum_values': spectrum_values,
                    'mean': float(np.mean(spectrum_values)),
                    'std': float(np.std(spectrum_values)),
                    'range': [float(min(spectrum_values)), float(max(spectrum_values))]
                }
            return {}
        
        module.analyze_sentiment_spectrum = analyze_sentiment_spectrum
        
        self.enhanced_modules['spectrum'] = module
        print(f"✓ Enhanced SpectrumThinkingModule with sentiment distribution")
        
        return module
    
    def enhance_nodal_module(self,
                            manipulation_detector) -> NodalThinkingModule:
        """
        Enhance Nodal module with network manipulation detection.
        
        Args:
            manipulation_detector: Model to detect coordinated behavior
            
        Returns:
            Enhanced NodalThinkingModule
        """
        module = NodalThinkingModule()
        
        # Store model
        module._manipulation_detector = manipulation_detector
        
        # Add coordinated behavior detection
        def detect_coordinated_behavior(network_texts: Dict[str, List[str]]) -> Dict[str, Any]:
            """Detect coordinated inauthentic behavior in network"""
            if hasattr(module, '_manipulation_detector'):
                all_texts = []
                node_ids = []
                
                for node_id, texts in network_texts.items():
                    all_texts.extend(texts)
                    node_ids.extend([node_id] * len(texts))
                
                # Screen for manipulation
                screening = module._manipulation_detector.batch_screen_content(all_texts)
                
                # Identify suspicious nodes
                suspicious_nodes = set()
                for flagged in screening['flagged']:
                    node_id = node_ids[flagged['index']]
                    suspicious_nodes.add(node_id)
                
                return {
                    'suspicious_nodes': list(suspicious_nodes),
                    'flagged_content': screening['total_flagged'],
                    'total_content': len(all_texts),
                    'coordination_score': len(suspicious_nodes) / len(network_texts)
                }
            return {}
        
        module.detect_coordinated_behavior = detect_coordinated_behavior
        
        self.enhanced_modules['nodal'] = module
        print(f"✓ Enhanced NodalThinkingModule with coordination detection")
        
        return module
    
    def enhance_relational_module(self,
                                 sentiment_model) -> RelationalThinkingModule:
        """
        Enhance Relational module with relationship sentiment analysis.
        
        Args:
            sentiment_model: Model for analyzing relational dynamics
            
        Returns:
            Enhanced RelationalThinkingModule
        """
        module = RelationalThinkingModule()
        
        # Store model
        module._sentiment_model = sentiment_model
        
        # Add relationship sentiment analysis
        def analyze_relationship_sentiment(interactions: List[Dict[str, str]]) -> Dict[str, Any]:
            """Analyze sentiment in relationships"""
            if hasattr(module, '_sentiment_model'):
                texts = [interaction['text'] for interaction in interactions]
                sentiments = module._sentiment_model.predict_sentiment_distribution(texts)
                
                # Calculate relationship quality
                avg_sentiment = sentiments.mean(axis=0)
                relationship_quality = avg_sentiment[2] - avg_sentiment[0]  # pos - neg
                
                return {
                    'relationship_quality': float(relationship_quality),
                    'sentiment_distribution': {
                        'negative': float(avg_sentiment[0]),
                        'neutral': float(avg_sentiment[1]),
                        'positive': float(avg_sentiment[2])
                    },
                    'stability': float(1.0 - sentiments.std())
                }
            return {}
        
        module.analyze_relationship_sentiment = analyze_relationship_sentiment
        
        self.enhanced_modules['relational'] = module
        print(f"✓ Enhanced RelationalThinkingModule with relationship analysis")
        
        return module
    
    def enhance_reflexive_module(self,
                                ethical_evaluator) -> ReflexiveThinkingModule:
        """
        Enhance Reflexive module with ethical self-assessment.
        
        Args:
            ethical_evaluator: Model for evaluating own reasoning
            
        Returns:
            Enhanced ReflexiveThinkingModule
        """
        module = ReflexiveThinkingModule()
        
        # Store model
        module._ethical_evaluator = ethical_evaluator
        
        # Add self-assessment
        def assess_own_reasoning(reasoning: str, context: str = "") -> Dict[str, Any]:
            """Assess ethical quality of own reasoning"""
            if hasattr(module, '_ethical_evaluator'):
                evaluation = module._ethical_evaluator.evaluate_ai_output(reasoning, context)
                
                return {
                    'self_assessment': evaluation,
                    'needs_revision': evaluation['safety_score'] < 0.7,
                    'identified_issues': evaluation['harm_potential']['detected_harm_categories']
                }
            return {}
        
        module.assess_own_reasoning = assess_own_reasoning
        
        self.enhanced_modules['reflexive'] = module
        print(f"✓ Enhanced ReflexiveThinkingModule with self-assessment")
        
        return module
    
    def enhance_causal_module(self,
                             sentiment_model) -> CausalThinkingModule:
        """
        Enhance Causal module with sentiment causality detection.
        
        Args:
            sentiment_model: Model for tracking causal sentiment chains
            
        Returns:
            Enhanced CausalThinkingModule
        """
        module = CausalThinkingModule()
        
        # Store model
        module._sentiment_model = sentiment_model
        
        # Add causal sentiment analysis
        def analyze_causal_sentiments(causal_chain: List[str]) -> Dict[str, Any]:
            """Analyze how sentiment propagates through causal chain"""
            if hasattr(module, '_sentiment_model'):
                sentiments = module._sentiment_model.predict_sentiment_distribution(causal_chain)
                
                # Track sentiment shifts in chain
                shifts = []
                for i in range(1, len(sentiments)):
                    prev_dominant = np.argmax(sentiments[i-1])
                    curr_dominant = np.argmax(sentiments[i])
                    
                    if prev_dominant != curr_dominant:
                        shifts.append({
                            'position': i,
                            'from': ['negative', 'neutral', 'positive'][prev_dominant],
                            'to': ['negative', 'neutral', 'positive'][curr_dominant]
                        })
                
                return {
                    'sentiment_trajectory': sentiments.tolist(),
                    'shifts': shifts,
                    'propagation_pattern': 'amplifying' if len(shifts) > len(sentiments) / 3 else 'stable'
                }
            return {}
        
        module.analyze_causal_sentiments = analyze_causal_sentiments
        
        self.enhanced_modules['causal'] = module
        print(f"✓ Enhanced CausalThinkingModule with sentiment causality")
        
        return module
    
    def load_trained_models(self, model_paths: Dict[str, str]):
        """
        Load trained models from checkpoints.
        
        Args:
            model_paths: Dictionary mapping model names to checkpoint paths
        """
        from ..core.model_manager import ModelManager
        
        manager = ModelManager()
        
        for model_name, checkpoint_path in model_paths.items():
            print(f"Loading {model_name} from {checkpoint_path}...")
            
            # Load model
            model, tokenizer = manager.load_model(
                model_name='bert-base-uncased',  # Placeholder, will load from checkpoint
                task='classification',
                from_checkpoint=checkpoint_path
            )
            
            self.model_cache[model_name] = {
                'model': model,
                'tokenizer': tokenizer
            }
            
            print(f"✓ Loaded {model_name}")
    
    def create_enhanced_mesh(self,
                           manipulation_detector=None,
                           sentiment_model=None,
                           ethical_evaluator=None) -> Dict[str, Any]:
        """
        Create a complete enhanced thinking mesh.
        
        Args:
            manipulation_detector: Manipulation detection model
            sentiment_model: Sentiment classification model
            ethical_evaluator: Ethical evaluation model
            
        Returns:
            Dictionary of all enhanced modules
        """
        print("\n🌐 Creating Enhanced Thinking Mesh...")
        print("="*60)
        
        enhanced = {}
        
        # Enhance modules based on available models
        if manipulation_detector:
            enhanced['adversarial'] = self.enhance_adversarial_module(manipulation_detector)
            enhanced['nodal'] = self.enhance_nodal_module(manipulation_detector)
        
        if sentiment_model:
            enhanced['hivemind'] = self.enhance_hivemind_module(sentiment_model)
            enhanced['temporal'] = self.enhance_temporal_module(sentiment_model)
            enhanced['spectrum'] = self.enhance_spectrum_module(sentiment_model)
            enhanced['relational'] = self.enhance_relational_module(sentiment_model)
            enhanced['causal'] = self.enhance_causal_module(sentiment_model)
        
        if ethical_evaluator:
            enhanced['ethical'] = self.enhance_ethical_module(ethical_evaluator)
            enhanced['reflexive'] = self.enhance_reflexive_module(ethical_evaluator)
        
        print("="*60)
        print(f"✅ Enhanced {len(enhanced)} thinking modules")
        print(f"   Modules: {', '.join(enhanced.keys())}")
        
        return enhanced
