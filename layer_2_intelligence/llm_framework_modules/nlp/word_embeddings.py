"""
Word Embeddings Module for Veritaxis Chain Mesh
From Chapter 9: Natural Language Processing (NLP) with Python

Provides word embedding capabilities using Word2Vec for semantic search
and token-to-vector conversion in LLM operations.
"""

import json
from typing import Dict, List, Any, Optional, Tuple
from ..base_module import BaseModule

try:
    from gensim.models import Word2Vec
    import numpy as np
except ImportError:
    Word2Vec = None
    np = None

try:
    from sklearn.metrics.pairwise import cosine_similarity
except ImportError:
    cosine_similarity = None


class WordEmbeddingsModule(BaseModule):
    """
    Word embeddings module for semantic vector operations in Veritaxis chain mesh.
    
    Capabilities:
    - Word2Vec model training and loading
    - Word vector lookup and similarity computation
    - Sentence embedding through word vector aggregation
    - Semantic search and nearest neighbor finding
    - Custom vocabulary analysis and OOV handling
    """
    
    def __init__(self):
        super().__init__()
        self.name = "WordEmbeddingsModule"
        self.version = "1.0.0"
        self.description = "Word2Vec embeddings for semantic search and vector conversion"
        self.model = None
        self.vocabulary = set()
        self.vector_size = 100
        self.window = 5
        self.min_count = 1
        
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute word embeddings operations.
        
        Args:
            sentences (List[List[str]]): Tokenized sentences for training
            words (List[str]): Words to get vectors for
            text (str): Text to get sentence embedding for
            operation (str): 'train', 'lookup', 'similarity', 'sentence_embed'
            vector_size (int): Embedding vector size (default: 100)
            window (int): Context window size (default: 5)
            min_count (int): Minimum word frequency (default: 1)
            epochs (int): Training epochs (default: 100)
            
        Returns:
            Dict containing embedding operation results
        """
        try:
            operation = kwargs.get('operation', 'lookup')
            
            if Word2Vec is None:
                return {
                    'success': False,
                    'error': 'Gensim not available for word embeddings',
                    'module': self.name
                }
            
            result = {
                'success': True,
                'module': self.name,
                'operation': operation
            }
            
            if operation == 'train':
                result.update(self._train_model(**kwargs))
            elif operation == 'lookup':
                result.update(self._lookup_vectors(**kwargs))
            elif operation == 'similarity':
                result.update(self._compute_similarity(**kwargs))
            elif operation == 'sentence_embed':
                result.update(self._sentence_embedding(**kwargs))
            else:
                result['success'] = False
                result['error'] = f'Unknown operation: {operation}'
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Word embeddings operation failed: {str(e)}',
                'module': self.name
            }
    
    def _train_model(self, **kwargs) -> Dict[str, Any]:
        """Train Word2Vec model on provided sentences."""
        try:
            sentences = kwargs.get('sentences', [])
            self.vector_size = kwargs.get('vector_size', 100)
            self.window = kwargs.get('window', 5)
            self.min_count = kwargs.get('min_count', 1)
            epochs = kwargs.get('epochs', 100)
            
            if not sentences:
                return {
                    'error': 'No sentences provided for training',
                    'success': False
                }
            
            # Train Word2Vec model
            self.model = Word2Vec(
                sentences=sentences,
                vector_size=self.vector_size,
                window=self.window,
                min_count=self.min_count,
                epochs=epochs,
                workers=1  # Single thread for reproducibility
            )
            
            # Update vocabulary
            self.vocabulary = set(self.model.wv.key_to_index.keys())
            
            # Compute training metrics
            total_words = sum(len(sentence) for sentence in sentences)
            unique_words = len(self.vocabulary)
            
            return {
                'training_completed': True,
                'model_parameters': {
                    'vector_size': self.vector_size,
                    'window': self.window,
                    'min_count': self.min_count,
                    'epochs': epochs
                },
                'vocabulary_stats': {
                    'total_words': total_words,
                    'unique_words': unique_words,
                    'vocabulary_size': len(self.vocabulary),
                    'coverage_ratio': unique_words / total_words if total_words > 0 else 0
                },
                'training_sentences': len(sentences),
                'llm_metrics': {
                    'embedding_dimension': self.vector_size,
                    'context_window': self.window,
                    'vocabulary_richness': unique_words / len(sentences) if sentences else 0
                }
            }
            
        except Exception as e:
            return {
                'error': f'Model training failed: {str(e)}',
                'success': False
            }
    
    def _lookup_vectors(self, **kwargs) -> Dict[str, Any]:
        """Look up word vectors for given words."""
        try:
            words = kwargs.get('words', [])
            
            if not self.model:
                return {
                    'error': 'No trained model available for vector lookup',
                    'success': False
                }
            
            if not words:
                return {
                    'error': 'No words provided for vector lookup',
                    'success': False
                }
            
            vectors = {}
            oov_words = []
            
            for word in words:
                if word in self.model.wv:
                    vectors[word] = self.model.wv[word].tolist()
                else:
                    oov_words.append(word)
            
            return {
                'vectors': vectors,
                'found_words': list(vectors.keys()),
                'oov_words': oov_words,
                'lookup_stats': {
                    'total_requested': len(words),
                    'found_count': len(vectors),
                    'oov_count': len(oov_words),
                    'coverage_rate': len(vectors) / len(words) if words else 0
                },
                'vector_info': {
                    'dimension': self.vector_size,
                    'sample_vector': list(vectors.values())[0][:10] if vectors else None
                }
            }
            
        except Exception as e:
            return {
                'error': f'Vector lookup failed: {str(e)}',
                'success': False
            }
    
    def _compute_similarity(self, **kwargs) -> Dict[str, Any]:
        """Compute similarity between words."""
        try:
            word1 = kwargs.get('word1', '')
            word2 = kwargs.get('word2', '')
            words = kwargs.get('words', [])
            
            if not self.model:
                return {
                    'error': 'No trained model available for similarity computation',
                    'success': False
                }
            
            similarities = {}
            
            # Pairwise similarity
            if word1 and word2:
                if word1 in self.model.wv and word2 in self.model.wv:
                    similarity = self.model.wv.similarity(word1, word2)
                    similarities[f'{word1}_vs_{word2}'] = float(similarity)
                else:
                    missing = [w for w in [word1, word2] if w not in self.model.wv]
                    return {
                        'error': f'Words not in vocabulary: {missing}',
                        'success': False
                    }
            
            # Multiple word similarities
            if words and len(words) > 1:
                for i, w1 in enumerate(words):
                    for w2 in words[i + 1 :]:
                        if w1 in self.model.wv and w2 in self.model.wv:
                            sim = self.model.wv.similarity(w1, w2)
                            similarities[f'{w1}_vs_{w2}'] = float(sim)
            
            # Find most similar words
            most_similar: Dict[str, List[Any]] = {}
            candidate_words = words if words else []
            if not candidate_words and word1 and word2:
                candidate_words = [word1, word2]

            for word in candidate_words:
                if word not in self.model.wv:
                    continue
                try:
                    similar_words = self.model.wv.most_similar(word, topn=5)
                    most_similar[word] = [(w, float(score)) for w, score in similar_words]
                except Exception:
                    most_similar[word] = []
            
            return {
                'pairwise_similarities': similarities,
                'most_similar_words': most_similar,
                'similarity_stats': {
                    'average_similarity': sum(similarities.values()) / len(similarities) if similarities else 0,
                    'max_similarity': max(similarities.values()) if similarities else 0,
                    'min_similarity': min(similarities.values()) if similarities else 0
                }
            }
            
        except Exception as e:
            return {
                'error': f'Similarity computation failed: {str(e)}',
                'success': False
            }
    
    def _sentence_embedding(self, **kwargs) -> Dict[str, Any]:
        """Compute sentence embeddings by aggregating word vectors."""
        try:
            text = kwargs.get('text', '')
            sentences = kwargs.get('sentences', [])
            aggregation = kwargs.get('aggregation', 'mean')  # mean, sum, max
            
            if not self.model:
                return {
                    'error': 'No trained model available for sentence embedding',
                    'success': False
                }
            
            if text:
                sentences = [text.split()]
            elif not sentences:
                return {
                    'error': 'No text or sentences provided for embedding',
                    'success': False
                }
            
            embeddings = {}
            oov_stats = {'total_words': 0, 'oov_words': 0}
            
            for i, sentence in enumerate(sentences):
                if isinstance(sentence, str):
                    sentence = sentence.split()
                
                word_vectors = []
                oov_count = 0
                
                for word in sentence:
                    oov_stats['total_words'] += 1
                    if word in self.model.wv:
                        word_vectors.append(self.model.wv[word])
                    else:
                        oov_count += 1
                        oov_stats['oov_words'] += 1
                
                if word_vectors:
                    vectors_array = np.array(word_vectors)
                    
                    if aggregation == 'mean':
                        sentence_vector = np.mean(vectors_array, axis=0)
                    elif aggregation == 'sum':
                        sentence_vector = np.sum(vectors_array, axis=0)
                    elif aggregation == 'max':
                        sentence_vector = np.max(vectors_array, axis=0)
                    else:
                        sentence_vector = np.mean(vectors_array, axis=0)
                    
                    embeddings[f'sentence_{i}'] = {
                        'vector': sentence_vector.tolist(),
                        'word_count': len(sentence),
                        'oov_count': oov_count,
                        'coverage': (len(sentence) - oov_count) / len(sentence) if sentence else 0
                    }
                else:
                    embeddings[f'sentence_{i}'] = {
                        'vector': None,
                        'error': 'No words found in vocabulary'
                    }
            
            return {
                'sentence_embeddings': embeddings,
                'aggregation_method': aggregation,
                'oov_statistics': {
                    'total_words': oov_stats['total_words'],
                    'oov_words': oov_stats['oov_words'],
                    'coverage_rate': 1 - (oov_stats['oov_words'] / oov_stats['total_words']) if oov_stats['total_words'] > 0 else 0
                },
                'embedding_info': {
                    'dimension': self.vector_size,
                    'sentence_count': len(embeddings)
                }
            }
            
        except Exception as e:
            return {
                'error': f'Sentence embedding failed: {str(e)}',
                'success': False
            }
    
    def save_model(self, filepath: str) -> Dict[str, Any]:
        """Save trained Word2Vec model to file."""
        try:
            if not self.model:
                return {
                    'success': False,
                    'error': 'No trained model to save',
                    'module': self.name
                }
            
            self.model.save(filepath)
            
            return {
                'success': True,
                'module': self.name,
                'saved_to': filepath,
                'model_info': {
                    'vocabulary_size': len(self.vocabulary),
                    'vector_size': self.vector_size,
                    'window': self.window
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Model saving failed: {str(e)}',
                'module': self.name
            }
    
    def load_model(self, filepath: str) -> Dict[str, Any]:
        """Load Word2Vec model from file."""
        try:
            self.model = Word2Vec.load(filepath)
            self.vocabulary = set(self.model.wv.key_to_index.keys())
            self.vector_size = self.model.wv.vector_size
            
            return {
                'success': True,
                'module': self.name,
                'loaded_from': filepath,
                'model_info': {
                    'vocabulary_size': len(self.vocabulary),
                    'vector_size': self.vector_size,
                    'window': self.model.window
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Model loading failed: {str(e)}',
                'module': self.name
            }