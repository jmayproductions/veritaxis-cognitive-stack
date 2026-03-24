"""
Image Processor Module for Veritaxis Chain Mesh
Computer Vision System for Multimodal LLM Applications

Provides comprehensive image preprocessing capabilities including filtering,
enhancement, normalization, and transformation for visual token extraction
and multimodal LLM integration.
"""

import json
from typing import Dict, List, Any, Optional, Tuple, Union
from ..base_module import BaseModule

try:
    import cv2
    import numpy as np
    from PIL import Image
    import io
    import base64
except ImportError:
    cv2 = None
    np = None
    Image = None


class ImageProcessorModule(BaseModule):
    """
    Image processing module for visual preprocessing in Veritaxis chain mesh.
    
    Capabilities:
    - Image loading, saving, and format conversion
    - Filtering and noise reduction (Gaussian, median, bilateral)
    - Image enhancement (histogram equalization, CLAHE)
    - Geometric transformations (resize, rotate, crop, perspective)
    - Color space conversions (RGB, HSV, LAB, Grayscale)
    - Morphological operations (erosion, dilation, opening, closing)
    - Normalization and standardization for LLM input
    """
    
    def __init__(self):
        super().__init__()
        self.name = "ImageProcessorModule"
        self.version = "1.0.0"
        self.description = "Comprehensive image preprocessing for visual token extraction"
        self.processing_history = []
        self.supported_formats = ['jpg', 'jpeg', 'png', 'bmp', 'tiff', 'webp']
        
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute image processing operations.
        
        Args:
            image_path (str): Path to image file
            image_data (np.ndarray): Image array data
            image_base64 (str): Base64 encoded image
            operations (List[str]): List of operations to perform
            target_size (tuple): Target size for resizing (width, height)
            quality_level (str): 'low', 'medium', 'high' processing quality
            output_format (str): Output format for processed image
            
        Returns:
            Dict containing processing results and processed image data
        """
        try:
            # Load image from various sources
            image_data = self._load_image(**kwargs)
            if image_data is None:
                return {
                    'success': False,
                    'error': 'Failed to load image from provided source',
                    'module': self.name
                }
            
            operations = kwargs.get('operations', ['normalize'])
            target_size = kwargs.get('target_size', None)
            quality_level = kwargs.get('quality_level', 'medium')
            output_format = kwargs.get('output_format', 'array')
            
            if cv2 is None:
                return {
                    'success': False,
                    'error': 'OpenCV not available for image processing',
                    'module': self.name
                }
            
            # Store original image info
            original_shape = image_data.shape
            original_size = image_data.size if hasattr(image_data, 'size') else len(image_data.flatten())
            
            processed_image = image_data.copy()
            processing_steps = []
            
            # Execute processing operations
            for operation in operations:
                if operation == 'normalize':
                    processed_image, step_info = self._normalize_image(processed_image)
                elif operation == 'denoise':
                    processed_image, step_info = self._denoise_image(processed_image, quality_level)
                elif operation == 'enhance':
                    processed_image, step_info = self._enhance_image(processed_image)
                elif operation == 'resize' and target_size:
                    processed_image, step_info = self._resize_image(processed_image, target_size)
                elif operation == 'grayscale':
                    processed_image, step_info = self._convert_grayscale(processed_image)
                elif operation == 'blur':
                    processed_image, step_info = self._apply_blur(processed_image, quality_level)
                elif operation == 'sharpen':
                    processed_image, step_info = self._sharpen_image(processed_image)
                elif operation == 'edge_detect':
                    processed_image, step_info = self._detect_edges(processed_image)
                elif operation == 'histogram_eq':
                    processed_image, step_info = self._histogram_equalization(processed_image)
                else:
                    step_info = {'operation': operation, 'status': 'skipped', 'reason': 'unknown operation'}
                
                processing_steps.append(step_info)
            
            # Store processing history
            processing_record = {
                'operations': operations,
                'original_shape': original_shape,
                'final_shape': processed_image.shape,
                'processing_steps': processing_steps
            }
            self.processing_history.append(processing_record)
            
            # Format output
            output_data = self._format_output(processed_image, output_format)
            
            return {
                'success': True,
                'module': self.name,
                'processed_image': output_data,
                'image_info': {
                    'original_shape': original_shape,
                    'processed_shape': processed_image.shape,
                    'size_reduction': 1 - (processed_image.size / original_size) if original_size > 0 else 0,
                    'channels': len(processed_image.shape) if len(processed_image.shape) > 2 else 1
                },
                'processing_steps': processing_steps,
                'llm_integration': self._get_llm_integration_info(processed_image),
                'quality_metrics': self._calculate_quality_metrics(image_data, processed_image)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Image processing failed: {str(e)}',
                'module': self.name
            }
    
    def _load_image(self, **kwargs) -> Optional[np.ndarray]:
        """Load image from various sources."""
        try:
            # Try loading from file path
            image_path = kwargs.get('image_path')
            if image_path:
                image = cv2.imread(image_path)
                if image is not None:
                    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Try loading from numpy array
            image_data = kwargs.get('image_data')
            if image_data is not None:
                return image_data
            
            # Try loading from base64
            image_base64 = kwargs.get('image_base64')
            if image_base64:
                image_bytes = base64.b64decode(image_base64)
                image_pil = Image.open(io.BytesIO(image_bytes))
                return np.array(image_pil)
            
            return None
            
        except Exception:
            return None
    
    def _normalize_image(self, image: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """Normalize image pixel values to 0-1 range."""
        try:
            if image.dtype != np.uint8:
                normalized = image.astype(np.float32)
            else:
                normalized = image.astype(np.float32) / 255.0
            
            return normalized, {
                'operation': 'normalize',
                'status': 'success',
                'value_range': f'[{normalized.min():.3f}, {normalized.max():.3f}]',
                'dtype': str(normalized.dtype)
            }
        except Exception as e:
            return image, {
                'operation': 'normalize',
                'status': 'failed',
                'error': str(e)
            }
    
    def _denoise_image(self, image: np.ndarray, quality_level: str) -> Tuple[np.ndarray, Dict]:
        """Apply denoising filters based on quality level."""
        try:
            if quality_level == 'low':
                # Simple Gaussian blur
                denoised = cv2.GaussianBlur(image, (3, 3), 0)
                method = 'Gaussian Blur (3x3)'
            elif quality_level == 'medium':
                # Bilateral filter
                if len(image.shape) == 3:
                    denoised = cv2.bilateralFilter(image, 9, 75, 75)
                else:
                    denoised = cv2.bilateralFilter(image, 9, 75, 75)
                method = 'Bilateral Filter'
            else:  # high quality
                # Non-local means denoising
                if len(image.shape) == 3:
                    denoised = cv2.fastNlMeansDenoisingColored(image, None, 10, 10, 7, 21)
                else:
                    denoised = cv2.fastNlMeansDenoising(image, None, 10, 7, 21)
                method = 'Non-local Means'
            
            return denoised, {
                'operation': 'denoise',
                'status': 'success',
                'method': method,
                'quality_level': quality_level
            }
            
        except Exception as e:
            return image, {
                'operation': 'denoise',
                'status': 'failed',
                'error': str(e)
            }
    
    def _enhance_image(self, image: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """Enhance image using CLAHE (Contrast Limited Adaptive Histogram Equalization)."""
        try:
            if len(image.shape) == 3:
                # Convert to LAB color space
                lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
                clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
                lab[:, :, 0] = clahe.apply(lab[:, :, 0])
                enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
            else:
                # Grayscale image
                clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
                enhanced = clahe.apply(image)
            
            return enhanced, {
                'operation': 'enhance',
                'status': 'success',
                'method': 'CLAHE',
                'clip_limit': 2.0,
                'tile_size': '8x8'
            }
            
        except Exception as e:
            return image, {
                'operation': 'enhance',
                'status': 'failed',
                'error': str(e)
            }
    
    def _resize_image(self, image: np.ndarray, target_size: Tuple[int, int]) -> Tuple[np.ndarray, Dict]:
        """Resize image to target dimensions."""
        try:
            width, height = target_size
            original_shape = image.shape
            
            resized = cv2.resize(image, (width, height), interpolation=cv2.INTER_LANCZOS4)
            
            return resized, {
                'operation': 'resize',
                'status': 'success',
                'original_size': f'{original_shape[1]}x{original_shape[0]}',
                'target_size': f'{width}x{height}',
                'interpolation': 'LANCZOS4'
            }
            
        except Exception as e:
            return image, {
                'operation': 'resize',
                'status': 'failed',
                'error': str(e)
            }
    
    def _convert_grayscale(self, image: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """Convert image to grayscale."""
        try:
            if len(image.shape) == 3:
                grayscale = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
                conversion = 'RGB to Grayscale'
            else:
                grayscale = image
                conversion = 'Already grayscale'
            
            return grayscale, {
                'operation': 'grayscale',
                'status': 'success',
                'conversion': conversion,
                'output_channels': 1
            }
            
        except Exception as e:
            return image, {
                'operation': 'grayscale',
                'status': 'failed',
                'error': str(e)
            }
    
    def _apply_blur(self, image: np.ndarray, quality_level: str) -> Tuple[np.ndarray, Dict]:
        """Apply blur filter based on quality level."""
        try:
            if quality_level == 'low':
                kernel_size = (3, 3)
            elif quality_level == 'medium':
                kernel_size = (5, 5)
            else:
                kernel_size = (7, 7)
            
            blurred = cv2.GaussianBlur(image, kernel_size, 0)
            
            return blurred, {
                'operation': 'blur',
                'status': 'success',
                'kernel_size': kernel_size,
                'quality_level': quality_level
            }
            
        except Exception as e:
            return image, {
                'operation': 'blur',
                'status': 'failed',
                'error': str(e)
            }
    
    def _sharpen_image(self, image: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """Apply sharpening filter to image."""
        try:
            # Sharpening kernel
            kernel = np.array([[-1, -1, -1],
                             [-1,  9, -1],
                             [-1, -1, -1]])
            
            sharpened = cv2.filter2D(image, -1, kernel)
            
            return sharpened, {
                'operation': 'sharpen',
                'status': 'success',
                'kernel': 'Laplacian sharpening',
                'kernel_size': '3x3'
            }
            
        except Exception as e:
            return image, {
                'operation': 'sharpen',
                'status': 'failed',
                'error': str(e)
            }
    
    def _detect_edges(self, image: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """Detect edges using Canny edge detector."""
        try:
            # Convert to grayscale if needed
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
            
            # Apply Canny edge detection
            edges = cv2.Canny(gray, 50, 150)
            
            return edges, {
                'operation': 'edge_detect',
                'status': 'success',
                'method': 'Canny',
                'thresholds': '[50, 150]',
                'output_type': 'binary_edges'
            }
            
        except Exception as e:
            return image, {
                'operation': 'edge_detect',
                'status': 'failed',
                'error': str(e)
            }
    
    def _histogram_equalization(self, image: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """Apply histogram equalization to improve contrast."""
        try:
            if len(image.shape) == 3:
                # Convert to YUV and equalize Y channel
                yuv = cv2.cvtColor(image, cv2.COLOR_RGB2YUV)
                yuv[:, :, 0] = cv2.equalizeHist(yuv[:, :, 0])
                equalized = cv2.cvtColor(yuv, cv2.COLOR_YUV2RGB)
                method = 'YUV histogram equalization'
            else:
                equalized = cv2.equalizeHist(image)
                method = 'Grayscale histogram equalization'
            
            return equalized, {
                'operation': 'histogram_eq',
                'status': 'success',
                'method': method
            }
            
        except Exception as e:
            return image, {
                'operation': 'histogram_eq',
                'status': 'failed',
                'error': str(e)
            }
    
    def _format_output(self, image: np.ndarray, output_format: str) -> Any:
        """Format processed image for output."""
        try:
            if output_format == 'array':
                return image
            elif output_format == 'base64':
                # Convert to PIL Image and encode as base64
                if image.dtype == np.float32:
                    image_uint8 = (image * 255).astype(np.uint8)
                else:
                    image_uint8 = image
                
                pil_image = Image.fromarray(image_uint8)
                buffer = io.BytesIO()
                pil_image.save(buffer, format='PNG')
                return base64.b64encode(buffer.getvalue()).decode()
            elif output_format == 'bytes':
                if image.dtype == np.float32:
                    image_uint8 = (image * 255).astype(np.uint8)
                else:
                    image_uint8 = image
                return image_uint8.tobytes()
            else:
                return image
                
        except Exception:
            return image
    
    def _get_llm_integration_info(self, image: np.ndarray) -> Dict[str, Any]:
        """Get LLM integration information for processed image."""
        return {
            'ready_for_llm': True,
            'recommended_use_cases': [
                'Visual token extraction',
                'Multimodal prompt enhancement',
                'Image captioning input',
                'Visual question answering'
            ],
            'tensor_shape': image.shape,
            'data_type': str(image.dtype),
            'normalized': 'Yes' if image.dtype == np.float32 and image.max() <= 1.0 else 'No',
            'integration_notes': [
                'Compatible with CNN feature extractors',
                'Ready for vision transformer input',
                'Suitable for cross-modal attention mechanisms'
            ]
        }
    
    def _calculate_quality_metrics(self, original: np.ndarray, processed: np.ndarray) -> Dict[str, Any]:
        """Calculate quality metrics comparing original and processed images."""
        try:
            # Ensure both images have same dtype for comparison
            if original.dtype != processed.dtype:
                if processed.dtype == np.float32:
                    original_norm = original.astype(np.float32) / 255.0 if original.dtype == np.uint8 else original
                    processed_norm = processed
                else:
                    original_norm = original
                    processed_norm = processed
            else:
                original_norm = original
                processed_norm = processed
            
            # Resize if shapes don't match
            if original_norm.shape != processed_norm.shape:
                if len(processed_norm.shape) == 2 and len(original_norm.shape) == 3:
                    original_norm = cv2.cvtColor(original_norm, cv2.COLOR_RGB2GRAY) if original_norm.shape[2] == 3 else original_norm[:,:,0]
                elif len(original_norm.shape) != len(processed_norm.shape):
                    return {'error': 'Shape mismatch prevents quality comparison'}
                
                if original_norm.shape[:2] != processed_norm.shape[:2]:
                    processed_norm = cv2.resize(processed_norm, (original_norm.shape[1], original_norm.shape[0]))
            
            # Calculate metrics
            mse = np.mean((original_norm - processed_norm) ** 2)
            
            if mse == 0:
                psnr = float('inf')
            else:
                max_pixel = 1.0 if processed_norm.dtype == np.float32 else 255.0
                psnr = 20 * np.log10(max_pixel / np.sqrt(mse))
            
            # Structural similarity (simplified)
            mean_orig = np.mean(original_norm)
            mean_proc = np.mean(processed_norm)
            var_orig = np.var(original_norm)
            var_proc = np.var(processed_norm)
            cov = np.mean((original_norm - mean_orig) * (processed_norm - mean_proc))
            
            c1 = 0.01 ** 2
            c2 = 0.03 ** 2
            
            ssim = ((2 * mean_orig * mean_proc + c1) * (2 * cov + c2)) / \
                   ((mean_orig ** 2 + mean_proc ** 2 + c1) * (var_orig + var_proc + c2))
            
            return {
                'mse': float(mse),
                'psnr': float(psnr),
                'ssim': float(ssim),
                'quality_assessment': 'high' if psnr > 30 else 'medium' if psnr > 20 else 'low'
            }
            
        except Exception as e:
            return {'error': f'Quality metrics calculation failed: {str(e)}'}
    
    def batch_process(self, image_list: List[Union[str, np.ndarray]], **kwargs) -> Dict[str, Any]:
        """
        Process multiple images in batch.
        
        Args:
            image_list: List of image paths or image arrays
            **kwargs: Processing parameters
            
        Returns:
            Dict with batch processing results
        """
        try:
            results = []
            successful_count = 0
            failed_count = 0
            
            for i, image_source in enumerate(image_list):
                if isinstance(image_source, str):
                    result = self.execute(image_path=image_source, **kwargs)
                else:
                    result = self.execute(image_data=image_source, **kwargs)
                
                result['batch_index'] = i
                results.append(result)
                
                if result['success']:
                    successful_count += 1
                else:
                    failed_count += 1
            
            return {
                'success': True,
                'module': self.name,
                'batch_size': len(image_list),
                'successful_count': successful_count,
                'failed_count': failed_count,
                'success_rate': successful_count / len(image_list) if image_list else 0,
                'results': results,
                'batch_metrics': {
                    'avg_processing_time': 'not_tracked',
                    'total_operations': len(kwargs.get('operations', [])) * len(image_list)
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Batch processing failed: {str(e)}',
                'module': self.name
            }