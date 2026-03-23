#!/usr/bin/env python3
"""
Optimized Production Pipeline for Sprite Dataset Generation
==========================================================

Enhanced version with memory management and error handling improvements.
"""

import argparse
import gc
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

from scripts.generation.sprite.contextual_sprite_pipeline import ContextualSpriteDatasetPipeline


def process_single_gif(args):
    """Process a single GIF with error handling and memory management."""
    gif_path, pipeline_config = args
    
    try:
        # Create a new pipeline instance for this thread to avoid conflicts
        pipeline = ContextualSpriteDatasetPipeline(
            source_dir=pipeline_config['source_dir'],
            output_dir=pipeline_config['output_dir'],
            max_workers=1,  # Use single worker per thread
            min_sprite_area=pipeline_config['min_sprite_area'],
            use_easyocr=pipeline_config['use_easyocr']
        )
        
        # Process the GIF
        result = pipeline.process_gif_with_context(gif_path)
        
        # Clean up memory
        del pipeline
        gc.collect()
        
        print(f"Completed: {gif_path.name}")
        return result
        
    except Exception as e:
        print(f"Error processing {gif_path.name}: {str(e)}")
        gc.collect()  # Clean up even on error
        return None


def main():
    parser = argparse.ArgumentParser(description='Generate sprite dataset from GIF files')
    parser.add_argument('--workers', type=int, default=4, help='Number of worker threads')
    parser.add_argument('--max-gifs', type=int, default=None, help='Maximum GIFs to process (for testing)')
    parser.add_argument('--skip-ocr', action='store_true', help='Skip OCR processing to save memory')
    parser.add_argument('--min-sprite-area', type=int, default=100, help='Minimum sprite area threshold')
    
    args = parser.parse_args()
    
    print("OPTIMIZED PRODUCTION SPRITE DATASET GENERATION")
    print("=" * 60)
    print(f"Running CONTEXTUAL pipeline with {args.workers} workers...")
    
    # Setup paths
    source_dir = Path("S:/dev/pixelloop/assets/training_gifs/06_tutorials_docs")
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    
    # Get all GIF files
    gif_files = list(source_dir.glob("*.gif"))
    if args.max_gifs:
        gif_files = gif_files[:args.max_gifs]
    
    print(f"Processing {len(gif_files)} GIF files...")
    
    # Pipeline configuration
    pipeline_config = {
        'source_dir': source_dir,
        'output_dir': output_dir,
        'min_sprite_area': args.min_sprite_area,
        'use_easyocr': not args.skip_ocr
    }
    
    # Create arguments for each GIF
    gif_args = [(gif_path, pipeline_config) for gif_path in gif_files]
    
    # Process with thread pool
    all_results = []
    completed_count = 0
    
    start_time = time.time()
    
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        # Submit all tasks
        future_to_gif = {executor.submit(process_single_gif, args): args[0] for args in gif_args}
        
        # Process completed tasks
        for future in as_completed(future_to_gif):
            gif_path = future_to_gif[future]
            try:
                result = future.result()
                if result:
                    all_results.append(result)
                completed_count += 1
                
                # Progress update
                if completed_count % 10 == 0:
                    elapsed = time.time() - start_time
                    rate = completed_count / elapsed
                    eta = (len(gif_files) - completed_count) / rate if rate > 0 else 0
                    print(f"Progress: {completed_count}/{len(gif_files)} ({completed_count/len(gif_files)*100:.1f}%) - ETA: {eta/60:.1f} minutes")
                
            except Exception as e:
                print(f"Error with {gif_path.name}: {str(e)}")
    
    # Final summary
    total_time = time.time() - start_time
    total_sprites = sum(len(r.get('sprites', [])) for r in all_results if r)
    total_frames = sum(r.get('total_frames', 0) for r in all_results if r)
    
    print(f"\nFINAL SUMMARY:")
    print(f"=" * 40)
    print(f"Total GIFs processed: {len(all_results)}")
    print(f"Total frames extracted: {total_frames}")
    print(f"Total sprites detected: {total_sprites}")
    print(f"Processing time: {total_time/60:.1f} minutes")
    print(f"Average time per GIF: {total_time/len(gif_files):.1f} seconds")
    
    # Generate final dataset
    if all_results:
        print(f"\nGenerating consolidated dataset...")
        
        # Create master pipeline for final dataset generation
        master_pipeline = ContextualSpriteDatasetPipeline(
            source_dir=source_dir,
            output_dir=output_dir,
            max_workers=1,
            min_sprite_area=args.min_sprite_area,
            use_easyocr=not args.skip_ocr
        )
        
        # Generate the final JSON dataset
        master_pipeline._generate_dataset_json(all_results, len(gif_files))
        print(f"Dataset saved to: {output_dir / 'dataset.json'}")


if __name__ == "__main__":
    main()