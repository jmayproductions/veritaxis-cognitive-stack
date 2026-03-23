"""
Auto-Classification Engine
Automatically categorizes pixel art using DBSCAN clustering, OpenPose embeddings, and visual features.
"""

import os
import json
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple, Union
import logging
from collections import defaultdict, Counter
import pickle

from PIL import Image, ImageFilter, ImageEnhance
import cv2
from sklearn.cluster import DBSCAN
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

# Try to import optional dependencies
try:
    import torch
    import torch.nn.functional as F
    from torchvision import transforms
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    logging.warning("PyTorch not available. Using basic classification.")

try:
    from transformers import CLIPModel, CLIPProcessor
    CLIP_AVAILABLE = True
except ImportError:
    CLIP_AVAILABLE = False
    logging.warning("CLIP not available. Using basic visual features.")

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    logging.warning("MediaPipe not available. Pose detection disabled.")

logger = logging.getLogger(__name__)

class AutoClassificationEngine:
    """
    Automatically classifies pixel art into categories using multiple feature extractors
    and DBSCAN clustering with intelligent parameter selection.
    """
    
    def __init__(self, cache_dir: str = "classification_cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        
        # Initialize feature extractors
        self.feature_extractors = {}
        self._initialize_extractors()
        
        # Classification categories
        self.categories = {
            "character": ["human", "monster", "npc", "protagonist", "enemy"],
            "object": ["weapon", "item", "treasure", "pickup", "tool"],
            "environment": ["tile", "background", "terrain", "prop", "decoration"],
            "effect": ["explosion", "magic", "particle", "ui", "text"],
            "animation": ["walk", "run", "attack", "idle", "death", "jump"]
        }
        
        # Visual feature weights
        self.feature_weights = {
            "color_histogram": 0.15,
            "edge_density": 0.20,
            "texture_features": 0.15,
            "shape_features": 0.20,
            "pose_features": 0.15,
            "clip_features": 0.15
        }
        
        # Cache for extracted features
        self.feature_cache = {}
        self.classification_cache = {}
        
        # Load cached data if available
        self._load_caches()
    
    def _initialize_extractors(self):
        """Initialize feature extractors"""
        
        # Initialize CLIP if available
        if CLIP_AVAILABLE and TORCH_AVAILABLE:
            try:
                self.feature_extractors["clip"] = {
                    "model": CLIPModel.from_pretrained("openai/clip-vit-base-patch32"),
                    "processor": CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
                }
                logger.info("CLIP model loaded for semantic features")
            except Exception as e:
                logger.warning(f"Could not load CLIP: {e}")
        
        # Initialize MediaPipe for pose detection
        if MEDIAPIPE_AVAILABLE:
            try:
                self.feature_extractors["pose"] = {
                    "model": mp.solutions.pose.Pose(
                        static_image_mode=True,
                        model_complexity=1,
                        enable_segmentation=False,
                        min_detection_confidence=0.3
                    ),
                    "drawing": mp.solutions.drawing_utils
                }
                logger.info("MediaPipe pose detection loaded")
            except Exception as e:
                logger.warning(f"Could not load MediaPipe: {e}")
    
    def classify_dataset(self, frames: List[str], metadata: Dict = None) -> Dict[str, Any]:
        """
        Main classification function - processes entire dataset
        """
        logger.info(f"Classifying dataset with {len(frames)} frames")
        
        if len(frames) == 0:
            return {"error": "No frames to classify"}
        
        # Extract features for all frames
        logger.info("Extracting features...")
        all_features = []
        frame_metadata = []
        valid_frames = []
        
        for i, frame_path in enumerate(frames):
            try:
                features = self._extract_all_features(frame_path)
                if features is not None:
                    all_features.append(features)
                    frame_metadata.append({
                        "frame_path": frame_path,
                        "frame_index": i,
                        "frame_name": Path(frame_path).name
                    })
                    valid_frames.append(frame_path)
                else:
                    logger.warning(f"Could not extract features from {frame_path}")
            except Exception as e:
                logger.warning(f"Error processing frame {frame_path}: {e}")
        
        if len(all_features) == 0:
            return {"error": "Could not extract features from any frames"}
        
        logger.info(f"Successfully extracted features from {len(all_features)} frames")
        
        # Normalize features
        feature_matrix = np.array(all_features)
        scaler = StandardScaler()
        normalized_features = scaler.fit_transform(feature_matrix)
        
        # Perform DBSCAN clustering
        clustering_result = self._perform_clustering(normalized_features)
        
        # Classify clusters using multiple approaches
        cluster_classifications = self._classify_clusters(
            valid_frames, 
            clustering_result["labels"], 
            all_features
        )
        
        # Build final classification result
        result = {
            "total_frames": len(frames),
            "processed_frames": len(valid_frames),
            "feature_dimensions": feature_matrix.shape[1],
            "clustering": clustering_result,
            "classifications": cluster_classifications,
            "category_distribution": self._get_category_distribution(cluster_classifications),
            "recommendations": self._generate_training_recommendations(cluster_classifications, metadata)
        }
        
        # Save classification to cache
        self._save_classification_result(result)
        
        return result
    
    def _extract_all_features(self, image_path: str) -> Optional[np.ndarray]:
        """Extract all features from a single image"""
        
        # Check cache first
        cache_key = f"{image_path}_{os.path.getmtime(image_path)}"
        if cache_key in self.feature_cache:
            return self.feature_cache[cache_key]
        
        try:
            # Load image
            image = Image.open(image_path).convert('RGB')
            image_array = np.array(image)
            
            # Extract different feature types
            features = []
            
            # Basic visual features
            color_hist = self._extract_color_histogram(image)
            edge_density = self._extract_edge_density(image_array)
            texture_features = self._extract_texture_features(image_array)
            shape_features = self._extract_shape_features(image_array)
            
            features.extend(color_hist)
            features.append(edge_density)
            features.extend(texture_features)
            features.extend(shape_features)
            
            # Advanced features if available
            if "pose" in self.feature_extractors:
                pose_features = self._extract_pose_features(image_array)
                features.extend(pose_features)
            else:
                features.extend([0] * 10)  # Placeholder
            
            if "clip" in self.feature_extractors:
                clip_features = self._extract_clip_features(image)
                features.extend(clip_features)
            else:
                features.extend([0] * 20)  # Placeholder
            
            # Convert to numpy array
            feature_vector = np.array(features, dtype=np.float32)
            
            # Cache result
            self.feature_cache[cache_key] = feature_vector
            
            return feature_vector
            
        except Exception as e:
            logger.error(f"Error extracting features from {image_path}: {e}")
            return None
    
    def _extract_color_histogram(self, image: Image.Image, bins: int = 16) -> List[float]:
        """Extract color histogram features"""
        
        # Convert to HSV for better color representation
        hsv_image = image.convert('HSV')
        
        # Extract histograms for each channel
        h_hist = np.histogram(np.array(hsv_image)[:,:,0], bins=bins, range=(0, 256))[0]
        s_hist = np.histogram(np.array(hsv_image)[:,:,1], bins=bins, range=(0, 256))[0]
        v_hist = np.histogram(np.array(hsv_image)[:,:,2], bins=bins, range=(0, 256))[0]
        
        # Normalize histograms
        total_pixels = image.width * image.height
        h_hist = h_hist.astype(float) / total_pixels
        s_hist = s_hist.astype(float) / total_pixels
        v_hist = v_hist.astype(float) / total_pixels
        
        return np.concatenate([h_hist, s_hist, v_hist]).tolist()
    
    def _extract_edge_density(self, image_array: np.ndarray) -> float:
        """Extract edge density using Canny edge detection"""
        
        # Convert to grayscale
        gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
        
        # Apply Canny edge detection
        edges = cv2.Canny(gray, 50, 150)
        
        # Calculate edge density
        edge_pixels = np.sum(edges > 0)
        total_pixels = edges.size
        
        return float(edge_pixels / total_pixels)
    
    def _extract_texture_features(self, image_array: np.ndarray) -> List[float]:
        """Extract texture features using local binary patterns and Gabor filters"""
        
        # Convert to grayscale
        gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
        
        features = []
        
        # Local Binary Pattern (simplified)
        lbp_hist = np.histogram(gray.flatten(), bins=8, range=(0, 256))[0]
        lbp_hist = lbp_hist.astype(float) / np.sum(lbp_hist)
        features.extend(lbp_hist)
        
        # Gabor filter responses (simplified)
        for angle in [0, 45, 90, 135]:
            angle_rad = np.radians(angle)
            kernel = cv2.getGaborKernel((9, 9), 2, angle_rad, 2*np.pi, 0.5, 0, ktype=cv2.CV_32F)
            filtered = cv2.filter2D(gray, cv2.CV_8UC3, kernel)
            features.append(np.mean(filtered))
            features.append(np.std(filtered))
        
        return features
    
    def _extract_shape_features(self, image_array: np.ndarray) -> List[float]:
        """Extract shape-based features"""
        
        # Convert to grayscale and threshold
        gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
        _, thresh = cv2.threshold(gray, 128, 255, cv2.THRESH_BINARY)
        
        # Find contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        features = []
        
        if contours:
            # Get largest contour
            largest_contour = max(contours, key=cv2.contourArea)
            
            # Area and perimeter
            area = cv2.contourArea(largest_contour)
            perimeter = cv2.arcLength(largest_contour, True)
            
            # Aspect ratio
            x, y, w, h = cv2.boundingRect(largest_contour)
            aspect_ratio = float(w) / h if h > 0 else 0
            
            # Solidity (convex hull ratio)
            hull = cv2.convexHull(largest_contour)
            hull_area = cv2.contourArea(hull)
            solidity = float(area) / hull_area if hull_area > 0 else 0
            
            # Compactness
            compactness = 4 * np.pi * area / (perimeter * perimeter) if perimeter > 0 else 0
            
            features = [
                area / (image_array.shape[0] * image_array.shape[1]),  # Normalized area
                aspect_ratio,
                solidity,
                compactness,
                len(contours)  # Number of objects
            ]
        else:
            features = [0, 0, 0, 0, 0]
        
        return features
    
    def _extract_pose_features(self, image_array: np.ndarray) -> List[float]:
        """Extract pose features using MediaPipe"""
        
        if "pose" not in self.feature_extractors:
            return [0] * 10  # Return zeros if not available
        
        try:
            pose_model = self.feature_extractors["pose"]["model"]
            
            # Convert BGR to RGB (MediaPipe expects RGB)
            rgb_image = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
            results = pose_model.process(rgb_image)
            
            features = []
            
            if results.pose_landmarks:
                landmarks = results.pose_landmarks.landmark
                
                # Key pose points (simplified)
                key_points = [0, 11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28]  # Major body joints
                
                for point_idx in key_points:
                    if point_idx < len(landmarks):
                        landmark = landmarks[point_idx]
                        features.append(landmark.x)
                        features.append(landmark.y)
                        features.append(landmark.visibility)
                
                # Pad or truncate to fixed size
                features = features[:30] + [0] * max(0, 30 - len(features))
                
                # Add pose confidence
                pose_confidence = np.mean([lm.visibility for lm in landmarks])
                features.append(pose_confidence)
                
            else:
                features = [0] * 31  # No pose detected
            
            # Reduce to 10 key features for clustering
            if len(features) > 10:
                # Use PCA or select key features
                features = features[::3][:10]  # Sample every 3rd feature
            
            return features[:10] + [0] * max(0, 10 - len(features))
            
        except Exception as e:
            logger.warning(f"Error in pose extraction: {e}")
            return [0] * 10
    
    def _extract_clip_features(self, image: Image.Image) -> List[float]:
        """Extract semantic features using CLIP"""
        
        if "clip" not in self.feature_extractors:
            return [0] * 20  # Return zeros if not available
        
        try:
            clip_model = self.feature_extractors["clip"]["model"]
            clip_processor = self.feature_extractors["clip"]["processor"]
            
            # Process image
            inputs = clip_processor(images=image, return_tensors="pt")
            
            with torch.no_grad():
                image_features = clip_model.get_image_features(**inputs)
                # Reduce dimensionality for clustering
                image_features = F.normalize(image_features, dim=-1)
                features = image_features.squeeze().numpy()[:20]  # Take first 20 dimensions
            
            return features.tolist()
            
        except Exception as e:
            logger.warning(f"Error in CLIP extraction: {e}")
            return [0] * 20
    
    def _perform_clustering(self, features: np.ndarray) -> Dict[str, Any]:
        """Perform DBSCAN clustering with automatic parameter selection"""
        
        logger.info("Performing DBSCAN clustering...")
        
        # Try different eps values to find optimal clustering
        eps_values = [0.3, 0.5, 0.8, 1.0, 1.5, 2.0]
        min_samples_values = [2, 3, 4, 5]
        
        best_score = -1
        best_params = None
        best_labels = None
        
        for eps in eps_values:
            for min_samples in min_samples_values:
                try:
                    # Perform clustering
                    dbscan = DBSCAN(eps=eps, min_samples=min_samples, metric='euclidean')
                    labels = dbscan.fit_predict(features)
                    
                    # Skip if too few clusters or too many noise points
                    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
                    n_noise = list(labels).count(-1)
                    
                    if n_clusters < 2 or n_noise > len(features) * 0.5:
                        continue
                    
                    # Calculate silhouette score for valid clusterings
                    if n_clusters > 1 and len(set(labels)) > 1:
                        score = silhouette_score(features, labels)
                        
                        # Prefer solutions with reasonable number of clusters
                        if 2 <= n_clusters <= min(20, len(features) // 3):
                            score += 0.1  # Bonus for good cluster count
                        
                        if score > best_score:
                            best_score = score
                            best_params = {"eps": eps, "min_samples": min_samples}
                            best_labels = labels
                
                except Exception as e:
                    logger.debug(f"Clustering failed for eps={eps}, min_samples={min_samples}: {e}")
                    continue
        
        # Fall back to default if no good clustering found
        if best_labels is None:
            logger.warning("No optimal clustering found, using default parameters")
            dbscan = DBSCAN(eps=1.0, min_samples=3, metric='euclidean')
            best_labels = dbscan.fit_predict(features)
            best_params = {"eps": 1.0, "min_samples": 3}
            best_score = -1
        
        n_clusters = len(set(best_labels)) - (1 if -1 in best_labels else 0)
        n_noise = list(best_labels).count(-1)
        
        logger.info(f"Clustering complete: {n_clusters} clusters, {n_noise} noise points")
        
        return {
            "labels": best_labels.tolist(),
            "n_clusters": n_clusters,
            "n_noise": n_noise,
            "silhouette_score": best_score,
            "parameters": best_params,
            "cluster_sizes": Counter(best_labels.tolist())
        }
    
    def _classify_clusters(self, frames: List[str], labels: List[int], features: List[np.ndarray]) -> Dict[str, Any]:
        """Classify each cluster into semantic categories"""
        
        logger.info("Classifying clusters...")
        
        cluster_classifications = {}
        frame_classifications = {}
        
        # Group frames by cluster
        clusters = defaultdict(list)
        for i, (frame, label) in enumerate(zip(frames, labels)):
            clusters[label].append((frame, features[i], i))
        
        # Classify each cluster
        for cluster_id, cluster_frames in clusters.items():
            if cluster_id == -1:  # Noise cluster
                classification = {
                    "category": "misc",
                    "subcategory": "noise",
                    "confidence": 0.1,
                    "description": "Outlier/noise frames",
                    "frame_count": len(cluster_frames)
                }
            else:
                classification = self._classify_single_cluster(cluster_frames)
            
            cluster_classifications[str(cluster_id)] = classification
            
            # Store individual frame classifications
            for frame_path, _, frame_idx in cluster_frames:
                frame_classifications[frame_path] = {
                    "cluster_id": cluster_id,
                    "category": classification["category"],
                    "subcategory": classification["subcategory"],
                    "confidence": classification["confidence"],
                    "frame_index": frame_idx
                }
        
        return {
            "cluster_classifications": cluster_classifications,
            "frame_classifications": frame_classifications,
            "classification_summary": self._summarize_classifications(cluster_classifications)
        }
    
    def _classify_single_cluster(self, cluster_frames: List[Tuple]) -> Dict[str, Any]:
        """Classify a single cluster based on its characteristics"""
        
        frame_paths = [frame[0] for frame in cluster_frames]
        features = [frame[1] for frame in cluster_frames]
        
        # Analyze cluster characteristics
        avg_features = np.mean(features, axis=0)
        
        # Feature-based classification heuristics
        classification = self._heuristic_classification(avg_features, frame_paths)
        
        # Add cluster-specific metadata
        classification.update({
            "frame_count": len(cluster_frames),
            "representative_frame": frame_paths[0],  # First frame as representative
            "sample_frames": frame_paths[:3],  # Up to 3 sample frames
        })
        
        return classification
    
    def _heuristic_classification(self, features: np.ndarray, frame_paths: List[str]) -> Dict[str, Any]:
        """Classify based on feature analysis and filename heuristics"""
        
        # Default classification
        category = "object"
        subcategory = "unknown"
        confidence = 0.5
        description = "Unclassified object"
        
        try:
            # Analyze filenames for hints
            filename_hints = []
            for path in frame_paths[:5]:  # Check first 5 filenames
                filename = Path(path).stem.lower()
                filename_hints.extend(filename.split('_'))
            
            # Look for category keywords in filenames
            character_keywords = ['char', 'player', 'enemy', 'npc', 'hero', 'monster', 'boss']
            animation_keywords = ['walk', 'run', 'idle', 'attack', 'jump', 'death', 'move']
            object_keywords = ['item', 'weapon', 'tool', 'pickup', 'treasure', 'coin']
            effect_keywords = ['effect', 'explosion', 'magic', 'fire', 'spark', 'ui']
            environment_keywords = ['tile', 'ground', 'wall', 'background', 'terrain']
            
            keyword_scores = {
                'character': sum(1 for hint in filename_hints for kw in character_keywords if kw in hint),
                'animation': sum(1 for hint in filename_hints for kw in animation_keywords if kw in hint),
                'object': sum(1 for hint in filename_hints for kw in object_keywords if kw in hint),
                'effect': sum(1 for hint in filename_hints for kw in effect_keywords if kw in hint),
                'environment': sum(1 for hint in filename_hints for kw in environment_keywords if kw in hint)
            }
            
            # Find highest scoring category
            if max(keyword_scores.values()) > 0:
                category = max(keyword_scores, key=keyword_scores.get)
                confidence = min(0.9, 0.5 + keyword_scores[category] * 0.2)
            
            # Feature-based refinement
            if len(features) >= 5:  # Ensure we have enough features
                
                # High edge density might indicate detailed sprites (characters)
                edge_density_idx = 48  # Approximate index for edge density
                if edge_density_idx < len(features) and features[edge_density_idx] > 0.3:
                    if category == "object":
                        category = "character"
                        confidence = max(confidence, 0.6)
                
                # Shape features analysis
                shape_start_idx = 49  # Approximate start of shape features
                if shape_start_idx + 4 < len(features):
                    aspect_ratio = features[shape_start_idx + 1]
                    solidity = features[shape_start_idx + 2]
                    
                    # Tall, solid shapes might be characters
                    if aspect_ratio > 1.5 and solidity > 0.7:
                        if category in ["object", "unknown"]:
                            category = "character"
                            confidence = max(confidence, 0.6)
                    
                    # Wide, less solid shapes might be environment
                    elif aspect_ratio < 0.8 and solidity < 0.5:
                        if category in ["object", "unknown"]:
                            category = "environment"
                            confidence = max(confidence, 0.6)
            
            # Determine subcategory
            if category == "character":
                subcategory = "npc" if any("npc" in hint for hint in filename_hints) else "player"
            elif category == "animation":
                for anim_type in animation_keywords:
                    if any(anim_type in hint for hint in filename_hints):
                        subcategory = anim_type
                        break
                else:
                    subcategory = "idle"
            elif category == "object":
                for obj_type in object_keywords:
                    if any(obj_type in hint for hint in filename_hints):
                        subcategory = obj_type
                        break
                else:
                    subcategory = "item"
            elif category == "effect":
                subcategory = "particle"
            elif category == "environment":
                subcategory = "tile"
            
            description = f"{category.title()} - {subcategory}"
            
        except Exception as e:
            logger.warning(f"Error in heuristic classification: {e}")
        
        return {
            "category": category,
            "subcategory": subcategory,
            "confidence": confidence,
            "description": description
        }
    
    def _summarize_classifications(self, cluster_classifications: Dict) -> Dict[str, Any]:
        """Summarize classification results"""
        
        category_counts = defaultdict(int)
        subcategory_counts = defaultdict(int)
        total_frames = 0
        total_confidence = 0
        
        for cluster_id, classification in cluster_classifications.items():
            if cluster_id != "-1":  # Skip noise
                category_counts[classification["category"]] += classification["frame_count"]
                subcategory_counts[classification["subcategory"]] += classification["frame_count"]
                total_frames += classification["frame_count"]
                total_confidence += classification["confidence"] * classification["frame_count"]
        
        avg_confidence = total_confidence / total_frames if total_frames > 0 else 0
        
        return {
            "total_classified_frames": total_frames,
            "average_confidence": avg_confidence,
            "category_distribution": dict(category_counts),
            "subcategory_distribution": dict(subcategory_counts),
            "dominant_category": max(category_counts, key=category_counts.get) if category_counts else "unknown"
        }
    
    def _get_category_distribution(self, classifications: Dict) -> Dict[str, float]:
        """Get distribution of categories as percentages"""
        
        summary = classifications.get("classification_summary", {})
        category_dist = summary.get("category_distribution", {})
        total = summary.get("total_classified_frames", 1)
        
        # Convert to percentages
        return {
            category: (count / total) * 100 
            for category, count in category_dist.items()
        }
    
    def _generate_training_recommendations(self, classifications: Dict, metadata: Dict = None) -> Dict[str, Any]:
        """Generate recommendations for training based on classification results"""
        
        summary = classifications.get("classification_summary", {})
        category_dist = summary.get("category_distribution", {})
        total_frames = summary.get("total_classified_frames", 0)
        avg_confidence = summary.get("average_confidence", 0)
        
        recommendations = {
            "data_quality": "Unknown",
            "training_strategy": [],
            "suggested_prompts": [],
            "parameter_adjustments": {},
            "warnings": []
        }
        
        # Data quality assessment
        if avg_confidence > 0.7:
            recommendations["data_quality"] = "High"
        elif avg_confidence > 0.5:
            recommendations["data_quality"] = "Medium"
        else:
            recommendations["data_quality"] = "Low"
            recommendations["warnings"].append("Low classification confidence - consider manual review")
        
        # Training strategy based on dominant categories
        dominant_category = max(category_dist, key=category_dist.get) if category_dist else "mixed"
        
        if dominant_category == "character":
            recommendations["training_strategy"].extend([
                "Use character-focused training",
                "Enable pose conditioning with ControlNet",
                "Consider higher learning rate for detailed features"
            ])
            recommendations["suggested_prompts"] = [
                "pixel art character", "game sprite character", "retro game hero"
            ]
            
        elif dominant_category == "environment":
            recommendations["training_strategy"].extend([
                "Focus on tileable patterns",
                "Use lower learning rate for consistency",
                "Enable texture preservation"
            ])
            recommendations["suggested_prompts"] = [
                "pixel art tile", "game background", "retro game terrain"
            ]
            
        elif dominant_category == "object":
            recommendations["training_strategy"].extend([
                "Balanced object training",
                "Medium learning rate",
                "Focus on shape preservation"
            ])
            recommendations["suggested_prompts"] = [
                "pixel art item", "game object", "retro game pickup"
            ]
            
        else:  # Mixed content
            recommendations["training_strategy"].extend([
                "Multi-class conditioning",
                "Use curriculum learning",
                "Balanced sampling across categories"
            ])
        
        # Parameter adjustments
        if total_frames < 100:
            recommendations["parameter_adjustments"]["learning_rate"] = "lower"
            recommendations["parameter_adjustments"]["batch_size"] = "smaller"
            recommendations["warnings"].append("Small dataset - consider data augmentation")
        
        if len(category_dist) > 5:
            recommendations["parameter_adjustments"]["class_conditioning"] = True
            recommendations["training_strategy"].append("Use class-conditional training")
        
        # Era-specific recommendations
        if metadata and metadata.get("era"):
            era = metadata["era"]
            if era in ["nes", "atari_2600"]:
                recommendations["parameter_adjustments"]["color_preservation"] = "high"
                recommendations["suggested_prompts"].append(f"{era} style pixel art")
        
        return recommendations
    
    def _load_caches(self):
        """Load cached feature extractions and classifications"""
        
        try:
            # Load feature cache
            feature_cache_path = self.cache_dir / "features.pkl"
            if feature_cache_path.exists():
                with open(feature_cache_path, 'rb') as f:
                    self.feature_cache = pickle.load(f)
                logger.info(f"Loaded {len(self.feature_cache)} cached features")
            
            # Load classification cache
            class_cache_path = self.cache_dir / "classifications.json"
            if class_cache_path.exists():
                with open(class_cache_path, 'r') as f:
                    self.classification_cache = json.load(f)
                logger.info(f"Loaded {len(self.classification_cache)} cached classifications")
                
        except Exception as e:
            logger.warning(f"Could not load caches: {e}")
    
    def _save_caches(self):
        """Save caches to disk"""
        
        try:
            # Save feature cache
            feature_cache_path = self.cache_dir / "features.pkl"
            with open(feature_cache_path, 'wb') as f:
                pickle.dump(self.feature_cache, f)
            
            # Save classification cache
            class_cache_path = self.cache_dir / "classifications.json"
            with open(class_cache_path, 'w') as f:
                json.dump(self.classification_cache, f, indent=2)
                
        except Exception as e:
            logger.warning(f"Could not save caches: {e}")
    
    def _save_classification_result(self, result: Dict):
        """Save classification result"""
        
        timestamp = int(time.time())
        result_path = self.cache_dir / f"classification_{timestamp}.json"
        
        try:
            with open(result_path, 'w') as f:
                json.dump(result, f, indent=2)
        except Exception as e:
            logger.warning(f"Could not save classification result: {e}")
    
    def get_cluster_representatives(self, classification_result: Dict, max_per_cluster: int = 3) -> Dict[str, List[str]]:
        """Get representative frames for each cluster"""
        
        representatives = {}
        cluster_classifications = classification_result.get("classifications", {}).get("cluster_classifications", {})
        
        for cluster_id, cluster_info in cluster_classifications.items():
            sample_frames = cluster_info.get("sample_frames", [])
            representatives[cluster_id] = sample_frames[:max_per_cluster]
        
        return representatives

# Usage example
if __name__ == "__main__":
    import time
    
    engine = AutoClassificationEngine()
    
    # Test with sample frames
    test_frames = ["test_data/frame1.png", "test_data/frame2.png"]
    
    start_time = time.time()
    result = engine.classify_dataset(test_frames)
    print(f"Classification completed in {time.time() - start_time:.2f} seconds")
    print(json.dumps(result, indent=2))