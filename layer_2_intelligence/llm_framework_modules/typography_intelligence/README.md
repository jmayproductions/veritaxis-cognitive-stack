# Typography Intelligence System

A comprehensive AI-driven typography analysis, recommendation, and generation system built from the Typography Bible knowledge base.

## Overview

This module provides intelligent typography solutions for branding, web design, accessibility, and cross-cultural contexts. It combines deep typographic knowledge with AI to deliver context-aware recommendations and automated systems.

## Features

### 🎯 Core Systems

1. **Typography Advisor Agent**
   - Font recommendations based on brand personality
   - Target audience and cultural context analysis
   - Medium-specific suggestions (web, print, motion, AR/VR)
   - Accessibility-first recommendations

2. **Font Classification Engine**
   - Automatic taxonomy classification
   - Attribute extraction (contrast, weight, x-height)
   - JSON schema generation
   - Cultural association mapping

3. **Responsive Typography Generator**
   - Variable font optimization
   - CSS generator with font-variation-settings
   - Media query automation
   - Performance optimization (WOFF2, subsetting)

4. **Branding Typography Consultant**
   - Logo typography recommendations
   - Complete brand typography systems
   - Mood and ideology matching
   - Cultural sensitivity validation

5. **AI Font Generator**
   - Custom font generation from prompts
   - Variable font axis design
   - Brand-aligned typeface creation
   - Training on font datasets

6. **Accessibility Validator**
   - WCAG 2.1 compliance checking
   - Contrast ratio calculation
   - Readability scoring
   - Screen reader compatibility

7. **Typography Knowledge Base**
   - RAG system for the Typography Bible
   - Historical context retrieval
   - Best practice lookup
   - Cultural notes and examples

8. **Cultural Typography Analyzer**
   - Script compatibility checking
   - Cultural appropriation detection
   - Regional best practices
   - Multi-script support validation

## Installation

```python
# Add to your project
from typography_intelligence import TypographyEngine

# Initialize the engine
engine = TypographyEngine()
```

## Quick Start

### Font Recommendations

```python
from typography_intelligence import TypographyAdvisor

advisor = TypographyAdvisor()

# Get recommendations for a tech startup
recommendations = advisor.recommend(
    brand_personality="modern, innovative, approachable",
    target_audience="tech-savvy millennials",
    medium="web",
    cultural_context="global, Western-focused"
)

print(recommendations['primary_font'])
# Output: "Inter Variable (Sans-Serif, Neo-Grotesque)"
```

### Font Classification

```python
from typography_intelligence import FontClassifier

classifier = FontClassifier()

# Classify a font
result = classifier.classify(
    font_name="Helvetica Neue",
    attributes={
        "has_serifs": False,
        "stroke_contrast": "low",
        "x_height": "medium"
    }
)

print(result['category'])  # "Sans-Serif"
print(result['subfamily'])  # "Neo-Grotesque"
```

### Responsive Typography Generator

```python
from typography_intelligence import ResponsiveGenerator

generator = ResponsiveGenerator()

# Generate responsive CSS
css = generator.generate_responsive_system(
    font="Roboto Flex",
    breakpoints={
        "mobile": 320,
        "tablet": 768,
        "desktop": 1024
    },
    hierarchy={
        "h1": {"desktop": 48, "mobile": 32},
        "body": {"desktop": 16, "mobile": 14}
    }
)

print(css)
```

### Branding Consultant

```python
from typography_intelligence import BrandingConsultant

consultant = BrandingConsultant()

# Get complete brand typography system
brand_system = consultant.create_brand_system(
    brand_name="EcoTech",
    industry="sustainable technology",
    values=["innovation", "environmental responsibility", "transparency"],
    touchpoints=["logo", "website", "packaging", "app"]
)

print(brand_system['logo_font'])
print(brand_system['web_hierarchy'])
```

### AI Font Generation

```python
from typography_intelligence import FontGenerator

generator = FontGenerator()

# Generate custom font
custom_font = generator.generate_from_prompt(
    prompt="Create a friendly, rounded sans-serif for a children's education app",
    variable_axes=["weight", "width"],
    cultural_scripts=["Latin", "Cyrillic"]
)

# Export as variable font file
custom_font.export("custom-edu-font.woff2")
```

### Accessibility Validation

```python
from typography_intelligence import AccessibilityValidator

validator = AccessibilityValidator()

# Validate typography choices
validation = validator.validate(
    font="Arial",
    size=14,
    line_height=1.4,
    color="#333333",
    background="#FFFFFF",
    context="body text"
)

print(validation['wcag_level'])  # "AAA"
print(validation['contrast_ratio'])  # 12.6:1
print(validation['recommendations'])
```

### Typography Knowledge Base

```python
from typography_intelligence import TypographyKnowledgeBase

kb = TypographyKnowledgeBase()

# Query the Typography Bible
answer = kb.query("What are the best practices for Arabic web typography?")
print(answer)

# Get historical context
history = kb.get_history("variable fonts")
print(history)
```

### Cultural Analysis

```python
from typography_intelligence import CulturalAnalyzer

analyzer = CulturalAnalyzer()

# Analyze cultural appropriateness
analysis = analyzer.analyze(
    font="Blackletter",
    cultural_context="German market",
    use_case="tech startup logo"
)

print(analysis['appropriateness_score'])
print(analysis['warnings'])
print(analysis['recommendations'])
```

## Architecture

```
typography_intelligence/
├── __init__.py
├── README.md
├── core/
│   ├── typography_engine.py      # Main orchestration engine
│   ├── font_schema.py             # JSON schema definitions
│   └── knowledge_loader.py        # Load Typography Bible
├── agents/
│   ├── typography_advisor.py      # Recommendation agent
│   ├── font_classifier.py         # Classification engine
│   ├── responsive_generator.py    # Responsive CSS generator
│   ├── branding_consultant.py     # Branding system creator
│   ├── font_generator.py          # AI font generation
│   ├── accessibility_validator.py # WCAG validation
│   ├── knowledge_base.py          # RAG system
│   └── cultural_analyzer.py       # Cultural validation
├── knowledge/
│   ├── typography_bible.md        # Complete knowledge base
│   └── embeddings/                # Vector embeddings
├── models/
│   ├── font_model.py              # Font data models
│   ├── brand_model.py             # Brand typography models
│   └── recommendation_model.py    # Recommendation schemas
├── utils/
│   ├── css_generator.py           # CSS utility functions
│   ├── contrast_calculator.py     # WCAG contrast calculator
│   └── schema_validator.py        # JSON schema validation
├── examples/
│   ├── basic_usage.py
│   ├── branding_system.py
│   └── responsive_web.py
└── tests/
    ├── test_advisor.py
    ├── test_classifier.py
    └── test_validator.py
```

## Use Cases

### 1. Web Design Agency
Automate typography recommendations for client projects based on brand personality and target audience.

### 2. Brand Development
Create complete typography systems for new brands, ensuring consistency across all touchpoints.

### 3. Accessibility Compliance
Validate typography choices against WCAG 2.1 standards for inclusive design.

### 4. Global Marketing
Ensure typography choices are culturally appropriate for international markets.

### 5. Design Systems
Build comprehensive design systems with responsive typography rules.

### 6. AI-Generated Content
Create custom typefaces for unique brand identities using AI generation.

## Knowledge Base

Built on the Typography Bible covering:
- **Historical depth**: Ancient scripts to modern variable fonts
- **Classification systems**: Complete taxonomy of typefaces
- **Best practices**: Hierarchy, readability, accessibility
- **Cultural context**: Cross-cultural typography semiotics
- **AI futures**: Variable fonts, kinetic type, AR/VR

## Requirements

```
openai>=1.0.0
anthropic>=0.18.0
langchain>=0.1.0
pydantic>=2.0.0
fonttools>=4.38.0
pillow>=10.0.0
```

## Contributing

This module is part of the LLM Framework ecosystem. Contributions should maintain:
- Cultural sensitivity
- Accessibility-first design
- Comprehensive documentation
- Test coverage

## License

Part of the LLM Framework - see main LICENSE file.

## Credits

Built from the Typography Bible - a comprehensive master reference for typography spanning history, logic, and future of type.
