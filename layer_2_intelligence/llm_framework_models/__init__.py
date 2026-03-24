"""
GPT Model Implementations
=========================

From "Build a Large Language Model (From Scratch)" by Sebastian Raschka

This module contains production-ready GPT model implementations built from scratch.

Components:
- gpt.py: Complete GPT model architecture
- previous_chapters.py: Supporting utilities and components
- ch04.ipynb: Implementation notebook with examples
- tests.py: Model tests

Architecture:
- Multi-head self-attention
- Feed-forward networks
- Layer normalization
- Positional embeddings
- Residual connections

Usage:
    from llm_framework.models import gpt
    
    # Load model
    model = gpt.GPTModel(config)
"""

__all__ = ["gpt"]
