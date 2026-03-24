"""
Feature Detector Module for Veritaxis Chain Mesh
Computer Vision System for Multimodal LLM Applications

Provides comprehensive feature detection capabilities including corner detection,
blob detection, and keypoint extraction for visual understanding and analysis.
"""

import json
from typing import Dict, List, Any, Optional, Tuple, Union
from ..base_module import BaseModule

try:
    import cv2
    import numpy as np
    from PIL import Image
except ImportError:
    cv2 = None
    np = None
    Image = None


class FeatureDetectorModule(BaseModule):
    """
    Feature detection module for visual feature extraction in Veritaxis chain mesh.
    
    Capabilities:
    - Corner detection (Harris, Shi-Tomasi, FAST)
    - Blob detection (LoG, DoG, DoH)
    - Keypoint detection (ORB, SIFT, SURF)
    - Feature matching and comparison
    - Feature descriptors and local patterns
    - Visual vocabulary for bag-of-features
    """
    
    def __init__(self):
        super().__init__()
        self.name = "FeatureDetectorModule"
        self.version = "1.0.0"
        self.description = "Feature detection and keypoint extraction for visual analysis"
        self.feature_history = []
        self.supported_detectors = ['harris', 'shi-tomasi', 'fast', 'orb', 'sift', 'surf', 'blob']
        
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute feature detection operations.
        
        Args:
            image_data (np.ndarray): Input image array
            detector_type (str): Type of feature detector to use
            max_features (int): Maximum number of features to detect
            quality_threshold (float): Quality threshold for feature detection
            min_distance (float): Minimum distance between features
            detection_params (dict): Additional detector-specific parameters
            return_descriptors (bool): Whether to return feature descriptors
            
        Returns:
            Dict containing detected features and analysis results
        """
        try:
            image_data = kwargs.get('image_data')
            if image_data is None:
                return {
                    'success': False,
                    'error': 'No image data provided',
                    'module': self.name
                }
            
            if cv2 is None:
                return {
                    'success': False,
                    'error': 'OpenCV not available for feature detection',
                    'module': self.name
                }
            
            detector_type = kwargs.get('detector_type', 'orb')
            max_features = kwargs.get('max_features', 1000)
            quality_threshold = kwargs.get('quality_threshold', 0.01)
            min_distance = kwargs.get('min_distance', 10)
            detection_params = kwargs.get('detection_params', {})
            return_descriptors = kwargs.get('return_descriptors', True)
            
            # Convert to grayscale if needed
            if len(image_data.shape) == 3:
                gray_image = cv2.cvtColor(image_data, cv2.COLOR_RGB2GRAY)
            else:
                gray_image = image_data.copy()
            
            # Ensure proper data type
            if gray_image.dtype == np.float32:
                gray_image = (gray_image * 255).astype(np.uint8)
            
            # Detect features based on type
            if detector_type == 'harris':
                features, descriptors, detection_info = self._detect_harris_corners(
                    gray_image, max_features, quality_threshold, min_distance, detection_params)
            elif detector_type == 'shi-tomasi':
                features, descriptors, detection_info = self._detect_shi_tomasi_corners(
                    gray_image, max_features, quality_threshold, min_distance, detection_params)
            elif detector_type == 'fast':
                features, descriptors, detection_info = self._detect_fast_features(
                    gray_image, max_features, detection_params)
            elif detector_type == 'orb':
                features, descriptors, detection_info = self._detect_orb_features(
                    gray_image, max_features, detection_params)
            elif detector_type == 'sift':
                features, descriptors, detection_info = self._detect_sift_features(
                    gray_image, max_features, detection_params)
            elif detector_type == 'surf':
                features, descriptors, detection_info = self._detect_surf_features(
                    gray_image, max_features, detection_params)
            elif detector_type == 'blob':
                features, descriptors, detection_info = self._detect_blob_features(
                    gray_image, detection_params)
            else:
                return {
                    'success': False,
                    'error': f'Unsupported detector type: {detector_type}',
                    'supported_types': self.supported_detectors,
                    'module': self.name
                }
            
            # Analyze feature distribution
            feature_analysis = self._analyze_feature_distribution(features, image_data.shape)
            
            # Store detection history
            detection_record = {
                'detector_type': detector_type,
                'num_features': len(features),
                'image_shape': image_data.shape,
                'detection_info': detection_info,
                'feature_analysis': feature_analysis
            }
            self.feature_history.append(detection_record)
            
            # Prepare output
            result = {
                'success': True,
                'module': self.name,
                'detector_type': detector_type,
                'num_features_detected': len(features),
                'features': self._format_features(features),
                'feature_analysis': feature_analysis,
                'detection_info': detection_info,
                'llm_integration': self._get_llm_integration_info(features, descriptors),
                'visualization_data': self._prepare_visualization_data(features, image_data.shape)
            }
            
            if return_descriptors and descriptors is not None:
                result['descriptors'] = {
                    'shape': descriptors.shape if descriptors is not None else None,
                    'dtype': str(descriptors.dtype) if descriptors is not None else None,
                    'data': descriptors.tolist() if descriptors is not None and descriptors.size < 10000 else 'too_large_for_json'
                }
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Feature detection failed: {str(e)}',
                'module': self.name
            }
    
    def _detect_harris_corners(self, image, max_features, quality_threshold, min_distance, params):
        """Detect Harris corners."""
        try:
            # Harris corner detection parameters
            block_size = params.get('block_size', 2)
            ksize = params.get('ksize', 3)
            k = params.get('k', 0.04)
            
            # Detect corners
            dst = cv2.cornerHarris(image, block_size, ksize, k)
            
            # Threshold and find peaks
            dst = cv2.dilate(dst, None)
            corners = np.where(dst > quality_threshold * dst.max())
            
            # Convert to keypoints
            features = []
            for i in range(len(corners[0])):
                if len(features) >= max_features:
                    break
                y, x = corners[0][i], corners[1][i]
                features.append(cv2.KeyPoint(float(x), float(y), 1.0))
            
            # Apply minimum distance constraint
            if min_distance > 0:
                features = self._apply_min_distance(features, min_distance)
            
            detection_info = {
                'method': 'Harris Corners',
                'block_size': block_size,
                'ksize': ksize,
                'k_parameter': k,
                'quality_threshold': quality_threshold
            }
            
            return features, None, detection_info
            
        except Exception as e:
            return [], None, {'method': 'Harris Corners', 'error': str(e)}
    
    def _detect_shi_tomasi_corners(self, image, max_features, quality_threshold, min_distance, params):
        """Detect Shi-Tomasi (Good Features to Track) corners."""
        try:
            corners = cv2.goodFeaturesToTrack(
                image,
                maxCorners=max_features,
                qualityLevel=quality_threshold,
                minDistance=min_distance,
                useHarrisDetector=False
            )
            
            features = []
            if corners is not None:
                for corner in corners:
                    x, y = corner.ravel()
                    features.append(cv2.KeyPoint(float(x), float(y), 1.0))
            
            detection_info = {
                'method': 'Shi-Tomasi Corners',
                'quality_level': quality_threshold,
                'min_distance': min_distance,
                'use_harris': False
            }
            
            return features, None, detection_info
            
        except Exception as e:
            return [], None, {'method': 'Shi-Tomasi Corners', 'error': str(e)}
    
    def _detect_fast_features(self, image, max_features, params):
        """Detect FAST features."""
        try:
            threshold = params.get('threshold', 10)
            nonmax_suppression = params.get('nonmax_suppression', True)
            detector_type = params.get('detector_type', cv2.FAST_FEATURE_DETECTOR_TYPE_9_16)
            
            # Create FAST detector
            fast = cv2.FastFeatureDetector_create(
                threshold=threshold,
                nonmaxSuppression=nonmax_suppression,
                type=detector_type
            )
            
            # Detect keypoints
            keypoints = fast.detect(image, None)
            
            # Limit number of features
            if len(keypoints) > max_features:
                # Sort by response strength and take top features
                keypoints = sorted(keypoints, key=lambda x: x.response, reverse=True)[:max_features]
            
            detection_info = {
                'method': 'FAST',
                'threshold': threshold,
                'nonmax_suppression': nonmax_suppression,
                'detector_type': detector_type
            }
            
            return keypoints, None, detection_info
            
        except Exception as e:
            return [], None, {'method': 'FAST', 'error': str(e)}
    
    def _detect_orb_features(self, image, max_features, params):
        """Detect ORB features with descriptors."""
        try:
            nlevels = params.get('nlevels', 8)
            scale_factor = params.get('scale_factor', 1.2)
            
            # Create ORB detector
            orb = cv2.ORB_create(
                nfeatures=max_features,
                scaleFactor=scale_factor,
                nlevels=nlevels
            )
            
            # Detect keypoints and compute descriptors
            keypoints, descriptors = orb.detectAndCompute(image, None)
            
            detection_info = {
                'method': 'ORB',
                'max_features': max_features,
                'scale_factor': scale_factor,
                'nlevels': nlevels,
                'descriptor_size': 32
            }
            
            return keypoints, descriptors, detection_info
            
        except Exception as e:
            return [], None, {'method': 'ORB', 'error': str(e)}
    
    def _detect_sift_features(self, image, max_features, params):
        """Detect SIFT features with descriptors."""
        try:
            n_octave_layers = params.get('n_octave_layers', 3)
            contrast_threshold = params.get('contrast_threshold', 0.04)
            edge_threshold = params.get('edge_threshold', 10)
            sigma = params.get('sigma', 1.6)
            
            # Create SIFT detector
            sift = cv2.SIFT_create(
                nfeatures=max_features,
                nOctaveLayers=n_octave_layers,
                contrastThreshold=contrast_threshold,
                edgeThreshold=edge_threshold,
                sigma=sigma
            )
            
            # Detect keypoints and compute descriptors
            keypoints, descriptors = sift.detectAndCompute(image, None)
            
            detection_info = {
                'method': 'SIFT',
                'max_features': max_features,
                'n_octave_layers': n_octave_layers,
                'contrast_threshold': contrast_threshold,
                'edge_threshold': edge_threshold,
                'descriptor_size': 128
            }
            
            return keypoints, descriptors, detection_info
            
        except Exception as e:
            return [], None, {'method': 'SIFT', 'error': str(e)}
    
    def _detect_surf_features(self, image, max_features, params):
        """Detect SURF features with descriptors (if available)."""
        try:
            hessian_threshold = params.get('hessian_threshold', 400)
            n_octaves = params.get('n_octaves', 4)
            n_octave_layers = params.get('n_octave_layers', 3)
            
            # Try to create SURF detector (may not be available in all OpenCV builds)
            try:
                surf = cv2.xfeatures2d.SURF_create(
                    hessianThreshold=hessian_threshold,
                    nOctaves=n_octaves,
                    nOctaveLayers=n_octave_layers
                )
                
                keypoints, descriptors = surf.detectAndCompute(image, None)
                
                # Limit features
                if len(keypoints) > max_features:
                    keypoints = sorted(keypoints, key=lambda x: x.response, reverse=True)[:max_features]
                    if descriptors is not None:
                        descriptors = descriptors[:max_features]
                
                detection_info = {
                    'method': 'SURF',
                    'hessian_threshold': hessian_threshold,
                    'n_octaves': n_octaves,
                    'n_octave_layers': n_octave_layers,
                    'descriptor_size': 64
                }
                
                return keypoints, descriptors, detection_info
                
            except AttributeError:
                # SURF not available, fall back to ORB
                return self._detect_orb_features(image, max_features, {})
            
        except Exception as e:
            return [], None, {'method': 'SURF', 'error': str(e)}
    
    def _detect_blob_features(self, image, params):
        """Detect blob features using SimpleBlobDetector."""
        try:
            # Create blob detector parameters
            detector_params = cv2.SimpleBlobDetector_Params()
            
            # Filter by area
            detector_params.filterByArea = params.get('filter_by_area', True)
            detector_params.minArea = params.get('min_area', 30)
            detector_params.maxArea = params.get('max_area', 5000)
            
            # Filter by circularity
            detector_params.filterByCircularity = params.get('filter_by_circularity', True)
            detector_params.minCircularity = params.get('min_circularity', 0.1)
            
            # Filter by convexity
            detector_params.filterByConvexity = params.get('filter_by_convexity', True)
            detector_params.minConvexity = params.get('min_convexity', 0.87)
            
            # Filter by inertia
            detector_params.filterByInertia = params.get('filter_by_inertia', True)
            detector_params.minInertiaRatio = params.get('min_inertia_ratio', 0.01)
            
            # Create detector
            detector = cv2.SimpleBlobDetector_create(detector_params)
            
            # Detect blobs
            keypoints = detector.detect(image)
            
            detection_info = {
                'method': 'Blob Detector',
                'min_area': detector_params.minArea,
                'max_area': detector_params.maxArea,
                'min_circularity': detector_params.minCircularity,
                'min_convexity': detector_params.minConvexity,
                'min_inertia_ratio': detector_params.minInertiaRatio
            }
            
            return keypoints, None, detection_info
            
        except Exception as e:
            return [], None, {'method': 'Blob Detector', 'error': str(e)}
    
    def _apply_min_distance(self, features, min_distance):
        """Apply minimum distance constraint between features."""
        if not features or min_distance <= 0:
            return features
        
        filtered_features = []
        for feature in features:
            too_close = False
            for existing in filtered_features:
                dist = np.sqrt((feature.pt[0] - existing.pt[0])**2 + (feature.pt[1] - existing.pt[1])**2)
                if dist < min_distance:
                    too_close = True
                    break
            
            if not too_close:
                filtered_features.append(feature)
        
        return filtered_features
    
    def _analyze_feature_distribution(self, features, image_shape):
        """Analyze the spatial distribution of detected features."""
        if not features:
            return {
                'num_features': 0,
                'distribution': 'no_features',
                'coverage': 0.0
            }
        
        # Extract feature coordinates
        coords = np.array([[kp.pt[0], kp.pt[1]] for kp in features])
        
        # Calculate distribution metrics
        height, width = image_shape[:2]
        
        # Quadrant analysis
        center_x, center_y = width / 2, height / 2
        quadrants = {'tl': 0, 'tr': 0, 'bl': 0, 'br': 0}
        
        for x, y in coords:
            if x < center_x and y < center_y:
                quadrants['tl'] += 1
            elif x >= center_x and y < center_y:
                quadrants['tr'] += 1
            elif x < center_x and y >= center_y:
                quadrants['bl'] += 1
            else:
                quadrants['br'] += 1
        
        # Coverage estimation
        if len(coords) > 0:
            x_range = np.ptp(coords[:, 0])
            y_range = np.ptp(coords[:, 1])
            coverage = (x_range * y_range) / (width * height)
        else:
            coverage = 0.0
        
        # Density analysis
        density = len(features) / (width * height) * 1000000  # features per megapixel
        
        return {
            'num_features': len(features),
            'quadrant_distribution': quadrants,
            'coverage': float(coverage),
            'density_per_megapixel': float(density),
            'spatial_spread': {
                'x_range': float(x_range) if len(coords) > 0 else 0.0,
                'y_range': float(y_range) if len(coords) > 0 else 0.0
            },
            'distribution_quality': self._assess_distribution_quality(quadrants, coverage)
        }
    
    def _assess_distribution_quality(self, quadrants, coverage):
        """Assess the quality of feature distribution."""
        total_features = sum(quadrants.values())
        if total_features == 0:
            return 'no_features'
        
        # Check balance across quadrants
        expected_per_quadrant = total_features / 4
        variance = np.var(list(quadrants.values()))
        balance_score = 1 / (1 + variance / expected_per_quadrant) if expected_per_quadrant > 0 else 0
        
        # Combine balance and coverage
        if balance_score > 0.8 and coverage > 0.3:
            return 'excellent'
        elif balance_score > 0.6 and coverage > 0.2:
            return 'good'
        elif balance_score > 0.4 or coverage > 0.1:
            return 'fair'
        else:
            return 'poor'
    
    def _format_features(self, features):
        """Format features for JSON serialization."""
        formatted_features = []
        for i, kp in enumerate(features):
            formatted_features.append({
                'id': i,
                'x': float(kp.pt[0]),
                'y': float(kp.pt[1]),
                'size': float(kp.size),
                'angle': float(kp.angle),
                'response': float(kp.response),
                'octave': int(kp.octave),
                'class_id': int(kp.class_id)
            })
        return formatted_features
    
    def _get_llm_integration_info(self, features, descriptors):
        """Get LLM integration information for detected features."""
        feature_count = len(features)
        has_descriptors = descriptors is not None
        
        return {
            'ready_for_llm': True,
            'feature_count': feature_count,
            'has_descriptors': has_descriptors,
            'descriptor_dimensions': descriptors.shape if has_descriptors else None,
            'recommended_use_cases': [
                'Visual attention mechanisms',
                'Object recognition preprocessing',
                'Image matching and retrieval',
                'Spatial reasoning tasks',
                'Visual question answering'
            ],
            'integration_notes': [
                f'Detected {feature_count} salient visual features',
                'Features can guide attention in vision transformers',
                'Descriptors suitable for feature matching',
                'Spatial coordinates available for location-aware processing'
            ]
        }
    
    def _prepare_visualization_data(self, features, image_shape):
        """Prepare data for feature visualization."""
        return {
            'feature_coordinates': [[float(kp.pt[0]), float(kp.pt[1])] for kp in features],
            'feature_sizes': [float(kp.size) for kp in features],
            'feature_responses': [float(kp.response) for kp in features],
            'image_dimensions': image_shape[:2],
            'visualization_recommendations': [
                'Plot circles at feature coordinates',
                'Size circles based on feature size',
                'Color-code by response strength',
                'Add feature IDs for tracking'
            ]
        }
    
    def compare_features(self, features1, descriptors1, features2, descriptors2, **kwargs):
        """
        Compare features between two images.
        
        Args:
            features1, features2: Keypoint lists
            descriptors1, descriptors2: Descriptor arrays
            matching_method: 'bf' for brute force, 'flann' for FLANN
            distance_threshold: Threshold for good matches
            
        Returns:
            Dict with matching results
        """
        try:
            if descriptors1 is None or descriptors2 is None:
                return {
                    'success': False,
                    'error': 'Descriptors required for feature matching',
                    'module': self.name
                }
            
            matching_method = kwargs.get('matching_method', 'bf')
            distance_threshold = kwargs.get('distance_threshold', 0.75)
            
            if matching_method == 'bf':
                # Brute force matcher
                if descriptors1.dtype == np.uint8:
                    matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
                else:
                    matcher = cv2.BFMatcher(cv2.NORM_L2, crossCheck=True)
                
                matches = matcher.match(descriptors1, descriptors2)
                matches = sorted(matches, key=lambda x: x.distance)
                
            else:  # FLANN
                # FLANN matcher
                FLANN_INDEX_KDTREE = 1
                index_params = dict(algorithm=FLANN_INDEX_KDTREE, trees=5)
                search_params = dict(checks=50)
                
                flann = cv2.FlannBasedMatcher(index_params, search_params)
                matches = flann.knnMatch(descriptors1, descriptors2, k=2)
                
                # Apply Lowe's ratio test
                good_matches = []
                for match_pair in matches:
                    if len(match_pair) == 2:
                        m, n = match_pair
                        if m.distance < distance_threshold * n.distance:
                            good_matches.append(m)
                matches = good_matches
            
            # Calculate match statistics
            match_count = len(matches)
            total_features1 = len(features1)
            total_features2 = len(features2)
            
            match_ratio1 = match_count / total_features1 if total_features1 > 0 else 0
            match_ratio2 = match_count / total_features2 if total_features2 > 0 else 0
            
            return {
                'success': True,
                'module': self.name,
                'num_matches': match_count,
                'total_features_1': total_features1,
                'total_features_2': total_features2,
                'match_ratio_1': float(match_ratio1),
                'match_ratio_2': float(match_ratio2),
                'matching_method': matching_method,
                'match_quality': 'excellent' if match_ratio1 > 0.3 else 'good' if match_ratio1 > 0.1 else 'poor',
                'matches': [
                    {
                        'query_idx': int(m.queryIdx),
                        'train_idx': int(m.trainIdx),
                        'distance': float(m.distance)
                    } for m in matches[:100]  # Limit to first 100 matches
                ]
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Feature comparison failed: {str(e)}',
                'module': self.name
            }