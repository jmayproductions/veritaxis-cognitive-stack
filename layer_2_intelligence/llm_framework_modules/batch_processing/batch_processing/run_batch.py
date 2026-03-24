"""
Batch execution script for the Sprite Dataset Pipeline

This script runs the complete pipeline on all GIFs in the input directory
with configurable parameters for production use.
"""

import argparse
import sys
import time
from pathlib import Path

# Add the main script directory to path
sys.path.append(str(Path(__file__).parent))

from sprite_dataset_pipeline import SpriteDatasetPipeline


def main():
    """Main entry point for batch processing."""
    
    parser = argparse.ArgumentParser(description="Process GIF files to create sprite classification dataset")
    
    parser.add_argument(
        "--input-dir", 
        default="S:/dev/pixelloop/assets/training_gifs/06_tutorials_docs",
        help="Directory containing GIF files"
    )
    
    parser.add_argument(
        "--output-dir",
        default="S:/dev/pixeltrainer/output",
        help="Directory for output files"
    )
    
    parser.add_argument(
        "--sprites-dir",
        default="S:/dev/pixeltrainer/sprites", 
        help="Directory for cropped sprite images"
    )
    
    parser.add_argument(
        "--max-workers",
        type=int,
        default=4,
        help="Number of parallel workers"
    )
    
    parser.add_argument(
        "--max-gifs",
        type=int,
        default=None,
        help="Maximum number of GIFs to process (for testing)"
    )
    
    parser.add_argument(
        "--min-sprite-area",
        type=int,
        default=100,
        help="Minimum area for sprite detection"
    )
    
    parser.add_argument(
        "--use-easyocr",
        action="store_true",
        default=True,
        help="Use EasyOCR instead of pytesseract"
    )
    
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Count files and estimate processing time without actually processing"
    )
    
    args = parser.parse_args()
    
    # Validate input directory
    input_path = Path(args.input_dir)
    if not input_path.exists():
        print(f"Error: Input directory does not exist: {input_path}")
        sys.exit(1)
    
    # Count GIF files
    gif_files = list(input_path.glob("*.gif"))
    total_gifs = len(gif_files)
    
    if args.max_gifs:
        gif_files = gif_files[:args.max_gifs]
        total_gifs = len(gif_files)
    
    print(f"Found {total_gifs} GIF files to process")
    
    if args.dry_run:
        print("Dry run mode - estimating processing time...")
        
        # Sample a few files to estimate processing time
        sample_size = min(3, total_gifs)
        sample_files = gif_files[:sample_size]
        
        pipeline = SpriteDatasetPipeline(
            input_dir=args.input_dir,
            output_dir=args.output_dir,
            sprites_dir=args.sprites_dir,
            max_workers=1  # Single worker for timing
        )
        
        total_time = 0
        total_frames = 0
        
        for gif_file in sample_files:
            print(f"Sampling {gif_file.name}...")
            start_time = time.time()
            
            frames = pipeline.extract_frames(gif_file)
            frame_count = len(frames)
            
            processing_time = time.time() - start_time
            total_time += processing_time
            total_frames += frame_count
            
            print(f"  {frame_count} frames in {processing_time:.2f}s")
        
        if total_frames > 0:
            avg_time_per_frame = total_time / total_frames
            estimated_total_frames = total_frames * (total_gifs / sample_size)
            estimated_total_time = estimated_total_frames * avg_time_per_frame
            
            hours = int(estimated_total_time // 3600)
            minutes = int((estimated_total_time % 3600) // 60)
            
            print(f"\nEstimated processing time:")
            print(f"  Average time per frame: {avg_time_per_frame:.2f}s")
            print(f"  Estimated total frames: {estimated_total_frames:.0f}")
            print(f"  Estimated total time: {hours}h {minutes}m")
            print(f"  With {args.max_workers} workers: ~{hours//args.max_workers}h {(minutes//args.max_workers)}m")
        
        return
    
    # Create pipeline
    pipeline = SpriteDatasetPipeline(
        input_dir=args.input_dir,
        output_dir=args.output_dir,
        sprites_dir=args.sprites_dir,
        max_workers=args.max_workers
    )
    
    # Override detection parameters if specified
    original_detect_sprites = pipeline.detect_sprites
    
    def custom_detect_sprites(image, min_area=args.min_sprite_area):
        return original_detect_sprites(image, min_area=min_area)
    
    pipeline.detect_sprites = custom_detect_sprites
    
    print(f"Starting batch processing with {args.max_workers} workers...")
    print(f"Input directory: {args.input_dir}")
    print(f"Output directory: {args.output_dir}")
    print(f"Sprites directory: {args.sprites_dir}")
    print(f"Min sprite area: {args.min_sprite_area}")
    print(f"Using EasyOCR: {args.use_easyocr}")
    print()
    
    # Process all GIFs
    start_time = time.time()
    
    try:
        # Filter gif files if max_gifs is specified
        if args.max_gifs:
            original_process_all = pipeline.process_all_gifs
            
            def limited_process_all():
                gif_files = list(pipeline.input_dir.glob("*.gif"))[:args.max_gifs]
                pipeline.stats["total_gifs"] = len(gif_files)
                
                pipeline.logger.info(f"Processing limited set of {len(gif_files)} GIF files")
                
                all_records = []
                
                from concurrent.futures import ThreadPoolExecutor, as_completed
                
                with ThreadPoolExecutor(max_workers=pipeline.max_workers) as executor:
                    future_to_gif = {executor.submit(pipeline.process_gif, gif_path): gif_path 
                                   for gif_path in gif_files}
                    
                    for future in as_completed(future_to_gif):
                        gif_path = future_to_gif[future]
                        try:
                            records = future.result()
                            all_records.extend(records)
                        except Exception as e:
                            pipeline.logger.error(f"Failed to process {gif_path}: {e}")
                            pipeline.stats["processing_errors"] += 1
                
                # Create final dataset
                dataset = {
                    "metadata": {
                        "total_gifs_processed": pipeline.stats["total_gifs"],
                        "total_frames_extracted": pipeline.stats["total_frames"],
                        "total_sprites_detected": len(all_records),
                        "successful_ocr_count": pipeline.stats["successful_ocr"],
                        "processing_errors": pipeline.stats["processing_errors"],
                        "ocr_success_rate": pipeline.stats["successful_ocr"] / max(pipeline.stats["total_frames"], 1),
                        "generation_timestamp": time.time(),
                        "source_directory": str(pipeline.input_dir),
                        "output_directory": str(pipeline.output_dir),
                        "processing_parameters": {
                            "max_workers": args.max_workers,
                            "min_sprite_area": args.min_sprite_area,
                            "use_easyocr": args.use_easyocr,
                            "max_gifs_processed": args.max_gifs
                        }
                    },
                    "records": all_records
                }
                
                # Save dataset to JSON file
                import json
                dataset_path = pipeline.output_dir / "dataset.json"
                with open(dataset_path, 'w', encoding='utf-8') as f:
                    json.dump(dataset, f, indent=2, ensure_ascii=False)
                
                pipeline.logger.info(f"Dataset saved to {dataset_path}")
                pipeline.logger.info(f"Processing complete. Generated {len(all_records)} sprite records.")
                
                return dataset
            
            dataset = limited_process_all()
        else:
            dataset = pipeline.process_all_gifs()
        
        processing_time = time.time() - start_time
        hours = int(processing_time // 3600)
        minutes = int((processing_time % 3600) // 60)
        seconds = int(processing_time % 60)
        
        print(f"\n🎉 Pipeline completed successfully!")
        print(f"⏱️ Total processing time: {hours}h {minutes}m {seconds}s")
        print(f"📁 Processed {dataset['metadata']['total_gifs_processed']} GIF files")
        print(f"🖼️ Extracted {dataset['metadata']['total_frames_extracted']} frames")
        print(f"🎮 Generated {dataset['metadata']['total_sprites_detected']} sprite records")
        print(f"📝 OCR success rate: {dataset['metadata']['ocr_success_rate']:.2%}")
        print(f"❌ Processing errors: {dataset['metadata']['processing_errors']}")
        print(f"💾 Dataset saved to: {args.output_dir}/dataset.json")
        
    except KeyboardInterrupt:
        print("\n⚠️ Processing interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Pipeline failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()