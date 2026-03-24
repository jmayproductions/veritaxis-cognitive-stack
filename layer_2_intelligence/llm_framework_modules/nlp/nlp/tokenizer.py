"""
Tokenizer Module for Veritaxis Chain Mesh
From Chapter 9: Natural Language Processing (NLP) with Python

Provides tokenization capabilities for words and sentences using NLTK.
Quantifiable metrics: word count, sentence count for prompt chunking
and response segmentation in LLM operations.
"""

import json
from typing import Dict, List, Any
from ..base_module import BaseModule

try:
    from nltk.tokenize import word_tokenize, sent_tokenize
    import nltk
    # Download required NLTK data if not present
    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        nltk.download('punkt')
except ImportError:
    word_tokenize = None
    sent_tokenize = None


class TokenizerModule(BaseModule):
    """
    Tokenization module for text processing in Veritaxis chain mesh.
    
    Capabilities:
    - Word tokenization with count metrics
    - Sentence tokenization for prompt segmentation
    - Token-level statistics for LLM optimization
    - Support for multiple text inputs
    """
    
    def __init__(self):
        super().__init__()
        self.name = "TokenizerModule"
        self.version = "1.0.0"
        self.description = "NLTK-based tokenization for words and sentences"
        
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute tokenization on input text.
        
        Args:
            text (str): Input text to tokenize
            mode (str): 'words', 'sentences', or 'both' (default: 'both')
            
        Returns:
            Dict containing tokenization results and metrics
        """
        try:
            text = kwargs.get('text', '')
            mode = kwargs.get('mode', 'both')
            
            if not text:
                return {
                    'success': False,
                    'error': 'No text provided for tokenization',
                    'module': self.name
                }
                
            if word_tokenize is None or sent_tokenize is None:
                return {
                    'success': False,
                    'error': 'NLTK not available for tokenization',
                    'module': self.name
                }
            
            result = {
                'success': True,
                'module': self.name,
                'input_text': text,
                'mode': mode
            }
            
            # Word tokenization
            if mode in ['words', 'both']:
                words = word_tokenize(text)
                result['words'] = words
                result['word_count'] = len(words)
                result['unique_words'] = len(set(words))
                result['word_metrics'] = {
                    'total_words': len(words),
                    'unique_words': len(set(words)),
                    'vocabulary_diversity': len(set(words)) / len(words) if words else 0
                }
            
            # Sentence tokenization
            if mode in ['sentences', 'both']:
                sentences = sent_tokenize(text)
                result['sentences'] = sentences
                result['sentence_count'] = len(sentences)
                result['sentence_metrics'] = {
                    'total_sentences': len(sentences),
                    'avg_words_per_sentence': result.get('word_count', 0) / len(sentences) if sentences else 0,
                    'sentence_lengths': [len(word_tokenize(sent)) for sent in sentences]
                }
            
            # LLM usage metrics
            result['llm_metrics'] = {
                'prompt_chunks': len(sentences) if mode in ['sentences', 'both'] else 1,
                'token_density': result.get('word_count', 0) / len(text) if text else 0,
                'segmentation_efficiency': len(sentences) / (result.get('word_count', 1) / 20) if mode in ['sentences', 'both'] else 1
            }
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Tokenization failed: {str(e)}',
                'module': self.name
            }
    
    def batch_tokenize(self, texts: List[str], mode: str = 'both') -> Dict[str, Any]:
        """
        Tokenize multiple texts in batch.
        
        Args:
            texts: List of texts to tokenize
            mode: Tokenization mode
            
        Returns:
            Dict with batch tokenization results
        """
        try:
            results = []
            total_words = 0
            total_sentences = 0
            
            for i, text in enumerate(texts):
                result = self.execute(text=text, mode=mode)
                if result['success']:
                    results.append(result)
                    total_words += result.get('word_count', 0)
                    total_sentences += result.get('sentence_count', 0)
                else:
                    results.append({'index': i, 'error': result['error']})
            
            return {
                'success': True,
                'module': self.name,
                'batch_size': len(texts),
                'results': results,
                'batch_metrics': {
                    'total_texts': len(texts),
                    'total_words': total_words,
                    'total_sentences': total_sentences,
                    'avg_words_per_text': total_words / len(texts) if texts else 0,
                    'avg_sentences_per_text': total_sentences / len(texts) if texts else 0
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Batch tokenization failed: {str(e)}',
                'module': self.name
            }