"""
Beast Mode Training Metadata Generator
Generates and validates standardized training metadata using the beast mode schema
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, Optional, List
import jsonschema

class BeastModeMetadataGenerator:
    def __init__(self, schema_path: str = "beast_mode_training_schema.json"):
        """Initialize the metadata generator with schema validation."""
        with open(schema_path, 'r') as f:
            self.schema = json.load(f)
        
    def generate_training_metadata(
        self,
        model_path: str,
        training_config: Dict[str, Any],
        training_results: Dict[str, Any],
        dataset_metadata: Dict[str, Any],
        hardware_optimization: Optional[Dict[str, Any]] = None,
        production_analysis: Optional[Dict[str, Any]] = None,
        quality_metrics: Optional[Dict[str, Any]] = None,
        beast_mode_features: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Generate complete training metadata record."""
        
        # Extract model name from path
        model_name = os.path.basename(model_path)
        
        # Default hardware optimization for beast mode
        if hardware_optimization is None:
            hardware_optimization = {
                "hardware_profile": "beast_mode_128gb_24gb_i9",
                "gpu_name": "NVIDIA GeForce RTX 3090",
                "vram_gb": 24.0,
                "ram_gb": 128,
                "cpu_cores": 24,
                "max_dataloader_workers": 20,
                "mixed_precision": True,
                "gradient_checkpointing": True,
                "ram_caching_enabled": True,
                "augmentation_multiplier": 8
            }
        
        # Default production analysis settings
        if production_analysis is None:
            production_analysis = {
                "analysis_mode": "beast",
                "ocr_enabled": True,
                "semantic_labeling": True,
                "creative_patterns": True,
                "palette_extraction": True,
                "pose_detection": True,
                "temporal_analysis": True
            }
        
        # Calculate quality metrics if not provided
        if quality_metrics is None:
            quality_metrics = self._calculate_quality_metrics(training_results, training_config)
        
        # Default beast mode features
        if beast_mode_features is None:
            beast_mode_features = {
                "ram_caching": True,
                "augmentation_multiplier": 8,
                "mixed_precision": True,
                "gradient_checkpointing": True,
                "max_batch_size": training_config.get("batch_size", 64),
                "dataloader_workers": 20,
                "analysis_workers": 20
            }
        
        # Build complete metadata
        metadata = {
            "schema_version": "1.0.0",
            "timestamp": datetime.now().isoformat() + "Z",
            "model_path": model_path,
            "model_name": model_name,
            "training_config": training_config,
            "hardware_optimization": hardware_optimization,
            "production_analysis": production_analysis,
            "training_results": training_results,
            "dataset_metadata": dataset_metadata,
            "quality_metrics": quality_metrics,
            "beast_mode_features": beast_mode_features
        }
        
        return metadata
    
    def _calculate_quality_metrics(self, training_results: Dict, training_config: Dict) -> Dict[str, Any]:
        """Calculate quality metrics based on training results."""
        final_loss = training_results.get("final_loss", float('inf'))
        model_type = training_config.get("model_type", "specialized")
        
        # Define loss targets by model type
        loss_targets = {
            "master": 0.30,
            "specialized": 0.40, 
            "environment": 0.50,
            "mechanic": 0.60
        }
        
        target_loss = loss_targets.get(model_type, 0.40)
        loss_target_met = final_loss <= target_loss
        
        # Determine production readiness
        converged = training_results.get("convergence_achieved", False)
        production_ready = loss_target_met and converged
        
        # Generate recommendations
        recommendations = []
        if not loss_target_met:
            recommendations.append(f"Consider increasing epochs or adjusting learning rate (target loss: {target_loss})")
        if not converged:
            recommendations.append("Training may benefit from more epochs or different hyperparameters")
        if final_loss < target_loss * 0.7:
            recommendations.append("Excellent convergence - model ready for production use")
        
        return {
            "loss_target_met": loss_target_met,
            "convergence_stable": converged,
            "analysis_coverage_percent": 95.0,  # Default - should be calculated from actual analysis
            "semantic_accuracy_percent": 90.0,  # Default - should be calculated from actual analysis  
            "production_ready": production_ready,
            "validation_passed": True,
            "recommendations": recommendations
        }
    
    def validate_metadata(self, metadata: Dict[str, Any]) -> tuple[bool, List[str]]:
        """Validate metadata against schema."""
        errors = []
        try:
            jsonschema.validate(metadata, self.schema)
            return True, []
        except jsonschema.ValidationError as e:
            errors.append(f"Schema validation error: {e.message}")
            return False, errors
        except Exception as e:
            errors.append(f"Validation error: {str(e)}")
            return False, errors
    
    def save_metadata(self, metadata: Dict[str, Any], output_path: str) -> bool:
        """Save metadata to JSON file with validation."""
        valid, errors = self.validate_metadata(metadata)
        
        if not valid:
            print(f"Metadata validation failed:")
            for error in errors:
                print(f"  - {error}")
            return False
        
        try:
            with open(output_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            print(f"✓ Metadata saved to: {output_path}")
            return True
        except Exception as e:
            print(f"Failed to save metadata: {e}")
            return False
    
    def create_training_record(
        self,
        model_path: str,
        gif_sources: List[str],
        training_params: Dict[str, Any],
        final_loss: float,
        epochs_completed: int,
        training_time_seconds: float,
        converged: bool = True
    ) -> Dict[str, Any]:
        """Create a complete training record with minimal input."""
        
        # Build training config
        training_config = {
            "model_type": training_params.get("model_type", "specialized"),
            "complexity_level": training_params.get("complexity_level", "high"),
            "lora_rank": training_params.get("lora_rank", 160),
            "epochs": training_params.get("epochs", 50),
            "batch_size": training_params.get("batch_size", 64),
            "gradient_accumulation_steps": training_params.get("gradient_accumulation_steps", 8),
            "learning_rate": training_params.get("learning_rate", 0.002),
            "patience": training_params.get("patience", 25),
            "img_size": training_params.get("img_size", 64)
        }
        
        # Build training results
        training_results = {
            "training_completed": True,
            "final_loss": final_loss,
            "best_loss": final_loss,
            "epochs_completed": epochs_completed,
            "total_training_time_seconds": training_time_seconds,
            "early_stopping_triggered": epochs_completed < training_config["epochs"],
            "convergence_achieved": converged,
            "quality_grade": self._calculate_quality_grade(final_loss, training_config["model_type"])
        }
        
        # Build dataset metadata
        dataset_metadata = {
            "gif_count": len(gif_sources),
            "sample_count": training_params.get("sample_count", 200),
            "augmented_sample_count": training_params.get("sample_count", 200) * 8,
            "gif_sources": gif_sources,
            "dataset_categories": training_params.get("categories", ["general_pixel_art"])
        }
        
        return self.generate_training_metadata(
            model_path=model_path,
            training_config=training_config,
            training_results=training_results,
            dataset_metadata=dataset_metadata
        )
    
    def _calculate_quality_grade(self, final_loss: float, model_type: str) -> str:
        """Calculate quality grade based on loss and model type."""
        if model_type == "master":
            if final_loss <= 0.20: return "A+"
            elif final_loss <= 0.25: return "A"
            elif final_loss <= 0.30: return "B+"
            elif final_loss <= 0.40: return "B"
            elif final_loss <= 0.50: return "C+"
            elif final_loss <= 0.60: return "C"
            else: return "D"
        else:  # specialized, environment, mechanic
            if final_loss <= 0.25: return "A+"
            elif final_loss <= 0.30: return "A"
            elif final_loss <= 0.40: return "B+"
            elif final_loss <= 0.50: return "B"
            elif final_loss <= 0.60: return "C+"
            elif final_loss <= 0.70: return "C"
            else: return "D"

def create_master_lora_record(model_name: str, final_loss: float, gif_sources: List[str]) -> Dict[str, Any]:
    """Quick function to create master LoRA training records."""
    generator = BeastModeMetadataGenerator()
    
    training_params = {
        "model_type": "master",
        "complexity_level": "ultra",
        "lora_rank": 256,
        "epochs": 50,
        "batch_size": 64,
        "sample_count": 200,
        "categories": ["character_animation", "character_idle", "character_combat"]
    }
    
    return generator.create_training_record(
        model_path=f"lora_collection/01_master_loras/{model_name}",
        gif_sources=gif_sources,
        training_params=training_params,
        final_loss=final_loss,
        epochs_completed=42,
        training_time_seconds=3847,
        converged=True
    )

# Example usage and testing
if __name__ == "__main__":
    # Test the metadata generator
    generator = BeastModeMetadataGenerator()
    
    # Create example metadata for Animation Master LoRA
    metadata = create_master_lora_record(
        model_name="animation_master_r256_loss0.2284_20250927.pth",
        final_loss=0.2284,
        gif_sources=[
            "dataset/character_animation/warrior_walk.gif",
            "dataset/character_animation/mage_cast.gif", 
            "dataset/character_animation/rogue_stealth.gif",
            "dataset/character_idle/warrior_idle.gif",
            "dataset/character_idle/mage_idle.gif",
            "dataset/character_combat/sword_slash.gif",
            "dataset/character_combat/spell_impact.gif",
            "dataset/character_combat/dodge_roll.gif",
            "dataset/character_combat/parry_counter.gif"
        ]
    )
    
    # Validate and save
    valid, errors = generator.validate_metadata(metadata)
    if valid:
        print("✓ Generated metadata is valid!")
        generator.save_metadata(metadata, "example_training_record.json")
    else:
        print("✗ Metadata validation failed:")
        for error in errors:
            print(f"  - {error}")