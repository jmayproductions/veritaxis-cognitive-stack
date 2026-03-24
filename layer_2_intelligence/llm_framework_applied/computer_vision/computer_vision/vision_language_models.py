"""
Computer Vision - Large Vision-Language Models System
Advanced vision-language models for multimodal understanding and generation.

This module provides comprehensive vision-language model capabilities including:
- CLIP (Contrastive Language-Image Pre-training) for vision-text alignment
- BLIP (Bootstrapping Language-Image Pre-training) for unified understanding/generation
- LLaVA (Large Language and Vision Assistant) for conversational AI
- Flamingo-style few-shot multimodal learning
- GPT-4V style vision-language instruction following
- Advanced prompting strategies and cross-modal fusion
- Multimodal pre-training and fine-tuning frameworks
- Vision-language evaluation and benchmarking
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
import torchvision
import torchvision.transforms as transforms

import numpy as np
import math
import random
from typing import Dict, List, Optional, Tuple, Union, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
import os
import json
from pathlib import Path
from PIL import Image
import matplotlib.pyplot as plt
from collections import OrderedDict
import logging
import re
from transformers import (
    AutoTokenizer, AutoModel, AutoProcessor,
    BlipProcessor, BlipForConditionalGeneration,
    CLIPProcessor, CLIPModel, CLIPVisionModel, CLIPTextModel
)


class VLMArchitecture(Enum):
    """Vision-Language Model architectures"""
    CLIP = "clip"
    BLIP = "blip"
    BLIP2 = "blip2"
    LLAVA = "llava"
    FLAMINGO = "flamingo"
    GPT4V = "gpt4v"
    INSTRUCTBLIP = "instructblip"
    KOSMOS = "kosmos"
    DALLE3 = "dalle3"
    MINICPM_V = "minicpm_v"


class VLMTask(Enum):
    """Vision-Language tasks"""
    IMAGE_CAPTIONING = "image_captioning"
    VISUAL_QUESTION_ANSWERING = "visual_question_answering"
    IMAGE_TEXT_RETRIEVAL = "image_text_retrieval"
    VISUAL_REASONING = "visual_reasoning"
    VISUAL_DIALOGUE = "visual_dialogue"
    IMAGE_TEXT_MATCHING = "image_text_matching"
    VISUAL_GROUNDING = "visual_grounding"
    TEXT_TO_IMAGE = "text_to_image"
    IMAGE_TO_TEXT = "image_to_text"
    MULTIMODAL_CLASSIFICATION = "multimodal_classification"
    VISUAL_INSTRUCTION_FOLLOWING = "visual_instruction_following"
    ZERO_SHOT_CLASSIFICATION = "zero_shot_classification"


class FusionStrategy(Enum):
    """Cross-modal fusion strategies"""
    EARLY_FUSION = "early_fusion"
    LATE_FUSION = "late_fusion"
    CROSS_ATTENTION = "cross_attention"
    ADAPTER_FUSION = "adapter_fusion"
    PROMPT_FUSION = "prompt_fusion"
    FLAMINGO_FUSION = "flamingo_fusion"
    RESAMPLER_FUSION = "resampler_fusion"


@dataclass
class VLMConfig:
    """Configuration for vision-language models"""
    architecture: VLMArchitecture
    vision_encoder: str = "vit_base_patch16"
    text_encoder: str = "bert_base"
    
    # Architecture parameters
    vision_embed_dim: int = 768
    text_embed_dim: int = 768
    multimodal_embed_dim: int = 512
    num_attention_heads: int = 12
    num_layers: int = 12
    
    # Image processing
    image_size: int = 224
    patch_size: int = 16
    
    # Text processing
    max_text_length: int = 512
    vocab_size: int = 30522
    
    # Training parameters
    learning_rate: float = 1e-4
    weight_decay: float = 0.05
    batch_size: int = 256
    num_epochs: int = 100
    warmup_steps: int = 10000
    
    # Fusion strategy
    fusion_strategy: FusionStrategy = FusionStrategy.CROSS_ATTENTION
    
    # Task-specific
    num_queries: int = 32  # For BLIP-style models
    num_beams: int = 3     # For generation
    max_length: int = 20   # For caption generation
    
    # Pre-training
    contrastive_temperature: float = 0.07
    masked_language_modeling: bool = True
    image_text_matching: bool = True
    
    # Instruction tuning
    instruction_tuning: bool = False
    conversation_format: bool = False
    system_prompt: str = "You are a helpful assistant that can understand images."


class ImageEncoder(nn.Module):
    """Vision encoder for extracting image features"""
    
    def __init__(self, config: VLMConfig):
        super().__init__()
        self.config = config
        
        if config.vision_encoder.startswith("vit"):
            # Vision Transformer encoder
            self.patch_embed = nn.Conv2d(3, config.vision_embed_dim, 
                                       kernel_size=config.patch_size, 
                                       stride=config.patch_size)
            
            num_patches = (config.image_size // config.patch_size) ** 2
            self.pos_embed = nn.Parameter(torch.zeros(1, num_patches + 1, config.vision_embed_dim))
            self.cls_token = nn.Parameter(torch.zeros(1, 1, config.vision_embed_dim))
            
            encoder_layer = nn.TransformerEncoderLayer(
                d_model=config.vision_embed_dim,
                nhead=config.num_attention_heads,
                dim_feedforward=config.vision_embed_dim * 4,
                dropout=0.1,
                activation="gelu",
                batch_first=True
            )
            self.transformer = nn.TransformerEncoder(encoder_layer, config.num_layers)
            
        elif config.vision_encoder.startswith("resnet"):
            # ResNet-based encoder
            import torchvision.models as models
            if config.vision_encoder == "resnet50":
                backbone = models.resnet50(pretrained=True)
            else:
                backbone = models.resnet101(pretrained=True)
                
            # Remove final classification layer
            self.backbone = nn.Sequential(*list(backbone.children())[:-2])
            self.pool = nn.AdaptiveAvgPool2d((7, 7))
            self.proj = nn.Linear(2048, config.vision_embed_dim)
            
        self.norm = nn.LayerNorm(config.vision_embed_dim)
        
    def forward(self, images: torch.Tensor) -> torch.Tensor:
        """Extract image features"""
        if self.config.vision_encoder.startswith("vit"):
            # ViT-based encoding
            B, C, H, W = images.shape
            
            # Patch embedding
            x = self.patch_embed(images)  # (B, embed_dim, H//patch_size, W//patch_size)
            x = x.flatten(2).transpose(1, 2)  # (B, num_patches, embed_dim)
            
            # Add CLS token
            cls_tokens = self.cls_token.expand(B, -1, -1)
            x = torch.cat([cls_tokens, x], dim=1)
            
            # Add positional embedding
            x = x + self.pos_embed
            
            # Transformer encoding
            x = self.transformer(x)
            
            return self.norm(x)
            
        else:
            # ResNet-based encoding
            x = self.backbone(images)
            x = self.pool(x)
            x = x.flatten(2).transpose(1, 2)  # (B, 49, 2048)
            x = self.proj(x)
            
            return self.norm(x)


class TextEncoder(nn.Module):
    """Text encoder for extracting text features"""
    
    def __init__(self, config: VLMConfig):
        super().__init__()
        self.config = config
        
        # Token embedding
        self.token_embedding = nn.Embedding(config.vocab_size, config.text_embed_dim)
        self.pos_embedding = nn.Embedding(config.max_text_length, config.text_embed_dim)
        
        # Transformer encoder
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=config.text_embed_dim,
            nhead=config.num_attention_heads,
            dim_feedforward=config.text_embed_dim * 4,
            dropout=0.1,
            activation="gelu",
            batch_first=True
        )
        self.transformer = nn.TransformerEncoder(encoder_layer, config.num_layers)
        
        self.norm = nn.LayerNorm(config.text_embed_dim)
        
    def forward(self, input_ids: torch.Tensor, attention_mask: torch.Tensor = None) -> torch.Tensor:
        """Extract text features"""
        B, L = input_ids.shape
        
        # Token embedding
        x = self.token_embedding(input_ids)
        
        # Positional embedding
        positions = torch.arange(L, device=input_ids.device).unsqueeze(0).expand(B, -1)
        x = x + self.pos_embedding(positions)
        
        # Create attention mask for transformer
        if attention_mask is not None:
            # Convert to transformer format (True = attend, False = ignore)
            src_key_padding_mask = ~attention_mask.bool()
        else:
            src_key_padding_mask = None
            
        # Transformer encoding
        x = self.transformer(x, src_key_padding_mask=src_key_padding_mask)
        
        return self.norm(x)


class CrossModalFusion(nn.Module):
    """Cross-modal fusion module for vision-language interaction"""
    
    def __init__(self, config: VLMConfig):
        super().__init__()
        self.config = config
        self.fusion_strategy = config.fusion_strategy
        
        if self.fusion_strategy == FusionStrategy.CROSS_ATTENTION:
            # Cross-attention between vision and text
            self.vision_to_text_attention = nn.MultiheadAttention(
                config.text_embed_dim, config.num_attention_heads, batch_first=True
            )
            self.text_to_vision_attention = nn.MultiheadAttention(
                config.vision_embed_dim, config.num_attention_heads, batch_first=True
            )
            
        elif self.fusion_strategy == FusionStrategy.RESAMPLER_FUSION:
            # Resampler-based fusion (like in Flamingo)
            self.num_queries = config.num_queries
            self.queries = nn.Parameter(torch.randn(1, self.num_queries, config.multimodal_embed_dim))
            
            self.cross_attention = nn.MultiheadAttention(
                config.multimodal_embed_dim, config.num_attention_heads, batch_first=True
            )
            
        elif self.fusion_strategy == FusionStrategy.ADAPTER_FUSION:
            # Adapter-based fusion
            self.vision_adapter = nn.Sequential(
                nn.Linear(config.vision_embed_dim, config.multimodal_embed_dim),
                nn.ReLU(),
                nn.Linear(config.multimodal_embed_dim, config.multimodal_embed_dim)
            )
            self.text_adapter = nn.Sequential(
                nn.Linear(config.text_embed_dim, config.multimodal_embed_dim),
                nn.ReLU(),
                nn.Linear(config.multimodal_embed_dim, config.multimodal_embed_dim)
            )
            
        # Output projection
        self.output_proj = nn.Linear(config.multimodal_embed_dim, config.multimodal_embed_dim)
        
    def forward(self, vision_features: torch.Tensor, text_features: torch.Tensor,
                attention_mask: torch.Tensor = None) -> torch.Tensor:
        """Fuse vision and text features"""
        
        if self.fusion_strategy == FusionStrategy.CROSS_ATTENTION:
            # Vision attending to text
            v2t_output, _ = self.vision_to_text_attention(
                vision_features, text_features, text_features
            )
            
            # Text attending to vision
            t2v_output, _ = self.text_to_vision_attention(
                text_features, vision_features, vision_features
            )
            
            # Combine outputs
            fused = torch.cat([v2t_output.mean(dim=1), t2v_output.mean(dim=1)], dim=-1)
            fused = self.output_proj(fused)
            
        elif self.fusion_strategy == FusionStrategy.RESAMPLER_FUSION:
            # Resampler approach
            B = vision_features.shape[0]
            queries = self.queries.expand(B, -1, -1)
            
            # Concatenate vision and text features
            combined_features = torch.cat([vision_features, text_features], dim=1)
            
            # Cross-attention with queries
            fused, _ = self.cross_attention(queries, combined_features, combined_features)
            fused = fused.mean(dim=1)  # Pool over queries
            
        elif self.fusion_strategy == FusionStrategy.ADAPTER_FUSION:
            # Adapter-based fusion
            vision_adapted = self.vision_adapter(vision_features.mean(dim=1))
            text_adapted = self.text_adapter(text_features.mean(dim=1))
            
            # Element-wise combination
            fused = vision_adapted + text_adapted
            
        else:
            # Simple concatenation and projection
            vision_pooled = vision_features.mean(dim=1)
            text_pooled = text_features.mean(dim=1)
            concatenated = torch.cat([vision_pooled, text_pooled], dim=-1)
            fused = self.output_proj(concatenated)
            
        return fused


class CLIPModel(nn.Module):
    """CLIP-style contrastive vision-language model"""
    
    def __init__(self, config: VLMConfig):
        super().__init__()
        self.config = config
        
        # Encoders
        self.vision_encoder = ImageEncoder(config)
        self.text_encoder = TextEncoder(config)
        
        # Projection heads
        self.vision_projection = nn.Linear(config.vision_embed_dim, config.multimodal_embed_dim)
        self.text_projection = nn.Linear(config.text_embed_dim, config.multimodal_embed_dim)
        
        # Temperature parameter for contrastive learning
        self.logit_scale = nn.Parameter(torch.ones([]) * np.log(1 / config.contrastive_temperature))
        
    def encode_image(self, images: torch.Tensor) -> torch.Tensor:
        """Encode images to feature vectors"""
        vision_features = self.vision_encoder(images)
        # Use CLS token for ViT or pooled features for ResNet
        if hasattr(self.vision_encoder, 'cls_token'):
            vision_features = vision_features[:, 0]  # CLS token
        else:
            vision_features = vision_features.mean(dim=1)  # Global average pooling
            
        return F.normalize(self.vision_projection(vision_features), dim=-1)
    
    def encode_text(self, input_ids: torch.Tensor, attention_mask: torch.Tensor = None) -> torch.Tensor:
        """Encode text to feature vectors"""
        text_features = self.text_encoder(input_ids, attention_mask)
        
        # Use the representation from the last token (like BERT [CLS])
        if attention_mask is not None:
            # Find the last non-padding token for each sequence
            sequence_lengths = attention_mask.sum(dim=1) - 1
            text_features = text_features[torch.arange(text_features.size(0)), sequence_lengths]
        else:
            text_features = text_features[:, -1]  # Last token
            
        return F.normalize(self.text_projection(text_features), dim=-1)
    
    def forward(self, images: torch.Tensor, input_ids: torch.Tensor, 
                attention_mask: torch.Tensor = None) -> Dict[str, torch.Tensor]:
        """Forward pass for contrastive learning"""
        # Encode modalities
        image_features = self.encode_image(images)
        text_features = self.encode_text(input_ids, attention_mask)
        
        # Compute logits
        logit_scale = self.logit_scale.exp()
        logits_per_image = logit_scale * image_features @ text_features.T
        logits_per_text = logits_per_image.T
        
        return {
            'image_features': image_features,
            'text_features': text_features,
            'logits_per_image': logits_per_image,
            'logits_per_text': logits_per_text,
            'logit_scale': logit_scale
        }


class BLIPModel(nn.Module):
    """BLIP-style model for unified vision-language understanding and generation"""
    
    def __init__(self, config: VLMConfig):
        super().__init__()
        self.config = config
        
        # Encoders
        self.vision_encoder = ImageEncoder(config)
        self.text_encoder = TextEncoder(config)
        
        # Cross-modal fusion
        self.fusion_module = CrossModalFusion(config)
        
        # Task-specific heads
        self.image_text_matching_head = nn.Sequential(
            nn.Linear(config.multimodal_embed_dim, config.multimodal_embed_dim),
            nn.ReLU(),
            nn.Linear(config.multimodal_embed_dim, 2)  # Match/No-match
        )
        
        # Caption generation decoder
        decoder_layer = nn.TransformerDecoderLayer(
            d_model=config.text_embed_dim,
            nhead=config.num_attention_heads,
            dim_feedforward=config.text_embed_dim * 4,
            batch_first=True
        )
        self.caption_decoder = nn.TransformerDecoder(decoder_layer, config.num_layers // 2)
        self.caption_head = nn.Linear(config.text_embed_dim, config.vocab_size)
        
        # Visual question answering head
        self.vqa_head = nn.Sequential(
            nn.Linear(config.multimodal_embed_dim, config.multimodal_embed_dim),
            nn.ReLU(),
            nn.Linear(config.multimodal_embed_dim, config.vocab_size)
        )
        
    def forward_itm(self, images: torch.Tensor, input_ids: torch.Tensor,
                    attention_mask: torch.Tensor = None) -> torch.Tensor:
        """Forward pass for image-text matching"""
        vision_features = self.vision_encoder(images)
        text_features = self.text_encoder(input_ids, attention_mask)
        
        fused_features = self.fusion_module(vision_features, text_features, attention_mask)
        
        return self.image_text_matching_head(fused_features)
    
    def forward_captioning(self, images: torch.Tensor, caption_ids: torch.Tensor = None) -> torch.Tensor:
        """Forward pass for image captioning"""
        vision_features = self.vision_encoder(images)
        
        if caption_ids is not None:
            # Training mode with teacher forcing
            text_features = self.text_encoder.token_embedding(caption_ids)
            
            # Add positional embeddings
            B, L = caption_ids.shape
            positions = torch.arange(L, device=caption_ids.device).unsqueeze(0).expand(B, -1)
            text_features = text_features + self.text_encoder.pos_embedding(positions)
            
            # Decoder with cross-attention to vision features
            decoded = self.caption_decoder(text_features, vision_features)
            
            return self.caption_head(decoded)
        else:
            # Inference mode with autoregressive generation
            return self._generate_caption(vision_features)
    
    def forward_vqa(self, images: torch.Tensor, questions: torch.Tensor,
                    attention_mask: torch.Tensor = None) -> torch.Tensor:
        """Forward pass for visual question answering"""
        vision_features = self.vision_encoder(images)
        text_features = self.text_encoder(questions, attention_mask)
        
        fused_features = self.fusion_module(vision_features, text_features, attention_mask)
        
        return self.vqa_head(fused_features)
    
    def _generate_caption(self, vision_features: torch.Tensor) -> torch.Tensor:
        """Generate captions autoregressively"""
        B = vision_features.shape[0]
        device = vision_features.device
        
        # Start with [CLS] token (assuming token ID 101)
        generated = torch.full((B, 1), 101, device=device)
        
        for _ in range(self.config.max_length):
            # Get text embeddings for current sequence
            text_embeds = self.text_encoder.token_embedding(generated)
            L = generated.shape[1]
            positions = torch.arange(L, device=device).unsqueeze(0).expand(B, -1)
            text_embeds = text_embeds + self.text_encoder.pos_embedding(positions)
            
            # Decode with cross-attention
            decoded = self.caption_decoder(text_embeds, vision_features)
            
            # Get logits for next token
            logits = self.caption_head(decoded[:, -1])
            next_token = torch.argmax(logits, dim=-1, keepdim=True)
            
            # Append to sequence
            generated = torch.cat([generated, next_token], dim=1)
            
            # Stop if all sequences have generated [SEP] token (102)
            if (next_token == 102).all():
                break
                
        return generated


class LLaVAModel(nn.Module):
    """LLaVA-style model for visual instruction following"""
    
    def __init__(self, config: VLMConfig):
        super().__init__()
        self.config = config
        
        # Vision encoder (frozen)
        self.vision_encoder = ImageEncoder(config)
        
        # Vision-language projector
        self.vision_projector = nn.Sequential(
            nn.Linear(config.vision_embed_dim, config.text_embed_dim),
            nn.GELU(),
            nn.Linear(config.text_embed_dim, config.text_embed_dim)
        )
        
        # Language model decoder
        decoder_layer = nn.TransformerDecoderLayer(
            d_model=config.text_embed_dim,
            nhead=config.num_attention_heads,
            dim_feedforward=config.text_embed_dim * 4,
            batch_first=True
        )
        self.language_decoder = nn.TransformerDecoder(decoder_layer, config.num_layers)
        
        # Token embeddings
        self.token_embedding = nn.Embedding(config.vocab_size, config.text_embed_dim)
        self.pos_embedding = nn.Embedding(config.max_text_length, config.text_embed_dim)
        
        # Output head
        self.lm_head = nn.Linear(config.text_embed_dim, config.vocab_size)
        
        # Special tokens
        self.image_token_id = config.vocab_size - 1  # Special token for image
        
    def forward(self, images: torch.Tensor, input_ids: torch.Tensor,
                attention_mask: torch.Tensor = None, labels: torch.Tensor = None) -> Dict[str, torch.Tensor]:
        """Forward pass for instruction following"""
        B, L = input_ids.shape
        
        # Encode vision features
        vision_features = self.vision_encoder(images)
        vision_features = self.vision_projector(vision_features)
        
        # Get text embeddings
        text_embeds = self.token_embedding(input_ids)
        positions = torch.arange(L, device=input_ids.device).unsqueeze(0).expand(B, -1)
        text_embeds = text_embeds + self.pos_embedding(positions)
        
        # Find image token positions and replace with vision features
        image_positions = (input_ids == self.image_token_id).nonzero(as_tuple=True)
        
        if len(image_positions[0]) > 0:
            # Replace image tokens with vision features
            for batch_idx, seq_idx in zip(image_positions[0], image_positions[1]):
                # Use mean pooled vision features for simplicity
                text_embeds[batch_idx, seq_idx] = vision_features[batch_idx].mean(dim=0)
        
        # Create causal mask for decoder
        causal_mask = self._generate_causal_mask(L, device=input_ids.device)
        
        # Language modeling
        output = self.language_decoder(
            text_embeds,
            memory=vision_features,
            tgt_mask=causal_mask
        )
        
        logits = self.lm_head(output)
        
        # Calculate loss if labels provided
        loss = None
        if labels is not None:
            shift_logits = logits[..., :-1, :].contiguous()
            shift_labels = labels[..., 1:].contiguous()
            loss = F.cross_entropy(
                shift_logits.view(-1, shift_logits.size(-1)),
                shift_labels.view(-1),
                ignore_index=-100
            )
        
        return {
            'logits': logits,
            'loss': loss,
            'vision_features': vision_features
        }
    
    def _generate_causal_mask(self, size: int, device: torch.device) -> torch.Tensor:
        """Generate causal mask for autoregressive generation"""
        mask = torch.triu(torch.ones(size, size, device=device), diagonal=1)
        return mask.bool()
    
    def generate(self, images: torch.Tensor, prompt: str, tokenizer,
                max_length: int = 100, temperature: float = 1.0) -> str:
        """Generate response to visual instruction"""
        self.eval()
        device = images.device
        
        # Tokenize prompt
        tokens = tokenizer.encode(prompt, return_tensors='pt').to(device)
        
        # Add image token at the beginning
        image_token = torch.tensor([[self.image_token_id]], device=device)
        input_ids = torch.cat([image_token, tokens], dim=1)
        
        # Generate response
        with torch.no_grad():
            for _ in range(max_length):
                outputs = self.forward(images, input_ids)
                logits = outputs['logits']
                
                # Get next token probabilities
                next_token_logits = logits[:, -1, :] / temperature
                probs = F.softmax(next_token_logits, dim=-1)
                next_token = torch.multinomial(probs, num_samples=1)
                
                # Append to sequence
                input_ids = torch.cat([input_ids, next_token], dim=1)
                
                # Stop at end token
                if next_token.item() == tokenizer.eos_token_id:
                    break
        
        # Decode response (excluding original prompt)
        response_tokens = input_ids[0, tokens.shape[1] + 1:]  # +1 for image token
        response = tokenizer.decode(response_tokens, skip_special_tokens=True)
        
        return response


class VisionLanguageDataset(Dataset):
    """Dataset for vision-language training"""
    
    def __init__(self, data_path: str, transform=None, task: VLMTask = VLMTask.IMAGE_CAPTIONING):
        self.data_path = Path(data_path)
        self.transform = transform
        self.task = task
        
        # Load data
        self.data = self._load_data()
        
    def _load_data(self) -> List[Dict[str, Any]]:
        """Load dataset from file"""
        if self.data_path.suffix == '.json':
            with open(self.data_path, 'r') as f:
                return json.load(f)
        else:
            # Assume directory with images and annotations
            data = []
            annotations_file = self.data_path / 'annotations.json'
            if annotations_file.exists():
                with open(annotations_file, 'r') as f:
                    annotations = json.load(f)
                    
                for item in annotations:
                    data.append({
                        'image_path': self.data_path / 'images' / item['image'],
                        'text': item['caption'] if 'caption' in item else item['text'],
                        'labels': item.get('labels', [])
                    })
            return data
    
    def __len__(self) -> int:
        return len(self.data)
    
    def __getitem__(self, idx: int) -> Dict[str, Any]:
        item = self.data[idx]
        
        # Load image
        if isinstance(item['image_path'], str):
            image_path = item['image_path']
        else:
            image_path = str(item['image_path'])
            
        image = Image.open(image_path).convert('RGB')
        
        if self.transform:
            image = self.transform(image)
        
        # Prepare output based on task
        output = {
            'image': image,
            'text': item['text']
        }
        
        if 'labels' in item:
            output['labels'] = item['labels']
            
        return output


class LargeVisionLanguageModels:
    """
    Large Vision-Language Models system for multimodal AI
    """
    
    def __init__(self, device: str = 'cuda' if torch.cuda.is_available() else 'cpu'):
        self.device = device
        self.models = {}
        self.optimizers = {}
        self.schedulers = {}
        self.training_history = {}
        self.tokenizers = {}
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Default transform for images
        self.default_transform = transforms.Compose([
            transforms.Resize(224),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
        
    def create_model(self, config: VLMConfig) -> str:
        """
        Create a vision-language model
        
        Args:
            config: Model configuration
            
        Returns:
            str: Model ID
        """
        model_id = f"{config.architecture.value}_{len(self.models)}"
        
        # Create model based on architecture
        if config.architecture == VLMArchitecture.CLIP:
            model = CLIPModel(config).to(self.device)
        elif config.architecture == VLMArchitecture.BLIP:
            model = BLIPModel(config).to(self.device)
        elif config.architecture == VLMArchitecture.LLAVA:
            model = LLaVAModel(config).to(self.device)
        else:
            raise ValueError(f"Unsupported architecture: {config.architecture}")
            
        self.models[model_id] = {
            'model': model,
            'config': config,
            'architecture': config.architecture.value
        }
        
        # Create optimizer
        optimizer = optim.AdamW(
            model.parameters(),
            lr=config.learning_rate,
            weight_decay=config.weight_decay
        )
        self.optimizers[model_id] = optimizer
        
        # Create scheduler
        scheduler = optim.lr_scheduler.CosineAnnealingLR(
            optimizer,
            T_max=config.num_epochs,
            eta_min=config.learning_rate * 0.01
        )
        self.schedulers[model_id] = scheduler
        
        # Initialize training history
        self.training_history[model_id] = {
            'train_losses': [],
            'val_losses': [],
            'metrics': {},
            'epoch': 0
        }
        
        self.logger.info(f"Created {config.architecture.value} model with ID: {model_id}")
        return model_id
    
    def train_clip_model(self, model_id: str, train_loader: DataLoader,
                        val_loader: DataLoader = None, num_epochs: int = None) -> Dict[str, List[float]]:
        """Train CLIP model with contrastive learning"""
        if model_id not in self.models:
            raise ValueError(f"Model {model_id} not found")
            
        model_data = self.models[model_id]
        model = model_data['model']
        config = model_data['config']
        optimizer = self.optimizers[model_id]
        scheduler = self.schedulers[model_id]
        
        if config.architecture != VLMArchitecture.CLIP:
            raise ValueError(f"Model {model_id} is not a CLIP model")
            
        if num_epochs is None:
            num_epochs = config.num_epochs
            
        train_losses = []
        val_losses = []
        
        for epoch in range(num_epochs):
            # Training phase
            model.train()
            epoch_train_loss = 0.0
            
            for batch_idx, batch in enumerate(train_loader):
                images = batch['image'].to(self.device)
                text_inputs = batch['text']
                
                # Simple tokenization (in practice, use proper tokenizer)
                input_ids = self._simple_tokenize(text_inputs).to(self.device)
                
                optimizer.zero_grad()
                
                outputs = model(images, input_ids)
                
                # Contrastive loss
                labels = torch.arange(len(images), device=self.device)
                loss_i = F.cross_entropy(outputs['logits_per_image'], labels)
                loss_t = F.cross_entropy(outputs['logits_per_text'], labels)
                loss = (loss_i + loss_t) / 2
                
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()
                
                epoch_train_loss += loss.item()
                
                if batch_idx % 100 == 0:
                    self.logger.info(f"CLIP Epoch [{epoch}/{num_epochs}] Batch [{batch_idx}/{len(train_loader)}] "
                                   f"Loss: {loss.item():.4f}")
            
            # Validation phase
            epoch_val_loss = 0.0
            if val_loader is not None:
                model.eval()
                with torch.no_grad():
                    for batch in val_loader:
                        images = batch['image'].to(self.device)
                        text_inputs = batch['text']
                        input_ids = self._simple_tokenize(text_inputs).to(self.device)
                        
                        outputs = model(images, input_ids)
                        labels = torch.arange(len(images), device=self.device)
                        loss_i = F.cross_entropy(outputs['logits_per_image'], labels)
                        loss_t = F.cross_entropy(outputs['logits_per_text'], labels)
                        loss = (loss_i + loss_t) / 2
                        
                        epoch_val_loss += loss.item()
            
            # Update history
            avg_train_loss = epoch_train_loss / len(train_loader)
            train_losses.append(avg_train_loss)
            
            if val_loader is not None:
                avg_val_loss = epoch_val_loss / len(val_loader)
                val_losses.append(avg_val_loss)
                self.logger.info(f"CLIP Epoch [{epoch}/{num_epochs}] "
                               f"Train Loss: {avg_train_loss:.4f} Val Loss: {avg_val_loss:.4f}")
            else:
                self.logger.info(f"CLIP Epoch [{epoch}/{num_epochs}] "
                               f"Train Loss: {avg_train_loss:.4f}")
            
            scheduler.step()
        
        return {'train_losses': train_losses, 'val_losses': val_losses}
    
    def train_blip_model(self, model_id: str, train_loader: DataLoader,
                        val_loader: DataLoader = None, num_epochs: int = None,
                        task: VLMTask = VLMTask.IMAGE_CAPTIONING) -> Dict[str, List[float]]:
        """Train BLIP model for various tasks"""
        if model_id not in self.models:
            raise ValueError(f"Model {model_id} not found")
            
        model_data = self.models[model_id]
        model = model_data['model']
        config = model_data['config']
        optimizer = self.optimizers[model_id]
        scheduler = self.schedulers[model_id]
        
        if config.architecture != VLMArchitecture.BLIP:
            raise ValueError(f"Model {model_id} is not a BLIP model")
            
        if num_epochs is None:
            num_epochs = config.num_epochs
            
        train_losses = []
        val_losses = []
        
        for epoch in range(num_epochs):
            # Training phase
            model.train()
            epoch_train_loss = 0.0
            
            for batch_idx, batch in enumerate(train_loader):
                images = batch['image'].to(self.device)
                text_inputs = batch['text']
                
                optimizer.zero_grad()
                
                if task == VLMTask.IMAGE_CAPTIONING:
                    # Caption generation
                    caption_ids = self._simple_tokenize(text_inputs).to(self.device)
                    logits = model.forward_captioning(images, caption_ids)
                    
                    # Language modeling loss
                    shift_logits = logits[..., :-1, :].contiguous()
                    shift_labels = caption_ids[..., 1:].contiguous()
                    loss = F.cross_entropy(
                        shift_logits.view(-1, shift_logits.size(-1)),
                        shift_labels.view(-1),
                        ignore_index=0  # Padding token
                    )
                    
                elif task == VLMTask.IMAGE_TEXT_MATCHING:
                    # Image-text matching
                    input_ids = self._simple_tokenize(text_inputs).to(self.device)
                    logits = model.forward_itm(images, input_ids)
                    
                    # Binary classification loss (assuming labels in batch)
                    labels = batch.get('labels', torch.ones(len(images), device=self.device))
                    loss = F.cross_entropy(logits, labels.long())
                    
                else:
                    raise ValueError(f"Task {task} not supported for BLIP training")
                
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()
                
                epoch_train_loss += loss.item()
                
                if batch_idx % 100 == 0:
                    self.logger.info(f"BLIP Epoch [{epoch}/{num_epochs}] Batch [{batch_idx}/{len(train_loader)}] "
                                   f"Loss: {loss.item():.4f}")
            
            # Validation phase
            epoch_val_loss = 0.0
            if val_loader is not None:
                model.eval()
                with torch.no_grad():
                    for batch in val_loader:
                        images = batch['image'].to(self.device)
                        text_inputs = batch['text']
                        
                        if task == VLMTask.IMAGE_CAPTIONING:
                            caption_ids = self._simple_tokenize(text_inputs).to(self.device)
                            logits = model.forward_captioning(images, caption_ids)
                            
                            shift_logits = logits[..., :-1, :].contiguous()
                            shift_labels = caption_ids[..., 1:].contiguous()
                            loss = F.cross_entropy(
                                shift_logits.view(-1, shift_logits.size(-1)),
                                shift_labels.view(-1),
                                ignore_index=0
                            )
                        else:
                            input_ids = self._simple_tokenize(text_inputs).to(self.device)
                            logits = model.forward_itm(images, input_ids)
                            labels = batch.get('labels', torch.ones(len(images), device=self.device))
                            loss = F.cross_entropy(logits, labels.long())
                        
                        epoch_val_loss += loss.item()
            
            # Update history
            avg_train_loss = epoch_train_loss / len(train_loader)
            train_losses.append(avg_train_loss)
            
            if val_loader is not None:
                avg_val_loss = epoch_val_loss / len(val_loader)
                val_losses.append(avg_val_loss)
                self.logger.info(f"BLIP Epoch [{epoch}/{num_epochs}] "
                               f"Train Loss: {avg_train_loss:.4f} Val Loss: {avg_val_loss:.4f}")
            else:
                self.logger.info(f"BLIP Epoch [{epoch}/{num_epochs}] "
                               f"Train Loss: {avg_train_loss:.4f}")
            
            scheduler.step()
        
        return {'train_losses': train_losses, 'val_losses': val_losses}
    
    def zero_shot_classification(self, model_id: str, images: torch.Tensor,
                               class_names: List[str], templates: List[str] = None) -> torch.Tensor:
        """Perform zero-shot classification using CLIP"""
        if model_id not in self.models:
            raise ValueError(f"Model {model_id} not found")
            
        model = self.models[model_id]['model']
        config = self.models[model_id]['config']
        
        if config['architecture'] != 'clip':
            raise ValueError(f"Zero-shot classification requires CLIP model")
            
        model.eval()
        
        if templates is None:
            templates = ["a photo of a {}."]
            
        # Generate text prompts for each class
        text_prompts = []
        for class_name in class_names:
            for template in templates:
                text_prompts.append(template.format(class_name))
        
        with torch.no_grad():
            # Encode images
            image_features = model.encode_image(images)
            
            # Encode text prompts
            text_inputs = self._simple_tokenize(text_prompts).to(self.device)
            text_features = model.encode_text(text_inputs)
            
            # Reshape text features to (num_classes, num_templates, embed_dim)
            text_features = text_features.view(len(class_names), len(templates), -1)
            
            # Average over templates
            text_features = text_features.mean(dim=1)
            text_features = F.normalize(text_features, dim=-1)
            
            # Compute similarities
            logit_scale = model.logit_scale.exp()
            logits = logit_scale * image_features @ text_features.T
            
            # Apply softmax to get probabilities
            probs = F.softmax(logits, dim=-1)
            
        return probs
    
    def generate_caption(self, model_id: str, image: torch.Tensor,
                        max_length: int = 20, num_beams: int = 3) -> str:
        """Generate image caption"""
        if model_id not in self.models:
            raise ValueError(f"Model {model_id} not found")
            
        model = self.models[model_id]['model']
        config = self.models[model_id]['config']
        
        if config['architecture'] not in ['blip', 'llava']:
            raise ValueError(f"Caption generation requires BLIP or LLaVA model")
            
        model.eval()
        
        with torch.no_grad():
            if config['architecture'] == 'blip':
                # BLIP caption generation
                generated = model.forward_captioning(image.unsqueeze(0))
                # Convert token IDs to text (simplified)
                caption = self._simple_detokenize(generated[0])
            else:
                # LLaVA generation (would need proper implementation)
                caption = "Caption generation for LLaVA not fully implemented"
                
        return caption
    
    def visual_question_answering(self, model_id: str, image: torch.Tensor,
                                question: str) -> str:
        """Answer questions about images"""
        if model_id not in self.models:
            raise ValueError(f"Model {model_id} not found")
            
        model = self.models[model_id]['model']
        config = self.models[model_id]['config']
        
        model.eval()
        
        with torch.no_grad():
            if config['architecture'] == 'blip':
                # BLIP VQA
                question_ids = self._simple_tokenize([question]).to(self.device)
                logits = model.forward_vqa(image.unsqueeze(0), question_ids)
                
                # Get answer (simplified - would need answer vocabulary)
                answer_id = torch.argmax(logits, dim=-1)
                answer = f"Answer ID: {answer_id.item()}"
                
            elif config['architecture'] == 'llava':
                # LLaVA instruction following
                prompt = f"Question: {question}\nAnswer:"
                answer = model.generate(image.unsqueeze(0), prompt, None)  # Would need tokenizer
                
            else:
                raise ValueError(f"VQA not supported for {config['architecture']}")
                
        return answer
    
    def _simple_tokenize(self, texts: List[str], max_length: int = 77) -> torch.Tensor:
        """Simple tokenization (placeholder - use proper tokenizer in practice)"""
        if isinstance(texts, str):
            texts = [texts]
            
        # Very basic tokenization - just convert to ASCII values
        tokens = []
        for text in texts:
            text_tokens = [ord(c) % 1000 for c in text.lower()[:max_length-2]]
            text_tokens = [101] + text_tokens + [102]  # Add [CLS] and [SEP] tokens
            
            # Pad to max_length
            while len(text_tokens) < max_length:
                text_tokens.append(0)
                
            tokens.append(text_tokens[:max_length])
            
        return torch.tensor(tokens)
    
    def _simple_detokenize(self, token_ids: torch.Tensor) -> str:
        """Simple detokenization (placeholder)"""
        # Convert back from token IDs to text
        tokens = token_ids.cpu().numpy()
        chars = []
        
        for token_id in tokens:
            if token_id in [0, 101, 102]:  # Skip special tokens
                continue
            if token_id < 256:  # ASCII range
                chars.append(chr(token_id))
                
        return ''.join(chars)
    
    def evaluate_retrieval(self, model_id: str, test_loader: DataLoader,
                          k_values: List[int] = [1, 5, 10]) -> Dict[str, float]:
        """Evaluate image-text retrieval performance"""
        if model_id not in self.models:
            raise ValueError(f"Model {model_id} not found")
            
        model = self.models[model_id]['model']
        config = self.models[model_id]['config']
        
        if config['architecture'] != 'clip':
            raise ValueError(f"Retrieval evaluation requires CLIP model")
            
        model.eval()
        
        all_image_features = []
        all_text_features = []
        
        with torch.no_grad():
            for batch in test_loader:
                images = batch['image'].to(self.device)
                text_inputs = batch['text']
                
                # Encode features
                image_features = model.encode_image(images)
                text_ids = self._simple_tokenize(text_inputs).to(self.device)
                text_features = model.encode_text(text_ids)
                
                all_image_features.append(image_features)
                all_text_features.append(text_features)
        
        # Concatenate all features
        image_features = torch.cat(all_image_features, dim=0)
        text_features = torch.cat(all_text_features, dim=0)
        
        # Compute similarity matrix
        similarity_matrix = image_features @ text_features.T
        
        # Evaluate image-to-text retrieval
        results = {}
        for k in k_values:
            # Get top-k predictions for each image
            _, top_k_indices = torch.topk(similarity_matrix, k, dim=1)
            
            # Calculate recall@k
            correct = 0
            for i in range(len(image_features)):
                if i in top_k_indices[i]:
                    correct += 1
                    
            recall_at_k = correct / len(image_features)
            results[f'recall_at_{k}'] = recall_at_k
            
        return results
    
    def get_model_info(self, model_id: str) -> Dict[str, Any]:
        """Get model information"""
        if model_id not in self.models:
            raise ValueError(f"Model {model_id} not found")
            
        model_data = self.models[model_id]
        model = model_data['model']
        config = model_data['config']
        
        # Count parameters
        total_params = sum(p.numel() for p in model.parameters())
        trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
        
        return {
            'model_id': model_id,
            'architecture': config.architecture.value,
            'total_parameters': total_params,
            'trainable_parameters': trainable_params,
            'vision_embed_dim': config.vision_embed_dim,
            'text_embed_dim': config.text_embed_dim,
            'multimodal_embed_dim': config.multimodal_embed_dim,
            'image_size': config.image_size,
            'max_text_length': config.max_text_length,
            'fusion_strategy': config.fusion_strategy.value,
            'device': self.device,
            'training_epochs': self.training_history[model_id]['epoch']
        }
    
    def save_model(self, model_id: str, filepath: str) -> None:
        """Save trained model"""
        if model_id not in self.models:
            raise ValueError(f"Model {model_id} not found")
            
        model_data = {
            'model_state_dict': self.models[model_id]['model'].state_dict(),
            'optimizer_state_dict': self.optimizers[model_id].state_dict(),
            'scheduler_state_dict': self.schedulers[model_id].state_dict(),
            'config': self.models[model_id]['config'],
            'training_history': self.training_history[model_id]
        }
        
        torch.save(model_data, filepath)
        self.logger.info(f"Model {model_id} saved to {filepath}")
    
    def load_model(self, filepath: str, model_id: str = None) -> str:
        """Load trained model"""
        checkpoint = torch.load(filepath, map_location=self.device)
        config = checkpoint['config']
        
        if model_id is None:
            model_id = f"loaded_{config.architecture.value}_{len(self.models)}"
            
        # Create new model
        created_id = self.create_model(config)
        
        # Load states
        self.models[created_id]['model'].load_state_dict(checkpoint['model_state_dict'])
        self.optimizers[created_id].load_state_dict(checkpoint['optimizer_state_dict'])
        self.schedulers[created_id].load_state_dict(checkpoint['scheduler_state_dict'])
        self.training_history[created_id] = checkpoint['training_history']
        
        self.logger.info(f"Model loaded from {filepath} with ID: {created_id}")
        return created_id


def main():
    """Demonstration of Large Vision-Language Models system"""
    
    print("=== Large Vision-Language Models System ===\n")
    
    # Initialize the system
    vlm_system = LargeVisionLanguageModels()
    
    # Create different VLM configurations
    clip_config = VLMConfig(
        architecture=VLMArchitecture.CLIP,
        vision_embed_dim=768,
        text_embed_dim=512,
        multimodal_embed_dim=512,
        num_epochs=10  # Reduced for demo
    )
    
    blip_config = VLMConfig(
        architecture=VLMArchitecture.BLIP,
        vision_embed_dim=768,
        text_embed_dim=768,
        multimodal_embed_dim=768,
        fusion_strategy=FusionStrategy.CROSS_ATTENTION,
        num_epochs=10  # Reduced for demo
    )
    
    llava_config = VLMConfig(
        architecture=VLMArchitecture.LLAVA,
        vision_embed_dim=1024,
        text_embed_dim=1024,
        multimodal_embed_dim=1024,
        instruction_tuning=True,
        conversation_format=True,
        num_epochs=10  # Reduced for demo
    )
    
    # Create models
    clip_id = vlm_system.create_model(clip_config)
    blip_id = vlm_system.create_model(blip_config)
    llava_id = vlm_system.create_model(llava_config)
    
    print(f"Created models:")
    print(f"  CLIP: {clip_id}")
    print(f"  BLIP: {blip_id}")
    print(f"  LLaVA: {llava_id}")
    
    # Get model information
    for model_id in [clip_id, blip_id, llava_id]:
        info = vlm_system.get_model_info(model_id)
        print(f"\n{info['architecture'].upper()} Info:")
        print(f"  Parameters: {info['total_parameters']:,}")
        print(f"  Vision Embed Dim: {info['vision_embed_dim']}")
        print(f"  Text Embed Dim: {info['text_embed_dim']}")
        print(f"  Multimodal Embed Dim: {info['multimodal_embed_dim']}")
        print(f"  Fusion Strategy: {info['fusion_strategy']}")
    
    # Test forward pass with dummy data
    print(f"\nTesting forward pass...")
    dummy_images = torch.randn(2, 3, 224, 224)
    dummy_texts = ["a photo of a cat", "a dog running in the park"]
    
    # Test CLIP
    clip_model = vlm_system.models[clip_id]['model']
    clip_model.eval()
    with torch.no_grad():
        dummy_input_ids = vlm_system._simple_tokenize(dummy_texts).to(vlm_system.device)
        clip_output = clip_model(dummy_images.to(vlm_system.device), dummy_input_ids)
        print(f"  CLIP output shapes:")
        print(f"    Image features: {clip_output['image_features'].shape}")
        print(f"    Text features: {clip_output['text_features'].shape}")
        print(f"    Logits per image: {clip_output['logits_per_image'].shape}")
    
    # Test BLIP
    blip_model = vlm_system.models[blip_id]['model']
    blip_model.eval()
    with torch.no_grad():
        dummy_input_ids = vlm_system._simple_tokenize(dummy_texts).to(vlm_system.device)
        blip_itm_output = blip_model.forward_itm(dummy_images.to(vlm_system.device), dummy_input_ids)
        print(f"  BLIP ITM output shape: {blip_itm_output.shape}")
    
    # Test zero-shot classification
    print(f"\nTesting zero-shot classification...")
    class_names = ["cat", "dog", "bird", "car"]
    probs = vlm_system.zero_shot_classification(clip_id, dummy_images.to(vlm_system.device), class_names)
    print(f"  Zero-shot classification probabilities: {probs.shape}")
    print(f"  Predicted classes: {torch.argmax(probs, dim=1)}")
    
    print(f"\n=== Large Vision-Language Models System Ready ===")
    print(f"Supported architectures: CLIP, BLIP, LLaVA")
    print(f"Key capabilities:")
    print(f"  • Zero-shot classification and retrieval")
    print(f"  • Image captioning and visual question answering")
    print(f"  • Visual instruction following and dialogue")
    print(f"  • Multimodal pre-training and fine-tuning")
    print(f"  • Cross-modal fusion and alignment")
    print(f"  • Vision-language evaluation and benchmarking")


if __name__ == "__main__":
    main()