#!/usr/bin/env python3
"""
Pixel Logic PDF Parser - Extract content from "A Guide to Pixel Art"
===================================================================

Parse and analyze the Pixel Logic guide to understand the core concepts
and structure for implementing a comprehensive pixel art system.
"""

import PyPDF2
import re
import json
from typing import List, Dict, Any
from pathlib import Path

def parse_pixel_logic_pdf(pdf_path: str) -> Dict[str, Any]:
    """Parse the Pixel Logic PDF and extract structured content"""
    
    content = {
        "title": "Pixel Logic - A Guide to Pixel Art",
        "chapters": [],
        "concepts": [],
        "techniques": [],
        "full_text": ""
    }
    
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            print(f"📖 Parsing PDF: {len(pdf_reader.pages)} pages")
            
            full_text = ""
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    full_text += page_text + "\n"
                    print(f"   📄 Page {page_num + 1}: {len(page_text)} characters")
                except Exception as e:
                    print(f"   ⚠️ Error on page {page_num + 1}: {e}")
            
            content["full_text"] = full_text
            
            # Extract chapters/sections
            chapters = extract_chapters(full_text)
            content["chapters"] = chapters
            
            # Extract key concepts
            concepts = extract_concepts(full_text)
            content["concepts"] = concepts
            
            # Extract techniques
            techniques = extract_techniques(full_text)
            content["techniques"] = techniques
            
            print(f"✅ Extracted {len(chapters)} chapters, {len(concepts)} concepts, {len(techniques)} techniques")
            
    except Exception as e:
        print(f"❌ Error parsing PDF: {e}")
        return None
    
    return content

def extract_chapters(text: str) -> List[Dict[str, str]]:
    """Extract chapter headings and structure"""
    chapters = []
    
    # Look for common chapter patterns
    chapter_patterns = [
        r'CHAPTER\s+(\d+)[:\s]*(.+?)(?=\n)',
        r'Chapter\s+(\d+)[:\s]*(.+?)(?=\n)',
        r'(\d+\.\s+.+?)(?=\n)',
        r'([A-Z][A-Z\s]+)(?=\n[a-z])',  # All caps headings
    ]
    
    for pattern in chapter_patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE | re.MULTILINE)
        for match in matches:
            if len(match.groups()) >= 2:
                chapter_num = match.group(1).strip()
                chapter_title = match.group(2).strip()
            else:
                chapter_num = str(len(chapters) + 1)
                chapter_title = match.group(1).strip()
            
            if len(chapter_title) > 5 and len(chapter_title) < 100:
                chapters.append({
                    "number": chapter_num,
                    "title": chapter_title,
                    "position": match.start()
                })
    
    # Remove duplicates and sort by position
    seen_titles = set()
    unique_chapters = []
    for chapter in chapters:
        if chapter["title"] not in seen_titles:
            seen_titles.add(chapter["title"])
            unique_chapters.append(chapter)
    
    return sorted(unique_chapters, key=lambda x: x["position"])

def extract_concepts(text: str) -> List[str]:
    """Extract key pixel art concepts"""
    concepts = []
    
    # Pixel art specific terms to look for
    pixel_art_terms = [
        "pixel perfect", "anti-aliasing", "dithering", "color palette", 
        "pixel clusters", "readability", "contrast", "hue shifting",
        "color ramps", "sprites", "tilesets", "animation frames",
        "pixel grid", "resolution", "scaling", "color theory",
        "shading", "highlights", "shadows", "form", "lighting",
        "texture", "patterns", "character design", "environment art",
        "ui elements", "icons", "game art", "retro style"
    ]
    
    found_concepts = set()
    
    for term in pixel_art_terms:
        # Case insensitive search for terms
        pattern = r'\b' + re.escape(term) + r'\b'
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            # Get context around the term
            start = max(0, match.start() - 50)
            end = min(len(text), match.end() + 50)
            context = text[start:end].strip()
            
            if term.lower() not in found_concepts:
                found_concepts.add(term.lower())
                concepts.append({
                    "term": term,
                    "context": context,
                    "position": match.start()
                })
    
    return concepts

def extract_techniques(text: str) -> List[str]:
    """Extract pixel art techniques and methods"""
    techniques = []
    
    # Look for technique descriptions
    technique_patterns = [
        r'(how to .+?)(?=\n)',
        r'(technique.+?)(?=\n)',
        r'(method.+?)(?=\n)',
        r'(step \d+.+?)(?=\n)',
        r'(process.+?)(?=\n)'
    ]
    
    for pattern in technique_patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            technique = match.group(1).strip()
            if len(technique) > 10 and len(technique) < 200:
                techniques.append(technique)
    
    # Remove duplicates
    return list(set(techniques))

def analyze_pixel_logic_structure(content: Dict[str, Any]) -> Dict[str, Any]:
    """Analyze the structure and create implementation plan"""
    
    analysis = {
        "implementation_components": [],
        "core_systems": [],
        "recommended_structure": {},
        "key_features": []
    }
    
    # Analyze chapters to determine core systems
    if content["chapters"]:
        print(f"\n📚 Chapter Analysis:")
        for i, chapter in enumerate(content["chapters"][:10]):  # Show first 10
            print(f"   {i+1}. {chapter['title']}")
            
            # Categorize chapters into systems
            title_lower = chapter["title"].lower()
            
            if any(term in title_lower for term in ["color", "palette", "theory"]):
                analysis["core_systems"].append("Color Management System")
            elif any(term in title_lower for term in ["pixel", "grid", "resolution"]):
                analysis["core_systems"].append("Pixel Grid System")
            elif any(term in title_lower for term in ["animation", "frame", "movement"]):
                analysis["core_systems"].append("Animation System")
            elif any(term in title_lower for term in ["character", "sprite", "design"]):
                analysis["core_systems"].append("Character Design System")
            elif any(term in title_lower for term in ["environment", "background", "scene"]):
                analysis["core_systems"].append("Environment System")
            elif any(term in title_lower for term in ["shading", "light", "shadow"]):
                analysis["core_systems"].append("Lighting & Shading System")
            elif any(term in title_lower for term in ["texture", "pattern", "detail"]):
                analysis["core_systems"].append("Texture & Pattern System")
            elif any(term in title_lower for term in ["tool", "workflow", "process"]):
                analysis["core_systems"].append("Workflow System")
    
    # Remove duplicates and create implementation plan
    analysis["core_systems"] = list(set(analysis["core_systems"]))
    
    # Define recommended implementation order
    analysis["implementation_components"] = [
        "Pixel Perfect Mathematics & Grid System",
        "Advanced Color Management & Palette System", 
        "Professional Shading & Lighting Engine",
        "Texture & Pattern Generation System",
        "Character Design & Sprite System",
        "Environment & Background System", 
        "Animation & Movement Framework",
        "Ultimate Pixel Art Trainer Integration"
    ]
    
    # Extract key features from concepts
    if content["concepts"]:
        print(f"\n🎯 Key Concepts Found:")
        for concept in content["concepts"][:15]:  # Show first 15
            print(f"   • {concept['term']}")
            analysis["key_features"].append(concept["term"])
    
    return analysis

def main():
    """Parse the Pixel Logic PDF and create implementation plan"""
    print("🎨 Pixel Logic PDF Parser - Extracting Pixel Art Knowledge")
    print("=" * 65)
    
    pdf_path = "docs/Pixel Logic - A Guide to Pixel Art.pdf"
    
    if not Path(pdf_path).exists():
        print(f"❌ PDF not found: {pdf_path}")
        return
    
    # Parse PDF content
    content = parse_pixel_logic_pdf(pdf_path)
    
    if not content:
        print("❌ Failed to parse PDF")
        return
    
    # Analyze structure
    analysis = analyze_pixel_logic_structure(content)
    
    # Display implementation plan
    print(f"\n🏗️ Recommended Implementation Components:")
    for i, component in enumerate(analysis["implementation_components"], 1):
        print(f"   {i}. {component}")
    
    print(f"\n🔧 Core Systems Identified:")
    for system in analysis["core_systems"]:
        print(f"   • {system}")
    
    # Save analysis for implementation
    output_file = "pixel_logic_analysis.json"
    with open(output_file, 'w') as f:
        # Don't save full_text to keep file size manageable
        save_content = content.copy()
        save_content["full_text"] = f"Full text extracted ({len(content['full_text'])} characters)"
        
        analysis_data = {
            "content": save_content,
            "analysis": analysis,
            "parsing_date": "2025-10-02",
            "status": "ready_for_implementation"
        }
        json.dump(analysis_data, f, indent=2)
    
    print(f"\n💾 Analysis saved to: {output_file}")
    print(f"📊 Total text extracted: {len(content['full_text'])} characters")
    print(f"📚 Chapters found: {len(content['chapters'])}")
    print(f"🎯 Concepts identified: {len(content['concepts'])}")
    print(f"🔧 Techniques extracted: {len(content['techniques'])}")
    
    print(f"\n✅ Ready to implement Pixel Logic system!")
    
    return content, analysis

if __name__ == "__main__":
    main()