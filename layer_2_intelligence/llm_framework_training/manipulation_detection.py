"""
Manipulation Detection Trainer

Fine-tunes models for the Adversarial Thinking Module to detect:
- Bot-driven content
- Coordinated inauthentic behavior
- Algorithmic manipulation
- Propaganda patterns
"""

import torch
import numpy as np
from typing import Dict, List, Optional
from ..core.trainer import LLMTrainer
from ..datasets.dataset_loader import DatasetLoader


class ManipulationDetectionTrainer(LLMTrainer):
    """
    Specialized trainer for manipulation detection.
    
    Enhances the Adversarial Thinking Module with:
    - Bot vs human classification
    - Fake news detection
    - Manipulation pattern recognition
    """
    
    def __init__(self,
                 model_name: str = 'roberta-large',
                 learning_rate: float = 1e-5,
                 batch_size: int = 32,
                 device: str = 'cuda',
                 use_wandb: bool = False):
        """
        Initialize manipulation detection trainer.
        
        Uses RoBERTa-large for better manipulation pattern detection.
        """
        super().__init__(
            model_name=model_name,
            task='classification',
            num_labels=2,  # Binary: manipulated vs authentic
            learning_rate=learning_rate,
            batch_size=batch_size,
            device=device,
            use_wandb=use_wandb
        )
        
        print("🔍 Manipulation Detection Trainer initialized")
        print("  Model: RoBERTa-large")
        print("  Task: Bot/manipulation detection")
    
    def train_on_botometer(self, epochs: int = 5):
        """
        Train on Botometer dataset for bot detection.
        
        Args:
            epochs: Number of training epochs
        """
        print("\n📊 Loading Botometer dataset...")
        loader = DatasetLoader()
        
        train_data = loader.load_dataset('botometer', split='train')
        val_data = loader.load_dataset('botometer', split='val')
        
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
        print("\n🚀 Training bot detector...")
        self.train(
            train_dataset,
            val_dataset,
            epochs=epochs
        )
        
        # Evaluate
        print("\n📈 Final evaluation on bot detection:")
        metrics = self.evaluate(val_dataset)
        
        print(f"  Accuracy: {metrics['eval/accuracy']:.4f}")
        print(f"  Precision: {metrics['eval/precision']:.4f}")
        print(f"  Recall: {metrics['eval/recall']:.4f}")
        print(f"  F1: {metrics['eval/f1']:.4f}")
        
        return metrics
    
    def train_on_fake_news(self, epochs: int = 5):
        """
        Train on Fake News Challenge dataset.
        
        Args:
            epochs: Number of training epochs
        """
        print("\n📊 Loading Fake News Challenge dataset...")
        loader = DatasetLoader()
        
        train_data = loader.load_dataset('fake_news', split='train')
        val_data = loader.load_dataset('fake_news', split='val')
        
        # Update model for multi-class (4 stance classes)
        self.num_labels = 4
        from transformers import AutoModelForSequenceClassification
        self.model = AutoModelForSequenceClassification.from_pretrained(
            self.model_name,
            num_labels=4
        ).to(self.device)
        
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
        print("\n🚀 Training fake news detector...")
        self.train(
            train_dataset,
            val_dataset,
            epochs=epochs
        )
        
        # Evaluate
        print("\n📈 Final evaluation on fake news detection:")
        metrics = self.evaluate(val_dataset)
        
        print(f"  Accuracy: {metrics['eval/accuracy']:.4f}")
        print(f"  F1 (macro): {metrics['eval/f1']:.4f}")
        
        return metrics
    
    def detect_manipulation_patterns(self, texts: List[str]) -> np.ndarray:
        """
        Detect manipulation patterns in texts.
        
        Args:
            texts: Texts to analyze
            
        Returns:
            Manipulation scores (0-1, higher = more likely manipulated)
        """
        probs = self.predict(texts, return_probabilities=True)
        
        # Return probability of manipulation class
        manipulation_scores = probs[:, 1] if probs.shape[1] == 2 else probs.max(axis=1)
        
        return manipulation_scores
    
    def analyze_manipulation_features(self, text: str) -> Dict[str, float]:
        """
        Analyze specific manipulation features in text.
        
        Returns:
            Dictionary of manipulation indicators
        """
        features = {}
        
        # Urgency indicators
        urgency_words = ['now', 'limited time', 'hurry', 'act fast', 'urgent']
        features['urgency'] = sum(1 for word in urgency_words if word in text.lower())
        
        # Clickbait patterns
        clickbait_patterns = ['you won\'t believe', 'shocking', 'click here', 'amazing']
        features['clickbait'] = sum(1 for pattern in clickbait_patterns if pattern in text.lower())
        
        # Emotional manipulation
        emotional_words = ['hate', 'love', 'fear', 'angry', 'outrage']
        features['emotional'] = sum(1 for word in emotional_words if word in text.lower())
        
        # Capitalization (shouting)
        words = text.split()
        features['all_caps_ratio'] = sum(1 for w in words if w.isupper()) / max(len(words), 1)
        
        # Exclamation marks
        features['exclamation_marks'] = text.count('!')
        
        # Get model prediction
        manipulation_score = self.detect_manipulation_patterns([text])[0]
        features['model_score'] = float(manipulation_score)
        
        return features
    
    def batch_screen_content(self, texts: List[str],
                            threshold: float = 0.7) -> Dict[str, List]:
        """
        Screen batch of content for manipulation.
        
        Args:
            texts: Texts to screen
            threshold: Manipulation score threshold
            
        Returns:
            Dictionary with 'flagged' and 'clean' text indices
        """
        scores = self.detect_manipulation_patterns(texts)
        
        flagged = []
        clean = []
        
        for idx, score in enumerate(scores):
            if score >= threshold:
                flagged.append({
                    'index': idx,
                    'text': texts[idx],
                    'score': float(score),
                    'features': self.analyze_manipulation_features(texts[idx])
                })
            else:
                clean.append(idx)
        
        return {
            'flagged': flagged,
            'clean': clean,
            'total_flagged': len(flagged),
            'total_clean': len(clean)
        }


def train_manipulation_detector(output_dir: str = 'models/manipulation_detector',
                                epochs: int = 5,
                                use_wandb: bool = False):
    """
    Complete pipeline to train manipulation detection model.
    
    Args:
        output_dir: Directory to save model
        epochs: Training epochs
        use_wandb: Use Weights & Biases logging
    """
    print("="*80)
    print("MANIPULATION DETECTION TRAINING PIPELINE")
    print("="*80)
    
    # Initialize trainer
    trainer = ManipulationDetectionTrainer(
        model_name='roberta-large',
        learning_rate=1e-5,
        batch_size=32,
        use_wandb=use_wandb
    )
    
    # Train on bot detection
    print("\n" + "="*80)
    print("PHASE 1: Bot Detection Training")
    print("="*80)
    bot_metrics = trainer.train_on_botometer(epochs=epochs)
    
    # Save bot detection model
    from ..core.model_manager import ModelManager
    manager = ModelManager()
    manager.save_checkpoint(
        trainer.model,
        trainer.tokenizer,
        f"{output_dir}/bot_detector",
        metadata={
            'task': 'bot_detection',
            'dataset': 'botometer',
            'metrics': bot_metrics
        }
    )
    
    # Train on fake news
    print("\n" + "="*80)
    print("PHASE 2: Fake News Detection Training")
    print("="*80)
    
    # Re-initialize for fake news (different num_labels)
    trainer = ManipulationDetectionTrainer(
        model_name='roberta-large',
        learning_rate=1e-5,
        batch_size=32,
        use_wandb=use_wandb
    )
    
    fakenews_metrics = trainer.train_on_fake_news(epochs=epochs)
    
    # Save fake news model
    manager.save_checkpoint(
        trainer.model,
        trainer.tokenizer,
        f"{output_dir}/fakenews_detector",
        metadata={
            'task': 'fake_news_detection',
            'dataset': 'fake_news_challenge',
            'metrics': fakenews_metrics
        }
    )
    
    print("\n" + "="*80)
    print("✅ MANIPULATION DETECTION TRAINING COMPLETE")
    print("="*80)
    print(f"\nModels saved to: {output_dir}")
    print(f"  • bot_detector/ - Bot vs human classification")
    print(f"  • fakenews_detector/ - Fake news stance detection")
    
    return {
        'bot_detection': bot_metrics,
        'fake_news': fakenews_metrics
    }
