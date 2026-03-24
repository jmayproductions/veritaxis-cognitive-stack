"""
UMIS™ Demo Script
Quick demonstration of UMIS™ capabilities

Run this to see UMIS™ in action with sample content
"""

from pathlib import Path


def create_sample_documents():
    """Create sample documents for testing"""
    sample_dir = Path("./sample_documents")
    sample_dir.mkdir(exist_ok=True)
    
    # Sample 1: Data Science Document
    data_science_md = sample_dir / "data_analysis.md"
    data_science_md.write_text("""# Data Analysis Report

## Overview
This report analyzes customer behavior using machine learning algorithms.

## Key Findings
- Customer retention increased by 15% using predictive models
- Random Forest classifier achieved 92% accuracy
- Feature importance: purchase history (0.45), demographics (0.30), engagement (0.25)

## Methodology
1. Data preprocessing with pandas and numpy
2. Feature engineering using scikit-learn
3. Model training with cross-validation
4. Hyperparameter tuning via GridSearchCV

## Code Sample
```python
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

# Train model
model = RandomForestClassifier(n_estimators=100, max_depth=10)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
model.fit(X_train, y_train)
accuracy = model.score(X_test, y_test)
```

## Results Table
| Model | Accuracy | Precision | Recall |
|-------|----------|-----------|--------|
| Random Forest | 0.92 | 0.89 | 0.94 |
| Logistic Regression | 0.85 | 0.82 | 0.87 |
| SVM | 0.88 | 0.86 | 0.90 |

## Recommendations
- Deploy Random Forest model to production
- Monitor model performance monthly
- Retrain quarterly with new data
- A/B test against current system

#DataScience #MachineLearning #Prediction
""", encoding='utf-8')
    
    # Sample 2: Creative Brief
    creative_md = sample_dir / "creative_brief.md"
    creative_md.write_text("""# Cyberpunk City Scene - Creative Brief

## Vision
A dystopian cyberpunk cityscape at night, rain-soaked streets reflecting neon lights.

## Visual Elements
- Towering skyscrapers with holographic advertisements
- Flying vehicles weaving between buildings
- Street-level markets with glowing signs
- Rain creating atmospheric reflections
- Deep shadows contrasting with bright neon

## Color Palette
- Primary: Electric blue (#00D9FF), Hot pink (#FF006E)
- Secondary: Deep purple (#7209B7), Neon green (#39FF14)
- Accents: Gold (#FFD700), Crimson (#DC143C)

## Mood & Atmosphere
- Gritty and atmospheric
- High contrast lighting
- Cinematic composition
- Sense of scale and verticality
- Bustling yet lonely feeling

## Technical Specifications
- Aspect ratio: 16:9 (widescreen)
- Style: Photorealistic with stylized elements
- Lighting: Night scene, neon as primary light source
- Weather: Rain with mist

## Reference Artists
- Syd Mead - Industrial futurism
- Blade Runner aesthetic
- Ghost in the Shell visual style
- Simon Stålenhag - Atmospheric sci-fi

#Art #Cyberpunk #ConceptArt #SciFi
""", encoding='utf-8')
    
    # Sample 3: Construction Specification
    construction_md = sample_dir / "construction_spec.md"
    construction_md.write_text("""# Foundation Construction Specification

## Project Overview
Concrete foundation for 5-story residential building

## Materials Required
- Concrete: Grade M25, minimum 50 cubic meters
- Reinforcement steel: Fe500, 12mm-25mm bars
- Formwork: Marine plywood, 18mm thickness
- Waterproofing membrane: HDPE, 2mm thickness

## Construction Workflow

### Phase 1: Site Preparation
1. Clear and level the site
2. Mark foundation boundaries with pegs
3. Excavate to specified depth (3 meters)
4. Compact subgrade using roller

### Phase 2: Foundation Work
1. Install reinforcement cages
2. Position formwork and check alignment
3. Pour concrete in continuous operation
4. Vibrate concrete to remove air pockets
5. Cure for minimum 28 days

### Phase 3: Quality Control
1. Slump test for workability
2. Cube testing at 7, 14, 28 days
3. Cover meter testing for rebar placement
4. Level checking with theodolite

## Safety Protocols
- MUST wear hard hats and safety boots at all times
- MUST barricade excavation areas
- MUST use fall protection above 2 meters
- CANNOT work during heavy rain or thunderstorms
- MUST inspect scaffolding daily

## Specifications Table
| Parameter | Specification | Tolerance |
|-----------|--------------|-----------|
| Depth | 3.0 m | ±50 mm |
| Width | 1.2 m | ±30 mm |
| Concrete Grade | M25 | N/A |
| Rebar Cover | 75 mm | ±10 mm |
| Curing Period | 28 days | Minimum |

## Inspection Points
- Before concrete pour: Check rebar placement
- During pour: Monitor concrete quality
- After curing: Load testing and surveys

#Construction #Engineering #Foundation #Safety
""", encoding='utf-8')
    
    # Sample 4: Health Protocol
    health_md = sample_dir / "health_protocol.md"
    health_md.write_text("""# Hypertension Management Protocol

## Overview
Clinical guideline for diagnosis and management of hypertension in adults.

## Diagnostic Criteria
- Stage 1 Hypertension: Systolic 130-139 OR Diastolic 80-89 mmHg
- Stage 2 Hypertension: Systolic ≥140 OR Diastolic ≥90 mmHg
- Confirmed over 2-3 separate readings

## Initial Assessment

### Patient History
- Duration of elevated blood pressure
- Family history of cardiovascular disease
- Current medications
- Lifestyle factors (diet, exercise, smoking, alcohol)

### Physical Examination
- Blood pressure measurement (both arms)
- BMI calculation
- Cardiovascular examination
- Fundoscopic examination

### Laboratory Tests
- Complete blood count
- Fasting glucose and lipid profile
- Renal function tests (creatinine, eGFR)
- Urinalysis
- ECG for cardiac assessment

## Treatment Decision Tree

### IF Blood Pressure <130/80
- THEN: Lifestyle modifications only
- Monitor every 3-6 months

### IF Blood Pressure 130-139/80-89
- THEN: Lifestyle modifications + consider medication if high CVD risk
- Monitor monthly initially

### IF Blood Pressure ≥140/90
- THEN: Lifestyle modifications + pharmacological treatment
- Start with single agent
- Monitor every 2 weeks until controlled

## Medication Options

### First-Line Agents
1. ACE Inhibitors (e.g., Lisinopril 10mg daily)
2. ARBs (e.g., Losartan 50mg daily)
3. Calcium Channel Blockers (e.g., Amlodipine 5mg daily)
4. Thiazide Diuretics (e.g., Hydrochlorothiazide 12.5mg daily)

### Contraindications
- ACE Inhibitors: Pregnancy, bilateral renal artery stenosis
- Beta-blockers: Asthma, severe bradycardia
- Diuretics: Severe renal impairment

## Lifestyle Modifications
- DASH diet (low sodium, high potassium)
- Regular aerobic exercise (150 min/week)
- Weight reduction if BMI >25
- Limit alcohol (≤2 drinks/day men, ≤1 drink/day women)
- Smoking cessation

## Follow-up Schedule
- Initial: Every 2 weeks until BP controlled
- Stable: Every 3 months
- Medication changes: Within 2-4 weeks

## Red Flags - Immediate Referral
- Blood pressure ≥180/120 mmHg with symptoms
- Signs of end-organ damage
- Secondary hypertension suspected
- Resistant hypertension (uncontrolled on 3+ medications)

#Health #Clinical #Hypertension #Protocol
""", encoding='utf-8')
    
    print(f"✅ Created sample documents in {sample_dir}/")
    return sample_dir


def demo_basic_processing():
    """Demo 1: Basic document processing"""
    print("\n" + "="*60)
    print("DEMO 1: Basic Document Processing")
    print("="*60 + "\n")
    
    try:
        from universal_logic_system_generator.core.umis_integration import ingest_and_process
        
        sample_dir = create_sample_documents()
        
        # Process data science document
        print("Processing data science document...")
        result = ingest_and_process(
            file_path=sample_dir / "data_analysis.md",
            output_dir="./demo_output/demo1",
            enable_visualization=True,
            export_formats=['markdown', 'google_docs', 'json']
        )
        
        print(f"✅ Success!")
        print(f"   Domain: {result.ingested_doc.metadata.domain.value}")
        print(f"   Schemas: {len(result.ingested_doc.schemas)}")
        print(f"   Exports: {len(result.exports)}")
        print(f"   Time: {result.processing_time:.2f}s")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_domain_specific():
    """Demo 2: Domain-specific processing"""
    print("\n" + "="*60)
    print("DEMO 2: Domain-Specific Processing")
    print("="*60 + "\n")
    
    try:
        from universal_logic_system_generator.core.umis_integration import UMISEngine
        from universal_logic_system_generator.core.google_docs_exporter import TemplateStyle
        
        sample_dir = Path("./sample_documents")
        
        # Process each domain with appropriate template
        domains = [
            ("data_analysis.md", TemplateStyle.DATA_SCIENCE),
            ("creative_brief.md", TemplateStyle.CREATIVE),
            ("construction_spec.md", TemplateStyle.CONSTRUCTION),
            ("health_protocol.md", TemplateStyle.HEALTH),
        ]
        
        for filename, template in domains:
            print(f"\nProcessing {filename} with {template.value} template...")
            
            engine = UMISEngine(config={
                'enable_visualization': True,
                'visualization_types': ['mind_map', 'flowchart'],
                'export_formats': ['markdown', 'google_docs']
            })
            engine.set_template_style(template)
            
            result = engine.process_document(sample_dir / filename)
            engine.export_all(result, f"./demo_output/demo2/{filename.replace('.md', '')}")
            
            print(f"   ✅ {result.ingested_doc.metadata.domain.value} domain detected")
            print(f"   ✅ {len(result.visualizations)} visualizations created")
        
        print(f"\n✅ Processed all domains successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_visualizations():
    """Demo 3: Visualization generation"""
    print("\n" + "="*60)
    print("DEMO 3: Visualization Generation")
    print("="*60 + "\n")
    
    try:
        from universal_logic_system_generator.core.advanced_ingestion import AdvancedIngestionEngine
        from universal_logic_system_generator.core.visualization import (
            VisualizationGenerator,
            MermaidExporter
        )
        
        sample_dir = Path("./sample_documents")
        
        # Ingest document
        print("Ingesting health protocol document...")
        engine = AdvancedIngestionEngine()
        doc = engine.ingest_file(sample_dir / "health_protocol.md")
        
        # Generate visualizations
        print("Generating visualizations...")
        viz_gen = VisualizationGenerator()
        
        mind_map = viz_gen.generate_mind_map(doc)
        flowchart = viz_gen.generate_flowchart(doc)
        decision_tree = viz_gen.generate_decision_tree(doc, domain="health")
        
        print(f"   ✅ Mind map: {len(mind_map.nodes)} nodes")
        print(f"   ✅ Flowchart: {len(flowchart.nodes)} steps")
        print(f"   ✅ Decision tree: {len(decision_tree.nodes)} decisions")
        
        # Export visualizations
        print("\nExporting visualizations...")
        exporter = MermaidExporter()
        output_dir = Path("./demo_output/demo3/visualizations")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        exporter.export_visualization(mind_map, output_dir / "mind_map.html", "html")
        exporter.export_visualization(flowchart, output_dir / "flowchart.md", "markdown")
        exporter.export_visualization(decision_tree, output_dir / "decision_tree.html", "html")
        
        print(f"   ✅ Exported to {output_dir}/")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_ai_prompts():
    """Demo 4: AI prompt generation"""
    print("\n" + "="*60)
    print("DEMO 4: AI Prompt Generation")
    print("="*60 + "\n")
    
    try:
        from universal_logic_system_generator.core.advanced_ingestion import AdvancedIngestionEngine
        from universal_logic_system_generator.core.google_docs_exporter import PromptBlockGenerator
        
        sample_dir = Path("./sample_documents")
        
        # Process creative brief
        print("Processing creative brief...")
        engine = AdvancedIngestionEngine()
        doc = engine.ingest_file(sample_dir / "creative_brief.md")
        
        # Generate prompts for different platforms
        print("Generating AI prompts...")
        prompt_gen = PromptBlockGenerator()
        
        gpt4_prompts = prompt_gen.generate_prompt_blocks(doc, target_ai="gpt-4")
        mj_prompts = prompt_gen.generate_prompt_blocks(doc, target_ai="midjourney")
        claude_prompts = prompt_gen.generate_prompt_blocks(doc, target_ai="claude")
        
        print(f"   ✅ GPT-4 prompts: {len(gpt4_prompts)}")
        print(f"   ✅ Midjourney prompts: {len(mj_prompts)}")
        print(f"   ✅ Claude prompts: {len(claude_prompts)}")
        
        # Show example Midjourney prompt
        if mj_prompts and mj_prompts[0]['prompts']:
            print(f"\nExample Midjourney Prompt:")
            print(f"   {mj_prompts[0]['prompts'][0][:100]}...")
        
        # Save prompts
        import json
        output_dir = Path("./demo_output/demo4")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        (output_dir / "gpt4_prompts.json").write_text(
            json.dumps(gpt4_prompts, indent=2), encoding='utf-8'
        )
        (output_dir / "midjourney_prompts.json").write_text(
            json.dumps(mj_prompts, indent=2), encoding='utf-8'
        )
        
        print(f"\n   ✅ Saved prompts to {output_dir}/")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_batch_processing():
    """Demo 5: Batch processing"""
    print("\n" + "="*60)
    print("DEMO 5: Batch Processing")
    print("="*60 + "\n")
    
    try:
        from universal_logic_system_generator.core.umis_integration import batch_ingest_and_process
        
        sample_dir = Path("./sample_documents")
        
        # Get all sample documents
        file_paths = list(sample_dir.glob("*.md"))
        
        print(f"Processing {len(file_paths)} documents in batch...")
        
        results = batch_ingest_and_process(
            file_paths=file_paths,
            output_dir="./demo_output/demo5",
            enable_visualization=True,
            visualization_types=['mind_map']
        )
        
        print(f"\n✅ Batch processing complete!")
        print(f"   Successful: {len(results)}/{len(file_paths)}")
        
        for result in results:
            print(f"   - {result.ingested_doc.metadata.filename}: "
                  f"{result.ingested_doc.metadata.domain.value}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def run_all_demos():
    """Run all demonstrations"""
    print("\n" + "🌟"*30)
    print(" UMIS™ COMPREHENSIVE DEMO ")
    print("🌟"*30 + "\n")
    
    print("This demo will:")
    print("1. Create sample documents")
    print("2. Process them with UMIS™")
    print("3. Generate various outputs")
    print("4. Show different features")
    print("\nAll outputs will be saved to ./demo_output/\n")
    
    input("Press Enter to continue...")
    
    try:
        demo_basic_processing()
        demo_domain_specific()
        demo_visualizations()
        demo_ai_prompts()
        demo_batch_processing()
        
        print("\n" + "="*60)
        print("🎉 ALL DEMOS COMPLETE!")
        print("="*60)
        print("\nCheck the following directories:")
        print("  - ./sample_documents/       (Sample input files)")
        print("  - ./demo_output/demo1/       (Basic processing)")
        print("  - ./demo_output/demo2/       (Domain-specific)")
        print("  - ./demo_output/demo3/       (Visualizations)")
        print("  - ./demo_output/demo4/       (AI prompts)")
        print("  - ./demo_output/demo5/       (Batch processing)")
        print("\n✨ UMIS™ is ready to use!")
        
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure you're in the ULSG directory")
        print("2. Check that all modules are installed")
        print("3. See UMIS_GUIDE.md for more information")


if __name__ == "__main__":
    run_all_demos()
