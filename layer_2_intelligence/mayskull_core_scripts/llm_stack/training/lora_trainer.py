"""
LoRA/QLoRA Trainer
===================

Parameter-efficient fine-tuning using Low-Rank Adaptation.
"""

from typing import Any, Dict, Optional
from pathlib import Path
import time
import json

from .base import BaseTrainer, TrainingConfig, TrainingResult, TrainingMethod


class LoRATrainer(BaseTrainer):
    """
    LoRA/QLoRA fine-tuning trainer.
    
    Usage:
        config = TrainingConfig(
            base_model="meta-llama/Llama-3-8B",
            dataset="./my_data.jsonl",
            method=TrainingMethod.LORA,
            lora_r=16,
            epochs=3,
        )
        
        trainer = LoRATrainer(config)
        result = trainer.train()
        
        if result.success:
            print(f"Adapter saved to: {result.adapter_path}")
    """
    
    def __init__(self, config: TrainingConfig):
        super().__init__(config)
        self.model = None
        self.tokenizer = None
        self.trainer = None
    
    def train(self) -> TrainingResult:
        """Execute LoRA fine-tuning."""
        self.start_time = time.time()
        output_dir = self._setup_output_dir()
        
        try:
            # Import dependencies
            import torch
            from transformers import (
                AutoModelForCausalLM,
                AutoTokenizer,
                TrainingArguments,
                Trainer,
                DataCollatorForLanguageModeling,
            )
            from peft import (
                LoraConfig,
                get_peft_model,
                prepare_model_for_kbit_training,
                TaskType,
            )
            from datasets import load_dataset
            
            # Quantization config for QLoRA
            bnb_config = None
            if self.config.use_4bit or self.config.method == TrainingMethod.QLORA:
                from transformers import BitsAndBytesConfig
                bnb_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_use_double_quant=True,
                    bnb_4bit_quant_type=self.config.bnb_4bit_quant_type,
                    bnb_4bit_compute_dtype=getattr(torch, self.config.bnb_4bit_compute_dtype),
                )
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.config.base_model,
                trust_remote_code=True,
            )
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            # Load model
            model_kwargs = {
                "pretrained_model_name_or_path": self.config.base_model,
                "trust_remote_code": True,
                "device_map": "auto" if self.config.device == "auto" else None,
            }
            
            if bnb_config:
                model_kwargs["quantization_config"] = bnb_config
            else:
                model_kwargs["torch_dtype"] = torch.float16
            
            self.model = AutoModelForCausalLM.from_pretrained(**model_kwargs)
            
            # Prepare for k-bit training if using quantization
            if bnb_config:
                self.model = prepare_model_for_kbit_training(self.model)
            
            # LoRA config
            lora_config = LoraConfig(
                r=self.config.lora_r,
                lora_alpha=self.config.lora_alpha,
                lora_dropout=self.config.lora_dropout,
                target_modules=self.config.lora_target_modules,
                bias="none",
                task_type=TaskType.CAUSAL_LM,
            )
            
            # Apply LoRA
            self.model = get_peft_model(self.model, lora_config)
            self.model.print_trainable_parameters()
            
            # Load dataset
            if self.config.dataset.endswith((".json", ".jsonl")):
                dataset = load_dataset("json", data_files=self.config.dataset)["train"]
            elif Path(self.config.dataset).is_dir():
                dataset = load_dataset("text", data_dir=self.config.dataset)["train"]
            else:
                # Assume HuggingFace dataset name
                dataset = load_dataset(self.config.dataset)["train"]
            
            # Tokenize
            def tokenize(example):
                text = example.get(self.config.dataset_text_field, "")
                return self.tokenizer(
                    text,
                    truncation=True,
                    max_length=self.config.max_seq_length,
                    padding="max_length",
                )
            
            tokenized_dataset = dataset.map(
                tokenize,
                remove_columns=dataset.column_names,
                num_proc=4,
            )
            
            # Training arguments
            training_args = TrainingArguments(
                output_dir=str(output_dir),
                num_train_epochs=self.config.epochs,
                per_device_train_batch_size=self.config.batch_size,
                gradient_accumulation_steps=self.config.gradient_accumulation_steps,
                learning_rate=self.config.learning_rate,
                warmup_ratio=self.config.warmup_ratio,
                weight_decay=self.config.weight_decay,
                max_grad_norm=self.config.max_grad_norm,
                logging_steps=self.config.logging_steps,
                save_steps=self.config.save_steps,
                fp16=self.config.mixed_precision == "fp16",
                bf16=self.config.mixed_precision == "bf16",
                optim="paged_adamw_8bit" if bnb_config else "adamw_torch",
                report_to="none",
            )
            
            # Data collator
            data_collator = DataCollatorForLanguageModeling(
                tokenizer=self.tokenizer,
                mlm=False,
            )
            
            # Trainer
            self.trainer = Trainer(
                model=self.model,
                args=training_args,
                train_dataset=tokenized_dataset,
                data_collator=data_collator,
            )
            
            # Train
            train_result = self.trainer.train()
            
            # Save adapter
            adapter_path = output_dir / "adapter"
            self.model.save_pretrained(str(adapter_path))
            self.tokenizer.save_pretrained(str(adapter_path))
            
            # Save config
            self.config.save(output_dir / "training_config.json")
            
            training_time = time.time() - self.start_time
            
            return TrainingResult(
                success=True,
                model_path=str(output_dir),
                adapter_path=str(adapter_path),
                final_loss=train_result.training_loss,
                training_time_seconds=training_time,
                logs=self.logs,
            )
            
        except Exception as e:
            return TrainingResult(
                success=False,
                error=str(e),
                training_time_seconds=time.time() - self.start_time if self.start_time else 0,
                logs=self.logs,
            )
    
    def evaluate(self, checkpoint_path: Optional[str] = None) -> Dict[str, float]:
        """Evaluate the fine-tuned model."""
        if self.trainer is None:
            raise ValueError("Model not trained yet. Call train() first.")
        
        eval_result = self.trainer.evaluate()
        return eval_result
    
    def merge_and_save(self, output_path: str):
        """
        Merge LoRA weights into base model and save.
        
        Creates a standalone model without requiring PEFT at inference.
        """
        if self.model is None:
            raise ValueError("Model not trained yet. Call train() first.")
        
        merged_model = self.model.merge_and_unload()
        merged_model.save_pretrained(output_path)
        self.tokenizer.save_pretrained(output_path)
        
        return output_path
