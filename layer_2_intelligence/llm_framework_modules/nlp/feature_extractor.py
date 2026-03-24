"""
Feature Extractor Module for Veritaxis Chain Mesh
From Chapter 9: Natural Language Processing (NLP) with Python

Provides feature extraction capabilities including Bag of Words (BoW),
TF-IDF, and text vectorization for input vectorization and similarity 
scoring in LLM operations.
"""

import json
from typing import Dict, List, Any, Optional, Tuple
from ..base_module import BaseModule

try:
    from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    import numpy as np
except ImportError:
    CountVectorizer = None
    TfidfVectorizer = None
    cosine_similarity = None
    np = None


class FeatureExtractorModule(BaseModule):
    """
    Feature extraction module for text vectorization in Veritaxis chain mesh.
    
    Capabilities:
    - Bag of Words (BoW) feature extraction
    - TF-IDF vectorization with customizable parameters
    - Cosine similarity computation for text comparison
    - Vocabulary analysis and feature importance ranking
    - Batch processing for multiple documents
    """
    
    def __init__(self):
        super().__init__()
        self.name = "FeatureExtractorModule"
        self.version = "1.0.0"
        self.description = "BoW and TF-IDF feature extraction for text vectorization"
        self.bow_vectorizer = None
        self.tfidf_vectorizer = None
        self.fitted_vectorizers = {}
        
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute feature extraction on input text(s).
        
        Args:
            texts (List[str] or str): Input text(s) to extract features from
            method (str): 'bow', 'tfidf', or 'both' (default: 'tfidf')
            max_features (int): Maximum number of features to extract (default: 1000)
            ngram_range (tuple): N-gram range for feature extraction (default: (1, 1))
            min_df (int/float): Minimum document frequency (default: 1)
            max_df (float): Maximum document frequency (default: 1.0)
            
        Returns:
            Dict containing feature extraction results and metrics
        """
        try:
            texts = kwargs.get('texts', kwargs.get('text', ''))
            method = kwargs.get('method', 'tfidf')
            max_features = kwargs.get('max_features', 1000)
            ngram_range = kwargs.get('ngram_range', (1, 1))
            min_df = kwargs.get('min_df', 1)
            max_df = kwargs.get('max_df', 1.0)
            
            # Convert single text to list
            if isinstance(texts, str):
                texts = [texts]
            
            if not texts or not any(texts):
                return {
                    'success': False,
                    'error': 'No texts provided for feature extraction',
                    'module': self.name
                }
                
            if CountVectorizer is None or TfidfVectorizer is None:
                return {
                    'success': False,
                    'error': 'Scikit-learn not available for feature extraction',
                    'module': self.name
                }
            
            result = {
                'success': True,
                'module': self.name,
                'input_texts': texts,
                'method': method,
                'parameters': {
                    'max_features': max_features,
                    'ngram_range': ngram_range,
                    'min_df': min_df,
                    'max_df': max_df
                }
            }
            
            # Bag of Words extraction
            if method in ['bow', 'both']:
                bow_result = self._extract_bow_features(
                    texts, max_features, ngram_range, min_df, max_df
                )
                result['bow_features'] = bow_result
            
            # TF-IDF extraction
            if method in ['tfidf', 'both']:
                tfidf_result = self._extract_tfidf_features(
                    texts, max_features, ngram_range, min_df, max_df
                )
                result['tfidf_features'] = tfidf_result
            
            # Similarity analysis if multiple texts
            if len(texts) > 1:
                result['similarity_analysis'] = self._compute_similarity_matrix(result, method)
            
            # LLM usage metrics
            result['llm_metrics'] = self._compute_llm_metrics(result, texts)
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Feature extraction failed: {str(e)}',
                'module': self.name
            }
    
    def _extract_bow_features(self, texts: List[str], max_features: int, 
                             ngram_range: Tuple[int, int], min_df: int, max_df: float) -> Dict[str, Any]:
        """Extract Bag of Words features."""
        try:
            vectorizer = CountVectorizer(
                max_features=max_features,
                ngram_range=ngram_range,
                min_df=min_df,
                max_df=max_df,
                stop_words='english'
            )
            
            bow_matrix = vectorizer.fit_transform(texts)
            feature_names = vectorizer.get_feature_names_out() if hasattr(vectorizer, 'get_feature_names_out') else list(vectorizer.vocabulary_.keys())
            
            self.bow_vectorizer = vectorizer
            self.fitted_vectorizers['bow'] = vectorizer
            
            return {
                'matrix_shape': bow_matrix.shape,
                'feature_count': len(feature_names),
                'vocabulary_size': len(vectorizer.vocabulary_),
                'feature_names': feature_names[:50],  # First 50 features
                'matrix_density': bow_matrix.nnz / (bow_matrix.shape[0] * bow_matrix.shape[1]),
                'document_frequencies': bow_matrix.sum(axis=0).A1.tolist()[:50],
                'matrix': bow_matrix.toarray().tolist() if bow_matrix.shape[0] <= 10 else None
            }
            
        except Exception as e:
            return {'error': f'BoW extraction failed: {str(e)}'}
    
    def _extract_tfidf_features(self, texts: List[str], max_features: int,
                               ngram_range: Tuple[int, int], min_df: int, max_df: float) -> Dict[str, Any]:
        """Extract TF-IDF features."""
        try:
            vectorizer = TfidfVectorizer(
                max_features=max_features,
                ngram_range=ngram_range,
                min_df=min_df,
                max_df=max_df,
                stop_words='english'
            )
            
            tfidf_matrix = vectorizer.fit_transform(texts)
            feature_names = vectorizer.get_feature_names_out() if hasattr(vectorizer, 'get_feature_names_out') else list(vectorizer.vocabulary_.keys())
            
            self.tfidf_vectorizer = vectorizer
            self.fitted_vectorizers['tfidf'] = vectorizer
            
            # Get top features by TF-IDF score
            feature_scores = np.array(tfidf_matrix.sum(axis=0)).flatten()
            top_indices = feature_scores.argsort()[::-1][:20]
            top_features = [(feature_names[i], feature_scores[i]) for i in top_indices]
            
            return {
                'matrix_shape': tfidf_matrix.shape,
                'feature_count': len(feature_names),
                'vocabulary_size': len(vectorizer.vocabulary_),
                'feature_names': feature_names[:50],  # First 50 features
                'top_features': top_features,
                'idf_values': vectorizer.idf_[:20].tolist(),
                'matrix_density': tfidf_matrix.nnz / (tfidf_matrix.shape[0] * tfidf_matrix.shape[1]),
                'matrix': tfidf_matrix.toarray().tolist() if tfidf_matrix.shape[0] <= 10 else None
            }
            
        except Exception as e:
            return {'error': f'TF-IDF extraction failed: {str(e)}'}
    
    def _compute_similarity_matrix(self, result: Dict[str, Any], method: str) -> Dict[str, Any]:
        """Compute cosine similarity matrix between documents."""
        try:
            if cosine_similarity is None:
                return {'error': 'Cosine similarity computation not available'}
            
            similarity_results = {}
            
            # Compute similarities for available feature matrices
            if method in ['bow', 'both'] and 'bow_features' in result and self.bow_vectorizer:
                bow_matrix = self.bow_vectorizer.transform(result['input_texts'])
                bow_similarity = cosine_similarity(bow_matrix)
                similarity_results['bow_similarity'] = bow_similarity.tolist()
                similarity_results['bow_avg_similarity'] = float(np.mean(bow_similarity[np.triu_indices_from(bow_similarity, k=1)]))
            
            if method in ['tfidf', 'both'] and 'tfidf_features' in result and self.tfidf_vectorizer:
                tfidf_matrix = self.tfidf_vectorizer.transform(result['input_texts'])
                tfidf_similarity = cosine_similarity(tfidf_matrix)
                similarity_results['tfidf_similarity'] = tfidf_similarity.tolist()
                similarity_results['tfidf_avg_similarity'] = float(np.mean(tfidf_similarity[np.triu_indices_from(tfidf_similarity, k=1)]))
            
            return similarity_results
            
        except Exception as e:
            return {'error': f'Similarity computation failed: {str(e)}'}
    
    def _compute_llm_metrics(self, result: Dict[str, Any], texts: List[str]) -> Dict[str, Any]:
        """Compute LLM-specific usage metrics."""
        try:
            metrics = {
                'document_count': len(texts),
                'avg_document_length': sum(len(text.split()) for text in texts) / len(texts) if texts else 0
            }
            
            # TF-IDF specific metrics
            if 'tfidf_features' in result and 'matrix_density' in result['tfidf_features']:
                metrics['vectorization_efficiency'] = result['tfidf_features']['matrix_density']
                metrics['feature_richness'] = result['tfidf_features']['feature_count'] / len(texts) if texts else 0
                metrics['vocabulary_coverage'] = result['tfidf_features']['vocabulary_size'] / sum(len(text.split()) for text in texts) if texts else 0
            
            # Similarity metrics for LLM applications
            if 'similarity_analysis' in result:
                if 'tfidf_avg_similarity' in result['similarity_analysis']:
                    avg_sim = result['similarity_analysis']['tfidf_avg_similarity']
                    metrics['semantic_coherence'] = avg_sim
                    metrics['diversity_score'] = 1 - avg_sim
                    metrics['clustering_potential'] = 'high' if avg_sim > 0.7 else 'medium' if avg_sim > 0.3 else 'low'
            
            return metrics
            
        except Exception as e:
            return {'error': f'LLM metrics computation failed: {str(e)}'}
    
    def transform_new_text(self, text: str, method: str = 'tfidf') -> Dict[str, Any]:
        """
        Transform new text using previously fitted vectorizer.
        
        Args:
            text: New text to transform
            method: Feature extraction method ('bow' or 'tfidf')
            
        Returns:
            Dict with transformation results
        """
        try:
            if method not in self.fitted_vectorizers:
                return {
                    'success': False,
                    'error': f'No fitted {method} vectorizer available',
                    'module': self.name
                }
            
            vectorizer = self.fitted_vectorizers[method]
            transformed = vectorizer.transform([text])
            
            return {
                'success': True,
                'module': self.name,
                'method': method,
                'input_text': text,
                'feature_vector': transformed.toarray().tolist()[0],
                'feature_count': transformed.shape[1],
                'non_zero_features': transformed.nnz
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Text transformation failed: {str(e)}',
                'module': self.name
            }
    
    def compute_document_similarity(self, text1: str, text2: str, method: str = 'tfidf') -> Dict[str, Any]:
        """
        Compute similarity between two documents.
        
        Args:
            text1: First document
            text2: Second document
            method: Feature extraction method
            
        Returns:
            Dict with similarity results
        """
        try:
            if cosine_similarity is None:
                return {
                    'success': False,
                    'error': 'Cosine similarity computation not available',
                    'module': self.name
                }
            
            # Extract features for both texts
            result = self.execute(texts=[text1, text2], method=method)
            
            if not result['success']:
                return result
            
            # Get the appropriate vectorizer
            vectorizer = self.fitted_vectorizers.get(method)
            if not vectorizer:
                return {
                    'success': False,
                    'error': f'No fitted {method} vectorizer available',
                    'module': self.name
                }
            
            # Transform texts and compute similarity
            vectors = vectorizer.transform([text1, text2])
            similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
            
            return {
                'success': True,
                'module': self.name,
                'method': method,
                'similarity_score': float(similarity),
                'similarity_category': self._categorize_similarity(similarity),
                'documents': {'text1': text1[:100], 'text2': text2[:100]}  # First 100 chars
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Document similarity computation failed: {str(e)}',
                'module': self.name
            }
    
    def _categorize_similarity(self, score: float) -> str:
        """Categorize similarity score."""
        if score >= 0.8:
            return 'very_high'
        elif score >= 0.6:
            return 'high'
        elif score >= 0.4:
            return 'medium'
        elif score >= 0.2:
            return 'low'
        else:
            return 'very_low'