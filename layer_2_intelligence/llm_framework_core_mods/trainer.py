"""
Base LLM Trainer - Core training pipeline
"""

import torch
import numpy as np
from typing import Dict, List, Optional, Any, Callable
from torch.utils.data import DataLoader, Dataset
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
    get_linear_schedule_with_warmup
)
from tqdm import tqdm
import wandb


class LLMTrainer:
    """
    Base trainer for LLM fine-tuning on thinking module tasks.
    
    Supports:
    - Binary classification (manipulation detection)
    - Multi-class classification (sentiment modeling)
    - Sequence modeling (consensus prediction)
    """
    
    def __init__(self,
                 model_name: str = 'bert-base-uncased',
                 task: str = 'classification',
                 num_labels: int = 2,
                 learning_rate: float = 2e-5,
                 batch_size: int = 32,
                 device: str = 'cuda' if torch.cuda.is_available() else 'cpu',
                 use_wandb: bool = False):
        """
        Initialize trainer.
        
        Args:
            model_name: HuggingFace model identifier
            task: Task type (classification, sequence_modeling)
            num_labels: Number of output labels
            learning_rate: Learning rate
            batch_size: Training batch size
            device: Device to train on
            use_wandb: Whether to log to Weights & Biases
        """
        self.model_name = model_name
        self.task = task
        self.num_labels = num_labels
        self.learning_rate = learning_rate
        self.batch_size = batch_size
        self.device = device
        self.use_wandb = use_wandb
        
        # Load model and tokenizer
        self.model = AutoModelForSequenceClassification.from_pretrained(
            model_name,
            num_labels=num_labels
        ).to(device)
        
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        
        # Training state
        self.optimizer = None
        self.scheduler = None
        self.training_stats = []
        
        print(f"✓ Initialized {task} trainer with {model_name}")
        print(f"  Device: {device}")
        print(f"  Num labels: {num_labels}")
    
    def prepare_data(self, texts: List[str], labels: Optional[List[int]] = None,
                    max_length: int = 512) -> Dataset:
        """
        Tokenize and prepare dataset.
        
        Args:
            texts: List of input texts
            labels: List of labels (optional for inference)
            max_length: Maximum sequence length
            
        Returns:
            PyTorch Dataset
        """
        encodings = self.tokenizer(
            texts,
            truncation=True,
            padding=True,
            max_length=max_length,
            return_tensors='pt'
        )
        
        if labels is not None:
            dataset = TensorDataset(
                encodings['input_ids'],
                encodings['attention_mask'],
                torch.tensor(labels)
            )
        else:
            dataset = TensorDataset(
                encodings['input_ids'],
                encodings['attention_mask']
            )
        
        return dataset
    
    def train(self,
              train_dataset: Dataset,
              val_dataset: Optional[Dataset] = None,
              epochs: int = 3,
              warmup_steps: int = 500,
              gradient_accumulation_steps: int = 1,
              max_grad_norm: float = 1.0,
              eval_steps: int = 500):
        """
        Train the model.
        
        Args:
            train_dataset: Training dataset
            val_dataset: Validation dataset (optional)
            epochs: Number of training epochs
            warmup_steps: Warmup steps for scheduler
            gradient_accumulation_steps: Gradient accumulation
            max_grad_norm: Max gradient norm for clipping
            eval_steps: Evaluate every N steps
        """
        train_loader = DataLoader(
            train_dataset,
            batch_size=self.batch_size,
            shuffle=True
        )
        
        total_steps = len(train_loader) * epochs
        
        # Setup optimizer and scheduler
        self.optimizer = torch.optim.AdamW(
            self.model.parameters(),
            lr=self.learning_rate
        )
        
        self.scheduler = get_linear_schedule_with_warmup(
            self.optimizer,
            num_warmup_steps=warmup_steps,
            num_training_steps=total_steps
        )
        
        # Initialize wandb if enabled
        if self.use_wandb:
            wandb.init(
                project="thinking-module-llm",
                config={
                    "model": self.model_name,
                    "task": self.task,
                    "learning_rate": self.learning_rate,
                    "batch_size": self.batch_size,
                    "epochs": epochs
                }
            )
        
        # Training loop
        print(f"\n🚀 Starting training for {epochs} epochs...")
        print(f"  Total steps: {total_steps}")
        print(f"  Batch size: {self.batch_size}")
        print(f"  Gradient accumulation: {gradient_accumulation_steps}")
        
        global_step = 0
        self.model.train()
        
        for epoch in range(epochs):
            epoch_loss = 0
            progress_bar = tqdm(train_loader, desc=f"Epoch {epoch+1}/{epochs}")
            
            for step, batch in enumerate(progress_bar):
                input_ids = batch[0].to(self.device)
                attention_mask = batch[1].to(self.device)
                labels = batch[2].to(self.device)
                
                # Forward pass
                outputs = self.model(
                    input_ids=input_ids,
                    attention_mask=attention_mask,
                    labels=labels
                )
                
                loss = outputs.loss / gradient_accumulation_steps
                loss.backward()
                
                epoch_loss += loss.item()
                
                # Gradient accumulation
                if (step + 1) % gradient_accumulation_steps == 0:
                    torch.nn.utils.clip_grad_norm_(
                        self.model.parameters(),
                        max_grad_norm
                    )
                    
                    self.optimizer.step()
                    self.scheduler.step()
                    self.optimizer.zero_grad()
                    
                    global_step += 1
                    
                    # Update progress bar
                    progress_bar.set_postfix({
                        'loss': f'{loss.item():.4f}',
                        'lr': f'{self.scheduler.get_last_lr()[0]:.2e}'
                    })
                    
                    # Log to wandb
                    if self.use_wandb:
                        wandb.log({
                            'train/loss': loss.item(),
                            'train/learning_rate': self.scheduler.get_last_lr()[0],
                            'train/epoch': epoch
                        }, step=global_step)
                    
                    # Evaluation
                    if val_dataset and global_step % eval_steps == 0:
                        eval_metrics = self.evaluate(val_dataset)
                        print(f"\n📊 Eval at step {global_step}: {eval_metrics}")
                        
                        if self.use_wandb:
                            wandb.log(eval_metrics, step=global_step)
                        
                        self.model.train()
            
            # Epoch summary
            avg_epoch_loss = epoch_loss / len(train_loader)
            print(f"\n✓ Epoch {epoch+1} complete. Avg loss: {avg_epoch_loss:.4f}")
            
            self.training_stats.append({
                'epoch': epoch + 1,
                'avg_loss': avg_epoch_loss
            })
        
        print("\n✅ Training complete!")
        
        if self.use_wandb:
            wandb.finish()
    
    def evaluate(self, eval_dataset: Dataset) -> Dict[str, float]:
        """
        Evaluate model on validation set.
        
        Args:
            eval_dataset: Evaluation dataset
            
        Returns:
            Dictionary of metrics
        """
        eval_loader = DataLoader(
            eval_dataset,
            batch_size=self.batch_size
        )
        
        self.model.eval()
        
        all_preds = []
        all_labels = []
        total_loss = 0
        
        with torch.no_grad():
            for batch in eval_loader:
                input_ids = batch[0].to(self.device)
                attention_mask = batch[1].to(self.device)
                labels = batch[2].to(self.device)
                
                outputs = self.model(
                    input_ids=input_ids,
                    attention_mask=attention_mask,
                    labels=labels
                )
                
                total_loss += outputs.loss.item()
                
                preds = torch.argmax(outputs.logits, dim=-1)
                all_preds.extend(preds.cpu().numpy())
                all_labels.extend(labels.cpu().numpy())
        
        # Calculate metrics
        from sklearn.metrics import accuracy_score, precision_recall_fscore_support
        
        accuracy = accuracy_score(all_labels, all_preds)
        precision, recall, f1, _ = precision_recall_fscore_support(
            all_labels, all_preds, average='binary' if self.num_labels == 2 else 'macro'
        )
        
        avg_loss = total_loss / len(eval_loader)
        
        return {
            'eval/loss': avg_loss,
            'eval/accuracy': accuracy,
            'eval/precision': precision,
            'eval/recall': recall,
            'eval/f1': f1
        }
    
    def predict(self, texts: List[str], return_probabilities: bool = False) -> np.ndarray:
        """
        Make predictions on new texts.
        
        Args:
            texts: List of input texts
            return_probabilities: Return class probabilities
            
        Returns:
            Predictions or probabilities
        """
        self.model.eval()
        
        encodings = self.tokenizer(
            texts,
            truncation=True,
            padding=True,
            max_length=512,
            return_tensors='pt'
        )
        
        input_ids = encodings['input_ids'].to(self.device)
        attention_mask = encodings['attention_mask'].to(self.device)
        
        with torch.no_grad():
            outputs = self.model(
                input_ids=input_ids,
                attention_mask=attention_mask
            )
            
            if return_probabilities:
                probs = torch.softmax(outputs.logits, dim=-1)
                return probs.cpu().numpy()
            else:
                preds = torch.argmax(outputs.logits, dim=-1)
                return preds.cpu().numpy()


class TensorDataset(Dataset):
    """Simple dataset wrapper"""
    def __init__(self, *tensors):
        self.tensors = tensors
    
    def __getitem__(self, idx):
        return tuple(tensor[idx] for tensor in self.tensors)
    
    def __len__(self):
        return self.tensors[0].size(0)
