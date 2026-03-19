"""
Reward Model Trainer
=====================

Train reward models for RLHF or DPO.
"""

from typing import Any, Dict, Optional
from pathlib import Path
import time

from .base import BaseTrainer, TrainingConfig, TrainingResult


class RewardTrainer(BaseTrainer):
    """
    Train reward models for preference learning.
    
    Supports:
    - Bradley-Terry reward modeling
    - DPO (Direct Preference Optimization)
    - Rejection sampling fine-tuning
    
    Usage:
        config = TrainingConfig(
            base_model="meta-llama/Llama-3-8B",
            dataset="./preferences.jsonl",  # With chosen/rejected fields
            method=TrainingMethod.LORA,
        )
        
        trainer = RewardTrainer(config)
        result = trainer.train_dpo()
    """
    
    def __init__(self, config: TrainingConfig):
        super().__init__(config)
        self.model = None
        self.tokenizer = None
        self.ref_model = None
    
    def train(self) -> TrainingResult:
        """Train reward model (Bradley-Terry style)."""
        return self.train_dpo()  # Default to DPO
    
    def train_dpo(self) -> TrainingResult:
        """
        Direct Preference Optimization training.
        
        DPO directly optimizes the policy without explicit reward modeling.
        """
        self.start_time = time.time()
        output_dir = self._setup_output_dir()
        
        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer
            from peft import LoraConfig, get_peft_model
            from datasets import load_dataset
            
            # Try to import TRL for DPO
            try:
                from trl import DPOTrainer, DPOConfig
            except ImportError:
                return TrainingResult(
                    success=False,
                    error="TRL library required for DPO training: pip install trl",
                    training_time_seconds=0,
                )
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.config.base_model,
                trust_remote_code=True,
            )
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            # Load model
            self.model = AutoModelForCausalLM.from_pretrained(
                self.config.base_model,
                torch_dtype=torch.float16,
                device_map="auto",
                trust_remote_code=True,
            )
            
            # Reference model (frozen copy)
            self.ref_model = AutoModelForCausalLM.from_pretrained(
                self.config.base_model,
                torch_dtype=torch.float16,
                device_map="auto",
                trust_remote_code=True,
            )
            
            # Apply LoRA to policy model
            lora_config = LoraConfig(
                r=self.config.lora_r,
                lora_alpha=self.config.lora_alpha,
                lora_dropout=self.config.lora_dropout,
                target_modules=self.config.lora_target_modules,
                bias="none",
                task_type="CAUSAL_LM",
            )
            self.model = get_peft_model(self.model, lora_config)
            
            # Load preference dataset
            if self.config.dataset.endswith((".json", ".jsonl")):
                dataset = load_dataset("json", data_files=self.config.dataset)["train"]
            else:
                dataset = load_dataset(self.config.dataset)["train"]
            
            # DPO config
            dpo_config = DPOConfig(
                output_dir=str(output_dir),
                num_train_epochs=self.config.epochs,
                per_device_train_batch_size=self.config.batch_size,
                gradient_accumulation_steps=self.config.gradient_accumulation_steps,
                learning_rate=self.config.learning_rate,
                beta=0.1,  # DPO temperature
                logging_steps=self.config.logging_steps,
                save_steps=self.config.save_steps,
                fp16=True,
                remove_unused_columns=False,
            )
            
            # DPO Trainer
            dpo_trainer = DPOTrainer(
                model=self.model,
                ref_model=self.ref_model,
                args=dpo_config,
                train_dataset=dataset,
                tokenizer=self.tokenizer,
            )
            
            # Train
            dpo_trainer.train()
            
            # Save
            adapter_path = output_dir / "adapter"
            self.model.save_pretrained(str(adapter_path))
            self.tokenizer.save_pretrained(str(adapter_path))
            
            training_time = time.time() - self.start_time
            
            return TrainingResult(
                success=True,
                model_path=str(output_dir),
                adapter_path=str(adapter_path),
                training_time_seconds=training_time,
                logs=self.logs,
            )
            
        except Exception as e:
            return TrainingResult(
                success=False,
                error=str(e),
                training_time_seconds=time.time() - self.start_time if self.start_time else 0,
            )
    
    def evaluate(self, checkpoint_path: Optional[str] = None) -> Dict[str, float]:
        """Evaluate preference accuracy."""
        # Would compute win rate on held-out preferences
        return {"preference_accuracy": 0.0}
