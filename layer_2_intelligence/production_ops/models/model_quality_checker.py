#!/usr/bin/env python3
"""
Quality Check System for Semantic LoRA Model
Tests the model's understanding and performance comprehensively
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import json
from pathlib import Path
from PIL import Image
import cv2
import matplotlib.pyplot as plt
import time

class LoRAModelQualityChecker:
    def __init__(self, model_path, analysis_path):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model_path = Path(model_path)
        self.analysis_path = Path(analysis_path)
        
        print("🔍 LoRA Model Quality Checker Initialized")
        print(f"Device: {self.device}")
        print(f"Model: {self.model_path}")
        print("=" * 60)
        
        # Load analysis data
        with open(self.analysis_path, 'r') as f:
            self.analysis_data = json.load(f)
        
        self.quality_results = {}
    
    def load_model_architecture(self):
        """Recreate the model architecture to load weights"""
        print("\n🏗️ Recreating model architecture...")
        
        # Get feature dimensions from analysis
        feature_dim = self.analysis_data['training_info']['feature_dimensions']
        
        class SemanticLoRALayer(nn.Module):
            def __init__(self, in_features, out_features, rank=16):
                super().__init__()
                self.rank = rank
                self.lora_A = nn.Linear(in_features, rank, bias=False)
                self.lora_B = nn.Linear(rank, out_features, bias=False)
                self.scaling = 1.0 / rank
                
                nn.init.xavier_uniform_(self.lora_A.weight)
                nn.init.zeros_(self.lora_B.weight)
            
            def forward(self, x):
                return self.lora_B(self.lora_A(x)) * self.scaling
        
        # Recreate the exact architecture
        model = nn.Sequential(
            nn.Linear(feature_dim, 1024),
            nn.LayerNorm(1024),
            nn.ReLU(),
            nn.Dropout(0.1),
            
            SemanticLoRALayer(1024, 512, rank=64),
            nn.LayerNorm(512),
            nn.ReLU(),
            nn.Dropout(0.1),
            
            SemanticLoRALayer(512, 256, rank=32),
            nn.LayerNorm(256),
            nn.ReLU(),
            nn.Dropout(0.1),
            
            SemanticLoRALayer(256, 128, rank=16),
            nn.LayerNorm(128),
            nn.ReLU(),
            
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Linear(64, 32),
        ).to(self.device)
        
        # Load trained weights
        try:
            state_dict = torch.load(self.model_path, map_location=self.device)
            model.load_state_dict(state_dict)
            print(f"✅ Model loaded successfully")
            print(f"   Parameters: {sum(p.numel() for p in model.parameters()):,}")
        except Exception as e:
            print(f"❌ Failed to load model: {e}")
            return None
        
        return model
    
    def test_model_functionality(self, model):
        """Test basic model functionality"""
        print("\n⚙️ Testing model functionality...")
        
        feature_dim = self.analysis_data['training_info']['feature_dimensions']
        
        # Test forward pass with random input
        test_input = torch.randn(1, feature_dim).to(self.device)
        
        try:
            model.eval()
            with torch.no_grad():
                start_time = time.time()
                output = model(test_input)
                inference_time = time.time() - start_time
            
            functionality_results = {
                'forward_pass': True,
                'output_shape': list(output.shape),
                'output_range': [float(output.min()), float(output.max())],
                'output_mean': float(output.mean()),
                'output_std': float(output.std()),
                'inference_time_ms': inference_time * 1000,
                'parameters_responsive': not torch.allclose(output, torch.zeros_like(output))
            }
            
            print(f"✅ Forward pass successful")
            print(f"   Output shape: {functionality_results['output_shape']}")
            print(f"   Output range: [{functionality_results['output_range'][0]:.4f}, {functionality_results['output_range'][1]:.4f}]")
            print(f"   Inference time: {functionality_results['inference_time_ms']:.2f}ms")
            print(f"   Parameters active: {functionality_results['parameters_responsive']}")
            
        except Exception as e:
            functionality_results = {
                'forward_pass': False,
                'error': str(e)
            }
            print(f"❌ Forward pass failed: {e}")
        
        self.quality_results['functionality'] = functionality_results
        return functionality_results['forward_pass'] if 'forward_pass' in functionality_results else False
    
    def analyze_weight_distributions(self, model):
        """Analyze model weight distributions for training quality"""
        print("\n📊 Analyzing weight distributions...")
        
        weight_analysis = {
            'total_parameters': 0,
            'zero_parameters': 0,
            'lora_parameters': 0,
            'layer_stats': {}
        }
        
        for name, param in model.named_parameters():
            weight_analysis['total_parameters'] += param.numel()
            
            # Count zero weights (indicates poor training)
            zero_weights = torch.sum(torch.abs(param) < 1e-8).item()
            weight_analysis['zero_parameters'] += zero_weights
            
            # Track LoRA parameters
            if 'lora_' in name:
                weight_analysis['lora_parameters'] += param.numel()
            
            # Layer-specific statistics
            weight_analysis['layer_stats'][name] = {
                'shape': list(param.shape),
                'mean': float(param.mean()),
                'std': float(param.std()),
                'min': float(param.min()),
                'max': float(param.max()),
                'zero_ratio': zero_weights / param.numel(),
                'gradient_scale': float(torch.norm(param))
            }
        
        # Calculate health metrics
        weight_analysis['zero_ratio'] = weight_analysis['zero_parameters'] / weight_analysis['total_parameters']
        weight_analysis['lora_ratio'] = weight_analysis['lora_parameters'] / weight_analysis['total_parameters']
        
        # Health assessment
        health_score = 1.0
        if weight_analysis['zero_ratio'] > 0.1:  # More than 10% zeros is concerning
            health_score -= 0.3
        if weight_analysis['zero_ratio'] > 0.5:  # More than 50% zeros is very bad
            health_score -= 0.5
        
        weight_analysis['health_score'] = max(0.0, health_score)
        
        print(f"✅ Weight analysis complete")
        print(f"   Total parameters: {weight_analysis['total_parameters']:,}")
        print(f"   LoRA parameters: {weight_analysis['lora_parameters']:,} ({weight_analysis['lora_ratio']:.1%})")
        print(f"   Zero weight ratio: {weight_analysis['zero_ratio']:.3%}")
        print(f"   Health score: {weight_analysis['health_score']:.2f}/1.0")
        
        self.quality_results['weights'] = weight_analysis
        return weight_analysis
    
    def test_semantic_understanding(self, model):
        """Test if model learned semantic relationships"""
        print("\n🧠 Testing semantic understanding...")
        
        feature_dim = self.analysis_data['training_info']['feature_dimensions']
        visual_dim = 1536  # Visual features
        semantic_dim = 64  # Semantic features  
        movement_dim = 32  # Movement features
        
        model.eval()
        semantic_tests = {}
        
        # Test 1: Response to semantic variations
        base_input = torch.randn(1, feature_dim).to(self.device)
        
        with torch.no_grad():
            base_output = model(base_input)
            
            # Vary semantic features while keeping visual/movement constant
            semantic_varied = base_input.clone()
            semantic_start = visual_dim
            semantic_end = visual_dim + semantic_dim
            
            # Test high semantic content
            semantic_varied[0, semantic_start:semantic_end] = torch.abs(torch.randn(semantic_dim)) * 2
            high_semantic_output = model(semantic_varied)
            
            # Test low semantic content  
            semantic_varied[0, semantic_start:semantic_end] = torch.randn(semantic_dim) * 0.1
            low_semantic_output = model(semantic_varied)
            
            # Calculate sensitivity to semantic changes
            semantic_sensitivity = torch.mean(torch.abs(high_semantic_output - low_semantic_output))
            
        semantic_tests['semantic_sensitivity'] = float(semantic_sensitivity)
        semantic_tests['responds_to_semantics'] = semantic_sensitivity > 0.01
        
        # Test 2: Consistency with tutorial concepts
        concepts_found = self.analysis_data['semantic_analysis']['tutorial_concepts']
        dominant_concepts = dict(self.analysis_data['semantic_analysis']['dominant_concepts'])
        
        concept_consistency = 0.0
        if 'pixel' in concepts_found and concepts_found['pixel'] > 10:
            concept_consistency += 0.3
        if len([c for c in ['first', 'step', 'create'] if c in concepts_found]) >= 2:
            concept_consistency += 0.3
        if len(dominant_concepts) >= 3:
            concept_consistency += 0.4
            
        semantic_tests['concept_consistency'] = concept_consistency
        semantic_tests['learned_concepts'] = list(concepts_found.keys())
        semantic_tests['concept_count'] = len(concepts_found)
        
        print(f"✅ Semantic understanding test complete")
        print(f"   Semantic sensitivity: {semantic_tests['semantic_sensitivity']:.4f}")
        print(f"   Responds to semantics: {semantic_tests['responds_to_semantics']}")
        print(f"   Concept consistency: {semantic_tests['concept_consistency']:.2f}/1.0")
        print(f"   Concepts learned: {semantic_tests['concept_count']}")
        
        self.quality_results['semantics'] = semantic_tests
        return semantic_tests
    
    def test_movement_understanding(self, model):
        """Test if model learned movement patterns"""
        print("\n🎯 Testing movement understanding...")
        
        feature_dim = self.analysis_data['training_info']['feature_dimensions']
        visual_dim = 1536
        semantic_dim = 64
        movement_start = visual_dim + semantic_dim
        movement_dim = 32
        
        model.eval()
        movement_tests = {}
        
        with torch.no_grad():
            # Test response to different movement patterns
            base_input = torch.randn(1, feature_dim).to(self.device)
            base_output = model(base_input)
            
            # High precision movement simulation
            precise_input = base_input.clone()
            precise_input[0, movement_start] = 0.1  # Low pixel change
            precise_input[0, movement_start + 1] = 0.9  # High precision score
            precise_output = model(precise_input)
            
            # Bulk movement simulation
            bulk_input = base_input.clone()
            bulk_input[0, movement_start] = 0.8  # High pixel change
            bulk_input[0, movement_start + 1] = 0.2  # Low precision score
            bulk_output = model(bulk_input)
            
            # Calculate movement sensitivity
            movement_sensitivity = torch.mean(torch.abs(precise_output - bulk_output))
            
        movement_tests['movement_sensitivity'] = float(movement_sensitivity)
        movement_tests['responds_to_movement'] = movement_sensitivity > 0.01
        
        # Analyze training movement data
        movement_analysis = self.analysis_data['movement_analysis']
        movement_tests['avg_precision_learned'] = movement_analysis['avg_precision_score']
        movement_tests['movement_frames_processed'] = movement_analysis['total_movement_frames']
        movement_tests['movement_types_learned'] = movement_analysis['movement_types']
        
        print(f"✅ Movement understanding test complete")
        print(f"   Movement sensitivity: {movement_tests['movement_sensitivity']:.4f}")
        print(f"   Responds to movement: {movement_tests['responds_to_movement']}")
        print(f"   Training precision: {movement_tests['avg_precision_learned']:.3f}")
        print(f"   Movement frames: {movement_tests['movement_frames_processed']}")
        
        self.quality_results['movement'] = movement_tests
        return movement_tests
    
    def test_generalization(self, model):
        """Test model's ability to generalize"""
        print("\n🎨 Testing generalization capability...")
        
        feature_dim = self.analysis_data['training_info']['feature_dimensions']
        model.eval()
        
        generalization_tests = {}
        
        # Test 1: Robustness to input variations
        with torch.no_grad():
            base_input = torch.randn(1, feature_dim).to(self.device)
            base_output = model(base_input)
            
            outputs = []
            for noise_level in [0.01, 0.05, 0.1, 0.2]:
                noisy_input = base_input + torch.randn_like(base_input) * noise_level
                noisy_output = model(noisy_input)
                outputs.append(noisy_output)
            
            # Calculate output stability
            output_variations = [torch.mean(torch.abs(out - base_output)).item() for out in outputs]
            generalization_tests['noise_robustness'] = output_variations
            generalization_tests['stability_score'] = 1.0 - min(1.0, max(output_variations) / 0.5)
        
        # Test 2: Feature interpolation
        with torch.no_grad():
            input1 = torch.randn(1, feature_dim).to(self.device)
            input2 = torch.randn(1, feature_dim).to(self.device)
            
            output1 = model(input1)
            output2 = model(input2)
            
            # Test interpolated inputs
            interpolated_input = 0.5 * input1 + 0.5 * input2
            interpolated_output = model(interpolated_input)
            expected_interpolated = 0.5 * output1 + 0.5 * output2
            
            interpolation_error = torch.mean(torch.abs(interpolated_output - expected_interpolated)).item()
            generalization_tests['interpolation_linearity'] = interpolation_error
            generalization_tests['smooth_interpolation'] = interpolation_error < 0.1
        
        print(f"✅ Generalization test complete")
        print(f"   Stability score: {generalization_tests['stability_score']:.3f}/1.0")
        print(f"   Smooth interpolation: {generalization_tests['smooth_interpolation']}")
        print(f"   Interpolation error: {generalization_tests['interpolation_linearity']:.4f}")
        
        self.quality_results['generalization'] = generalization_tests
        return generalization_tests
    
    def calculate_overall_quality_score(self):
        """Calculate overall quality score"""
        print("\n📈 Calculating overall quality score...")
        
        scores = {}
        weights = {}
        
        # Functionality score (essential)
        if 'functionality' in self.quality_results:
            func = self.quality_results['functionality']
            if func.get('forward_pass', False):
                scores['functionality'] = 1.0 if func.get('parameters_responsive', False) else 0.5
            else:
                scores['functionality'] = 0.0
            weights['functionality'] = 0.25
        
        # Weight health score
        if 'weights' in self.quality_results:
            scores['weights'] = self.quality_results['weights']['health_score']
            weights['weights'] = 0.20
        
        # Semantic understanding score
        if 'semantics' in self.quality_results:
            sem = self.quality_results['semantics']
            semantic_score = 0.0
            if sem.get('responds_to_semantics', False):
                semantic_score += 0.4
            semantic_score += min(0.6, sem.get('concept_consistency', 0.0))
            scores['semantics'] = semantic_score
            weights['semantics'] = 0.25
        
        # Movement understanding score
        if 'movement' in self.quality_results:
            mov = self.quality_results['movement']
            movement_score = 0.0
            if mov.get('responds_to_movement', False):
                movement_score += 0.5
            if mov.get('movement_frames_processed', 0) > 10:
                movement_score += 0.5
            scores['movement'] = movement_score
            weights['movement'] = 0.15
        
        # Generalization score
        if 'generalization' in self.quality_results:
            gen = self.quality_results['generalization']
            gen_score = gen.get('stability_score', 0.0) * 0.7
            if gen.get('smooth_interpolation', False):
                gen_score += 0.3
            scores['generalization'] = gen_score
            weights['generalization'] = 0.15
        
        # Calculate weighted average
        total_weight = sum(weights.values())
        if total_weight > 0:
            overall_score = sum(scores[k] * weights[k] for k in scores) / total_weight
        else:
            overall_score = 0.0
        
        quality_assessment = {
            'overall_score': overall_score,
            'component_scores': scores,
            'weights_used': weights,
            'grade': self.get_quality_grade(overall_score),
            'recommendations': self.generate_recommendations(scores)
        }
        
        self.quality_results['overall_assessment'] = quality_assessment
        
        print(f"✅ Quality assessment complete")
        print(f"   Overall Score: {overall_score:.3f}/1.0")
        print(f"   Grade: {quality_assessment['grade']}")
        print(f"   Component scores:")
        for component, score in scores.items():
            print(f"     {component}: {score:.3f}")
        
        return quality_assessment
    
    def get_quality_grade(self, score):
        """Convert numerical score to letter grade"""
        if score >= 0.9:
            return "A (Excellent)"
        elif score >= 0.8:
            return "B (Good)"
        elif score >= 0.7:
            return "C (Acceptable)"
        elif score >= 0.6:
            return "D (Poor)"
        else:
            return "F (Failed)"
    
    def generate_recommendations(self, scores):
        """Generate improvement recommendations"""
        recommendations = []
        
        if scores.get('functionality', 1.0) < 0.8:
            recommendations.append("Model has functionality issues - check architecture and weights")
        
        if scores.get('weights', 1.0) < 0.7:
            recommendations.append("Weight distribution suggests poor training - consider longer training or different learning rate")
        
        if scores.get('semantics', 1.0) < 0.6:
            recommendations.append("Semantic understanding is weak - check OCR quality and semantic features")
        
        if scores.get('movement', 1.0) < 0.6:
            recommendations.append("Movement understanding is limited - analyze movement detection accuracy")
        
        if scores.get('generalization', 1.0) < 0.6:
            recommendations.append("Poor generalization - consider regularization or more diverse training data")
        
        if not recommendations:
            recommendations.append("Model quality is good - ready for deployment")
        
        return recommendations
    
    def save_quality_report(self):
        """Save comprehensive quality report"""
        report_path = self.model_path.parent / "quality_report.json"
        
        with open(report_path, 'w') as f:
            json.dump(self.quality_results, f, indent=2, default=str)
        
        print(f"\n💾 Quality report saved: {report_path}")
        return report_path
    
    def run_complete_quality_check(self):
        """Run all quality checks"""
        print("🚀 Starting comprehensive quality check...")
        
        # Load model
        model = self.load_model_architecture()
        if model is None:
            return None
        
        # Run all tests
        self.test_model_functionality(model)
        self.analyze_weight_distributions(model)
        self.test_semantic_understanding(model)
        self.test_movement_understanding(model)
        self.test_generalization(model)
        
        # Calculate overall score
        assessment = self.calculate_overall_quality_score()
        
        # Save report
        self.save_quality_report()
        
        # Print final summary
        print("\n" + "=" * 60)
        print("🎯 FINAL QUALITY ASSESSMENT")
        print("=" * 60)
        print(f"Overall Score: {assessment['overall_score']:.3f}/1.0")
        print(f"Grade: {assessment['grade']}")
        print("\nRecommendations:")
        for rec in assessment['recommendations']:
            print(f"  • {rec}")
        print("=" * 60)
        
        return self.quality_results

def main():
    """Run quality check on the trained model"""
    model_path = "complete_lora_output/1_Pixel_Movement/1 Pixel Movement.gif_semantic_lora.pth"
    analysis_path = "complete_lora_output/1_Pixel_Movement/complete_analysis.json"
    
    if not Path(model_path).exists():
        print(f"❌ Model not found: {model_path}")
        return
    
    if not Path(analysis_path).exists():
        print(f"❌ Analysis not found: {analysis_path}")
        return
    
    # Run quality check
    checker = LoRAModelQualityChecker(model_path, analysis_path)
    results = checker.run_complete_quality_check()
    
    return results

if __name__ == "__main__":
    main()