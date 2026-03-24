"""
File Loaders Module

Specialized loaders for different file types with error handling and metadata preservation.
"""

import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, List, Optional, Union, Any
from dataclasses import dataclass
import mimetypes
import json

# Document loading
try:
    import fitz  # PyMuPDF
    HAS_PYMUPDF = True
except ImportError:
    HAS_PYMUPDF = False

from PIL import Image
import cv2
import numpy as np

logger = logging.getLogger(__name__)


@dataclass
class LoadedContent:
    """Container for loaded file content."""
    
    # Source information
    file_path: str
    file_type: str
    loader_used: str
    
    # Content
    text_content: str = ""
    binary_content: Optional[bytes] = None
    structured_data: Optional[Dict] = None
    
    # Metadata
    metadata: Dict[str, Any] = None
    extraction_info: Dict[str, Any] = None
    
    # Processing results
    success: bool = True
    error_message: Optional[str] = None
    confidence_score: Optional[float] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        if self.extraction_info is None:
            self.extraction_info = {}


class BaseLoader(ABC):
    """Abstract base class for file loaders."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.supported_extensions: List[str] = []
        self.supported_mime_types: List[str] = []
    
    @abstractmethod
    def can_load(self, file_path: Path) -> bool:
        """Check if this loader can handle the file."""
        pass
    
    @abstractmethod
    def load(self, file_path: Path) -> LoadedContent:
        """Load content from file."""
        pass
    
    def _create_error_result(self, file_path: Path, error: str) -> LoadedContent:
        """Create a LoadedContent object for errors."""
        return LoadedContent(
            file_path=str(file_path),
            file_type=file_path.suffix.lower(),
            loader_used=self.__class__.__name__,
            success=False,
            error_message=error
        )


class TextLoader(BaseLoader):
    """Loader for plain text files."""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.supported_extensions = ['.txt', '.md', '.rst', '.log']
        self.encoding = self.config.get('encoding', 'utf-8')
        self.fallback_encodings = ['utf-8', 'latin-1', 'cp1252', 'ascii']
    
    def can_load(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in self.supported_extensions
    
    def load(self, file_path: Path) -> LoadedContent:
        """Load text file with encoding detection."""
        try:
            # Try primary encoding first
            try:
                with open(file_path, 'r', encoding=self.encoding) as f:
                    content = f.read()
                used_encoding = self.encoding
            except UnicodeDecodeError:
                # Try fallback encodings
                content = None
                used_encoding = None
                
                for encoding in self.fallback_encodings:
                    try:
                        with open(file_path, 'r', encoding=encoding) as f:
                            content = f.read()
                        used_encoding = encoding
                        break
                    except UnicodeDecodeError:
                        continue
                
                if content is None:
                    raise ValueError("Could not decode file with any supported encoding")
            
            return LoadedContent(
                file_path=str(file_path),
                file_type="text",
                loader_used="TextLoader",
                text_content=content,
                metadata={
                    'character_count': len(content),
                    'line_count': content.count('\n') + 1,
                    'encoding_used': used_encoding
                },
                extraction_info={
                    'encoding_detected': used_encoding,
                    'file_size_bytes': file_path.stat().st_size
                }
            )
            
        except Exception as e:
            logger.error(f"Error loading text file {file_path}: {e}")
            return self._create_error_result(file_path, str(e))


class CodeLoader(BaseLoader):
    """Loader for source code files."""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.supported_extensions = [
            '.py', '.js', '.ts', '.java', '.cpp', '.c', '.h', '.cs',
            '.php', '.rb', '.go', '.rs', '.swift', '.kt', '.scala',
            '.html', '.css', '.xml', '.sql', '.sh', '.bat', '.ps1'
        ]
        
        self.language_map = {
            '.py': 'python', '.js': 'javascript', '.ts': 'typescript',
            '.java': 'java', '.cpp': 'cpp', '.c': 'c', '.h': 'c',
            '.cs': 'csharp', '.php': 'php', '.rb': 'ruby', '.go': 'go',
            '.rs': 'rust', '.swift': 'swift', '.kt': 'kotlin',
            '.html': 'html', '.css': 'css', '.xml': 'xml', '.sql': 'sql'
        }
    
    def can_load(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in self.supported_extensions
    
    def load(self, file_path: Path) -> LoadedContent:
        """Load source code file with syntax information."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            ext = file_path.suffix.lower()
            language = self.language_map.get(ext, 'unknown')
            
            # Basic code analysis
            lines = content.split('\n')
            non_empty_lines = [line for line in lines if line.strip()]
            comment_lines = []
            
            # Simple comment detection
            if language == 'python':
                comment_lines = [line for line in lines if line.strip().startswith('#')]
            elif language in ['javascript', 'java', 'cpp', 'c', 'cs']:
                comment_lines = [line for line in lines 
                               if line.strip().startswith('//') or line.strip().startswith('/*')]
            
            return LoadedContent(
                file_path=str(file_path),
                file_type="code",
                loader_used="CodeLoader",
                text_content=content,
                metadata={
                    'language': language,
                    'total_lines': len(lines),
                    'code_lines': len(non_empty_lines),
                    'comment_lines': len(comment_lines),
                    'character_count': len(content)
                },
                extraction_info={
                    'syntax_detected': language,
                    'estimated_complexity': len(non_empty_lines) / max(len(lines), 1)
                }
            )
            
        except Exception as e:
            logger.error(f"Error loading code file {file_path}: {e}")
            return self._create_error_result(file_path, str(e))


class PDFLoader(BaseLoader):
    """Loader for PDF files using PyMuPDF."""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.supported_extensions = ['.pdf']
        self.extract_images = self.config.get('extract_images', True)
        self.extract_tables = self.config.get('extract_tables', True)
    
    def can_load(self, file_path: Path) -> bool:
        return file_path.suffix.lower() == '.pdf' and HAS_PYMUPDF
    
    def load(self, file_path: Path) -> LoadedContent:
        """Load PDF file with text, images, and metadata extraction."""
        if not HAS_PYMUPDF:
            return self._create_error_result(file_path, "PyMuPDF not available")
        
        try:
            doc = fitz.open(file_path)
            
            # Extract text from all pages
            full_text = ""
            page_texts = []
            images_found = []
            tables_found = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                
                # Extract text
                page_text = page.get_text()
                page_texts.append(page_text)
                full_text += page_text + "\n"
                
                # Extract images if enabled
                if self.extract_images:
                    image_list = page.get_images()
                    for img_index, img in enumerate(image_list):
                        try:
                            xref = img[0]
                            pix = fitz.Pixmap(doc, xref)
                            if pix.n < 5:  # Skip if too many channels
                                images_found.append({
                                    'page': page_num + 1,
                                    'image_index': img_index,
                                    'width': pix.width,
                                    'height': pix.height,
                                    'colorspace': pix.colorspace.name if pix.colorspace else 'unknown'
                                })
                            pix = None  # Free memory
                        except Exception as e:
                            logger.debug(f"Error extracting image from page {page_num}: {e}")
                
                # Basic table detection (look for table-like text patterns)
                if self.extract_tables:
                    lines = page_text.split('\n')
                    for line in lines:
                        # Simple heuristic: lines with multiple spaces or tabs might be tables
                        if '  ' in line or '\t' in line:
                            words = line.split()
                            if len(words) >= 3:  # At least 3 columns
                                tables_found.append({
                                    'page': page_num + 1,
                                    'text': line.strip(),
                                    'column_count': len(words)
                                })
            
            doc.close()
            
            return LoadedContent(
                file_path=str(file_path),
                file_type="pdf",
                loader_used="PDFLoader",
                text_content=full_text,
                structured_data={
                    'pages': page_texts,
                    'images': images_found,
                    'tables': tables_found
                },
                metadata={
                    'page_count': len(page_texts),
                    'character_count': len(full_text),
                    'word_count': len(full_text.split()),
                    'images_found': len(images_found),
                    'potential_tables': len(tables_found)
                },
                extraction_info={
                    'images_extracted': self.extract_images,
                    'tables_detected': self.extract_tables,
                    'text_extraction_method': 'pymupdf'
                }
            )
            
        except Exception as e:
            logger.error(f"Error loading PDF {file_path}: {e}")
            return self._create_error_result(file_path, str(e))


class ImageLoader(BaseLoader):
    """Loader for image files."""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.supported_extensions = [
            '.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.webp'
        ]
        self.extract_exif = self.config.get('extract_exif', True)
    
    def can_load(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in self.supported_extensions
    
    def load(self, file_path: Path) -> LoadedContent:
        """Load image file with metadata extraction."""
        try:
            # Load with PIL for metadata
            with Image.open(file_path) as img:
                # Basic image info
                image_info = {
                    'width': img.width,
                    'height': img.height,
                    'mode': img.mode,
                    'format': img.format,
                    'has_transparency': img.mode in ('RGBA', 'LA') or 'transparency' in img.info
                }
                
                # Extract EXIF data if available and enabled
                exif_data = {}
                if self.extract_exif and hasattr(img, '_getexif') and img._getexif():
                    from PIL.ExifTags import TAGS
                    for tag_id, value in img._getexif().items():
                        tag = TAGS.get(tag_id, tag_id)
                        # Convert complex types to strings for JSON serialization
                        if isinstance(value, (bytes, tuple)):
                            value = str(value)
                        exif_data[tag] = value
                
                # Load as OpenCV image for additional analysis
                cv_image = cv2.imread(str(file_path))
                analysis = {}
                
                if cv_image is not None:
                    # Basic image analysis
                    analysis = {
                        'mean_brightness': float(np.mean(cv_image)),
                        'is_grayscale': len(cv_image.shape) == 2 or (len(cv_image.shape) == 3 and cv_image.shape[2] == 1),
                        'dominant_color_channels': [float(np.mean(cv_image[:, :, i])) for i in range(cv_image.shape[2])] if len(cv_image.shape) == 3 else []
                    }
            
            return LoadedContent(
                file_path=str(file_path),
                file_type="image",
                loader_used="ImageLoader",
                text_content="",  # No text content for images
                structured_data={
                    'image_info': image_info,
                    'exif_data': exif_data,
                    'analysis': analysis
                },
                metadata={
                    'width': image_info['width'],
                    'height': image_info['height'],
                    'format': image_info['format'],
                    'color_mode': image_info['mode'],
                    'file_size_bytes': file_path.stat().st_size,
                    'has_exif': len(exif_data) > 0
                },
                extraction_info={
                    'exif_extracted': self.extract_exif and len(exif_data) > 0,
                    'opencv_analysis': cv_image is not None
                }
            )
            
        except Exception as e:
            logger.error(f"Error loading image {file_path}: {e}")
            return self._create_error_result(file_path, str(e))


class JSONLoader(BaseLoader):
    """Loader for JSON files."""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.supported_extensions = ['.json', '.jsonl']
        self.max_depth = self.config.get('max_depth', 10)
        self.extract_text_fields = self.config.get('extract_text_fields', True)
    
    def can_load(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in self.supported_extensions
    
    def _extract_text_from_json(self, obj: Any, depth: int = 0) -> List[str]:
        """Recursively extract text values from JSON object."""
        if depth > self.max_depth:
            return []
        
        text_values = []
        
        if isinstance(obj, str):
            if len(obj.strip()) > 0:
                text_values.append(obj)
        elif isinstance(obj, dict):
            for value in obj.values():
                text_values.extend(self._extract_text_from_json(value, depth + 1))
        elif isinstance(obj, list):
            for item in obj:
                text_values.extend(self._extract_text_from_json(item, depth + 1))
        
        return text_values
    
    def load(self, file_path: Path) -> LoadedContent:
        """Load JSON file with structure analysis."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                if file_path.suffix.lower() == '.jsonl':
                    # JSON Lines format
                    data = []
                    for line in f:
                        if line.strip():
                            data.append(json.loads(line))
                else:
                    # Regular JSON
                    data = json.load(f)
            
            # Extract text content if enabled
            text_content = ""
            if self.extract_text_fields:
                text_values = self._extract_text_from_json(data)
                text_content = "\n".join(text_values)
            
            # Analyze structure
            def analyze_structure(obj, path="root"):
                """Analyze JSON structure."""
                if isinstance(obj, dict):
                    return {
                        'type': 'object',
                        'keys': list(obj.keys()),
                        'key_count': len(obj),
                        'nested': {k: analyze_structure(v, f"{path}.{k}") for k, v in obj.items() if isinstance(v, (dict, list))}
                    }
                elif isinstance(obj, list):
                    return {
                        'type': 'array',
                        'length': len(obj),
                        'item_types': list(set(type(item).__name__ for item in obj))
                    }
                else:
                    return {'type': type(obj).__name__, 'value': str(obj)[:100]}
            
            structure_analysis = analyze_structure(data)
            
            return LoadedContent(
                file_path=str(file_path),
                file_type="json",
                loader_used="JSONLoader",
                text_content=text_content,
                structured_data={
                    'json_data': data,
                    'structure_analysis': structure_analysis
                },
                metadata={
                    'is_jsonl': file_path.suffix.lower() == '.jsonl',
                    'text_fields_extracted': len(text_content.split('\n')) if text_content else 0,
                    'json_size_kb': len(json.dumps(data)) / 1024,
                    'structure_type': structure_analysis.get('type', 'unknown')
                },
                extraction_info={
                    'text_extraction_enabled': self.extract_text_fields,
                    'max_depth_analyzed': self.max_depth
                }
            )
            
        except Exception as e:
            logger.error(f"Error loading JSON {file_path}: {e}")
            return self._create_error_result(file_path, str(e))


class LoaderManager:
    """Manager for coordinating different file loaders."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.loaders = []
        
        # Initialize loaders
        self._initialize_loaders()
    
    def _initialize_loaders(self):
        """Initialize all available loaders."""
        loader_configs = self.config.get('loaders', {})
        
        # Text and code loaders
        self.loaders.append(TextLoader(loader_configs.get('text', {})))
        self.loaders.append(CodeLoader(loader_configs.get('code', {})))
        
        # JSON loader
        self.loaders.append(JSONLoader(loader_configs.get('json', {})))
        
        # PDF loader (if available)
        if HAS_PYMUPDF:
            self.loaders.append(PDFLoader(loader_configs.get('pdf', {})))
        else:
            logger.warning("PyMuPDF not available, PDF loading disabled")
        
        # Image loader
        self.loaders.append(ImageLoader(loader_configs.get('image', {})))
        
        logger.info(f"Initialized {len(self.loaders)} file loaders")
    
    def get_loader_for_file(self, file_path: Path) -> Optional[BaseLoader]:
        """Get appropriate loader for a file."""
        for loader in self.loaders:
            if loader.can_load(file_path):
                return loader
        return None
    
    def load_file(self, file_path: Path) -> LoadedContent:
        """Load file using appropriate loader."""
        loader = self.get_loader_for_file(file_path)
        
        if loader is None:
            return LoadedContent(
                file_path=str(file_path),
                file_type=file_path.suffix.lower(),
                loader_used="None",
                success=False,
                error_message=f"No loader available for file type: {file_path.suffix}"
            )
        
        return loader.load(file_path)
    
    def get_supported_extensions(self) -> List[str]:
        """Get list of all supported file extensions."""
        extensions = set()
        for loader in self.loaders:
            extensions.update(loader.supported_extensions)
        return sorted(list(extensions))


if __name__ == "__main__":
    # Test the loader system
    import tempfile
    import os
    
    # Create test files
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        
        # Test text file
        text_file = temp_path / "test.txt"
        text_file.write_text("This is a test text file with some content.\nMultiple lines here.")
        
        # Test JSON file
        json_file = temp_path / "test.json"
        json_file.write_text('{"name": "test", "data": ["item1", "item2"], "nested": {"key": "value"}}')
        
        # Test code file
        code_file = temp_path / "test.py"
        code_file.write_text('# Test Python file\nprint("Hello, World!")\n\ndef test_function():\n    return 42')
        
        # Test loader manager
        manager = LoaderManager()
        
        print("🧪 Testing file loaders...")
        print(f"Supported extensions: {manager.get_supported_extensions()}")
        
        for test_file in [text_file, json_file, code_file]:
            print(f"\n📄 Loading {test_file.name}:")
            result = manager.load_file(test_file)
            
            if result.success:
                print(f"  ✅ Success with {result.loader_used}")
                print(f"  📝 Text length: {len(result.text_content)}")
                print(f"  📊 Metadata: {result.metadata}")
            else:
                print(f"  ❌ Failed: {result.error_message}")
        
        print("\n✅ Loader tests complete")