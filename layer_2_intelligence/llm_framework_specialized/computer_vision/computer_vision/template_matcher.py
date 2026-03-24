"""
Template Matcher Module for Veritaxis Chain Mesh
Computer Vision System for Multimodal LLM Applications

Provides comprehensive template matching capabilities for object recognition,
pattern detection, and visual similarity assessment using various matching methods.
"""

import json
from typing import Dict, List, Any, Optional, Tuple, Union
from ..base_module import BaseModule

try:
    import cv2
    import numpy as np
    from PIL import Image
    from scipy.spatial.distance import cdist
except ImportError:
    cv2 = None
    np = None
    Image = None
    cdist = None


class TemplateMatcherModule(BaseModule):
    """
    Template matching module for pattern recognition and object detection.
    
    Capabilities:
    - Multiple template matching methods (correlation, square difference, etc.)
    - Multi-scale template matching for size-invariant detection
    - Rotation-invariant template matching
    - Template library management and batch matching
    - Similarity scoring and confidence assessment
    - Non-maximum suppression for overlapping detections
    """
    
    def __init__(self):
        super().__init__()
        self.name = "TemplateMatcherModule"
        self.version = "1.0.0"
        self.description = "Advanced template matching for pattern recognition"
        self.matching_history = []
        self.template_library = {}
        
        # Available matching methods
        self.matching_methods = {
            'correlation': cv2.TM_CCORR_NORMED,
            'correlation_coefficient': cv2.TM_CCOEFF_NORMED,
            'square_difference': cv2.TM_SQDIFF_NORMED,
            'cross_correlation': cv2.TM_CCORR,
            'coefficient': cv2.TM_CCOEFF,
            'square_diff': cv2.TM_SQDIFF
        }
        
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute template matching operations.
        
        Args:
            image_data (np.ndarray): Source image to search in
            template_data (np.ndarray): Template image to find
            method (str): Matching method to use
            threshold (float): Detection threshold
            multi_scale (bool): Whether to perform multi-scale matching
            scale_range (tuple): Scale range for multi-scale matching
            rotation_invariant (bool): Whether to perform rotation-invariant matching
            max_detections (int): Maximum number of detections to return
            template_name (str): Name for template (for library storage)
            
        Returns:
            Dict containing matching results and detected locations
        """
        try:
            image_data = kwargs.get('image_data')
            template_data = kwargs.get('template_data')
            
            if image_data is None:
                return {
                    'success': False,
                    'error': 'No source image data provided',
                    'module': self.name
                }
            
            if template_data is None:
                return {
                    'success': False,
                    'error': 'No template data provided',
                    'module': self.name
                }
            
            if cv2 is None:
                return {
                    'success': False,
                    'error': 'OpenCV not available for template matching',
                    'module': self.name
                }
            
            method = kwargs.get('method', 'correlation_coefficient')
            threshold = kwargs.get('threshold', 0.8)
            multi_scale = kwargs.get('multi_scale', False)
            scale_range = kwargs.get('scale_range', (0.5, 2.0))
            rotation_invariant = kwargs.get('rotation_invariant', False)
            max_detections = kwargs.get('max_detections', 100)
            template_name = kwargs.get('template_name', 'template')
            
            # Convert images to grayscale if needed
            if len(image_data.shape) == 3:
                image_gray = cv2.cvtColor(image_data, cv2.COLOR_RGB2GRAY)
            else:
                image_gray = image_data.copy()
            
            if len(template_data.shape) == 3:
                template_gray = cv2.cvtColor(template_data, cv2.COLOR_RGB2GRAY)
            else:
                template_gray = template_data.copy()
            
            # Ensure proper data type
            if image_gray.dtype == np.float32:
                image_gray = (image_gray * 255).astype(np.uint8)
            if template_gray.dtype == np.float32:
                template_gray = (template_gray * 255).astype(np.uint8)
            
            # Store template in library if named
            if template_name:
                self.template_library[template_name] = {
                    'template': template_gray,
                    'original_size': template_gray.shape,
                    'method_preferences': method
                }
            
            # Perform matching based on configuration
            if rotation_invariant:
                matches, matching_info = self._rotation_invariant_matching(
                    image_gray, template_gray, method, threshold, max_detections)
            elif multi_scale:
                matches, matching_info = self._multi_scale_matching(
                    image_gray, template_gray, method, threshold, scale_range, max_detections)
            else:
                matches, matching_info = self._standard_matching(
                    image_gray, template_gray, method, threshold, max_detections)
            
            # Analyze matching results
            match_analysis = self._analyze_matches(matches, image_data.shape, template_data.shape)
            
            # Store matching history
            matching_record = {
                'template_name': template_name,
                'method': method,
                'num_matches': len(matches),
                'image_shape': image_data.shape,
                'template_shape': template_data.shape,
                'matching_info': matching_info,
                'match_analysis': match_analysis
            }
            self.matching_history.append(matching_record)
            
            return {
                'success': True,
                'module': self.name,
                'template_name': template_name,
                'matching_method': method,
                'num_matches': len(matches),
                'matches': self._format_matches(matches),
                'matching_info': matching_info,
                'match_analysis': match_analysis,
                'llm_integration': self._get_llm_integration_info(matches, template_name),
                'visualization_data': self._prepare_visualization_data(matches, image_data.shape, template_data.shape)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Template matching failed: {str(e)}',
                'module': self.name
            }
    
    def _standard_matching(self, image, template, method, threshold, max_detections):
        """Perform standard template matching."""
        try:
            if method not in self.matching_methods:
                return [], {'method': method, 'error': f'Unknown matching method: {method}'}
            
            cv_method = self.matching_methods[method]
            
            # Perform template matching
            result = cv2.matchTemplate(image, template, cv_method)
            
            # Get template dimensions
            h, w = template.shape
            
            # Find matches above threshold
            if method in ['square_difference', 'square_diff']:
                # For SQDIFF methods, lower values are better matches
                locations = np.where(result <= (1.0 - threshold))
                confidences = 1.0 - result[locations]
            else:
                # For other methods, higher values are better matches
                locations = np.where(result >= threshold)
                confidences = result[locations]
            
            # Create match objects
            matches = []
            for i, (y, x) in enumerate(zip(locations[0], locations[1])):
                if len(matches) >= max_detections:
                    break
                
                matches.append({
                    'bbox': [int(x), int(y), int(w), int(h)],
                    'confidence': float(confidences[i]),
                    'center': [int(x + w/2), int(y + h/2)],
                    'scale': 1.0,
                    'rotation': 0.0
                })
            
            # Apply non-maximum suppression
            if len(matches) > 1:
                matches = self._apply_nms(matches, overlap_threshold=0.3)
            
            matching_info = {
                'method': method,
                'threshold': threshold,
                'template_size': f'{w}x{h}',
                'raw_matches': len(locations[0]),
                'after_nms': len(matches),
                'max_confidence': float(np.max(confidences)) if len(confidences) > 0 else 0.0,
                'min_confidence': float(np.min(confidences)) if len(confidences) > 0 else 0.0
            }
            
            return matches, matching_info
            
        except Exception as e:
            return [], {'method': method, 'error': str(e)}
    
    def _multi_scale_matching(self, image, template, method, threshold, scale_range, max_detections):
        """Perform multi-scale template matching."""
        try:
            min_scale, max_scale = scale_range
            scale_steps = 10
            scales = np.linspace(min_scale, max_scale, scale_steps)
            
            all_matches = []
            scale_results = []
            
            original_template_size = template.shape
            
            for scale in scales:
                # Resize template
                new_w = int(template.shape[1] * scale)
                new_h = int(template.shape[0] * scale)
                
                if new_w < 5 or new_h < 5 or new_w > image.shape[1] or new_h > image.shape[0]:
                    continue
                
                scaled_template = cv2.resize(template, (new_w, new_h))
                
                # Perform matching with scaled template
                matches, _ = self._standard_matching(image, scaled_template, method, threshold, max_detections)
                
                # Adjust matches for scale
                for match in matches:
                    match['scale'] = scale
                    match['template_size'] = [new_w, new_h]
                
                all_matches.extend(matches)
                scale_results.append({
                    'scale': float(scale),
                    'template_size': [new_w, new_h],
                    'num_matches': len(matches)
                })
            
            # Apply global non-maximum suppression
            if len(all_matches) > 1:
                all_matches = self._apply_nms(all_matches, overlap_threshold=0.3)
            
            # Limit to max detections
            if len(all_matches) > max_detections:
                all_matches = sorted(all_matches, key=lambda x: x['confidence'], reverse=True)[:max_detections]
            
            matching_info = {
                'method': 'multi_scale_' + method,
                'scale_range': scale_range,
                'scales_tested': len(scales),
                'template_size': f'{original_template_size[1]}x{original_template_size[0]}',
                'total_raw_matches': sum(r['num_matches'] for r in scale_results),
                'after_global_nms': len(all_matches),
                'scale_results': scale_results,
                'best_scale': self._find_best_scale(scale_results)
            }
            
            return all_matches, matching_info
            
        except Exception as e:
            return [], {'method': 'multi_scale_' + method, 'error': str(e)}
    
    def _rotation_invariant_matching(self, image, template, method, threshold, max_detections):
        """Perform rotation-invariant template matching."""
        try:
            rotation_angles = np.arange(0, 360, 15)  # 15-degree steps
            all_matches = []
            rotation_results = []
            
            template_center = (template.shape[1] // 2, template.shape[0] // 2)
            
            for angle in rotation_angles:
                # Rotate template
                rotation_matrix = cv2.getRotationMatrix2D(template_center, angle, 1.0)
                
                # Calculate new bounding box
                cos_angle = abs(rotation_matrix[0, 0])
                sin_angle = abs(rotation_matrix[0, 1])
                new_w = int((template.shape[0] * sin_angle) + (template.shape[1] * cos_angle))
                new_h = int((template.shape[0] * cos_angle) + (template.shape[1] * sin_angle))
                
                # Adjust rotation matrix for new center
                rotation_matrix[0, 2] += (new_w / 2) - template_center[0]
                rotation_matrix[1, 2] += (new_h / 2) - template_center[1]
                
                # Apply rotation
                rotated_template = cv2.warpAffine(template, rotation_matrix, (new_w, new_h))
                
                # Skip if rotated template is too large
                if new_w > image.shape[1] or new_h > image.shape[0]:
                    continue
                
                # Perform matching with rotated template
                matches, _ = self._standard_matching(image, rotated_template, method, threshold, max_detections)
                
                # Adjust matches for rotation
                for match in matches:
                    match['rotation'] = float(angle)
                    match['rotated_template_size'] = [new_w, new_h]
                
                all_matches.extend(matches)
                rotation_results.append({
                    'angle': float(angle),
                    'template_size': [new_w, new_h],
                    'num_matches': len(matches)
                })
            
            # Apply global non-maximum suppression
            if len(all_matches) > 1:
                all_matches = self._apply_nms(all_matches, overlap_threshold=0.4)  # Slightly higher threshold for rotation
            
            # Limit to max detections
            if len(all_matches) > max_detections:
                all_matches = sorted(all_matches, key=lambda x: x['confidence'], reverse=True)[:max_detections]
            
            matching_info = {
                'method': 'rotation_invariant_' + method,
                'angles_tested': len(rotation_angles),
                'template_size': f'{template.shape[1]}x{template.shape[0]}',
                'total_raw_matches': sum(r['num_matches'] for r in rotation_results),
                'after_global_nms': len(all_matches),
                'rotation_results': rotation_results,
                'best_angle': self._find_best_rotation(rotation_results)
            }
            
            return all_matches, matching_info
            
        except Exception as e:
            return [], {'method': 'rotation_invariant_' + method, 'error': str(e)}
    
    def _apply_nms(self, matches, overlap_threshold=0.3):
        """Apply Non-Maximum Suppression to reduce duplicate detections."""
        if not matches:
            return matches
        
        # Extract bounding boxes and confidence scores
        boxes = []
        scores = []
        
        for match in matches:
            x, y, w, h = match['bbox']
            boxes.append([x, y, x + w, y + h])
            scores.append(match['confidence'])
        
        boxes = np.array(boxes, dtype=np.float32)
        scores = np.array(scores, dtype=np.float32)
        
        # Apply OpenCV's NMSBoxes
        indices = cv2.dnn.NMSBoxes(boxes.tolist(), scores.tolist(), 0.0, overlap_threshold)
        
        # Return filtered matches
        if len(indices) > 0:
            indices = indices.flatten()
            return [matches[i] for i in indices]
        else:
            return []
    
    def _find_best_scale(self, scale_results):
        """Find the scale that produced the most matches."""
        if not scale_results:
            return None
        
        best_result = max(scale_results, key=lambda x: x['num_matches'])
        return best_result['scale']
    
    def _find_best_rotation(self, rotation_results):
        """Find the rotation angle that produced the most matches."""
        if not rotation_results:
            return None
        
        best_result = max(rotation_results, key=lambda x: x['num_matches'])
        return best_result['angle']
    
    def _analyze_matches(self, matches, image_shape, template_shape):
        """Analyze the distribution and characteristics of matches."""
        if not matches:
            return {
                'num_matches': 0,
                'distribution': 'no_matches',
                'coverage': 0.0,
                'confidence_stats': {}
            }
        
        height, width = image_shape[:2]
        template_h, template_w = template_shape[:2]
        
        # Calculate coverage and distribution
        total_match_area = 0
        confidences = []
        centers = []
        scales = []
        rotations = []
        
        for match in matches:
            x, y, w, h = match['bbox']
            total_match_area += w * h
            confidences.append(match['confidence'])
            centers.append(match['center'])
            scales.append(match.get('scale', 1.0))
            rotations.append(match.get('rotation', 0.0))
        
        coverage = total_match_area / (width * height)
        
        # Confidence statistics
        confidence_stats = {
            'mean': float(np.mean(confidences)),
            'std': float(np.std(confidences)),
            'min': float(np.min(confidences)),
            'max': float(np.max(confidences)),
            'median': float(np.median(confidences))
        }
        
        # Spatial distribution
        centers = np.array(centers)
        spatial_stats = {
            'center_of_mass': [float(np.mean(centers[:, 0])), float(np.mean(centers[:, 1]))],
            'spread_x': float(np.std(centers[:, 0])),
            'spread_y': float(np.std(centers[:, 1])),
            'spatial_entropy': self._calculate_spatial_entropy(centers, width, height)
        }
        
        # Scale and rotation statistics (if applicable)
        scale_stats = {
            'mean_scale': float(np.mean(scales)),
            'scale_variance': float(np.var(scales)),
            'scale_range': [float(np.min(scales)), float(np.max(scales))]
        }
        
        rotation_stats = {
            'mean_rotation': float(np.mean(rotations)),
            'rotation_variance': float(np.var(rotations)),
            'rotation_range': [float(np.min(rotations)), float(np.max(rotations))]
        }
        
        return {
            'num_matches': len(matches),
            'coverage_ratio': float(coverage),
            'confidence_stats': confidence_stats,
            'spatial_distribution': spatial_stats,
            'scale_statistics': scale_stats,
            'rotation_statistics': rotation_stats,
            'match_quality': self._assess_match_quality(confidence_stats, spatial_stats),
            'clustering_analysis': self._analyze_match_clustering(centers)
        }
    
    def _calculate_spatial_entropy(self, centers, width, height):
        """Calculate spatial entropy of match distribution."""
        try:
            # Divide image into grid and count matches in each cell
            grid_size = 8
            cell_w = width // grid_size
            cell_h = height // grid_size
            
            grid_counts = np.zeros((grid_size, grid_size))
            
            for center in centers:
                cell_x = min(int(center[0] // cell_w), grid_size - 1)
                cell_y = min(int(center[1] // cell_h), grid_size - 1)
                grid_counts[cell_y, cell_x] += 1
            
            # Calculate entropy
            total_matches = len(centers)
            if total_matches == 0:
                return 0.0
            
            probabilities = grid_counts.flatten() / total_matches
            probabilities = probabilities[probabilities > 0]  # Remove zeros
            
            entropy = -np.sum(probabilities * np.log2(probabilities))
            max_entropy = np.log2(grid_size * grid_size)  # Maximum possible entropy
            
            return float(entropy / max_entropy) if max_entropy > 0 else 0.0
            
        except Exception:
            return 0.0
    
    def _assess_match_quality(self, confidence_stats, spatial_stats):
        """Assess overall quality of matches."""
        avg_confidence = confidence_stats.get('mean', 0)
        confidence_consistency = 1 - confidence_stats.get('std', 1)  # Lower std is better
        spatial_spread = spatial_stats.get('spatial_entropy', 0)
        
        # Combine factors
        quality_score = (avg_confidence * 0.5 + confidence_consistency * 0.3 + spatial_spread * 0.2)
        
        if quality_score > 0.8:
            return 'excellent'
        elif quality_score > 0.6:
            return 'good'
        elif quality_score > 0.4:
            return 'fair'
        else:
            return 'poor'
    
    def _analyze_match_clustering(self, centers):
        """Analyze clustering patterns in match locations."""
        try:
            if len(centers) < 2:
                return {'clustering': 'insufficient_data'}
            
            # Calculate pairwise distances
            if cdist is not None:
                distances = cdist(centers, centers)
                # Remove diagonal (self-distances)
                distances = distances[np.triu_indices_from(distances, k=1)]
            else:
                # Fallback: simple distance calculation
                distances = []
                for i in range(len(centers)):
                    for j in range(i + 1, len(centers)):
                        dist = np.sqrt(np.sum((centers[i] - centers[j]) ** 2))
                        distances.append(dist)
                distances = np.array(distances)
            
            # Analyze distance distribution
            mean_distance = np.mean(distances)
            min_distance = np.min(distances)
            
            # Clustering assessment
            if min_distance < mean_distance * 0.3:
                clustering_type = 'highly_clustered'
            elif min_distance < mean_distance * 0.6:
                clustering_type = 'moderately_clustered'
            else:
                clustering_type = 'well_distributed'
            
            return {
                'clustering_type': clustering_type,
                'mean_distance': float(mean_distance),
                'min_distance': float(min_distance),
                'distance_variance': float(np.var(distances))
            }
            
        except Exception as e:
            return {'clustering': 'analysis_failed', 'error': str(e)}
    
    def _format_matches(self, matches):
        """Format matches for JSON serialization."""
        formatted_matches = []
        for i, match in enumerate(matches):
            formatted_match = {
                'id': i,
                'bbox': match['bbox'],
                'confidence': float(match['confidence']),
                'center': match['center'],
                'scale': float(match.get('scale', 1.0)),
                'rotation': float(match.get('rotation', 0.0))
            }
            
            # Add template size if available
            if 'template_size' in match:
                formatted_match['template_size'] = match['template_size']
            if 'rotated_template_size' in match:
                formatted_match['rotated_template_size'] = match['rotated_template_size']
            
            formatted_matches.append(formatted_match)
        
        return formatted_matches
    
    def _get_llm_integration_info(self, matches, template_name):
        """Get LLM integration information for template matching results."""
        match_count = len(matches)
        
        if matches:
            avg_confidence = np.mean([m['confidence'] for m in matches])
            scales_used = list(set([m.get('scale', 1.0) for m in matches]))
            rotations_used = list(set([m.get('rotation', 0.0) for m in matches]))
        else:
            avg_confidence = 0.0
            scales_used = []
            rotations_used = []
        
        return {
            'ready_for_llm': True,
            'match_count': match_count,
            'template_name': template_name,
            'average_confidence': float(avg_confidence),
            'scale_variations': len(scales_used),
            'rotation_variations': len(rotations_used),
            'recommended_use_cases': [
                'Object instance recognition',
                'Pattern-based image classification',
                'Logo and symbol detection',
                'Quality control and inspection',
                'Visual similarity assessment'
            ],
            'integration_notes': [
                f'Found {match_count} instances of template "{template_name}"',
                'Bounding box coordinates available for spatial reasoning',
                'Confidence scores enable uncertainty quantification',
                'Scale and rotation data support transformation analysis',
                'Template library enables batch processing'
            ]
        }
    
    def _prepare_visualization_data(self, matches, image_shape, template_shape):
        """Prepare data for match visualization."""
        return {
            'match_boxes': [match['bbox'] for match in matches],
            'match_centers': [match['center'] for match in matches],
            'confidences': [match['confidence'] for match in matches],
            'scales': [match.get('scale', 1.0) for match in matches],
            'rotations': [match.get('rotation', 0.0) for match in matches],
            'image_dimensions': image_shape[:2],
            'template_dimensions': template_shape[:2],
            'visualization_recommendations': [
                'Draw bounding boxes around matches',
                'Color-code by confidence level',
                'Display confidence scores as text',
                'Show template name and scale/rotation info',
                'Use different colors for different templates'
            ]
        }
    
    def batch_match(self, image_data, template_names=None, **kwargs):
        """
        Perform batch template matching using stored templates.
        
        Args:
            image_data: Source image
            template_names: List of template names to match (None for all)
            **kwargs: Matching parameters
            
        Returns:
            Dict with batch matching results
        """
        try:
            if not self.template_library:
                return {
                    'success': False,
                    'error': 'No templates in library',
                    'module': self.name
                }
            
            templates_to_match = template_names if template_names else list(self.template_library.keys())
            
            batch_results = []
            total_matches = 0
            
            for template_name in templates_to_match:
                if template_name not in self.template_library:
                    continue
                
                template_info = self.template_library[template_name]
                template_data = template_info['template']
                
                # Use stored method preferences or default
                method = template_info.get('method_preferences', kwargs.get('method', 'correlation_coefficient'))
                
                # Perform matching
                result = self.execute(
                    image_data=image_data,
                    template_data=template_data,
                    template_name=template_name,
                    method=method,
                    **kwargs
                )
                
                if result['success']:
                    total_matches += result['num_matches']
                    batch_results.append({
                        'template_name': template_name,
                        'num_matches': result['num_matches'],
                        'matches': result['matches'],
                        'avg_confidence': np.mean([m['confidence'] for m in result['matches']]) if result['matches'] else 0.0
                    })
            
            return {
                'success': True,
                'module': self.name,
                'templates_processed': len(batch_results),
                'total_matches': total_matches,
                'batch_results': batch_results,
                'best_template': self._find_best_template(batch_results),
                'batch_analysis': self._analyze_batch_results(batch_results)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Batch matching failed: {str(e)}',
                'module': self.name
            }
    
    def _find_best_template(self, batch_results):
        """Find the template with the best matches."""
        if not batch_results:
            return None
        
        # Score templates based on number of matches and average confidence
        best_template = None
        best_score = 0
        
        for result in batch_results:
            # Combined score: number of matches weighted by confidence
            score = result['num_matches'] * result['avg_confidence']
            if score > best_score:
                best_score = score
                best_template = {
                    'name': result['template_name'],
                    'matches': result['num_matches'],
                    'avg_confidence': result['avg_confidence'],
                    'score': score
                }
        
        return best_template
    
    def _analyze_batch_results(self, batch_results):
        """Analyze batch matching results."""
        if not batch_results:
            return {'analysis': 'no_results'}
        
        total_matches = sum(r['num_matches'] for r in batch_results)
        templates_with_matches = sum(1 for r in batch_results if r['num_matches'] > 0)
        
        confidence_scores = []
        for result in batch_results:
            if result['num_matches'] > 0:
                confidence_scores.append(result['avg_confidence'])
        
        return {
            'templates_with_matches': templates_with_matches,
            'total_templates': len(batch_results),
            'match_rate': templates_with_matches / len(batch_results),
            'total_matches': total_matches,
            'avg_matches_per_template': total_matches / len(batch_results),
            'confidence_distribution': {
                'mean': float(np.mean(confidence_scores)) if confidence_scores else 0.0,
                'std': float(np.std(confidence_scores)) if confidence_scores else 0.0,
                'min': float(np.min(confidence_scores)) if confidence_scores else 0.0,
                'max': float(np.max(confidence_scores)) if confidence_scores else 0.0
            }
        }
    
    def add_template(self, template_data, template_name, **kwargs):
        """
        Add a template to the library.
        
        Args:
            template_data: Template image array
            template_name: Name for the template
            **kwargs: Template metadata
            
        Returns:
            Dict with operation result
        """
        try:
            if template_data is None:
                return {
                    'success': False,
                    'error': 'No template data provided',
                    'module': self.name
                }
            
            # Convert to grayscale if needed
            if len(template_data.shape) == 3:
                template_gray = cv2.cvtColor(template_data, cv2.COLOR_RGB2GRAY)
            else:
                template_gray = template_data.copy()
            
            # Ensure proper data type
            if template_gray.dtype == np.float32:
                template_gray = (template_gray * 255).astype(np.uint8)
            
            # Store template with metadata
            self.template_library[template_name] = {
                'template': template_gray,
                'original_size': template_gray.shape,
                'method_preferences': kwargs.get('preferred_method', 'correlation_coefficient'),
                'description': kwargs.get('description', ''),
                'category': kwargs.get('category', 'general'),
                'creation_time': kwargs.get('creation_time', 'unknown')
            }
            
            return {
                'success': True,
                'module': self.name,
                'template_name': template_name,
                'template_size': template_gray.shape,
                'library_size': len(self.template_library)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Template addition failed: {str(e)}',
                'module': self.name
            }
    
    def get_template_library_info(self):
        """Get information about the current template library."""
        try:
            if not self.template_library:
                return {
                    'success': True,
                    'library_size': 0,
                    'templates': [],
                    'module': self.name
                }
            
            template_info = []
            for name, data in self.template_library.items():
                template_info.append({
                    'name': name,
                    'size': data['original_size'],
                    'preferred_method': data.get('method_preferences', 'unknown'),
                    'description': data.get('description', ''),
                    'category': data.get('category', 'general')
                })
            
            return {
                'success': True,
                'library_size': len(self.template_library),
                'templates': template_info,
                'categories': list(set([t.get('category', 'general') for t in self.template_library.values()])),
                'module': self.name
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Library info retrieval failed: {str(e)}',
                'module': self.name
            }