"""
PCGML LSTM Level Generation System
Advanced LSTM implementations for level, map, and sequential game content generation.

This module provides specialized LSTM architectures for generating various types of
sequential game content including platformer levels, RPG maps, and interactive fiction.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
from typing import Dict, List, Tuple, Optional, Any, Union
import logging
from pathlib import Path
import json
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import pickle

# Project imports
from pcgml_core import PCGMLLSTMGenerator, LevelRepresentation, SequenceRepresentation
from pcgml_data_pipeline import PCGMLDataPipeline, ContentType

logger = logging.getLogger(__name__)


class MultiLayerLSTMGenerator(nn.Module):
    """Multi-layer LSTM with attention for complex level generation"""
    
    def __init__(self, vocab_size: int, embedding_dim: int = 128, 
                 hidden_dim: int = 256, num_layers: int = 3, 
                 dropout: float = 0.3, use_attention: bool = True):
        super().__init__()
        
        self.vocab_size = vocab_size
        self.embedding_dim = embedding_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        self.use_attention = use_attention
        
        # Embedding layer with learned positional encoding
        self.embedding = nn.Embedding(vocab_size, embedding_dim)
        self.positional_encoding = nn.Parameter(torch.randn(1000, embedding_dim) * 0.1)
        
        # LSTM layers
        self.lstm = nn.LSTM(
            embedding_dim, hidden_dim, num_layers,
            batch_first=True, dropout=dropout, bidirectional=False
        )
        
        # Attention mechanism
        if use_attention:
            self.attention = nn.MultiheadAttention(
                hidden_dim, num_heads=8, dropout=dropout, batch_first=True
            )
            self.attention_norm = nn.LayerNorm(hidden_dim)
            
        # Output layers
        self.output_norm = nn.LayerNorm(hidden_dim)
        self.output_projection = nn.Linear(hidden_dim, vocab_size)
        self.dropout = nn.Dropout(dropout)
        
    def add_positional_encoding(self, embedded: torch.Tensor) -> torch.Tensor:
        """Add positional encoding to embeddings"""
        seq_len = embedded.size(1)
        pos_enc = self.positional_encoding[:seq_len].unsqueeze(0)
        return embedded + pos_enc
        
    def forward(self, input_ids: torch.Tensor, 
                hidden: Optional[Tuple[torch.Tensor, torch.Tensor]] = None,
                return_attention: bool = False) -> Dict[str, torch.Tensor]:
        """Forward pass through multi-layer LSTM"""
        
        # Embedding with positional encoding
        embedded = self.embedding(input_ids)
        embedded = self.add_positional_encoding(embedded)
        embedded = self.dropout(embedded)
        
        # LSTM processing
        lstm_out, hidden = self.lstm(embedded, hidden)
        lstm_out = self.dropout(lstm_out)
        
        # Self-attention (optional)
        attention_weights = None
        if self.use_attention:
            attended, attention_weights = self.attention(lstm_out, lstm_out, lstm_out)
            lstm_out = self.attention_norm(lstm_out + attended)
            
        # Output projection
        lstm_out = self.output_norm(lstm_out)
        logits = self.output_projection(lstm_out)
        
        outputs = {
            'logits': logits,
            'hidden': hidden,
            'last_hidden': lstm_out[:, -1, :]
        }
        
        if return_attention and attention_weights is not None:
            outputs['attention_weights'] = attention_weights
            
        return outputs
        
    def generate_with_beam_search(self, start_tokens: torch.Tensor, 
                                 max_length: int = 100, beam_width: int = 5,
                                 temperature: float = 1.0) -> List[Tuple[torch.Tensor, float]]:
        """Generate sequences using beam search"""
        
        self.eval()
        device = start_tokens.device
        batch_size = start_tokens.size(0)
        
        # Initialize beams
        beams = [(start_tokens[0], 0.0, None)]  # (sequence, score, hidden)
        
        with torch.no_grad():
            for step in range(max_length):
                new_beams = []
                
                for sequence, score, hidden in beams:
                    if sequence.size(0) >= max_length:
                        new_beams.append((sequence, score, hidden))
                        continue
                        
                    # Forward pass
                    input_seq = sequence.unsqueeze(0)
                    outputs = self.forward(input_seq, hidden)
                    hidden = outputs['hidden']
                    
                    # Get next token probabilities
                    next_logits = outputs['logits'][0, -1, :] / temperature
                    next_probs = F.softmax(next_logits, dim=-1)
                    
                    # Get top-k candidates
                    top_probs, top_indices = torch.topk(next_probs, beam_width)
                    
                    for prob, token_id in zip(top_probs, top_indices):
                        new_sequence = torch.cat([sequence, token_id.unsqueeze(0)])
                        new_score = score + torch.log(prob).item()
                        new_beams.append((new_sequence, new_score, hidden))
                        
                # Keep top beams
                new_beams.sort(key=lambda x: x[1], reverse=True)
                beams = new_beams[:beam_width]
                
        return [(seq, score) for seq, score, _ in beams]


class HierarchicalLSTMGenerator(nn.Module):
    """Hierarchical LSTM for generating levels with multiple scales"""
    
    def __init__(self, vocab_size: int, embedding_dim: int = 128,
                 chunk_hidden_dim: int = 256, level_hidden_dim: int = 512,
                 chunk_size: int = 16):
        super().__init__()
        
        self.vocab_size = vocab_size
        self.chunk_size = chunk_size
        
        # Shared embedding
        self.embedding = nn.Embedding(vocab_size, embedding_dim)
        
        # Chunk-level LSTM (processes small segments)
        self.chunk_lstm = nn.LSTM(
            embedding_dim, chunk_hidden_dim, batch_first=True
        )
        
        # Level-level LSTM (processes chunk representations)
        self.level_lstm = nn.LSTM(
            chunk_hidden_dim, level_hidden_dim, batch_first=True
        )
        
        # Output projection
        self.chunk_projection = nn.Linear(chunk_hidden_dim, vocab_size)
        self.level_projection = nn.Linear(level_hidden_dim, chunk_hidden_dim)
        
    def forward(self, input_ids: torch.Tensor) -> Dict[str, torch.Tensor]:
        """Forward pass through hierarchical LSTM"""
        
        batch_size, seq_len = input_ids.shape
        
        # Embedding
        embedded = self.embedding(input_ids)
        
        # Process in chunks
        chunk_outputs = []
        chunk_representations = []
        
        for i in range(0, seq_len, self.chunk_size):
            chunk_end = min(i + self.chunk_size, seq_len)
            chunk = embedded[:, i:chunk_end, :]
            
            # Chunk-level processing
            chunk_out, _ = self.chunk_lstm(chunk)
            chunk_outputs.append(chunk_out)
            
            # Use last hidden state as chunk representation
            chunk_representations.append(chunk_out[:, -1, :])
            
        # Level-level processing
        chunk_repr_tensor = torch.stack(chunk_representations, dim=1)
        level_out, _ = self.level_lstm(chunk_repr_tensor)
        
        # Combine outputs
        combined_outputs = []
        for i, chunk_out in enumerate(chunk_outputs):
            if i < level_out.size(1):
                # Mix chunk and level information
                level_info = self.level_projection(level_out[:, i, :]).unsqueeze(1)
                enhanced_chunk = chunk_out + level_info
            else:
                enhanced_chunk = chunk_out
                
            combined_outputs.append(enhanced_chunk)
            
        # Concatenate all chunks
        full_output = torch.cat(combined_outputs, dim=1)
        
        # Final projection
        logits = self.chunk_projection(full_output)
        
        return {
            'logits': logits,
            'chunk_representations': chunk_repr_tensor,
            'level_representations': level_out
        }


class ConditionalLSTMGenerator(nn.Module):
    """LSTM generator with conditioning on level properties"""
    
    def __init__(self, vocab_size: int, condition_dim: int,
                 embedding_dim: int = 128, hidden_dim: int = 256,
                 num_layers: int = 2):
        super().__init__()
        
        self.vocab_size = vocab_size
        self.condition_dim = condition_dim
        
        # Embedding
        self.embedding = nn.Embedding(vocab_size, embedding_dim)
        
        # Condition processing
        self.condition_projection = nn.Linear(condition_dim, embedding_dim)
        
        # LSTM with conditioning
        self.lstm = nn.LSTM(
            embedding_dim * 2, hidden_dim, num_layers, batch_first=True
        )
        
        # Output
        self.output_projection = nn.Linear(hidden_dim, vocab_size)
        
    def forward(self, input_ids: torch.Tensor, 
                conditions: torch.Tensor) -> Dict[str, torch.Tensor]:
        """Forward pass with conditioning"""
        
        # Embedding
        embedded = self.embedding(input_ids)
        
        # Process conditions
        condition_emb = self.condition_projection(conditions)
        
        # Broadcast condition to all time steps
        seq_len = embedded.size(1)
        condition_broadcast = condition_emb.unsqueeze(1).expand(-1, seq_len, -1)
        
        # Concatenate embedding and condition
        combined_input = torch.cat([embedded, condition_broadcast], dim=-1)
        
        # LSTM processing
        lstm_out, hidden = self.lstm(combined_input)
        
        # Output projection
        logits = self.output_projection(lstm_out)
        
        return {
            'logits': logits,
            'hidden': hidden
        }


class LevelDataset(Dataset):
    """Dataset for level sequences with optional conditioning"""
    
    def __init__(self, level_data: np.ndarray, conditions: Optional[np.ndarray] = None,
                 sequence_length: int = 128):
        self.level_data = torch.LongTensor(level_data)
        self.conditions = torch.FloatTensor(conditions) if conditions is not None else None
        self.sequence_length = sequence_length
        
    def __len__(self):
        return len(self.level_data)
        
    def __getitem__(self, idx):
        level = self.level_data[idx]
        
        # Ensure sequence length
        if len(level) > self.sequence_length:
            level = level[:self.sequence_length]
        elif len(level) < self.sequence_length:
            # Pad with zeros
            padding = torch.zeros(self.sequence_length - len(level), dtype=torch.long)
            level = torch.cat([level, padding])
            
        # Create input and target sequences
        input_seq = level[:-1]
        target_seq = level[1:]
        
        if self.conditions is not None:
            condition = self.conditions[idx]
            return input_seq, target_seq, condition
        else:
            return input_seq, target_seq


class PCGMLLSTMTrainer:
    """Training system for PCGML LSTM generators"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.device = torch.device(config.get('device', 'cuda' if torch.cuda.is_available() else 'cpu'))
        
        # Training parameters
        self.learning_rate = config.get('learning_rate', 0.001)
        self.batch_size = config.get('batch_size', 32)
        self.epochs = config.get('epochs', 100)
        self.sequence_length = config.get('sequence_length', 128)
        self.grad_clip = config.get('gradient_clipping', 1.0)
        
        # Models and training state
        self.models = {}
        self.optimizers = {}
        self.schedulers = {}
        self.training_history = {}
        
        # Level representation
        self.level_representation = LevelRepresentation(config.get('tile_vocab'))
        
    def add_model(self, model_name: str, model: nn.Module) -> str:
        """Add model to trainer"""
        
        model = model.to(self.device)
        self.models[model_name] = model
        
        # Setup optimizer
        self.optimizers[model_name] = optim.Adam(
            model.parameters(),
            lr=self.learning_rate,
            weight_decay=1e-5
        )
        
        # Setup learning rate scheduler
        self.schedulers[model_name] = optim.lr_scheduler.ReduceLROnPlateau(
            self.optimizers[model_name], mode='min', patience=10, factor=0.5
        )
        
        # Initialize training history
        self.training_history[model_name] = {
            'train_loss': [],
            'val_loss': [],
            'perplexity': [],
            'epoch': []
        }
        
        num_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
        logger.info(f"Added model {model_name} with {num_params:,} trainable parameters")
        
        return model_name
        
    def create_standard_lstm(self, model_name: str, vocab_size: int) -> str:
        """Create standard LSTM generator"""
        
        model = PCGMLLSTMGenerator(
            vocab_size=vocab_size,
            embedding_dim=self.config.get('embedding_dim', 128),
            hidden_dim=self.config.get('hidden_dim', 256),
            num_layers=self.config.get('num_layers', 2),
            dropout=self.config.get('dropout', 0.2)
        )
        
        return self.add_model(model_name, model)
        
    def create_multilayer_lstm(self, model_name: str, vocab_size: int) -> str:
        """Create multi-layer LSTM with attention"""
        
        model = MultiLayerLSTMGenerator(
            vocab_size=vocab_size,
            embedding_dim=self.config.get('embedding_dim', 128),
            hidden_dim=self.config.get('hidden_dim', 256),
            num_layers=self.config.get('num_layers', 3),
            dropout=self.config.get('dropout', 0.3),
            use_attention=self.config.get('use_attention', True)
        )
        
        return self.add_model(model_name, model)
        
    def create_hierarchical_lstm(self, model_name: str, vocab_size: int) -> str:
        """Create hierarchical LSTM generator"""
        
        model = HierarchicalLSTMGenerator(
            vocab_size=vocab_size,
            embedding_dim=self.config.get('embedding_dim', 128),
            chunk_hidden_dim=self.config.get('chunk_hidden_dim', 256),
            level_hidden_dim=self.config.get('level_hidden_dim', 512),
            chunk_size=self.config.get('chunk_size', 16)
        )
        
        return self.add_model(model_name, model)
        
    def create_conditional_lstm(self, model_name: str, vocab_size: int, 
                              condition_dim: int) -> str:
        """Create conditional LSTM generator"""
        
        model = ConditionalLSTMGenerator(
            vocab_size=vocab_size,
            condition_dim=condition_dim,
            embedding_dim=self.config.get('embedding_dim', 128),
            hidden_dim=self.config.get('hidden_dim', 256),
            num_layers=self.config.get('num_layers', 2)
        )
        
        return self.add_model(model_name, model)
        
    def prepare_level_data(self, level_data: List[np.ndarray], 
                          metadata: Optional[List[Dict]] = None) -> Tuple[DataLoader, DataLoader]:
        """Prepare level data for training"""
        
        # Convert 2D levels to 1D sequences
        sequences = []
        conditions = []
        
        for i, level in enumerate(level_data):
            # Flatten 2D level to 1D sequence
            sequence = level.flatten()
            sequences.append(sequence)
            
            # Extract conditions from metadata if available
            if metadata:
                meta = metadata[i]
                condition_vector = np.array([
                    meta.get('density', 0.5),
                    meta.get('enemy_count', 0) / 10.0,  # Normalize
                    meta.get('coin_count', 0) / 20.0,   # Normalize
                    meta.get('entropy', 0.0) / 5.0,     # Normalize
                    meta.get('traversable_ratio', 0.5),
                ])
                conditions.append(condition_vector)
                
        # Convert to arrays
        sequences = np.array(sequences, dtype=object)
        if conditions:
            conditions = np.array(conditions)
        else:
            conditions = None
            
        # Split train/validation
        n_samples = len(sequences)
        n_val = int(n_samples * 0.2)
        n_train = n_samples - n_val
        
        indices = np.random.permutation(n_samples)
        train_indices = indices[:n_train]
        val_indices = indices[n_train:]
        
        # Create datasets
        train_sequences = [sequences[i] for i in train_indices]
        val_sequences = [sequences[i] for i in val_indices]
        
        train_conditions = conditions[train_indices] if conditions is not None else None
        val_conditions = conditions[val_indices] if conditions is not None else None
        
        # Convert to proper arrays for dataset
        max_len = max(len(seq) for seq in sequences)
        train_array = np.zeros((len(train_sequences), max_len), dtype=np.int32)
        val_array = np.zeros((len(val_sequences), max_len), dtype=np.int32)
        
        for i, seq in enumerate(train_sequences):
            train_array[i, :len(seq)] = seq
            
        for i, seq in enumerate(val_sequences):
            val_array[i, :len(seq)] = seq
            
        # Create datasets
        train_dataset = LevelDataset(train_array, train_conditions, self.sequence_length)
        val_dataset = LevelDataset(val_array, val_conditions, self.sequence_length)
        
        # Create data loaders
        train_loader = DataLoader(
            train_dataset, batch_size=self.batch_size, shuffle=True,
            num_workers=2 if self.device.type == 'cuda' else 0
        )
        
        val_loader = DataLoader(
            val_dataset, batch_size=self.batch_size, shuffle=False,
            num_workers=2 if self.device.type == 'cuda' else 0
        )
        
        logger.info(f"Training sequences: {len(train_dataset)}")
        logger.info(f"Validation sequences: {len(val_dataset)}")
        logger.info(f"Sequence length: {self.sequence_length}")
        
        return train_loader, val_loader
        
    def train_model(self, model_name: str, train_loader: DataLoader, 
                   val_loader: DataLoader, model_type: str = 'standard') -> Dict[str, List]:
        """Train LSTM model"""
        
        if model_name not in self.models:
            raise ValueError(f"Model not found: {model_name}")
            
        model = self.models[model_name]
        optimizer = self.optimizers[model_name]
        scheduler = self.schedulers[model_name]
        history = self.training_history[model_name]
        
        logger.info(f"Training {model_name} ({model_type}) for {self.epochs} epochs")
        
        best_val_loss = float('inf')
        
        for epoch in range(self.epochs):
            # Training phase
            model.train()
            train_loss = 0.0
            total_tokens = 0
            
            for batch_data in train_loader:
                if len(batch_data) == 3:  # Conditional model
                    input_seq, target_seq, conditions = batch_data
                    input_seq = input_seq.to(self.device)
                    target_seq = target_seq.to(self.device)
                    conditions = conditions.to(self.device)
                else:  # Standard model
                    input_seq, target_seq = batch_data
                    input_seq = input_seq.to(self.device)
                    target_seq = target_seq.to(self.device)
                    conditions = None
                    
                optimizer.zero_grad()
                
                # Forward pass
                if model_type == 'conditional' and conditions is not None:
                    outputs = model(input_seq, conditions)
                else:
                    outputs = model(input_seq)
                    
                logits = outputs['logits']
                
                # Compute loss
                loss = F.cross_entropy(
                    logits.reshape(-1, logits.size(-1)),
                    target_seq.reshape(-1),
                    ignore_index=0  # Ignore padding tokens
                )
                
                # Backward pass
                loss.backward()
                
                # Gradient clipping
                torch.nn.utils.clip_grad_norm_(model.parameters(), self.grad_clip)
                
                optimizer.step()
                
                train_loss += loss.item()
                total_tokens += (target_seq != 0).sum().item()
                
            train_loss /= len(train_loader)
            
            # Validation phase
            model.eval()
            val_loss = 0.0
            val_tokens = 0
            
            with torch.no_grad():
                for batch_data in val_loader:
                    if len(batch_data) == 3:
                        input_seq, target_seq, conditions = batch_data
                        input_seq = input_seq.to(self.device)
                        target_seq = target_seq.to(self.device)
                        conditions = conditions.to(self.device)
                    else:
                        input_seq, target_seq = batch_data
                        input_seq = input_seq.to(self.device)
                        target_seq = target_seq.to(self.device)
                        conditions = None
                        
                    if model_type == 'conditional' and conditions is not None:
                        outputs = model(input_seq, conditions)
                    else:
                        outputs = model(input_seq)
                        
                    logits = outputs['logits']
                    
                    loss = F.cross_entropy(
                        logits.reshape(-1, logits.size(-1)),
                        target_seq.reshape(-1),
                        ignore_index=0
                    )
                    
                    val_loss += loss.item()
                    val_tokens += (target_seq != 0).sum().item()
                    
            val_loss /= len(val_loader)
            
            # Calculate perplexity
            perplexity = torch.exp(torch.tensor(val_loss)).item()
            
            # Update learning rate
            scheduler.step(val_loss)
            
            # Update history
            history['train_loss'].append(train_loss)
            history['val_loss'].append(val_loss)
            history['perplexity'].append(perplexity)
            history['epoch'].append(epoch)
            
            # Save best model
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                self.save_model(model_name, f"best_{model_name}.pth")
                
            # Progress logging
            if epoch % 10 == 0:
                current_lr = optimizer.param_groups[0]['lr']
                logger.info(f"Epoch {epoch:3d}: Train Loss: {train_loss:.4f}, "
                           f"Val Loss: {val_loss:.4f}, Perplexity: {perplexity:.2f}, "
                           f"LR: {current_lr:.6f}")
                
        logger.info(f"Training complete. Best validation loss: {best_val_loss:.4f}")
        return history
        
    def generate_level(self, model_name: str, start_tokens: Optional[torch.Tensor] = None,
                      conditions: Optional[torch.Tensor] = None,
                      generation_method: str = 'sampling',
                      max_length: int = 200, temperature: float = 1.0,
                      top_k: int = 10, beam_width: int = 5) -> np.ndarray:
        """Generate level using trained model"""
        
        if model_name not in self.models:
            raise ValueError(f"Model not found: {model_name}")
            
        model = self.models[model_name]
        model.eval()
        
        with torch.no_grad():
            if start_tokens is None:
                # Start with ground tile
                start_tokens = torch.tensor([[1]], device=self.device)  # Ground tile
                
            if generation_method == 'beam_search' and hasattr(model, 'generate_with_beam_search'):
                # Use beam search if available
                results = model.generate_with_beam_search(
                    start_tokens, max_length, beam_width, temperature
                )
                generated_sequence = results[0][0]  # Best beam
            else:
                # Standard sampling
                if hasattr(model, 'generate'):
                    generated_sequence = model.generate(
                        start_tokens, max_length, temperature, top_k
                    )
                else:
                    # Manual generation
                    generated_sequence = self._manual_generate(
                        model, start_tokens, conditions, max_length, temperature, top_k
                    )
                    
        # Convert to numpy and reshape to 2D level
        sequence = generated_sequence[0].cpu().numpy()
        
        # Estimate level dimensions (try to make roughly square)
        level_size = int(np.sqrt(len(sequence)))
        if level_size * level_size < len(sequence):
            level_size += 1
            
        # Pad or truncate sequence
        target_size = level_size * level_size
        if len(sequence) < target_size:
            sequence = np.pad(sequence, (0, target_size - len(sequence)), mode='constant')
        else:
            sequence = sequence[:target_size]
            
        # Reshape to 2D
        level_2d = sequence.reshape(level_size, level_size)
        
        return level_2d
        
    def _manual_generate(self, model: nn.Module, start_tokens: torch.Tensor,
                        conditions: Optional[torch.Tensor], max_length: int,
                        temperature: float, top_k: int) -> torch.Tensor:
        """Manual generation for models without generate method"""
        
        generated = start_tokens.clone()
        hidden = None
        
        for _ in range(max_length):
            # Forward pass
            if conditions is not None and isinstance(model, ConditionalLSTMGenerator):
                outputs = model(generated, conditions)
            else:
                outputs = model(generated, hidden)
                
            if 'hidden' in outputs:
                hidden = outputs['hidden']
                
            # Get next token
            logits = outputs['logits'][:, -1, :] / temperature
            
            if top_k > 0:
                top_k_logits, top_k_indices = torch.topk(logits, top_k)
                logits = torch.full_like(logits, float('-inf'))
                logits.scatter_(1, top_k_indices, top_k_logits)
                
            probs = F.softmax(logits, dim=-1)
            next_token = torch.multinomial(probs, 1)
            
            generated = torch.cat([generated, next_token], dim=1)
            
        return generated
        
    def evaluate_generated_levels(self, generated_levels: List[np.ndarray]) -> Dict[str, float]:
        """Evaluate quality of generated levels"""
        
        metrics = {
            'avg_density': 0.0,
            'avg_entropy': 0.0,
            'avg_playable_ratio': 0.0,
            'unique_tile_types': 0.0,
            'structural_consistency': 0.0
        }
        
        if not generated_levels:
            return metrics
            
        densities = []
        entropies = []
        playable_ratios = []
        unique_types = []
        
        for level in generated_levels:
            # Density (non-empty tiles)
            density = np.sum(level > 0) / level.size
            densities.append(density)
            
            # Entropy
            unique, counts = np.unique(level, return_counts=True)
            probs = counts / counts.sum()
            entropy = -np.sum(probs * np.log2(probs + 1e-10))
            entropies.append(entropy)
            
            # Playable ratio (ground + platform tiles)
            ground_tiles = np.sum(level == 1)  # Ground
            platform_tiles = np.sum(level == 6)  # Platform
            playable_ratio = (ground_tiles + platform_tiles) / level.size
            playable_ratios.append(playable_ratio)
            
            # Unique tile types
            unique_types.append(len(unique))
            
        metrics['avg_density'] = np.mean(densities)
        metrics['avg_entropy'] = np.mean(entropies)
        metrics['avg_playable_ratio'] = np.mean(playable_ratios)
        metrics['unique_tile_types'] = np.mean(unique_types)
        
        # Structural consistency (simplified)
        # Check if levels have reasonable structure
        consistency_scores = []
        for level in generated_levels:
            # Check if there's a reasonable amount of ground
            ground_ratio = np.sum(level == 1) / level.size
            # Check if platforms are supported (simplified)
            platform_support = 0.5  # Placeholder
            consistency = min(ground_ratio * 2, 1.0) * platform_support
            consistency_scores.append(consistency)
            
        metrics['structural_consistency'] = np.mean(consistency_scores)
        
        return metrics
        
    def visualize_generated_level(self, level: np.ndarray, title: str = "Generated Level",
                                 save_path: Optional[str] = None):
        """Visualize generated level"""
        
        # Create colormap for tiles
        tile_colors = {
            0: [0, 0, 0],       # Empty - black
            1: [139, 69, 19],   # Ground - brown
            2: [255, 0, 0],     # Brick - red
            3: [0, 255, 0],     # Pipe - green
            4: [255, 0, 255],   # Enemy - magenta
            5: [255, 255, 0],   # Coin - yellow
            6: [128, 128, 128], # Platform - gray
            7: [0, 0, 255],     # Player spawn - blue
        }
        
        # Convert to RGB image
        height, width = level.shape
        rgb_image = np.zeros((height, width, 3), dtype=np.uint8)
        
        for tile_id, color in tile_colors.items():
            mask = level == tile_id
            rgb_image[mask] = color
            
        # Plot
        plt.figure(figsize=(12, 8))
        plt.imshow(rgb_image)
        plt.title(title)
        plt.axis('off')
        
        # Add legend
        legend_elements = []
        tile_names = {
            0: 'Empty', 1: 'Ground', 2: 'Brick', 3: 'Pipe',
            4: 'Enemy', 5: 'Coin', 6: 'Platform', 7: 'Player'
        }
        
        for tile_id, name in tile_names.items():
            if tile_id in tile_colors:
                color = np.array(tile_colors[tile_id]) / 255.0
                legend_elements.append(plt.Rectangle((0, 0), 1, 1, fc=color, label=name))
                
        plt.legend(handles=legend_elements, loc='center left', bbox_to_anchor=(1, 0.5))
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            
        plt.tight_layout()
        plt.show()
        
    def save_model(self, model_name: str, filename: str):
        """Save model state"""
        
        save_dir = Path(self.config.get('save_directory', 'checkpoints/pcgml_lstm'))
        save_dir.mkdir(parents=True, exist_ok=True)
        
        model = self.models[model_name]
        
        torch.save({
            'model_state_dict': model.state_dict(),
            'optimizer_state_dict': self.optimizers[model_name].state_dict(),
            'scheduler_state_dict': self.schedulers[model_name].state_dict(),
            'training_history': self.training_history[model_name],
            'config': self.config,
            'model_type': type(model).__name__
        }, save_dir / filename)
        
        logger.info(f"Model {model_name} saved to {save_dir / filename}")


def create_default_lstm_config() -> Dict[str, Any]:
    """Create default LSTM training configuration"""
    
    return {
        'device': 'cuda' if torch.cuda.is_available() else 'cpu',
        'learning_rate': 0.001,
        'batch_size': 32,
        'epochs': 100,
        'sequence_length': 128,
        'embedding_dim': 128,
        'hidden_dim': 256,
        'num_layers': 2,
        'dropout': 0.2,
        'gradient_clipping': 1.0,
        'use_attention': True,
        'chunk_size': 16,
        'chunk_hidden_dim': 256,
        'level_hidden_dim': 512,
        'save_directory': 'checkpoints/pcgml_lstm',
        'tile_vocab': {
            'empty': 0, 'ground': 1, 'brick': 2, 'pipe': 3,
            'enemy': 4, 'coin': 5, 'platform': 6, 'player_spawn': 7,
            'wall': 8, 'door': 9, 'key': 10, 'hazard': 11
        }
    }


if __name__ == "__main__":
    # Example usage
    config = create_default_lstm_config()
    trainer = PCGMLLSTMTrainer(config)
    
    vocab_size = len(config['tile_vocab'])
    
    # Create different LSTM models
    trainer.create_standard_lstm('basic_level_gen', vocab_size)
    trainer.create_multilayer_lstm('advanced_level_gen', vocab_size)
    trainer.create_hierarchical_lstm('hierarchical_level_gen', vocab_size)
    trainer.create_conditional_lstm('conditional_level_gen', vocab_size, condition_dim=5)
    
    print("PCGML LSTM System initialized")
    print(f"Available models: {list(trainer.models.keys())}")
    print("Ready for training with level datasets")