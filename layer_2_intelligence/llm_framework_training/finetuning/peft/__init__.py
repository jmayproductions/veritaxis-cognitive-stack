"""
Parameter-Efficient Fine-Tuning (PEFT)
======================================

From "Build a Large Language Model (From Scratch)" - Appendix E

This module implements LoRA (Low-Rank Adaptation) and other PEFT techniques
for efficient fine-tuning of large language models.

LoRA Benefits:
- Reduce trainable parameters by 10,000x
- Lower memory requirements
- Faster training
- Easy adapter switching
- No inference latency

Components:
- appendix-E.ipynb: LoRA implementation tutorial
- gpt_download.py: Model downloading utilities
- previous_chapters.py: Supporting utilities

Usage:
    See appendix-E.ipynb for implementation examples.
    
Techniques:
- LoRA (Low-Rank Adaptation)
- Adapter layers
- Prefix tuning compatible
"""

__all__ = []
