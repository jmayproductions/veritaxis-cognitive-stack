#!/usr/bin/env python3
"""
Production Model System - Enterprise-Grade LoRA Deployment

This module provides a complete production-ready wrapper for A-grade LoRA models
with proper versioning, monitoring, error handling, and enterprise features.
"""

import os
import json
import time
import uuid
import logging
import hashlib
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional, Union, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn
from contextlib import contextmanager

# Configure production logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('production_models.log'),
        logging.StreamHandler()
    ]
)

@dataclass
class ModelMetadata:
    """Model metadata for production tracking"""
    model_id: str
    version: str
    name: str
    description: str
    architecture: str
    created_at: str
    author: str
    license: str
    training_sensitivity: float
    validation_grade: str
    performance_metrics: Dict[str, float]
    model_config: Dict[str, Any]
    file_hash: str
    size_mb: float
    tags: List[str]

@dataclass
class PredictionRequest:
    """Standardized prediction request format"""
    request_id: str
    visual_features: List[float]
    semantic_features: List[float]
    movement_features: List[float]
    metadata: Dict[str, Any]
    timestamp: str

@dataclass
class PredictionResponse:
    """Standardized prediction response format"""
    request_id: str
    prediction: List[float]
    confidence: float
    processing_time_ms: float
    model_id: str
    model_version: str
    timestamp: str
    status: str
    error_message: Optional[str] = None

class ProductionModelWrapper:
    """Enterprise-grade model wrapper with monitoring and validation"""
    
    def __init__(self, model_path: str, metadata: ModelMetadata):
        self.model_path = model_path
        self.metadata = metadata
        self.model = None
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.logger = logging.getLogger(f"ProductionModel.{metadata.model_id}")
        
        # Performance tracking
        self.prediction_count = 0
        self.total_processing_time = 0.0
        self.error_count = 0
        self.last_health_check = None
        
        # Load model
        self._load_model()
        
    def _load_model(self):
        """Load model with proper error handling and validation"""
        try:
            self.logger.info(f"Loading model {self.metadata.model_id} from {self.model_path}")
            
            # Verify file integrity
            if not self._verify_model_integrity():
                raise ValueError("Model file integrity check failed")
            
            # Load checkpoint
            checkpoint = torch.load(self.model_path, weights_only=False, map_location=self.device)
            
            # Import architecture dynamically
            from ultra_sensitive_trainer import UltraSensitiveLoRA
            
            # Create model instance
            config = self.metadata.model_config
            self.model = UltraSensitiveLoRA(
                input_dim=config['input_dim'],
                output_dim=config['output_dim'],
                rank=config['rank']
            ).to(self.device)
            
            # Load weights
            self.model.load_state_dict(checkpoint['model_state_dict'])
            self.model.eval()
            
            self.logger.info(f"Model {self.metadata.model_id} loaded successfully on {self.device}")
            
        except Exception as e:
            self.logger.error(f"Failed to load model {self.metadata.model_id}: {str(e)}")
            raise
    
    def _verify_model_integrity(self) -> bool:
        """Verify model file integrity using hash"""
        try:
            with open(self.model_path, 'rb') as f:
                file_hash = hashlib.sha256(f.read()).hexdigest()
            return file_hash == self.metadata.file_hash
        except Exception:
            return False
    
    def predict(self, request: PredictionRequest) -> PredictionResponse:
        """Make prediction with full monitoring and error handling"""
        start_time = time.time()
        
        try:
            # Validate input
            self._validate_input(request)
            
            # Prepare input tensor
            input_tensor = self._prepare_input_tensor(request)
            
            # Make prediction
            with torch.no_grad():
                model_output = self.model(input_tensor)
                prediction = model_output['output'].cpu().numpy().flatten().tolist()
                
                # Calculate confidence based on attention weights
                attention_weights = model_output.get('attention_weights')
                confidence = self._calculate_confidence(attention_weights)
            
            processing_time = (time.time() - start_time) * 1000
            
            # Update metrics
            self.prediction_count += 1
            self.total_processing_time += processing_time
            
            # Create response
            response = PredictionResponse(
                request_id=request.request_id,
                prediction=prediction,
                confidence=confidence,
                processing_time_ms=processing_time,
                model_id=self.metadata.model_id,
                model_version=self.metadata.version,
                timestamp=datetime.now(timezone.utc).isoformat(),
                status="success"
            )
            
            self.logger.info(f"Prediction completed for {request.request_id} in {processing_time:.2f}ms")
            return response
            
        except Exception as e:
            self.error_count += 1
            processing_time = (time.time() - start_time) * 1000
            
            self.logger.error(f"Prediction failed for {request.request_id}: {str(e)}")
            
            return PredictionResponse(
                request_id=request.request_id,
                prediction=[],
                confidence=0.0,
                processing_time_ms=processing_time,
                model_id=self.metadata.model_id,
                model_version=self.metadata.version,
                timestamp=datetime.now(timezone.utc).isoformat(),
                status="error",
                error_message=str(e)
            )
    
    def _validate_input(self, request: PredictionRequest):
        """Validate input data format and ranges"""
        # Check feature dimensions
        expected_dims = {
            'visual_features': 1536,
            'semantic_features': 64,
            'movement_features': 32
        }
        
        for feature_type, expected_dim in expected_dims.items():
            features = getattr(request, feature_type)
            if len(features) != expected_dim:
                raise ValueError(f"{feature_type} must have {expected_dim} dimensions, got {len(features)}")
        
        # Check for NaN/Inf values
        all_features = (request.visual_features + 
                       request.semantic_features + 
                       request.movement_features)
        
        if any(not np.isfinite(x) for x in all_features):
            raise ValueError("Input contains NaN or infinite values")
    
    def _prepare_input_tensor(self, request: PredictionRequest) -> torch.Tensor:
        """Prepare input tensor from request"""
        # Concatenate all features
        features = (request.visual_features + 
                   request.semantic_features + 
                   request.movement_features)
        
        # Convert to tensor
        input_tensor = torch.tensor([features], dtype=torch.float32).to(self.device)
        return input_tensor
    
    def _calculate_confidence(self, attention_weights) -> float:
        """Calculate prediction confidence from attention weights"""
        if attention_weights is None:
            return 0.5  # Default confidence
        
        # Use attention entropy as confidence measure
        try:
            attention = attention_weights.cpu().numpy()
            entropy = -np.sum(attention * np.log(attention + 1e-8))
            confidence = 1.0 - (entropy / np.log(attention.shape[-1]))
            return float(np.clip(confidence, 0.0, 1.0))
        except:
            return 0.5
    
    def health_check(self) -> Dict[str, Any]:
        """Comprehensive health check"""
        try:
            # Create test input
            test_request = PredictionRequest(
                request_id=f"health_check_{uuid.uuid4().hex[:8]}",
                visual_features=[0.0] * 1536,
                semantic_features=[0.0] * 64,
                movement_features=[0.0] * 32,
                metadata={},
                timestamp=datetime.now(timezone.utc).isoformat()
            )
            
            # Test prediction
            response = self.predict(test_request)
            health_status = response.status == "success"
            
            # Calculate performance metrics
            avg_processing_time = (self.total_processing_time / self.prediction_count 
                                 if self.prediction_count > 0 else 0.0)
            
            error_rate = (self.error_count / self.prediction_count 
                         if self.prediction_count > 0 else 0.0)
            
            health_report = {
                "status": "healthy" if health_status else "unhealthy",
                "model_id": self.metadata.model_id,
                "model_version": self.metadata.version,
                "device": str(self.device),
                "prediction_count": self.prediction_count,
                "error_count": self.error_count,
                "error_rate": error_rate,
                "avg_processing_time_ms": avg_processing_time,
                "last_check": datetime.now(timezone.utc).isoformat(),
                "memory_usage_mb": self._get_memory_usage(),
                "model_loaded": self.model is not None
            }
            
            self.last_health_check = health_report
            return health_report
            
        except Exception as e:
            self.logger.error(f"Health check failed: {str(e)}")
            return {
                "status": "unhealthy",
                "error": str(e),
                "model_id": self.metadata.model_id,
                "last_check": datetime.now(timezone.utc).isoformat()
            }
    
    def _get_memory_usage(self) -> float:
        """Get GPU/CPU memory usage in MB"""
        try:
            if self.device.type == 'cuda':
                return torch.cuda.memory_allocated(self.device) / 1024 / 1024
            else:
                # For CPU, estimate model size
                total_params = sum(p.numel() for p in self.model.parameters())
                return total_params * 4 / 1024 / 1024  # 4 bytes per float32
        except:
            return 0.0
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get detailed performance metrics"""
        return {
            "model_id": self.metadata.model_id,
            "prediction_count": self.prediction_count,
            "error_count": self.error_count,
            "total_processing_time_ms": self.total_processing_time,
            "avg_processing_time_ms": (self.total_processing_time / self.prediction_count 
                                     if self.prediction_count > 0 else 0.0),
            "error_rate": (self.error_count / self.prediction_count 
                          if self.prediction_count > 0 else 0.0),
            "last_health_check": self.last_health_check,
            "uptime_seconds": time.time() - self._start_time if hasattr(self, '_start_time') else 0
        }

class ProductionModelRegistry:
    """Centralized registry for production models"""
    
    def __init__(self, registry_path: str = "production_model_registry"):
        self.registry_path = Path(registry_path)
        self.registry_path.mkdir(exist_ok=True)
        
        self.models: Dict[str, ProductionModelWrapper] = {}
        self.metadata_file = self.registry_path / "model_registry.json"
        
        # Load existing models
        self._load_registry()
        
        self.logger = logging.getLogger("ProductionModelRegistry")
    
    def register_model(self, model_path: str, metadata: ModelMetadata) -> bool:
        """Register a new production model"""
        try:
            # Validate model file exists
            if not Path(model_path).exists():
                raise FileNotFoundError(f"Model file not found: {model_path}")
            
            # Calculate file hash
            with open(model_path, 'rb') as f:
                file_hash = hashlib.sha256(f.read()).hexdigest()
            metadata.file_hash = file_hash
            
            # Calculate file size
            metadata.size_mb = Path(model_path).stat().st_size / 1024 / 1024
            
            # Copy model to registry
            registry_model_path = self.registry_path / f"{metadata.model_id}_{metadata.version}.pth"
            import shutil
            shutil.copy2(model_path, registry_model_path)
            
            # Create wrapper
            wrapper = ProductionModelWrapper(str(registry_model_path), metadata)
            wrapper._start_time = time.time()
            
            # Register
            self.models[metadata.model_id] = wrapper
            
            # Save metadata
            self._save_registry()
            
            self.logger.info(f"Model {metadata.model_id} v{metadata.version} registered successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to register model {metadata.model_id}: {str(e)}")
            return False
    
    def get_model(self, model_id: str) -> Optional[ProductionModelWrapper]:
        """Get model wrapper by ID"""
        return self.models.get(model_id)
    
    def list_models(self) -> List[ModelMetadata]:
        """List all registered models"""
        return [wrapper.metadata for wrapper in self.models.values()]
    
    def health_check_all(self) -> Dict[str, Any]:
        """Run health checks on all models"""
        results = {}
        for model_id, wrapper in self.models.items():
            results[model_id] = wrapper.health_check()
        return results
    
    def _load_registry(self):
        """Load existing model registry"""
        if not self.metadata_file.exists():
            return
        
        try:
            with open(self.metadata_file, 'r') as f:
                registry_data = json.load(f)
            
            for model_data in registry_data.get('models', []):
                metadata = ModelMetadata(**model_data)
                model_path = self.registry_path / f"{metadata.model_id}_{metadata.version}.pth"
                
                if model_path.exists():
                    wrapper = ProductionModelWrapper(str(model_path), metadata)
                    wrapper._start_time = time.time()
                    self.models[metadata.model_id] = wrapper
                    
        except Exception as e:
            self.logger.error(f"Failed to load registry: {str(e)}")
    
    def _save_registry(self):
        """Save model registry metadata"""
        try:
            registry_data = {
                "last_updated": datetime.now(timezone.utc).isoformat(),
                "models": [asdict(wrapper.metadata) for wrapper in self.models.values()]
            }
            
            with open(self.metadata_file, 'w') as f:
                json.dump(registry_data, f, indent=2)
                
        except Exception as e:
            self.logger.error(f"Failed to save registry: {str(e)}")

def create_production_metadata(model_path: str, model_name: str) -> ModelMetadata:
    """Create production metadata from existing model"""
    # Load model to extract information
    checkpoint = torch.load(model_path, weights_only=False, map_location='cpu')
    
    return ModelMetadata(
        model_id=f"lora_{uuid.uuid4().hex[:8]}",
        version="1.0.0",
        name=model_name,
        description=f"Production A-grade LoRA model: {model_name}",
        architecture="UltraSensitiveLoRA",
        created_at=datetime.now(timezone.utc).isoformat(),
        author="PixelTrainer System",
        license="MIT",
        training_sensitivity=checkpoint.get('sensitivity_ratio', 0.0),
        validation_grade="A" if checkpoint.get('sensitivity_ratio', 0.0) > 0.5 else "B+",
        performance_metrics={
            "training_loss": checkpoint.get('loss', 0.0),
            "sensitivity_ratio": checkpoint.get('sensitivity_ratio', 0.0),
            "epoch": checkpoint.get('epoch', 0)
        },
        model_config=checkpoint.get('model_config', {
            'input_dim': 1632,
            'output_dim': 16,
            'rank': 8
        }),
        file_hash="",  # Will be calculated during registration
        size_mb=0.0,   # Will be calculated during registration
        tags=["production", "a-grade", "ultra-sensitive", "lora"]
    )

if __name__ == "__main__":
    # Example usage
    print("🏭 PRODUCTION MODEL SYSTEM")
    print("=" * 50)
    
    # Create registry
    registry = ProductionModelRegistry()
    
    # Register our A-grade model
    a_grade_model_path = "complete_lora_output/100_Seaside_Environment/100_Seaside_Environment_ultra_lora.pth"
    
    if Path(a_grade_model_path).exists():
        metadata = create_production_metadata(a_grade_model_path, "Seaside Environment A-Grade")
        success = registry.register_model(a_grade_model_path, metadata)
        
        if success:
            print(f"✅ A-grade model registered: {metadata.model_id}")
            
            # Test the model
            model_wrapper = registry.get_model(metadata.model_id)
            health = model_wrapper.health_check()
            
            print(f"🏥 Health Status: {health['status']}")
            print(f"📊 Average Processing: {health['avg_processing_time_ms']:.2f}ms")
            print(f"💾 Memory Usage: {health['memory_usage_mb']:.2f}MB")
        else:
            print("❌ Failed to register model")
    else:
        print(f"❌ Model file not found: {a_grade_model_path}")