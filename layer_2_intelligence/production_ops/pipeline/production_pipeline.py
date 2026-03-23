#!/usr/bin/env python3
"""
Production Sprite Dataset Generation Script

This script executes the complete sprite classification dataset pipeline
with production-ready settings and comprehensive monitoring.
Includes support for pixel art tutorial processing (Slynyrd, MiniBoss, etc.)
"""

import argparse
import sys
import time
import json
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description="Production Sprite Dataset Generation")
    parser.add_argument("--mode", choices=["basic", "contextual", "tutorial", "both"], default="contextual",
                       help="Processing mode")
    parser.add_argument("--tutorial-creator", choices=["slynyrd", "miniboss", "saint11", "generic", "auto"], 
                       default="auto", help="Tutorial creator style (for tutorial mode)")
    parser.add_argument("--preset", choices=["quick_test", "small_project", "research_scale", "controlnet_training", 
                                           "lora_training", "tutorial_slynyrd", "tutorial_miniboss", "tutorial_generic"],
                       help="Configuration preset to use")
    parser.add_argument("--workers", type=int, default=4, help="Number of workers")
    parser.add_argument("--output-base", default="S:/dev/pixeltrainer/production",
                       help="Base output directory")
    parser.add_argument("--max-gifs", type=int, help="Limit number of GIFs for testing")
    parser.add_argument("--input-dir", help="Input directory containing GIFs")
    
    args = parser.parse_args()
    
    print("PRODUCTION SPRITE DATASET GENERATION")
    print("=" * 60)
    
    # Load configuration if preset is specified
    if args.preset:
        from configuration_manager import ConfigurationManager
        config_manager = ConfigurationManager()
        
        if config_manager.apply_preset(args.preset):
            print(f"Applied configuration preset: {args.preset}")
            config_manager.print_configuration_summary()
        else:
            print(f"Failed to apply preset: {args.preset}")
            return 1
    
    # Tutorial mode processing
    if args.mode in ["tutorial", "both"]:
        print("Running TUTORIAL processing...")
        
        try:
            from tutorial_model_builder import TutorialModelBuilder, TutorialModelConfig, TutorialCreator
            
            # Create tutorial-specific configuration
            if args.tutorial_creator == "slynyrd":
                from tutorial_model_builder import create_slynyrd_config
                tutorial_config = create_slynyrd_config()
            elif args.tutorial_creator == "miniboss":
                from tutorial_model_builder import create_miniboss_config
                tutorial_config = create_miniboss_config()
            else:
                tutorial_config = TutorialModelConfig()
            
            builder = TutorialModelBuilder(tutorial_config)
            
            # Determine input directory
            input_dir = Path(args.input_dir) if args.input_dir else Path("tutorial_gifs")
            if not input_dir.exists():
                print(f"Input directory {input_dir} not found. Please specify --input-dir")
                return 1
            
            # Get GIF files
            gif_files = list(input_dir.glob("*.gif"))
            if args.max_gifs:
                gif_files = gif_files[:args.max_gifs]
            
            print(f"Processing {len(gif_files)} tutorial GIFs with {args.tutorial_creator} settings...")
            
            # Process tutorials
            start_time = time.time()
            output_dir = Path(args.output_base) / "tutorial_output"
            
            results = builder.build_tutorial_model_dataset(gif_files, output_dir)
            
            processing_time = time.time() - start_time
            print(f"Tutorial processing completed in {processing_time:.1f}s")
            print(f"Results: {results}")
            
        except ImportError as e:
            print(f"Tutorial processing not available: {e}")
            return 1
    
    # Contextual mode processing  
    if args.mode in ["contextual", "both"]:
        print("Running CONTEXTUAL pipeline...")
        
        try:
            from contextual_sprite_pipeline import ContextualSpriteDatasetPipeline
            
            pipeline = ContextualSpriteDatasetPipeline(
                output_dir=f"{args.output_base}/contextual_output",
                sprites_dir=f"{args.output_base}/contextual_sprites",
                max_workers=args.workers
            )
            
            # Process GIFs with contextual analysis
            start_time = time.time()
            
            # Determine input directory
            input_dir = pipeline.input_dir
            if args.input_dir:
                input_dir = Path(args.input_dir)
                pipeline.input_dir = input_dir
            
            # Get GIF files
            gif_files = list(input_dir.glob("*.gif"))
            if args.max_gifs:
                gif_files = gif_files[:args.max_gifs]
            
            print(f"Processing {len(gif_files)} GIF files...")
            
            all_results = []
            for gif_path in gif_files:
                try:
                    result = pipeline.process_gif_with_context(gif_path)
                    all_results.append(result)
                    print(f"Completed: {gif_path.name}")
                except Exception as e:
                    print(f"Error processing {gif_path.name}: {e}")
            
            # Save combined results
            output_file = Path(args.output_base) / "production_dataset.json"
            output_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_file, 'w') as f:
                json.dump(all_results, f, indent=2, default=str)
            
            processing_time = time.time() - start_time
            print(f"Contextual processing completed in {processing_time:.1f}s")
            print(f"Results saved to: {output_file}")
            
        except ImportError as e:
            print(f"Contextual processing not available: {e}")
            return 1
    
    print("Production pipeline completed successfully!")
    return 0

if __name__ == "__main__":
    main()
