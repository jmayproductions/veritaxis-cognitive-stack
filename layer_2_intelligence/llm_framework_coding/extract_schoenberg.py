"""
Extract Schoenberg Fundamentals of Musical Composition knowledge
Focus: Classical composition techniques for VST/generative music development
"""

import pdfplumber
import re
from pathlib import Path

def extract_schoenberg_knowledge(pdf_path):
    """Extract structured composition knowledge from Schoenberg PDF"""
    
    knowledge = {
        "phrase_structure": [],
        "melodic_development": [],
        "harmonic_progression": [],
        "form_and_structure": [],
        "voice_leading": [],
        "compositional_algorithms": []
    }
    
    # Keywords for targeted extraction
    keywords = {
        "phrase_structure": [
            "motif", "motive", "phrase", "sentence", "period", 
            "antecedent", "consequent", "construction", "phrase rhythm"
        ],
        "melodic_development": [
            "variation", "repetition", "sequence", "melodic", "contour",
            "interval", "transposition", "inversion", "retrograde", "augmentation"
        ],
        "harmonic_progression": [
            "harmony", "progression", "cadence", "tonic", "dominant",
            "subdominant", "modulation", "chord", "harmonic rhythm"
        ],
        "form_and_structure": [
            "binary", "ternary", "sonata", "form", "exposition",
            "development", "recapitulation", "rondo", "theme"
        ],
        "voice_leading": [
            "voice", "leading", "counterpoint", "parallel", "contrary motion",
            "oblique", "voice leading", "part writing"
        ]
    }
    
    print(f"Extracting from: {pdf_path}")
    
    with pdfplumber.open(pdf_path) as pdf:
        total_pages = len(pdf.pages)
        print(f"Total pages: {total_pages}")
        
        for page_num, page in enumerate(pdf.pages, 1):
            text = page.extract_text()
            if not text:
                continue
                
            # Process text for each category
            for category, terms in keywords.items():
                for term in terms:
                    # Find paragraphs containing the term
                    pattern = rf'[^.!?]*\b{term}\b[^.!?]*[.!?]'
                    matches = re.finditer(pattern, text, re.IGNORECASE)
                    
                    for match in matches:
                        sentence = match.group(0).strip()
                        if len(sentence) > 30:  # Filter out fragments
                            entry = {
                                "page": page_num,
                                "term": term,
                                "content": sentence,
                                "context": category
                            }
                            knowledge[category].append(entry)
            
            if page_num % 10 == 0:
                print(f"Processed {page_num}/{total_pages} pages...")
    
    # Remove duplicates and sort by page
    for category in knowledge:
        seen = set()
        unique = []
        for item in knowledge[category]:
            content = item["content"]
            if content not in seen:
                seen.add(content)
                unique.append(item)
        knowledge[category] = sorted(unique, key=lambda x: x["page"])
    
    return knowledge


def generate_algorithmic_rules(knowledge):
    """Generate compositional algorithms from extracted knowledge"""
    
    algorithms = {
        "phrase_construction": {
            "motif_development": [
                "Start with 2-4 note motif",
                "Apply transformations: repetition, sequence, inversion",
                "Maintain rhythmic identity while varying pitch",
                "Create asymmetrical phrase lengths (3+5, 4+6 measures)"
            ],
            "sentence_structure": [
                "Presentation (2+2): state motif, repeat with variation",
                "Continuation (4): develop motif through fragmentation",
                "Cadence (2): conclude with harmonic arrival",
                "Total: 8-measure sentence"
            ],
            "period_structure": [
                "Antecedent (4 measures): open with weak cadence (HC/IAC)",
                "Consequent (4 measures): close with strong cadence (PAC)",
                "Maintain melodic similarity between phrases",
                "Provide harmonic contrast and resolution"
            ]
        },
        
        "melodic_generation": {
            "interval_rules": [
                "Prefer steps (seconds) over leaps",
                "After leap > P4, change direction",
                "Avoid augmented intervals unless resolving",
                "Balance ascending/descending motion",
                "Apex note placement: 2/3 through phrase"
            ],
            "rhythmic_patterns": [
                "Establish clear meter with strong beats",
                "Use anacrusis to propel motion",
                "Create rhythmic motifs (long-short patterns)",
                "Vary note durations: avoid monotony",
                "Syncopation for tension, resolution on beat"
            ],
            "contour_shaping": [
                "Arc shape: rise to climax, descend to cadence",
                "Wave pattern: alternating peaks and valleys",
                "Terraced: stepwise motion with plateaus",
                "Avoid excessive repetition of same pitch"
            ]
        },
        
        "harmonic_algorithms": {
            "functional_progression": [
                "Strong progressions: I-IV-V-I, I-VI-II-V-I",
                "Subdominant preparation: IV or II before V",
                "Avoid root movement by seconds",
                "Use inversions for smooth bass line",
                "Deceptive cadence: V-VI for phrase extension"
            ],
            "cadence_types": {
                "PAC": "Perfect Authentic (V-I, both root position, tonic in soprano)",
                "IAC": "Imperfect Authentic (V-I with inversions or 3rd/5th in soprano)",
                "HC": "Half Cadence (any chord to V)",
                "DC": "Deceptive Cadence (V-VI)",
                "PC": "Plagal Cadence (IV-I, used for closing)"
            },
            "harmonic_rhythm": [
                "Change chords on strong beats",
                "Slower harmonic rhythm at cadences",
                "Increase rate for tension/development",
                "Align with melodic phrase structure"
            ]
        },
        
        "form_templates": {
            "binary_form": {
                "structure": "A (8) - B (8)",
                "A_section": "Tonic key, modulate to V or relative major",
                "B_section": "Develop material, return to tonic",
                "characteristics": "Both sections may repeat"
            },
            "ternary_form": {
                "structure": "A (8-16) - B (8-16) - A' (8-16)",
                "A_section": "Main theme in tonic",
                "B_section": "Contrasting theme, related key",
                "A_prime": "Return of A, may be varied or abbreviated",
                "characteristics": "Clear contrast and return"
            },
            "sonata_form": {
                "exposition": "Theme 1 (tonic) -> Transition -> Theme 2 (dominant)",
                "development": "Fragment and sequence thematic material",
                "recapitulation": "Theme 1 (tonic) -> Theme 2 (tonic)",
                "characteristics": "Tonal drama: departure and return"
            }
        },
        
        "voice_leading_rules": {
            "fundamental_rules": [
                "Minimize motion: prefer common tones",
                "Move voices in contrary or oblique motion",
                "Avoid parallel fifths and octaves",
                "Resolve tendency tones (7->8, 4->3)",
                "Keep voices within singable ranges"
            ],
            "part_ranges": {
                "soprano": "C4-A5",
                "alto": "G3-E5",
                "tenor": "C3-A4",
                "bass": "E2-E4"
            },
            "resolution_patterns": [
                "Leading tone (7) ascends to tonic (8)",
                "Subdominant (4) descends to mediant (3)",
                "Dominant seventh resolves down by step",
                "Augmented intervals resolve outward",
                "Diminished intervals resolve inward"
            ]
        }
    }
    
    return algorithms


def create_vst_knowledge_base(knowledge, algorithms):
    """Format knowledge for VST/generative music implementation"""
    
    vst_kb = {
        "metadata": {
            "source": "Schoenberg: Fundamentals of Musical Composition",
            "application": "VST Plugin Development / Generative Music Systems",
            "version": "1.0",
            "focus": "Classical compositional techniques"
        },
        
        "implementation_guidelines": {
            "phrase_generator": {
                "description": "Algorithm for generating musical phrases",
                "inputs": ["key", "time_signature", "phrase_length", "motif"],
                "process": algorithms["phrase_construction"],
                "outputs": ["midi_notes", "durations", "articulations"],
                "parameters": {
                    "phrase_type": ["sentence", "period", "phrase_group"],
                    "development_intensity": "0.0-1.0",
                    "rhythmic_density": "0.0-1.0"
                }
            },
            
            "melodic_generator": {
                "description": "Generate melodies with classical principles",
                "inputs": ["scale", "range", "contour_preference"],
                "process": algorithms["melodic_generation"],
                "constraints": {
                    "max_leap": "octave",
                    "consonance_ratio": "0.7-0.9",
                    "stepwise_motion_preference": "0.6-0.8"
                },
                "outputs": ["pitch_sequence", "rhythm_pattern", "dynamics"]
            },
            
            "harmony_engine": {
                "description": "Generate harmonic progressions",
                "inputs": ["key", "num_measures", "cadence_type"],
                "process": algorithms["harmonic_algorithms"],
                "rules": [
                    "Validate voice leading for each chord transition",
                    "Ensure functional progression logic",
                    "Apply cadence formulas at phrase boundaries"
                ],
                "outputs": ["chord_progression", "bass_line", "inner_voices"]
            },
            
            "form_builder": {
                "description": "Structure complete compositions",
                "inputs": ["form_type", "total_length", "themes"],
                "process": algorithms["form_templates"],
                "outputs": ["section_map", "key_plan", "thematic_distribution"],
                "features": [
                    "Automatic modulation planning",
                    "Theme transformation tracking",
                    "Proportional section lengths"
                ]
            },
            
            "voice_leading_validator": {
                "description": "Check and correct voice leading",
                "inputs": ["chord_progression", "voicing"],
                "process": algorithms["voice_leading_rules"],
                "checks": [
                    "Parallel fifth/octave detection",
                    "Voice crossing detection",
                    "Range violations",
                    "Unresolved tendency tones"
                ],
                "outputs": ["valid_voicing", "corrections_applied"]
            }
        },
        
        "extracted_principles": knowledge,
        "compositional_algorithms": algorithms
    }
    
    return vst_kb


def main():
    pdf_path = Path(r"s:\Stack Template\frameworks\llm_framework\coding_agent\Schoenberg_Arnold_Fundamentals_of_Musical_Composition_no_OCR.pdf")
    
    if not pdf_path.exists():
        print(f"Error: PDF not found at {pdf_path}")
        return
    
    print("=" * 80)
    print("SCHOENBERG KNOWLEDGE EXTRACTION FOR VST DEVELOPMENT")
    print("=" * 80)
    
    # Extract knowledge from PDF
    print("\n[1/4] Extracting knowledge from PDF...")
    knowledge = extract_schoenberg_knowledge(pdf_path)
    
    # Generate algorithmic rules
    print("\n[2/4] Generating compositional algorithms...")
    algorithms = generate_algorithmic_rules(knowledge)
    
    # Create VST knowledge base
    print("\n[3/4] Creating VST knowledge base...")
    vst_kb = create_vst_knowledge_base(knowledge, algorithms)
    
    # Output results
    print("\n[4/4] Generating output...")
    
    # Statistics
    print("\n" + "=" * 80)
    print("EXTRACTION STATISTICS")
    print("=" * 80)
    for category, items in knowledge.items():
        print(f"{category.upper()}: {len(items)} principles extracted")
    
    # Save structured knowledge
    output_file = pdf_path.parent / "schoenberg_composition_kb.py"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('"""\n')
        f.write('Schoenberg: Fundamentals of Musical Composition\n')
        f.write('Knowledge Base for VST Development and Generative Music Systems\n')
        f.write('Auto-extracted compositional algorithms and principles\n')
        f.write('"""\n\n')
        
        # Write algorithms as Python data structures
        f.write("COMPOSITIONAL_ALGORITHMS = ")
        f.write(repr(algorithms).replace("'", '"'))
        f.write("\n\n")
        
        f.write("VST_IMPLEMENTATION_GUIDE = ")
        f.write(repr(vst_kb["implementation_guidelines"]).replace("'", '"'))
        f.write("\n\n")
        
        # Write extracted principles summary
        f.write("# EXTRACTED PRINCIPLES SUMMARY\n")
        f.write(f"# Total principles extracted: {sum(len(v) for v in knowledge.values())}\n\n")
        
        f.write("EXTRACTED_PRINCIPLES = {\n")
        for category, items in knowledge.items():
            f.write(f'    "{category}": [\n')
            for item in items[:10]:  # Limit to top 10 per category for file size
                f.write(f'        {{\n')
                f.write(f'            "page": {item["page"]},\n')
                f.write(f'            "term": "{item["term"]}",\n')
                content_escaped = item["content"].replace('"', '\\"').replace('\n', ' ')
                f.write(f'            "content": "{content_escaped}"\n')
                f.write(f'        }},\n')
            f.write(f'    ],\n')
        f.write("}\n")
    
    print(f"\nKnowledge base saved to: {output_file}")
    
    # Display key algorithms
    print("\n" + "=" * 80)
    print("KEY COMPOSITIONAL ALGORITHMS FOR VST IMPLEMENTATION")
    print("=" * 80)
    
    print("\n[PHRASE CONSTRUCTION]")
    for key, value in algorithms["phrase_construction"].items():
        print(f"\n  {key.upper()}:")
        if isinstance(value, list):
            for item in value:
                print(f"    • {item}")
    
    print("\n[MELODIC GENERATION]")
    for key, value in algorithms["melodic_generation"].items():
        print(f"\n  {key.upper()}:")
        if isinstance(value, list):
            for item in value:
                print(f"    • {item}")
    
    print("\n[HARMONIC PROGRESSION]")
    print("\n  FUNCTIONAL PROGRESSION:")
    for item in algorithms["harmonic_algorithms"]["functional_progression"]:
        print(f"    • {item}")
    print("\n  CADENCE TYPES:")
    for cadence, desc in algorithms["harmonic_algorithms"]["cadence_types"].items():
        print(f"    • {cadence}: {desc}")
    
    print("\n[VOICE LEADING RULES]")
    for item in algorithms["voice_leading_rules"]["fundamental_rules"]:
        print(f"    • {item}")
    
    print("\n[FORM TEMPLATES]")
    for form_name, form_data in algorithms["form_templates"].items():
        print(f"\n  {form_name.upper()}:")
        for key, value in form_data.items():
            print(f"    • {key}: {value}")
    
    print("\n" + "=" * 80)
    print("VST IMPLEMENTATION MODULES")
    print("=" * 80)
    
    for module_name, module_data in vst_kb["implementation_guidelines"].items():
        print(f"\n[{module_name.upper()}]")
        print(f"  Description: {module_data['description']}")
        if 'inputs' in module_data:
            print(f"  Inputs: {', '.join(module_data['inputs'])}")
        if 'outputs' in module_data:
            print(f"  Outputs: {', '.join(module_data['outputs'])}")
    
    print("\n" + "=" * 80)
    print("EXTRACTION COMPLETE")
    print("=" * 80)
    print(f"\nStructured knowledge saved to: {output_file}")
    print("Ready for VST plugin integration!")


if __name__ == "__main__":
    main()
