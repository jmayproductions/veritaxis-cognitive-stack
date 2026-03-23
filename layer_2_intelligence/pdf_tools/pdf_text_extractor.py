"""
PDF Text Extraction Tool
Extracts text content from PDF files for analysis and processing.
"""

import os
import sys
from pathlib import Path
try:
    import pymupdf as fitz  # PyMuPDF
except ImportError:
    try:
        import fitz  # Alternative import
    except ImportError:
        fitz = None
try:
    import pdfplumber
except ImportError:
    pdfplumber = None
try:
    import PyPDF2
except ImportError:
    PyPDF2 = None
from typing import List, Dict, Optional, Union
import json
import re
from datetime import datetime

class PDFTextExtractor:
    """Advanced PDF text extraction with multiple backends"""
    
    def __init__(self):
        self.extraction_methods = ['pymupdf', 'pdfplumber', 'pypdf2']
        
    def extract_text_pymupdf(self, pdf_path: str) -> Dict[str, any]:
        """Extract text using PyMuPDF (fitz)"""
        if fitz is None:
            return {'error': "PyMuPDF not available"}
            
        try:
            doc = fitz.open(pdf_path)
            
            extracted_data = {
                'method': 'pymupdf',
                'total_pages': len(doc),
                'metadata': doc.metadata,
                'pages': [],
                'full_text': '',
                'extraction_time': datetime.now().isoformat()
            }
            
            full_text = []
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text = page.get_text()
                
                page_data = {
                    'page_number': page_num + 1,
                    'text': text,
                    'char_count': len(text),
                    'word_count': len(text.split()) if text else 0
                }
                
                extracted_data['pages'].append(page_data)
                full_text.append(text)
                
                # Progress indicator for large PDFs
                if (page_num + 1) % 50 == 0:
                    print(f"Processed {page_num + 1}/{len(doc)} pages...")
            
            extracted_data['full_text'] = '\n'.join(full_text)
            doc.close()
            
            return extracted_data
            
        except Exception as e:
            return {'error': f"PyMuPDF extraction failed: {str(e)}"}
    
    def extract_text_pdfplumber(self, pdf_path: str) -> Dict[str, any]:
        """Extract text using pdfplumber"""
        if pdfplumber is None:
            return {'error': "pdfplumber not available"}
            
        try:
            with pdfplumber.open(pdf_path) as pdf:
                extracted_data = {
                    'method': 'pdfplumber',
                    'total_pages': len(pdf.pages),
                    'metadata': pdf.metadata,
                    'pages': [],
                    'full_text': '',
                    'extraction_time': datetime.now().isoformat()
                }
                
                full_text = []
                
                for page_num, page in enumerate(pdf.pages):
                    text = page.extract_text() or ""
                    
                    page_data = {
                        'page_number': page_num + 1,
                        'text': text,
                        'char_count': len(text),
                        'word_count': len(text.split()) if text else 0
                    }
                    
                    extracted_data['pages'].append(page_data)
                    full_text.append(text)
                    
                    # Progress indicator
                    if (page_num + 1) % 50 == 0:
                        print(f"Processed {page_num + 1}/{len(pdf.pages)} pages...")
                
                extracted_data['full_text'] = '\n'.join(full_text)
                
                return extracted_data
                
        except Exception as e:
            return {'error': f"pdfplumber extraction failed: {str(e)}"}
    
    def extract_text_pypdf2(self, pdf_path: str) -> Dict[str, any]:
        """Extract text using PyPDF2"""
        if PyPDF2 is None:
            return {'error': "PyPDF2 not available"}
            
        try:
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                
                extracted_data = {
                    'method': 'pypdf2',
                    'total_pages': len(reader.pages),
                    'metadata': reader.metadata if hasattr(reader, 'metadata') else {},
                    'pages': [],
                    'full_text': '',
                    'extraction_time': datetime.now().isoformat()
                }
                
                full_text = []
                
                for page_num, page in enumerate(reader.pages):
                    text = page.extract_text()
                    
                    page_data = {
                        'page_number': page_num + 1,
                        'text': text,
                        'char_count': len(text),
                        'word_count': len(text.split()) if text else 0
                    }
                    
                    extracted_data['pages'].append(page_data)
                    full_text.append(text)
                    
                    # Progress indicator
                    if (page_num + 1) % 50 == 0:
                        print(f"Processed {page_num + 1}/{len(reader.pages)} pages...")
                
                extracted_data['full_text'] = '\n'.join(full_text)
                
                return extracted_data
                
        except Exception as e:
            return {'error': f"PyPDF2 extraction failed: {str(e)}"}
    
    def extract_text(self, pdf_path: str, method: str = 'auto') -> Dict[str, any]:
        """Extract text using specified method or auto-select best method"""
        
        if not os.path.exists(pdf_path):
            return {'error': f"PDF file not found: {pdf_path}"}
        
        print(f"Extracting text from: {pdf_path}")
        print(f"File size: {os.path.getsize(pdf_path) / (1024*1024):.2f} MB")
        
        if method == 'auto':
            # Try methods in order of preference
            for method_name in self.extraction_methods:
                print(f"\nTrying extraction method: {method_name}")
                result = self._extract_with_method(pdf_path, method_name)
                
                if 'error' not in result:
                    print(f"✓ Successfully extracted with {method_name}")
                    return result
                else:
                    print(f"✗ {method_name} failed: {result['error']}")
            
            return {'error': "All extraction methods failed"}
        
        else:
            return self._extract_with_method(pdf_path, method)
    
    def _extract_with_method(self, pdf_path: str, method: str) -> Dict[str, any]:
        """Extract text using specific method"""
        if method == 'pymupdf':
            return self.extract_text_pymupdf(pdf_path)
        elif method == 'pdfplumber':
            return self.extract_text_pdfplumber(pdf_path)
        elif method == 'pypdf2':
            return self.extract_text_pypdf2(pdf_path)
        else:
            return {'error': f"Unknown extraction method: {method}"}
    
    def save_extracted_text(self, extracted_data: Dict[str, any], 
                           output_path: Optional[str] = None) -> str:
        """Save extracted text to file"""
        
        if 'error' in extracted_data:
            print(f"Cannot save - extraction error: {extracted_data['error']}")
            return ""
        
        if output_path is None:
            output_path = "extracted_text.txt"
        
        # Save full text
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f"PDF Text Extraction Results\n")
            f.write(f"Method: {extracted_data['method']}\n")
            f.write(f"Total Pages: {extracted_data['total_pages']}\n")
            f.write(f"Extraction Time: {extracted_data['extraction_time']}\n")
            f.write(f"Total Characters: {len(extracted_data['full_text'])}\n")
            f.write(f"Total Words: {len(extracted_data['full_text'].split())}\n")
            f.write("=" * 80 + "\n\n")
            f.write(extracted_data['full_text'])
        
        # Save metadata and page info
        metadata_path = output_path.replace('.txt', '_metadata.json')
        metadata = {
            'method': extracted_data['method'],
            'total_pages': extracted_data['total_pages'],
            'metadata': extracted_data['metadata'],
            'extraction_time': extracted_data['extraction_time'],
            'page_summary': [
                {
                    'page_number': page['page_number'],
                    'char_count': page['char_count'],
                    'word_count': page['word_count']
                }
                for page in extracted_data['pages']
            ]
        }
        
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"✓ Extracted text saved to: {output_path}")
        print(f"✓ Metadata saved to: {metadata_path}")
        
        return output_path
    
    def analyze_content(self, extracted_data: Dict[str, any]) -> Dict[str, any]:
        """Analyze extracted content for key topics and structure"""
        
        if 'error' in extracted_data:
            return extracted_data
        
        full_text = extracted_data['full_text'].lower()
        
        # Computer vision and ML keywords to look for
        cv_keywords = {
            'neural_networks': ['neural network', 'cnn', 'convolutional', 'deep learning', 'backpropagation'],
            'computer_vision': ['computer vision', 'image processing', 'object detection', 'segmentation', 'classification'],
            'pytorch': ['pytorch', 'torch', 'torchvision', 'tensor', 'autograd'],
            'architectures': ['resnet', 'vgg', 'alexnet', 'inception', 'efficientnet', 'transformer', 'vit'],
            'techniques': ['transfer learning', 'data augmentation', 'batch normalization', 'dropout', 'regularization'],
            'applications': ['face recognition', 'medical imaging', 'autonomous driving', 'ocr', 'gan', 'style transfer'],
            'optimization': ['adam', 'sgd', 'learning rate', 'optimizer', 'gradient descent'],
            'deployment': ['onnx', 'tensorrt', 'mobile', 'edge computing', 'quantization'],
            # Vision-Language specific keywords for Zhou K. paper
            'vision_language': ['vision-language', 'multimodal', 'clip', 'blip', 'llava', 'gpt-4v', 'flamingo'],
            'pre_training': ['pre-training', 'self-supervised', 'contrastive learning', 'masked language modeling'],
            'prompting': ['prompting', 'prompt engineering', 'few-shot', 'zero-shot', 'in-context learning'],
            'applications_vlm': ['image captioning', 'visual question answering', 'visual reasoning', 'instruction following'],
            'architectures_vlm': ['encoder-decoder', 'cross-attention', 'fusion', 'alignment', 'adapter'],
            'evaluation': ['benchmark', 'evaluation', 'metrics', 'performance', 'robustness']
        }
        
        keyword_analysis = {}
        for category, keywords in cv_keywords.items():
            keyword_analysis[category] = {
                'found_keywords': [],
                'count': 0
            }
            
            for keyword in keywords:
                count = full_text.count(keyword)
                if count > 0:
                    keyword_analysis[category]['found_keywords'].append({
                        'keyword': keyword,
                        'count': count
                    })
                    keyword_analysis[category]['count'] += count
        
        # Find chapter/section structure
        chapters = []
        lines = extracted_data['full_text'].split('\n')
        
        for i, line in enumerate(lines):
            line_clean = line.strip()
            # Look for chapter patterns
            if (re.match(r'^Chapter \d+', line_clean, re.IGNORECASE) or
                re.match(r'^\d+\.?\s+[A-Z]', line_clean) or
                (len(line_clean) < 100 and line_clean.isupper() and len(line_clean) > 10)):
                chapters.append({
                    'line_number': i + 1,
                    'title': line_clean,
                    'page_estimate': i // 50  # Rough page estimate
                })
        
        analysis = {
            'total_characters': len(extracted_data['full_text']),
            'total_words': len(extracted_data['full_text'].split()),
            'keyword_analysis': keyword_analysis,
            'detected_chapters': chapters,
            'analysis_time': datetime.now().isoformat()
        }
        
        return analysis


def main():
    """Main function to extract PDF text"""
    
    # Define the PDF path - Zhou K. paper
    pdf_path = r"S:\dev\Veritaxis\logic\taxist\rag_pipeline\raw_pdf\Zhou K. Large Vision-Language Models. Pre-training, Prompting, and Apps 2026.pdf"
    
    # Create extractor
    extractor = PDFTextExtractor()
    
    # Extract text
    print("Starting PDF text extraction for Zhou K. paper...")
    extracted_data = extractor.extract_text(pdf_path, method='auto')
    
    if 'error' in extracted_data:
        print(f"❌ Extraction failed: {extracted_data['error']}")
        return
    
    # Save extracted text
    output_file = extractor.save_extracted_text(
        extracted_data, 
        "zhou_k_vlm_2026_extracted.txt"
    )
    
    # Analyze content
    print("\nAnalyzing content...")
    analysis = extractor.analyze_content(extracted_data)
    
    # Save analysis
    with open("zhou_k_vlm_2026_analysis.json", 'w', encoding='utf-8') as f:
        json.dump(analysis, f, indent=2)
    
    # Print summary
    print(f"\n📊 EXTRACTION SUMMARY:")
    print(f"Total Pages: {extracted_data['total_pages']}")
    print(f"Total Characters: {analysis['total_characters']:,}")
    print(f"Total Words: {analysis['total_words']:,}")
    print(f"Detected Chapters: {len(analysis['detected_chapters'])}")
    
    print(f"\n🔍 KEY TOPICS FOUND:")
    for category, data in analysis['keyword_analysis'].items():
        if data['count'] > 0:
            print(f"{category.replace('_', ' ').title()}: {data['count']} mentions")
            for keyword_data in data['found_keywords'][:3]:  # Top 3
                print(f"  - {keyword_data['keyword']}: {keyword_data['count']}")
    
    print(f"\n📚 DETECTED CHAPTERS:")
    for chapter in analysis['detected_chapters'][:10]:  # First 10
        print(f"  - {chapter['title']}")
    
    print(f"\n✓ Full extraction saved to: {output_file}")
    print(f"✓ Analysis saved to: zhou_k_vlm_2026_analysis.json")


if __name__ == "__main__":
    main()