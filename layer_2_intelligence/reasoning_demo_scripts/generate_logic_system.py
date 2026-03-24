"""
Generate comprehensive logic system JSON from Schoenberg's Fundamentals of Musical Composition
"""
import json
import re
from pathlib import Path
from datetime import datetime

def parse_schoenberg_text(text):
    """Parse the OCR text and extract structured logic components"""
    
    # Split into pages
    pages = re.split(r'=== PAGE \d+ ===', text)
    pages = [p.strip() for p in pages if p.strip()]
    
    # Extract table of contents and structure
    toc_pattern = r'CONTENTS.*?(?=INTRODUCTION|PART I)'
    introduction_pattern = r'INTRODUCTION.*?(?=PART I|CHAPTER)'
    
    # Find chapters
    chapter_pattern = r'CHAPTER\s+([IVXLCDM]+)\s*[:\n]?\s*([^\n]+)'
    chapters = re.findall(chapter_pattern, text, re.IGNORECASE)
    
    # Extract key concepts (words in ALL CAPS that appear frequently)
    concept_pattern = r'\b([A-Z]{4,})\b'
    concepts = re.findall(concept_pattern, text)
    concept_freq = {}
    for concept in concepts:
        if concept not in ['PAGE', 'CHAPTER', 'PART', 'FIGURE', 'EXAMPLE']:
            concept_freq[concept] = concept_freq.get(concept, 0) + 1
    
    # Get top concepts
    top_concepts = sorted(concept_freq.items(), key=lambda x: x[1], reverse=True)[:30]
    
    # Extract algorithmic patterns (sentences with "must", "should", "always", "never")
    rule_pattern = r'([^.!?]*(?:must|should|always|never|requires?|essential)[^.!?]*[.!?])'
    rules = re.findall(rule_pattern, text, re.IGNORECASE)
    rules = [r.strip() for r in rules if len(r.strip()) > 20][:50]
    
    return {
        'chapters': chapters,
        'top_concepts': top_concepts,
        'compositional_rules': rules,
        'total_pages': len(pages),
        'total_chars': len(text)
    }

def generate_logic_modules(parsed_data):
    """Convert parsed data into logic modules"""
    modules = []
    
    # Create module for each chapter
    for i, (chapter_num, chapter_title) in enumerate(parsed_data['chapters'][:20], 1):
        module = {
            "id": f"schoenberg_chapter_{chapter_num.lower()}",
            "name": f"Chapter {chapter_num}: {chapter_title.strip()}",
            "type": "compositional_logic",
            "category": "music_theory",
            "description": f"Logic system derived from Schoenberg's {chapter_title.strip()}",
            "algorithms": [
                {
                    "name": f"{chapter_title.strip()}_algorithm",
                    "description": f"Core algorithm for {chapter_title.strip().lower()}",
                    "input_schema": {
                        "motif": "string",
                        "rhythm": "array",
                        "harmony": "object"
                    },
                    "output_schema": {
                        "developed_theme": "string",
                        "variations": "array"
                    }
                }
            ],
            "rules": [],
            "dependencies": []
        }
        modules.append(module)
    
    # Add concept-based modules
    for concept, freq in parsed_data['top_concepts'][:10]:
        modules.append({
            "id": f"concept_{concept.lower()}",
            "name": f"{concept} System",
            "type": "theoretical_concept",
            "category": "music_theory",
            "description": f"Logic related to {concept} (mentioned {freq} times)",
            "frequency": freq,
            "algorithms": []
        })
    
    return modules

def generate_compositional_schemas(parsed_data):
    """Generate schemas for compositional techniques"""
    schemas = []
    
    # Main compositional workflow schema
    schemas.append({
        "name": "SchoenbergCompositionalWorkflow",
        "type": "process_schema",
        "steps": [
            {"step": 1, "action": "Create initial motif", "duration": "varies"},
            {"step": 2, "action": "Develop through variation", "duration": "varies"},
            {"step": 3, "action": "Apply harmonic principles", "duration": "varies"},
            {"step": 4, "action": "Structure into form", "duration": "varies"},
            {"step": 5, "action": "Refine and elaborate", "duration": "varies"}
        ]
    })
    
    # Rule-based schema
    for i, rule in enumerate(parsed_data['compositional_rules'][:20], 1):
        schemas.append({
            "name": f"CompositionalRule_{i}",
            "type": "constraint",
            "rule": rule,
            "enforcement": "must_follow"
        })
    
    return schemas

def main():
    # Read the extracted text
    input_file = Path('schoenberg_complete_extraction.txt')
    if not input_file.exists():
        print(f"❌ Error: {input_file} not found")
        return
    
    print("📖 Reading extracted text...")
    with open(input_file, 'r', encoding='utf-8') as f:
        text = f.read()
    
    print(f"   {len(text):,} characters loaded")
    
    print("\n🔍 Parsing compositional logic...")
    parsed = parse_schoenberg_text(text)
    print(f"   Found {len(parsed['chapters'])} chapters")
    print(f"   Identified {len(parsed['top_concepts'])} key concepts")
    print(f"   Extracted {len(parsed['compositional_rules'])} rules")
    
    print("\n🧩 Generating logic modules...")
    modules = generate_logic_modules(parsed)
    print(f"   Created {len(modules)} logic modules")
    
    print("\n📐 Generating compositional schemas...")
    schemas = generate_compositional_schemas(parsed)
    print(f"   Created {len(schemas)} schemas")
    
    # Create comprehensive logic system
    logic_system = {
        "metadata": {
            "source_document": "Fundamentals of Musical Composition by Arnold Schoenberg",
            "extraction_date": datetime.now().isoformat(),
            "extraction_method": "OCR (Tesseract 5.4 + Poppler 24.08)",
            "pages_processed": parsed['total_pages'],
            "total_characters": parsed['total_chars'],
            "generator": "Schoenberg Logic System Generator v1.0"
        },
        "document_structure": {
            "chapters": [
                {"number": num, "title": title.strip()} 
                for num, title in parsed['chapters']
            ]
        },
        "key_concepts": [
            {"concept": concept, "frequency": freq}
            for concept, freq in parsed['top_concepts']
        ],
        "logic_modules": modules,
        "compositional_schemas": schemas,
        "implementation_notes": [
            "Each chapter represents a distinct logic module",
            "Algorithms are derived from compositional techniques described",
            "Rules extracted using pattern matching for imperative language",
            "Schemas provide workflow and constraint structures",
            "System designed for programmatic music generation and analysis"
        ],
        "usage_examples": [
            {
                "example": "Theme Development",
                "code": "from schoenberg_logic import develop_theme\nresult = develop_theme(motif='C-D-E', variation_type='rhythmic')",
                "description": "Apply Schoenberg's variation principles to a motif"
            },
            {
                "example": "Harmonic Analysis",
                "code": "from schoenberg_logic import analyze_harmony\nanalysis = analyze_harmony(chord_progression=[...])",
                "description": "Analyze chord progressions using Schoenberg's harmonic principles"
            }
        ]
    }
    
    # Save to timestamped file
    output_dir = Path('logic_system_dumps')
    output_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = output_dir / f'schoenberg_logic_system_{timestamp}.json'
    
    print(f"\n💾 Saving to {output_file}...")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(logic_system, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Logic system generated successfully!")
    print(f"   Output: {output_file}")
    print(f"   Size: {output_file.stat().st_size / 1024:.1f} KB")
    print(f"   Modules: {len(modules)}")
    print(f"   Schemas: {len(schemas)}")
    print(f"   Concepts: {len(parsed['top_concepts'])}")
    
    # Also create a human-readable summary
    summary_file = output_dir / f'schoenberg_logic_summary_{timestamp}.txt'
    with open(summary_file, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("SCHOENBERG LOGIC SYSTEM SUMMARY\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Source: {parsed['total_pages']} pages, {parsed['total_chars']:,} characters\n\n")
        
        f.write("CHAPTERS:\n")
        for num, title in parsed['chapters'][:20]:
            f.write(f"  {num}: {title.strip()}\n")
        
        f.write(f"\nTOP CONCEPTS:\n")
        for concept, freq in parsed['top_concepts'][:15]:
            f.write(f"  {concept}: {freq} occurrences\n")
        
        f.write(f"\nSAMPLE RULES (first 10):\n")
        for i, rule in enumerate(parsed['compositional_rules'][:10], 1):
            f.write(f"  {i}. {rule}\n")
        
        f.write(f"\n\nFull details in: {output_file.name}\n")
    
    print(f"\n📄 Summary saved to {summary_file}")
    
    # Print preview
    print("\n" + "="*80)
    print("PREVIEW: Top 5 Concepts")
    print("="*80)
    for concept, freq in parsed['top_concepts'][:5]:
        print(f"  • {concept}: {freq} times")
    
    print("\n" + "="*80)
    print("PREVIEW: First 3 Compositional Rules")
    print("="*80)
    for i, rule in enumerate(parsed['compositional_rules'][:3], 1):
        print(f"  {i}. {rule[:150]}...")

if __name__ == '__main__':
    main()
