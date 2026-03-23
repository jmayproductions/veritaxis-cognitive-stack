#!/usr/bin/env python3
"""
PixelPruner Integration for Enhanced PixelTrainer
Provides sprite preprocessing, deduplication, and cleanup functionality
"""

import logging
import os
import subprocess
import json
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple, Union
from PIL import Image
import numpy as np
from datetime import datetime
import hashlib

logger = logging.getLogger(__name__)

class PixelPrunerIntegration:
    """Integration wrapper for PixelPruner preprocessing tool"""
    
    def __init__(self, pixelpruner_path: Optional[str] = None):
        # Default to expecting PixelPruner in utils or as command
        if pixelpruner_path:
            self.pixelpruner_path = Path(pixelpruner_path)
        else:
            # Check common locations
            potential_paths = [
                Path("utils/PixelPruner"),
                Path("PixelPruner"),
                Path("../PixelPruner")
            ]
            
            self.pixelpruner_path = None
            for path in potential_paths:
                if path.exists() and (path / "pixel_pruner.py").exists():
                    self.pixelpruner_path = path
                    break
        
        # If not found, we'll use built-in alternatives
        self.available = self.pixelpruner_path is not None
        logger.info(f"PixelPruner available: {self.available}")
        if self.available:
            logger.info(f"PixelPruner path: {self.pixelpruner_path}")
    
    def run_pixelpruner_command(self, input_path: str, output_path: str, 
                               command_template: str = None) -> bool:
        """Run PixelPruner using external command"""
        
        try:
            if not command_template:
                command_template = "python {pixelpruner_path}/pixel_pruner.py --input {input} --output {output}"
            
            # Format command with paths
            command = command_template.format(
                pixelpruner_path=self.pixelpruner_path,
                input=input_path,
                output=output_path
            )
            
            logger.info(f"Running PixelPruner: {command}")
            
            result = subprocess.run(
                command.split(),
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                logger.info("PixelPruner completed successfully")
                return True
            else:
                logger.error(f"PixelPruner failed: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Error running PixelPruner: {e}")
            return False
    
    def deduplicate_sprites(self, input_dir: str, output_dir: str, 
                           similarity_threshold: float = 0.95) -> Dict[str, Any]:
        """Deduplicate similar sprites from input directory"""
        
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        results = {
            "total_input": 0,
            "total_output": 0,
            "duplicates_removed": 0,
            "duplicate_groups": [],
            "processing_time": 0
        }
        
        try:
            start_time = datetime.now()
            
            # Get all image files
            image_files = list(input_path.glob("*.png")) + list(input_path.glob("*.gif"))
            results["total_input"] = len(image_files)
            
            if not image_files:
                logger.warning(f"No image files found in {input_dir}")
                return results
            
            # Use built-in deduplication if PixelPruner not available
            if not self.available:
                return self._builtin_deduplicate(image_files, output_path, 
                                                similarity_threshold, results)
            
            # Create temporary metadata file for PixelPruner
            metadata = {
                "sprites": [],
                "settings": {
                    "similarity_threshold": similarity_threshold,
                    "preserve_animations": True
                }
            }
            
            for img_file in image_files:
                metadata["sprites"].append({
                    "path": str(img_file),
                    "name": img_file.stem
                })
            
            temp_meta_file = input_path / "temp_metadata.json"
            with open(temp_meta_file, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            # Run PixelPruner
            success = self.run_pixelpruner_command(
                str(input_path),
                str(output_path)
            )
            
            # Clean up temporary file
            if temp_meta_file.exists():
                temp_meta_file.unlink()
            
            if success:
                # Count output files
                output_files = list(output_path.glob("*.png")) + list(output_path.glob("*.gif"))
                results["total_output"] = len(output_files)
                results["duplicates_removed"] = results["total_input"] - results["total_output"]
            
            results["processing_time"] = (datetime.now() - start_time).total_seconds()
            return results
            
        except Exception as e:
            logger.error(f"Error in sprite deduplication: {e}")
            results["error"] = str(e)
            return results
    
    def _builtin_deduplicate(self, image_files: List[Path], output_path: Path,
                           similarity_threshold: float, results: Dict) -> Dict[str, Any]:
        """Built-in deduplication when PixelPruner is not available"""
        
        try:
            # Calculate image hashes for comparison
            image_hashes = {}
            duplicate_groups = []
            processed_files = set()
            
            logger.info(f"Using built-in deduplication for {len(image_files)} files")
            
            for i, img_file in enumerate(image_files):
                if img_file in processed_files:
                    continue
                
                try:
                    # Calculate perceptual hash
                    with Image.open(img_file) as img:
                        # Convert to RGB if necessary
                        if img.mode != 'RGB':
                            img = img.convert('RGB')
                        
                        # Resize to standard size for comparison
                        img_resized = img.resize((64, 64), Image.Resampling.LANCZOS)
                        img_array = np.array(img_resized)
                        
                        # Simple perceptual hash
                        img_hash = hashlib.md5(img_array.tobytes()).hexdigest()
                        
                        # Check for similar images
                        similar_group = [img_file]
                        
                        for j, other_file in enumerate(image_files[i+1:], i+1):
                            if other_file in processed_files:
                                continue
                            
                            try:
                                with Image.open(other_file) as other_img:
                                    if other_img.mode != 'RGB':
                                        other_img = other_img.convert('RGB')
                                    
                                    other_resized = other_img.resize((64, 64), Image.Resampling.LANCZOS)
                                    other_array = np.array(other_resized)
                                    
                                    # Calculate similarity
                                    similarity = self._calculate_image_similarity(img_array, other_array)
                                    
                                    if similarity >= similarity_threshold:
                                        similar_group.append(other_file)
                                        processed_files.add(other_file)
                                        
                            except Exception as e:
                                logger.warning(f"Error comparing {other_file}: {e}")
                                continue
                        
                        # Keep the first image from each group (or best quality)
                        if len(similar_group) > 1:
                            duplicate_groups.append({
                                "representative": str(similar_group[0]),
                                "duplicates": [str(f) for f in similar_group[1:]],
                                "count": len(similar_group)
                            })
                        
                        # Copy representative to output
                        shutil.copy2(img_file, output_path / img_file.name)
                        processed_files.add(img_file)
                        
                except Exception as e:
                    logger.warning(f"Error processing {img_file}: {e}")
                    # Copy file anyway to avoid data loss
                    shutil.copy2(img_file, output_path / img_file.name)
                    processed_files.add(img_file)
                    continue
            
            # Update results
            output_files = list(output_path.glob("*.png")) + list(output_path.glob("*.gif"))
            results["total_output"] = len(output_files)
            results["duplicates_removed"] = results["total_input"] - results["total_output"]
            results["duplicate_groups"] = duplicate_groups
            
            logger.info(f"Deduplication complete: {results['duplicates_removed']} duplicates removed")
            return results
            
        except Exception as e:
            logger.error(f"Error in built-in deduplication: {e}")
            # Fallback: copy all files
            for img_file in image_files:
                try:
                    shutil.copy2(img_file, output_path / img_file.name)
                except Exception as copy_error:
                    logger.error(f"Failed to copy {img_file}: {copy_error}")
            
            results["error"] = str(e)
            return results
    
    def _calculate_image_similarity(self, img1: np.ndarray, img2: np.ndarray) -> float:
        """Calculate similarity between two image arrays"""
        
        try:
            # Ensure same shape
            if img1.shape != img2.shape:
                return 0.0
            
            # Calculate mean squared error
            mse = np.mean((img1.astype(np.float32) - img2.astype(np.float32)) ** 2)
            
            # Convert to similarity (0-1, where 1 is identical)
            max_pixel_value = 255.0
            max_mse = max_pixel_value ** 2
            similarity = 1.0 - (mse / max_mse)
            
            return max(0.0, min(1.0, similarity))
            
        except Exception as e:
            logger.error(f"Error calculating image similarity: {e}")
            return 0.0
    
    def crop_and_optimize_sprites(self, input_dir: str, output_dir: str,
                                 auto_crop: bool = True, 
                                 remove_transparency_padding: bool = True) -> Dict[str, Any]:
        """Crop and optimize sprite images"""
        
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        results = {
            "processed": 0,
            "failed": 0,
            "size_reduction": 0,
            "files": []
        }
        
        try:
            image_files = list(input_path.glob("*.png")) + list(input_path.glob("*.gif"))
            
            for img_file in image_files:
                try:
                    original_size = img_file.stat().st_size
                    
                    with Image.open(img_file) as img:
                        processed_img = img.copy()
                        
                        # Auto crop transparent/empty areas
                        if auto_crop and processed_img.mode in ('RGBA', 'LA'):
                            # Get bounding box of non-transparent pixels
                            bbox = processed_img.getbbox()
                            if bbox:
                                processed_img = processed_img.crop(bbox)
                        
                        # Remove unnecessary transparency padding
                        if remove_transparency_padding and processed_img.mode == 'RGBA':
                            # Check if image has any transparency
                            alpha = processed_img.split()[-1]
                            if alpha.getextrema()[0] == 255:  # No transparency
                                processed_img = processed_img.convert('RGB')
                        
                        # Save optimized image
                        output_file = output_path / img_file.name
                        
                        if processed_img.mode == 'RGBA':
                            processed_img.save(output_file, "PNG", optimize=True)
                        else:
                            processed_img.save(output_file, "PNG", optimize=True)
                        
                        new_size = output_file.stat().st_size
                        size_reduction = original_size - new_size
                        
                        results["files"].append({
                            "file": img_file.name,
                            "original_size": original_size,
                            "new_size": new_size,
                            "size_reduction": size_reduction,
                            "reduction_percent": (size_reduction / original_size * 100) if original_size > 0 else 0
                        })
                        
                        results["size_reduction"] += size_reduction
                        results["processed"] += 1
                        
                except Exception as e:
                    logger.error(f"Failed to process {img_file}: {e}")
                    results["failed"] += 1
                    
                    # Copy original file as fallback
                    try:
                        shutil.copy2(img_file, output_path / img_file.name)
                    except Exception as copy_error:
                        logger.error(f"Failed to copy {img_file}: {copy_error}")
            
            logger.info(f"Sprite optimization complete: {results['processed']} processed, "
                       f"{results['failed']} failed, {results['size_reduction']} bytes saved")
            
            return results
            
        except Exception as e:
            logger.error(f"Error in sprite optimization: {e}")
            results["error"] = str(e)
            return results
    
    def validate_sprite_integrity(self, directory: str) -> Dict[str, Any]:
        """Validate sprite files for corruption and completeness"""
        
        directory_path = Path(directory)
        results = {
            "total_files": 0,
            "valid_files": 0,
            "corrupted_files": 0,
            "invalid_formats": 0,
            "warnings": [],
            "corrupted_list": [],
            "invalid_list": []
        }
        
        try:
            image_files = list(directory_path.glob("*.png")) + list(directory_path.glob("*.gif"))
            results["total_files"] = len(image_files)
            
            for img_file in image_files:
                try:
                    # Try to open and verify the image
                    with Image.open(img_file) as img:
                        # Verify image can be loaded
                        img.verify()
                        
                        # Reopen for further checks (verify() closes the image)
                        with Image.open(img_file) as img2:
                            # Check dimensions
                            if img2.width == 0 or img2.height == 0:
                                results["warnings"].append(f"Zero dimension image: {img_file.name}")
                            
                            # Check if image is too small
                            if img2.width < 8 and img2.height < 8:
                                results["warnings"].append(f"Very small image: {img_file.name} ({img2.width}x{img2.height})")
                            
                            # Check for supported formats
                            if img2.format not in ['PNG', 'GIF']:
                                results["invalid_formats"] += 1
                                results["invalid_list"].append(img_file.name)
                            else:
                                results["valid_files"] += 1
                
                except Exception as e:
                    logger.warning(f"Corrupted or invalid image {img_file}: {e}")
                    results["corrupted_files"] += 1
                    results["corrupted_list"].append(img_file.name)
            
            return results
            
        except Exception as e:
            logger.error(f"Error validating sprite integrity: {e}")
            results["error"] = str(e)
            return results
    
    def create_processing_manifest(self, input_dir: str, output_dir: str,
                                  operations: List[str]) -> str:
        """Create a manifest of processing operations performed"""
        
        manifest = {
            "timestamp": datetime.now().isoformat(),
            "input_directory": str(Path(input_dir).resolve()),
            "output_directory": str(Path(output_dir).resolve()),
            "operations": operations,
            "pixelpruner_available": self.available,
            "pixelpruner_path": str(self.pixelpruner_path) if self.pixelpruner_path else None
        }
        
        # Add file statistics
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        
        if input_path.exists():
            input_files = list(input_path.glob("*.png")) + list(input_path.glob("*.gif"))
            manifest["input_stats"] = {
                "file_count": len(input_files),
                "total_size": sum(f.stat().st_size for f in input_files)
            }
        
        if output_path.exists():
            output_files = list(output_path.glob("*.png")) + list(output_path.glob("*.gif"))
            manifest["output_stats"] = {
                "file_count": len(output_files),
                "total_size": sum(f.stat().st_size for f in output_files)
            }
        
        # Save manifest
        manifest_file = Path(output_dir) / "processing_manifest.json"
        with open(manifest_file, 'w') as f:
            json.dump(manifest, f, indent=2)
        
        logger.info(f"Processing manifest created: {manifest_file}")
        return str(manifest_file)

# Integration functions
def run_full_preprocessing(input_dir: str, output_dir: str,
                          pixelpruner_command: Optional[str] = None,
                          deduplicate: bool = True,
                          optimize: bool = True,
                          validate: bool = True) -> Dict[str, Any]:
    """Run complete preprocessing pipeline"""
    
    pruner = PixelPrunerIntegration()
    results = {
        "preprocessing_complete": False,
        "operations": [],
        "total_processing_time": 0
    }
    
    start_time = datetime.now()
    
    try:
        # Create output directory
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # Step 1: Validation
        if validate:
            logger.info("Step 1: Validating input sprites...")
            validation_results = pruner.validate_sprite_integrity(input_dir)
            results["validation"] = validation_results
            results["operations"].append("validation")
            
            if validation_results.get("corrupted_files", 0) > 0:
                logger.warning(f"Found {validation_results['corrupted_files']} corrupted files")
        
        # Step 2: Deduplication
        if deduplicate:
            logger.info("Step 2: Deduplicating sprites...")
            temp_dedup_dir = Path(output_dir) / "temp_dedup"
            dedup_results = pruner.deduplicate_sprites(input_dir, str(temp_dedup_dir))
            results["deduplication"] = dedup_results
            results["operations"].append("deduplication")
            
            # Use deduplicated output as input for next step
            current_input = str(temp_dedup_dir)
        else:
            current_input = input_dir
        
        # Step 3: Crop and optimization
        if optimize:
            logger.info("Step 3: Optimizing sprites...")
            optimization_results = pruner.crop_and_optimize_sprites(
                current_input, output_dir, auto_crop=True, remove_transparency_padding=True
            )
            results["optimization"] = optimization_results
            results["operations"].append("optimization")
        else:
            # Just copy files to output
            for img_file in Path(current_input).glob("*.png"):
                shutil.copy2(img_file, Path(output_dir) / img_file.name)
        
        # Clean up temporary directory
        if deduplicate and Path(output_dir).joinpath("temp_dedup").exists():
            shutil.rmtree(Path(output_dir) / "temp_dedup")
        
        # Create processing manifest
        manifest_file = pruner.create_processing_manifest(
            input_dir, output_dir, results["operations"]
        )
        results["manifest"] = manifest_file
        
        results["preprocessing_complete"] = True
        results["total_processing_time"] = (datetime.now() - start_time).total_seconds()
        
        logger.info(f"Preprocessing pipeline complete in {results['total_processing_time']:.2f} seconds")
        return results
        
    except Exception as e:
        logger.error(f"Error in preprocessing pipeline: {e}")
        results["error"] = str(e)
        results["total_processing_time"] = (datetime.now() - start_time).total_seconds()
        return results

if __name__ == "__main__":
    # Test PixelPruner integration
    import sys
    
    if len(sys.argv) < 3:
        print("Usage:")
        print("  python pixelpruner_integration.py preprocess <input_dir> <output_dir>")
        print("  python pixelpruner_integration.py deduplicate <input_dir> <output_dir>")
        print("  python pixelpruner_integration.py validate <directory>")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "preprocess":
        input_dir = sys.argv[2]
        output_dir = sys.argv[3]
        
        print(f"Running full preprocessing: {input_dir} -> {output_dir}")
        results = run_full_preprocessing(input_dir, output_dir)
        
        print("Preprocessing Results:")
        print("=" * 50)
        for key, value in results.items():
            if isinstance(value, dict):
                print(f"{key}:")
                for sub_key, sub_value in value.items():
                    print(f"  {sub_key}: {sub_value}")
            else:
                print(f"{key}: {value}")
    
    elif command == "deduplicate":
        input_dir = sys.argv[2]
        output_dir = sys.argv[3]
        
        pruner = PixelPrunerIntegration()
        print(f"Deduplicating sprites: {input_dir} -> {output_dir}")
        results = pruner.deduplicate_sprites(input_dir, output_dir)
        
        print("Deduplication Results:")
        print("=" * 50)
        for key, value in results.items():
            print(f"{key}: {value}")
    
    elif command == "validate":
        directory = sys.argv[2]
        
        pruner = PixelPrunerIntegration()
        print(f"Validating sprites in: {directory}")
        results = pruner.validate_sprite_integrity(directory)
        
        print("Validation Results:")
        print("=" * 50)
        for key, value in results.items():
            if isinstance(value, list):
                print(f"{key}: {len(value)} items")
                if value:  # Show first few items
                    for item in value[:5]:
                        print(f"  - {item}")
                    if len(value) > 5:
                        print(f"  ... and {len(value) - 5} more")
            else:
                print(f"{key}: {value}")
    
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)