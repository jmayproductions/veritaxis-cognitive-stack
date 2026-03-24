"""
Sentiment Analyzer Module for Veritaxis Chain Mesh
From Chapter 9: Natural Language Processing (NLP) with Python

Provides sentiment analysis capabilities using VADER (rule-based) and 
ML-based classifiers for tone detection and response filtering in LLM operations.
"""

import json
from typing import Dict, List, Any, Optional
from ..base_module import BaseModule

try:
    from nltk.sentiment.vader import SentimentIntensityAnalyzer
    import nltk
    # Download required NLTK data if not present
    try:
        nltk.data.find('vader_lexicon')
    except LookupError:
        nltk.download('vader_lexicon')
except ImportError:
    SentimentIntensityAnalyzer = None

try:
    from sklearn.naive_bayes import MultinomialNB
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score, classification_report
    import numpy as np
except ImportError:
    MultinomialNB = None
    TfidfVectorizer = None


class SentimentAnalyzerModule(BaseModule):
    """
    Sentiment analysis module for text tone detection in Veritaxis chain mesh.
    
    Capabilities:
    - VADER rule-based sentiment analysis
    - ML-based sentiment classification with Naive Bayes
    - Polarity scoring for response filtering
    - Batch sentiment processing
    - Model training for custom domains
    """
    
    def __init__(self):
        super().__init__()
        self.name = "SentimentAnalyzerModule"
        self.version = "1.0.0"
        self.description = "VADER and ML-based sentiment analysis for tone detection"
        self.vader_analyzer = None
        self.ml_model = None
        self.ml_vectorizer = None
        self._initialize_vader()
        
    def _initialize_vader(self):
        """Initialize VADER sentiment analyzer if available."""
        if SentimentIntensityAnalyzer is not None:
            try:
                self.vader_analyzer = SentimentIntensityAnalyzer()
            except Exception:
                self.vader_analyzer = None
                
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute sentiment analysis on input text.
        
        Args:
            text (str): Input text to analyze
            method (str): 'vader', 'ml', or 'both' (default: 'vader')
            
        Returns:
            Dict containing sentiment analysis results
        """
        try:
            text = kwargs.get('text', '')
            method = kwargs.get('method', 'vader')
            
            if not text:
                return {
                    'success': False,
                    'error': 'No text provided for sentiment analysis',
                    'module': self.name
                }
            
            result = {
                'success': True,
                'module': self.name,
                'input_text': text,
                'method': method
            }
            
            # VADER analysis
            if method in ['vader', 'both'] and self.vader_analyzer:
                vader_scores = self.vader_analyzer.polarity_scores(text)
                result['vader_analysis'] = {
                    'compound': vader_scores['compound'],
                    'positive': vader_scores['pos'],
                    'neutral': vader_scores['neu'],
                    'negative': vader_scores['neg'],
                    'classification': self._classify_vader_sentiment(vader_scores['compound'])
                }
            
            # ML analysis (if model is trained)
            if method in ['ml', 'both'] and self.ml_model and self.ml_vectorizer:
                ml_result = self._predict_ml_sentiment(text)
                result['ml_analysis'] = ml_result
            
            # Combined analysis
            if method == 'both' and 'vader_analysis' in result:
                result['combined_analysis'] = self._combine_sentiment_results(result)
            
            # LLM usage metrics
            if 'vader_analysis' in result:
                result['llm_metrics'] = {
                    'tone_classification': result['vader_analysis']['classification'],
                    'confidence_score': abs(result['vader_analysis']['compound']),
                    'response_filter_action': self._get_filter_action(result['vader_analysis']['compound']),
                    'polarity_magnitude': abs(result['vader_analysis']['compound'])
                }
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Sentiment analysis failed: {str(e)}',
                'module': self.name
            }
    
    def _classify_vader_sentiment(self, compound_score: float) -> str:
        """Classify VADER compound score into sentiment categories."""
        if compound_score >= 0.05:
            return 'positive'
        elif compound_score <= -0.05:
            return 'negative'
        else:
            return 'neutral'
    
    def _get_filter_action(self, compound_score: float) -> str:
        """Determine response filter action based on sentiment."""
        if compound_score <= -0.7:
            return 'block_very_negative'
        elif compound_score <= -0.3:
            return 'flag_negative'
        elif compound_score >= 0.7:
            return 'promote_very_positive'
        elif compound_score >= 0.3:
            return 'flag_positive'
        else:
            return 'allow_neutral'
    
    def train_ml_model(self, texts: List[str], labels: List[int], **kwargs) -> Dict[str, Any]:
        """
        Train ML-based sentiment classifier.
        
        Args:
            texts: List of training texts
            labels: List of sentiment labels (0=negative, 1=positive)
            test_size: Test split size (default: 0.2)
            
        Returns:
            Dict with training results and model performance
        """
        try:
            if MultinomialNB is None or TfidfVectorizer is None:
                return {
                    'success': False,
                    'error': 'Scikit-learn not available for ML training',
                    'module': self.name
                }
            
            test_size = kwargs.get('test_size', 0.2)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                texts, labels, test_size=test_size, random_state=42
            )
            
            # Vectorize texts
            self.ml_vectorizer = TfidfVectorizer(max_features=5000, stop_words='english')
            X_train_vec = self.ml_vectorizer.fit_transform(X_train)
            X_test_vec = self.ml_vectorizer.transform(X_test)
            
            # Train model
            self.ml_model = MultinomialNB()
            self.ml_model.fit(X_train_vec, y_train)
            
            # Evaluate
            y_pred = self.ml_model.predict(X_test_vec)
            accuracy = accuracy_score(y_test, y_pred)
            
            return {
                'success': True,
                'module': self.name,
                'training_metrics': {
                    'total_samples': len(texts),
                    'training_samples': len(X_train),
                    'test_samples': len(X_test),
                    'accuracy': accuracy,
                    'feature_count': self.ml_vectorizer.get_feature_names_out().shape[0] if hasattr(self.ml_vectorizer, 'get_feature_names_out') else len(self.ml_vectorizer.vocabulary_)
                },
                'model_ready': True
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'ML model training failed: {str(e)}',
                'module': self.name
            }
    
    def _predict_ml_sentiment(self, text: str) -> Dict[str, Any]:
        """Predict sentiment using trained ML model."""
        try:
            text_vec = self.ml_vectorizer.transform([text])
            prediction = self.ml_model.predict(text_vec)[0]
            probabilities = self.ml_model.predict_proba(text_vec)[0]
            
            return {
                'prediction': int(prediction),
                'classification': 'positive' if prediction == 1 else 'negative',
                'confidence': float(max(probabilities)),
                'probabilities': {
                    'negative': float(probabilities[0]),
                    'positive': float(probabilities[1])
                }
            }
            
        except Exception as e:
            return {
                'error': f'ML prediction failed: {str(e)}'
            }
    
    def _combine_sentiment_results(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Combine VADER and ML results for enhanced analysis."""
        vader = result.get('vader_analysis', {})
        ml = result.get('ml_analysis', {})
        
        combined = {
            'consensus': 'unknown',
            'confidence': 0.0,
            'agreement': False
        }
        
        if vader and ml:
            vader_class = vader.get('classification', 'neutral')
            ml_class = ml.get('classification', 'neutral')
            
            combined['agreement'] = vader_class == ml_class
            
            if combined['agreement']:
                combined['consensus'] = vader_class
                combined['confidence'] = (abs(vader.get('compound', 0)) + ml.get('confidence', 0)) / 2
            else:
                # Weighted combination based on confidence
                vader_conf = abs(vader.get('compound', 0))
                ml_conf = ml.get('confidence', 0)
                
                if vader_conf > ml_conf:
                    combined['consensus'] = vader_class
                    combined['confidence'] = vader_conf
                else:
                    combined['consensus'] = ml_class
                    combined['confidence'] = ml_conf
        
        return combined
    
    def batch_analyze(self, texts: List[str], method: str = 'vader') -> Dict[str, Any]:
        """
        Analyze sentiment for multiple texts in batch.
        
        Args:
            texts: List of texts to analyze
            method: Analysis method
            
        Returns:
            Dict with batch analysis results
        """
        try:
            results = []
            sentiment_counts = {'positive': 0, 'negative': 0, 'neutral': 0}
            total_compound = 0
            
            for i, text in enumerate(texts):
                result = self.execute(text=text, method=method)
                if result['success']:
                    results.append(result)
                    if 'vader_analysis' in result:
                        classification = result['vader_analysis']['classification']
                        sentiment_counts[classification] += 1
                        total_compound += result['vader_analysis']['compound']
                else:
                    results.append({'index': i, 'error': result['error']})
            
            avg_compound = total_compound / len(texts) if texts else 0
            
            return {
                'success': True,
                'module': self.name,
                'batch_size': len(texts),
                'results': results,
                'batch_metrics': {
                    'sentiment_distribution': sentiment_counts,
                    'average_compound_score': avg_compound,
                    'overall_sentiment': self._classify_vader_sentiment(avg_compound),
                    'positive_ratio': sentiment_counts['positive'] / len(texts) if texts else 0,
                    'negative_ratio': sentiment_counts['negative'] / len(texts) if texts else 0
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Batch sentiment analysis failed: {str(e)}',
                'module': self.name
            }