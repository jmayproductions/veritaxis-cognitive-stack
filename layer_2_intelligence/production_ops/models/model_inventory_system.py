#!/usr/bin/env python3
"""
Model Inventory & A-Grade Assessment - Complete Model Analysis

Analyze all trained models, identify A-grade models, and prepare for next batch processing.
"""

import os
import json
import torch
import glob
from pathlib import Path
from typing import Dict, List, Any, Tuple
from datetime import datetime
import shutil

class ModelInventorySystem:
    """Complete inventory and analysis of all trained models"""
    
    def __init__(self):
        self.model_directories = [
            "complete_lora_output",
            "batch_lora_output", 
            "production_model_registry",
            "ultra_sensitive_lora_best.pth",  # Single file
            "enhanced_semantic_lora_best.pth"  # Single file
        ]
        
        self.a_grade_models = []
        self.b_grade_models = []
        self.failed_models = []
        self.all_models = []
        
        print("📊 Model Inventory System Initialized")
        
    def discover_all_models(self) -> List[Dict[str, Any]]:
        """Discover all trained model files"""
        print("\n🔍 DISCOVERING ALL TRAINED MODELS")
        print("=" * 50)
        
        discovered_models = []
        
        # Check model directories
        for directory in self.model_directories:
            if directory.endswith('.pth'):
                # Single file
                if Path(directory).exists():
                    discovered_models.append({
                        'type': 'single_file',
                        'path': directory,
                        'name': Path(directory).stem,
                        'source_dir': '.'
                    })
            else:
                # Directory with models
                if Path(directory).exists():
                    models_in_dir = self._scan_directory(directory)
                    discovered_models.extend(models_in_dir)
        
        print(f"📈 Found {len(discovered_models)} total model files")
        self.all_models = discovered_models
        return discovered_models
    
    def _scan_directory(self, directory: str) -> List[Dict[str, Any]]:
        """Scan directory for model files"""
        models = []
        
        # Look for .pth files
        pth_files = glob.glob(f"{directory}/**/*.pth", recursive=True)
        
        for pth_file in pth_files:
            rel_path = Path(pth_file)
            
            # Determine model type based on filename
            model_type = 'unknown'
            if 'ultra' in rel_path.name.lower():
                model_type = 'ultra_sensitive'
            elif 'semantic' in rel_path.name.lower():
                model_type = 'semantic'
            elif 'lora' in rel_path.name.lower():
                model_type = 'lora'
            
            models.append({
                'type': model_type,
                'path': str(rel_path),
                'name': rel_path.stem,
                'source_dir': directory,
                'parent_folder': rel_path.parent.name
            })
        
        print(f"   {directory}: {len(models)} models found")
        return models
    
    def analyze_model_quality(self, model_info: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze individual model quality and grade"""
        model_path = model_info['path']
        
        try:
            # Load model checkpoint
            checkpoint = torch.load(model_path, weights_only=False, map_location='cpu')
            
            # Extract key metrics
            training_sensitivity = checkpoint.get('sensitivity_ratio', 0.0)
            training_loss = checkpoint.get('loss', 0.0)
            epoch = checkpoint.get('epoch', 0)
            
            # Determine grade based on training sensitivity
            if training_sensitivity > 0.7:
                grade = 'A+'
                grade_category = 'a_grade'
            elif training_sensitivity > 0.5:
                grade = 'A'
                grade_category = 'a_grade'
            elif training_sensitivity > 0.4:
                grade = 'B+'
                grade_category = 'b_grade'
            elif training_sensitivity > 0.3:
                grade = 'B'
                grade_category = 'b_grade'
            elif training_sensitivity > 0.2:
                grade = 'C'
                grade_category = 'b_grade'
            else:
                grade = 'D'
                grade_category = 'failed'
            
            # Get file size
            file_size_mb = Path(model_path).stat().st_size / (1024 * 1024)
            
            analysis = {
                'model_info': model_info,
                'training_sensitivity': training_sensitivity,
                'training_loss': training_loss,
                'epoch': epoch,
                'grade': grade,
                'grade_category': grade_category,
                'file_size_mb': file_size_mb,
                'is_a_grade': grade_category == 'a_grade',
                'model_config': checkpoint.get('model_config', {}),
                'analysis_timestamp': datetime.now().isoformat()
            }
            
            return analysis
            
        except Exception as e:
            return {
                'model_info': model_info,
                'error': str(e),
                'grade': 'F',
                'grade_category': 'failed',
                'is_a_grade': False,
                'analysis_timestamp': datetime.now().isoformat()
            }
    
    def run_complete_inventory(self) -> Dict[str, Any]:
        """Run complete model inventory and analysis"""
        print("\n🎯 RUNNING COMPLETE MODEL INVENTORY")
        print("=" * 50)
        
        # Discover all models
        all_models = self.discover_all_models()
        
        # Analyze each model
        analyzed_models = []
        for model_info in all_models:
            print(f"📊 Analyzing: {model_info['name']}")
            analysis = self.analyze_model_quality(model_info)
            analyzed_models.append(analysis)
            
            # Categorize
            if analysis.get('is_a_grade', False):
                self.a_grade_models.append(analysis)
            elif analysis.get('grade_category') == 'b_grade':
                self.b_grade_models.append(analysis)
            else:
                self.failed_models.append(analysis)
        
        # Generate summary
        inventory_summary = {
            'total_models': len(analyzed_models),
            'a_grade_count': len(self.a_grade_models),
            'b_grade_count': len(self.b_grade_models), 
            'failed_count': len(self.failed_models),
            'a_grade_percentage': (len(self.a_grade_models) / len(analyzed_models)) * 100 if analyzed_models else 0,
            'analysis_timestamp': datetime.now().isoformat(),
            'models': analyzed_models
        }
        
        # Save inventory
        with open('model_inventory_report.json', 'w') as f:
            json.dump(inventory_summary, f, indent=2)
        
        return inventory_summary
    
    def print_inventory_report(self, inventory: Dict[str, Any]):
        """Print comprehensive inventory report"""
        print(f"\n🏆 MODEL INVENTORY REPORT")
        print("=" * 60)
        print(f"📊 SUMMARY:")
        print(f"   Total Models: {inventory['total_models']}")
        print(f"   A-Grade Models: {inventory['a_grade_count']} ({inventory['a_grade_percentage']:.1f}%)")
        print(f"   B-Grade Models: {inventory['b_grade_count']}")
        print(f"   Failed Models: {inventory['failed_count']}")
        
        if self.a_grade_models:
            print(f"\n🏅 A-GRADE MODELS ({len(self.a_grade_models)}):")
            for i, model in enumerate(self.a_grade_models, 1):
                name = model['model_info']['name']
                sensitivity = model['training_sensitivity']
                grade = model['grade']
                source = model['model_info'].get('parent_folder', 'root')
                print(f"   {i}. {name} | {grade} | Sensitivity: {sensitivity:.4f} | Source: {source}")
        
        if self.b_grade_models:
            print(f"\n🥈 B-GRADE MODELS ({len(self.b_grade_models)}):")
            for i, model in enumerate(self.b_grade_models[:5], 1):  # Show top 5
                name = model['model_info']['name']
                sensitivity = model['training_sensitivity']
                grade = model['grade']
                print(f"   {i}. {name} | {grade} | Sensitivity: {sensitivity:.4f}")
            
            if len(self.b_grade_models) > 5:
                print(f"   ... and {len(self.b_grade_models) - 5} more B-grade models")
        
        print(f"\n📁 Full report saved to: model_inventory_report.json")
    
    def identify_processed_gifs(self) -> List[str]:
        """Identify which GIFs have already been processed"""
        processed_gifs = set()
        
        # Check model names and parent folders for GIF origins
        for model in self.all_models:
            parent_folder = model.get('parent_folder', '')
            model_name = model.get('name', '')
            
            # Extract potential GIF names from folder/file names
            potential_gif_names = [parent_folder, model_name]
            
            for name in potential_gif_names:
                if name and len(name) > 3:
                    # Convert back to potential GIF name
                    gif_name = name.replace('_', ' ').replace('_', '-')
                    processed_gifs.add(gif_name)
                    processed_gifs.add(f"{gif_name}.gif")
                    processed_gifs.add(name)  # Keep original format too
        
        # Also check batch processing reports
        batch_reports = glob.glob("**/batch_processing_report.json", recursive=True)
        for report_file in batch_reports:
            try:
                with open(report_file, 'r') as f:
                    report = json.load(f)
                    
                if 'results' in report:
                    for result in report['results']:
                        if 'gif_path' in result:
                            gif_path = result['gif_path']
                            processed_gifs.add(Path(gif_path).name)
                            processed_gifs.add(gif_path)
            except:
                continue
        
        processed_list = list(processed_gifs)
        print(f"\n📋 IDENTIFIED {len(processed_list)} PROCESSED GIFs/PATTERNS")
        
        return processed_list
    
    def find_unprocessed_gifs(self, gif_directory: str = "training_gifs/06_tutorials_docs") -> List[str]:
        """Find GIFs that haven't been processed yet"""
        # Get all available GIFs
        all_gifs = glob.glob(f"{gif_directory}/*.gif")
        
        # Get processed patterns
        processed_patterns = self.identify_processed_gifs()
        
        # Filter unprocessed
        unprocessed_gifs = []
        for gif_path in all_gifs:
            gif_name = Path(gif_path).name
            gif_stem = Path(gif_path).stem
            
            # Check if this GIF matches any processed pattern
            is_processed = False
            for pattern in processed_patterns:
                if (gif_name in pattern or 
                    gif_stem in pattern or 
                    pattern in gif_name or 
                    pattern in gif_stem):
                    is_processed = True
                    break
            
            if not is_processed:
                unprocessed_gifs.append(gif_path)
        
        print(f"\n🆕 UNPROCESSED GIFs FOUND: {len(unprocessed_gifs)}")
        for gif in unprocessed_gifs[:10]:  # Show first 10
            print(f"   • {Path(gif).name}")
        
        if len(unprocessed_gifs) > 10:
            print(f"   ... and {len(unprocessed_gifs) - 10} more")
        
        return unprocessed_gifs

def main():
    print("📊 Model Inventory & A-Grade Assessment")
    print("=" * 50)
    
    # Create inventory system
    inventory_system = ModelInventorySystem()
    
    # Run complete inventory
    inventory_report = inventory_system.run_complete_inventory()
    
    # Print report
    inventory_system.print_inventory_report(inventory_report)
    
    # Find unprocessed GIFs for next batch
    print(f"\n🔄 PREPARING FOR NEXT BATCH")
    print("=" * 40)
    
    unprocessed_gifs = inventory_system.find_unprocessed_gifs()
    
    # Suggest next batch
    if unprocessed_gifs:
        next_batch = unprocessed_gifs[:5]  # Next 5 GIFs
        print(f"\n🎯 SUGGESTED NEXT BATCH (5 GIFs):")
        for i, gif in enumerate(next_batch, 1):
            print(f"   {i}. {Path(gif).name}")
        
        # Save next batch list
        with open('next_batch_gifs.json', 'w') as f:
            json.dump({
                'batch_gifs': next_batch,
                'total_unprocessed': len(unprocessed_gifs),
                'timestamp': datetime.now().isoformat()
            }, f, indent=2)
        
        print(f"\n💾 Next batch saved to: next_batch_gifs.json")
        print(f"🚀 Run: python batch_gif_processor.py with these GIFs")
    else:
        print(f"\n✅ All available GIFs have been processed!")
        print(f"🎉 Current A-grade rate: {inventory_report['a_grade_percentage']:.1f}%")

if __name__ == "__main__":
    main()