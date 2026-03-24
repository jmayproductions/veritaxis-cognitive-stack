"""
Visual Analyzer Module for Veritaxis Chain Mesh
Computer Vision System for Multimodal LLM Applications

Provides comprehensive visual analysis capabilities including image statistics,
quality assessment, complexity analysis, and visual content understanding.
"""

import json
from typing import Dict, List, Any, Optional, Tuple, Union
from ..base_module import BaseModule

try:
    import cv2
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    from scipy.spatial.distance import pdist, squareform
    import matplotlib.pyplot as plt
except ImportError:
    cv2 = None
    np = None
    Image = None
    ndimage = None
    pdist = None
    plt = None


class VisualAnalyzerModule(BaseModule):
    """
    Visual analysis module for comprehensive image understanding.
    
    Capabilities:
    - Image quality assessment (sharpness, noise, exposure)
    - Visual complexity analysis (edge density, texture, entropy)
    - Color analysis and histogram statistics
    - Composition analysis (rule of thirds, symmetry)
    - Aesthetic assessment and visual appeal metrics
    - Content categorization and scene analysis
    """
    
    def __init__(self):
        super().__init__()
        self.name = "VisualAnalyzerModule"
        self.version = "1.0.0"
        self.description = "Comprehensive visual analysis for image understanding"
        self.analysis_history = []
        
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute comprehensive visual analysis.
        
        Args:
            image_data (np.ndarray): Input image array
            analysis_types (List[str]): Types of analysis to perform
            color_space (str): Color space for analysis ('rgb', 'hsv', 'lab')
            quality_metrics (bool): Whether to compute quality metrics
            composition_analysis (bool): Whether to analyze composition
            complexity_analysis (bool): Whether to analyze visual complexity
            aesthetic_analysis (bool): Whether to assess aesthetic properties
            
        Returns:
            Dict containing comprehensive visual analysis results
        """
        try:
            image_data = kwargs.get('image_data')
            if image_data is None:
                return {
                    'success': False,
                    'error': 'No image data provided',
                    'module': self.name
                }
            
            if cv2 is None or np is None:
                return {
                    'success': False,
                    'error': 'Required libraries not available for visual analysis',
                    'module': self.name
                }
            
            analysis_types = kwargs.get('analysis_types', ['quality', 'composition', 'complexity', 'color'])
            color_space = kwargs.get('color_space', 'rgb')
            quality_metrics = kwargs.get('quality_metrics', True)
            composition_analysis = kwargs.get('composition_analysis', True)
            complexity_analysis = kwargs.get('complexity_analysis', True)
            aesthetic_analysis = kwargs.get('aesthetic_analysis', True)
            
            # Ensure proper data type
            if image_data.dtype == np.float32:
                image_uint8 = (image_data * 255).astype(np.uint8)
            else:
                image_uint8 = image_data.copy()
            
            # Initialize results
            analysis_results = {
                'image_properties': self._analyze_basic_properties(image_uint8),
                'color_analysis': {},
                'quality_metrics': {},
                'composition_analysis': {},
                'complexity_analysis': {},
                'aesthetic_analysis': {}
            }
            
            # Perform requested analyses
            if 'color' in analysis_types or quality_metrics:
                analysis_results['color_analysis'] = self._analyze_color_properties(image_uint8, color_space)
            
            if 'quality' in analysis_types or quality_metrics:
                analysis_results['quality_metrics'] = self._assess_image_quality(image_uint8)
            
            if 'composition' in analysis_types or composition_analysis:
                analysis_results['composition_analysis'] = self._analyze_composition(image_uint8)
            
            if 'complexity' in analysis_types or complexity_analysis:
                analysis_results['complexity_analysis'] = self._analyze_visual_complexity(image_uint8)
            
            if 'aesthetic' in analysis_types or aesthetic_analysis:
                analysis_results['aesthetic_analysis'] = self._assess_aesthetic_properties(image_uint8)
            
            # Overall assessment
            overall_assessment = self._generate_overall_assessment(analysis_results)
            
            # Store analysis history
            analysis_record = {
                'image_shape': image_data.shape,
                'analysis_types': analysis_types,
                'overall_score': overall_assessment.get('overall_score', 0),
                'dominant_characteristics': overall_assessment.get('dominant_characteristics', [])
            }
            self.analysis_history.append(analysis_record)
            
            return {
                'success': True,
                'module': self.name,
                'analysis_results': analysis_results,
                'overall_assessment': overall_assessment,
                'llm_integration': self._get_llm_integration_info(analysis_results),
                'visualization_recommendations': self._get_visualization_recommendations(analysis_results)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Visual analysis failed: {str(e)}',
                'module': self.name
            }
    
    def _analyze_basic_properties(self, image):
        """Analyze basic image properties."""
        try:
            height, width = image.shape[:2]
            channels = image.shape[2] if len(image.shape) == 3 else 1
            
            # Calculate basic statistics
            if channels == 1:
                mean_intensity = float(np.mean(image))
                std_intensity = float(np.std(image))
                dynamic_range = float(np.ptp(image))
            else:
                mean_intensity = float(np.mean(image))
                std_intensity = float(np.std(image))
                dynamic_range = float(np.ptp(image))
            
            # Aspect ratio analysis
            aspect_ratio = width / height
            aspect_category = self._categorize_aspect_ratio(aspect_ratio)
            
            return {
                'dimensions': {
                    'width': width,
                    'height': height,
                    'channels': channels,
                    'total_pixels': width * height
                },
                'intensity_stats': {
                    'mean': mean_intensity,
                    'std': std_intensity,
                    'dynamic_range': dynamic_range,
                    'normalized_std': std_intensity / 255.0
                },
                'aspect_ratio': {
                    'value': float(aspect_ratio),
                    'category': aspect_category,
                    'orientation': 'landscape' if aspect_ratio > 1 else 'portrait' if aspect_ratio < 1 else 'square'
                }
            }
            
        except Exception as e:
            return {'error': f'Basic properties analysis failed: {str(e)}'}
    
    def _analyze_color_properties(self, image, color_space):
        """Analyze color properties and distributions."""
        try:
            if len(image.shape) != 3:
                return {'error': 'Color analysis requires color image'}
            
            # Convert to requested color space if needed
            if color_space.lower() == 'hsv':
                converted_image = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
                channel_names = ['Hue', 'Saturation', 'Value']
            elif color_space.lower() == 'lab':
                converted_image = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
                channel_names = ['L*', 'a*', 'b*']
            else:
                converted_image = image
                channel_names = ['Red', 'Green', 'Blue']
            
            # Channel statistics
            channel_stats = {}
            for i, name in enumerate(channel_names):
                channel = converted_image[:, :, i]
                channel_stats[name.lower()] = {
                    'mean': float(np.mean(channel)),
                    'std': float(np.std(channel)),
                    'min': int(np.min(channel)),
                    'max': int(np.max(channel)),
                    'median': float(np.median(channel))
                }
            
            # Color diversity (number of unique colors)
            unique_colors = len(np.unique(image.reshape(-1, image.shape[2]), axis=0))
            total_possible = image.shape[0] * image.shape[1]
            color_diversity = unique_colors / total_possible
            
            # Dominant colors (simplified K-means clustering)
            dominant_colors = self._extract_dominant_colors(image, n_colors=5)
            
            # Color temperature estimation
            color_temperature = self._estimate_color_temperature(image)
            
            # Saturation analysis
            if color_space.lower() == 'hsv':
                saturation_mean = channel_stats['saturation']['mean']
                saturation_category = self._categorize_saturation(saturation_mean)
            else:
                # Convert to HSV for saturation analysis
                hsv_image = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
                saturation_mean = float(np.mean(hsv_image[:, :, 1]))
                saturation_category = self._categorize_saturation(saturation_mean)
            
            return {
                'color_space': color_space,
                'channel_statistics': channel_stats,
                'color_diversity': {
                    'unique_colors': unique_colors,
                    'diversity_ratio': float(color_diversity),
                    'category': 'high' if color_diversity > 0.5 else 'medium' if color_diversity > 0.2 else 'low'
                },
                'dominant_colors': dominant_colors,
                'color_temperature': color_temperature,
                'saturation': {
                    'mean': float(saturation_mean),
                    'category': saturation_category
                }
            }
            
        except Exception as e:
            return {'error': f'Color analysis failed: {str(e)}'}
    
    def _assess_image_quality(self, image):
        """Assess various image quality metrics."""
        try:
            # Convert to grayscale for some analyses
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
            
            # Sharpness assessment using Laplacian variance
            laplacian = cv2.Laplacian(gray, cv2.CV_64F)
            sharpness = float(np.var(laplacian))
            sharpness_category = self._categorize_sharpness(sharpness)
            
            # Noise assessment using local variance
            noise_level = self._estimate_noise_level(gray)
            
            # Exposure assessment
            exposure_analysis = self._analyze_exposure(gray)
            
            # Contrast assessment
            contrast_score = self._calculate_contrast(gray)
            
            # Blur detection using gradient magnitude
            blur_score = self._detect_blur(gray)
            
            # Overall quality score (weighted combination)
            quality_score = self._calculate_overall_quality_score(
                sharpness, noise_level, exposure_analysis, contrast_score, blur_score
            )
            
            return {
                'sharpness': {
                    'value': sharpness,
                    'category': sharpness_category,
                    'normalized': min(1.0, sharpness / 1000.0)  # Normalize to 0-1
                },
                'noise': {
                    'level': float(noise_level),
                    'category': 'low' if noise_level < 10 else 'medium' if noise_level < 25 else 'high'
                },
                'exposure': exposure_analysis,
                'contrast': {
                    'score': float(contrast_score),
                    'category': 'high' if contrast_score > 0.7 else 'medium' if contrast_score > 0.4 else 'low'
                },
                'blur': {
                    'score': float(blur_score),
                    'category': 'sharp' if blur_score > 100 else 'slightly_blurred' if blur_score > 50 else 'blurred'
                },
                'overall_quality': {
                    'score': float(quality_score),
                    'grade': self._grade_quality(quality_score)
                }
            }
            
        except Exception as e:
            return {'error': f'Quality assessment failed: {str(e)}'}
    
    def _analyze_composition(self, image):
        """Analyze image composition properties."""
        try:
            height, width = image.shape[:2]
            
            # Rule of thirds analysis
            rule_of_thirds = self._analyze_rule_of_thirds(image)
            
            # Symmetry analysis
            symmetry_analysis = self._analyze_symmetry(image)
            
            # Edge distribution
            edge_distribution = self._analyze_edge_distribution(image)
            
            # Visual balance
            visual_balance = self._analyze_visual_balance(image)
            
            # Leading lines detection (simplified)
            leading_lines = self._detect_leading_lines(image)
            
            return {
                'rule_of_thirds': rule_of_thirds,
                'symmetry': symmetry_analysis,
                'edge_distribution': edge_distribution,
                'visual_balance': visual_balance,
                'leading_lines': leading_lines,
                'composition_score': self._calculate_composition_score(
                    rule_of_thirds, symmetry_analysis, visual_balance
                )
            }
            
        except Exception as e:
            return {'error': f'Composition analysis failed: {str(e)}'}
    
    def _analyze_visual_complexity(self, image):
        """Analyze visual complexity of the image."""
        try:
            # Convert to grayscale for some analyses
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
            
            # Edge density
            edges = cv2.Canny(gray, 50, 150)
            edge_density = float(np.sum(edges > 0) / edges.size)
            
            # Texture analysis using Local Binary Pattern (simplified)
            texture_complexity = self._calculate_texture_complexity(gray)
            
            # Information entropy
            hist, _ = np.histogram(gray, bins=256, range=(0, 256))
            hist = hist / hist.sum()  # Normalize
            entropy = float(-np.sum(hist * np.log2(hist + 1e-7)))  # Add small value to avoid log(0)
            
            # Fractal dimension (box counting method, simplified)
            fractal_dimension = self._estimate_fractal_dimension(edges)
            
            # Spatial frequency
            spatial_frequency = self._calculate_spatial_frequency(gray)
            
            # Overall complexity score
            complexity_score = self._calculate_complexity_score(
                edge_density, texture_complexity, entropy, spatial_frequency
            )
            
            return {
                'edge_density': {
                    'value': edge_density,
                    'category': 'high' if edge_density > 0.1 else 'medium' if edge_density > 0.05 else 'low'
                },
                'texture_complexity': {
                    'value': float(texture_complexity),
                    'category': 'complex' if texture_complexity > 0.7 else 'moderate' if texture_complexity > 0.4 else 'simple'
                },
                'information_entropy': {
                    'value': entropy,
                    'normalized': entropy / 8.0,  # Normalize by max possible entropy (log2(256))
                    'category': 'high' if entropy > 6 else 'medium' if entropy > 4 else 'low'
                },
                'fractal_dimension': {
                    'value': float(fractal_dimension),
                    'category': 'complex' if fractal_dimension > 1.7 else 'moderate' if fractal_dimension > 1.4 else 'simple'
                },
                'spatial_frequency': {
                    'value': float(spatial_frequency),
                    'category': 'high' if spatial_frequency > 0.3 else 'medium' if spatial_frequency > 0.15 else 'low'
                },
                'overall_complexity': {
                    'score': float(complexity_score),
                    'category': 'very_complex' if complexity_score > 0.8 else 
                               'complex' if complexity_score > 0.6 else 
                               'moderate' if complexity_score > 0.4 else 'simple'
                }
            }
            
        except Exception as e:
            return {'error': f'Complexity analysis failed: {str(e)}'}
    
    def _assess_aesthetic_properties(self, image):
        """Assess aesthetic properties of the image."""
        try:
            # Color harmony analysis
            color_harmony = self._analyze_color_harmony(image)
            
            # Brightness and contrast aesthetics
            brightness_aesthetics = self._analyze_brightness_aesthetics(image)
            
            # Visual interest points
            interest_points = self._identify_interest_points(image)
            
            # Golden ratio approximation
            golden_ratio_score = self._analyze_golden_ratio(image)
            
            # Overall aesthetic score
            aesthetic_score = self._calculate_aesthetic_score(
                color_harmony, brightness_aesthetics, interest_points, golden_ratio_score
            )
            
            return {
                'color_harmony': color_harmony,
                'brightness_aesthetics': brightness_aesthetics,
                'visual_interest': interest_points,
                'golden_ratio': golden_ratio_score,
                'overall_aesthetic': {
                    'score': float(aesthetic_score),
                    'category': 'excellent' if aesthetic_score > 0.8 else 
                               'good' if aesthetic_score > 0.6 else 
                               'fair' if aesthetic_score > 0.4 else 'poor'
                }
            }
            
        except Exception as e:
            return {'error': f'Aesthetic assessment failed: {str(e)}'}
    
    def _categorize_aspect_ratio(self, ratio):
        """Categorize aspect ratio."""
        if abs(ratio - 1.0) < 0.1:
            return 'square'
        elif abs(ratio - 16/9) < 0.1:
            return 'widescreen'
        elif abs(ratio - 4/3) < 0.1:
            return 'standard'
        elif abs(ratio - 3/2) < 0.1:
            return 'classic_photo'
        elif ratio > 2:
            return 'panoramic'
        else:
            return 'custom'
    
    def _extract_dominant_colors(self, image, n_colors=5):
        """Extract dominant colors using simple clustering."""
        try:
            # Reshape image to list of pixels
            pixels = image.reshape(-1, 3)
            
            # Simple k-means clustering (simplified implementation)
            # For production use, consider using sklearn's KMeans
            unique_colors, counts = np.unique(pixels, axis=0, return_counts=True)
            
            # Sort by frequency and take top colors
            sorted_indices = np.argsort(counts)[::-1]
            top_colors = unique_colors[sorted_indices[:n_colors]]
            top_counts = counts[sorted_indices[:n_colors]]
            
            # Calculate percentages
            total_pixels = len(pixels)
            dominant_colors = []
            
            for i, (color, count) in enumerate(zip(top_colors, top_counts)):
                dominant_colors.append({
                    'color': color.tolist(),
                    'percentage': float(count / total_pixels * 100),
                    'rank': i + 1
                })
            
            return dominant_colors
            
        except Exception:
            return []
    
    def _estimate_color_temperature(self, image):
        """Estimate color temperature of the image."""
        try:
            # Simple color temperature estimation based on R/B ratio
            if len(image.shape) != 3:
                return {'error': 'Color temperature requires color image'}
            
            r_mean = np.mean(image[:, :, 0])
            b_mean = np.mean(image[:, :, 2])
            
            if b_mean > 0:
                rb_ratio = r_mean / b_mean
                
                # Rough color temperature estimation (simplified)
                if rb_ratio > 1.2:
                    temp_category = 'warm'
                    estimated_temp = 3000 + (rb_ratio - 1.2) * 2000
                elif rb_ratio < 0.8:
                    temp_category = 'cool'
                    estimated_temp = 6500 + (0.8 - rb_ratio) * 2000
                else:
                    temp_category = 'neutral'
                    estimated_temp = 5500
                
                return {
                    'rb_ratio': float(rb_ratio),
                    'estimated_kelvin': int(estimated_temp),
                    'category': temp_category
                }
            else:
                return {'error': 'Cannot estimate color temperature'}
                
        except Exception as e:
            return {'error': f'Color temperature estimation failed: {str(e)}'}
    
    def _categorize_saturation(self, saturation_mean):
        """Categorize image saturation level."""
        if saturation_mean > 180:
            return 'highly_saturated'
        elif saturation_mean > 120:
            return 'saturated'
        elif saturation_mean > 60:
            return 'moderately_saturated'
        else:
            return 'desaturated'
    
    def _categorize_sharpness(self, sharpness):
        """Categorize image sharpness."""
        if sharpness > 800:
            return 'very_sharp'
        elif sharpness > 400:
            return 'sharp'
        elif sharpness > 200:
            return 'moderate'
        elif sharpness > 100:
            return 'soft'
        else:
            return 'blurred'
    
    def _estimate_noise_level(self, gray_image):
        """Estimate noise level in the image."""
        try:
            # Use local variance to estimate noise
            kernel = np.ones((3, 3)) / 9
            local_mean = cv2.filter2D(gray_image.astype(np.float32), -1, kernel)
            local_variance = cv2.filter2D((gray_image.astype(np.float32) - local_mean) ** 2, -1, kernel)
            noise_level = np.mean(np.sqrt(local_variance))
            return noise_level
        except Exception:
            return 0.0
    
    def _analyze_exposure(self, gray_image):
        """Analyze image exposure characteristics."""
        try:
            hist, _ = np.histogram(gray_image, bins=256, range=(0, 256))
            
            # Analyze histogram distribution
            total_pixels = gray_image.size
            dark_pixels = np.sum(hist[:85]) / total_pixels  # 0-84 range
            mid_pixels = np.sum(hist[85:170]) / total_pixels  # 85-169 range
            bright_pixels = np.sum(hist[170:]) / total_pixels  # 170-255 range
            
            # Determine exposure category
            if dark_pixels > 0.6:
                exposure_category = 'underexposed'
            elif bright_pixels > 0.6:
                exposure_category = 'overexposed'
            elif mid_pixels > 0.5:
                exposure_category = 'well_exposed'
            else:
                exposure_category = 'mixed_exposure'
            
            return {
                'dark_ratio': float(dark_pixels),
                'mid_ratio': float(mid_pixels),
                'bright_ratio': float(bright_pixels),
                'category': exposure_category,
                'mean_brightness': float(np.mean(gray_image)),
                'brightness_std': float(np.std(gray_image))
            }
            
        except Exception as e:
            return {'error': f'Exposure analysis failed: {str(e)}'}
    
    def _calculate_contrast(self, gray_image):
        """Calculate image contrast using RMS contrast."""
        try:
            mean_intensity = np.mean(gray_image)
            contrast = np.sqrt(np.mean((gray_image - mean_intensity) ** 2)) / 255.0
            return contrast
        except Exception:
            return 0.0
    
    def _detect_blur(self, gray_image):
        """Detect blur using gradient magnitude."""
        try:
            # Calculate gradients
            grad_x = cv2.Sobel(gray_image, cv2.CV_64F, 1, 0, ksize=3)
            grad_y = cv2.Sobel(gray_image, cv2.CV_64F, 0, 1, ksize=3)
            
            # Calculate gradient magnitude
            gradient_magnitude = np.sqrt(grad_x**2 + grad_y**2)
            blur_score = np.mean(gradient_magnitude)
            
            return blur_score
        except Exception:
            return 0.0
    
    def _calculate_overall_quality_score(self, sharpness, noise, exposure, contrast, blur):
        """Calculate overall image quality score."""
        try:
            # Normalize individual scores
            sharpness_norm = min(1.0, sharpness / 1000.0)
            noise_norm = max(0.0, 1.0 - noise / 50.0)  # Lower noise is better
            exposure_norm = 1.0 - abs(exposure.get('mean_brightness', 128) - 128) / 128.0
            contrast_norm = min(1.0, contrast * 2.0)
            blur_norm = min(1.0, blur / 150.0)
            
            # Weighted combination
            quality_score = (
                sharpness_norm * 0.25 +
                noise_norm * 0.20 +
                exposure_norm * 0.20 +
                contrast_norm * 0.20 +
                blur_norm * 0.15
            )
            
            return quality_score
        except Exception:
            return 0.5
    
    def _grade_quality(self, score):
        """Grade overall quality score."""
        if score > 0.8:
            return 'excellent'
        elif score > 0.6:
            return 'good'
        elif score > 0.4:
            return 'fair'
        else:
            return 'poor'
    
    def _analyze_rule_of_thirds(self, image):
        """Analyze rule of thirds composition."""
        try:
            height, width = image.shape[:2]
            
            # Define rule of thirds grid points
            third_h = height // 3
            third_w = width // 3
            
            grid_points = [
                (third_w, third_h), (2 * third_w, third_h),
                (third_w, 2 * third_h), (2 * third_w, 2 * third_h)
            ]
            
            # Convert to grayscale for analysis
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
            
            # Find interest points near grid intersections
            interest_score = 0
            for x, y in grid_points:
                # Sample area around grid point
                x1, y1 = max(0, x - 20), max(0, y - 20)
                x2, y2 = min(width, x + 20), min(height, y + 20)
                
                region = gray[y1:y2, x1:x2]
                if region.size > 0:
                    # Calculate variance as measure of interest
                    variance = np.var(region)
                    interest_score += variance
            
            # Normalize score
            max_possible_score = 4 * (255 ** 2)  # 4 points * max variance
            normalized_score = min(1.0, interest_score / max_possible_score)
            
            return {
                'score': float(normalized_score),
                'grid_points': grid_points,
                'adherence': 'good' if normalized_score > 0.6 else 'moderate' if normalized_score > 0.3 else 'poor'
            }
            
        except Exception as e:
            return {'error': f'Rule of thirds analysis failed: {str(e)}'}
    
    def _analyze_symmetry(self, image):
        """Analyze image symmetry."""
        try:
            height, width = image.shape[:2]
            
            # Convert to grayscale for analysis
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
            
            # Horizontal symmetry
            top_half = gray[:height//2, :]
            bottom_half = np.flipud(gray[height//2:, :])
            
            # Make sure both halves have same size
            min_h = min(top_half.shape[0], bottom_half.shape[0])
            top_half = top_half[:min_h, :]
            bottom_half = bottom_half[:min_h, :]
            
            horizontal_symmetry = 1.0 - np.mean(np.abs(top_half - bottom_half)) / 255.0
            
            # Vertical symmetry
            left_half = gray[:, :width//2]
            right_half = np.fliplr(gray[:, width//2:])
            
            # Make sure both halves have same size
            min_w = min(left_half.shape[1], right_half.shape[1])
            left_half = left_half[:, :min_w]
            right_half = right_half[:, :min_w]
            
            vertical_symmetry = 1.0 - np.mean(np.abs(left_half - right_half)) / 255.0
            
            return {
                'horizontal': {
                    'score': float(horizontal_symmetry),
                    'category': 'high' if horizontal_symmetry > 0.8 else 'moderate' if horizontal_symmetry > 0.6 else 'low'
                },
                'vertical': {
                    'score': float(vertical_symmetry),
                    'category': 'high' if vertical_symmetry > 0.8 else 'moderate' if vertical_symmetry > 0.6 else 'low'
                },
                'overall': {
                    'score': float((horizontal_symmetry + vertical_symmetry) / 2),
                    'dominant_axis': 'horizontal' if horizontal_symmetry > vertical_symmetry else 'vertical'
                }
            }
            
        except Exception as e:
            return {'error': f'Symmetry analysis failed: {str(e)}'}
    
    def _analyze_edge_distribution(self, image):
        """Analyze distribution of edges in the image."""
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
            
            # Detect edges
            edges = cv2.Canny(gray, 50, 150)
            
            # Divide image into quadrants
            height, width = edges.shape
            mid_h, mid_w = height // 2, width // 2
            
            quadrants = {
                'top_left': edges[:mid_h, :mid_w],
                'top_right': edges[:mid_h, mid_w:],
                'bottom_left': edges[mid_h:, :mid_w],
                'bottom_right': edges[mid_h:, mid_w:]
            }
            
            # Calculate edge density in each quadrant
            edge_distribution = {}
            total_edges = np.sum(edges > 0)
            
            for quad_name, quad_region in quadrants.items():
                quad_edges = np.sum(quad_region > 0)
                edge_distribution[quad_name] = {
                    'edge_count': int(quad_edges),
                    'density': float(quad_edges / quad_region.size),
                    'proportion': float(quad_edges / total_edges) if total_edges > 0 else 0.0
                }
            
            return {
                'total_edges': int(total_edges),
                'overall_density': float(total_edges / edges.size),
                'quadrant_distribution': edge_distribution,
                'balance_score': self._calculate_edge_balance(edge_distribution)
            }
            
        except Exception as e:
            return {'error': f'Edge distribution analysis failed: {str(e)}'}
    
    def _calculate_edge_balance(self, edge_distribution):
        """Calculate balance score for edge distribution."""
        try:
            proportions = [quad['proportion'] for quad in edge_distribution.values()]
            # Perfect balance would be 0.25 for each quadrant
            deviations = [abs(p - 0.25) for p in proportions]
            balance_score = 1.0 - (sum(deviations) / 1.0)  # Max deviation is 1.0
            return float(max(0.0, balance_score))
        except Exception:
            return 0.0
    
    def _analyze_visual_balance(self, image):
        """Analyze visual balance of the image."""
        try:
            # Convert to grayscale for analysis
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
            
            height, width = gray.shape
            
            # Calculate center of mass
            y_coords, x_coords = np.indices(gray.shape)
            total_intensity = np.sum(gray)
            
            if total_intensity > 0:
                center_x = np.sum(x_coords * gray) / total_intensity
                center_y = np.sum(y_coords * gray) / total_intensity
                
                # Calculate deviation from image center
                image_center_x, image_center_y = width / 2, height / 2
                deviation_x = abs(center_x - image_center_x) / (width / 2)
                deviation_y = abs(center_y - image_center_y) / (height / 2)
                
                balance_score = 1.0 - (deviation_x + deviation_y) / 2
                
                return {
                    'center_of_mass': {
                        'x': float(center_x),
                        'y': float(center_y)
                    },
                    'image_center': {
                        'x': float(image_center_x),
                        'y': float(image_center_y)
                    },
                    'deviation': {
                        'x': float(deviation_x),
                        'y': float(deviation_y)
                    },
                    'balance_score': float(max(0.0, balance_score)),
                    'balance_category': 'well_balanced' if balance_score > 0.8 else 'moderately_balanced' if balance_score > 0.6 else 'unbalanced'
                }
            else:
                return {'error': 'Cannot calculate visual balance for empty image'}
                
        except Exception as e:
            return {'error': f'Visual balance analysis failed: {str(e)}'}
    
    def _detect_leading_lines(self, image):
        """Detect leading lines in the image (simplified)."""
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
            
            # Detect edges
            edges = cv2.Canny(gray, 50, 150)
            
            # Use Hough Line Transform to detect lines
            lines = cv2.HoughLines(edges, 1, np.pi/180, threshold=100)
            
            line_count = len(lines) if lines is not None else 0
            
            # Analyze line orientations
            if lines is not None and len(lines) > 0:
                angles = []
                for line in lines:
                    rho, theta = line[0]
                    angle = theta * 180 / np.pi
                    angles.append(angle)
                
                # Categorize dominant orientations
                horizontal_lines = sum(1 for a in angles if abs(a - 90) < 30 or abs(a - 270) < 30)
                vertical_lines = sum(1 for a in angles if abs(a) < 30 or abs(a - 180) < 30)
                diagonal_lines = line_count - horizontal_lines - vertical_lines
                
                dominant_orientation = 'horizontal' if horizontal_lines > vertical_lines and horizontal_lines > diagonal_lines else \
                                     'vertical' if vertical_lines > diagonal_lines else 'diagonal'
            else:
                horizontal_lines = vertical_lines = diagonal_lines = 0
                dominant_orientation = 'none'
            
            return {
                'line_count': line_count,
                'orientations': {
                    'horizontal': horizontal_lines,
                    'vertical': vertical_lines,
                    'diagonal': diagonal_lines
                },
                'dominant_orientation': dominant_orientation,
                'leading_lines_strength': 'strong' if line_count > 20 else 'moderate' if line_count > 10 else 'weak'
            }
            
        except Exception as e:
            return {'error': f'Leading lines detection failed: {str(e)}'}
    
    def _calculate_composition_score(self, rule_of_thirds, symmetry, visual_balance):
        """Calculate overall composition score."""
        try:
            rot_score = rule_of_thirds.get('score', 0) if isinstance(rule_of_thirds, dict) else 0
            sym_score = symmetry.get('overall', {}).get('score', 0) if isinstance(symmetry, dict) else 0
            balance_score = visual_balance.get('balance_score', 0) if isinstance(visual_balance, dict) else 0
            
            # Weighted combination
            composition_score = (rot_score * 0.4 + sym_score * 0.3 + balance_score * 0.3)
            
            return {
                'score': float(composition_score),
                'category': 'excellent' if composition_score > 0.8 else 
                           'good' if composition_score > 0.6 else 
                           'fair' if composition_score > 0.4 else 'poor'
            }
        except Exception:
            return {'score': 0.0, 'category': 'unknown'}
    
    def _calculate_texture_complexity(self, gray_image):
        """Calculate texture complexity using local variance."""
        try:
            # Calculate local standard deviation
            kernel = np.ones((5, 5)) / 25
            local_mean = cv2.filter2D(gray_image.astype(np.float32), -1, kernel)
            local_variance = cv2.filter2D((gray_image.astype(np.float32) - local_mean) ** 2, -1, kernel)
            texture_complexity = np.mean(np.sqrt(local_variance)) / 255.0
            return texture_complexity
        except Exception:
            return 0.0
    
    def _estimate_fractal_dimension(self, binary_image):
        """Estimate fractal dimension using box counting method (simplified)."""
        try:
            # Simple box counting approximation
            sizes = [1, 2, 4, 8, 16]
            counts = []
            
            for size in sizes:
                # Downsample image
                if size > 1:
                    downsampled = binary_image[::size, ::size]
                else:
                    downsampled = binary_image
                
                # Count non-zero pixels
                count = np.sum(downsampled > 0)
                counts.append(count)
            
            # Fit line to log-log plot (simplified)
            if len(counts) > 1 and all(c > 0 for c in counts):
                log_sizes = np.log(sizes)
                log_counts = np.log(counts)
                
                # Simple linear regression
                n = len(log_sizes)
                sum_x = np.sum(log_sizes)
                sum_y = np.sum(log_counts)
                sum_xy = np.sum(log_sizes * log_counts)
                sum_x2 = np.sum(log_sizes ** 2)
                
                slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x ** 2)
                fractal_dim = -slope  # Fractal dimension is negative slope
                
                return max(1.0, min(2.0, fractal_dim))  # Clamp to reasonable range
            else:
                return 1.5  # Default value
                
        except Exception:
            return 1.5
    
    def _calculate_spatial_frequency(self, gray_image):
        """Calculate spatial frequency of the image."""
        try:
            # Calculate row and column frequency
            row_freq = np.mean(np.abs(np.diff(gray_image, axis=1)))
            col_freq = np.mean(np.abs(np.diff(gray_image, axis=0)))
            
            spatial_freq = np.sqrt(row_freq**2 + col_freq**2) / 255.0
            return spatial_freq
        except Exception:
            return 0.0
    
    def _calculate_complexity_score(self, edge_density, texture_complexity, entropy, spatial_frequency):
        """Calculate overall complexity score."""
        try:
            # Normalize entropy (max is 8 for 8-bit images)
            entropy_norm = entropy / 8.0
            
            # Weighted combination
            complexity_score = (
                edge_density * 0.3 +
                texture_complexity * 0.25 +
                entropy_norm * 0.25 +
                spatial_frequency * 0.2
            )
            
            return complexity_score
        except Exception:
            return 0.5
    
    def _analyze_color_harmony(self, image):
        """Analyze color harmony in the image."""
        try:
            if len(image.shape) != 3:
                return {'error': 'Color harmony requires color image'}
            
            # Convert to HSV for hue analysis
            hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
            hues = hsv[:, :, 0]
            
            # Calculate hue distribution
            hue_hist, _ = np.histogram(hues, bins=36, range=(0, 180))  # 10-degree bins
            hue_hist = hue_hist / np.sum(hue_hist)  # Normalize
            
            # Find dominant hues
            dominant_hue_indices = np.argsort(hue_hist)[-3:]  # Top 3 hues
            dominant_hues = dominant_hue_indices * 5  # Convert to degrees
            
            # Analyze color relationships
            harmony_score = self._assess_color_relationships(dominant_hues)
            
            return {
                'dominant_hues': dominant_hues.tolist(),
                'hue_distribution_entropy': float(-np.sum(hue_hist * np.log2(hue_hist + 1e-7))),
                'harmony_score': float(harmony_score),
                'harmony_type': self._identify_harmony_type(dominant_hues)
            }
            
        except Exception as e:
            return {'error': f'Color harmony analysis failed: {str(e)}'}
    
    def _assess_color_relationships(self, hues):
        """Assess color relationships for harmony."""
        try:
            if len(hues) < 2:
                return 0.5
            
            # Calculate angular differences
            differences = []
            for i in range(len(hues)):
                for j in range(i + 1, len(hues)):
                    diff = abs(hues[i] - hues[j])
                    diff = min(diff, 360 - diff)  # Handle circular nature of hues
                    differences.append(diff)
            
            # Check for harmonious relationships
            harmony_score = 0
            for diff in differences:
                if abs(diff - 0) < 15:  # Monochromatic
                    harmony_score += 0.8
                elif abs(diff - 30) < 15:  # Analogous
                    harmony_score += 0.9
                elif abs(diff - 60) < 15:  # Triadic
                    harmony_score += 0.7
                elif abs(diff - 120) < 15:  # Complementary
                    harmony_score += 0.8
                elif abs(diff - 180) < 15:  # Split complementary
                    harmony_score += 0.6
            
            return harmony_score / len(differences) if differences else 0.5
            
        except Exception:
            return 0.5
    
    def _identify_harmony_type(self, hues):
        """Identify the type of color harmony."""
        try:
            if len(hues) < 2:
                return 'monochromatic'
            
            # Calculate primary angular difference
            primary_diff = abs(hues[0] - hues[1])
            primary_diff = min(primary_diff, 360 - primary_diff)
            
            if primary_diff < 30:
                return 'analogous'
            elif 150 < primary_diff < 210:
                return 'complementary'
            elif 110 < primary_diff < 130:
                return 'triadic'
            else:
                return 'mixed'
                
        except Exception:
            return 'unknown'
    
    def _analyze_brightness_aesthetics(self, image):
        """Analyze brightness and contrast aesthetics."""
        try:
            # Convert to grayscale for brightness analysis
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
            
            # Calculate brightness statistics
            mean_brightness = np.mean(gray)
            brightness_std = np.std(gray)
            
            # Analyze brightness distribution
            hist, _ = np.histogram(gray, bins=256, range=(0, 256))
            hist_norm = hist / np.sum(hist)
            
            # Calculate aesthetic scores
            brightness_score = 1.0 - abs(mean_brightness - 128) / 128  # Prefer mid-range brightness
            contrast_score = min(1.0, brightness_std / 64)  # Prefer moderate contrast
            
            # Distribution score (prefer balanced histogram)
            distribution_score = 1.0 - np.var(hist_norm) * 256  # Lower variance is better
            
            overall_score = (brightness_score + contrast_score + distribution_score) / 3
            
            return {
                'mean_brightness': float(mean_brightness),
                'brightness_score': float(brightness_score),
                'contrast_score': float(contrast_score),
                'distribution_score': float(distribution_score),
                'overall_score': float(overall_score),
                'category': 'excellent' if overall_score > 0.8 else 'good' if overall_score > 0.6 else 'fair'
            }
            
        except Exception as e:
            return {'error': f'Brightness aesthetics analysis failed: {str(e)}'}
    
    def _identify_interest_points(self, image):
        """Identify visual interest points in the image."""
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
            
            # Use corner detection to find interest points
            corners = cv2.goodFeaturesToTrack(gray, maxCorners=100, qualityLevel=0.01, minDistance=10)
            
            interest_count = len(corners) if corners is not None else 0
            
            # Calculate distribution of interest points
            if corners is not None and len(corners) > 0:
                coords = corners.reshape(-1, 2)
                center_x, center_y = np.mean(coords, axis=0)
                spread = np.std(coords, axis=0)
                
                return {
                    'point_count': interest_count,
                    'center_of_interest': [float(center_x), float(center_y)],
                    'spatial_spread': [float(spread[0]), float(spread[1])],
                    'interest_density': float(interest_count / (gray.shape[0] * gray.shape[1]) * 1000000),  # per megapixel
                    'category': 'high' if interest_count > 50 else 'moderate' if interest_count > 20 else 'low'
                }
            else:
                return {
                    'point_count': 0,
                    'category': 'low',
                    'interest_density': 0.0
                }
                
        except Exception as e:
            return {'error': f'Interest points identification failed: {str(e)}'}
    
    def _analyze_golden_ratio(self, image):
        """Analyze adherence to golden ratio composition."""
        try:
            height, width = image.shape[:2]
            
            # Golden ratio ≈ 1.618
            golden_ratio = 1.618
            
            # Check if image dimensions follow golden ratio
            aspect_ratio = width / height
            golden_adherence = 1.0 - abs(aspect_ratio - golden_ratio) / golden_ratio
            golden_adherence = max(0.0, golden_adherence)
            
            # Check golden spiral approximation (simplified)
            # Divide image into golden ratio sections
            golden_x = width / golden_ratio
            golden_y = height / golden_ratio
            
            # Convert to grayscale for analysis
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
            
            # Sample regions along golden ratio lines
            regions = [
                gray[:int(golden_y), :int(golden_x)],
                gray[:int(golden_y), int(golden_x):],
                gray[int(golden_y):, :int(golden_x)],
                gray[int(golden_y):, int(golden_x):]
            ]
            
            # Calculate variance in each region (higher variance = more interest)
            region_variances = [np.var(region) for region in regions if region.size > 0]
            
            if region_variances:
                # Prefer higher variance in golden ratio focal areas
                variance_score = np.mean(region_variances) / (255 ** 2)  # Normalize
                overall_golden_score = (golden_adherence + variance_score) / 2
            else:
                overall_golden_score = golden_adherence
            
            return {
                'aspect_ratio': float(aspect_ratio),
                'golden_ratio_adherence': float(golden_adherence),
                'region_variance_score': float(variance_score) if region_variances else 0.0,
                'overall_score': float(overall_golden_score),
                'category': 'excellent' if overall_golden_score > 0.8 else 'good' if overall_golden_score > 0.6 else 'moderate'
            }
            
        except Exception as e:
            return {'error': f'Golden ratio analysis failed: {str(e)}'}
    
    def _calculate_aesthetic_score(self, color_harmony, brightness_aesthetics, interest_points, golden_ratio):
        """Calculate overall aesthetic score."""
        try:
            harmony_score = color_harmony.get('harmony_score', 0.5) if isinstance(color_harmony, dict) else 0.5
            brightness_score = brightness_aesthetics.get('overall_score', 0.5) if isinstance(brightness_aesthetics, dict) else 0.5
            interest_score = min(1.0, interest_points.get('point_count', 0) / 50) if isinstance(interest_points, dict) else 0.5
            golden_score = golden_ratio.get('overall_score', 0.5) if isinstance(golden_ratio, dict) else 0.5
            
            # Weighted combination
            aesthetic_score = (
                harmony_score * 0.3 +
                brightness_score * 0.3 +
                interest_score * 0.2 +
                golden_score * 0.2
            )
            
            return aesthetic_score
        except Exception:
            return 0.5
    
    def _generate_overall_assessment(self, analysis_results):
        """Generate overall assessment of the image."""
        try:
            # Extract key scores
            quality_score = analysis_results.get('quality_metrics', {}).get('overall_quality', {}).get('score', 0.5)
            complexity_score = analysis_results.get('complexity_analysis', {}).get('overall_complexity', {}).get('score', 0.5)
            composition_score = analysis_results.get('composition_analysis', {}).get('composition_score', {}).get('score', 0.5)
            aesthetic_score = analysis_results.get('aesthetic_analysis', {}).get('overall_aesthetic', {}).get('score', 0.5)
            
            # Calculate weighted overall score
            overall_score = (
                quality_score * 0.3 +
                aesthetic_score * 0.25 +
                composition_score * 0.25 +
                complexity_score * 0.2
            )
            
            # Identify dominant characteristics
            characteristics = []
            
            if quality_score > 0.7:
                characteristics.append('high_quality')
            elif quality_score < 0.4:
                characteristics.append('low_quality')
            
            if complexity_score > 0.7:
                characteristics.append('visually_complex')
            elif complexity_score < 0.3:
                characteristics.append('simple')
            
            if aesthetic_score > 0.7:
                characteristics.append('aesthetically_pleasing')
            elif aesthetic_score < 0.4:
                characteristics.append('aesthetically_challenging')
            
            if composition_score > 0.7:
                characteristics.append('well_composed')
            
            # Generate category
            if overall_score > 0.8:
                category = 'excellent'
            elif overall_score > 0.6:
                category = 'good'
            elif overall_score > 0.4:
                category = 'fair'
            else:
                category = 'poor'
            
            return {
                'overall_score': float(overall_score),
                'category': category,
                'dominant_characteristics': characteristics,
                'score_breakdown': {
                    'quality': float(quality_score),
                    'aesthetic': float(aesthetic_score),
                    'composition': float(composition_score),
                    'complexity': float(complexity_score)
                }
            }
            
        except Exception as e:
            return {
                'overall_score': 0.5,
                'category': 'unknown',
                'error': f'Overall assessment failed: {str(e)}'
            }
    
    def _get_llm_integration_info(self, analysis_results):
        """Get LLM integration information for visual analysis."""
        overall_assessment = analysis_results.get('overall_assessment', {})
        characteristics = overall_assessment.get('dominant_characteristics', [])
        
        return {
            'ready_for_llm': True,
            'analysis_completeness': len([k for k in analysis_results.keys() if not k.startswith('error')]),
            'key_insights': characteristics,
            'recommended_use_cases': [
                'Automated image quality assessment',
                'Content-aware image processing',
                'Aesthetic evaluation for curation',
                'Composition-guided cropping',
                'Visual complexity-based categorization'
            ],
            'integration_notes': [
                'Comprehensive visual analysis provides rich metadata',
                'Quality metrics inform processing decisions',
                'Aesthetic scores guide content curation',
                'Composition analysis supports smart cropping',
                'Complexity measures inform attention allocation'
            ]
        }
    
    def _get_visualization_recommendations(self, analysis_results):
        """Get visualization recommendations based on analysis."""
        quality_score = analysis_results.get('quality_metrics', {}).get('overall_quality', {}).get('score', 0.5)
        complexity_score = analysis_results.get('complexity_analysis', {}).get('overall_complexity', {}).get('score', 0.5)
        
        recommendations = []
        
        if quality_score < 0.5:
            recommendations.append('Consider quality enhancement before display')
        
        if complexity_score > 0.8:
            recommendations.append('Use larger display size to show details')
        elif complexity_score < 0.3:
            recommendations.append('Can be effectively displayed at smaller sizes')
        
        recommendations.extend([
            'Display quality metrics as overlay information',
            'Use composition grid for analysis visualization',
            'Show dominant colors as palette',
            'Highlight interest points for attention guidance'
        ])
        
        return recommendations