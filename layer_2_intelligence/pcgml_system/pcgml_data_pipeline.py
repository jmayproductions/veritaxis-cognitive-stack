"""
PCGML Data Pipeline for Game Content Processing
Implementation of comprehensive data processing pipeline for various game content types.

This module handles loading, preprocessing, and formatting of game assets including
sprites, levels, maps, textures, and other content for machine learning training.
"""

import os
import json
import numpy as np
import cv2
from PIL import Image
import pandas as pd
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any, Iterator
import logging
from collections import defaultdict
import yaml
import zipfile
import pickle
from dataclasses import dataclass
from enum import Enum

# Project imports
from pcgml_core import ContentRepresentation, SpriteRepresentation, LevelRepresentation, SequenceRepresentation

logger = logging.getLogger(__name__)


class ContentType(Enum):
    """Enumeration of supported content types"""
    SPRITE = "sprite"
    LEVEL = "level"
    MAP = "map"
    TEXTURE = "texture"
    STORY = "story"
    CARD = "card"
    MUSIC = "music"
    SOUND = "sound"


@dataclass
class ContentItem:
    """Data structure for a piece of game content"""
    content_id: str
    content_type: ContentType
    file_path: str
    metadata: Dict[str, Any]
    processed_data: Optional[np.ndarray] = None
    tags: List[str] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []


class GameContentDataset:
    """Dataset class for organizing and accessing game content"""
    
    def __init__(self, dataset_name: str, content_dir: str):
        self.dataset_name = dataset_name
        self.content_dir = Path(content_dir)
        self.items: List[ContentItem] = []
        self.content_index: Dict[str, ContentItem] = {}
        self.type_index: Dict[ContentType, List[ContentItem]] = defaultdict(list)
        self.tag_index: Dict[str, List[ContentItem]] = defaultdict(list)
        
    def add_item(self, item: ContentItem):
        """Add content item to dataset"""
        self.items.append(item)
        self.content_index[item.content_id] = item
        self.type_index[item.content_type].append(item)
        
        for tag in item.tags:
            self.tag_index[tag].append(item)
            
    def get_by_type(self, content_type: ContentType) -> List[ContentItem]:
        """Get all items of specific type"""
        return self.type_index[content_type]
        
    def get_by_tag(self, tag: str) -> List[ContentItem]:
        """Get all items with specific tag"""
        return self.tag_index[tag]
        
    def get_by_id(self, content_id: str) -> Optional[ContentItem]:
        """Get item by ID"""
        return self.content_index.get(content_id)
        
    def filter_items(self, content_type: Optional[ContentType] = None, 
                    tags: Optional[List[str]] = None) -> List[ContentItem]:
        """Filter items by type and tags"""
        items = self.items
        
        if content_type:
            items = [item for item in items if item.content_type == content_type]
            
        if tags:
            items = [item for item in items 
                    if any(tag in item.tags for tag in tags)]
                    
        return items
        
    def __len__(self) -> int:
        return len(self.items)
        
    def __iter__(self) -> Iterator[ContentItem]:
        return iter(self.items)


class SpriteProcessor:
    """Processor for sprite/image content"""
    
    def __init__(self, target_size: Tuple[int, int] = (32, 32), 
                 normalize: bool = True):
        self.target_size = target_size
        self.normalize = normalize
        self.representation = SpriteRepresentation(target_size)
        
    def process_sprite(self, file_path: str, metadata: Dict[str, Any] = None) -> np.ndarray:
        """Process single sprite file"""
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Sprite file not found: {file_path}")
            
        # Load and process image
        image = cv2.imread(file_path, cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError(f"Could not load image: {file_path}")
            
        # Resize to target size
        if image.shape[:2] != self.target_size:
            image = cv2.resize(image, self.target_size)
            
        # Normalize if requested
        if self.normalize:
            image = image.astype(np.float32) / 255.0
            
        # Convert BGR to RGB
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        return image
        
    def extract_sprite_features(self, image: np.ndarray) -> Dict[str, Any]:
        """Extract visual features from sprite"""
        
        features = {}
        
        # Color statistics
        features['mean_rgb'] = np.mean(image, axis=(0, 1)).tolist()
        features['std_rgb'] = np.std(image, axis=(0, 1)).tolist()
        
        # Dominant colors (simplified)
        pixels = image.reshape(-1, 3)
        from sklearn.cluster import KMeans
        kmeans = KMeans(n_clusters=3, random_state=42)
        kmeans.fit(pixels)
        features['dominant_colors'] = kmeans.cluster_centers_.tolist()
        
        # Edge density
        gray = cv2.cvtColor((image * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        features['edge_density'] = np.sum(edges > 0) / edges.size
        
        # Transparency (if alpha channel exists)
        if image.shape[2] == 4:
            features['transparency_ratio'] = np.sum(image[:, :, 3] < 0.1) / image[:, :, 3].size
        else:
            features['transparency_ratio'] = 0.0
            
        return features


class LevelProcessor:
    """Processor for level/map content"""
    
    def __init__(self, tile_vocab: Dict[str, int] = None):
        self.representation = LevelRepresentation(tile_vocab)
        self.tile_vocab = self.representation.tile_vocab
        
    def process_text_level(self, file_path: str) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Process text-based level file"""
        
        with open(file_path, 'r') as f:
            lines = f.readlines()
            
        # Parse level data
        level_data = []
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):  # Skip comments
                row = line.split()
                level_data.append(row)
                
        # Encode level
        encoded_level = self.representation.encode(level_data)
        
        # Extract metadata
        metadata = self.extract_level_features(encoded_level)
        
        return encoded_level, metadata
        
    def process_json_level(self, file_path: str) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Process JSON-based level file"""
        
        with open(file_path, 'r') as f:
            level_json = json.load(f)
            
        # Extract grid data
        if 'grid' in level_json:
            level_data = level_json['grid']
        elif 'tiles' in level_json:
            level_data = level_json['tiles']
        else:
            raise ValueError("JSON level must contain 'grid' or 'tiles' field")
            
        # Encode level
        encoded_level = self.representation.encode(level_data)
        
        # Combine JSON metadata with extracted features
        metadata = level_json.get('metadata', {})
        metadata.update(self.extract_level_features(encoded_level))
        
        return encoded_level, metadata
        
    def extract_level_features(self, level_array: np.ndarray) -> Dict[str, Any]:
        """Extract structural features from level"""
        
        features = {}
        
        # Basic dimensions
        features['height'], features['width'] = level_array.shape
        features['total_tiles'] = level_array.size
        
        # Tile type distribution
        unique, counts = np.unique(level_array, return_counts=True)
        tile_distribution = {}
        for tile_id, count in zip(unique, counts):
            tile_name = self.representation.reverse_vocab.get(tile_id, f'unknown_{tile_id}')
            tile_distribution[tile_name] = int(count)
        features['tile_distribution'] = tile_distribution
        
        # Density metrics
        non_empty_tiles = np.sum(level_array > 0)
        features['density'] = non_empty_tiles / level_array.size
        
        # Path analysis (simplified)
        ground_tiles = np.sum(level_array == self.tile_vocab.get('ground', 1))
        platform_tiles = np.sum(level_array == self.tile_vocab.get('platform', 6))
        features['traversable_ratio'] = (ground_tiles + platform_tiles) / level_array.size
        
        # Enemy and collectible counts
        features['enemy_count'] = int(np.sum(level_array == self.tile_vocab.get('enemy', 4)))
        features['coin_count'] = int(np.sum(level_array == self.tile_vocab.get('coin', 5)))
        
        # Complexity metrics
        features['unique_tile_types'] = len(unique)
        features['entropy'] = self.calculate_entropy(level_array)
        
        return features
        
    def calculate_entropy(self, level_array: np.ndarray) -> float:
        """Calculate Shannon entropy of tile distribution"""
        
        unique, counts = np.unique(level_array, return_counts=True)
        probabilities = counts / counts.sum()
        entropy = -np.sum(probabilities * np.log2(probabilities + 1e-10))
        
        return float(entropy)


class TextProcessor:
    """Processor for text-based content (stories, card text, etc.)"""
    
    def __init__(self, max_length: int = 128):
        self.representation = SequenceRepresentation(max_length=max_length)
        self.max_length = max_length
        
    def process_story_file(self, file_path: str) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Process story/narrative text file"""
        
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
            
        # Encode text
        if not self.representation.vocab:
            # Build vocab from this text (should be done across dataset)
            self.representation.build_vocab([text])
            
        encoded_text = self.representation.encode(text)
        
        # Extract features
        metadata = self.extract_text_features(text)
        
        return encoded_text, metadata
        
    def extract_text_features(self, text: str) -> Dict[str, Any]:
        """Extract linguistic features from text"""
        
        features = {}
        
        # Basic stats
        features['character_count'] = len(text)
        features['word_count'] = len(text.split())
        features['sentence_count'] = text.count('.') + text.count('!') + text.count('?')
        
        # Vocabulary richness
        words = text.lower().split()
        unique_words = set(words)
        features['vocabulary_size'] = len(unique_words)
        features['vocabulary_richness'] = len(unique_words) / len(words) if words else 0
        
        # Average word length
        features['avg_word_length'] = np.mean([len(word) for word in words]) if words else 0
        
        # Readability (simplified)
        avg_sentence_length = len(words) / features['sentence_count'] if features['sentence_count'] > 0 else 0
        features['avg_sentence_length'] = avg_sentence_length
        
        return features


class PCGMLDataPipeline:
    """Main data pipeline for PCGML content processing"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.datasets: Dict[str, GameContentDataset] = {}
        
        # Initialize processors
        self.sprite_processor = SpriteProcessor(
            target_size=config.get('sprite_size', (32, 32)),
            normalize=config.get('normalize_sprites', True)
        )
        
        self.level_processor = LevelProcessor(
            tile_vocab=config.get('tile_vocab')
        )
        
        self.text_processor = TextProcessor(
            max_length=config.get('max_text_length', 128)
        )
        
    def create_dataset(self, dataset_name: str, content_dir: str) -> GameContentDataset:
        """Create new dataset"""
        
        dataset = GameContentDataset(dataset_name, content_dir)
        self.datasets[dataset_name] = dataset
        
        logger.info(f"Created dataset: {dataset_name}")
        return dataset
        
    def scan_directory(self, dataset_name: str, directory: str, 
                      recursive: bool = True) -> int:
        """Scan directory for game content and add to dataset"""
        
        if dataset_name not in self.datasets:
            self.create_dataset(dataset_name, directory)
            
        dataset = self.datasets[dataset_name]
        directory = Path(directory)
        
        content_count = 0
        
        # Define file type mappings
        sprite_extensions = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff'}
        level_extensions = {'.txt', '.level', '.map'}
        json_extensions = {'.json'}
        story_extensions = {'.story', '.txt'}
        
        # Scan files
        pattern = "**/*" if recursive else "*"
        for file_path in directory.glob(pattern):
            if file_path.is_file():
                
                extension = file_path.suffix.lower()
                content_type = None
                tags = []
                
                # Determine content type
                if extension in sprite_extensions:
                    content_type = ContentType.SPRITE
                    tags.append('visual')
                elif extension in level_extensions:
                    content_type = ContentType.LEVEL
                    tags.append('layout')
                elif extension in json_extensions:
                    # Could be level or other structured data
                    try:
                        with open(file_path, 'r') as f:
                            data = json.load(f)
                        if 'grid' in data or 'tiles' in data:
                            content_type = ContentType.LEVEL
                            tags.append('layout')
                        else:
                            content_type = ContentType.CARD  # Default for JSON
                            tags.append('structured')
                    except:
                        continue
                        
                if content_type:
                    # Create content item
                    content_id = f"{dataset_name}_{content_count:04d}"
                    
                    # Add game/folder tags
                    folder_parts = file_path.relative_to(directory).parts[:-1]
                    tags.extend(folder_parts)
                    
                    item = ContentItem(
                        content_id=content_id,
                        content_type=content_type,
                        file_path=str(file_path),
                        metadata={'source_directory': str(directory)},
                        tags=tags
                    )
                    
                    dataset.add_item(item)
                    content_count += 1
                    
        logger.info(f"Scanned {content_count} content items from {directory}")
        return content_count
        
    def process_dataset(self, dataset_name: str, force_reprocess: bool = False) -> Dict[str, Any]:
        """Process all items in dataset"""
        
        if dataset_name not in self.datasets:
            raise ValueError(f"Dataset not found: {dataset_name}")
            
        dataset = self.datasets[dataset_name]
        processing_stats = defaultdict(int)
        
        for item in dataset:
            
            # Skip if already processed
            if item.processed_data is not None and not force_reprocess:
                continue
                
            try:
                # Process based on content type
                if item.content_type == ContentType.SPRITE:
                    processed_data = self.sprite_processor.process_sprite(item.file_path)
                    features = self.sprite_processor.extract_sprite_features(processed_data)
                    item.metadata.update(features)
                    
                elif item.content_type == ContentType.LEVEL:
                    if item.file_path.endswith('.json'):
                        processed_data, features = self.level_processor.process_json_level(item.file_path)
                    else:
                        processed_data, features = self.level_processor.process_text_level(item.file_path)
                    item.metadata.update(features)
                    
                elif item.content_type == ContentType.STORY:
                    processed_data, features = self.text_processor.process_story_file(item.file_path)
                    item.metadata.update(features)
                    
                else:
                    logger.warning(f"Unsupported content type: {item.content_type}")
                    continue
                    
                item.processed_data = processed_data
                processing_stats[item.content_type.value] += 1
                
            except Exception as e:
                logger.error(f"Error processing {item.file_path}: {e}")
                processing_stats['errors'] += 1
                
        logger.info(f"Processing complete for {dataset_name}: {dict(processing_stats)}")
        return dict(processing_stats)
        
    def get_training_data(self, dataset_name: str, content_type: ContentType, 
                         batch_size: Optional[int] = None) -> Tuple[np.ndarray, List[Dict[str, Any]]]:
        """Get training data for specific content type"""
        
        if dataset_name not in self.datasets:
            raise ValueError(f"Dataset not found: {dataset_name}")
            
        dataset = self.datasets[dataset_name]
        items = dataset.get_by_type(content_type)
        
        # Filter processed items
        processed_items = [item for item in items if item.processed_data is not None]
        
        if not processed_items:
            raise ValueError(f"No processed items found for {content_type}")
            
        # Stack data
        data_arrays = [item.processed_data for item in processed_items]
        metadata_list = [item.metadata for item in processed_items]
        
        # Handle different data shapes
        if data_arrays[0].ndim == 3:  # Images
            training_data = np.stack(data_arrays)
        elif data_arrays[0].ndim == 2:  # 2D levels
            # Pad to same size
            max_h = max(arr.shape[0] for arr in data_arrays)
            max_w = max(arr.shape[1] for arr in data_arrays)
            
            padded_arrays = []
            for arr in data_arrays:
                padded = np.zeros((max_h, max_w), dtype=arr.dtype)
                padded[:arr.shape[0], :arr.shape[1]] = arr
                padded_arrays.append(padded)
                
            training_data = np.stack(padded_arrays)
            
        elif data_arrays[0].ndim == 1:  # 1D sequences
            training_data = np.stack(data_arrays)
        else:
            training_data = np.array(data_arrays)
            
        # Apply batching if requested
        if batch_size:
            n_samples = len(training_data)
            n_batches = (n_samples + batch_size - 1) // batch_size
            
            batched_data = []
            batched_metadata = []
            
            for i in range(n_batches):
                start_idx = i * batch_size
                end_idx = min((i + 1) * batch_size, n_samples)
                
                batched_data.append(training_data[start_idx:end_idx])
                batched_metadata.append(metadata_list[start_idx:end_idx])
                
            return batched_data, batched_metadata
            
        return training_data, metadata_list
        
    def save_dataset(self, dataset_name: str, save_path: str):
        """Save processed dataset"""
        
        if dataset_name not in self.datasets:
            raise ValueError(f"Dataset not found: {dataset_name}")
            
        dataset = self.datasets[dataset_name]
        save_dir = Path(save_path)
        save_dir.mkdir(parents=True, exist_ok=True)
        
        # Save dataset metadata
        dataset_info = {
            'name': dataset.dataset_name,
            'content_dir': str(dataset.content_dir),
            'item_count': len(dataset),
            'type_counts': {ct.value: len(items) for ct, items in dataset.type_index.items()},
            'tags': list(dataset.tag_index.keys())
        }
        
        with open(save_dir / 'dataset_info.json', 'w') as f:
            json.dump(dataset_info, f, indent=2)
            
        # Save items
        with open(save_dir / 'items.pkl', 'wb') as f:
            pickle.dump(dataset.items, f)
            
        # Save processed data separately for efficiency
        for content_type in dataset.type_index:
            items = dataset.get_by_type(content_type)
            processed_items = [item for item in items if item.processed_data is not None]
            
            if processed_items:
                data_file = save_dir / f'{content_type.value}_data.npz'
                
                data_dict = {}
                for i, item in enumerate(processed_items):
                    data_dict[f'item_{i}'] = item.processed_data
                    
                np.savez_compressed(data_file, **data_dict)
                
        logger.info(f"Dataset {dataset_name} saved to {save_path}")
        
    def load_dataset(self, dataset_name: str, load_path: str):
        """Load processed dataset"""
        
        load_dir = Path(load_path)
        
        # Load dataset info
        with open(load_dir / 'dataset_info.json', 'r') as f:
            dataset_info = json.load(f)
            
        # Load items
        with open(load_dir / 'items.pkl', 'rb') as f:
            items = pickle.load(f)
            
        # Create dataset
        dataset = GameContentDataset(dataset_name, dataset_info['content_dir'])
        
        for item in items:
            dataset.add_item(item)
            
        # Load processed data
        for content_type_str in dataset_info['type_counts']:
            content_type = ContentType(content_type_str)
            data_file = load_dir / f'{content_type_str}_data.npz'
            
            if data_file.exists():
                data_dict = np.load(data_file)
                items = dataset.get_by_type(content_type)
                
                for i, item in enumerate(items):
                    if f'item_{i}' in data_dict:
                        item.processed_data = data_dict[f'item_{i}']
                        
        self.datasets[dataset_name] = dataset
        logger.info(f"Dataset {dataset_name} loaded from {load_path}")
        
    def get_dataset_stats(self, dataset_name: str) -> Dict[str, Any]:
        """Get comprehensive dataset statistics"""
        
        if dataset_name not in self.datasets:
            raise ValueError(f"Dataset not found: {dataset_name}")
            
        dataset = self.datasets[dataset_name]
        
        stats = {
            'name': dataset.dataset_name,
            'total_items': len(dataset),
            'content_types': {},
            'tags': {},
            'processing_status': {}
        }
        
        # Content type breakdown
        for content_type, items in dataset.type_index.items():
            stats['content_types'][content_type.value] = {
                'count': len(items),
                'processed': sum(1 for item in items if item.processed_data is not None)
            }
            
        # Tag breakdown
        for tag, items in dataset.tag_index.items():
            stats['tags'][tag] = len(items)
            
        # Processing status
        total_processed = sum(1 for item in dataset if item.processed_data is not None)
        stats['processing_status'] = {
            'total_processed': total_processed,
            'processing_rate': total_processed / len(dataset) if dataset else 0
        }
        
        return stats


def create_default_pipeline_config() -> Dict[str, Any]:
    """Create default pipeline configuration"""
    
    return {
        'sprite_size': (32, 32),
        'normalize_sprites': True,
        'max_text_length': 128,
        'tile_vocab': {
            'empty': 0, 'ground': 1, 'brick': 2, 'pipe': 3,
            'enemy': 4, 'coin': 5, 'platform': 6, 'player_spawn': 7,
            'wall': 8, 'door': 9, 'key': 10, 'hazard': 11
        }
    }


if __name__ == "__main__":
    # Example usage
    config = create_default_pipeline_config()
    pipeline = PCGMLDataPipeline(config)
    
    # Example workflow
    print("PCGML Data Pipeline initialized")
    print("Example workflow:")
    print("1. pipeline.scan_directory('mario_data', 'path/to/mario/assets')")
    print("2. pipeline.process_dataset('mario_data')")
    print("3. training_data, metadata = pipeline.get_training_data('mario_data', ContentType.SPRITE)")
    print("4. pipeline.save_dataset('mario_data', 'processed_datasets/mario')")