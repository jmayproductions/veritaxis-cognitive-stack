#!/usr/bin/env python3
"""
PDF Parser for PixelTrainer Research Papers
Extracts text content from research papers to understand systems to implement
"""

import PyPDF2
import pdfplumber
import sys
import os

def extract_with_pypdf2(pdf_path):
    """Extract text using PyPDF2"""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text += f"\n--- PAGE {page_num + 1} ---\n"
                        text += page_text
                except Exception as e:
                    print(f"Error extracting page {page_num + 1}: {e}")
            return text
    except Exception as e:
        print(f"PyPDF2 extraction failed: {e}")
        return None

def extract_with_pdfplumber(pdf_path):
    """Extract text using pdfplumber"""
    try:
        text = ""
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text += f"\n--- PAGE {page_num + 1} ---\n"
                        text += page_text
                except Exception as e:
                    print(f"Error extracting page {page_num + 1}: {e}")
        return text
    except Exception as e:
        print(f"pdfplumber extraction failed: {e}")
        return None

def parse_pdf(pdf_path):
    """Parse PDF and extract text content"""
    if not os.path.exists(pdf_path):
        print(f"PDF file not found: {pdf_path}")
        return None
    
    print(f"Parsing PDF: {pdf_path}")
    
    # Try pdfplumber first (usually better for research papers)
    text = extract_with_pdfplumber(pdf_path)
    
    if not text or len(text.strip()) < 100:
        print("pdfplumber extraction insufficient, trying PyPDF2...")
        text = extract_with_pypdf2(pdf_path)
    
    if text and len(text.strip()) > 100:
        print(f"Successfully extracted {len(text)} characters")
        return text
    else:
        print("Failed to extract meaningful text from PDF")
        return None

def analyze_research_content(text):
    """Analyze research paper content for relevant systems"""
    if not text:
        return None
    
    # Look for key research areas relevant to PixelTrainer
    keywords = [
        "neural network", "machine learning", "computer vision",
        "image processing", "pixel art", "sprite", "animation",
        "generative", "autoencoder", "GAN", "diffusion", "transformer",
        "classification", "segmentation", "style transfer", "compression",
        "VQ-VAE", "latent", "embedding", "feature extraction"
    ]
    
    analysis = {
        "title": "",
        "abstract": "",
        "key_concepts": [],
        "potential_systems": [],
        "implementation_notes": []
    }
    
    lines = text.split('\n')
    in_abstract = False
    
    for i, line in enumerate(lines):
        line_lower = line.lower().strip()
        
        # Extract title (usually first substantial line)
        if not analysis["title"] and len(line.strip()) > 10 and not line_lower.startswith("---"):
            analysis["title"] = line.strip()
        
        # Look for abstract
        if "abstract" in line_lower and len(line.strip()) < 20:
            in_abstract = True
            continue
        elif in_abstract and (line_lower.startswith("1.") or line_lower.startswith("introduction")):
            in_abstract = False
        elif in_abstract and line.strip():
            analysis["abstract"] += line.strip() + " "
        
        # Find keywords
        for keyword in keywords:
            if keyword in line_lower:
                if keyword not in analysis["key_concepts"]:
                    analysis["key_concepts"].append(keyword)
    
    return analysis

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python pdf_parser.py <pdf_path>")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    text = parse_pdf(pdf_path)
    
    if text:
        # Save extracted text
        output_path = pdf_path.replace('.pdf', '_extracted.txt')
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"Extracted text saved to: {output_path}")
        
        # Analyze content
        analysis = analyze_research_content(text)
        if analysis:
            print("\n=== RESEARCH PAPER ANALYSIS ===")
            print(f"Title: {analysis['title']}")
            print(f"Abstract: {analysis['abstract'][:200]}...")
            print(f"Key Concepts: {', '.join(analysis['key_concepts'])}")
    else:
        print("Failed to extract text from PDF")