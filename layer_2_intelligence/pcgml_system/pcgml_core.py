"""
Procedural Content Generation via Machine Learning (PCGML) Core Framework
Implementation based on "Procedural Content Generation via Machine Learning" by Summerville et al.

This module provides a comprehensive framework for generating game content using multiple
machine learning approaches including autoencoders, LSTMs, Markov models, and matrix factorization.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import Dict, List, Tuple, Optional, Any, Union
import json
import pickle
from pathlib import Path
from collections import defaultdict, Counter
from sklearn.decomposition import NMF, PCA
from sklearn.cluster import KMeans
import cv2
from PIL import Image
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ContentRepresentation:
    """Base class for different content representations"""
    
    def __init__(self, representation_type: str):
        self.representation_type = representation_type
        self.data = None
        self.metadata = {}
        
    def encode(self, content: Any) -> Any:
        """Encode content into internal representation"""
        raise NotImplementedError
        
    def decode(self, representation: Any) -> Any:
        """Decode internal representation back to content"""
        raise NotImplementedError


class SpriteRepresentation(ContentRepresentation):
    """Representation for sprite/image content"""
    
    def __init__(self, target_size: Tuple[int, int] = (32, 32)):
        super().__init__("sprite")
        self.target_size = target_size
        
    def encode(self, sprite_path: str) -> np.ndarray:
        """Encode sprite image to normalized array"""
        image = cv2.imread(sprite_path)
        if image is None:
            raise ValueError(f"Could not load sprite: {sprite_path}")
            
        # Resize to target size
        image = cv2.resize(image, self.target_size)
        
        # Normalize to [0, 1]
        image = image.astype(np.float32) / 255.0
        
        # Store metadata
        self.metadata['original_path'] = sprite_path
        self.metadata['size'] = self.target_size
        
        return image
        
    def decode(self, representation: np.ndarray) -> np.ndarray:
        """Decode normalized array back to image"""
        # Denormalize
        image = (representation * 255.0).astype(np.uint8)
        return image


class LevelRepresentation(ContentRepresentation):
    """Representation for level/map content"""
    
    def __init__(self, tile_vocab: Optional[Dict[str, int]] = None):
        super().__init__("level")
        self.tile_vocab = tile_vocab or {
            'empty': 0, 'ground': 1, 'brick': 2, 'pipe': 3, 
            'enemy': 4, 'coin': 5, 'platform': 6, 'player_spawn': 7
        }
        self.reverse_vocab = {v: k for k, v in self.tile_vocab.items()}
        
    def encode(self, level_data: List[List[str]]) -> np.ndarray:
        """Encode 2D level layout to integer array"""
        height, width = len(level_data), len(level_data[0])
        encoded = np.zeros((height, width), dtype=np.int32)
        
        for i, row in enumerate(level_data):
            for j, tile in enumerate(row):
                encoded[i, j] = self.tile_vocab.get(tile, 0)
                
        self.metadata['dimensions'] = (height, width)
        self.metadata['vocab_size'] = len(self.tile_vocab)
        
        return encoded
        
    def decode(self, representation: np.ndarray) -> List[List[str]]:
        """Decode integer array back to level layout"""
        height, width = representation.shape
        level = []
        
        for i in range(height):
            row = []
            for j in range(width):
                tile_id = int(representation[i, j])
                tile_name = self.reverse_vocab.get(tile_id, 'empty')
                row.append(tile_name)
            level.append(row)
            
        return level


class SequenceRepresentation(ContentRepresentation):
    """Representation for sequential content (stories, card text, etc.)"""
    
    def __init__(self, vocab: Optional[Dict[str, int]] = None, max_length: int = 128):
        super().__init__("sequence")
        self.vocab = vocab or {}
        self.reverse_vocab = {v: k for k, v in self.vocab.items()}
        self.max_length = max_length
        self.pad_token = '<PAD>'
        self.start_token = '<START>'
        self.end_token = '<END>'
        self.unk_token = '<UNK>'
        
        # Add special tokens to vocab
        special_tokens = [self.pad_token, self.start_token, self.end_token, self.unk_token]
        for token in special_tokens:
            if token not in self.vocab:
                self.vocab[token] = len(self.vocab)
                
        self.reverse_vocab = {v: k for k, v in self.vocab.items()}
        
    def build_vocab(self, texts: List[str]):
        """Build vocabulary from text corpus"""
        word_counts = Counter()
        
        for text in texts:
            words = text.lower().split()
            word_counts.update(words)
            
        # Add words to vocab (keeping special tokens)
        for word, _ in word_counts.most_common():
            if word not in self.vocab:
                self.vocab[word] = len(self.vocab)
                
        self.reverse_vocab = {v: k for k, v in self.vocab.items()}
        logger.info(f"Built vocabulary with {len(self.vocab)} tokens")
        
    def encode(self, text: str) -> np.ndarray:
        """Encode text to token sequence"""
        words = [self.start_token] + text.lower().split() + [self.end_token]
        
        # Convert to token IDs
        token_ids = []
        for word in words:
            token_id = self.vocab.get(word, self.vocab[self.unk_token])
            token_ids.append(token_id)
            
        # Pad or truncate to max_length
        if len(token_ids) > self.max_length:
            token_ids = token_ids[:self.max_length]
        else:
            token_ids.extend([self.vocab[self.pad_token]] * (self.max_length - len(token_ids)))
            
        return np.array(token_ids, dtype=np.int32)
        
    def decode(self, representation: np.ndarray) -> str:
        """Decode token sequence back to text"""
        tokens = []
        
        for token_id in representation:
            token = self.reverse_vocab.get(int(token_id), self.unk_token)
            if token == self.pad_token:
                break
            if token not in [self.start_token, self.end_token]:
                tokens.append(token)
                
        return ' '.join(tokens)


class PCGMLAutoEncoder(nn.Module):
    """Autoencoder for content compression and generation"""
    
    def __init__(self, input_dim: int, latent_dim: int = 64, hidden_dims: List[int] = None):
        super().__init__()
        
        if hidden_dims is None:
            hidden_dims = [256, 128]
            
        self.input_dim = input_dim
        self.latent_dim = latent_dim
        
        # Encoder
        encoder_layers = []
        prev_dim = input_dim
        
        for hidden_dim in hidden_dims:
            encoder_layers.extend([
                nn.Linear(prev_dim, hidden_dim),
                nn.ReLU(),
                nn.Dropout(0.2)
            ])
            prev_dim = hidden_dim
            
        encoder_layers.append(nn.Linear(prev_dim, latent_dim))
        self.encoder = nn.Sequential(*encoder_layers)
        
        # Decoder
        decoder_layers = []
        prev_dim = latent_dim
        
        for hidden_dim in reversed(hidden_dims):
            decoder_layers.extend([
                nn.Linear(prev_dim, hidden_dim),
                nn.ReLU(),
                nn.Dropout(0.2)
            ])
            prev_dim = hidden_dim
            
        decoder_layers.append(nn.Linear(prev_dim, input_dim))
        decoder_layers.append(nn.Sigmoid())  # For normalized data
        self.decoder = nn.Sequential(*decoder_layers)
        
    def encode(self, x: torch.Tensor) -> torch.Tensor:
        """Encode input to latent space"""
        return self.encoder(x)
        
    def decode(self, z: torch.Tensor) -> torch.Tensor:
        """Decode from latent space"""
        return self.decoder(z)
        
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """Forward pass through autoencoder"""
        z = self.encode(x)
        x_recon = self.decode(z)
        return x_recon, z


class PCGMLLSTMGenerator(nn.Module):
    """LSTM-based sequence generator for levels and text"""
    
    def __init__(self, vocab_size: int, embedding_dim: int = 128, 
                 hidden_dim: int = 256, num_layers: int = 2, dropout: float = 0.2):
        super().__init__()
        
        self.vocab_size = vocab_size
        self.embedding_dim = embedding_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        
        self.embedding = nn.Embedding(vocab_size, embedding_dim)
        self.lstm = nn.LSTM(embedding_dim, hidden_dim, num_layers, 
                           dropout=dropout, batch_first=True)
        self.output_projection = nn.Linear(hidden_dim, vocab_size)
        self.dropout = nn.Dropout(dropout)
        
    def forward(self, input_ids: torch.Tensor, 
                hidden: Optional[Tuple[torch.Tensor, torch.Tensor]] = None) -> Dict[str, torch.Tensor]:
        """Forward pass through LSTM generator"""
        
        # Embedding
        embedded = self.embedding(input_ids)
        embedded = self.dropout(embedded)
        
        # LSTM
        lstm_out, hidden = self.lstm(embedded, hidden)
        lstm_out = self.dropout(lstm_out)
        
        # Output projection
        logits = self.output_projection(lstm_out)
        
        return {
            'logits': logits,
            'hidden': hidden,
            'last_hidden': lstm_out[:, -1, :]  # Last timestep hidden state
        }
        
    def generate(self, start_tokens: torch.Tensor, max_length: int = 100, 
                temperature: float = 1.0, top_k: int = 0) -> torch.Tensor:
        """Generate sequence using trained model"""
        
        self.eval()
        with torch.no_grad():
            batch_size = start_tokens.size(0)
            generated = start_tokens.clone()
            hidden = None
            
            for _ in range(max_length):
                # Forward pass
                outputs = self.forward(generated, hidden)
                hidden = outputs['hidden']
                
                # Get next token logits
                next_logits = outputs['logits'][:, -1, :] / temperature
                
                # Apply top-k filtering
                if top_k > 0:
                    top_k_logits, top_k_indices = torch.topk(next_logits, top_k)
                    next_logits = torch.full_like(next_logits, float('-inf'))
                    next_logits.scatter_(1, top_k_indices, top_k_logits)
                
                # Sample next token
                probs = F.softmax(next_logits, dim=-1)
                next_token = torch.multinomial(probs, 1)
                
                # Append to generated sequence
                generated = torch.cat([generated, next_token], dim=1)
                
        return generated


class MarkovContentGenerator:
    """N-gram and Multi-dimensional Markov Chain generator"""
    
    def __init__(self, n: int = 3, smoothing: float = 0.01):
        self.n = n
        self.smoothing = smoothing
        self.transitions = defaultdict(Counter)
        self.vocab = set()
        
    def train(self, sequences: List[List[Any]]):
        """Train Markov model on sequences"""
        
        for sequence in sequences:
            # Add sequence tokens to vocab
            self.vocab.update(sequence)
            
            # Create n-grams
            for i in range(len(sequence) - self.n + 1):
                context = tuple(sequence[i:i + self.n - 1])
                next_token = sequence[i + self.n - 1]
                self.transitions[context][next_token] += 1
                
        logger.info(f"Trained Markov model with {len(self.transitions)} contexts")
        
    def generate(self, start_context: Optional[Tuple] = None, 
                max_length: int = 100) -> List[Any]:
        """Generate sequence using Markov model"""
        
        if start_context is None:
            # Random starting context
            start_context = tuple(np.random.choice(list(self.vocab), self.n - 1))
            
        generated = list(start_context)
        context = start_context
        
        for _ in range(max_length):
            if context not in self.transitions:
                # Fallback to random token
                next_token = np.random.choice(list(self.vocab))
            else:
                # Sample from transition distribution
                candidates = list(self.transitions[context].keys())
                weights = [self.transitions[context][c] + self.smoothing for c in candidates]
                weights = np.array(weights) / sum(weights)
                
                next_token = np.random.choice(candidates, p=weights)
                
            generated.append(next_token)
            
            # Update context
            context = tuple(generated[-(self.n - 1):])
            
        return generated


class MatrixFactorizationGenerator:
    """Matrix factorization for content analysis and generation"""
    
    def __init__(self, n_components: int = 50, alpha: float = 0.1, 
                 l1_ratio: float = 0.5):
        self.n_components = n_components
        self.alpha = alpha
        self.l1_ratio = l1_ratio
        self.model = NMF(n_components=n_components, alpha=alpha, l1_ratio=l1_ratio,
                        random_state=42, max_iter=200)
        self.feature_matrix = None
        self.content_matrix = None
        
    def train(self, content_matrix: np.ndarray):
        """Train matrix factorization model"""
        
        # content_matrix: (n_content, n_features)
        self.content_matrix = content_matrix
        
        # Factorize matrix: X ≈ WH
        self.feature_matrix = self.model.fit_transform(content_matrix)
        
        logger.info(f"Matrix factorization: {content_matrix.shape} -> "
                   f"W: {self.feature_matrix.shape}, H: {self.model.components_.shape}")
        
    def generate_similar(self, content_index: int, n_variations: int = 5) -> np.ndarray:
        """Generate variations of existing content"""
        
        if self.feature_matrix is None:
            raise ValueError("Model not trained yet")
            
        # Get feature representation
        original_features = self.feature_matrix[content_index]
        
        # Add noise to create variations
        variations = []
        for _ in range(n_variations):
            noise = np.random.normal(0, 0.1, original_features.shape)
            noisy_features = np.maximum(0, original_features + noise)  # Keep non-negative
            
            # Reconstruct content
            reconstructed = self.model.components_.T @ noisy_features
            variations.append(reconstructed)
            
        return np.array(variations)
        
    def interpolate(self, content_idx1: int, content_idx2: int, 
                   alpha: float = 0.5) -> np.ndarray:
        """Interpolate between two pieces of content"""
        
        features1 = self.feature_matrix[content_idx1]
        features2 = self.feature_matrix[content_idx2]
        
        # Linear interpolation in feature space
        interpolated_features = alpha * features1 + (1 - alpha) * features2
        
        # Reconstruct content
        interpolated_content = self.model.components_.T @ interpolated_features
        
        return interpolated_content


class PCGMLFramework:
    """Main PCGML framework coordinating all generation methods"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.representations = {}
        self.generators = {}
        
        # Initialize representations
        self.init_representations()
        
    def init_representations(self):
        """Initialize content representations"""
        
        self.representations['sprite'] = SpriteRepresentation(
            target_size=self.config.get('sprite_size', (32, 32))
        )
        
        self.representations['level'] = LevelRepresentation(
            tile_vocab=self.config.get('tile_vocab')
        )
        
        self.representations['sequence'] = SequenceRepresentation(
            max_length=self.config.get('max_sequence_length', 128)
        )
        
    def add_autoencoder_generator(self, content_type: str, input_dim: int, 
                                 latent_dim: int = 64) -> str:
        """Add autoencoder generator for content type"""
        
        generator_id = f"autoencoder_{content_type}"
        self.generators[generator_id] = PCGMLAutoEncoder(
            input_dim=input_dim,
            latent_dim=latent_dim
        )
        
        logger.info(f"Added autoencoder generator: {generator_id}")
        return generator_id
        
    def add_lstm_generator(self, content_type: str, vocab_size: int) -> str:
        """Add LSTM generator for sequential content"""
        
        generator_id = f"lstm_{content_type}"
        self.generators[generator_id] = PCGMLLSTMGenerator(
            vocab_size=vocab_size,
            embedding_dim=self.config.get('embedding_dim', 128),
            hidden_dim=self.config.get('hidden_dim', 256)
        )
        
        logger.info(f"Added LSTM generator: {generator_id}")
        return generator_id
        
    def add_markov_generator(self, content_type: str, n: int = 3) -> str:
        """Add Markov chain generator"""
        
        generator_id = f"markov_{content_type}_n{n}"
        self.generators[generator_id] = MarkovContentGenerator(n=n)
        
        logger.info(f"Added Markov generator: {generator_id}")
        return generator_id
        
    def add_matrix_factorization_generator(self, content_type: str, 
                                         n_components: int = 50) -> str:
        """Add matrix factorization generator"""
        
        generator_id = f"matrix_fact_{content_type}"
        self.generators[generator_id] = MatrixFactorizationGenerator(
            n_components=n_components
        )
        
        logger.info(f"Added matrix factorization generator: {generator_id}")
        return generator_id
        
    def get_generator(self, generator_id: str):
        """Get generator by ID"""
        
        if generator_id not in self.generators:
            raise ValueError(f"Generator not found: {generator_id}")
            
        return self.generators[generator_id]
        
    def list_generators(self) -> List[str]:
        """List all available generators"""
        return list(self.generators.keys())
        
    def get_representation(self, content_type: str) -> ContentRepresentation:
        """Get content representation by type"""
        
        if content_type not in self.representations:
            raise ValueError(f"Representation not found: {content_type}")
            
        return self.representations[content_type]
        
    def save_framework(self, save_path: str):
        """Save entire framework state"""
        
        save_dir = Path(save_path)
        save_dir.mkdir(parents=True, exist_ok=True)
        
        # Save config
        with open(save_dir / 'config.json', 'w') as f:
            json.dump(self.config, f, indent=2)
            
        # Save generators
        for generator_id, generator in self.generators.items():
            if hasattr(generator, 'state_dict'):  # PyTorch models
                torch.save(generator.state_dict(), save_dir / f'{generator_id}.pth')
            else:  # Other models
                with open(save_dir / f'{generator_id}.pkl', 'wb') as f:
                    pickle.dump(generator, f)
                    
        # Save representations
        with open(save_dir / 'representations.pkl', 'wb') as f:
            pickle.dump(self.representations, f)
            
        logger.info(f"Framework saved to {save_path}")
        
    def load_framework(self, load_path: str):
        """Load framework state"""
        
        load_dir = Path(load_path)
        
        # Load config
        with open(load_dir / 'config.json', 'r') as f:
            self.config = json.load(f)
            
        # Load representations
        with open(load_dir / 'representations.pkl', 'rb') as f:
            self.representations = pickle.load(f)
            
        # Load generators
        self.generators = {}
        for model_file in load_dir.glob('*.pth'):
            generator_id = model_file.stem
            # Need to recreate generator with proper architecture
            # This is simplified - in practice would need to store architecture info
            
        for model_file in load_dir.glob('*.pkl'):
            if model_file.name != 'representations.pkl':
                generator_id = model_file.stem
                with open(model_file, 'rb') as f:
                    self.generators[generator_id] = pickle.load(f)
                    
        logger.info(f"Framework loaded from {load_path}")


def create_default_pcgml_config() -> Dict[str, Any]:
    """Create default PCGML configuration"""
    
    return {
        'sprite_size': (32, 32),
        'max_sequence_length': 128,
        'embedding_dim': 128,
        'hidden_dim': 256,
        'latent_dim': 64,
        'learning_rate': 0.001,
        'batch_size': 32,
        'epochs': 100,
        'device': 'cuda' if torch.cuda.is_available() else 'cpu',
        'tile_vocab': {
            'empty': 0, 'ground': 1, 'brick': 2, 'pipe': 3,
            'enemy': 4, 'coin': 5, 'platform': 6, 'player_spawn': 7,
            'wall': 8, 'door': 9, 'key': 10, 'hazard': 11
        }
    }


if __name__ == "__main__":
    # Example usage
    config = create_default_pcgml_config()
    framework = PCGMLFramework(config)
    
    # Add different types of generators
    framework.add_autoencoder_generator('sprite', input_dim=32*32*3)
    framework.add_lstm_generator('level', vocab_size=len(config['tile_vocab']))
    framework.add_markov_generator('level', n=3)
    framework.add_matrix_factorization_generator('sprite')
    
    print("PCGML Framework initialized with generators:")
    for generator_id in framework.list_generators():
        print(f"  - {generator_id}")