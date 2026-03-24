"""
Object Detector Module for Veritaxis Chain Mesh
Computer Vision System for Multimodal LLM Applications

Provides comprehensive object detection capabilities using classical computer vision
techniques and cascade classifiers for visual understanding and analysis.
"""

import json
from typing import Dict, List, Any, Optional, Tuple, Union
from ..base_module import BaseModule

try:
    import cv2
    import numpy as np
    from PIL import Image
    import os
except ImportError:
    cv2 = None
    np = None
    Image = None
    os = None


class ObjectDetectorModule(BaseModule):
    """
    Object detection module using classical computer vision techniques.
    
    Capabilities:
    - Haar cascade object detection (faces, eyes, cars, etc.)
    - HOG (Histogram of Oriented Gradients) pedestrian detection
    - Template matching for specific objects
    - Contour-based object detection
    - Shape analysis and classification
    - Multi-scale object detection
    """
    
    def __init__(self):
        super().__init__()
        self.name = "ObjectDetectorModule"
        self.version = "1.0.0"
        self.description = "Classical object detection for visual analysis"
        self.detection_history = []
        
        # Common cascade classifiers
        self.cascade_files = {
            'face': 'haarcascade_frontalface_default.xml',
            'eye': 'haarcascade_eye.xml',
            'smile': 'haarcascade_smile.xml',
            'fullbody': 'haarcascade_fullbody.xml',
            'upperbody': 'haarcascade_upperbody.xml',
            'car': 'haarcascade_car.xml'
        }
        
        self.loaded_cascades = {}
        self.hog_detector = None
        
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute object detection operations.
        
        Args:
            image_data (np.ndarray): Input image array
            detection_type (str): Type of detection ('cascade', 'hog', 'template', 'contour')
            object_type (str): Specific object to detect (for cascade detection)
            template_image (np.ndarray): Template for template matching
            scale_factor (float): Scale factor for cascade detection
            min_neighbors (int): Minimum neighbors for cascade detection
            min_size (tuple): Minimum object size
            max_size (tuple): Maximum object size
            threshold (float): Detection threshold
            
        Returns:
            Dict containing detected objects and analysis results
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
                    'error': 'OpenCV not available for object detection',
                    'module': self.name
                }
            
            detection_type = kwargs.get('detection_type', 'cascade')
            object_type = kwargs.get('object_type', 'face')
            scale_factor = kwargs.get('scale_factor', 1.1)
            min_neighbors = kwargs.get('min_neighbors', 3)
            min_size = kwargs.get('min_size', (30, 30))
            max_size = kwargs.get('max_size', ())
            threshold = kwargs.get('threshold', 0.8)
            
            # Convert to grayscale if needed for most detectors
            if len(image_data.shape) == 3:
                gray_image = cv2.cvtColor(image_data, cv2.COLOR_RGB2GRAY)
            else:
                gray_image = image_data.copy()
            
            # Ensure proper data type
            if gray_image.dtype == np.float32:
                gray_image = (gray_image * 255).astype(np.uint8)
            
            # Perform detection based on type
            if detection_type == 'cascade':
                detections, detection_info = self._detect_cascade_objects(
                    gray_image, object_type, scale_factor, min_neighbors, min_size, max_size)
            elif detection_type == 'hog':
                detections, detection_info = self._detect_hog_pedestrians(
                    gray_image, threshold)
            elif detection_type == 'template':
                template_image = kwargs.get('template_image')
                detections, detection_info = self._detect_template_objects(
                    gray_image, template_image, threshold)
            elif detection_type == 'contour':
                detections, detection_info = self._detect_contour_objects(
                    gray_image, kwargs)
            else:
                return {
                    'success': False,
                    'error': f'Unsupported detection type: {detection_type}',
                    'supported_types': ['cascade', 'hog', 'template', 'contour'],
                    'module': self.name
                }
            
            # Analyze detections
            detection_analysis = self._analyze_detections(detections, image_data.shape)
            
            # Store detection history
            detection_record = {
                'detection_type': detection_type,
                'object_type': object_type,
                'num_detections': len(detections),
                'image_shape': image_data.shape,
                'detection_info': detection_info,
                'analysis': detection_analysis
            }
            self.detection_history.append(detection_record)
            
            return {
                'success': True,
                'module': self.name,
                'detection_type': detection_type,
                'object_type': object_type,
                'num_detections': len(detections),
                'detections': self._format_detections(detections),
                'detection_analysis': detection_analysis,
                'detection_info': detection_info,
                'llm_integration': self._get_llm_integration_info(detections, detection_type),
                'visualization_data': self._prepare_visualization_data(detections, image_data.shape)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Object detection failed: {str(e)}',
                'module': self.name
            }
    
    def _detect_cascade_objects(self, image, object_type, scale_factor, min_neighbors, min_size, max_size):
        """Detect objects using Haar cascade classifiers."""
        try:
            # Load cascade if not already loaded
            if object_type not in self.loaded_cascades:
                cascade_file = self.cascade_files.get(object_type)
                if not cascade_file:
                    return [], {'method': 'Haar Cascade', 'error': f'No cascade file for {object_type}'}
                
                # Try to find cascade file in OpenCV data
                cascade_path = cv2.data.haarcascades + cascade_file
                if not os.path.exists(cascade_path):
                    return [], {'method': 'Haar Cascade', 'error': f'Cascade file not found: {cascade_file}'}
                
                self.loaded_cascades[object_type] = cv2.CascadeClassifier(cascade_path)
            
            cascade = self.loaded_cascades[object_type]
            if cascade.empty():
                return [], {'method': 'Haar Cascade', 'error': f'Failed to load cascade for {object_type}'}
            
            # Detect objects
            detections = cascade.detectMultiScale(
                image,
                scaleFactor=scale_factor,
                minNeighbors=min_neighbors,
                minSize=min_size,
                maxSize=max_size
            )
            
            # Convert to list of rectangles
            detection_list = []
            for (x, y, w, h) in detections:
                detection_list.append({
                    'bbox': [int(x), int(y), int(w), int(h)],
                    'confidence': 1.0,  # Cascade doesn't provide confidence scores
                    'type': object_type
                })
            
            detection_info = {
                'method': 'Haar Cascade',
                'object_type': object_type,
                'scale_factor': scale_factor,
                'min_neighbors': min_neighbors,
                'min_size': min_size,
                'cascade_file': self.cascade_files.get(object_type, 'unknown')
            }
            
            return detection_list, detection_info
            
        except Exception as e:
            return [], {'method': 'Haar Cascade', 'error': str(e)}
    
    def _detect_hog_pedestrians(self, image, threshold):
        """Detect pedestrians using HOG descriptor."""
        try:
            # Initialize HOG detector if not already done
            if self.hog_detector is None:
                self.hog_detector = cv2.HOGDescriptor()
                self.hog_detector.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
            
            # Detect pedestrians
            (rects, weights) = self.hog_detector.detectMultiScale(
                image,
                winStride=(4, 4),
                padding=(8, 8),
                scale=1.05,
                hitThreshold=threshold
            )
            
            # Convert to detection format
            detection_list = []
            for i, (x, y, w, h) in enumerate(rects):
                confidence = weights[i][0] if i < len(weights) else 1.0
                detection_list.append({
                    'bbox': [int(x), int(y), int(w), int(h)],
                    'confidence': float(confidence),
                    'type': 'pedestrian'
                })
            
            detection_info = {
                'method': 'HOG Pedestrian Detector',
                'win_stride': '(4, 4)',
                'padding': '(8, 8)',
                'scale': 1.05,
                'hit_threshold': threshold
            }
            
            return detection_list, detection_info
            
        except Exception as e:
            return [], {'method': 'HOG Pedestrian Detector', 'error': str(e)}
    
    def _detect_template_objects(self, image, template, threshold):
        """Detect objects using template matching."""
        try:
            if template is None:
                return [], {'method': 'Template Matching', 'error': 'No template provided'}
            
            # Ensure template is grayscale
            if len(template.shape) == 3:
                template = cv2.cvtColor(template, cv2.COLOR_RGB2GRAY)
            
            if template.dtype == np.float32:
                template = (template * 255).astype(np.uint8)
            
            # Perform template matching
            result = cv2.matchTemplate(image, template, cv2.TM_CCOEFF_NORMED)
            
            # Find matches above threshold
            locations = np.where(result >= threshold)
            
            # Get template dimensions
            h, w = template.shape
            
            # Create detections
            detection_list = []
            for pt in zip(*locations[::-1]):  # Switch x and y
                detection_list.append({
                    'bbox': [int(pt[0]), int(pt[1]), int(w), int(h)],
                    'confidence': float(result[pt[1], pt[0]]),
                    'type': 'template_match'
                })
            
            # Apply non-maximum suppression to reduce duplicate detections
            if detection_list:
                detection_list = self._apply_nms(detection_list, 0.3)
            
            detection_info = {
                'method': 'Template Matching',
                'template_size': f'{w}x{h}',
                'matching_method': 'TM_CCOEFF_NORMED',
                'threshold': threshold,
                'raw_matches': len(locations[0]),
                'after_nms': len(detection_list)
            }
            
            return detection_list, detection_info
            
        except Exception as e:
            return [], {'method': 'Template Matching', 'error': str(e)}
    
    def _detect_contour_objects(self, image, params):
        """Detect objects based on contour analysis."""
        try:
            # Parameters for contour detection
            blur_kernel = params.get('blur_kernel', 5)
            canny_low = params.get('canny_low', 50)
            canny_high = params.get('canny_high', 150)
            min_area = params.get('min_area', 100)
            max_area = params.get('max_area', 10000)
            min_aspect_ratio = params.get('min_aspect_ratio', 0.2)
            max_aspect_ratio = params.get('max_aspect_ratio', 5.0)
            
            # Preprocessing
            blurred = cv2.GaussianBlur(image, (blur_kernel, blur_kernel), 0)
            edges = cv2.Canny(blurred, canny_low, canny_high)
            
            # Find contours
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Analyze contours and create detections
            detection_list = []
            for i, contour in enumerate(contours):
                area = cv2.contourArea(contour)
                
                # Filter by area
                if area < min_area or area > max_area:
                    continue
                
                # Get bounding rectangle
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = w / h if h > 0 else 0
                
                # Filter by aspect ratio
                if aspect_ratio < min_aspect_ratio or aspect_ratio > max_aspect_ratio:
                    continue
                
                # Calculate additional features
                perimeter = cv2.arcLength(contour, True)
                circularity = 4 * np.pi * area / (perimeter * perimeter) if perimeter > 0 else 0
                
                # Create detection
                detection_list.append({
                    'bbox': [int(x), int(y), int(w), int(h)],
                    'confidence': min(1.0, area / max_area),  # Confidence based on relative area
                    'type': 'contour_object',
                    'properties': {
                        'area': float(area),
                        'perimeter': float(perimeter),
                        'aspect_ratio': float(aspect_ratio),
                        'circularity': float(circularity)
                    }
                })
            
            detection_info = {
                'method': 'Contour Analysis',
                'preprocessing': f'Gaussian blur (kernel={blur_kernel}), Canny edges ({canny_low}, {canny_high})',
                'filters': {
                    'area_range': f'[{min_area}, {max_area}]',
                    'aspect_ratio_range': f'[{min_aspect_ratio}, {max_aspect_ratio}]'
                },
                'total_contours': len(contours),
                'filtered_objects': len(detection_list)
            }
            
            return detection_list, detection_info
            
        except Exception as e:
            return [], {'method': 'Contour Analysis', 'error': str(e)}
    
    def _apply_nms(self, detections, overlap_threshold):
        """Apply Non-Maximum Suppression to reduce duplicate detections."""
        if not detections:
            return detections
        
        # Extract bounding boxes and confidence scores
        boxes = []
        scores = []
        
        for det in detections:
            x, y, w, h = det['bbox']
            boxes.append([x, y, x + w, y + h])
            scores.append(det['confidence'])
        
        boxes = np.array(boxes, dtype=np.float32)
        scores = np.array(scores, dtype=np.float32)
        
        # Apply OpenCV's NMSBoxes
        indices = cv2.dnn.NMSBoxes(boxes.tolist(), scores.tolist(), 0.0, overlap_threshold)
        
        # Return filtered detections
        if len(indices) > 0:
            indices = indices.flatten()
            return [detections[i] for i in indices]
        else:
            return []
    
    def _analyze_detections(self, detections, image_shape):
        """Analyze the spatial distribution and characteristics of detections."""
        if not detections:
            return {
                'num_detections': 0,
                'distribution': 'no_detections',
                'coverage': 0.0,
                'confidence_stats': {}
            }
        
        height, width = image_shape[:2]
        total_area = width * height
        
        # Calculate coverage and distribution
        total_detection_area = 0
        confidences = []
        sizes = []
        centers = []
        
        for det in detections:
            x, y, w, h = det['bbox']
            total_detection_area += w * h
            confidences.append(det['confidence'])
            sizes.append(w * h)
            centers.append([x + w/2, y + h/2])
        
        coverage = total_detection_area / total_area
        
        # Confidence statistics
        confidence_stats = {
            'mean': float(np.mean(confidences)),
            'std': float(np.std(confidences)),
            'min': float(np.min(confidences)),
            'max': float(np.max(confidences))
        }
        
        # Size statistics
        size_stats = {
            'mean_area': float(np.mean(sizes)),
            'std_area': float(np.std(sizes)),
            'min_area': float(np.min(sizes)),
            'max_area': float(np.max(sizes))
        }
        
        # Spatial distribution
        centers = np.array(centers)
        spatial_stats = {
            'center_of_mass': [float(np.mean(centers[:, 0])), float(np.mean(centers[:, 1]))],
            'spread_x': float(np.std(centers[:, 0])),
            'spread_y': float(np.std(centers[:, 1]))
        }
        
        return {
            'num_detections': len(detections),
            'coverage_ratio': float(coverage),
            'confidence_stats': confidence_stats,
            'size_stats': size_stats,
            'spatial_distribution': spatial_stats,
            'detection_quality': self._assess_detection_quality(detections, confidence_stats)
        }
    
    def _assess_detection_quality(self, detections, confidence_stats):
        """Assess the overall quality of detections."""
        if not detections:
            return 'no_detections'
        
        avg_confidence = confidence_stats['mean']
        confidence_consistency = 1 - confidence_stats['std']  # Lower std means more consistent
        
        if avg_confidence > 0.8 and confidence_consistency > 0.8:
            return 'excellent'
        elif avg_confidence > 0.6 and confidence_consistency > 0.6:
            return 'good'
        elif avg_confidence > 0.4 or confidence_consistency > 0.4:
            return 'fair'
        else:
            return 'poor'
    
    def _format_detections(self, detections):
        """Format detections for JSON serialization."""
        formatted_detections = []
        for i, det in enumerate(detections):
            formatted_det = {
                'id': i,
                'bbox': det['bbox'],
                'confidence': float(det['confidence']),
                'type': det['type']
            }
            
            # Add additional properties if they exist
            if 'properties' in det:
                formatted_det['properties'] = det['properties']
            
            formatted_detections.append(formatted_det)
        
        return formatted_detections
    
    def _get_llm_integration_info(self, detections, detection_type):
        """Get LLM integration information for detected objects."""
        detection_count = len(detections)
        object_types = list(set([det['type'] for det in detections]))
        
        return {
            'ready_for_llm': True,
            'detection_count': detection_count,
            'object_types': object_types,
            'detection_method': detection_type,
            'recommended_use_cases': [
                'Object-aware image captioning',
                'Visual question answering about specific objects',
                'Spatial reasoning with detected objects',
                'Multi-object scene understanding',
                'Attention-guided visual processing'
            ],
            'integration_notes': [
                f'Detected {detection_count} objects using {detection_type} method',
                'Bounding box coordinates available for spatial reasoning',
                'Object types can inform vocabulary selection',
                'Confidence scores available for uncertainty modeling'
            ]
        }
    
    def _prepare_visualization_data(self, detections, image_shape):
        """Prepare data for detection visualization."""
        return {
            'bounding_boxes': [det['bbox'] for det in detections],
            'confidences': [det['confidence'] for det in detections],
            'object_types': [det['type'] for det in detections],
            'image_dimensions': image_shape[:2],
            'visualization_recommendations': [
                'Draw rectangles for bounding boxes',
                'Label with object type and confidence',
                'Use different colors for different object types',
                'Display confidence as text or color intensity'
            ]
        }
    
    def multi_scale_detection(self, image_data, **kwargs):
        """
        Perform object detection at multiple scales.
        
        Args:
            image_data: Input image
            scales: List of scale factors
            **kwargs: Detection parameters
            
        Returns:
            Dict with multi-scale detection results
        """
        try:
            scales = kwargs.get('scales', [0.5, 0.75, 1.0, 1.25, 1.5])
            detection_type = kwargs.get('detection_type', 'cascade')
            
            all_detections = []
            scale_results = []
            
            original_shape = image_data.shape
            
            for scale in scales:
                # Resize image
                new_width = int(original_shape[1] * scale)
                new_height = int(original_shape[0] * scale)
                
                if new_width > 0 and new_height > 0:
                    scaled_image = cv2.resize(image_data, (new_width, new_height))
                    
                    # Perform detection on scaled image
                    result = self.execute(image_data=scaled_image, **kwargs)
                    
                    if result['success']:
                        # Scale detection coordinates back to original image size
                        scaled_detections = []
                        for det in result['detections']:
                            scaled_bbox = [
                                int(det['bbox'][0] / scale),
                                int(det['bbox'][1] / scale),
                                int(det['bbox'][2] / scale),
                                int(det['bbox'][3] / scale)
                            ]
                            
                            scaled_det = det.copy()
                            scaled_det['bbox'] = scaled_bbox
                            scaled_det['scale'] = scale
                            scaled_detections.append(scaled_det)
                        
                        all_detections.extend(scaled_detections)
                        
                        scale_results.append({
                            'scale': scale,
                            'num_detections': len(scaled_detections),
                            'image_size': f'{new_width}x{new_height}'
                        })
            
            # Apply non-maximum suppression across all scales
            if all_detections:
                all_detections = self._apply_nms(all_detections, 0.3)
            
            return {
                'success': True,
                'module': self.name,
                'detection_type': detection_type,
                'scales_tested': scales,
                'total_detections': len(all_detections),
                'detections': self._format_detections(all_detections),
                'scale_results': scale_results,
                'multi_scale_analysis': self._analyze_multi_scale_results(scale_results)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Multi-scale detection failed: {str(e)}',
                'module': self.name
            }
    
    def _analyze_multi_scale_results(self, scale_results):
        """Analyze results across multiple scales."""
        if not scale_results:
            return {'analysis': 'no_results'}
        
        scales = [r['scale'] for r in scale_results]
        detection_counts = [r['num_detections'] for r in scale_results]
        
        best_scale_idx = np.argmax(detection_counts)
        best_scale = scales[best_scale_idx]
        best_count = detection_counts[best_scale_idx]
        
        return {
            'best_scale': best_scale,
            'best_scale_detections': best_count,
            'total_scales_tested': len(scales),
            'average_detections_per_scale': float(np.mean(detection_counts)),
            'scale_effectiveness': {
                'most_effective': best_scale,
                'least_effective': scales[np.argmin(detection_counts)],
                'effectiveness_variance': float(np.var(detection_counts))
            }
        }