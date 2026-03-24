"""
UMIS™ Integration Examples
Demonstrations of the ULTIMATE META-FILE INGESTION SYSTEM™ integrated with ULSG

Examples cover:
- Single file processing
- Batch processing
- Domain-specific workflows
- Custom configurations
- Visualization generation
- Export to multiple formats
"""

from pathlib import Path
from universal_logic_system_generator.core.umis_integration import (
    UMISEngine,
    ingest_and_process,
    batch_ingest_and_process
)
from universal_logic_system_generator.core.google_docs_exporter import TemplateStyle


def example_1_basic_processing():
    """Example 1: Basic document processing"""
    print("\n" + "="*60)
    print("EXAMPLE 1: Basic Document Processing")
    print("="*60 + "\n")
    
    # Process a single markdown file
    result = ingest_and_process(
        file_path="./documents/sample.md",
        output_dir="./output/example1",
        enable_visualization=True,
        export_formats=['markdown', 'google_docs', 'json']
    )
    
    print(f"✅ Processed: {result.ingested_doc.metadata.filename}")
    print(f"📊 Generated {len(result.visualizations)} visualizations")
    print(f"💾 Exported {len(result.exports)} formats")


def example_2_batch_processing():
    """Example 2: Batch processing multiple files"""
    print("\n" + "="*60)
    print("EXAMPLE 2: Batch Processing")
    print("="*60 + "\n")
    
    # Process multiple files at once
    file_paths = [
        "./documents/spec1.md",
        "./documents/spec2.pdf",
        "./documents/data.csv"
    ]
    
    results = batch_ingest_and_process(
        file_paths=file_paths,
        output_dir="./output/example2",
        enable_visualization=True,
        visualization_types=['mind_map', 'flowchart']
    )
    
    print(f"\n✅ Successfully processed {len(results)} files")
    for result in results:
        print(f"   - {result.ingested_doc.metadata.filename}")


def example_3_data_science_workflow():
    """Example 3: Data science workflow"""
    print("\n" + "="*60)
    print("EXAMPLE 3: Data Science Workflow")
    print("="*60 + "\n")
    
    # Configure for data science domain
    config = {
        'enable_visualization': True,
        'visualization_types': ['flowchart', 'chart'],
        'export_formats': ['markdown', 'json', 'prompt_blocks'],
        'target_ai': 'gpt-4'
    }
    
    engine = UMISEngine(config)
    engine.set_template_style(TemplateStyle.DATA_SCIENCE)
    
    # Process a Jupyter notebook
    result = engine.process_document(
        "./documents/analysis.ipynb",
        compile_logic=False
    )
    
    # Export with data science template
    exported = engine.export_all(result, "./output/example3")
    
    # Generate AI prompts for data analysis
    prompts = engine.generate_prompt_blocks(result, target_ai='gpt-4')
    
    engine.print_summary(result)
    
    print(f"📊 Generated {len(prompts)} AI prompts for analysis")


def example_4_creative_workflow():
    """Example 4: Creative/Art workflow"""
    print("\n" + "="*60)
    print("EXAMPLE 4: Creative Workflow")
    print("="*60 + "\n")
    
    # Configure for art/creative domain
    config = {
        'enable_visualization': True,
        'visualization_types': ['mind_map'],
        'export_formats': ['markdown', 'prompt_blocks'],
        'target_ai': 'midjourney'
    }
    
    engine = UMISEngine(config)
    engine.set_template_style(TemplateStyle.CREATIVE)
    
    # Process creative brief
    result = engine.process_document("./documents/art_brief.md")
    
    # Generate Midjourney prompts
    prompts = engine.generate_prompt_blocks(result, target_ai='midjourney')
    
    print(f"🎨 Generated {len(prompts)} Midjourney prompts")
    
    # Show first prompt
    if prompts:
        print(f"\nExample Prompt:")
        print(f"   {prompts[0]['prompts'][0]}")
    
    engine.export_all(result, "./output/example4")


def example_5_construction_workflow():
    """Example 5: Construction/Engineering workflow"""
    print("\n" + "="*60)
    print("EXAMPLE 5: Construction Workflow")
    print("="*60 + "\n")
    
    # Configure for construction domain
    config = {
        'enable_visualization': True,
        'visualization_types': ['flowchart', 'decision_tree'],
        'export_formats': ['markdown', 'google_docs', 'json']
    }
    
    engine = UMISEngine(config)
    engine.set_template_style(TemplateStyle.CONSTRUCTION)
    
    # Process construction manual
    result = engine.process_document("./documents/construction_spec.pdf")
    
    engine.print_summary(result)
    engine.export_all(result, "./output/example5")


def example_6_health_workflow():
    """Example 6: Health/Medical workflow"""
    print("\n" + "="*60)
    print("EXAMPLE 6: Health Workflow")
    print("="*60 + "\n")
    
    # Configure for health domain
    config = {
        'enable_visualization': True,
        'visualization_types': ['decision_tree', 'flowchart'],
        'export_formats': ['markdown', 'google_docs']
    }
    
    engine = UMISEngine(config)
    engine.set_template_style(TemplateStyle.HEALTH)
    
    # Process medical protocol
    result = engine.process_document("./documents/medical_protocol.docx")
    
    engine.print_summary(result)
    engine.export_all(result, "./output/example6")


def example_7_custom_configuration():
    """Example 7: Custom configuration and processing"""
    print("\n" + "="*60)
    print("EXAMPLE 7: Custom Configuration")
    print("="*60 + "\n")
    
    # Advanced custom configuration
    config = {
        'ingestion': {
            'enable_ocr': True,
            'enable_domain_detection': True,
            'chunk_size': 2000,
            'max_summary_length': 300
        },
        'compilation': {
            'enable_gap_detection': True,
            'enable_conflict_resolution': True
        },
        'enable_compilation': True,
        'enable_visualization': True,
        'visualization_types': ['mind_map', 'flowchart', 'decision_tree'],
        'export_formats': ['markdown', 'google_docs', 'json', 'prompt_blocks'],
        'target_ai': 'gpt-4'
    }
    
    engine = UMISEngine(config)
    
    # Process with compilation enabled
    result = engine.process_document(
        "./documents/complex_spec.md",
        compile_logic=True
    )
    
    # Check compilation results
    if result.compiled_system:
        print("✅ Logic compilation successful!")
        print(f"   Compiled {len(result.compiled_system.get('algorithms', []))} algorithms")
    
    engine.print_summary(result)
    engine.export_all(result, "./output/example7")


def example_8_visualization_focus():
    """Example 8: Focus on visualization generation"""
    print("\n" + "="*60)
    print("EXAMPLE 8: Visualization Generation")
    print("="*60 + "\n")
    
    from universal_logic_system_generator.core.visualization import (
        VisualizationGenerator,
        MermaidExporter,
        ChartJSExporter
    )
    from universal_logic_system_generator.core.advanced_ingestion import AdvancedIngestionEngine
    
    # Ingest document
    engine = AdvancedIngestionEngine()
    ingested_doc = engine.ingest_file("./documents/workflow.md")
    
    # Generate all visualization types
    viz_gen = VisualizationGenerator()
    
    # Mind map
    mind_map = viz_gen.generate_mind_map(ingested_doc, focus="concepts")
    print(f"✅ Generated mind map with {len(mind_map.nodes)} nodes")
    
    # Flowchart
    flowchart = viz_gen.generate_flowchart(ingested_doc, workflow_type="process")
    print(f"✅ Generated flowchart with {len(flowchart.nodes)} steps")
    
    # Decision tree
    decision_tree = viz_gen.generate_decision_tree(ingested_doc)
    print(f"✅ Generated decision tree with {len(decision_tree.nodes)} decisions")
    
    # Chart data
    chart_data = viz_gen.generate_chart_data(ingested_doc, chart_type="bar")
    print(f"✅ Generated chart with {len(chart_data['data']['labels'])} data points")
    
    # Export visualizations
    exporter = MermaidExporter()
    chart_exporter = ChartJSExporter()
    
    output_dir = Path("./output/example8/visualizations")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    exporter.export_visualization(mind_map, output_dir / "mind_map.md", "markdown")
    exporter.export_visualization(mind_map, output_dir / "mind_map.html", "html")
    exporter.export_visualization(flowchart, output_dir / "flowchart.md", "markdown")
    exporter.export_visualization(decision_tree, output_dir / "decision_tree.md", "markdown")
    chart_exporter.export_chart(chart_data, output_dir / "chart.html", "Data Analysis")
    
    print(f"\n💾 Exported visualizations to {output_dir}")


def example_9_prompt_generation():
    """Example 9: AI prompt generation for multiple platforms"""
    print("\n" + "="*60)
    print("EXAMPLE 9: AI Prompt Generation")
    print("="*60 + "\n")
    
    from universal_logic_system_generator.core.google_docs_exporter import PromptBlockGenerator
    from universal_logic_system_generator.core.advanced_ingestion import AdvancedIngestionEngine
    
    # Ingest document
    engine = AdvancedIngestionEngine()
    ingested_doc = engine.ingest_file("./documents/creative_brief.md")
    
    # Generate prompts for different AI platforms
    prompt_gen = PromptBlockGenerator()
    
    gpt4_prompts = prompt_gen.generate_prompt_blocks(ingested_doc, target_ai="gpt-4")
    midjourney_prompts = prompt_gen.generate_prompt_blocks(ingested_doc, target_ai="midjourney")
    claude_prompts = prompt_gen.generate_prompt_blocks(ingested_doc, target_ai="claude")
    
    print(f"✅ GPT-4 Prompts: {len(gpt4_prompts)}")
    print(f"✅ Midjourney Prompts: {len(midjourney_prompts)}")
    print(f"✅ Claude Prompts: {len(claude_prompts)}")
    
    # Save prompts
    import json
    output_dir = Path("./output/example9")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    (output_dir / "gpt4_prompts.json").write_text(
        json.dumps(gpt4_prompts, indent=2), encoding='utf-8'
    )
    (output_dir / "midjourney_prompts.json").write_text(
        json.dumps(midjourney_prompts, indent=2), encoding='utf-8'
    )
    (output_dir / "claude_prompts.json").write_text(
        json.dumps(claude_prompts, indent=2), encoding='utf-8'
    )
    
    print(f"\n💾 Saved prompts to {output_dir}")


def example_10_full_pipeline():
    """Example 10: Complete end-to-end pipeline"""
    print("\n" + "="*60)
    print("EXAMPLE 10: Complete Pipeline")
    print("="*60 + "\n")
    
    # Full configuration
    config = {
        'ingestion': {
            'enable_ocr': True,
            'enable_domain_detection': True,
            'chunk_size': 1500
        },
        'enable_compilation': True,
        'enable_visualization': True,
        'visualization_types': ['mind_map', 'flowchart', 'decision_tree'],
        'export_formats': ['markdown', 'google_docs', 'json', 'prompt_blocks'],
        'target_ai': 'gpt-4'
    }
    
    # Initialize engine
    engine = UMISEngine(config)
    
    # Process document
    print("🚀 Starting full pipeline...")
    result = engine.process_document(
        "./documents/ultimate_spec.md",
        compile_logic=True
    )
    
    # Export everything
    print("\n📤 Exporting all formats...")
    exported = engine.export_all(result, "./output/example10")
    
    # Print comprehensive summary
    engine.print_summary(result)
    
    print(f"\n📁 Output files:")
    for export_type, file_path in exported.items():
        print(f"   - {export_type}: {file_path}")
    
    print("\n✅ Complete pipeline finished successfully!")


def run_all_examples():
    """Run all examples"""
    print("\n" + "🌟"*30)
    print(" UMIS™ INTEGRATION EXAMPLES ")
    print("🌟"*30 + "\n")
    
    # Note: These are demonstrations - actual files would need to exist
    print("⚠️  Note: Example files referenced in these demos are illustrative.")
    print("   Create test files in ./documents/ directory to run examples.\n")
    
    examples = [
        ("Basic Processing", example_1_basic_processing),
        ("Batch Processing", example_2_batch_processing),
        ("Data Science", example_3_data_science_workflow),
        ("Creative Workflow", example_4_creative_workflow),
        ("Construction", example_5_construction_workflow),
        ("Health Workflow", example_6_health_workflow),
        ("Custom Config", example_7_custom_configuration),
        ("Visualizations", example_8_visualization_focus),
        ("AI Prompts", example_9_prompt_generation),
        ("Full Pipeline", example_10_full_pipeline),
    ]
    
    for name, example_func in examples:
        try:
            print(f"\n▶️  Running: {name}")
            # Uncomment to actually run:
            # example_func()
            print(f"   ℹ️  Example defined - ready to run")
        except Exception as e:
            print(f"   ❌ Error: {e}")


if __name__ == "__main__":
    # Quick start example
    print("\n🚀 UMIS™ Quick Start Example\n")
    print("To process a file, use:")
    print('   result = ingest_and_process("your_file.md", output_dir="./output")')
    print("\nTo see all examples:")
    print("   run_all_examples()")
    print("\n" + "="*60 + "\n")
    
    # Uncomment to run all examples:
    # run_all_examples()
