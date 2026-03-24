"""
UPAS Dataset Processor

Handles comprehensive dataset ingestion, curation, validation, and preprocessing
for sprite datasets across multiple gaming consoles.
"""

import json
import hashlib
import imagehash
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Set
from dataclasses import dataclass, asdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
import cv2
from tqdm import tqdm

from universal_pixel_art_system.core.config import UPASConfig, ConsoleConfig
from universal_pixel_art_system.core.logger import get_logger

logger = get_logger("dataset.processor")


@dataclass
class SpriteMetadata:
    """Metadata for a processed sprite"""
    file_path: str
    original_path: str
    console: str
    game_title: str
    sprite_type: str
    size: Tuple[int, int]
    color_count: int
    file_hash: str
    perceptual_hash: str
    quality_score: float
    caption: str
    tags: List[str]
    frame_index: Optional[int] = None
    animation_sequence: Optional[str] = None


class DatasetProcessor:
    """Comprehensive dataset processor for sprite data"""
    
    def __init__(self, config: UPASConfig):
        self.config = config
        self.processed_hashes: Set[str] = set()
        self.sprite_metadata: List[SpriteMetadata] = []
        self.statistics = {
            "total_files": 0,
            "processed_files": 0,
            "duplicates_removed": 0,
            "quality_filtered": 0,
            "errors": 0
        }
    
    def process_dataset(
        self,
        input_path: Path,
        output_path: Path,
        console_name: str,
        resume: bool = False
    ) -> Dict[str, any]:
        """
        Process complete dataset for a specific console.
        
        Args:
            input_path: Path to raw sprite data
            output_path: Path for processed output
            console_name: Target console configuration
            resume: Whether to resume from previous run
            
        Returns:
            Processing statistics and metadata
        """
        logger.info(f"🚀 Starting dataset processing for {console_name}")
        logger.info(f"📁 Input: {input_path}")
        logger.info(f"📁 Output: {output_path}")
        
        # Get console configuration
        console_config = self.config.get_console_config(console_name)
        if not console_config:
            raise ValueError(f"No configuration found for console: {console_name}")
        
        # Create output directories
        output_path.mkdir(parents=True, exist_ok=True)
        (output_path / "sprites").mkdir(exist_ok=True)
        (output_path / "metadata").mkdir(exist_ok=True)
        (output_path / "logs").mkdir(exist_ok=True)
        
        # Resume from previous run if requested
        if resume:
            self._load_previous_state(output_path)
        
        # Discover all sprite files
        sprite_files = self._discover_sprite_files(input_path)
        self.statistics["total_files"] = len(sprite_files)
        
        logger.info(f"📊 Found {len(sprite_files)} sprite files")
        
        # Process files in parallel
        processed_sprites = self._process_files_parallel(
            sprite_files, 
            output_path / "sprites",
            console_config
        )
        
        # Generate captions
        self._generate_captions(processed_sprites, console_config)
        
        # Save metadata
        self._save_metadata(output_path / "metadata")
        
        # Generate summary report
        report = self._generate_report(output_path)
        
        logger.info("✅ Dataset processing complete")
        logger.info(f"📊 Processed: {self.statistics['processed_files']}/{self.statistics['total_files']}")
        logger.info(f"🗑️  Duplicates removed: {self.statistics['duplicates_removed']}")
        logger.info(f"🔍 Quality filtered: {self.statistics['quality_filtered']}")
        
        return report
    
    def _discover_sprite_files(self, input_path: Path) -> List[Path]:
        """Discover all sprite files in input directory"""
        sprite_files = []
        
        for ext in self.config.dataset_config.input_formats:
            sprite_files.extend(input_path.rglob(f"*{ext}"))
        
        return sorted(sprite_files)
    
    def _process_files_parallel(
        self,
        files: List[Path],
        output_dir: Path,
        console_config: ConsoleConfig,
        max_workers: int = 4
    ) -> List[SpriteMetadata]:
        """Process files in parallel"""
        processed_sprites = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all files for processing
            future_to_file = {
                executor.submit(self._process_single_file, file, output_dir, console_config): file
                for file in files
            }
            
            # Process results with progress bar
            for future in tqdm(as_completed(future_to_file), total=len(files), desc="Processing sprites"):
                file_path = future_to_file[future]
                try:
                    result = future.result()
                    if result:
                        processed_sprites.append(result)
                        self.statistics["processed_files"] += 1
                except Exception as e:
                    logger.error(f"Error processing {file_path}: {e}")
                    self.statistics["errors"] += 1
        
        return processed_sprites
    
    def _process_single_file(
        self,
        file_path: Path,
        output_dir: Path,
        console_config: ConsoleConfig
    ) -> Optional[SpriteMetadata]:
        """Process a single sprite file"""
        try:
            # Load and validate image
            image = Image.open(file_path).convert("RGBA")
            
            # Calculate file hash
            file_hash = self._calculate_file_hash(file_path)
            
            # Calculate perceptual hash for duplicate detection
            perceptual_hash = str(imagehash.phash(image))
            
            # Check for duplicates
            if perceptual_hash in self.processed_hashes:
                self.statistics["duplicates_removed"] += 1
                return None
            
            # Calculate quality score
            quality_score = self._calculate_quality_score(image)
            
            # Filter by quality
            if quality_score < self.config.dataset_config.quality_threshold:
                self.statistics["quality_filtered"] += 1
                return None
            
            # Normalize image for console
            normalized_image = self._normalize_for_console(image, console_config)
            
            # Generate output filename
            safe_name = self._generate_safe_filename(file_path, file_hash[:8])
            output_file = output_dir / f"{safe_name}.png"
            
            # Save processed image
            normalized_image.save(output_file, "PNG")
            
            # Extract game title from path
            game_title = self._extract_game_title(file_path)
            
            # Determine sprite type
            sprite_type = self._classify_sprite_type(file_path, image)
            
            # Create metadata
            metadata = SpriteMetadata(
                file_path=str(output_file),
                original_path=str(file_path),
                console=console_config.name,
                game_title=game_title,
                sprite_type=sprite_type,
                size=normalized_image.size,
                color_count=len(normalized_image.getcolors(maxcolors=256) or []),
                file_hash=file_hash,
                perceptual_hash=perceptual_hash,
                quality_score=quality_score,
                caption="",  # Will be filled by caption generation
                tags=[]
            )
            
            # Add to processed hashes
            self.processed_hashes.add(perceptual_hash)
            
            return metadata
            
        except Exception as e:
            logger.error(f"Error processing {file_path}: {e}")
            return None
    
    def _calculate_file_hash(self, file_path: Path) -> str:
        """Calculate SHA-256 hash of file"""
        hasher = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hasher.update(chunk)
        return hasher.hexdigest()
    
    def _calculate_quality_score(self, image: Image.Image) -> float:
        """Calculate quality score for sprite (0.0 - 1.0)"""
        # Convert to numpy array
        img_array = np.array(image.convert("RGB"))
        
        # Calculate various quality metrics
        # 1. Sharpness (edge detection)
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        sharpness = cv2.Laplacian(gray, cv2.CV_64F).var()
        sharpness_score = min(sharpness / 100.0, 1.0)
        
        # 2. Color diversity
        unique_colors = len(np.unique(img_array.reshape(-1, img_array.shape[-1]), axis=0))
        color_score = min(unique_colors / 50.0, 1.0)
        
        # 3. Size penalty for very small images
        size_score = min((image.width * image.height) / (32 * 32), 1.0)
        
        # 4. Transparency check (prefer sprites with transparency)
        if image.mode == "RGBA":
            alpha = np.array(image)[:, :, 3]
            transparency_ratio = np.sum(alpha < 255) / alpha.size
            transparency_score = 0.5 + (transparency_ratio * 0.5)
        else:
            transparency_score = 0.3
        
        # Weighted average
        quality_score = (
            sharpness_score * 0.3 +
            color_score * 0.3 +
            size_score * 0.2 +
            transparency_score * 0.2
        )
        
        return quality_score
    
    def _normalize_for_console(self, image: Image.Image, console_config: ConsoleConfig) -> Image.Image:
        """Normalize image according to console specifications"""
        # Resize to target resolution
        target_size = self.config.dataset_config.target_size
        
        # Maintain aspect ratio
        image.thumbnail(target_size, Image.Resampling.LANCZOS)
        
        # Create new image with target size and transparent background
        normalized = Image.new("RGBA", target_size, (0, 0, 0, 0))
        
        # Center the image
        x = (target_size[0] - image.width) // 2
        y = (target_size[1] - image.height) // 2
        normalized.paste(image, (x, y), image if image.mode == "RGBA" else None)
        
        # Apply console-specific processing
        if console_config.name in ["nes", "gameboy"]:
            # Reduce color palette for 8-bit systems
            normalized = self._reduce_palette(normalized, console_config.palette_size)
        
        return normalized
    
    def _reduce_palette(self, image: Image.Image, max_colors: int) -> Image.Image:
        """Reduce color palette to match console limitations"""
        # Convert to palette mode to reduce colors
        if image.mode == "RGBA":
            # Handle transparency
            alpha = image.split()[-1]
            rgb_image = image.convert("RGB")
            rgb_image = rgb_image.quantize(colors=max_colors - 1)
            rgb_image = rgb_image.convert("RGBA")
            rgb_image.putalpha(alpha)
            return rgb_image
        else:
            return image.quantize(colors=max_colors)
    
    def _generate_safe_filename(self, original_path: Path, hash_suffix: str) -> str:
        """Generate safe filename for processed sprite"""
        # Extract meaningful parts from path
        game_name = original_path.parent.name
        sprite_name = original_path.stem
        
        # Clean up names
        safe_game = "".join(c for c in game_name if c.isalnum() or c in "-_")[:20]
        safe_sprite = "".join(c for c in sprite_name if c.isalnum() or c in "-_")[:20]
        
        return f"{safe_game}_{safe_sprite}_{hash_suffix}"
    
    def _extract_game_title(self, file_path: Path) -> str:
        """Extract game title from file path"""
        # Try to find game name in path hierarchy
        parts = file_path.parts
        
        # Look for common game name patterns
        for part in reversed(parts[:-1]):  # Exclude filename
            if any(keyword in part.lower() for keyword in ["mario", "zelda", "sonic", "mega"]):
                return part
        
        # Fall back to parent directory name
        return file_path.parent.name
    
    def _classify_sprite_type(self, file_path: Path, image: Image.Image) -> str:
        """Classify sprite type based on filename and properties"""
        filename = file_path.name.lower()
        
        # Character sprites
        if any(keyword in filename for keyword in ["character", "player", "hero", "mario", "link"]):
            return "character"
        
        # Enemy sprites
        if any(keyword in filename for keyword in ["enemy", "monster", "boss", "goomba", "koopa"]):
            return "enemy"
        
        # Item sprites
        if any(keyword in filename for keyword in ["item", "powerup", "coin", "mushroom"]):
            return "item"
        
        # Background elements
        if any(keyword in filename for keyword in ["tile", "background", "terrain", "platform"]):
            return "background"
        
        # UI elements
        if any(keyword in filename for keyword in ["ui", "hud", "menu", "font"]):
            return "ui"
        
        # Analyze image properties for classification
        width, height = image.size
        
        # Small square sprites are likely tiles
        if width == height and width <= 32:
            return "tile"
        
        # Tall sprites are likely characters
        if height > width * 1.5:
            return "character"
        
        # Wide sprites might be platforms
        if width > height * 2:
            return "platform"
        
        return "sprite"  # Default classification
    
    def _generate_captions(self, sprites: List[SpriteMetadata], console_config: ConsoleConfig):
        """Generate descriptive captions for sprites"""
        logger.info("🏷️  Generating captions...")
        
        for sprite in tqdm(sprites, desc="Generating captions"):
            # Basic caption template
            caption_parts = [
                f"{sprite.console.upper()} style",
                "pixel art sprite"
            ]
            
            # Add sprite type
            if sprite.sprite_type != "sprite":
                caption_parts.insert(1, sprite.sprite_type)
            
            # Add game context if available
            if sprite.game_title and sprite.game_title.lower() not in ["unknown", "sprites"]:
                caption_parts.append(f"from {sprite.game_title}")
            
            # Add technical details
            if sprite.size[0] == sprite.size[1]:
                caption_parts.append(f"{sprite.size[0]}x{sprite.size[0]}")
            else:
                caption_parts.append(f"{sprite.size[0]}x{sprite.size[1]}")
            
            # Add color information
            if sprite.color_count <= 4:
                caption_parts.append("monochrome style")
            elif sprite.color_count <= 16:
                caption_parts.append("limited palette")
            else:
                caption_parts.append("colorful")
            
            sprite.caption = ", ".join(caption_parts)
            
            # Generate tags
            sprite.tags = [
                sprite.console,
                sprite.sprite_type,
                "pixel_art",
                "retro_gaming"
            ]
            
            # Add size-based tags
            if min(sprite.size) <= 16:
                sprite.tags.append("micro_sprite")
            elif min(sprite.size) <= 32:
                sprite.tags.append("small_sprite")
            elif min(sprite.size) <= 64:
                sprite.tags.append("medium_sprite")
            else:
                sprite.tags.append("large_sprite")
    
    def _save_metadata(self, metadata_dir: Path):
        """Save all metadata to JSON files"""
        logger.info("💾 Saving metadata...")
        
        # Save individual metadata files
        for sprite in tqdm(self.sprite_metadata, desc="Saving metadata"):
            filename = Path(sprite.file_path).stem + "_metadata.json"
            metadata_file = metadata_dir / filename
            
            with open(metadata_file, 'w') as f:
                json.dump(asdict(sprite), f, indent=2)
        
        # Save consolidated metadata
        consolidated_file = metadata_dir / "all_sprites.json"
        with open(consolidated_file, 'w') as f:
            json.dump([asdict(sprite) for sprite in self.sprite_metadata], f, indent=2)
        
        logger.info(f"💾 Saved metadata for {len(self.sprite_metadata)} sprites")
    
    def _load_previous_state(self, output_path: Path):
        """Load state from previous run for resuming"""
        metadata_dir = output_path / "metadata"
        consolidated_file = metadata_dir / "all_sprites.json"
        
        if consolidated_file.exists():
            try:
                with open(consolidated_file, 'r') as f:
                    previous_metadata = json.load(f)
                
                for item in previous_metadata:
                    sprite = SpriteMetadata(**item)
                    self.sprite_metadata.append(sprite)
                    self.processed_hashes.add(sprite.perceptual_hash)
                
                logger.info(f"📥 Resumed with {len(self.sprite_metadata)} previously processed sprites")
            except Exception as e:
                logger.warning(f"Could not load previous state: {e}")
    
    def _generate_report(self, output_path: Path) -> Dict[str, any]:
        """Generate comprehensive processing report"""
        report = {
            "timestamp": str(Path().absolute()),
            "statistics": self.statistics,
            "dataset_summary": {
                "total_sprites": len(self.sprite_metadata),
                "consoles": list(set(sprite.console for sprite in self.sprite_metadata)),
                "sprite_types": {},
                "size_distribution": {},
                "quality_stats": {
                    "min_quality": min((s.quality_score for s in self.sprite_metadata), default=0),
                    "max_quality": max((s.quality_score for s in self.sprite_metadata), default=0),
                    "avg_quality": sum(s.quality_score for s in self.sprite_metadata) / len(self.sprite_metadata) if self.sprite_metadata else 0
                }
            }
        }
        
        # Sprite type distribution
        for sprite in self.sprite_metadata:
            sprite_type = sprite.sprite_type
            report["dataset_summary"]["sprite_types"][sprite_type] = report["dataset_summary"]["sprite_types"].get(sprite_type, 0) + 1
        
        # Size distribution
        for sprite in self.sprite_metadata:
            size_key = f"{sprite.size[0]}x{sprite.size[1]}"
            report["dataset_summary"]["size_distribution"][size_key] = report["dataset_summary"]["size_distribution"].get(size_key, 0) + 1
        
        # Save report
        report_file = output_path / "processing_report.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        return report