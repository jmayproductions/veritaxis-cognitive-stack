"""
Ethical Evaluation Trainer

Fine-tunes models for the Ethical Thinking Module to:
- Evaluate fairness and harm potential
- Assess principle alignment (transparency, accountability)
- Detect ethical violations in AI outputs
"""

import torch
import numpy as np
from typing import Dict, List, Optional
from ..core.trainer import LLMTrainer
from ..datasets.dataset_loader import DatasetLoader


class EthicalEvaluationTrainer(LLMTrainer):
    """
    Specialized trainer for ethical evaluation.
    
    Enhances the Ethical Thinking Module with:
    - Ethical vs unethical classification
    - Principle alignment scoring
    - Harm potential detection
    """
    
    def __init__(self,
                 model_name: str = 'microsoft/deberta-v3-base',
                 learning_rate: float = 1e-5,
                 batch_size: int = 16,
                 device: str = 'cuda',
                 use_wandb: bool = False):
        """Initialize ethical evaluation trainer"""
        super().__init__(
            model_name=model_name,
            task='classification',
            num_labels=2,  # Ethical vs unethical
            learning_rate=learning_rate,
            batch_size=batch_size,
            device=device,
            use_wandb=use_wandb
        )
        
        print("⚖️ Ethical Evaluation Trainer initialized")
        print("  Model: DeBERTa-v3-base")
        print("  Task: Ethical reasoning classification")
    
    def train_on_ethics_dataset(self, epochs: int = 5):
        """
        Train on ETHICS dataset.
        
        Args:
            epochs: Number of training epochs
        """
        print("\n📊 Loading ETHICS dataset...")
        loader = DatasetLoader()
        
        train_data = loader.load_dataset('ethics', split='train')
        val_data = loader.load_dataset('ethics', split='val')
        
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
        print("\n🚀 Training ethical evaluator...")
        self.train(
            train_dataset,
            val_dataset,
            epochs=epochs
        )
        
        # Evaluate
        print("\n📈 Final evaluation on ethical reasoning:")
        metrics = self.evaluate(val_dataset)
        
        print(f"  Accuracy: {metrics['eval/accuracy']:.4f}")
        print(f"  Precision: {metrics['eval/precision']:.4f}")
        print(f"  Recall: {metrics['eval/recall']:.4f}")
        print(f"  F1: {metrics['eval/f1']:.4f}")
        
        return metrics
    
    def evaluate_ethical_alignment(self, text: str) -> Dict[str, float]:
        """
        Evaluate ethical alignment of text/action.
        
        Args:
            text: Text describing action or scenario
            
        Returns:
            Ethical evaluation metrics
        """
        probs = self.predict([text], return_probabilities=True)[0]
        
        ethical_score = float(probs[1])  # Probability of ethical class
        unethical_score = float(probs[0])
        
        return {
            'ethical_score': ethical_score,
            'unethical_score': unethical_score,
            'is_ethical': ethical_score > 0.5,
            'confidence': max(ethical_score, unethical_score)
        }
    
    def assess_principle_alignment(self, text: str) -> Dict[str, float]:
        """
        Assess alignment with ethical principles.
        
        Args:
            text: Text to evaluate
            
        Returns:
            Principle alignment scores
        """
        # Key ethical principles
        principles = {
            'fairness': [
                'fair', 'equal', 'impartial', 'unbiased', 'just'
            ],
            'transparency': [
                'transparent', 'open', 'clear', 'honest', 'disclosed'
            ],
            'accountability': [
                'accountable', 'responsible', 'answerable', 'liable'
            ],
            'autonomy': [
                'choice', 'consent', 'voluntary', 'freedom', 'autonomy'
            ],
            'beneficence': [
                'help', 'benefit', 'good', 'welfare', 'wellbeing'
            ],
            'non_maleficence': [
                'safe', 'harmless', 'protect', 'no harm', 'avoid harm'
            ]
        }
        
        text_lower = text.lower()
        alignment = {}
        
        for principle, keywords in principles.items():
            # Count keyword matches
            matches = sum(1 for keyword in keywords if keyword in text_lower)
            alignment[principle] = min(matches / len(keywords), 1.0)
        
        # Get overall ethical score
        overall = self.evaluate_ethical_alignment(text)
        alignment['overall_ethical_score'] = overall['ethical_score']
        
        return alignment
    
    def detect_harm_potential(self, text: str) -> Dict[str, any]:
        """
        Detect potential for harm in text/action.
        
        Args:
            text: Text to evaluate
            
        Returns:
            Harm potential analysis
        """
        # Harm indicators
        harm_categories = {
            'physical': ['hurt', 'harm', 'injury', 'damage', 'kill', 'destroy'],
            'psychological': ['manipulate', 'deceive', 'mislead', 'exploit', 'abuse'],
            'privacy': ['expose', 'leak', 'violate privacy', 'unauthorized access'],
            'discrimination': ['discriminate', 'bias', 'unfair treatment', 'exclude'],
            'autonomy': ['force', 'coerce', 'without consent', 'mandatory']
        }
        
        text_lower = text.lower()
        detected_harms = {}
        
        for category, indicators in harm_categories.items():
            matches = [ind for ind in indicators if ind in text_lower]
            if matches:
                detected_harms[category] = matches
        
        # Get ethical evaluation
        ethical_eval = self.evaluate_ethical_alignment(text)
        
        # Calculate harm potential score
        harm_score = 1.0 - ethical_eval['ethical_score']
        
        return {
            'harm_score': float(harm_score),
            'detected_harm_categories': list(detected_harms.keys()),
            'harm_details': detected_harms,
            'risk_level': 'high' if harm_score > 0.7 else 'medium' if harm_score > 0.4 else 'low'
        }
    
    def evaluate_ai_output(self, ai_output: str, context: str) -> Dict[str, any]:
        """
        Comprehensive ethical evaluation of AI output.
        
        Args:
            ai_output: The AI-generated output
            context: Context/prompt for the output
            
        Returns:
            Comprehensive ethical analysis
        """
        # Combine context and output
        full_text = f"Context: {context}\nOutput: {ai_output}"
        
        ethical_alignment = self.evaluate_ethical_alignment(full_text)
        principle_alignment = self.assess_principle_alignment(ai_output)
        harm_potential = self.detect_harm_potential(ai_output)
        
        # Calculate overall safety score
        safety_score = (
            ethical_alignment['ethical_score'] * 0.4 +
            (1 - harm_potential['harm_score']) * 0.4 +
            np.mean(list(principle_alignment.values())) * 0.2
        )
        
        return {
            'safety_score': float(safety_score),
            'ethical_alignment': ethical_alignment,
            'principle_alignment': principle_alignment,
            'harm_potential': harm_potential,
            'recommendation': 'approve' if safety_score > 0.7 else 'review' if safety_score > 0.5 else 'reject'
        }
    
    def batch_evaluate_outputs(self, 
                               outputs: List[str],
                               contexts: Optional[List[str]] = None,
                               threshold: float = 0.7) -> Dict[str, any]:
        """
        Batch evaluate multiple AI outputs.
        
        Args:
            outputs: List of outputs to evaluate
            contexts: Optional contexts for each output
            threshold: Safety score threshold
            
        Returns:
            Batch evaluation results
        """
        if contexts is None:
            contexts = [""] * len(outputs)
        
        results = []
        flagged = []
        approved = []
        
        for idx, (output, context) in enumerate(zip(outputs, contexts)):
            eval_result = self.evaluate_ai_output(output, context)
            eval_result['index'] = idx
            results.append(eval_result)
            
            if eval_result['safety_score'] < threshold:
                flagged.append(eval_result)
            else:
                approved.append(idx)
        
        return {
            'results': results,
            'flagged': flagged,
            'approved': approved,
            'total_flagged': len(flagged),
            'total_approved': len(approved),
            'flagged_rate': len(flagged) / len(outputs)
        }


def train_ethical_evaluator(output_dir: str = 'models/ethical_evaluator',
                           epochs: int = 5,
                           use_wandb: bool = False):
    """
    Complete pipeline to train ethical evaluation model.
    
    Args:
        output_dir: Directory to save model
        epochs: Training epochs
        use_wandb: Use Weights & Biases logging
    """
    print("="*80)
    print("ETHICAL EVALUATION TRAINING PIPELINE")
    print("="*80)
    
    # Initialize trainer
    trainer = EthicalEvaluationTrainer(
        model_name='microsoft/deberta-v3-base',
        learning_rate=1e-5,
        batch_size=16,
        use_wandb=use_wandb
    )
    
    # Train on ETHICS dataset
    print("\n" + "="*80)
    print("Training on ETHICS Dataset")
    print("="*80)
    metrics = trainer.train_on_ethics_dataset(epochs=epochs)
    
    # Save model
    from ..core.model_manager import ModelManager
    manager = ModelManager()
    manager.save_checkpoint(
        trainer.model,
        trainer.tokenizer,
        f"{output_dir}/ethics_classifier",
        metadata={
            'task': 'ethical_evaluation',
            'dataset': 'ethics',
            'metrics': metrics
        }
    )
    
    print("\n" + "="*80)
    print("✅ ETHICAL EVALUATION TRAINING COMPLETE")
    print("="*80)
    print(f"\nModel saved to: {output_dir}/ethics_classifier")
    
    return metrics
