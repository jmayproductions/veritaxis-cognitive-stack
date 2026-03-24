"""
Test Fixtures for Multimodal Integration Tests

Provides realistic mock data for testing multimodal components.
"""

import io
from PIL import Image
import numpy as np


def create_test_image(width: int = 100, height: int = 100, format: str = "PNG") -> bytes:
    """
    Create a valid test image in specified format.
    
    Args:
        width: Image width in pixels
        height: Image height in pixels
        format: Image format (PNG, JPEG, etc.)
    
    Returns:
        bytes: Valid image data
    """
    # Create a simple colored image
    img_array = np.zeros((height, width, 3), dtype=np.uint8)
    
    # Add some color patterns (red gradient)
    for y in range(height):
        for x in range(width):
            img_array[y, x] = [
                int(255 * x / width),  # Red channel gradient
                int(255 * y / height),  # Green channel gradient
                128  # Blue constant
            ]
    
    # Convert to PIL Image
    img = Image.fromarray(img_array, mode='RGB')
    
    # Save to bytes
    buffer = io.BytesIO()
    img.save(buffer, format=format)
    return buffer.getvalue()


def create_test_audio(duration_ms: int = 1000, sample_rate: int = 44100) -> bytes:
    """
    Create a valid test audio file (WAV format).
    
    Args:
        duration_ms: Duration in milliseconds
        sample_rate: Sample rate in Hz
    
    Returns:
        bytes: Valid WAV audio data
    """
    import struct
    import math
    
    # Calculate number of samples
    num_samples = int(sample_rate * duration_ms / 1000)
    
    # Generate a simple sine wave (440 Hz - A note)
    frequency = 440.0
    samples = []
    for i in range(num_samples):
        sample = math.sin(2 * math.pi * frequency * i / sample_rate)
        # Convert to 16-bit integer
        sample_int = int(sample * 32767)
        samples.append(sample_int)
    
    # Create WAV file in memory
    buffer = io.BytesIO()
    
    # WAV header
    buffer.write(b'RIFF')
    buffer.write(struct.pack('<I', 36 + num_samples * 2))  # File size - 8
    buffer.write(b'WAVE')
    
    # Format chunk
    buffer.write(b'fmt ')
    buffer.write(struct.pack('<I', 16))  # Chunk size
    buffer.write(struct.pack('<H', 1))   # Audio format (1 = PCM)
    buffer.write(struct.pack('<H', 1))   # Number of channels (1 = mono)
    buffer.write(struct.pack('<I', sample_rate))  # Sample rate
    buffer.write(struct.pack('<I', sample_rate * 2))  # Byte rate
    buffer.write(struct.pack('<H', 2))   # Block align
    buffer.write(struct.pack('<H', 16))  # Bits per sample
    
    # Data chunk
    buffer.write(b'data')
    buffer.write(struct.pack('<I', num_samples * 2))  # Data size
    for sample in samples:
        buffer.write(struct.pack('<h', sample))
    
    return buffer.getvalue()


def create_test_video(width: int = 320, height: int = 240, num_frames: int = 10) -> bytes:
    """
    Create a minimal valid video file (simplified MP4-like structure).
    
    Note: This creates a very basic structure. For full video testing,
    consider using libraries like moviepy or opencv.
    
    Args:
        width: Video width
        height: Video height
        num_frames: Number of frames
    
    Returns:
        bytes: Basic video-like data structure
    """
    # For testing purposes, create a simple binary structure
    # that mimics video metadata
    
    buffer = io.BytesIO()
    
    # Minimal MP4-like header (ftyp box)
    buffer.write(b'\x00\x00\x00\x20')  # Box size
    buffer.write(b'ftyp')              # Box type
    buffer.write(b'isom')              # Major brand
    buffer.write(b'\x00\x00\x02\x00')  # Minor version
    buffer.write(b'isomiso2mp41')     # Compatible brands
    
    # Metadata
    buffer.write(b'\x00\x00\x00\x40')  # Box size
    buffer.write(b'moov')              # Movie box
    
    # Add some frame data (simplified)
    for i in range(num_frames):
        # Each "frame" is a small image
        frame_data = create_test_image(width, height, "JPEG")
        # Write frame marker and data
        buffer.write(b'\x00\x00')
        buffer.write(frame_data[:100])  # Truncated for testing
    
    return buffer.getvalue()


def create_test_text() -> str:
    """
    Create test text content.
    
    Returns:
        str: Test text
    """
    return """
    This is a test document for multimodal processing.
    It contains multiple sentences and paragraphs.
    
    The content should be suitable for:
    - Text analysis
    - Embedding generation
    - Semantic search
    - Content understanding
    
    Additional information may include technical terms,
    entities like organizations, and various concepts.
    """


# Pytest fixtures
import pytest


@pytest.fixture
def test_image_png():
    """Fixture providing a valid PNG image."""
    return create_test_image(100, 100, "PNG")


@pytest.fixture
def test_image_jpeg():
    """Fixture providing a valid JPEG image."""
    return create_test_image(200, 150, "JPEG")


@pytest.fixture
def test_audio_wav():
    """Fixture providing a valid WAV audio file."""
    return create_test_audio(duration_ms=500)


@pytest.fixture
def test_video():
    """Fixture providing test video data."""
    return create_test_video(320, 240, 5)


@pytest.fixture
def test_text():
    """Fixture providing test text content."""
    return create_test_text()


# Additional helper fixtures

@pytest.fixture
def large_test_image():
    """Fixture providing a larger test image."""
    return create_test_image(1920, 1080, "PNG")


@pytest.fixture
def long_audio():
    """Fixture providing longer audio."""
    return create_test_audio(duration_ms=5000)
