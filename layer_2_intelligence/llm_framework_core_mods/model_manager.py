"""
Model Manager - Handle model loading, saving, and versioning
"""

import os
import json
import torch
from typing import Optional, Dict, Any
from transformers import AutoModel, AutoTokenizer, AutoConfig
from pathlib import Path


class ModelManager:
    """
    Manages LLM models for the thinking module framework.
    
    Responsibilities:
    - Load pre-trained models (BERT, RoBERTa, DeBERTa)
    - Save/load fine-tuned checkpoints
    - Version tracking
    - Model registry
    """
    
    def __init__(self, models_dir: str = "models", cache_dir: Optional[str] = None):
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(exist_ok=True, parents=True)
        self.cache_dir = cache_dir
        
        self.registry_path = self.models_dir / "model_registry.json"
        self.registry = self._load_registry()
        
    def _load_registry(self) -> Dict[str, Any]:
        """Load model registry from disk"""
        if self.registry_path.exists():
            with open(self.registry_path, 'r') as f:
                return json.load(f)
        return {}
    
    def _save_registry(self):
        """Save model registry to disk"""
        with open(self.registry_path, 'w') as f:
            json.dump(self.registry, f, indent=2)
    
    def load_model(self, model_name: str, task: str = 'classification',
                   from_checkpoint: Optional[str] = None) -> tuple:
        """
        Load a model and tokenizer.
        
        Args:
            model_name: HuggingFace model identifier or local path
            task: Task type (classification, sequence_modeling, etc.)
            from_checkpoint: Load from specific checkpoint
            
        Returns:
            (model, tokenizer)
        """
        if from_checkpoint:
            checkpoint_path = self.models_dir / from_checkpoint
            if not checkpoint_path.exists():
                raise ValueError(f"Checkpoint not found: {checkpoint_path}")
            
            print(f"Loading from checkpoint: {checkpoint_path}")
            model = AutoModel.from_pretrained(checkpoint_path)
            tokenizer = AutoTokenizer.from_pretrained(checkpoint_path)
            
        else:
            print(f"Loading pre-trained model: {model_name}")
            model = AutoModel.from_pretrained(
                model_name,
                cache_dir=self.cache_dir
            )
            tokenizer = AutoTokenizer.from_pretrained(
                model_name,
                cache_dir=self.cache_dir
            )
        
        # Add task-specific head if needed
        if task == 'classification':
            from transformers import AutoModelForSequenceClassification
            if from_checkpoint:
                model = AutoModelForSequenceClassification.from_pretrained(checkpoint_path)
            else:
                model = AutoModelForSequenceClassification.from_pretrained(
                    model_name,
                    num_labels=2,  # Binary classification default
                    cache_dir=self.cache_dir
                )
        
        return model, tokenizer
    
    def save_checkpoint(self, model, tokenizer, checkpoint_name: str,
                       metadata: Optional[Dict] = None):
        """
        Save model checkpoint with metadata.
        
        Args:
            model: Model to save
            tokenizer: Tokenizer to save
            checkpoint_name: Name for this checkpoint
            metadata: Additional metadata (task, metrics, etc.)
        """
        checkpoint_path = self.models_dir / checkpoint_name
        checkpoint_path.mkdir(exist_ok=True, parents=True)
        
        # Save model and tokenizer
        model.save_pretrained(checkpoint_path)
        tokenizer.save_pretrained(checkpoint_path)
        
        # Save metadata
        if metadata:
            metadata_path = checkpoint_path / "metadata.json"
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
        
        # Update registry
        self.registry[checkpoint_name] = {
            'path': str(checkpoint_path),
            'created_at': str(torch.cuda.Event(enable_timing=False)),
            'metadata': metadata or {}
        }
        self._save_registry()
        
        print(f"✓ Checkpoint saved: {checkpoint_path}")
    
    def list_checkpoints(self) -> Dict[str, Any]:
        """List all available checkpoints"""
        return self.registry
    
    def get_checkpoint_info(self, checkpoint_name: str) -> Dict[str, Any]:
        """Get metadata for a specific checkpoint"""
        if checkpoint_name not in self.registry:
            raise ValueError(f"Checkpoint not found: {checkpoint_name}")
        return self.registry[checkpoint_name]
    
    def delete_checkpoint(self, checkpoint_name: str):
        """Delete a checkpoint"""
        if checkpoint_name in self.registry:
            checkpoint_path = Path(self.registry[checkpoint_name]['path'])
            if checkpoint_path.exists():
                import shutil
                shutil.rmtree(checkpoint_path)
            del self.registry[checkpoint_name]
            self._save_registry()
            print(f"✓ Checkpoint deleted: {checkpoint_name}")
        else:
            raise ValueError(f"Checkpoint not found: {checkpoint_name}")
