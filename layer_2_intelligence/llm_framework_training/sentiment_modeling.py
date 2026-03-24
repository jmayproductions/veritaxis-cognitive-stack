"""
Sentiment Modeling Trainer

Fine-tunes models for the HiveMind Thinking Module to:
- Predict user sentiment accurately
- Model interaction patterns (retweets, likes)
- Track consensus formation in social networks
"""

import torch
import numpy as np
from typing import Dict, List, Optional
from ..core.trainer import LLMTrainer
from ..datasets.dataset_loader import DatasetLoader


class SentimentModelingTrainer(LLMTrainer):
    """
    Specialized trainer for sentiment modeling and consensus prediction.
    
    Enhances the HiveMind Thinking Module with:
    - Accurate sentiment classification
    - Interaction pattern prediction
    - Consensus emergence modeling
    """
    
    def __init__(self,
                 model_name: str = 'bert-large-uncased',
                 learning_rate: float = 2e-5,
                 batch_size: int = 32,
                 device: str = 'cuda',
                 use_wandb: bool = False):
        """Initialize sentiment modeling trainer"""
        super().__init__(
            model_name=model_name,
            task='classification',
            num_labels=3,  # Negative, neutral, positive
            learning_rate=learning_rate,
            batch_size=batch_size,
            device=device,
            use_wandb=use_wandb
        )
        
        print("💬 Sentiment Modeling Trainer initialized")
        print("  Model: BERT-large")
        print("  Task: 3-class sentiment classification")
    
    def train_on_twitter(self, epochs: int = 5):
        """
        Train on Twitter Sentiment140 dataset.
        
        Args:
            epochs: Number of training epochs
        """
        print("\n📊 Loading Twitter Sentiment140 dataset...")
        loader = DatasetLoader()
        
        train_data = loader.load_dataset('twitter_sentiment140', split='train', limit=10000)
        val_data = loader.load_dataset('twitter_sentiment140', split='val', limit=2000)
        
        # Prepare datasets
        train_dataset = self.prepare_data(
            train_data['texts'],
            train_data['labels']
        )
        
        val_dataset = self.prepare_data(
            val_data['texts'],
            val_data['labels']
        )
        
        # Train
        print("\n🚀 Training sentiment model on Twitter data...")
        self.train(
            train_dataset,
            val_dataset,
            epochs=epochs
        )
        
        # Evaluate
        print("\n📈 Final evaluation on Twitter sentiment:")
        metrics = self.evaluate(val_dataset)
        
        print(f"  Accuracy: {metrics['eval/accuracy']:.4f}")
        print(f"  Precision: {metrics['eval/precision']:.4f}")
        print(f"  Recall: {metrics['eval/recall']:.4f}")
        print(f"  F1: {metrics['eval/f1']:.4f}")
        
        return metrics
    
    def train_on_reddit(self, epochs: int = 5):
        """
        Train on Reddit Pushshift dataset.
        
        Args:
            epochs: Number of training epochs
        """
        print("\n📊 Loading Reddit Pushshift dataset...")
        loader = DatasetLoader()
        
        train_data = loader.load_dataset('reddit_pushshift', split='train', limit=10000)
        val_data = loader.load_dataset('reddit_pushshift', split='val', limit=2000)
        
        # Prepare datasets
        train_dataset = self.prepare_data(
            train_data['texts'],
            train_data['labels']
        )
        
        val_dataset = self.prepare_data(
            val_data['texts'],
            val_data['labels']
        )
        
        # Train
        print("\n🚀 Training sentiment model on Reddit data...")
        self.train(
            train_dataset,
            val_dataset,
            epochs=epochs
        )
        
        # Evaluate
        print("\n📈 Final evaluation on Reddit sentiment:")
        metrics = self.evaluate(val_dataset)
        
        print(f"  Accuracy: {metrics['eval/accuracy']:.4f}")
        print(f"  F1: {metrics['eval/f1']:.4f}")
        
        return metrics
    
    def predict_sentiment_distribution(self, texts: List[str]) -> np.ndarray:
        """
        Predict sentiment distribution for texts.
        
        Args:
            texts: Input texts
            
        Returns:
            Array of shape (n_texts, 3) with [neg, neutral, pos] probabilities
        """
        return self.predict(texts, return_probabilities=True)
    
    def analyze_consensus(self, texts: List[str]) -> Dict[str, any]:
        """
        Analyze consensus in a collection of texts.
        
        Args:
            texts: Collection of texts (e.g., tweets on a topic)
            
        Returns:
            Consensus analysis
        """
        sentiments = self.predict_sentiment_distribution(texts)
        
        # Aggregate sentiment
        avg_sentiment = sentiments.mean(axis=0)
        sentiment_variance = sentiments.var(axis=0)
        
        # Determine consensus strength
        max_sentiment_ratio = avg_sentiment.max()
        consensus_strength = max_sentiment_ratio - (1.0 / 3.0)  # Above uniform
        
        # Dominant sentiment
        sentiment_labels = ['negative', 'neutral', 'positive']
        dominant_sentiment = sentiment_labels[np.argmax(avg_sentiment)]
        
        return {
            'sentiment_distribution': {
                'negative': float(avg_sentiment[0]),
                'neutral': float(avg_sentiment[1]),
                'positive': float(avg_sentiment[2])
            },
            'consensus_strength': float(consensus_strength),
            'dominant_sentiment': dominant_sentiment,
            'polarization': float(sentiment_variance.sum()),
            'num_texts': len(texts)
        }
    
    def track_sentiment_shift(self, 
                             time_series_texts: List[List[str]],
                             time_labels: List[str]) -> Dict[str, any]:
        """
        Track sentiment shifts over time.
        
        Args:
            time_series_texts: List of text collections at different times
            time_labels: Labels for each time point (e.g., dates)
            
        Returns:
            Sentiment trajectory analysis
        """
        trajectory = []
        
        for texts, time_label in zip(time_series_texts, time_labels):
            consensus = self.analyze_consensus(texts)
            consensus['time'] = time_label
            trajectory.append(consensus)
        
        # Detect sentiment shifts
        shifts = []
        for i in range(1, len(trajectory)):
            prev = trajectory[i-1]
            curr = trajectory[i]
            
            if prev['dominant_sentiment'] != curr['dominant_sentiment']:
                shifts.append({
                    'from_time': prev['time'],
                    'to_time': curr['time'],
                    'from_sentiment': prev['dominant_sentiment'],
                    'to_sentiment': curr['dominant_sentiment'],
                    'magnitude': abs(
                        prev['consensus_strength'] - curr['consensus_strength']
                    )
                })
        
        return {
            'trajectory': trajectory,
            'shifts': shifts,
            'num_shifts': len(shifts)
        }
    
    def model_viral_potential(self, text: str) -> Dict[str, float]:
        """
        Model viral potential of a text based on sentiment.
        
        Args:
            text: Input text
            
        Returns:
            Viral potential metrics
        """
        sentiment_probs = self.predict_sentiment_distribution([text])[0]
        
        # Strong emotions (very positive or negative) have higher viral potential
        emotional_intensity = abs(sentiment_probs[0] - sentiment_probs[2])
        
        # Avoid neutral content
        neutral_penalty = sentiment_probs[1]
        
        viral_score = emotional_intensity * (1 - neutral_penalty)
        
        return {
            'viral_score': float(viral_score),
            'emotional_intensity': float(emotional_intensity),
            'sentiment': {
                'negative': float(sentiment_probs[0]),
                'neutral': float(sentiment_probs[1]),
                'positive': float(sentiment_probs[2])
            }
        }


def train_sentiment_model(output_dir: str = 'models/sentiment_model',
                         epochs: int = 5,
                         use_wandb: bool = False):
    """
    Complete pipeline to train sentiment modeling for HiveMind module.
    
    Args:
        output_dir: Directory to save model
        epochs: Training epochs
        use_wandb: Use Weights & Biases logging
    """
    print("="*80)
    print("SENTIMENT MODELING TRAINING PIPELINE")
    print("="*80)
    
    # Initialize trainer
    trainer = SentimentModelingTrainer(
        model_name='bert-large-uncased',
        learning_rate=2e-5,
        batch_size=32,
        use_wandb=use_wandb
    )
    
    # Train on Twitter
    print("\n" + "="*80)
    print("PHASE 1: Twitter Sentiment Training")
    print("="*80)
    twitter_metrics = trainer.train_on_twitter(epochs=epochs)
    
    # Save Twitter model
    from ..core.model_manager import ModelManager
    manager = ModelManager()
    manager.save_checkpoint(
        trainer.model,
        trainer.tokenizer,
        f"{output_dir}/twitter_sentiment",
        metadata={
            'task': 'sentiment_classification',
            'dataset': 'twitter_sentiment140',
            'metrics': twitter_metrics
        }
    )
    
    # Train on Reddit
    print("\n" + "="*80)
    print("PHASE 2: Reddit Sentiment Training")
    print("="*80)
    
    # Re-initialize for Reddit
    trainer = SentimentModelingTrainer(
        model_name='bert-large-uncased',
        learning_rate=2e-5,
        batch_size=32,
        use_wandb=use_wandb
    )
    
    reddit_metrics = trainer.train_on_reddit(epochs=epochs)
    
    # Save Reddit model
    manager.save_checkpoint(
        trainer.model,
        trainer.tokenizer,
        f"{output_dir}/reddit_sentiment",
        metadata={
            'task': 'sentiment_classification',
            'dataset': 'reddit_pushshift',
            'metrics': reddit_metrics
        }
    )
    
    print("\n" + "="*80)
    print("✅ SENTIMENT MODELING TRAINING COMPLETE")
    print("="*80)
    print(f"\nModels saved to: {output_dir}")
    print(f"  • twitter_sentiment/ - Twitter sentiment classifier")
    print(f"  • reddit_sentiment/ - Reddit sentiment classifier")
    
    return {
        'twitter': twitter_metrics,
        'reddit': reddit_metrics
    }
