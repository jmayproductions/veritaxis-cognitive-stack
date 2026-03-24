"""
Text Preprocessor Module for Veritaxis Chain Mesh
From Chapter 9: Natural Language Processing (NLP) with Python

Provides comprehensive text preprocessing capabilities including
tokenization, stopword removal, stemming, lemmatization, and
cleaning chains for input normalization in LLM operations.
"""

import json
import re
from typing import Dict, List, Any, Optional
from ..base_module import BaseModule

try:
    from nltk.tokenize import word_tokenize, sent_tokenize
    from nltk.corpus import stopwords
    from nltk.stem import PorterStemmer, WordNetLemmatizer
    import nltk
    
    # Download required NLTK data if not present
    required_data = ['punkt', 'stopwords', 'wordnet']
    for data in required_data:
        try:
            nltk.data.find(f'tokenizers/{data}' if data == 'punkt' else f'corpora/{data}')
        except LookupError:
            nltk.download(data)
            
except ImportError:
    word_tokenize = None
    sent_tokenize = None
    stopwords = None
    PorterStemmer = None
    WordNetLemmatizer = None


class TextPreprocessorModule(BaseModule):
    """
    Text preprocessing module for input normalization in Veritaxis chain mesh.
    
    Capabilities:
    - Comprehensive text cleaning and normalization
    - Tokenization with configurable options
    - Stopword removal with custom stop lists
    - Stemming and lemmatization
    - Preprocessing chains for LLM optimization
    - Batch processing with performance metrics
    """
    
    def __init__(self):
        super().__init__()
        self.name = "TextPreprocessorModule"
        self.version = "1.0.0"
        self.description = "Comprehensive text preprocessing for LLM input normalization"
        self.stemmer = None
        self.lemmatizer = None
        self.stop_words = set()
        self._initialize_processors()
        
    def _initialize_processors(self):
        """Initialize NLTK processors if available."""
        if PorterStemmer is not None:
            self.stemmer = PorterStemmer()
        if WordNetLemmatizer is not None:
            self.lemmatizer = WordNetLemmatizer()
        if stopwords is not None:
            try:
                self.stop_words = set(stopwords.words('english'))
            except Exception:
                self.stop_words = set()
                
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute text preprocessing operations.
        
        Args:
            text (str): Input text to preprocess
            operations (List[str]): List of operations to perform
                Available: ['clean', 'tokenize', 'remove_stopwords', 'stem', 'lemmatize', 'normalize']
            custom_stopwords (List[str]): Additional stopwords to remove
            preserve_case (bool): Whether to preserve original case (default: False)
            min_word_length (int): Minimum word length to keep (default: 1)
            remove_punctuation (bool): Whether to remove punctuation (default: True)
            remove_numbers (bool): Whether to remove numbers (default: False)
            
        Returns:
            Dict containing preprocessing results and metrics
        """
        try:
            text = kwargs.get('text', '')
            operations = kwargs.get('operations', ['clean', 'tokenize', 'remove_stopwords', 'lemmatize'])
            custom_stopwords = set(kwargs.get('custom_stopwords', []))
            preserve_case = kwargs.get('preserve_case', False)
            min_word_length = kwargs.get('min_word_length', 1)
            remove_punctuation = kwargs.get('remove_punctuation', True)
            remove_numbers = kwargs.get('remove_numbers', False)
            
            if not text:
                return {
                    'success': False,
                    'error': 'No text provided for preprocessing',
                    'module': self.name
                }
            
            # Store original text for metrics
            original_text = text
            processed_text = text
            processing_steps = []
            
            # Execute preprocessing operations in order
            for operation in operations:
                if operation == 'clean':
                    result = self._clean_text(
                        processed_text, remove_punctuation, remove_numbers, preserve_case
                    )
                    processed_text = result['text']
                    processing_steps.append(result['step_info'])
                    
                elif operation == 'tokenize':
                    result = self._tokenize_text(processed_text)
                    if result['success']:
                        processed_text = result['tokens']
                        processing_steps.append(result['step_info'])
                    
                elif operation == 'remove_stopwords':
                    if isinstance(processed_text, list):
                        result = self._remove_stopwords(processed_text, custom_stopwords)
                        processed_text = result['tokens']
                        processing_steps.append(result['step_info'])
                    
                elif operation == 'stem':
                    if isinstance(processed_text, list):
                        result = self._stem_tokens(processed_text)
                        processed_text = result['tokens']
                        processing_steps.append(result['step_info'])
                    
                elif operation == 'lemmatize':
                    if isinstance(processed_text, list):
                        result = self._lemmatize_tokens(processed_text)
                        processed_text = result['tokens']
                        processing_steps.append(result['step_info'])
                        
                elif operation == 'normalize':
                    if isinstance(processed_text, list):
                        result = self._normalize_tokens(processed_text, min_word_length)
                        processed_text = result['tokens']
                        processing_steps.append(result['step_info'])
            
            # Calculate metrics
            metrics = self._calculate_preprocessing_metrics(
                original_text, processed_text, processing_steps
            )
            
            return {
                'success': True,
                'module': self.name,
                'original_text': original_text,
                'processed_text': processed_text,
                'processing_steps': processing_steps,
                'operations_performed': operations,
                'metrics': metrics,
                'llm_metrics': self._calculate_llm_metrics(original_text, processed_text)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Text preprocessing failed: {str(e)}',
                'module': self.name
            }
    
    def _clean_text(self, text: str, remove_punctuation: bool, 
                   remove_numbers: bool, preserve_case: bool) -> Dict[str, Any]:
        """Clean text by removing unwanted characters."""
        original_length = len(text)
        cleaned_text = text
        
        # Remove extra whitespace
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text.strip())
        
        # Remove punctuation if requested
        if remove_punctuation:
            cleaned_text = re.sub(r'[^\w\s]', '', cleaned_text)
        
        # Remove numbers if requested
        if remove_numbers:
            cleaned_text = re.sub(r'\d+', '', cleaned_text)
        
        # Handle case
        if not preserve_case:
            cleaned_text = cleaned_text.lower()
        
        # Remove extra spaces again
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text.strip())
        
        return {
            'text': cleaned_text,
            'step_info': {
                'operation': 'clean',
                'original_length': original_length,
                'cleaned_length': len(cleaned_text),
                'reduction_ratio': 1 - (len(cleaned_text) / original_length) if original_length > 0 else 0,
                'settings': {
                    'remove_punctuation': remove_punctuation,
                    'remove_numbers': remove_numbers,
                    'preserve_case': preserve_case
                }
            }
        }
    
    def _tokenize_text(self, text: str) -> Dict[str, Any]:
        """Tokenize text into words."""
        try:
            if word_tokenize is None:
                # Fallback tokenization
                tokens = text.split()
            else:
                tokens = word_tokenize(text)
            
            return {
                'success': True,
                'tokens': tokens,
                'step_info': {
                    'operation': 'tokenize',
                    'token_count': len(tokens),
                    'unique_tokens': len(set(tokens)),
                    'avg_token_length': sum(len(token) for token in tokens) / len(tokens) if tokens else 0
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Tokenization failed: {str(e)}',
                'step_info': {'operation': 'tokenize', 'error': str(e)}
            }
    
    def _remove_stopwords(self, tokens: List[str], custom_stopwords: set) -> Dict[str, Any]:
        """Remove stopwords from token list."""
        original_count = len(tokens)
        combined_stopwords = self.stop_words.union(custom_stopwords)
        
        filtered_tokens = [token for token in tokens if token.lower() not in combined_stopwords]
        
        return {
            'tokens': filtered_tokens,
            'step_info': {
                'operation': 'remove_stopwords',
                'original_count': original_count,
                'filtered_count': len(filtered_tokens),
                'removed_count': original_count - len(filtered_tokens),
                'removal_ratio': (original_count - len(filtered_tokens)) / original_count if original_count > 0 else 0,
                'stopwords_used': len(combined_stopwords)
            }
        }
    
    def _stem_tokens(self, tokens: List[str]) -> Dict[str, Any]:
        """Apply stemming to tokens."""
        if self.stemmer is None:
            return {
                'tokens': tokens,
                'step_info': {
                    'operation': 'stem',
                    'error': 'Stemmer not available',
                    'tokens_processed': 0
                }
            }
        
        original_count = len(set(tokens))
        stemmed_tokens = [self.stemmer.stem(token) for token in tokens]
        stemmed_unique = len(set(stemmed_tokens))
        
        return {
            'tokens': stemmed_tokens,
            'step_info': {
                'operation': 'stem',
                'original_unique': original_count,
                'stemmed_unique': stemmed_unique,
                'vocabulary_reduction': (original_count - stemmed_unique) / original_count if original_count > 0 else 0,
                'tokens_processed': len(tokens)
            }
        }
    
    def _lemmatize_tokens(self, tokens: List[str]) -> Dict[str, Any]:
        """Apply lemmatization to tokens."""
        if self.lemmatizer is None:
            return {
                'tokens': tokens,
                'step_info': {
                    'operation': 'lemmatize',
                    'error': 'Lemmatizer not available',
                    'tokens_processed': 0
                }
            }
        
        original_count = len(set(tokens))
        lemmatized_tokens = [self.lemmatizer.lemmatize(token) for token in tokens]
        lemmatized_unique = len(set(lemmatized_tokens))
        
        return {
            'tokens': lemmatized_tokens,
            'step_info': {
                'operation': 'lemmatize',
                'original_unique': original_count,
                'lemmatized_unique': lemmatized_unique,
                'vocabulary_reduction': (original_count - lemmatized_unique) / original_count if original_count > 0 else 0,
                'tokens_processed': len(tokens)
            }
        }
    
    def _normalize_tokens(self, tokens: List[str], min_word_length: int) -> Dict[str, Any]:
        """Normalize tokens by applying length and character filters."""
        original_count = len(tokens)
        
        # Filter by minimum length
        normalized_tokens = [
            token for token in tokens 
            if len(token) >= min_word_length and token.isalpha()
        ]
        
        return {
            'tokens': normalized_tokens,
            'step_info': {
                'operation': 'normalize',
                'original_count': original_count,
                'normalized_count': len(normalized_tokens),
                'filtered_count': original_count - len(normalized_tokens),
                'retention_ratio': len(normalized_tokens) / original_count if original_count > 0 else 0,
                'min_length_threshold': min_word_length
            }
        }
    
    def _calculate_preprocessing_metrics(self, original_text: str, 
                                       processed_text: Any, 
                                       processing_steps: List[Dict]) -> Dict[str, Any]:
        """Calculate comprehensive preprocessing metrics."""
        metrics = {
            'original_length': len(original_text),
            'original_word_count': len(original_text.split()),
            'processing_steps_count': len(processing_steps)
        }
        
        if isinstance(processed_text, list):
            metrics['final_token_count'] = len(processed_text)
            metrics['final_unique_tokens'] = len(set(processed_text))
            metrics['vocabulary_diversity'] = len(set(processed_text)) / len(processed_text) if processed_text else 0
            metrics['token_reduction_ratio'] = 1 - (len(processed_text) / len(original_text.split())) if original_text.split() else 0
        else:
            metrics['final_text_length'] = len(str(processed_text))
            metrics['length_reduction_ratio'] = 1 - (len(str(processed_text)) / len(original_text)) if original_text else 0
        
        # Aggregate step metrics
        total_reductions = []
        operations_performed = []
        
        for step in processing_steps:
            operations_performed.append(step.get('operation', 'unknown'))
            if 'reduction_ratio' in step:
                total_reductions.append(step['reduction_ratio'])
            elif 'removal_ratio' in step:
                total_reductions.append(step['removal_ratio'])
        
        metrics['operations_sequence'] = operations_performed
        metrics['average_reduction_ratio'] = sum(total_reductions) / len(total_reductions) if total_reductions else 0
        
        return metrics
    
    def _calculate_llm_metrics(self, original_text: str, processed_text: Any) -> Dict[str, Any]:
        """Calculate LLM-specific preprocessing metrics."""
        llm_metrics = {
            'input_optimization': 'unknown',
            'noise_reduction_score': 0.0,
            'entropy_preservation': 0.0
        }
        
        try:
            original_words = len(original_text.split())
            
            if isinstance(processed_text, list):
                processed_words = len(processed_text)
                unique_ratio = len(set(processed_text)) / len(processed_text) if processed_text else 0
                
                llm_metrics.update({
                    'token_efficiency': processed_words / original_words if original_words > 0 else 0,
                    'vocabulary_concentration': unique_ratio,
                    'processing_gain': original_words / processed_words if processed_words > 0 else 0,
                    'input_optimization': 'high' if unique_ratio > 0.7 else 'medium' if unique_ratio > 0.4 else 'low'
                })
                
                # Estimate noise reduction
                reduction_ratio = 1 - (processed_words / original_words) if original_words > 0 else 0
                llm_metrics['noise_reduction_score'] = min(reduction_ratio * 1.5, 1.0)  # Cap at 1.0
                
                # Estimate entropy preservation (simplified)
                llm_metrics['entropy_preservation'] = unique_ratio * 0.8 + (processed_words / original_words) * 0.2 if original_words > 0 else 0
        
        except Exception:
            pass  # Keep default values
        
        return llm_metrics
    
    def create_preprocessing_chain(self, chain_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a reusable preprocessing chain configuration.
        
        Args:
            chain_config: Configuration for the preprocessing chain
            
        Returns:
            Dict with chain configuration and validation
        """
        try:
            default_config = {
                'name': 'default_chain',
                'operations': ['clean', 'tokenize', 'remove_stopwords', 'lemmatize'],
                'settings': {
                    'preserve_case': False,
                    'remove_punctuation': True,
                    'remove_numbers': False,
                    'min_word_length': 2,
                    'custom_stopwords': []
                }
            }
            
            # Merge with provided config
            chain = {**default_config, **chain_config}
            
            # Validate operations
            valid_operations = ['clean', 'tokenize', 'remove_stopwords', 'stem', 'lemmatize', 'normalize']
            invalid_ops = [op for op in chain['operations'] if op not in valid_operations]
            
            if invalid_ops:
                return {
                    'success': False,
                    'error': f'Invalid operations: {invalid_ops}',
                    'valid_operations': valid_operations,
                    'module': self.name
                }
            
            return {
                'success': True,
                'module': self.name,
                'chain_config': chain,
                'validation': {
                    'operations_count': len(chain['operations']),
                    'all_operations_valid': True,
                    'estimated_processing_time': len(chain['operations']) * 0.1  # Rough estimate
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Chain creation failed: {str(e)}',
                'module': self.name
            }
    
    def batch_preprocess(self, texts: List[str], **kwargs) -> Dict[str, Any]:
        """
        Preprocess multiple texts in batch.
        
        Args:
            texts: List of texts to preprocess
            **kwargs: Preprocessing parameters
            
        Returns:
            Dict with batch preprocessing results
        """
        try:
            results = []
            total_processing_time = 0
            aggregated_metrics = {
                'total_original_words': 0,
                'total_processed_tokens': 0,
                'average_reduction_ratio': 0
            }
            
            for i, text in enumerate(texts):
                result = self.execute(text=text, **kwargs)
                if result['success']:
                    results.append(result)
                    
                    # Aggregate metrics
                    metrics = result.get('metrics', {})
                    aggregated_metrics['total_original_words'] += metrics.get('original_word_count', 0)
                    
                    if isinstance(result.get('processed_text'), list):
                        aggregated_metrics['total_processed_tokens'] += len(result['processed_text'])
                    
                else:
                    results.append({'index': i, 'error': result['error']})
            
            # Calculate batch statistics
            successful_results = [r for r in results if 'error' not in r]
            if successful_results:
                total_reductions = [
                    r['metrics'].get('token_reduction_ratio', 0) 
                    for r in successful_results 
                    if 'metrics' in r
                ]
                aggregated_metrics['average_reduction_ratio'] = sum(total_reductions) / len(total_reductions) if total_reductions else 0
            
            return {
                'success': True,
                'module': self.name,
                'batch_size': len(texts),
                'successful_count': len(successful_results),
                'failed_count': len(results) - len(successful_results),
                'results': results,
                'aggregated_metrics': aggregated_metrics,
                'batch_efficiency': len(successful_results) / len(texts) if texts else 0
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Batch preprocessing failed: {str(e)}',
                'module': self.name
            }