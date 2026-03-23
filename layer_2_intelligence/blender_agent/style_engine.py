# Style Engine
# blender_agent/style_engine.py
#
# Apply visual styles (pixel art, faux 3D, photorealistic) to rendered frames.
# Integrates color quantization, dithering, palette systems from pixel art databanks.

import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

# Optional imports (PIL/sklearn)
try:
    from PIL import Image, ImageDraw, ImageFilter
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    from sklearn.cluster import KMeans
    from sklearn.mixture import BayesianGaussianMixture
    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False

# =============================================================================
# DITHERING MATRICES
# =============================================================================

# Bayer 2x2
BAYER_2X2 = np.array([
    [0, 2],
    [3, 1]
]) / 4.0 - 0.5

# Bayer 4x4
BAYER_4X4 = np.array([
    [0,  8,  2, 10],
    [12, 4, 14,  6],
    [3, 11,  1,  9],
    [15, 7, 13,  5]
]) / 16.0 - 0.5

# Bayer 8x8
BAYER_8X8 = np.array([
    [0,  32, 8,  40, 2,  34, 10, 42],
    [48, 16, 56, 24, 50, 18, 58, 26],
    [12, 44, 4,  36, 14, 46, 6,  38],
    [60, 28, 52, 20, 62, 30, 54, 22],
    [3,  35, 11, 43, 1,  33, 9,  41],
    [51, 19, 59, 27, 49, 17, 57, 25],
    [15, 47, 7,  39, 13, 45, 5,  37],
    [63, 31, 55, 23, 61, 29, 53, 21]
]) / 64.0 - 0.5

# =============================================================================
# PLATFORM PALETTES
# =============================================================================

PLATFORM_PALETTES = {
    "nes": {
        "max_colors": 4,
        "sprite_colors": 3,  # Plus transparent
        "dithering": "none",
        "note": "3 colors + 1 transparent per sprite"
    },
    "snes": {
        "max_colors": 16,
        "sprite_colors": 15,
        "dithering": "none",
        "note": "15 colors + 1 transparent per 8x8 tile"
    },
    "gba": {
        "max_colors": 256,
        "sprite_colors": 256,
        "dithering": "ordered",
        "note": "Full 256-color palette"
    },
    "ps1": {
        "max_colors": 256,
        "sprite_colors": 256,
        "dithering": "none",
        "note": "256 colors with texture affine warping"
    },
    "genesis": {
        "max_colors": 16,
        "sprite_colors": 15,
        "dithering": "none",
        "note": "15 colors + transparent from 512-color palette"
    },
    "tg16": {
        "max_colors": 16,
        "sprite_colors": 15,
        "dithering": "none",
        "note": "Turbo Grafx-16 style"
    },
    "modern": {
        "max_colors": 32,
        "sprite_colors": 32,
        "dithering": "bayer",
        "note": "Modern indie pixel art"
    },
    "2.5d": {
        "max_colors": 64,
        "sprite_colors": 64,
        "dithering": "subtle",
        "note": "Octopath-style HD-2D"
    }
}

# =============================================================================
# STYLE ENGINE CLASS
# =============================================================================

class StyleEngine:
    """
    Apply visual styles to rendered frames.
    
    Styles:
    - Pixel Art (NES/SNES/PS1/GBA/Modern/2.5D)
    - Faux 3D (Pre-rendered, DKC-style)
    - Photorealistic (Raw high-fidelity)
    
    Features:
    - Color quantization (KMeans, BGM)
    - Dithering (Bayer matrix, ordered, Floyd-Steinberg)
    - Outline detection and rendering
    - Platform-accurate palette constraints
    - Palette locking and swapping
    """
    
    def __init__(self, style_config: Dict):
        if not HAS_PIL:
            raise ImportError("PIL (Pillow) is required for StyleEngine")
        
        self.config = style_config
        self.output_type = style_config.get("output_type", "photorealistic")
        self.platform = style_config.get("platform", "modern")
        self.palette_size = style_config.get(
            "palette_size", 
            PLATFORM_PALETTES.get(self.platform, {}).get("max_colors", 16)
        )
        self.dithering = style_config.get("dithering", "none")
        self.resolution = tuple(style_config.get("resolution", [64, 64]))
        self.outline = style_config.get("outline", "none")
        
        # Palette cache
        self.cached_palette = None
        self.palette_lock = style_config.get("palette_lock", False)
    
    def apply_pixel_art(self, capture_result: Dict) -> Dict:
        """
        Apply pixel art processing to all captured frames.
        
        Pipeline:
        1. Downscale to target resolution
        2. Quantize colors to palette
        3. Apply dithering (if enabled)
        4. Add outlines (if enabled)
        5. Save processed frames
        """
        
        processed_frames = []
        
        for frame_data in capture_result.get("frames", []):
            processed_cameras = []
            
            for camera_data in frame_data.get("cameras", []):
                # Load raw render
                raw_path = camera_data.get("render_path")
                if not raw_path or not Path(raw_path).exists():
                    continue
                
                raw_image = np.array(Image.open(raw_path).convert("RGBA"))
                
                # Apply pixel art pipeline
                processed = self._pixelate(raw_image)
                processed = self._quantize_colors(processed)
                
                if self.dithering != "none":
                    processed = self._apply_dithering(processed)
                
                if self.outline != "none":
                    processed = self._add_outline(processed)
                
                # Save processed image
                output_path = raw_path.replace("/raw/", "/styled/").replace("\\raw\\", "\\styled\\")
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                
                # Ensure we maintain alpha channel
                if processed.shape[-1] == 3:
                    alpha = np.ones((*processed.shape[:2], 1), dtype=np.uint8) * 255
                    processed = np.concatenate([processed, alpha], axis=-1)
                
                Image.fromarray(processed).save(output_path)
                
                processed_cameras.append({
                    **camera_data,
                    "styled_path": output_path,
                    "style_params": {
                        "platform": self.platform,
                        "palette_size": self.palette_size,
                        "resolution": self.resolution,
                        "dithering": self.dithering
                    }
                })
            
            processed_frames.append({
                **frame_data,
                "cameras": processed_cameras
            })
        
        return {
            **capture_result,
            "frames": processed_frames,
            "style_applied": "pixel_art",
            "platform": self.platform,
            "palette_size": self.palette_size
        }
    
    def apply_faux_3d(self, capture_result: Dict) -> Dict:
        """
        Apply faux 3D processing (DKC-style pre-rendered sprites).
        
        Similar to pixel art but:
        - Larger palette for smoother gradients
        - Subtle smoothing instead of hard edges
        - Optional film grain
        - Pre-rendered look with depth hints
        """
        
        processed_frames = []
        
        for frame_data in capture_result.get("frames", []):
            processed_cameras = []
            
            for camera_data in frame_data.get("cameras", []):
                raw_path = camera_data.get("render_path")
                if not raw_path or not Path(raw_path).exists():
                    continue
                
                raw_image = np.array(Image.open(raw_path).convert("RGBA"))
                
                # Apply faux 3D pipeline
                processed = self._pixelate(raw_image)
                processed = self._subtle_quantize(processed)
                processed = self._add_smooth_shading(processed)
                
                if self.config.get("add_film_grain", False):
                    processed = self._add_film_grain(processed)
                
                output_path = raw_path.replace("/raw/", "/styled/").replace("\\raw\\", "\\styled\\")
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                Image.fromarray(processed).save(output_path)
                
                processed_cameras.append({
                    **camera_data,
                    "styled_path": output_path,
                    "style_params": {
                        "type": "faux_3d",
                        "resolution": self.resolution
                    }
                })
            
            processed_frames.append({
                **frame_data,
                "cameras": processed_cameras
            })
        
        return {
            **capture_result,
            "frames": processed_frames,
            "style_applied": "faux_3d"
        }
    
    # =========================================================================
    # CORE PROCESSING METHODS
    # =========================================================================
    
    def _pixelate(self, image: np.ndarray) -> np.ndarray:
        """Downscale image to target pixel resolution"""
        
        h, w = image.shape[:2]
        target_w, target_h = self.resolution
        
        # Use PIL for high-quality downscaling
        img_pil = Image.fromarray(image)
        
        # Use NEAREST for crisp pixel art
        img_small = img_pil.resize((target_w, target_h), Image.NEAREST)
        
        return np.array(img_small)
    
    def _quantize_colors(self, image: np.ndarray) -> np.ndarray:
        """Quantize colors to limited palette using KMeans clustering"""
        
        if not HAS_SKLEARN:
            # Fallback: simple color reduction without sklearn
            return self._simple_quantize(image)
        
        # Handle RGBA vs RGB
        has_alpha = image.shape[-1] == 4
        if has_alpha:
            rgb = image[:, :, :3]
            alpha = image[:, :, 3:]
        else:
            rgb = image
            alpha = None
        
        h, w, c = rgb.shape
        pixels = rgb.reshape(-1, 3).astype(np.float32)
        
        # Filter out transparent pixels for clustering
        if alpha is not None:
            alpha_flat = alpha.reshape(-1)
            opaque_mask = alpha_flat > 128
            opaque_pixels = pixels[opaque_mask]
        else:
            opaque_pixels = pixels
        
        if len(opaque_pixels) < self.palette_size:
            # Not enough pixels to quantize
            return image
        
        # Use cached palette if locked
        if self.palette_lock and self.cached_palette is not None:
            palette = self.cached_palette
        else:
            # Cluster colors
            kmeans = KMeans(
                n_clusters=min(self.palette_size, len(opaque_pixels)),
                random_state=42,
                n_init=10,
                max_iter=100
            )
            kmeans.fit(opaque_pixels)
            palette = kmeans.cluster_centers_
            
            if self.palette_lock:
                self.cached_palette = palette
        
        # Map all pixels to nearest palette color
        kmeans_full = KMeans(n_clusters=len(palette), init=palette, n_init=1, max_iter=1)
        kmeans_full.fit(palette)  # Fit to palette centers
        
        labels = kmeans_full.predict(pixels)
        quantized_rgb = palette[labels].reshape(h, w, 3).astype(np.uint8)
        
        # Restore alpha
        if has_alpha:
            quantized = np.concatenate([quantized_rgb, alpha], axis=-1)
        else:
            quantized = quantized_rgb
        
        return quantized.astype(np.uint8)
    
    def _simple_quantize(self, image: np.ndarray) -> np.ndarray:
        """Simple color quantization without sklearn"""
        
        # Reduce color depth by bit shifting
        levels = int(np.ceil(np.log2(self.palette_size)))
        shift = 8 - levels
        
        quantized = (image >> shift) << shift
        return quantized.astype(np.uint8)
    
    def _subtle_quantize(self, image: np.ndarray) -> np.ndarray:
        """Less aggressive quantization for faux 3D look"""
        
        # Use larger palette for smoother gradients
        original_palette = self.palette_size
        self.palette_size = min(128, self.palette_size * 2)
        
        result = self._quantize_colors(image)
        
        self.palette_size = original_palette
        return result
    
    def _apply_dithering(self, image: np.ndarray) -> np.ndarray:
        """Apply dithering pattern to image"""
        
        if self.dithering == "bayer":
            return self._bayer_dither(image)
        elif self.dithering == "ordered":
            return self._ordered_dither(image)
        elif self.dithering == "floyd_steinberg":
            return self._floyd_steinberg_dither(image)
        else:
            return image
    
    def _bayer_dither(self, image: np.ndarray) -> np.ndarray:
        """Apply Bayer matrix dithering"""
        
        h, w = image.shape[:2]
        has_alpha = image.shape[-1] == 4
        
        # Select appropriate Bayer matrix
        if self.resolution[0] <= 32:
            bayer = BAYER_2X2
        elif self.resolution[0] <= 64:
            bayer = BAYER_4X4
        else:
            bayer = BAYER_8X8
        
        # Tile dither matrix
        bh, bw = bayer.shape
        dither = np.tile(bayer, (h // bh + 1, w // bw + 1))[:h, :w]
        
        # Apply dither threshold to RGB channels
        if has_alpha:
            rgb = image[:, :, :3].astype(np.float32)
            alpha = image[:, :, 3]
        else:
            rgb = image.astype(np.float32)
        
        # Dither strength based on palette size
        strength = 256.0 / self.palette_size
        
        for c in range(3):
            rgb[:, :, c] += dither * strength
        
        rgb = np.clip(rgb, 0, 255).astype(np.uint8)
        
        # Re-quantize after dithering
        if has_alpha:
            dithered = np.concatenate([rgb, alpha[:, :, np.newaxis]], axis=-1)
        else:
            dithered = rgb
        
        return dithered
    
    def _ordered_dither(self, image: np.ndarray) -> np.ndarray:
        """Apply ordered dithering (similar to Bayer but different pattern)"""
        return self._bayer_dither(image)  # Use same implementation
    
    def _floyd_steinberg_dither(self, image: np.ndarray) -> np.ndarray:
        """Apply Floyd-Steinberg error diffusion dithering"""
        
        h, w = image.shape[:2]
        has_alpha = image.shape[-1] == 4
        
        if has_alpha:
            rgb = image[:, :, :3].astype(np.float32)
            alpha = image[:, :, 3]
        else:
            rgb = image.astype(np.float32)
        
        # Error diffusion kernel
        # Floyd-Steinberg:
        #       X   7/16
        # 3/16  5/16  1/16
        
        for y in range(h):
            for x in range(w):
                old_pixel = rgb[y, x].copy()
                
                # Quantize to nearest palette color
                levels = int(np.ceil(np.log2(self.palette_size)))
                shift = 8 - levels
                new_pixel = ((old_pixel / 255 * (2**levels - 1)).round() / (2**levels - 1) * 255)
                rgb[y, x] = new_pixel
                
                error = old_pixel - new_pixel
                
                # Distribute error to neighbors
                if x + 1 < w:
                    rgb[y, x + 1] += error * 7 / 16
                if y + 1 < h:
                    if x > 0:
                        rgb[y + 1, x - 1] += error * 3 / 16
                    rgb[y + 1, x] += error * 5 / 16
                    if x + 1 < w:
                        rgb[y + 1, x + 1] += error * 1 / 16
        
        rgb = np.clip(rgb, 0, 255).astype(np.uint8)
        
        if has_alpha:
            return np.concatenate([rgb, alpha[:, :, np.newaxis]], axis=-1)
        return rgb
    
    def _add_outline(self, image: np.ndarray) -> np.ndarray:
        """Add pixel outline to sprites"""
        
        h, w = image.shape[:2]
        has_alpha = image.shape[-1] == 4
        
        if not has_alpha:
            # No alpha = no outline possible
            return image
        
        # Get alpha channel
        alpha = image[:, :, 3]
        
        # Find edges (alpha boundary)
        edge_mask = np.zeros((h, w), dtype=bool)
        
        for y in range(h):
            for x in range(w):
                if alpha[y, x] > 128:  # Opaque pixel
                    # Check neighbors
                    for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < h and 0 <= nx < w:
                            if alpha[ny, nx] < 128:  # Transparent neighbor
                                edge_mask[y, x] = True
                                break
                        else:
                            edge_mask[y, x] = True
                            break
        
        # Apply outline color
        result = image.copy()
        
        if self.outline == "black":
            outline_color = [0, 0, 0, 255]
        elif self.outline == "colored":
            # Use darker version of average edge color
            edge_pixels = image[edge_mask][:, :3]
            if len(edge_pixels) > 0:
                avg = edge_pixels.mean(axis=0) * 0.5
                outline_color = [int(avg[0]), int(avg[1]), int(avg[2]), 255]
            else:
                outline_color = [0, 0, 0, 255]
        elif self.outline == "selective":
            # Only add outline where contrast is low
            outline_color = None
        else:
            return image
        
        if outline_color:
            result[edge_mask] = outline_color
        
        return result
    
    def _add_smooth_shading(self, image: np.ndarray) -> np.ndarray:
        """Add subtle smooth shading for faux 3D look"""
        
        # Apply subtle blur for pre-rendered look
        img_pil = Image.fromarray(image)
        
        # Very subtle smoothing
        img_smooth = img_pil.filter(ImageFilter.GaussianBlur(radius=0.3))
        
        return np.array(img_smooth)
    
    def _add_film_grain(self, image: np.ndarray, strength: float = 0.05) -> np.ndarray:
        """Add film grain effect"""
        
        h, w = image.shape[:2]
        has_alpha = image.shape[-1] == 4
        
        # Generate noise
        noise = np.random.normal(0, strength * 255, (h, w, 3))
        
        if has_alpha:
            rgb = image[:, :, :3].astype(np.float32)
            alpha = image[:, :, 3]
        else:
            rgb = image.astype(np.float32)
        
        rgb += noise
        rgb = np.clip(rgb, 0, 255).astype(np.uint8)
        
        if has_alpha:
            return np.concatenate([rgb, alpha[:, :, np.newaxis]], axis=-1)
        return rgb
    
    # =========================================================================
    # PALETTE MANAGEMENT
    # =========================================================================
    
    def set_palette(self, palette: np.ndarray):
        """Set custom palette for quantization"""
        self.cached_palette = palette.astype(np.float32)
        self.palette_lock = True
    
    def extract_palette(self, image: np.ndarray, num_colors: int = None) -> np.ndarray:
        """Extract palette from image"""
        
        if num_colors is None:
            num_colors = self.palette_size
        
        if not HAS_SKLEARN:
            return None
        
        h, w, c = image.shape[:3]
        pixels = image[:, :, :3].reshape(-1, 3).astype(np.float32)
        
        kmeans = KMeans(n_clusters=num_colors, random_state=42, n_init=10)
        kmeans.fit(pixels)
        
        return kmeans.cluster_centers_.astype(np.uint8)
    
    def get_platform_constraints(self, platform: str = None) -> Dict:
        """Get platform-specific constraints"""
        if platform is None:
            platform = self.platform
        return PLATFORM_PALETTES.get(platform, PLATFORM_PALETTES["modern"])
