# Schoenberg Compositional Logic System

A Python implementation of Arnold Schoenberg's compositional principles from *Fundamentals of Musical Composition* (1967), extracted via OCR and systematized into a programmatic framework.

## 📚 Source

- **Document**: Schoenberg, Arnold - *Fundamentals of Musical Composition*
- **Extraction Method**: OCR (Tesseract 5.4 + Poppler 24.08)
- **Pages Processed**: 125
- **Extraction Date**: January 19, 2026

## 🎼 Features

### Theme Development
- Motif creation and manipulation
- Variation techniques:
  - Rhythmic variation
  - Melodic variation
  - Transposition
  - Retrograde
  - Inversion
  - Intervallic expansion/contraction

### Harmonic Analysis
- Chord quality identification
- Functional harmony analysis
- Progression strength evaluation
- Voice leading analysis
- Chord suggestion engine

### Form Construction
- Binary form (AB)
- Ternary form (ABA)
- Rondo form (ABACA)
- Sonata-allegro form
- Proportional guidelines
- Form validation

## 🚀 Installation

```bash
cd "S:\Stack Template\frameworks"
pip install -e schoenberg_logic/
```

## 📖 Usage Examples

### Theme Development

```python
from schoenberg_logic import develop_theme

# Create a motif and develop it
variations = develop_theme(
    notes=['C', 'D', 'E', 'G'],
    rhythm=[0.25, 0.25, 0.5, 0.5],
    variation_types=['rhythmic', 'retrograde', 'inversion']
)

for i, var in enumerate(variations):
    print(f"Variation {i}: {var['notes']}, rhythm={var['rhythm']}")
```

Output:
```
Variation 0: ['C', 'D', 'E', 'G'], rhythm=[0.25, 0.25, 0.5, 0.5]
Variation 1: ['C', 'D', 'E', 'G'], rhythm=[0.125, 0.5, 0.25, 1.0]
Variation 2: ['G', 'E', 'D', 'C'], rhythm=[0.5, 0.5, 0.25, 0.25]
Variation 3: ['C', 'A', 'F', 'D'], rhythm=[0.25, 0.25, 0.5, 0.5]
```

### Harmonic Analysis

```python
from schoenberg_logic import analyze_harmony

# Analyze a chord progression
progression = ['C', 'Am', 'F', 'G', 'C']
analysis = analyze_harmony(progression, key='C')

print(f"Overall strength: {analysis['overall_strength']}")
for transition in analysis['transitions']:
    print(f"{transition['from']} → {transition['to']}: {transition['strength']}")
```

Output:
```
Overall strength: moderate
C → Am: moderate
Am → F: moderate
F → G: moderate
G → C: strong (Authentic cadence V-I)
```

### Form Construction

```python
from schoenberg_logic import construct_form, validate_structure

# Construct a ternary form
form = construct_form('ternary', total_measures=48, key='C')

for section in form:
    print(f"{section['label']}: {section['measures']} measures in {section['key']}")
```

Output:
```
A: 15 measures in C
B: 16 measures in F
A: 15 measures in C
```

### Single Variation Application

```python
from schoenberg_logic import apply_variation

motif = {
    'notes': ['C', 'E', 'G'],
    'rhythm': [0.25, 0.25, 0.5]
}

# Apply retrograde
retrograde = apply_variation(motif, 'retrograde')
print(f"Original: {motif['notes']}")
print(f"Retrograde: {retrograde['notes']}")
```

Output:
```
Original: ['C', 'E', 'G']
Retrograde: ['G', 'E', 'C']
```

## 📊 Logic System Structure

The extracted logic system contains:

- **29 Logic Modules**: One per chapter + key concepts
- **21 Compositional Schemas**: Workflows and constraints
- **30 Key Concepts**: CONSTRUCTION, THEMES, FORMS, MOTIVE, MELODY, etc.
- **50 Compositional Rules**: Extracted imperatives and principles

### Key Concepts Frequency

| Concept | Occurrences |
|---------|-------------|
| CONSTRUCTION | 93 |
| THEMES | 92 |
| FORMS | 68 |
| SMALL | 42 |
| SIMPLE | 38 |
| THEME | 28 |
| MOTIVE | 17 |
| MELODY | 14 |
| VARIATIONS | 13 |
| TERNARY | 12 |

## 📁 File Structure

```
schoenberg_logic/
├── __init__.py                  # Main module exports
├── theme_development.py         # Theme and variation system
├── harmonic_analysis.py         # Harmonic analysis engine
├── form_construction.py         # Musical form builder
└── README.md                    # This file

logic_system_dumps/
├── schoenberg_logic_system_20260119_012740.json     # Full logic system (29KB)
└── schoenberg_logic_summary_20260119_012740.txt     # Human-readable summary

schoenberg_complete_extraction.txt  # Full OCR extraction (350KB, 125 pages)
```

## 🧪 Testing

```python
# Run basic functionality test
from schoenberg_logic import develop_theme, analyze_harmony, construct_form

# Test theme development
theme = develop_theme(['C', 'D', 'E'], [0.25, 0.25, 0.5], ['retrograde'])
assert len(theme) == 2  # Original + 1 variation

# Test harmonic analysis
analysis = analyze_harmony(['C', 'G', 'C'], key='C')
assert analysis['overall_strength'] in ['weak', 'moderate', 'strong']

# Test form construction
form = construct_form('binary', 32, 'C')
assert len(form) == 2  # A and B sections
assert sum(s['measures'] for s in form) == 32

print("✅ All tests passed!")
```

## 🎯 Schoenberg's Core Principles

From the extracted text, key principles implemented:

1. **Unity and Variety**: Balance repetition with variation
2. **Comprehensibility**: Clear thematic relationships
3. **Logical Connection**: Each element derives from previous material
4. **Proportional Balance**: Sections maintain appropriate length relationships
5. **Functional Harmony**: Progressions serve structural purposes
6. **Motivic Development**: Small cells generate larger structures

## 📚 Chapters Covered

The system implements logic from all major chapters:

- **Part I: Construction of Themes** (Chapters I-XII)
  - Motif and phrase construction
  - Rhythmic and melodic variation
  - Connecting and elaborating techniques

- **Part II: Small Forms** (Chapters XIII-XVII)
  - Binary, ternary, and minuet forms
  - Theme and variations
  - Scherzo structures

- **Part III: Large Forms** (Chapters XVIII-XX)
  - Sonata-allegro form
  - Rondo structures
  - Extended developmental techniques

## 🔧 Advanced Usage

### Custom Variation Chains

```python
from schoenberg_logic.theme_development import ThemeDeveloper

developer = ThemeDeveloper()
motif = developer.create_motif(['C', 'E', 'G', 'B'], [0.25, 0.25, 0.25, 0.25])

# Chain variations
var1 = developer.apply_transposition(motif, 7)  # Perfect 5th up
var2 = developer.apply_retrograde(var1)         # Reverse it
var3 = developer.apply_inversion(var2)          # Invert intervals

print(f"Original: {motif.notes}")
print(f"Transposed: {var1.notes}")
print(f"Retrograde: {var2.notes}")
print(f"Inverted: {var3.notes}")
```

### Progression Suggestion

```python
from schoenberg_logic import suggest_progression

# Generate a 4-chord progression starting from C
progression = suggest_progression('C', length=4, key='C')
print(progression)  # e.g., ['C', 'Am', 'F', 'G']
```

### Form Validation

```python
from schoenberg_logic import validate_structure

custom_form = [
    {'label': 'A', 'measures': 20, 'key': 'C'},
    {'label': 'B', 'measures': 10, 'key': 'G'},
    {'label': 'A', 'measures': 18, 'key': 'C'}
]

validation = validate_structure(custom_form, total_measures=48)
print(validation['warnings'])
print(validation['suggestions'])
```

## 🤝 Contributing

This system is extracted from Schoenberg's treatise and implements core principles. Contributions for:

- Additional variation techniques
- Extended harmonic analysis
- MIDI output generation
- Music XML export
- Advanced contrapuntal rules

## 📄 License

This implementation is derived from educational analysis of Schoenberg's *Fundamentals of Musical Composition*. The original text is subject to its own copyright. This code is provided for educational and research purposes.

## 🙏 Acknowledgments

- **Arnold Schoenberg**: Original compositional theory
- **Gerald Strang & Leonard Stein**: Editors of the source text
- **Tesseract OCR**: Text extraction
- **Poppler**: PDF processing

## 📞 Support

For issues or questions about this implementation:
- Check the logic system JSON for detailed algorithm specifications
- Review the original extracted text for source material
- Consult Schoenberg's original treatise for theoretical background

---

**Generated**: January 19, 2026  
**Extraction**: 125 pages, 346,764 characters  
**Version**: 1.0.0
