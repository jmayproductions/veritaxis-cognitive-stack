# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Snapshot Compressor
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import json
import zlib
import base64
from dataclasses import dataclass
from typing import Any, Dict, Optional
from enum import Enum


class CompressionMethod(str, Enum):
    """Compression methods."""
    NONE = "none"
    ZLIB = "zlib"
    GZIP = "gzip"


@dataclass
class CompressionResult:
    """Result of compression."""
    success: bool
    original_size: int
    compressed_size: int
    method: CompressionMethod
    data: bytes
    ratio: float = 0.0


class SnapshotCompressor:
    """
    Compresses snapshots for storage.
    
    Provides:
    - Multiple compression methods
    - Automatic method selection
    - Compression statistics
    """
    
    def __init__(self, default_method: CompressionMethod = CompressionMethod.ZLIB):
        self._default_method = default_method
        self._compression_level = 6
    
    def compress(
        self,
        data: Dict[str, Any],
        method: Optional[CompressionMethod] = None,
    ) -> CompressionResult:
        """Compress data."""
        method = method or self._default_method
        
        # Serialize to JSON
        json_str = json.dumps(data, sort_keys=True, default=str)
        original_bytes = json_str.encode('utf-8')
        original_size = len(original_bytes)
        
        try:
            if method == CompressionMethod.NONE:
                compressed = original_bytes
            elif method == CompressionMethod.ZLIB:
                compressed = zlib.compress(original_bytes, self._compression_level)
            elif method == CompressionMethod.GZIP:
                import gzip
                compressed = gzip.compress(original_bytes, compresslevel=self._compression_level)
            else:
                compressed = original_bytes
            
            compressed_size = len(compressed)
            ratio = 1.0 - (compressed_size / original_size) if original_size > 0 else 0.0
            
            return CompressionResult(
                success=True,
                original_size=original_size,
                compressed_size=compressed_size,
                method=method,
                data=compressed,
                ratio=ratio,
            )
            
        except Exception as e:
            return CompressionResult(
                success=False,
                original_size=original_size,
                compressed_size=0,
                method=method,
                data=b"",
                ratio=0.0,
            )
    
    def decompress(
        self,
        data: bytes,
        method: CompressionMethod,
    ) -> Dict[str, Any]:
        """Decompress data."""
        if method == CompressionMethod.NONE:
            decompressed = data
        elif method == CompressionMethod.ZLIB:
            decompressed = zlib.decompress(data)
        elif method == CompressionMethod.GZIP:
            import gzip
            decompressed = gzip.decompress(data)
        else:
            decompressed = data
        
        return json.loads(decompressed.decode('utf-8'))
    
    def compress_to_string(
        self,
        data: Dict[str, Any],
        method: Optional[CompressionMethod] = None,
    ) -> str:
        """Compress and encode to base64 string."""
        result = self.compress(data, method)
        if result.success:
            return base64.b64encode(result.data).decode('utf-8')
        raise RuntimeError("Compression failed")
    
    def decompress_from_string(
        self,
        data: str,
        method: CompressionMethod,
    ) -> Dict[str, Any]:
        """Decompress from base64 string."""
        raw = base64.b64decode(data)
        return self.decompress(raw, method)
    
    def estimate_compression_ratio(
        self,
        data: Dict[str, Any],
    ) -> Dict[str, float]:
        """Estimate compression ratio for each method."""
        ratios = {}
        
        for method in CompressionMethod:
            result = self.compress(data, method)
            if result.success:
                ratios[method.value] = result.ratio
        
        return ratios
    
    def auto_compress(
        self,
        data: Dict[str, Any],
    ) -> CompressionResult:
        """Automatically choose best compression method."""
        best_result = None
        
        for method in [CompressionMethod.ZLIB, CompressionMethod.GZIP]:
            result = self.compress(data, method)
            if result.success:
                if best_result is None or result.ratio > best_result.ratio:
                    best_result = result
        
        return best_result or self.compress(data, CompressionMethod.NONE)
    
    def set_compression_level(self, level: int) -> None:
        """Set compression level (1-9)."""
        self._compression_level = max(1, min(9, level))
    
    def set_default_method(self, method: CompressionMethod) -> None:
        """Set default compression method."""
        self._default_method = method
    
    @property
    def compression_level(self) -> int:
        return self._compression_level
    
    @property
    def default_method(self) -> CompressionMethod:
        return self._default_method
